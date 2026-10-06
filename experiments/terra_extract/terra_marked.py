"""
Terra textbook path, end to end for one chapter:

1. Terra copies each page exactly (1-page PDF + page image, pages in parallel) and writes a marker line where a topic
   or subtopic starts: @@T 7.3@@ / @@S 7.3-S2@@ (keys from the chapter's DB list) or @@T NEW: name@@ / @@S NEW: name@@.
   Bold words stay **bold** (NCERT bolds its key terms). Code gates every page (length vs the PDF text layer,
   refusals, unknown keys) and retries.
2. Code walks the pages in order: text before a page's first marker continues the previous page's subtopic.
3. NEW topics/subtopics: code merges near-duplicate names, Muse decides (create / merge into an existing one /
   merge with another proposal / reject into an existing one), code validates every decision, then approved ones
   are created in topics/subtopics (source = 'textbook', anchor_text) and linked.
4. Chunks = subtopic spans (long ones split at paragraph ends, equations never split), with exact pages, formulas
   (code, from the LaTeX), key terms (bold words) and figure labels -> textbook_chunks_terra under a new run_id.
Pages -> textbook_pages; decisions -> textbook_taxonomy_proposals. Nothing is deleted. No embeddings here.

python experiments/terra_extract/terra_marked.py gravitation [--no-db]
"""
import base64
import difflib
import io
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run import CHAPTERS, OUT, ROOT, _sub_pdf  # noqa: E402
from terra_page import MIN_RATIO, REFUSAL, SCALE, TRIES, label_key, page_len  # noqa: E402

MODEL = "gpt-5.6-terra"
REVIEWER = "muse-spark-1.3-contributor"
MDIR = os.path.join(OUT, "marked")
MARK = "@@"
MARKER = re.compile(r"^@@([TS])\s+(.+?)@@\s*$")
END_HEAD = re.compile(r"(?i)^##\s+\**\s*(SUMMARY|POINTS TO PONDER|EXERCISES|ADDITIONAL EXERCISES)\b")   # also "## **SUMMARY**"
MAX_CHUNK = 2500        # characters; longer subtopic spans are split at paragraph ends
SIMILAR = 0.6           # word overlap at which two NEW names in one section are the same proposal

PROMPT = """The attached PDF is page {n} of an NCERT textbook chapter ({chapter}); the image is the same page.
Transcribe the page EXACTLY, word for word, in reading order (left column fully, then right column). This is a
transcription, NOT a summary: do not shorten, skip, reword, correct, merge or add anything. Every sentence, example,
boxed note, table row, caption and exercise must appear, and every step of every derivation exactly as printed.
- Before the text write the line <<<PAGE {n}>>>.
- Numbered headings as "## 7.3 TITLE", sub-headings "### 7.3.1 Title"; SUMMARY, POINTS TO PONDER, EXERCISES as "## ...".
- Words printed in bold stay bold: **word**. Do not add bold anywhere else.
- All mathematics in LaTeX between $...$; display equations between $$...$$ followed by the printed equation number,
  e.g. $$F = G\\frac{{m_1 m_2}}{{r^2}}$$ (7.5). Keep primes, hats, subscripts, powers and signs exactly as printed.
  Bold vector letters as \\mathbf{{r}}.
- Figures: a line [Figure 7.1: caption text] where the caption is printed. Do not transcribe labels inside figures here.
- Tables as markdown tables, every row. Skip only the running header/footer (chapter name, page number, "Reprint 2026-27").

TOPIC AND SUBTOPIC MARKERS. On a line of its own, write a marker where a topic or a subtopic STARTS on this page:
  @@T <topic key>@@     before the heading of a topic (section) below, e.g. @@T 7.3@@
  @@S <subtopic key>@@  where the text of a subtopic below starts, e.g. @@S 7.3-S2@@
Use the keys of this chapter's list:
{taxonomy}
If a section on this page is not in the list write @@T NEW: <section number and title>@@. If a passage teaches
something none of its section's subtopics covers, write @@S NEW: <short subtopic name>@@ - only for a distinct idea a
student would study on its own, never for a worked example, a figure or a single sentence (those belong to the
subtopic they illustrate). Do NOT repeat the marker of a topic/subtopic that simply continues from the previous page:
text before the first marker on a page is taken as continuing the previous page. Markers never change the text.
No markers inside SUMMARY / POINTS TO PONDER / EXERCISES.

After the transcription write the line <<<FIGURES>>> and then a JSON list of every figure / diagram / photo / graph
on the page (not tables): [{{"label": "Fig. 7.5", "caption": "caption without the label", "box": [x0, y0, x1, y1],
"inner_labels": ["text written inside the drawing"]}}], box enclosing the whole drawing with all its labels (be
generous), 0-1000 scale of the image. Write [] if there is none."""

REVIEW_PROMPT = """You review proposed NEW topics and subtopics for the NCERT chapter "{chapter}" before they are added
to a study app's syllabus tree. A proposal comes from the book's own text, but the transcriber may over-split
(a worked example, a figure or one paragraph is not a subtopic) or duplicate an existing subtopic under another name.

For every proposal choose ONE decision:
- "create": a distinct idea a student would study on its own, not covered by any existing subtopic of that section.
  Give "final_name": short, clear, Title Case, no numbering.
- "merge_existing": it is the same idea as an existing subtopic of the SAME section; give "into": that subtopic's key.
- "merge_proposal": it duplicates another proposal of the same section; give "into": that proposal's id (the other
  one must be decided "create").
- "reject": too small / an example / not a subtopic; give "into": the existing subtopic key of the same section its
  text belongs to.
A topic proposal ("kind": "topic") is a printed book section missing from the list: decide "create" (with
"final_name" = "<number> <Title>") unless an existing topic clearly is the same section ("merge_existing" with its key).

SECTIONS (existing subtopics with keys) AND PROPOSALS:
{sections}

Return only JSON: {{"decisions": [{{"id": "P1", "decision": "create", "final_name": "...", "into": null, "reason": "..."}}]}}"""


# ------------------------------------------------------------------------------------------------ taxonomy keys
def taxonomy(sb, chapter_id):
    """[(topic_key, topic row, [(sub_key, subtopic row)])]: topic key = section number, subtopic key = 7.3-S1..."""
    rows = sb.table("topics").select("id,name,section_number,subtopics(id,name,anchor_text)").eq("chapter_id", chapter_id).execute().data or []
    out = []
    for t in rows:
        sec = (t.get("section_number") or "").strip()
        if not sec:
            m = re.match(r"(\d{1,2}\.\d{1,2})\s", t["name"] or "")
            sec = m.group(1) if m else None
        if not sec:
            continue   # unnumbered (custom/video) topics are not book sections
        subs = sorted(t.get("subtopics") or [], key=lambda s: ([int(x) for x in re.findall(r"^\d+(?:\.\d+)*", s["name"])[0].split(".")]
                                                               if re.match(r"^\d", s["name"]) else [999], s["name"]))
        out.append((sec, t, [(f"{sec}-S{i}", s) for i, s in enumerate(subs, 1)]))
    out.sort(key=lambda x: [int(v) for v in x[0].split(".")])
    return out


def taxonomy_text(tax):
    lines = []
    for sec, t, subs in tax:
        lines.append(f"{sec}  {re.sub(r'^\d{1,2}\.\d{1,2}\s+', '', t['name'])}")
        lines += [f"    {k}  {s['name']}" for k, s in subs]
    return "\n".join(lines) or "(no topics yet: mark every section and subtopic as NEW)"


# ------------------------------------------------------------------------------------------------ 1. pages
def strip_marks(text):
    return "\n".join(l for l in text.splitlines() if not MARKER.match(l.strip()))


def page_problems(text, figures, ref_len, keys):
    problems = []
    if REFUSAL.search(text[-400:] if len(text) > 400 else text):
        problems.append("refused")
    clean = strip_marks(text).replace("**", "")
    if ref_len > 400 and page_len(clean) < MIN_RATIO * ref_len:
        problems.append(f"short ({page_len(clean)}/{ref_len} chars)")
    if figures is None:
        problems.append("figure list is not valid JSON")
    for line in text.splitlines():
        m = MARKER.match(line.strip())
        if m and not m.group(2).upper().startswith("NEW:") and m.group(2).strip() not in keys:
            problems.append(f"unknown marker key {m.group(2).strip()}")
    return problems


def parse(raw):
    text, _, figs = (raw or "").partition("<<<FIGURES>>>")
    try:
        m = re.search(r"\[.*\]", figs, flags=re.S)
        figures = json.loads(m.group(0)) if m else []
    except Exception:
        figures = None
    return text.strip(), figures


def terra_page(ch, n, pdf_b64, png_b64, ref_len, tax_text, keys):
    path = os.path.join(MDIR, f"{ch['key']}_p{n:02d}.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    from backend.services.llm_providers import get_chat_client
    client, log, best = get_chat_client("openai"), [], None
    t0 = time.perf_counter()
    for attempt in range(TRIES):
        resp = client.chat.completions.create(
            model=MODEL, reasoning_effort="low", max_completion_tokens=16000,
            messages=[{"role": "user", "content": [
                {"type": "file", "file": {"filename": f"{ch['key']}_p{n}.pdf", "file_data": "data:application/pdf;base64," + pdf_b64}},
                {"type": "image_url", "image_url": {"url": "data:image/png;base64," + png_b64, "detail": "high"}},
                {"type": "text", "text": PROMPT.format(n=n, chapter=ch["name"], taxonomy=tax_text)}]}])
        text, figures = parse(resp.choices[0].message.content)
        problems = page_problems(text, figures, ref_len, keys)
        log.append({"attempt": attempt + 1, "problems": problems, "prompt": resp.usage.prompt_tokens,
                    "completion": resp.usage.completion_tokens})
        if best is None or (not problems and best["problems"]) or (bool(problems) == bool(best["problems"]) and page_len(text) > page_len(best["text"])):
            best = {"text": text, "figures": figures or [], "problems": problems}
        if not problems:
            break
    rec = {"page": n, **best, "ref_len": ref_len, "log": log, "seconds": round(time.perf_counter() - t0, 1)}
    os.makedirs(MDIR, exist_ok=True)
    json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rec


# ------------------------------------------------------------------------------------------------ 2. walk
def walk(recs):
    """Segments in book order: {topic, sub, pages, lines}. Text before a page's first marker continues."""
    segs, topic, sub, ended, page = [], None, None, False, 1

    def open_seg():
        segs.append({"topic": topic, "sub": sub, "pages": [], "lines": [], "start_page": page})

    open_seg()
    for r in sorted(recs, key=lambda r: r["page"]):
        page = r["page"]
        segs[-1]["lines"].append(f"<<<PAGE {page}>>>")   # kept so every line knows its page; removed from chunks
        for line in r["text"].splitlines():
            s = line.strip()
            if s.startswith("<<<PAGE"):
                continue
            m = MARKER.match(s)
            if m and not ended:
                if m.group(1) == "T":
                    topic, sub = m.group(2).strip(), None
                else:
                    sub = m.group(2).strip()
                open_seg()
                continue
            if m:
                continue   # markers inside summary/exercises are ignored
            if END_HEAD.match(s) and not ended:
                topic, sub, ended = "END", None, True
                open_seg()
            seg = segs[-1]
            seg["lines"].append(line)
            if r["page"] not in seg["pages"] and s:
                seg["pages"].append(r["page"])
    segs = [g for g in segs if body(g["lines"]).strip()]
    # a section heading / intro before the first subtopic marker (and the chapter's opening page before the first
    # topic) joins the subtopic that follows it, instead of becoming a tiny chunk with no subtopic
    merged = []
    for g in reversed(segs):
        nxt = merged[-1] if merged else None
        if g["sub"] is None and g["topic"] != "END" and nxt and nxt["topic"] != "END" and \
                (g["topic"] is None or g["topic"] == nxt["topic"]):
            nxt["lines"] = g["lines"] + nxt["lines"]
            nxt["pages"] = sorted(set(g["pages"]) | set(nxt["pages"]))
            nxt["start_page"] = g["start_page"]
            continue
        merged.append(g)
    return list(reversed(merged))


PAGE_LINE = re.compile(r"^<<<PAGE (\d+)>>>$")


def body(lines):
    """Segment text without the page lines."""
    return "\n".join(l for l in lines if not PAGE_LINE.match(l.strip()))


def line_pages(g):
    """The page of every line of a segment."""
    page, out = g["start_page"], []
    for l in g["lines"]:
        m = PAGE_LINE.match(l.strip())
        if m:
            page = int(m.group(1))
        out.append(page)
    return out


def section_of(topic_key, new_topics):
    if topic_key in (None, "END"):
        return None
    if topic_key.upper().startswith("NEW:"):
        m = re.match(r"(\d{1,2}\.\d{1,2})", topic_key[4:].strip())
        return m.group(1) if m else None
    return topic_key


# ------------------------------------------------------------------------------------------------ 2b. missed markers
FILL_PROMPT = """Below is the exact text of section {section} of the NCERT chapter "{chapter}", already split into
passages by subtopic. These subtopics of the section got NO passage, but may still be taught in it:
{missing}
All subtopics of the section, in the order the book should teach them:
{all_subs}

For each missing subtopic, find where the book STARTS teaching it and copy the first 8-12 words of that sentence
EXACTLY as they appear in the text below (same words, same order; skip LaTeX). Write null if the section really does
not teach it. Use the keys listed above. Return only JSON: {{"starts": [{{"key": "<missing subtopic key>", "first_words": "..." or null}}]}}

TEXT OF SECTION {section}:
{text}"""


def norm_words(s):
    return re.findall(r"[a-z0-9]+", re.sub(r"\$[^$]*\$", " ", s or "").lower())


def word_spans(line):
    """(word, start offset) for the words of a line outside $...$ maths, as norm_words counts them."""
    if PAGE_LINE.match(line.strip()):
        return []
    maths = [(m.start(), m.end()) for m in re.finditer(r"\$[^$]*\$", line)]
    return [(m.group(0).lower(), m.start()) for m in re.finditer(r"[A-Za-z0-9]+", line)
            if not any(a <= m.start() < b for a, b in maths)]


def fill_missing(ch, segs, tax, cache_path):
    """Existing subtopics of a section that got no passage: Terra (text only, that section only) copies the words
    where each starts; code splits the passage there. Words not found -> nothing moves, the subtopic is flagged."""
    from backend.services.chunk_verification import _parse_json
    from backend.services.llm_providers import get_chat_client
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    report = {}
    for sec, t, subs in tax:
        idx = [i for i, g in enumerate(segs) if section_of(g["topic"], None) == sec]
        if not idx:
            continue
        have = {segs[i]["sub"] for i in idx}
        missing = [(k, s) for k, s in subs if k not in have]
        if not missing:
            continue
        text = "\n\n".join(f"[passage: {segs[i]['sub']}]\n" + body(segs[i]["lines"]).strip() for i in idx)
        prompt = FILL_PROMPT.format(section=sec, chapter=ch["name"], text=text,
                                    missing="\n".join(f"  {k}  {s['name']}" for k, s in missing),
                                    all_subs="\n".join(f"  {k}  {s['name']}" for k, s in subs))
        if cache.get(sec, {}).get("prompt") == prompt:
            ans = cache[sec]["body"]
        else:
            resp = get_chat_client("openai").chat.completions.create(
                model=MODEL, reasoning_effort="low", max_completion_tokens=4000, messages=[{"role": "user", "content": prompt}])
            ans = _parse_json(resp.choices[0].message.content or "") or {}
            cache[sec] = {"prompt": prompt, "body": ans,
                          "tokens": resp.usage.prompt_tokens + resp.usage.completion_tokens}
            json.dump(cache, open(cache_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        found = {}
        for st in ans.get("starts") or []:
            key, fw = st.get("key"), st.get("first_words")
            if key not in dict(missing) and len(missing) == 1:
                key = missing[0][0]   # one subtopic was asked about: a mistyped key can only mean it
            if key not in dict(missing):
                continue
            if not fw:
                found[key] = "book does not teach it (Terra)"
                continue
            want = norm_words(fw)[:6]
            hit = None
            for i in idx:   # search the passage as one word stream: a sentence may run over line breaks
                stream = [(w, li, m) for li, line in enumerate(segs[i]["lines"]) for w, m in word_spans(line)]
                words_only = [w for w, _, _ in stream]
                at = next((j for j in range(len(words_only)) if words_only[j:j + len(want)] == want), None)
                if at is not None:
                    hit = (i, stream[at][1], stream[at][2])
                    break
            if not hit:
                found[key] = f"start words not found in the text: '{fw[:60]}'"
                continue
            i, li, cut = hit
            g = segs[i]
            if cut > 0:   # the subtopic starts mid-line: split the line there
                line = g["lines"][li]
                g["lines"][li:li + 1] = [line[:cut].rstrip(), line[cut:]]
                li += 1
            if li == 0 or not body(g["lines"][:li]).strip():
                g["sub"] = key   # the passage starts right there: relabel it
            else:
                pg = line_pages(g)
                new = {"topic": g["topic"], "sub": key, "pages": sorted(set(pg[li:])), "lines": g["lines"][li:],
                       "start_page": pg[li]}
                g["lines"], g["pages"] = g["lines"][:li], sorted(set(pg[:li]))
                segs.insert(i + 1, new)
                idx = [j + (1 if j > i else 0) for j in idx] + [i + 1]
                idx.sort()
            found[key] = "split at: " + fw[:60]
        report[sec] = {"missing": [k for k, _ in missing], "result": found,
                       "tokens": cache.get(sec, {}).get("tokens")}
    return segs, report


# ------------------------------------------------------------------------------------------------ 3. proposals
def words(s):
    return {w for w in re.findall(r"[a-z]{3,}", (s or "").lower()) if w not in {"the", "and", "of", "for", "with"}}


def collect_proposals(segs):
    """NEW markers -> proposals (near-duplicate names in one section merged by code)."""
    props = []
    for i, g in enumerate(segs):
        for kind, key in (("topic", g["topic"] if g["sub"] is None else None), ("subtopic", g["sub"])):
            if not key or not key.upper().startswith("NEW:"):
                continue
            name = key[4:].strip()
            sec = section_of(g["topic"], None)
            text = body(g["lines"]).strip()
            same = next((p for p in props if p["kind"] == kind and p["section"] == sec and
                         len(words(p["name"]) & words(name)) / max(1, min(len(words(p["name"])), len(words(name)))) >= SIMILAR), None)
            if same:
                same["segments"].append(i)
                same["chars"] += len(text)
                same["pages"] = sorted(set(same["pages"]) | set(g["pages"]))
                same["names"].append(name)
                continue
            props.append({"id": f"P{len(props) + 1}", "kind": kind, "section": sec, "name": name, "names": [name],
                          "anchor": " ".join(re.sub(r"[#*$\\]", "", text).split()[:12]), "excerpt": text[:400],
                          "chars": len(text), "pages": list(g["pages"]), "segments": [i]})
    return props


def review(ch, tax, props):
    """Muse decides; code validates. Returns {proposal id: decision dict}."""
    if not props:
        return {}, {}
    from backend.services.chunk_verification import _parse_json
    from backend.services.llm_providers import get_chat_client
    by_sec = {}
    for p in props:
        by_sec.setdefault(p["section"], []).append(p)
    blocks = []
    for sec, ps in by_sec.items():
        t = next((x for x in tax if x[0] == sec), None)
        existing = "\n".join(f"    {k}  {s['name']}" for k, s in t[2]) if t else "    (section not in the list)"
        blocks.append(f"SECTION {sec}: {t[1]['name'] if t else 'NEW'}\n  existing subtopics:\n{existing}\n  proposals:\n" +
                      "\n".join(f"    {p['id']} ({p['kind']}) \"{p['name']}\" - {p['chars']} chars, pages {p['pages']}; starts: "
                                f"\"{p['excerpt'][:300]}\"" for p in ps))
    prompt = REVIEW_PROMPT.format(chapter=ch["name"], sections="\n\n".join(blocks))
    cache = os.path.join(MDIR, f"{ch['key']}_review.json")   # same proposals -> same decisions, paid once
    cached = json.load(open(cache, encoding="utf-8")) if os.path.exists(cache) else {}
    if cached.get("prompt") == prompt:
        body, usage = cached["body"], {**cached["usage"], "cached": True}
    else:
        t0 = time.perf_counter()
        resp = get_chat_client("meta").chat.completions.create(
            model=REVIEWER, reasoning_effort="medium", temperature=0, messages=[{"role": "user", "content": prompt}])
        body = _parse_json(resp.choices[0].message.content or "") or {}
        usage = {"prompt": resp.usage.prompt_tokens, "completion": resp.usage.completion_tokens,
                 "usd": round(resp.usage.prompt_tokens / 1e6 * 0.10 + resp.usage.completion_tokens / 1e6 * 0.20, 5),
                 "seconds": round(time.perf_counter() - t0, 1)}
        json.dump({"prompt": prompt, "body": body, "usage": usage}, open(cache, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    decisions = {d.get("id"): d for d in body.get("decisions") or [] if isinstance(d, dict)}
    # code validation
    keys_by_sec = {sec: {k: s for k, s in subs} for sec, _, subs in tax}
    names_by_sec = {sec: {re.sub(r"\W", "", s["name"].lower()) for _, s in subs} for sec, _, subs in tax}
    pid = {p["id"]: p for p in props}
    out = {}
    for p in props:
        d = dict(decisions.get(p["id"]) or {"decision": None})
        dec, into = d.get("decision"), d.get("into")
        problem = None
        if dec == "create":
            fn = (d.get("final_name") or p["name"]).strip()
            d["final_name"] = fn
            if p["kind"] == "subtopic" and re.sub(r"\W", "", fn.lower()) in names_by_sec.get(p["section"], set()):
                problem = "final name repeats an existing subtopic"
        elif dec in ("merge_existing", "reject"):
            if p["kind"] == "topic":
                if into not in keys_by_sec and into not in [x[0] for x in tax]:
                    problem = f"'{into}' is not an existing topic"
            elif into not in keys_by_sec.get(p["section"], {}):
                problem = f"'{into}' is not an existing subtopic of section {p['section']}"
        elif dec == "merge_proposal":
            tgt = pid.get(into)
            if not tgt or tgt["section"] != p["section"] or (decisions.get(into) or {}).get("decision") != "create":
                problem = f"'{into}' is not a created proposal of the same section"
        else:
            problem = "no decision"
        d["status"] = "invalid" if problem else "valid"
        d["problem"] = problem
        out[p["id"]] = d
    return out, usage


def apply_decisions(sb, ch, tax, props, decisions, run_id, write):
    """Create approved topics/subtopics; returns {proposal id: (topic_id, subtopic_id)} and the proposal rows."""
    topic_by_sec = {sec: t for sec, t, _ in tax}
    sub_by_key = {k: s for _, _, subs in tax for k, s in subs}
    target, rows = {}, []
    for p in sorted(props, key=lambda p: p["kind"] != "topic"):   # topics first: subtopics may need them
        d = decisions.get(p["id"]) or {}
        created = merged = None
        if d.get("status") == "valid":
            if d["decision"] == "create" and p["kind"] == "topic":
                if write:
                    created = sb.table("topics").insert({"chapter_id": ch["id"], "name": d["final_name"], "source": "textbook",
                                                         "section_number": p["section"]}).execute().data[0]["id"]
                    topic_by_sec[p["section"]] = {"id": created, "name": d["final_name"]}
                target[p["id"]] = (created, None)
            elif d["decision"] == "create":
                topic = topic_by_sec.get(p["section"])
                if write and topic:
                    created = sb.table("subtopics").insert({"topic_id": topic["id"], "name": d["final_name"], "source": "textbook",
                                                            "anchor_text": p["anchor"]}).execute().data[0]["id"]
                target[p["id"]] = ((topic or {}).get("id"), created)
            elif d["decision"] in ("merge_existing", "reject"):
                if p["kind"] == "topic":
                    target[p["id"]] = (topic_by_sec.get(d["into"], {}).get("id"), None)
                else:
                    merged = sub_by_key[d["into"]]["id"]
                    target[p["id"]] = (topic_by_sec[p["section"]]["id"], merged)
        rows.append({"chapter_id": ch["id"], "run_id": run_id, "kind": p["kind"], "section_number": p["section"],
                     "proposed_name": " / ".join(dict.fromkeys(p["names"])), "anchor_text": p["anchor"], "pages": p["pages"],
                     "chars": p["chars"], "decision": d.get("decision"), "final_name": d.get("final_name"),
                     "merged_into": merged, "created_id": created, "reviewer": REVIEWER,
                     "reason": d.get("problem") or d.get("reason"),
                     "status": "invalid" if d.get("status") != "valid" else ("applied" if write else "pending")})
    for p in props:   # merge_proposal follows its target once that exists
        d = decisions.get(p["id"]) or {}
        if d.get("status") == "valid" and d["decision"] == "merge_proposal":
            target[p["id"]] = target.get(d["into"], (None, None))
    return target, rows


# ------------------------------------------------------------------------------------------------ 4. chunks
DISPLAY = re.compile(r"\$\$([^$]+)\$\$[ \t]*(?:\(\s*(\d+\.\d+[a-z]?)\s*\))?")
INLINE = re.compile(r"(?<!\$)\$([^$\n]*=[^$\n]*)\$(?!\$)")
BOLD = re.compile(r"\*\*([^*\n]{2,80})\*\*")
NOT_TERM = re.compile(r"(?i)^(example|answer|fig|figure|table|solution|note)\b")
FIGREF = re.compile(r"(?i)\bfig(?:ure)?s?\.?\s*(\d+\.\d+)\s*(\([a-z]\))?")


def split_long(g):
    """[(text, pages)]: the segment split at paragraph ends into pieces <= MAX_CHUNK (a display equation is one
    paragraph, so it is never split); pages = the pages its lines come from."""
    paras, para, para_pages = [], [], set()
    for line, pg in zip(g["lines"], line_pages(g)):
        if PAGE_LINE.match(line.strip()):
            continue
        if not line.strip():
            if para:
                paras.append(("\n".join(para), para_pages))
            para, para_pages = [], set()
            continue
        para.append(line)
        para_pages.add(pg)
    if para:
        paras.append(("\n".join(para), para_pages))
    pieces, cur, cur_pages = [], [], set()
    for text, pgs in paras:
        if cur and sum(len(t) for t in cur) + len(text) > MAX_CHUNK:
            pieces.append(("\n\n".join(cur), sorted(cur_pages)))
            cur, cur_pages = [], set()
        cur.append(text)
        cur_pages |= pgs
    if cur:
        pieces.append(("\n\n".join(cur), sorted(cur_pages)))
    return pieces


def build_chunks(segs, tax, props, target):
    topic_by_sec = {sec: t for sec, t, _ in tax}
    sub_by_key = {k: (sec, s) for sec, _, subs in tax for k, s in subs}
    seg_prop = {i: p for p in props for i in p["segments"]}
    chunks = []
    for i, g in enumerate(segs):
        sec = section_of(g["topic"], None)
        topic_id = (topic_by_sec.get(sec) or {}).get("id")
        sub_id, prop = None, seg_prop.get(i)
        if prop:
            t_id, s_id = target.get(prop["id"], (None, None))
            topic_id, sub_id = t_id or topic_id, s_id
        elif g["sub"] in sub_by_key:
            sub_id = sub_by_key[g["sub"]][1]["id"]
        for piece, pages in split_long(g):
            chunks.append({"section_number": sec, "topic_id": topic_id, "subtopic_id": sub_id, "subtopic_key": g["sub"],
                           "proposal": prop["id"] if prop else None, "pages": pages, "chunk_text": piece,
                           "formulas": [{"latex": m.group(1).strip(), "number": m.group(2)} for m in DISPLAY.finditer(piece)]
                                       + [{"latex": m.group(1).strip(), "number": None} for m in INLINE.finditer(piece)] or None,
                           "key_terms": sorted({b.strip() for b in BOLD.findall(piece) if not NOT_TERM.match(b.strip())}) or None,
                           "figures": sorted({label_key(f"Fig. {a}{(' ' + b) if b else ''}") for a, b in FIGREF.findall(piece)}) or None})
    for c in chunks:   # exact pages: the pages this piece's lines come from
        c["page_start"], c["page_end"] = min(c["pages"]), max(c["pages"])
    return chunks


# ------------------------------------------------------------------------------------------------ checks
def marker_diff(ch, recs):
    """Did adding markers change the text? Compare with the validated marker-free transcript (out/terra1)."""
    out = {}
    for r in recs:
        f = os.path.join(OUT, "terra1", f"{ch['key']}_p{r['page']:02d}.json")
        if not os.path.exists(f):
            continue
        a = re.findall(r"[a-z0-9]+", json.load(open(f, encoding="utf-8"))["text"].replace("**", "").lower())
        b = re.findall(r"[a-z0-9]+", strip_marks(r["text"]).replace("**", "").lower())
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        changes = [(" ".join(a[i1:i2])[:100], " ".join(b[j1:j2])[:100]) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != "equal"]
        out[r["page"]] = {"same": round(sm.ratio(), 4), "changes": changes[:12], "n_changes": len(changes)}
    return out


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, "backend", ".env"))
    sys.path.insert(0, ROOT)
    from backend.services.chapter_sources import load_pdf_pages
    from backend.services.supabase_service import get_supabase_client
    write = "--no-db" not in sys.argv
    ch = dict(next(c for c in CHAPTERS if c["key"] == next(a for a in sys.argv[1:] if not a.startswith("--"))))
    sb = get_supabase_client()
    ch["name"] = (sb.table("chapters").select("name").eq("id", ch["id"]).execute().data or [{}])[0].get("name", "").strip()
    pdf_path = os.path.join(ROOT, "backend", "data", ch["pdf"] + ".pdf")
    raw = load_pdf_pages(pdf_path)
    if any(MARK in p for p in raw):
        raise SystemExit("the PDF text itself contains '@@': pick another marker before running")
    tax = taxonomy(sb, ch["id"])
    keys = {sec for sec, _, _ in tax} | {k for _, _, subs in tax for k, _ in subs}
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(pdf_path)
    pdfs, pngs = {}, {}
    for n in range(1, len(doc) + 1):   # all pdfium work first: it is not thread-safe
        buf = io.BytesIO()
        doc[n - 1].render(scale=SCALE).to_pil().convert("RGB").save(buf, "PNG")
        pngs[n] = base64.b64encode(buf.getvalue()).decode()
        pdfs[n] = base64.b64encode(_sub_pdf(pdf_path, n, n)).decode()
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.perf_counter()
    with ThreadPoolExecutor(6) as pool:
        recs = list(pool.map(lambda n: terra_page(ch, n, pdfs[n], pngs[n], page_len(raw[n - 1]), taxonomy_text(tax), keys), sorted(pdfs)))
    recs.sort(key=lambda r: r["page"])
    run_id = "terra-" + time.strftime("%Y%m%d-%H%M")
    segs = walk(recs)
    segs, fill_report = fill_missing(ch, segs, tax, os.path.join(MDIR, f"{ch['key']}_fill.json"))
    props = collect_proposals(segs)
    decisions, review_usage = review(ch, tax, props)
    target, prop_rows = apply_decisions(sb, ch, tax, props, decisions, run_id, write)
    tax = taxonomy(sb, ch["id"]) if write else tax   # pick up created topics/subtopics
    chunks = build_chunks(segs, tax, props, target)
    diff = marker_diff(ch, recs)
    if write:
        for r in recs:
            sb.table("textbook_pages").upsert({"chapter_id": ch["id"], "page": r["page"], "run_id": run_id, "text": r["text"],
                                               "figures": r["figures"], "model": MODEL,
                                               "check_status": "needs-review" if r["problems"] else "ok", "problems": r["problems"],
                                               "tokens": {"prompt": sum(l["prompt"] for l in r["log"]),
                                                          "completion": sum(l["completion"] for l in r["log"]), "tries": len(r["log"])}},
                                              on_conflict="chapter_id,page,run_id").execute()
        pid_db = {}
        for p, row in zip(sorted(props, key=lambda p: p["kind"] != "topic"), prop_rows):
            pid_db[p["id"]] = sb.table("textbook_taxonomy_proposals").insert(row).execute().data[0]["id"]
        for k, c in enumerate(chunks):
            sb.table("textbook_chunks_terra").insert({
                "chapter_id": ch["id"], "run_id": run_id, "chunk_index": k, "section_number": c["section_number"],
                "topic_id": c["topic_id"], "subtopic_id": c["subtopic_id"], "subtopic_key": c["subtopic_key"],
                "proposal_id": pid_db.get(c["proposal"]), "page_start": c["page_start"], "page_end": c["page_end"],
                "chunk_text": c["chunk_text"], "formulas": c["formulas"], "key_terms": c["key_terms"], "figures": c["figures"],
                "source_model": MODEL}).execute()
    sub_names = {s["id"]: s["name"] for _, _, subs in tax for _, s in subs}
    report = {"chapter": ch["name"], "chapter_id": ch["id"], "run_id": run_id if write else None, "wrote_db": write,
              "seconds": round(time.perf_counter() - t0, 1), "taxonomy": taxonomy_text(tax),
              "pages": [{"page": r["page"], "problems": r["problems"], "tries": len(r["log"]), "ref_len": r["ref_len"],
                         "chars": page_len(strip_marks(r["text"]).replace("**", "")),
                         "markers": [l.strip() for l in r["text"].splitlines() if MARKER.match(l.strip())],
                         "tokens": sum(l["prompt"] + l["completion"] for l in r["log"])} for r in recs],
              "marker_diff": diff, "fill_missing": fill_report, "proposals": [{**{k: p[k] for k in ("id", "kind", "section", "name", "names", "anchor", "chars", "pages")},
                                                  "decision": decisions.get(p["id"])} for p in props],
              "review_usage": review_usage,
              "chunks": [{"i": k, "section": c["section_number"], "subtopic_key": c["subtopic_key"],
                          "subtopic": sub_names.get(c["subtopic_id"]), "proposal": c["proposal"], "pages": [c["page_start"], c["page_end"]],
                          "chars": len(c["chunk_text"]), "formulas": len(c["formulas"] or []), "key_terms": c["key_terms"],
                          "figures": c["figures"], "start": c["chunk_text"][:160]} for k, c in enumerate(chunks)]}
    json.dump(report, open(os.path.join(MDIR, f"{ch['key']}_report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tok = sum(p["tokens"] for p in report["pages"])
    print(f"pages {len(recs)}  tokens {tok}  failing {[p['page'] for p in report['pages'] if p['problems']]}")
    print(f"marker diff: min same {min((d['same'] for d in diff.values()), default=None)}  pages with changes "
          f"{ {p: d['n_changes'] for p, d in diff.items() if d['n_changes']} }")
    print(f"proposals {len(props)}: " + "; ".join(f"{p['id']} {p['section']} '{p['name']}' -> {(decisions.get(p['id']) or {}).get('decision')}"
                                               f" {(decisions.get(p['id']) or {}).get('final_name') or (decisions.get(p['id']) or {}).get('into') or ''}"
                                               f"{' [INVALID: ' + str(decisions[p['id']]['problem']) + ']' if (decisions.get(p['id']) or {}).get('status') == 'invalid' else ''}"
                                               for p in props))
    print("missed markers:", {k: v["result"] for k, v in fill_report.items()})
    print(f"chunks {len(chunks)}  without subtopic {sum(1 for c in chunks if not c['subtopic_id'] and c['section_number'])}  run {run_id if write else '(no db)'}")
