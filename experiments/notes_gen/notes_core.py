"""
Study-notes pipeline core, for any topic of any chapter (spec v1.2).

A topic config (cfg) carries everything the model needs:
    {"chapter": {...}, "topic": {"id", "number", "name"}, "source": "NCERT ... Section 2.4",
     "source_text": "...", "subtopics": [{"key", "id", "name"}], "concepts": [(key, label, subtopic_key)] | None,
     "out_path": ".../2.4.note.json", "tag": "..."}
If no concept list is given, the model defines 2–4 concepts per subtopic (the personal layer then maps student
answers by subtopic). Flow: write → check (structure, style, figure values, Jev coverage) → one repair → check.
"""

import io
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, "backend", ".env"))
from backend.services.llm_providers import get_chat_client, provider_for_model  # noqa: E402
import generate_notes as g  # noqa: E402  (JSON parsing)

PRICES = {"muse-spark-1.3-contributor": (0.10, 0.20), "gpt-6-luna": (0.10, 0.50)}
BATCH_DISCOUNT = 0.5
SETTINGS = {"meta": {"reasoning_effort": "low", "temperature": 0.4},
            "openai": {"reasoning_effort": "low", "max_completion_tokens": 32000}}
BATCH_POLL_SECONDS = 20
BATCH_MAX_WAIT = int(os.getenv("NOTES_BATCH_MAX_WAIT", str(90 * 60)))
JEV_GAP_CONFIDENCE = 0.5
SPEC = "v2"   # note_spec_v2.md (professional voice); v1.2 is the earlier conversational spec
# A finished note in the target style, shown to the model as an example (Claude-written, Biology Ch 2, Kingdom Fungi)
EXEMPLAR = os.path.join(ROOT, "frontend", "notes", "data", "chapters", "1d2be7d4-68f4-4734-9583-f72f2d553df1", "2.3.note.json")


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "part"


# ---------------------------------------------------------------------------- prompt
def figure_tools(subject: str = None) -> str:
    """The figure-tool catalog, only the tools for this subject when given ("Chemistry 1" → Chemistry)."""
    subj = (subject or "").split()[0] if subject else None
    out = subprocess.run(["node", os.path.join(HERE, "figtools.js"), "catalog"] + ([subj] if subj else []), capture_output=True, text=True,
                         encoding="utf-8", check=True).stdout
    return "\n".join("- " + json.dumps(t, ensure_ascii=False) for t in json.loads(out))


def spec_text() -> str:
    return open(os.path.join(HERE, f"note_spec_{SPEC.replace('.', '_')}.md"), encoding="utf-8").read().replace("{{FIGURE_TOOLS}}", figure_tools())


def bank_figures(chapter_id: str) -> list:
    """The chapter's figure bank (frontend/notes/data/figures/<id>.json) with each figure's part ids; [] if none."""
    if not os.path.exists(os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{chapter_id}.json")):
        return []
    out = subprocess.run(["node", os.path.join(HERE, "bankparts.js"), ROOT, chapter_id], capture_output=True, text=True,
                         encoding="utf-8", check=True).stdout
    return json.loads(out)


def drawing(f: dict) -> tuple:
    """Figures with the same drawing (an extra that re-labels a textbook figure) share this signature."""
    p = f.get("params") or {}
    if f.get("tool") == "anatomy":
        return ("anatomy", p.get("base"))
    looks = {k: v for k, v in p.items() if k not in ("labels", "highlight", "label_mode", "rename", "extras", "systole", "circuit", "insets", "flow")}
    return (f.get("tool"), json.dumps(looks, sort_keys=True))


def section_figures(bank: list, num: str) -> list:
    """The bank figures a section's note may use: its textbook figures (required) and the extras that are not the same
    drawing as one of them (a variant of the heart or the ECG is for other topics and questions, not a second copy)."""
    figs = [f for f in bank if f.get("section") == num]
    book = {drawing(f) for f in figs if f.get("book_ref")}
    return [f for f in figs if f.get("book_ref") or drawing(f) not in book]


# Per subject, a Claude-written reference note in the subject's own style (worked problems, formulas): (path, what it is).
# Subjects without one use EXEMPLAR. A topic never gets its own reference as the example.
SUBJECT_EXEMPLARS = {
    "Chemistry": (os.path.join(ROOT, "frontend", "notes", "data", "chapters", "63b0bfb0-3056-4f6a-99e3-8899694055ee", "1.9.note.json"),
                  "Chemistry Class 11, Ch 1, Section 1.9 Percentage Composition"),
}


def exemplar_for(cfg: dict = None) -> tuple:
    """(example JSON, description) for this topic's subject, or ("", "")."""
    subject = ((cfg or {}).get("chapter") or {}).get("subject") or ""
    path, what = EXEMPLAR, "Biology Class 11, Ch 2, Kingdom Fungi"
    for name, (p, w) in SUBJECT_EXEMPLARS.items():
        if subject.startswith(name) and os.path.exists(p) and not (cfg.get("out_path") and os.path.basename(cfg["out_path"]) == os.path.basename(p)
                                                                   and cfg["chapter"]["id"] in p):
            path, what = p, w
    if not os.path.exists(path):
        return "", ""
    n = json.load(open(path, encoding="utf-8"))
    return json.dumps({k: n[k] for k in ("concepts", "intro", "subtopics", "recap")}, ensure_ascii=False, separators=(",", ":")), what


def exemplar() -> str:
    return exemplar_for(None)[0]


def figures_section(cfg: dict) -> str:
    figs = cfg.get("figures") or []
    if figs:
        # a figure with an Explore version is interactive on the page; `explore` says what the student does with it and
        # what that shows, so the text teaches what is on screen rather than the printed figure
        return ("## Figures for this section (textbook figures, already drawn: copy fig_id, tool and params exactly)\n"
                "A figure with `explore` is interactive on the page, and `explore` says what the student does with it and "
                "what that shows. Write the text around it to teach that idea (the same facts the source gives), so the "
                "paragraph and the figure explain each other.\n" +
                "\n".join(json.dumps({**{k: f[k] for k in ("fig_id", "book_ref", "title", "caption", "tool", "params", "parts")},
                                      **({"explore": f["why"]} if f.get("why") else {})}, ensure_ascii=False) for f in figs))
    return ("## Figures for this section\nNo textbook figures are drawn for this section yet. Where a figure genuinely helps, "
            "add at most one per subtopic with a tool from this library: {\"type\": \"figure\", \"fig_id\": \"fig-...\", "
            "\"tool\": ..., \"params\": {...}, \"caption\": ...}. Code checks the values. Link the text to its parts.\n"
            + figure_tools(((cfg.get("chapter") or {}).get("subject")) or None))


def build_prompt(cfg: dict) -> str:
    c, t = cfg["chapter"], cfg["topic"]
    subs = "\n".join(f'- key "{s["key"]}", id "{s["id"]}", name "{s["name"]}"' for s in cfg["subtopics"])
    cons = ("## Concepts (every key must appear in `concepts`)\n" +
            "\n".join(f'- "{k}": "{label}" (belongs in subtopic "{sub}")' for k, label, sub in cfg["concepts"]) + "\n\n"
            ) if cfg.get("concepts") else ""
    ex, what = exemplar_for(cfg)
    example = (f"# Style example\n\nA note written to this spec for a DIFFERENT section ({what}). "
               f"Match its voice, structure and density. Do not copy its content.\n<<<\n{ex}\n>>>\n\n") if ex else ""
    return (f"{spec_text()}\n\n{example}# Your task\n\nWrite the note for {c['subject']} Class {c['class']}, Chapter {c['number']} "
            f"{c['name']}, topic {t['number']} {t['name']}.\n\n## Subtopics (use every one exactly once, with these keys/ids/names, "
            f"in the order the textbook teaches them)\n{subs}\n\n{cons}{figures_section(cfg)}\n\n"
            f"## Source section (text extracted from the PDF; rebuild any garbled formulas)\n<<<\n{cfg['source_text']}\n>>>\n")


def repair_prompt(body: dict, problems: list) -> str:
    return ("You wrote this study note JSON. An automatic check found the problems listed below. Fix ALL of them and "
            "return the COMPLETE corrected JSON object (same shape: concepts, intro, subtopics, recap). Keep everything "
            "that is already correct. Output ONLY the JSON.\n\nProblems:\n" + "\n".join(f"- {p}" for p in problems) +
            "\n\nThe rules you must follow:\n" + spec_text() + "\n\nYour JSON:\n" + json.dumps(body, ensure_ascii=False))


# Targeted repair: instead of re-sending and re-writing the whole note (47% of Terra's Ch 1 output tokens went to
# whole-note repairs, and rewrites brought in new slips), the model sees an outline of its note plus only the blocks the
# problems name, and returns a patch. Problems about the note's skeleton still get a whole-note repair.
WHOLE_NOTE = re.compile(r"^(subtopics must be exactly|duplicate block id|concepts is empty)")
_PATH = re.compile(r"\b(intro|subtopics)\.(\d+)(?:\.blocks\.(\d+))?")


def _snippet(b: dict) -> str:
    raw = " ".join(s for _, s in text_fields({k: v for k, v in b.items() if k not in ("id", "type", "level")}))
    return re.sub(r"\s+", " ", raw)[:110]


def patch_scope(note: dict, problems: list) -> list:
    """Ids of the blocks a patch must see in full: blocks a problem names (by id or path), and a figure a problem names
    with the two blocks on each side (linking a figure means editing the paragraphs around it)."""
    want, text = [], "\n".join(problems)
    subs = note.get("subtopics") or []
    for m in _PATH.finditer(text):   # "subtopics.0.blocks.11.params.formula", "intro.2.text"
        if m.group(1) == "intro":
            blocks, i = note.get("intro") or [], int(m.group(2))
        elif m.group(3) is not None and int(m.group(2)) < len(subs):
            blocks, i = subs[int(m.group(2))].get("blocks") or [], int(m.group(3))
        else:
            continue
        if i < len(blocks):
            want.append(blocks[i].get("id"))
    for blocks in [note.get("intro") or []] + [s.get("blocks") or [] for s in subs]:
        for i, b in enumerate(blocks):
            bid, fid = b.get("id"), b.get("fig_id") if b.get("type") == "figure" else None
            if bid and re.search(r"(?<![\w-])" + re.escape(bid) + r"(?![\w-])", text):
                want.append(bid)
            if fid and re.search(r"(?<![\w-])" + re.escape(fid) + r"(?![\w-])", text):
                want += [x.get("id") for x in blocks[max(0, i - 2):i + 3]]
    return list(dict.fromkeys(w for w in want if w))


def patch_prompt(note: dict, problems: list, cfg: dict) -> str:
    scope = set(patch_scope(note, problems))
    outline, full = [], []
    for part, blocks in [("intro", note.get("intro") or [])] + [(f'subtopic key "{s.get("key")}" ({s.get("name")})', s.get("blocks") or [])
                                                                 for s in note.get("subtopics") or []]:
        if not blocks and part == "intro":
            continue
        outline.append(part + ":")
        for b in blocks:
            outline.append(f'  - {b.get("id")} ({b.get("type")}, {b.get("level")}): {_snippet(b)}')
            if b.get("id") in scope:
                full.append(json.dumps(b, ensure_ascii=False))
    figs = any(p.startswith(("figures:", "figure block", "depth:")) for p in problems)
    return ("You wrote the study note outlined below. Automatic checks found the problems listed. Fix ONLY these problems; "
            "everything else stays exactly as it is.\n\nReturn ONLY a JSON patch object:\n"
            '{"replace": [complete block objects, each with the id of the block it replaces],\n'
            ' "insert": [{"after": "<id of an existing block, or a subtopic key to put the block first in that subtopic>", '
            '"block": {complete new block with a new unique id}}],\n'
            ' "concepts": {"<key>": {"label": "...", "block": "<block id>", "tip": "..."}} (only new or changed concepts),\n'
            ' "recap": ["..."] (only when a problem is about the recap: the whole new recap)}\n'
            "Leave out keys you do not need. A coverage problem: add the missing idea in the subtopic it belongs to, "
            "in the order of the source, either inside an existing block (replace it) or as a new block; keep the "
            "source's wording for definitions.\n\nProblems:\n" + "\n".join(f"- {p}" for p in problems) +
            "\n\nThe rules the note follows:\n" + spec_text() +
            ("\n\n" + figures_section(cfg) if figs else "") +
            "\n\nOutline of your note (block id, type, level, start of its text):\n" + "\n".join(outline) +
            ("\n\nThe blocks the problems name, in full:\n" + "\n".join(full) if full else "") + "\n")


def apply_patch(body: dict, patch: dict) -> tuple:
    """(new body, [what could not be applied]). New blocks never go after a subtopic's check block: it stays last."""
    body = json.loads(json.dumps({k: body.get(k) for k in ("concepts", "intro", "subtopics", "recap")}, ensure_ascii=False))
    body["intro"] = body.get("intro") or []
    for s in body.get("subtopics") or []:
        s["blocks"] = s.get("blocks") or []
    lists = [body["intro"]] + [s["blocks"] for s in body.get("subtopics") or []]
    where = {b.get("id"): lst for lst in lists for b in lst}
    misses = []
    for b in (patch.get("replace") or []):
        lst = where.get(b.get("id")) if isinstance(b, dict) else None
        if lst is None:
            misses.append(f"replace {b.get('id') if isinstance(b, dict) else b!r}: no such block")
            continue
        lst[[x.get("id") for x in lst].index(b["id"])] = b
    subs = {s.get("key"): s["blocks"] for s in body.get("subtopics") or []}
    for ins in (patch.get("insert") or []):
        b, after = (ins.get("block"), ins.get("after")) if isinstance(ins, dict) else (None, None)
        if not isinstance(b, dict) or not b.get("id") or b["id"] in where:
            misses.append(f"insert {after!r}: block missing or its id is taken")
            continue
        if after in subs:
            lst, i = subs[after], 0
        elif after in where:
            lst = where[after]
            i = [x.get("id") for x in lst].index(after) + 1
        else:
            misses.append(f"insert after {after!r}: no such block or subtopic")
            continue
        if lst is not body["intro"] and i == len(lst) and lst and lst[-1].get("type") == "check":
            i -= 1
        lst.insert(i, b)
        where[b["id"]] = lst
    if isinstance(patch.get("concepts"), dict):
        body["concepts"] = {**(body.get("concepts") or {}), **patch["concepts"]}
    if isinstance(patch.get("recap"), list) and patch["recap"]:
        body["recap"] = patch["recap"]
    return body, misses


# ---------------------------------------------------------------------------- checks
def structural_problems(note: dict, cfg: dict) -> list:
    problems, ids = [], set()
    blocks = list(note.get("intro") or []) + [b for s in note.get("subtopics") or [] for b in s.get("blocks") or []]
    for b in blocks:
        if b.get("id") in ids:
            problems.append(f"duplicate block id {b.get('id')}")
        ids.add(b.get("id"))
        if b.get("level") not in ("core", "more"):
            problems.append(f"{b.get('id')}: level {b.get('level')!r}")
        if b.get("type") in ("definition", "formula", "derivation", "trap") and not b.get("quick"):
            problems.append(f"{b.get('id')}: {b.get('type')} without quick")
        problems += shape_problems(b)
    got = [s.get("key") for s in note.get("subtopics") or []]
    want = [s["key"] for s in cfg["subtopics"]]
    if sorted(got) != sorted(want) or len(set(got)) != len(got):
        problems.append(f"subtopics must be exactly these keys, each once: {want} (got {got})")
    for s in note.get("subtopics") or []:
        if not any(b.get("type") == "check" for b in s.get("blocks") or []):
            problems.append(f"subtopic {s.get('key')} has no check block")
    concepts = note.get("concepts") or {}
    for k in ([c[0] for c in cfg["concepts"]] if cfg.get("concepts") else []):
        if k not in concepts:
            problems.append(f"concept {k} missing")
    if not concepts:
        problems.append("concepts is empty")
    recap = note.get("recap") or []
    if not 5 <= len(recap) <= 8:
        problems.append(f"recap must have 5-8 one-line points (has {len(recap)})")
    for k, c in concepts.items():
        if not isinstance(c, dict) or c.get("block") not in ids:
            problems.append(f"concept {k} -> unknown block {c.get('block') if isinstance(c, dict) else c}")
    return problems


def shape_problems(b: dict) -> list:
    """Fields the renderer needs for list, table and derivation blocks."""
    t, i = b.get("type"), b.get("id")
    if t == "list":
        items = b.get("items") or []
        if len(items) < 2:
            return [f"{i}: a list needs at least 2 items"]
        if b.get("style", "bullet") not in ("bullet", "number", "check"):
            return [f"{i}: list style must be bullet, number or check"]
        if any(not (x.get("text") if isinstance(x, dict) else str(x).strip()) for x in items):
            return [f"{i}: empty list item"]
    elif t == "table":
        cols, rows = b.get("columns") or [], b.get("rows") or []
        if len(cols) < 2 or not rows:
            return [f"{i}: a table needs at least 2 columns and 1 row"]
        bad = [n for n, r in enumerate(rows, 1) if not isinstance(r, list) or len(r) != len(cols)]
        if bad:
            return [f"{i}: table rows {bad} must have exactly {len(cols)} cells (one per column)"]
    elif t == "derivation":
        steps = b.get("steps") or []
        if len(steps) < 2 or not b.get("result"):
            return [f"{i}: a derivation needs at least 2 steps and a result"]
        if any(not isinstance(s, dict) or not s.get("latex") or not s.get("why") for s in steps):
            return [f"{i}: every derivation step needs latex and why"]
    return []


def figure_problems(note_path: str) -> list:
    out = subprocess.run(["node", os.path.join(HERE, "figtools.js"), "check", note_path], capture_output=True, text=True,
                         encoding="utf-8").stdout or "[]"
    return [f"figure block {x['block']} ({x['tool']}): {'; '.join(x['errors'])}" for x in json.loads(out)]


def style_problems(note: dict) -> list:
    probs = []
    for s in note.get("subtopics") or []:
        blocks = s.get("blocks") or []
        text = json.dumps(blocks, ensure_ascii=False)
        name = s.get("key")
        if "==" not in text:
            probs.append(f"style: subtopic {name}: add at least one ==highlight== on the most important phrase")
        if not re.search(r"__[^_]+__", text):
            probs.append(f"style: subtopic {name}: add at least one __underline__")
        if "**" not in text:
            probs.append(f"style: subtopic {name}: bold the **key terms**")
        if not any(b.get("type") == "topper" for b in blocks):
            probs.append(f"style: subtopic {name}: add one topper block (level more) with a loose 75%-student `average` answer")
        if not any(b.get("type") == "trap" for b in blocks):
            probs.append(f"style: subtopic {name}: add at least one trap block from a real exam mistake")
        figs = [b.get("fig_id") or b.get("template") for b in blocks if b.get("type") == "figure"]
        if figs and not any("{{" + f + "." in text for f in figs if f):
            probs.append(f"style: subtopic {name}: link a paragraph to its figure with {{{{fig_id.part|words}}}}")
        core = [b for b in blocks if b.get("level") == "core" and b.get("type") == "para"]
        if core and not any(re.search(r"\b(you|your|See,|Think|Imagine|Now here|no\?|right\?)\b", b.get("text", "")) for b in core):
            probs.append(f"style: subtopic {name}: core paragraphs read like a textbook; talk to the student as in the voice examples")
    return probs


# Maths typed as plain text ("v0²/2|a|", "F = G m1 m2 / r squared") shows raw on the page and in figures; it must be
# $...$ LaTeX in every field. Checked outside $...$ only; `latex` fields and figure function expressions are skipped.
PLAIN_MATH = re.compile(r"[²³¹⁰⁻½¼¾√∫∝≠≤≥θ]|Δ\s?[A-Za-z]|\b[A-Za-z]\d{1,2}\b|[A-Za-z0-9)]\^|\b[A-Za-z]_[A-Za-z0-9{]|\\[A-Za-z]{2,}")
_SKIP_KEYS = {"id", "type", "level", "fig_id", "tool", "key", "block", "concepts", "latex", "result", "style", "answer",
              "fn", "expr", "color", "base", "template", "label_mode", "kind", "anchor", "part", "parts"}
_MATH_SPAN = re.compile(r"\$\$[\s\S]+?\$\$|\$[^$]+?\$")


def text_fields(x, path=()):
    """(path, string) for every student-visible string in a note body (concepts, intro, subtopics, recap)."""
    if isinstance(x, dict):
        for k, v in x.items():
            if k in _SKIP_KEYS or (k == "steps" and isinstance(v, list) and v and isinstance(v[0], dict)):
                if k == "steps":   # derivation steps: only the reason is text
                    for i, s in enumerate(v):
                        if isinstance(s.get("why"), str):
                            yield path + (k, i, "why"), s["why"]
                continue
            yield from text_fields(v, path + (k,))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from text_fields(v, path + (i,))
    elif isinstance(x, str):
        yield path, x


def plain_math_fields(note: dict) -> list:
    body = {k: note.get(k) for k in ("concepts", "intro", "subtopics", "recap")}
    # figure-link ids ({{mom-vec.p1|words}}) are not maths
    out = []
    for p, s in text_fields(body):
        # a formula's symbol list is drawn as maths by the page ($sym$), and slider names are never shown as text
        if "controls" in p or (len(p) >= 3 and p[-3] == "where" and p[-1] == 0):
            continue
        # figure code, not text: a scene object's position formula x(t), a parametric curve's [x(s), y(s)]
        if ("scene" in p and p[-1] == "x") or (len(p) >= 2 and p[-2] == "xy"):
            continue
        if "params" in p and p[-1] == "formula":   # a tool's formula setting ("H2" for the molecule tool) is a value, not text
            continue
        if "see" in p and p[-1] == "unit":   # an explainer's unit ("cm^3") is data the tool typesets itself
            continue
        if "see" in p and any(k in p for k in CHEM_SEE_KEYS):   # formulas and equations a chemistry explainer typesets
            continue
        t = re.sub(r"\{\{[\w-]+\.[\w-]+\|", " ", _MATH_SPAN.sub(" ", s))
        if "params" in p:   # figure labels may use the library's "O_2" subscript shorthand
            t = re.sub(r"[A-Za-z]_\{?\w+\}?", " ", t)
        if PLAIN_MATH.search(t):
            out.append((p, s))
    return out


def math_problems(note: dict) -> list:
    out = []
    for p, s in plain_math_fields(note):
        where = ".".join(str(x) for x in p)
        out.append(f"style: maths outside $...$ in {where}: \"{s[:90]}\" (write every symbol, subscript, power and fraction "
                   f"as LaTeX inside $...$, also in quick lines, options, why, steps, captions, names, hooks and figure labels)")
    return out


import threading  # noqa: E402

_JEV_LOCK = threading.Lock()  # the Jev SDK crashed (Windows access violation) when topics ran it in parallel


def coverage_verdicts(note: dict, source_text: str):
    """Jev: every source statement vs the note. Returns (statements, answers)."""
    with _JEV_LOCK:
        return _coverage_verdicts(note, source_text)


def _coverage_verdicts(note: dict, source_text: str):
    from typesafe_sdk import Choice
    import verify_notes as v
    statements = v.source_statements(source_text)
    note_text = {b["id"]: v.flatten(b) for _, b in v.blocks_of(note) if b.get("id")}
    qs = {f"s{i:02d}": Choice(
        instructions=f"The study note (`note`) was written from a textbook section. How does the note deal with textbook statement `statements.s{i:02d}`?",
        criteria={"covered": "The note states or clearly explains the same idea correctly",
                  "partly": "The note touches the idea but leaves out an important part of it",
                  "missing": "The note does not mention this idea at all",
                  "contradicted": "The note says something that disagrees with this statement"}) for i in range(len(statements))}
    ans = v.Jev().ask("notes coverage", {"note": note_text, "statements": {f"s{i:02d}": s for i, s in enumerate(statements)}}, qs)
    return statements, ans


def coverage_problems(note: dict, cfg: dict) -> list:
    if os.getenv("NOTES_JEV_IN_LOOP", "1") != "1":
        return []
    try:
        statements, ans = coverage_verdicts(note, cfg["source_text"])
    except Exception as e:  # Jev down must not block notes
        print(f"   Jev coverage skipped: {e}", flush=True)
        return []
    import keyword_check as kc
    text = set(kc.stem(w) for w in kc.note_text(note).split())
    out = []
    for k, a in ans.items():
        s = statements[int(k[1:])]
        if a.choice == "covered" or a.confidence < JEV_GAP_CONFIDENCE or SIGNPOST.search(s):
            continue
        # "missing" with nearly every content word of the statement in the note is Jev misreading a reworded sentence
        # (most of Terra's Ch 1 "missing" flags); asking the model to add it again only duplicates it
        words = {kc.stem(w) for w in kc.norm(s).split() if len(w) >= 4 and w not in kc.STOP}
        if a.choice == "missing" and len(words) >= 4 and len(words & text) >= 0.9 * len(words):
            continue
        out.append(f"coverage: the note {'CONTRADICTS' if a.choice == 'contradicted' else 'does not fully cover'} this NCERT "
                   f"statement; cover it in the right subtopic: \"{s[:600]}\"")
    return out


# Book sentences that only steer the reader ("Let us start with…", "We will get the answer…", a rhetorical question):
# a note that "covers" them gains a filler line, so they are not demanded.
SIGNPOST = re.compile(r"^\W*(Let us|Let's|We will|We shall|You can think|You may (be|have)|You have (already )?(learnt|studied)|"
                      r"In this (unit|chapter|section))\b|\?\W*$", re.I)


CHATTY = re.compile(r"^\s*(See|Now|Let's|Let us|Imagine|Think|So,|You know|Okay|Well)\b", re.I)


def _blocks(note):
    for b in note.get("intro") or []:
        yield "intro", b
    for s in note.get("subtopics") or []:
        for b in s.get("blocks") or []:
            yield s.get("key"), b


def _plain_label(x):
    """Figure params with label markup removed: the spec asks for $O_2$ where the bank wrote O_2; both draw the same."""
    if isinstance(x, dict):
        return {k: _plain_label(v) for k, v in x.items()}
    if isinstance(x, list):
        return [_plain_label(v) for v in x]
    if isinstance(x, str):
        s = re.sub(r"\\text\{([^}]*)\}", r"\1", x).replace("$", "").replace("\\%", "%").replace("\\", "")
        return re.sub(r"\s+", " ", s).strip()
    return x


def v2_problems(note: dict, figs: list) -> list:
    """Spec v2: structure per subtopic, no conversational openers, textbook figures placed as given and referred to."""
    probs, by_id, answers = [], {f["fig_id"]: f for f in figs or []}, []
    for s in note.get("subtopics") or []:
        blocks = s.get("blocks") or []
        if not any(b.get("type") in ("list", "table") for b in blocks):
            probs.append(f"style: subtopic {s.get('key')}: add at least one list or table")
        for b in blocks:
            if b.get("type") == "para" and CHATTY.search(b.get("text", "")):
                probs.append(f"style: block {b.get('id')}: remove the conversational opener; state the fact directly")
            if b.get("type") == "check":
                answers += [q.get("answer") for q in b.get("questions") or []]
    placed = {b.get("fig_id"): b for _, b in _blocks(note) if b.get("type") == "figure"}
    for fid, b in placed.items():
        # an upgrade in the note (extra labels, highlights, a drawn extra) is fine; a different drawing is not
        if fid in by_id and (b.get("tool") != by_id[fid]["tool"] or drawing(b) != drawing(by_id[fid])):
            probs.append(f"figures: {fid}: copy tool and params exactly as given")
    for fid, f in by_id.items():
        if fid not in placed and f.get("book_ref"):
            probs.append(f"figures: {fid}: place this textbook figure in the subtopic it illustrates")
    text = json.dumps({k: note.get(k) for k in ("intro", "subtopics")}, ensure_ascii=False)
    linked = {f for f, _ in re.findall(r"\{\{([\w-]+)\.([\w-]+)\|", text)}
    for fid, b in placed.items():
        if b.get("tool") == "table":   # a table of values has rows, not parts a sentence would name
            continue
        if not any(f == fid or f.startswith(fid + "-") for f in linked):
            probs.append(f"figures: {fid}: no text refers to this figure; link the words that name its parts "
                         f"with {{{{{fid}.<part>|words}}}}")
    return probs


NARRATE = re.compile(r"\b(bar|box|row|column|panel)s? (is|are|lies|shows|lists|gives)\b|\bpoint lies\b|\bin the (\w+ )?(figure|diagram|graph|nesting|ladder|grid)\b|\b(nesting|table head|ladder|grid|figure|diagram) (shows|lists|holds)\b", re.I)


def completeness_problems(note: dict, cfg: dict) -> list:
    """The note must replace the textbook: one copy of each drawing, every labelled part explained and linked, no
    sentences that describe the picture instead of teaching, every keyword the book prints in bold or italics."""
    import keyword_check as kc
    probs, seen = [], {}
    for _, b in _blocks(note):
        if b.get("type") == "figure":
            d = drawing(b)
            if d in seen:
                probs.append(f"figures: {b.get('fig_id')} is the same drawing as {seen[d]}: keep one figure and link all the words to it")
            seen.setdefault(d, b.get("fig_id"))
        elif b.get("type") in ("para", "list", "definition", "trap", "tip"):
            txt = json.dumps({k: b.get(k) for k in ("text", "items")}, ensure_ascii=False)
            if NARRATE.search(re.sub(r"\{\{[^|}]*\|", "", txt)):
                probs.append(f"style: block {b.get('id')}: it describes the picture; state the fact itself and link its words to the figure")
    try:
        for fig, part, label, linked, _ in kc.labelled_parts(note):
            if not linked:
                probs.append(f"figures: {fig}: the label '{label}' is never explained; name it in the text and link it as {{{{{fig}.{part}|...}}}}")
    except Exception as e:   # node missing must not block notes
        print(f"   label check skipped: {e}", flush=True)
    try:
        chapter_id = os.path.basename(os.path.dirname(cfg["out_path"]))
        src, text = kc.norm(cfg.get("source_text", "")), kc.note_text(note)
        title = set(kc.norm(cfg["chapter"].get("name", "")).split())
        # a source extracted with the book's own **bold** / *italic* marks gives this section's keywords exactly; the
        # chapter-wide PDF list also flags ordinary words ("compound", "average") wherever they occur
        own = section_terms(cfg.get("source_text", ""))
        for term in (own if own is not None else kc.cached_terms(chapter_id)):
            if set(kc.norm(term).split()) <= title:   # the running page header, not a keyword
                continue
            if kc.norm(term) in src and not kc.phrase_in(term, text):
                probs.append(f"coverage: the book prints '{term}' as a keyword in this section; use it and explain it")
    except Exception as e:
        print(f"   keyword check skipped: {e}", flush=True)
    return probs


_BOLD = re.compile(r"\*\*(.+?)\*\*")
_ITALIC = re.compile(r"(?<![*\w])\*(?!\*)([^*\n]+?)(?<!\*)\*(?![*\w])")
_SCAFFOLD = re.compile(r"^(Problem|Solution|Step|Answer|Example|Note|Fig|Figure|Table|Objectives)\b", re.I)


def section_terms(source: str):
    """The terms a section's source prints in bold or italics, or None when the source has no such marks. Left out:
    a mark that fills its whole line (headings, a quotation and its author), worked-problem scaffolding, sentences."""
    if "**" not in source and not _ITALIC.search(source):
        return None
    terms = []
    for line in source.splitlines():
        whole = line.strip()
        for rx in (_BOLD, _ITALIC):
            for m in rx.finditer(line):
                t = re.sub(r"\s+", " ", m.group(1)).strip(" .,;:()‘’'\"–-")
                if (m.group(0) == whole or whole.startswith(m.group(0)) and len(m.group(0)) > 0.8 * len(whole)
                        or _SCAFFOLD.match(t) or len(t.split()) > 6 or len(re.sub(r"[^A-Za-z]", "", t)) < 3 or "$" in t
                        or t.split()[-1].lower() in ("or", "and", "the", "of", "a", "to", "in")):   # a broken-off fragment
                    continue
                for part in re.split(r",\s*|\s+or\s+", t) if rx is _ITALIC else [t]:   # *Rasayan Shastra, Rastantra*
                    if len(re.sub(r"[^A-Za-z]", "", part)) >= 3 and part not in terms:
                        terms.append(part)
    return terms


def depth_problems(note: dict, cfg: dict) -> list:
    """What code can enforce of a hand-written note's depth: an explain prompt to practise in words, and figures whose
    parts the text actually walks through. (Length and counting 'because' do not measure depth: Claude's own Bio Ch 2
    notes are short and precise, so those rules would only make the model pad.)"""
    probs, parts = [], {f["fig_id"]: f.get("parts") or [] for f in cfg.get("figures") or []}
    for s in note.get("subtopics") or []:
        blocks, key = s.get("blocks") or [], s.get("key")
        chk = next((b for b in blocks if b.get("type") == "check"), None)
        if chk is not None and not (chk.get("explain") or {}).get("prompt"):
            probs.append(f"depth: subtopic {key}: the check block needs an `explain` prompt with key_points (the student "
                         f"answers in words)")
        raw = json.dumps(blocks, ensure_ascii=False)
        for b in blocks:
            fid = b.get("fig_id") if b.get("type") == "figure" else None
            ps = [p for p in parts.get(fid, []) if p not in ("head",)]
            if fid and len(ps) >= 3:
                linked = {m for m in re.findall(r"\{\{" + re.escape(fid) + r"(?:-[\w]+)?\.([\w-]+)\|", json.dumps(note, ensure_ascii=False))}
                if len(linked) < min(4, len(ps)):
                    probs.append(f"depth: {fid}: the text links only {len(linked)} of its parts; walk the student through "
                                 f"the figure by linking each part where the text names it ({', '.join(ps[:12])})")
    return probs


CHEM_SEE = {"equation", "mole_bridge", "limiting", "formula_mass", "empirical", "electron_fill", "reaction_particles"}
CHEM_SEE_KEYS = ("equation", "formula", "given", "find", "amounts", "composition", "element", "masses", "order")
SEE_TYPES = {"word_roots", "timeline", "part_whole", "sort", "step_through", "unit_chain", "scale", "compare", "mnemonic",
             "faded", "spot_mistake"} | CHEM_SEE
_NUM = re.compile(r"\d+(?:\.\d+)?")


def _chem_see_problems(t: str, d: dict) -> list:
    """The chemistry explainers compute everything from formulas; check that code can read them and that the numbers
    a model may add for the record ("expect") agree with what the page will show."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "chem"))
    import chem_formula as cf
    try:
        if t == "electron_fill":
            el = d.get("element")
            if not (isinstance(el, int) and 1 <= el <= 118) and el not in cf.elements():
                return [f"electron_fill: unknown element {el!r}"]
            return []
        if t == "formula_mass":
            m = cf.molar_mass(d["formula"], d.get("masses"))
            exp = d.get("expect")
            return [f"formula_mass: {d['formula']} gives {m:.4g}, not {exp}"] if exp and abs(m - float(exp)) > 0.01 * m else []
        if t == "empirical":
            comp = d.get("composition") or []
            if len(comp) < 2 or abs(sum(float(c["percent"]) for c in comp) - 100) > 1.5:
                return [f"empirical: 2+ elements whose percentages add to about 100 (now {sum(float(c.get('percent', 0)) for c in comp):.4g})"]
            r = cf.empirical(comp, d.get("masses"))
            exp = d.get("expect")
            if exp and exp.replace(" ", "") not in (r["formula"],):
                n = round(float(d["molar_mass"]) / r["mass"]) if d.get("molar_mass") else 0
                mol = "".join(c["el"] + (str(w * n) if w * n > 1 else "") for c, w in zip(comp, r["whole"])) if n else ""
                if exp.replace(" ", "") != mol:
                    return [f"empirical: the data give {r['formula']}{f' / {mol}' if mol else ''}, not {exp}"]
            return []
        eq = cf.equation(d["equation"])
        sp = [s["formula"] for s in eq["reactants"] + eq["products"]]
        if t == "reaction_particles":
            n = sum(c * sum(v for k, v in s["atoms"].items() if k != "+") for c, s in zip(eq["coefficients"], eq["reactants"]))
            return [f"reaction_particles: {n} atoms is too many to draw (max 60)"] if n > 60 else []
        if t == "mole_bridge":
            g, f = d.get("given") or {}, d.get("find") or {}
            probs = [f"mole_bridge: {x.get('formula')} is not in the equation" for x in (g, f) if x.get("formula") not in sp]
            probs += [f"mole_bridge: unit must be g, mol, particles or L, not {x.get('unit')!r}" for x in (g, f) if x.get("unit") not in ("g", "mol", "particles", "L")]
            if not isinstance(g.get("amount"), (int, float)) or g["amount"] <= 0:
                probs.append("mole_bridge: given.amount must be a positive number")
            return probs
        if t == "limiting":
            am = d.get("amounts") or []
            reac = [s["formula"] for s in eq["reactants"]]
            probs = [f"limiting: {a.get('formula')} is not a reactant" for a in am if a.get("formula") not in reac]
            if len(am) < 2:
                probs.append("limiting: give amounts of 2+ reactants")
            probs += [f"limiting: unit must be g, kg, mol, molecules, particles or L, not {a.get('unit')!r}" for a in am
                      if a.get("unit") not in ("g", "kg", "mol", "molecules", "particles", "L")]
            return probs
        return []
    except (KeyError, TypeError, ValueError) as e:
        return [f"{t}: {e}"]


def _learn_see_problems(t: str, d: dict) -> list:
    if t == "faded":
        steps = d.get("steps") or []
        if len(steps) < 2 or any(not s.get("show") or not s.get("say") for s in steps) or not d.get("problem"):
            return ["faded: a problem and 2+ steps, each with show and say"]
        asks = [s["ask"] for s in steps if s.get("ask")]
        if not asks:
            return ["faded: at least one step must ask the student (ask: {choices, answer})"]
        if steps[0].get("ask"):
            return ["faded: show the first step worked; ask from a later step"]
        bad = [a for a in asks if len(a.get("choices") or []) < 2 or not isinstance(a.get("answer"), int)
               or not 0 <= a["answer"] < len(a["choices"])]
        return ["faded: each ask needs 2+ choices and answer = the index of the right one"] if bad else []
    if t == "spot_mistake":
        lines = d.get("lines") or []
        if len(lines) < 3 or not isinstance(d.get("wrong"), int) or not 0 <= d["wrong"] < len(lines) or not d.get("why") or not d.get("fix"):
            return ["spot_mistake: problem, 3+ lines, wrong = index of the wrong line, why and fix"]
    return []


def _unit_counts(u) -> dict:
    """'g mol^-1' → {'g': 1, 'mol': -1}; 'cm^3' stays one token (it cancels only against cm^3, as the page draws it),
    and 'cm^-3' is that token below the line: {'cm^3': -1}, the same pairing explainers.js uses."""
    out = {}
    for t in str(u or "").split():
        m = re.match(r"^(.+?)\^(-?\d+)$", t)
        if m and int(m.group(2)) < 0:
            p = -int(m.group(2))
            name, p = (m.group(1) if p == 1 else f"{m.group(1)}^{p}"), -1
        else:
            name, p = t, 1
        out[name] = out.get(name, 0) + p
    return {k: v for k, v in out.items() if v}


def _unit_chain_problems(d: dict) -> list:
    try:
        start, fs, res = d["start"], d.get("factors") or [], d["result"]
        if not fs:
            return ["unit_chain needs at least one factor"]
        units = dict(_unit_counts(start["unit"]))
        value = float(start["value"])
        for f in fs:
            for k, v in _unit_counts(f["num"]["unit"]).items():
                units[k] = units.get(k, 0) + v
            for k, v in _unit_counts(f["den"]["unit"]).items():
                units[k] = units.get(k, 0) - v
            value *= float(f["num"]["value"]) / float(f["den"]["value"])
        units = {k: v for k, v in units.items() if v}
        probs = []
        if units != _unit_counts(res["unit"]):
            probs.append(f"unit_chain: the units cancel to {units or 'nothing'}, not to '{res['unit']}'")
        if abs(value - float(res["value"])) > 5e-3 * max(abs(value), 1e-300):
            probs.append(f"unit_chain: the factors give {value:.6g}, not {res['value']}")
        return probs
    except (KeyError, TypeError, ValueError, ZeroDivisionError) as e:
        return [f"unit_chain: needs start, factors [{{num, den}}] and result, each {{value, unit}} ({e})"]


def engine_see_problems(items: list) -> list:
    """Checks that need the page's own engine (frontend/notes/math-quantity.js, run in Node by seetools.js): for
    unit_chain, every factor is one (top and bottom the same amount) and start and result are the same quantity.
    items: [{type, data}] → one problem list per item. Without Node the check fails loudly instead of passing."""
    if not items:
        return []
    try:
        out = subprocess.run(["node", os.path.join(HERE, "seetools.js"), "check", "-"], input=json.dumps(items, ensure_ascii=False),
                             capture_output=True, text=True, encoding="utf-8", timeout=60)
        if out.returncode != 0:
            raise RuntimeError(out.stderr.strip()[:300])
        return json.loads(out.stdout)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as e:
        return [[f"{it.get('type')}: could not run the quantity engine (node seetools.js): {e}"] for it in items]


def see_problems(note: dict, source_text: str = "") -> list:
    """The "See it" explainers (frontend/notes/explainers.js) carry data a model may write; code checks what it can:
    the word's pieces spell the word, years are in order and printed in the source, per cent bars add to 100, every
    sort item names a real group. Facts code cannot check (a root's meaning) are for the reviewer or Jev."""
    probs, src, engine = [], (source_text or "").replace(",", ""), []
    src_years = set(int(x) for x in re.findall(r"\b\d{3,4}\b", src))
    for _, b in _blocks(note):
        for k, v in enumerate(b.get("see") or []):
            where, t, d = f"see {b.get('id')}[{k}]", (v or {}).get("type"), (v or {}).get("data") or {}
            if t not in SEE_TYPES:
                probs.append(f"{where}: type must be one of {sorted(SEE_TYPES)}")
                continue
            if t in CHEM_SEE:
                probs += [f"{where}: {p}" for p in _chem_see_problems(t, d)]
            elif t in ("faded", "spot_mistake"):
                probs += [f"{where}: {p}" for p in _learn_see_problems(t, d)]
            if t == "word_roots":
                parts = d.get("parts") or []
                if len(parts) < 2 or any(not p.get("piece") or not p.get("meaning") for p in parts):
                    probs.append(f"{where}: word_roots needs 2+ parts, each with piece and meaning")
                elif "".join(p["piece"] for p in parts).lower().replace("-", "") != str(d.get("word", "")).lower().replace("-", ""):
                    probs.append(f"{where}: the pieces {[p['piece'] for p in parts]} must spell '{d.get('word')}' exactly")
            elif t == "timeline":
                ev = d.get("events") or []
                years = [e.get("year") for e in ev]
                if len(ev) < 3 or any(not isinstance(y, int) for y in years):
                    probs.append(f"{where}: a timeline needs 3+ events with integer years (negative = BCE)")
                elif years != sorted(years):
                    probs.append(f"{where}: events must be in time order")
                elif src:
                    # BCE dates and centuries ("approx": "sixth century CE") are not plain years in the text; a year the
                    # reviewer added on purpose carries "outside_source"; one from another section names it ("from": "1.5")
                    missing = [e["year"] for e in ev if abs(e["year"]) not in src_years and e["year"] >= 0
                               and not e.get("approx") and not e.get("outside_source") and not e.get("from")]
                    if missing:
                        probs.append(f"{where}: years {missing} are not printed in the source")
            elif t == "part_whole":
                bars = d.get("bars") or []
                if not bars or any(len(bar.get("parts") or []) < 1 for bar in bars):
                    probs.append(f"{where}: part_whole needs bars with parts")
                    continue
                for bar in bars:
                    vals = [p.get("value") for p in bar["parts"]]
                    if any(not isinstance(x, (int, float)) or x < 0 for x in vals):
                        probs.append(f"{where}: bar '{bar.get('label')}': values must be non-negative numbers")
                    elif d.get("unit") == "%" and abs(sum(vals) - 100) > 0.5:
                        probs.append(f"{where}: bar '{bar.get('label')}' adds to {round(sum(vals), 3)}%, not 100%")
                if d.get("compare") and not all(any(p.get("label") == d["compare"] for p in bar["parts"]) for bar in bars):
                    probs.append(f"{where}: compare '{d['compare']}' must be a part of every bar")
            elif t == "sort":
                bins = {x.get("id") for x in d.get("bins") or []}
                items = d.get("items") or []
                if len(bins) < 2 or len(items) < 4:
                    probs.append(f"{where}: sort needs 2+ bins and 4+ items")
                elif any(it.get("bin") not in bins for it in items):
                    probs.append(f"{where}: every item's bin must be one of {sorted(bins)}")
                elif len({it.get("bin") for it in items}) < 2:
                    probs.append(f"{where}: items must use at least 2 bins")
            elif t == "step_through":
                steps = d.get("steps") or []
                if len(steps) < 2 or any(not s.get("show") or not s.get("say") for s in steps):
                    probs.append(f"{where}: step_through needs 2+ steps, each with show and say")
            elif t == "unit_chain":
                probs += [f"{where}: {p}" for p in _unit_chain_problems(d)]
                engine.append((where, t, d))
            elif t == "scale":
                items = d.get("items") or []
                if len(items) < 3 or any(not isinstance(x.get("value"), (int, float)) or x["value"] <= 0 for x in items):
                    probs.append(f"{where}: scale needs 3+ items with positive numeric values")
            elif t == "compare":
                if not d.get("a") or not d.get("b") or not d.get("only_a") or not d.get("only_b") \
                        or len(d.get("only_a", [])) + len(d.get("both", [])) + len(d.get("only_b", [])) < 4:
                    probs.append(f"{where}: compare needs a, b, at least one only_a and only_b, and 4+ points in all")
            elif t == "mnemonic":
                items = d.get("items") or []
                if len(items) < 3:
                    probs.append(f"{where}: a mnemonic needs 3+ items")
                bad = [x.get("word") for x in items
                       if not x.get("word") or not x.get("stands_for")
                       or x["word"][0].lower() != re.sub(r"^[\W\d_]+", "", re.sub(r"\$[^$]*\$", "", str(x["stands_for"])))[:1].lower()]
                if bad:
                    probs.append(f"{where}: each word must start with the first letter of what it stands for: {bad}")
    for (where, t, _), ps in zip(engine, engine_see_problems([{"type": t, "data": d} for _, t, d in engine])):
        probs += [f"{where}: {t}: {p}" for p in ps]
    return probs


def check(note: dict, path: str, cfg: dict) -> list:
    return (structural_problems(note, cfg) + figure_problems(path) + math_problems(note) + see_problems(note, cfg.get("source_text", ""))
            + v2_problems(note, cfg.get("figures") or []) + completeness_problems(note, cfg) + depth_problems(note, cfg)
            + coverage_problems(note, cfg))


def is_structural(p: str) -> bool:
    return (not p.startswith(("style:", "coverage:", "recap ", "figures:", "depth:")) and "without quick" not in p and ": level" not in p)


# ---------------------------------------------------------------------------- code fixes after every model write
# Things a model gets wrong often and code can fix exactly, for free, instead of spending a repair round.
_POST_SKIP = {"id", "type", "level", "fig_id", "tool", "key", "block", "concepts", "latex", "result", "style", "answer", "params"}
CHEM = [("pCO2", "pCO_2"), ("pO2", "pO_2"), ("H2CO3", "H_2CO_3"), ("HCO3-", "HCO_3^-"), ("HCO3−", "HCO_3^-"), ("HCO3", "HCO_3^-"),
        ("H2O", "H_2O"), ("CO2", "CO_2"), ("O2", "O_2"), ("N2", "N_2"), ("NH3", "NH_3"), ("CH4", "CH_4"), ("SO2", "SO_2"),
        ("H+", "H^+")]
_CHEM_RE = re.compile(r"(?<![\w$\\{|.-])(" + "|".join(re.escape(a) for a, _ in CHEM) + r")(?![\w])")
_PROTECT = re.compile(r"\$\$[\s\S]+?\$\$|\$[^$]+?\$|\{\{[\w-]+\.[\w-]+\|")


def map_strings(x, fn, skip=_POST_SKIP):
    if isinstance(x, dict):
        return {k: (v if k in skip else map_strings(v, fn, skip)) for k, v in x.items()}
    if isinstance(x, list):
        return [map_strings(v, fn, skip) for v in x]
    return fn(x) if isinstance(x, str) else x


def _outside(s: str, fn) -> str:
    """Apply fn to the parts of s outside $...$ maths and figure-link heads."""
    out, last = [], 0
    for m in _PROTECT.finditer(s):
        out.append(fn(s[last:m.start()]))
        out.append(m.group(0))
        last = m.end()
    out.append(fn(s[last:]))
    return "".join(out)


def wrap_chem(note: dict) -> dict:
    """CO2, O2, H+, HCO3- ... typed as text → $CO_2$, $O_2$, $H^+$, $HCO_3^-$ (the commonest leftover in Muse drafts)."""
    rep = dict(CHEM)

    def fix(s: str) -> str:
        s = close_dollars(s)
        return _outside(s, lambda t: _CHEM_RE.sub(lambda m: f"${rep[m.group(1)]}$", t))
    skip = _POST_SKIP - {"concepts"}   # concept labels and tips are shown to students too
    out = {**note, **{k: map_strings(note.get(k), fix, skip) for k in ("concepts", "intro", "subtopics", "recap") if k in note}}
    # the chemistry explainers read plain formulas ("CH4 + 2O2 -> CO2"): keep their data as written
    for (_, b0), (_, b1) in zip(_blocks(note), _blocks(out)):
        for v0, v1 in zip(b0.get("see") or [], b1.get("see") or []):
            if isinstance(v0, dict) and v0.get("type") in CHEM_SEE:
                v1["data"] = v0.get("data")
    return out


def close_dollars(s: str) -> str:
    """'**$O_2**' (bold closed before the maths) → '**$O_2$**'; only when the string has an unmatched $."""
    if s.count("$") % 2 == 0:
        return s
    return re.sub(r"(?<!\$)\$([^$\s*]{1,30})\*\*(?!\$)", r"$\1$**", s, count=1)


_SELF_REF = re.compile(r"\b(all|none|both)\b.*\b(above|these|of them)\b|\bboth\b|\b[a-d]\s+and\s+[a-d]\b|\boption\s*\(?[a-d]\)?", re.I)


def balance_answers(note: dict) -> dict:
    """Spread correct options over positions a-d (models favour b and c). Skips questions whose options refer to each other."""
    i = 0
    for _, b in _blocks(note):
        if b.get("type") != "check":
            continue
        for q in b.get("questions") or []:
            opts, ans = q.get("options") or [], q.get("answer")
            if len(opts) != 4 or not isinstance(ans, int) or not 0 <= ans < 4 or any(_SELF_REF.search(str(o)) for o in opts) \
                    or _SELF_REF.search(str(q.get("why", ""))):
                continue
            target = (i * 3 + len(note.get("id", ""))) % 4      # deterministic, cycles through all four positions
            i += 1
            if target != ans:
                opts[target], opts[ans] = opts[ans], opts[target]
                q["answer"] = target
    return note


_LINK_PROTECT = re.compile(r"\$\$[\s\S]+?\$\$|\$[^$]+?\$|\{\{.+?\}\}|(?<!\*)\*(?!\*)[^*]+?(?<!\*)\*(?!\*)")
GENERIC_PARTS = {"cell", "cells", "air", "head", "curve", "opening", "vessel", "cavity", "row", "rows", "group", "line", "point"}


def figure_parts(note: dict) -> dict:
    out = subprocess.run(["node", os.path.join(HERE, "figtools.js"), "parts", "-"], input=json.dumps(note, ensure_ascii=False),
                         capture_output=True, text=True, encoding="utf-8")
    try:
        return json.loads(out.stdout or "{}")
    except ValueError:
        return {}


def autolink(note: dict, parts: dict = None, per_block: int = 3) -> dict:
    """Link the first mention of each figure part in each block to the figure: {{fig.part|words}}.
    Only figures placed in the same subtopic: a common word in another subtopic ("RNA" in viroids) is not that figure's part.
    Never inside $maths$, existing links or *italic* scientific names (*Plasmodium* is not a slime mould's plasmodium)."""
    parts = figure_parts(note) if parts is None else parts
    if not parts:
        return note
    fig_sub = {}   # figure id -> subtopic key it sits in
    for key, b in _blocks(note):
        for f in (parts.get(b.get("id")) or {}):
            fig_sub[f] = key
    names = []     # (name, figure, part), longest names first
    for figs in parts.values():
        for f, ps in figs.items():
            for part, ns in ps.items():
                for n in ns:
                    n = n.strip()
                    if 3 <= len(n) <= 40 and len(n.split()) <= 4 and n.lower() not in GENERIC_PARTS and not n.isdigit():
                        names.append((n, f, part))
    # a name two figures of one subtopic share ("atoms" in the H2 figure and in the water/CO2 figure) cannot say which
    # figure a sentence means: Ch 1 §1.2 got sodium's atoms linked to the water molecule. Those links stay the model's.
    owners = {}
    for n, f, part in names:
        owners.setdefault((n.lower(), fig_sub.get(f)), set()).add(f)
    names = [x for x in names if len(owners[(x[0].lower(), fig_sub.get(x[1]))]) == 1]
    names.sort(key=lambda x: -len(x[0]))
    pats = [(re.compile(r"(?<![\w-])(" + re.escape(n) + r")(s|es)?(?![\w-])", re.I), f, part) for n, f, part in names]
    used_in_sub = set()

    def link_text(s: str, key: str, done: set, budget: list) -> str:
        for rx, f, part in pats:
            if budget[0] <= 0:
                break
            if (f, part) in done or fig_sub.get(f) != key:
                continue
            prot = [(m.start(), m.end()) for m in _LINK_PROTECT.finditer(s)]
            for m in rx.finditer(s):
                if any(a <= m.start() < b for a, b in prot):
                    continue
                s = s[:m.start()] + "{{" + f + "." + part + "|" + m.group(0) + "}}" + s[m.end():]
                done.add((f, part))
                used_in_sub.add((key, f, part))
                budget[0] -= 1
                break
        return s

    for key, b in _blocks(note):
        if b.get("type") not in ("para", "definition", "list", "table", "trap", "tip", "hook"):
            continue
        blob = json.dumps(b, ensure_ascii=False)
        done = {(f, p) for f, p in re.findall(r"\{\{([\w-]+)\.([\w-]+)\|", blob)}
        budget = [per_block]
        if b["type"] == "list":
            for i, it in enumerate(b.get("items") or []):
                if isinstance(it, dict):
                    it["text"] = link_text(it.get("text", ""), key, done, budget)
                else:
                    b["items"][i] = link_text(it, key, done, budget)
        elif b["type"] == "table":
            b["rows"] = [[link_text(c, key, done, budget) if isinstance(c, str) and j else c for j, c in enumerate(r)] for r in b.get("rows") or []]
        else:
            b["text"] = link_text(b.get("text", ""), key, done, budget)
    return note


def latex_results(note: dict) -> dict:
    """A derivation's `result` (and step `latex`) is rendered as one LaTeX expression; a model sometimes writes it as a
    sentence with $...$ inside ("$H_2$ is the limiting reagent; ..."), which fails to render. Text → \\text{...}."""
    def fix(s):
        if not isinstance(s, str) or "$" not in s:
            return s
        parts = re.split(r"\$([^$]*)\$", s)   # even: text, odd: maths
        return "".join((p if i % 2 else (r"\text{" + p.replace("{", r"\{").replace("}", r"\}") + "}" if p.strip() else p))
                       for i, p in enumerate(parts))
    for _, b in _blocks(note):
        if b.get("type") == "derivation":
            b["result"] = fix(b.get("result"))
            for st in b.get("steps") or []:
                if isinstance(st, dict):
                    st["latex"] = fix(st.get("latex"))
    return note


RECAP_MAX = 8


def trim_recap(note: dict) -> dict:
    """At most 8 recap lines, keeping the first (models write them in teaching order). Over-long recaps cost Terra a
    whole-note repair round in 4 of 9 Ch 1 sections."""
    recap = [r.get("text") or r.get("point") or "" if isinstance(r, dict) else r for r in note.get("recap") or []]
    recap = [r for r in recap if isinstance(r, str) and r.strip()]
    note["recap"] = recap[:RECAP_MAX]
    return note


def postprocess(note: dict) -> dict:
    """Code fixes applied to every note a model writes: chemical formulas in LaTeX, MCQ answer positions spread,
    figure part names linked to their figures, recap cut to 8 lines, derivation results as pure LaTeX."""
    return latex_results(trim_recap(autolink(balance_answers(wrap_chem(note)))))


# ---------------------------------------------------------------------------- model calls
def _usage(u, model: str, batch: bool) -> dict:
    get = (lambda k: u.get(k)) if isinstance(u, dict) else (lambda k: getattr(u, k, None))
    d = get("completion_tokens_details")
    reasoning = (d.get("reasoning_tokens") if isinstance(d, dict) else getattr(d, "reasoning_tokens", None)) if d else None
    pin, pout = get("prompt_tokens") or 0, get("completion_tokens") or 0
    price, k = PRICES.get(model, (0, 0)), (BATCH_DISCOUNT if batch else 1.0)
    return {"input_tokens": pin, "output_tokens": pout, "reasoning_tokens": reasoning,
            "usd": round((pin / 1e6 * price[0] + pout / 1e6 * price[1]) * k, 6)}


def realtime(model: str, prompt: str):
    provider = provider_for_model(model)
    t0 = time.perf_counter()
    resp = get_chat_client(provider).chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}],
                                                             **SETTINGS[provider])
    info = _usage(resp.usage, model, False)
    info.update(seconds=round(time.perf_counter() - t0, 1), finish=resp.choices[0].finish_reason, mode="realtime")
    return resp.choices[0].message.content or "", info


def batch(model: str, prompt: str, resume: str = None, label: str = "notes"):
    client = get_chat_client("openai")
    t0 = time.perf_counter()
    if resume:
        b = client.batches.retrieve(resume)
    else:
        line = {"custom_id": label, "method": "POST", "url": "/v1/chat/completions",
                "body": {"model": model, "messages": [{"role": "user", "content": prompt}], **SETTINGS["openai"]}}
        f = client.files.create(file=("notes_batch.jsonl", io.BytesIO((json.dumps(line) + "\n").encode("utf-8"))), purpose="batch")
        b = client.batches.create(input_file_id=f.id, endpoint="/v1/chat/completions", completion_window="24h",
                                  metadata={"task": "study-notes", "label": label[:60]})
    print(f"   [{label}] batch {b.id}: {b.status}", flush=True)
    while b.status in ("validating", "in_progress", "finalizing"):
        if time.perf_counter() - t0 > BATCH_MAX_WAIT:
            raise TimeoutError(f"batch {b.id} still {b.status}; resume later")
        time.sleep(BATCH_POLL_SECONDS)
        b = client.batches.retrieve(b.id)
    if b.status != "completed" or not b.output_file_id:
        raise RuntimeError(f"batch {b.id} ended {b.status}")
    body = json.loads(client.files.content(b.output_file_id).text.strip().splitlines()[0])["response"]["body"]
    info = _usage(body["usage"], model, True)
    info.update(seconds=round(time.perf_counter() - t0, 1), finish=body["choices"][0].get("finish_reason"),
                mode="batch", batch_id=b.id)
    return body["choices"][0]["message"]["content"] or "", info


# ---------------------------------------------------------------------------- one topic
# LaTeX written into JSON without doubling the backslash parses as a control character: "\frac" -> form feed + "rac",
# "\theta"/"\times" -> tab, "\beta" -> backspace, "\rightarrow" -> carriage return. None of these belong in a note.
_LATEX_CTRL = {"\f": "f", "\b": "b", "\t": "t", "\r": "r", "\v": "v", "\a": "a"}


def repair_latex_escapes(x):
    if isinstance(x, str):
        return re.sub(r"[\f\b\t\r\v\a](?=[A-Za-z])", lambda m: "\\" + _LATEX_CTRL[m.group(0)], x)
    if isinstance(x, list):
        return [repair_latex_escapes(i) for i in x]
    if isinstance(x, dict):
        return {k: repair_latex_escapes(v) for k, v in x.items()}
    return x


def restore_bank_figures(body: dict, figs: list) -> dict:
    """A figure block that places a bank figure gets the bank's tool and params back: models obey the "every formula in
    $...$" rule inside params too ("formula": "$H_2O$"), and the copy must be exact anyway."""
    by_id = {f["fig_id"]: f for f in figs or []}
    for _, b in _blocks(body):
        if b.get("type") == "figure" and b.get("fig_id") in by_id:
            b["tool"], b["params"] = by_id[b["fig_id"]]["tool"], json.loads(json.dumps(by_id[b["fig_id"]]["params"]))
    return body


def finish(body: dict, cfg: dict, author: dict) -> dict:
    body = restore_bank_figures(repair_latex_escapes(body), cfg.get("figures"))
    note = {"schema": "qx-notes/v1", "id": f"{cfg['chapter']['id'][:8]}-{cfg['topic']['number']}", "status": "draft",
            "generated_on": time.strftime("%Y-%m-%d"), "reading_level": "class10-75" if SPEC.startswith("v1") else "class11-neet",
            "language": "en", "source": cfg["source"], "chapter": cfg["chapter"], "topic": cfg["topic"], "author": author,
            "concepts": body.get("concepts") or {}, "intro": body.get("intro") or [],
            "subtopics": body.get("subtopics") or [], "recap": body.get("recap") or []}
    return postprocess(note)


def attempt(model: str, mode: str, cfg: dict, steps: list) -> tuple:
    """Write, check, repair once. Returns (note, remaining problems)."""
    call = realtime if mode == "realtime" else (lambda m, p: batch(m, p, label=f"notes-{cfg['topic']['number']}"))
    raw, info = call(model, build_prompt(cfg))
    steps.append({"step": "write", "model": model, **info})
    body = g.parse_json(raw) if raw.strip() else {}
    if not isinstance(body, dict) or not body.get("subtopics"):
        raise ValueError("model returned no usable note JSON")
    author = {"kind": "llm", "model": model, "mode": mode, "spec": SPEC, "settings": SETTINGS[provider_for_model(model)]}

    def save(b):
        note = finish(b, cfg, author)
        os.makedirs(os.path.dirname(cfg["out_path"]), exist_ok=True)
        with open(cfg["out_path"], "w", encoding="utf-8") as fh:
            json.dump(note, fh, ensure_ascii=False, indent=1)
        return note

    note = save(body)
    problems = check(note, cfg["out_path"], cfg)
    steps.append({"step": "check", "problems": problems})
    for _ in range(REPAIR_ROUNDS):
        if not problems:
            break
        if any(WHOLE_NOTE.match(p) for p in problems):   # the skeleton is wrong: rewrite the whole note
            raw2, info2 = call(model, repair_prompt(body, problems))
            steps.append({"step": "repair", "model": model, **info2})
            body2 = g.parse_json(raw2) if raw2.strip() else {}
            if not (isinstance(body2, dict) and body2.get("subtopics")):
                break
        else:                                             # patch only the blocks the problems name
            raw2, info2 = call(model, patch_prompt(note, problems, cfg))
            patch = g.parse_json(raw2) if raw2.strip() else {}
            if not isinstance(patch, dict) or not any(patch.get(k) for k in ("replace", "insert", "concepts", "recap")):
                steps.append({"step": "patch", "model": model, **info2, "error": "no usable patch"})
                break
            body2, misses = apply_patch(note, patch)
            steps.append({"step": "patch", "model": model, **info2, "replaced": len(patch.get("replace") or []),
                          "inserted": len(patch.get("insert") or []), "not_applied": misses})
        body = body2
        note = save(body)
        problems = check(note, cfg["out_path"], cfg)
        steps.append({"step": "check after repair", "problems": problems})
    return note, problems


REPAIR_ROUNDS = 2


def run_topic(cfg: dict, primary: str, fallback: str, force_fallback: bool = False) -> dict:
    """Primary model in real time; on failure or structural problems, the fallback model in real time (or through the
    Batch API when the fallback mode setting is "batch")."""
    steps, used = [], None
    if not force_fallback:
        try:
            note, problems = attempt(primary, "realtime", cfg, steps)
            if any(is_structural(p) for p in problems):
                raise ValueError(f"structural problems after repair: {problems[:4]}")
            used = (primary, "realtime", problems)
        except Exception as e:
            steps.append({"step": "primary failed → fallback", "error": f"{type(e).__name__}: {e}"})
            print(f"   [{cfg['topic']['number']}] primary failed: {e}", flush=True)
    if used is None:
        from backend.services.model_registry import get_fallback_mode
        mode = get_fallback_mode()
        note, problems = attempt(fallback, mode, cfg, steps)
        used = (fallback, mode, problems)
    total = {k: round(sum(s.get(k) or 0 for s in steps), 6) for k in ("input_tokens", "output_tokens", "usd", "seconds")}
    return {"topic": cfg["topic"]["number"], "model": used[0], "mode": used[1], "remaining_problems": used[2],
            "total": total, "steps": steps}
