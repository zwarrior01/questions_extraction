"""
Checks and enriches textbook chunks before they are embedded (textbook-first pipeline). Each section's text is read
by a model ONCE; code validates everything the model says.

1. Code (free): readability of every chunk (symbol codes, words broken into single letters, words run together).
   Jev could not judge this: it called all 24 garbled Gravitation chunks "readable" (calibration 2026-09-30).
2. Muse, one call per section (fallback: GPT-6 Luna through the Batch API), with all of that section's chunks:
   - per chunk: ok / repair / drop, the subtopic it teaches, clean formulas (LaTeX), key terms, a one-line
     summary and the figures it refers to;
   - per section: subtopics missing from the current list (with the words they start with), listed subtopics this
     section does not teach, and numbered headings our outline missed.
   Answers are cached by prompt hash, so re-running a chapter does not pay twice.
3. Code validation: a repair must keep the text (same letters in order >= REPAIR_MIN_SIMILARITY, or the same words
   with mixed-up lines put back in order); formulas whose symbols/numbers are not in the chunk are dropped; key
   terms and figures must appear in the text; a subtopic must be an existing one or a proposed one; a claimed
   missing heading must be found in the text. Anything that fails goes to human review, and the chapter is not
   embedded until it is resolved. Subtopic proposals never block: they wait for approval.
Optional: Jev placement check (use_jev=True); off by default because Muse reads every chunk anyway.

The caller embeds only when the report says "ok". Originals and every decision are kept in the report.
"""

import difflib
import io
import json
import os
import re
import threading
import time
from typing import Any, Dict, List, Tuple

from backend.services.pdf_text import strip_marks

PLACEMENT_CONFIDENCE = 0.6
REPAIR_MIN_SIMILARITY = 0.95
JEV_CHUNKS_PER_REQUEST = 12
PRICES = {"muse-spark-1.3-contributor": (0.10, 0.20), "gpt-6-luna": (0.10, 0.50)}   # USD per M tokens in/out
BATCH_DISCOUNT = 0.5
MODEL_PARALLEL = int(os.getenv("TEXTBOOK_CHECK_PARALLEL", "4"))
CAPTION_LABELS = {"figure", "fig", "table", "example"}   # may be added when a caption is moved out of the text
# NCERT running header: "Reprint 2026-27 THE LIVING WORLD 7" / "Reprint 2026-27 PHYSICS"
RUNNING_HEADER = re.compile(r"Reprint\s+\d{4}-\d{2}(?:\s+\d{1,3})?(?:\s+[A-Z][A-Z ,&'-]{3,}[A-Z])?(?:\s+\d{1,3})?")
BATCH_POLL_SECONDS = 20
BATCH_MAX_WAIT = int(os.getenv("TEXTBOOK_CHECK_BATCH_MAX_WAIT", str(90 * 60)))
UNREADABLE = re.compile("[\ue000-\uf8ff\ufffd]")
_JEV_LOCK = threading.Lock()   # the Jev SDK crashed (Windows access violation) when called from parallel threads


class ChapterNeedsReview(RuntimeError):
    """Raised instead of embedding a chapter whose outline or chunks are not trustworthy yet."""

    def __init__(self, report: Dict[str, Any]):
        self.report = report
        super().__init__("Textbook chapter needs review before embedding: " + "; ".join(report.get("reasons") or []))


# ---------------------------------------------------------------------------------------------------- 1. code
def readability_problems(text: str) -> List[str]:
    t = text or ""
    problems = []
    if t and len(UNREADABLE.findall(t)) / len(t) > 0.01:
        problems.append("symbol codes instead of letters")
    tokens = t.split()
    # "w h o r e c o g n i s e d": six or more single letters in a row that read like a word (two or more
    # different vowels, mostly lower case). Maths also makes letter runs ("A x A x + A y", "m v d t", "F d x K i x i"
    # with subscript i/f) but without that shape, and is not damage.
    runs, run = 0, []
    for tok in tokens + [""]:
        if len(tok) == 1 and tok.isalpha():
            run.append(tok)
            continue
        letters = "".join(run)
        low = letters.lower()
        if len(run) >= 6 and len(set(low) & set("aeiou")) >= 2 and sum(ch in "aeiou" for ch in low) / len(low) >= 0.25 \
                and sum(ch.isupper() for ch in letters) <= 1 and len(set(low) & set("xyz")) < 2:   # "a a x i a y j a z k" is a vector
            runs += 1
        run = []
    if runs:
        problems.append("words broken into single letters")
    merged = [tok for tok in tokens if len(re.sub(r"[^A-Za-z]", "", tok)) >= 22]
    if len(merged) >= 2:
        problems.append("words run together: " + ", ".join(m[:30] for m in merged[:3]))
    return problems


# ---------------------------------------------------------------------------------------------------- 2. Jev
def jev_placement(chunks: List[Dict[str, Any]], sections: List[str], chapter_name: str) -> Dict[int, Tuple[str, float]]:
    """{chunk index: (answer "yes"/"no", confidence)} for chunks filed under a section."""
    from typesafe_sdk import Choice
    from backend.services.jev_client import get_jev_client
    idx = [i for i, c in enumerate(chunks) if c.get("section_number")]
    question = ("`assigned.{c}` is the textbook section this chunk was filed under. Does `chunks.{c}` belong to that "
                "section of the chapter? A section may briefly recall or preview other sections; that still belongs.")
    criteria = {"yes": "The chunk is part of what that section teaches",
                "no": "The chunk clearly comes from a different section listed in `sections`"}
    out, usage = {}, 0
    with _JEV_LOCK:
        client = get_jev_client()
        for s in range(0, len(idx), JEV_CHUNKS_PER_REQUEST):
            part = idx[s:s + JEV_CHUNKS_PER_REQUEST]
            state = {"chapter": chapter_name, "sections": sections,
                     "chunks": {f"c{i}": chunks[i]["chunk_text"] for i in part},
                     "assigned": {f"c{i}": chunks[i]["section_title"] for i in part}}
            r = client.system_one(state=state, questions={f"q{i}": Choice(instructions=question.format(c=f"c{i}"),
                                                                           criteria=criteria) for i in part})
            usage += r.usage.input_tokens
            for i in part:
                a = r.answers[f"q{i}"]
                out[i] = (a.choice, round(float(a.confidence), 3))
    out["_input_tokens"] = usage
    return out


# ---------------------------------------------------------------------------------------------------- 3. Muse / Luna
def _parse_json(text: str) -> Dict[str, Any]:
    text = re.sub(r"^\s*```(?:json)?|```\s*$", "", (text or "").strip(), flags=re.M)
    start, end = text.find("{"), text.rfind("}")
    try:
        return json.loads(text[start:end + 1] if start >= 0 else text)
    except json.JSONDecodeError:
        try:
            import json_repair
            out = json_repair.repair_json(text, return_objects=True)
            return out if isinstance(out, dict) else {}
        except Exception:
            return {}


def _usd(model: str, usage: Any, batch: bool) -> float:
    get = (lambda k: usage.get(k)) if isinstance(usage, dict) else (lambda k: getattr(usage, k, None))
    pin, pout = get("prompt_tokens") or 0, get("completion_tokens") or 0
    price = PRICES.get(model, (0, 0))
    return round((pin / 1e6 * price[0] + pout / 1e6 * price[1]) * (BATCH_DISCOUNT if batch else 1.0), 6)


def _settings(provider: str) -> Dict[str, Any]:
    return {"reasoning_effort": "low", "temperature": 0} if provider == "meta" else \
        {"reasoning_effort": "low", "max_completion_tokens": 16000}


def _realtime(model: str, prompt: str) -> Tuple[str, float]:
    from backend.services.llm_providers import get_chat_client, provider_for_model
    provider = provider_for_model(model)
    resp = get_chat_client(provider).chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}],
                                                             **_settings(provider))
    return resp.choices[0].message.content or "", _usd(model, resp.usage, False)


def _batch(model: str, prompts: Dict[str, str], label: str) -> Tuple[Dict[str, str], float, str]:
    """All prompts in one OpenAI batch (half price). Returns ({id: text}, usd, batch id)."""
    from backend.services.llm_providers import get_chat_client
    client = get_chat_client("openai")
    lines = "".join(json.dumps({"custom_id": k, "method": "POST", "url": "/v1/chat/completions",
                                "body": {"model": model, "messages": [{"role": "user", "content": p}], **_settings("openai")}}) + "\n"
                    for k, p in prompts.items())
    f = client.files.create(file=("textbook_check.jsonl", io.BytesIO(lines.encode("utf-8"))), purpose="batch")
    b = client.batches.create(input_file_id=f.id, endpoint="/v1/chat/completions", completion_window="24h",
                              metadata={"task": "textbook-check", "label": label[:60]})
    t0 = time.perf_counter()
    while b.status in ("validating", "in_progress", "finalizing"):
        if time.perf_counter() - t0 > BATCH_MAX_WAIT:
            raise TimeoutError(f"batch {b.id} still {b.status}")
        time.sleep(BATCH_POLL_SECONDS)
        b = client.batches.retrieve(b.id)
    if b.status != "completed" or not b.output_file_id:
        raise RuntimeError(f"batch {b.id} ended {b.status}")
    out, usd = {}, 0.0
    for line in client.files.content(b.output_file_id).text.strip().splitlines():
        row = json.loads(line)
        body = (row.get("response") or {}).get("body") or {}
        if body.get("choices"):
            out[row["custom_id"]] = body["choices"][0]["message"]["content"] or ""
            usd += _usd(model, body.get("usage") or {}, True)
    return out, round(usd, 6), b.id


def ask_models(prompts: Dict[str, str], label: str) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Any]]:
    """Muse in real time; whatever fails goes to the fallback (GPT-6 Luna) in one batch."""
    from backend.services.model_registry import get_task_fallback, get_task_model
    primary, fallback = get_task_model("textbook_check"), get_task_fallback("textbook_check")
    from concurrent.futures import ThreadPoolExecutor
    results, cost = {}, {"usd": 0.0, "primary": primary, "fallback_used": 0, "errors": []}
    failed = {}

    def one(item):
        k, p = item
        try:
            raw, usd = _realtime(primary, p)
            body = _parse_json(raw)
            if not body:
                raise ValueError("no JSON in the answer")
            return k, body, usd, None
        except Exception as e:
            return k, None, 0.0, f"{type(e).__name__}: {str(e)[:120]}"
    with ThreadPoolExecutor(max_workers=MODEL_PARALLEL) as pool:   # a chapter's sections side by side
        for k, body, usd, err in pool.map(one, prompts.items()):
            if err:
                failed[k] = prompts[k]
                cost["errors"].append(f"{k}: {err}")
            else:
                results[k] = {**body, "_model": primary}
                cost["usd"] += usd
    if failed and fallback:
        from backend.services.model_registry import get_fallback_mode
        if get_fallback_mode() == "batch":   # opt-in: half price, but can take up to the batch window
            try:
                texts, usd, batch_id = _batch(fallback, failed, label)
                cost.update(usd=cost["usd"] + usd, fallback_used=len(texts), batch_id=batch_id)
                for k, raw in texts.items():
                    body = _parse_json(raw)
                    if body:
                        results[k] = {**body, "_model": f"{fallback} (batch)"}
            except Exception as e:
                cost["errors"].append(f"fallback batch: {type(e).__name__}: {str(e)[:160]}")
        else:
            for k, p in failed.items():
                try:
                    raw, usd = _realtime(fallback, p)
                    body = _parse_json(raw)
                    if body:
                        results[k] = {**body, "_model": fallback}
                        cost.update(usd=cost["usd"] + usd, fallback_used=cost["fallback_used"] + 1)
                except Exception as e:
                    cost["errors"].append(f"fallback {k}: {type(e).__name__}: {str(e)[:160]}")
    cost["usd"] = round(cost["usd"], 6)
    return results, cost


def repair_similarity(original: str, repaired: str) -> float:
    """Letters only, in order: spacing and joined/split words do not count; rewording does."""
    a, b = re.sub(r"[^a-z]", "", (original or "").lower()), re.sub(r"[^a-z]", "", (repaired or "").lower())
    if not a or not b:
        return 0.0
    return round(difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(), 4)


def same_words_reordered(original: str, repaired: str) -> bool:
    """A repair that only puts mixed-up lines back in order (two columns of a worked example): the same words,
    nothing added or removed beyond page furniture, so it cannot change what the text says."""
    from collections import Counter
    base = RUNNING_HEADER.sub(" ", original or "")                    # page furniture may be removed
    base = re.sub(r"\b(?:[a-z] ){3,}[a-z]\b", lambda m: m.group(0).replace(" ", ""), base)   # "s h o w i n g" -> "showing"
    wa = Counter(w for w in re.findall(r"[a-z]{3,}", base.lower()))
    wb = Counter(w for w in re.findall(r"[a-z]{3,}", (repaired or "").lower()))
    if not wa or not wb:
        return False
    kept = sum((wa & wb).values())
    added = sum(n for w, n in (wb - wa).items() if w not in CAPTION_LABELS)   # "Figure 1.1 ..." around a moved caption
    return kept / sum(wa.values()) >= 0.97 and added <= 0.01 * sum(wb.values())


def section_prompt(chapter_name: str, section: str, subtopics: List[str], chunks: List[Dict[str, Any]],
                   flags: Dict[int, List[str]]) -> str:
    listed = "\n".join(f"- {s}" for s in subtopics) if subtopics else "(none yet)"
    # chunk["marked_text"]: the same text with bold (vector) letters as **r** (pdf_text mark_vectors). Without marks
    # the prompt is exactly as before, so cached answers stay valid.
    marks = any("**" in (c.get("marked_text") or "") for _, _, c in chunks)
    body = "\n\n".join(
        f"[{cid}]" + (f" (code noticed: {'; '.join(flags[i])})" if flags.get(i) else "")
        + f"\n<<<\n{(c.get('marked_text') if marks else None) or c['chunk_text']}\n>>>"
        for cid, i, c in chunks)
    vectors = ("In the text, **x** marks a letter printed in BOLD in the book: a vector (the same letter not bold is its "
               "magnitude). In formulas write vectors as \\vec{x} (unit vectors \\hat{i}) and scalars plain; keep vector "
               "sums consistent, and laws between magnitudes (such as f = μN) scalar. A repaired text is returned without "
               "the ** marks.\n\n") if marks else ""
    return (
        f"You prepare text from the NCERT chapter \"{chapter_name}\", section \"{section}\", for a search index and a "
        "question bank. The text was extracted from a PDF, so it can be damaged: symbol codes instead of letters, "
        "words broken into single letters or run together, lines of two columns mixed up, page furniture (contents "
        "box, running headers, page numbers). Equations always come out rough.\n\n"
        f"{vectors}"
        f"Current subtopics of this section:\n{listed}\n\n"
        "For EVERY chunk give:\n"
        "- action: \"ok\" (readable), \"repair\" (damaged: return the text with ONLY the damage fixed: spacing, split or "
        "joined words, symbol codes, mixed-up lines put back in order; keep every word, number and sentence; do NOT "
        "reword, summarise, add or remove sentences; leave equations as they are) or \"drop\" (only page furniture, no "
        "teaching text);\n"
        "- subtopic: the subtopic from the list it teaches, or the name of a missing subtopic you propose below, or \"\" "
        "for summary/exercises;\n"
        "- formulas: every formula in the chunk written cleanly in LaTeX with a short meaning, using the SAME symbols "
        "and numbers as the text (do not add formulas that are not in the chunk);\n"
        "- key_terms: terms the chunk defines or relies on, exactly as written in it;\n"
        "- summary: one line on what the chunk teaches;\n"
        "- figures: figures it refers to, like \"Fig. 7.5\".\n"
        "For the section: missing_subtopics (ideas this section teaches that no listed subtopic covers; name, the first "
        "8-12 words of the paragraph where it starts copied exactly, one line on what it covers), not_taught (listed "
        "subtopics this section does not teach) and missing_headings (numbered section headings like \"4.6 NEWTON'S "
        "THIRD LAW\" inside this text; not examples, figures, equations or exercises).\n\n"
        "Return ONLY JSON: {\"chunks\": [{\"id\": \"c0\", \"action\": \"ok\", \"text\": \"<only for repair>\", "
        "\"subtopic\": \"\", \"formulas\": [{\"latex\": \"\", \"meaning\": \"\"}], \"key_terms\": [], \"summary\": \"\", "
        "\"figures\": []}], \"missing_subtopics\": [{\"name\": \"\", \"starts_with\": \"\", \"covers\": \"\"}], "
        "\"not_taught\": [], \"missing_headings\": []}\n\n"
        f"Chunks:\n{body}\n")


def _cached_ask(prompts: Dict[str, str], label: str, cache_dir: str) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Any]]:
    """ask_models with a cache keyed by the prompt: an unchanged section is never paid for twice."""
    import hashlib
    os.makedirs(cache_dir, exist_ok=True)
    path = lambda p: os.path.join(cache_dir, hashlib.sha256(p.encode("utf-8")).hexdigest()[:32] + ".json")  # noqa: E731
    results, todo = {}, {}
    for k, p in prompts.items():
        if os.path.exists(path(p)):
            results[k] = {**json.load(open(path(p), encoding="utf-8")), "_cached": True}
        else:
            todo[k] = p
    fresh, cost = ask_models(todo, label) if todo else ({}, {"usd": 0.0, "errors": []})
    for k, body in fresh.items():
        with open(path(todo[k]), "w", encoding="utf-8") as fh:
            json.dump(body, fh, ensure_ascii=False)
        results[k] = body
    cost["cached"] = len(prompts) - len(todo)
    return results, cost


def _symbols_in(latex: str) -> Tuple[set, set]:
    """Letters and numbers a formula uses (LaTeX commands such as \\frac or \\Delta removed)."""
    s = re.sub(r"\\[A-Za-z]+", " ", latex or "")
    return set(re.findall(r"[A-Za-z]", s)), set(re.findall(r"\d+(?:\.\d+)?", s))


def formula_supported(latex: str, text: str) -> bool:
    letters, numbers = _symbols_in(latex)
    t_letters, t_numbers = set(re.findall(r"[A-Za-z]", text or "")), set(re.findall(r"\d+(?:\.\d+)?", text or ""))
    loose_numbers = set(re.findall(r"\d", text or ""))
    return bool(letters | numbers) and letters <= t_letters and all(n in t_numbers or set(n) <= loose_numbers for n in numbers)


def find_anchor(text: str, anchor: str) -> int:
    """Position of a quoted phrase in the text, ignoring spacing, case and punctuation; -1 if absent."""
    want = re.sub(r"[^a-z]", "", (anchor or "").lower())[:40]
    if len(want) < 12:
        return -1
    letters, where = [], []
    for i, ch in enumerate(text or ""):
        if ch.isalpha():
            letters.append(ch.lower())
            where.append(i)
    hit = "".join(letters).find(want)
    return where[hit] if hit >= 0 else -1


def verify_chapter_chunks(chapter_name: str, outline: Dict[str, Any], chunks: List[Dict[str, Any]],
                          subtopics_by_section: Dict[str, List[Dict[str, Any]]] = None, use_jev: bool = False,
                          cache_dir: str = None) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Returns (chunks to embed, report). report["status"] is "ok" or "needs-review" (then do not embed).
    subtopics_by_section: {"7.3": [{"id", "name"}]} from the DB (matched topics only)."""
    from backend.services.jev_client import jev_available
    from backend.services.textbook_outline import NUMBERED, _heading_like
    subtopics_by_section = subtopics_by_section or {}
    cache_dir = cache_dir or os.path.join(_data_dir(), "chunk_reports", "cache")
    report: Dict[str, Any] = {"chapter": chapter_name, "chunks_in": len(chunks), "checked_at": time.strftime("%Y-%m-%d %H:%M"),
                              "flagged": [], "reasons": [], "sections": {}, "cost": {}}
    flags = {i: p for i, c in enumerate(chunks) if (p := readability_problems(c["chunk_text"]))}
    if use_jev and jev_available():
        listed = [f"{s['number']} {s['title']}" for s in outline["sections"] if s["start"] is not None] + ["Summary / Exercises"]
        placement = jev_placement(chunks, listed, chapter_name)
        report["cost"]["jev_usd"] = round(placement.pop("_input_tokens", 0) * 0.042 / 1e6, 6)
        for i, (choice, conf) in placement.items():
            if choice != "yes" or conf < PLACEMENT_CONFIDENCE:
                flags.setdefault(i, []).append(f"Jev unsure it belongs to its section ({choice}, {conf})")

    groups: Dict[str, List[int]] = {}
    for i, c in enumerate(chunks):
        groups.setdefault(c.get("section_number") or "end", []).append(i)
    titles = {s["number"]: f"{s['number']} {s['title']}" for s in outline["sections"]}
    report["section_titles"] = titles
    prompts, members = {}, {}
    for sec, idx in groups.items():
        names = [s["name"] for s in subtopics_by_section.get(sec, [])]
        entries = [(f"c{k}", i, chunks[i]) for k, i in enumerate(idx)]
        members[sec] = entries
        prompts[sec] = section_prompt(chapter_name, titles.get(sec, "Summary, points to ponder and exercises"), names, entries, flags)
    answers, cost = _cached_ask(prompts, chapter_name[:40], cache_dir)
    report["cost"]["sections"] = cost

    out: List[Dict[str, Any]] = []
    needs: List[str] = []
    text = outline["_text"]
    for sec, entries in members.items():
        ans = answers.get(sec) or {}
        known = {s["name"].strip().lower(): s for s in subtopics_by_section.get(sec, [])}
        sec_rep = {"model": ans.get("_model"), "cached": bool(ans.get("_cached"))}
        span = next(((s["start"], s["end"]) for s in outline["sections"] if s["number"] == sec and s["start"] is not None),
                    (outline["body_end"], len(text)))
        proposals = []
        for m in ans.get("missing_subtopics") or [] if sec != "end" else []:   # the summary recaps every section
            if not isinstance(m, dict) or re.match(r"(?i)\s*(worked\s+)?examples?\b", m.get("name") or ""):
                continue   # a worked example practises a subtopic; it is not one
            pos = find_anchor(text[span[0]:span[1]], m.get("starts_with") or "")
            proposals.append({**m, "anchor_found": pos >= 0})
        sec_rep.update(missing_subtopics=proposals, not_taught=ans.get("not_taught") or [])
        proposed = {p["name"].strip().lower() for p in proposals if p.get("name")}
        confirmed = []
        for h in ans.get("missing_headings") or []:
            mm = re.match(r"\s*(\d{1,2}\.\d{1,2})(?![.\d])", str(h))
            if not mm or mm.group(1) in titles:
                continue
            for hm in NUMBERED.finditer(text, span[0], span[1]):
                if ".".join(g for g in hm.group(1, 2, 3) if g) == mm.group(1) and _heading_like(hm.group(4)):
                    confirmed.append(f"{mm.group(1)} {hm.group(4).strip()[:50]}")
                    break
        sec_rep["confirmed_missing_headings"] = confirmed
        if confirmed:
            report["reasons"].append(f"section {sec}: headings the outline missed: {confirmed}")
        if not ans:
            report["reasons"].append(f"section {sec}: no answer from Muse or the fallback")
        by_id = {c.get("id"): c for c in ans.get("chunks") or [] if isinstance(c, dict)}
        dropped_formulas = 0
        for cid, i, c in entries:
            a = by_id.get(cid) or {}
            entry = {"index": i, "section": c.get("section_title"), "why": flags.get(i, []), "action": a.get("action")}
            new = dict(c)
            action = (a.get("action") or "").lower()
            if not a:
                entry["decision"] = "no answer for this chunk: human review"
                needs.append(f"chunk {i} ({sec}): no answer")
            elif action == "drop":
                entry["decision"] = "dropped (page furniture)"
                entry["original"] = c["chunk_text"]
                report["flagged"].append(entry)
                continue
            elif action == "repair":
                fixed = strip_marks((a.get("text") or "").strip())
                sim = repair_similarity(c["chunk_text"], fixed)
                reordered = sim < REPAIR_MIN_SIMILARITY and same_words_reordered(c["chunk_text"], fixed)
                entry.update(similarity=sim, original=c["chunk_text"])
                if fixed and (sim >= REPAIR_MIN_SIMILARITY or reordered):
                    new.update(chunk_text=fixed, text=fixed, repaired_by=a.get("_model") or ans.get("_model"),
                               check_status="reordered" if reordered else "repaired")
                    entry.update(decision="repaired (lines reordered, same words)" if reordered else "repaired", repaired=fixed)
                elif not flags.get(i):
                    # code found no damage, so the original is usable; a repair that changes the text is not needed
                    entry.update(decision=f"kept original (proposed repair kept only {sim:.0%} of the letters)", proposed=fixed)
                else:
                    entry.update(decision=f"repair rejected (only {sim:.0%} of the letters kept): human review", proposed=fixed)
                    needs.append(f"chunk {i} ({sec}): repair rejected")
            elif flags.get(i) and any(f.startswith(("symbol", "words")) for f in flags[i]):
                entry.update(decision="model says ok but code found damage: human review", original=c["chunk_text"])
                needs.append(f"chunk {i} ({sec}): damage not repaired")
            final_text = new["chunk_text"]
            forms = [f for f in (a.get("formulas") or []) if isinstance(f, dict) and f.get("latex")]
            good = [f for f in forms if formula_supported(f["latex"], final_text)]
            dropped_formulas += len(forms) - len(good)
            low = final_text.lower()
            sub = (a.get("subtopic") or "").strip()
            new.update(formulas=good or None,
                       key_terms=[k for k in (a.get("key_terms") or []) if isinstance(k, str) and k.lower() in low] or None,
                       summary=(a.get("summary") or "").strip() or None,
                       figures=[f for f in (a.get("figures") or []) if isinstance(f, str) and f.replace(" ", "") in final_text.replace(" ", "")] or None,
                       enriched_by=ans.get("_model") if a else None, subtopic_name=sub or None,
                       check_status=new.get("check_status") or "ok")
            if sub.lower() in known:
                new["subtopic_id"] = known[sub.lower()]["id"]
            elif sub and sub.lower() not in proposed:
                entry["subtopic_note"] = f"subtopic '{sub}' is neither listed nor proposed; left empty"
                new["subtopic_name"] = None
            if entry.get("decision") or entry.get("subtopic_note") or flags.get(i):
                report["flagged"].append(entry)
            out.append(new)
        sec_rep.update(chunks=len(entries), formulas_dropped=dropped_formulas)
        report["sections"][sec] = sec_rep

    report["reasons"] += needs
    out.sort(key=lambda c: c["chunk_index"])   # back to book order (sections were reviewed as groups)
    for k, c in enumerate(out):
        c["chunk_index"] = k
    report["chunks_out"] = len(out)
    # which subtopic each stored chunk teaches (by an md5 of its text, the same as Postgres md5(chunk_text)), so an
    # approved proposal can be linked to exactly its chunks later
    import hashlib
    report["chunk_subtopics"] = [{"section": c.get("section_number"), "md5": hashlib.md5(c["chunk_text"].encode("utf-8")).hexdigest(),
                                  "subtopic_name": c.get("subtopic_name"), "subtopic_id": c.get("subtopic_id")} for c in out]
    report["counts"] = {"flagged": len(report["flagged"]),
                        "repaired": sum(str(e.get("decision", "")).startswith("repaired") for e in report["flagged"]),
                        "dropped": sum(str(e.get("decision", "")).startswith("dropped") for e in report["flagged"]),
                        "needs_review": len(needs),
                        "with_formulas": sum(1 for c in out if c.get("formulas")),
                        "with_subtopic": sum(1 for c in out if c.get("subtopic_id")),
                        "subtopic_proposals": sum(len(s["missing_subtopics"]) for s in report["sections"].values())}
    report["cost"]["total_usd"] = round(report["cost"].get("jev_usd", 0) + cost.get("usd", 0), 6)
    report["status"] = "needs-review" if report["reasons"] else "ok"
    return out, report


def embedding_text(chunk: Dict[str, Any]) -> str:
    """What gets embedded: the exact textbook text plus the clean formulas and key terms, so a search for
    "escape speed formula" finds the chunk even though the PDF equation came out garbled."""
    parts = [chunk["chunk_text"]]
    if chunk.get("formulas"):
        parts.append("Formulas: " + "; ".join(f"{f['latex']} ({f.get('meaning', '')})" for f in chunk["formulas"]))
    if chunk.get("key_terms"):
        parts.append("Key terms: " + ", ".join(chunk["key_terms"]))
    return "\n".join(parts)


def _data_dir() -> str:
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def save_report(chapter_id: str, report: Dict[str, Any]) -> str:
    folder = os.path.join(_data_dir(), "chunk_reports")
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{chapter_id}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    return path
