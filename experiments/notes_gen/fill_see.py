"""
Phase 2 of the "See it" explainers: a model proposes visual explainers for an existing chapter's notes, code checks the
data, Jev checks every fact against the textbook section, and the proposals wait in a review file.

    python experiments/notes_gen/fill_see.py <chapter_id> [--model gpt-5.6-terra] [--topics "4.1,4.2"]
    python experiments/notes_gen/fill_see.py <chapter_id> --apply      # attach the reviewed proposals to the notes

Writes experiments/notes_gen/see_runs/<chapter_id>.json (proposals, problems, Jev verdicts, tokens). --apply puts every
proposal not marked "drop": true into block.see of the note files. Nothing goes to the database.
Tools: frontend/notes/explainers.js (word_roots, timeline, part_whole, sort); checks: notes_core.see_problems.
"""

import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import notes_core as core  # noqa: E402  (loads backend/.env)
import generate_notes as g  # noqa: E402
import chapter_notes as cn  # noqa: E402

OUT = os.path.join(HERE, "see_runs")

SPEC = """# Visual explainers ("See it")

The study note outlined below teaches one textbook section. Propose a few small visual explainers that a student can
open under a block. They never replace the text; each makes ONE idea faster to grasp or lets the student practise it.

## The four tools (data shapes)

- word_roots: a scientific word made of Greek or Latin parts.
  {"word": "...", "parts": [{"piece": "...", "root": "...", "lang": "Greek", "meaning": "..."}], "gloss": "...", "from_book": true|false}
  The pieces joined must spell the word exactly ("stoichio" + "metry" = "stoichiometry"). Use it ONLY for a key term
  this section defines (one the student must learn), whose parts make its meaning obvious (e.g. "prokaryote" = "pro"
  before + "karyon" nucleus). Never for a word the section only mentions in passing. At most one per section.
  from_book: true when the source states the origin; false for standard etymology the source does not give (only if
  you are certain of it).
- timeline: 3 or more dated events from the source, in time order.
  {"title": "...", "events": [{"year": 1687, "to": null, "label": "...", "detail": "..."}], "focus": <index or null>}
  year is an integer, negative for BCE. For a century or an approximate date add "when": "6th century CE" and
  "approx": true. Every date must be printed in the source. focus = the event this block is about.
- part_whole: numbers from the source as stacked bars, when the proportion itself is the point (a composition, a
  ratio, two totals that match).
  {"title": "...", "unit": "%"|"g"|..., "bars": [{"label": "...", "parts": [{"label": "...", "value": 51.35}]}],
   "compare": "<a part label in every bar, or omit>", "note": "the one-line point"}
  Bars in % add to 100. With compare, the tool states that part's ratio across the bars.
- sort: practice. The student sorts 4-12 items named in the source into the 2-4 groups the source defines.
  {"prompt": "...", "bins": [{"id": "...", "label": "..."}], "items": [{"text": "...", "bin": "<bin id>", "why": "..."}]}
  why: one sentence shown after a wrong pick, giving the REASON the item belongs to its group (its property), never
  "it is listed as ...".

## Rules

- Only where it truly helps: at most 2 per subtopic, none where nothing fits ({"see": []} is a fine answer). A few
  good ones beat many weak ones. Ask: would a teacher draw this on the board for this idea?
- Do not repeat what a figure or table in the note already shows the same way.
- Every fact, number, date and group membership comes from the source section.
- Attach each explainer to the block whose text it explains ("block": "<block id>" from the outline).
- Maths, units with powers and chemical formulas go in $...$. Keep every text short.
- "label" (optional): the chip text, e.g. "Try sorting: contact or non-contact".

Output ONLY JSON: {"see": [{"block": "<id>", "type": "word_roots|timeline|part_whole|sort", "label": "...", "data": {...}}]}
"""


def outline(note: dict) -> str:
    lines = []
    for part, blocks in [("intro", note.get("intro") or [])] + [(f'subtopic "{s.get("name")}"', s.get("blocks") or [])
                                                                 for s in note.get("subtopics") or []]:
        if not blocks:
            continue
        lines.append(part + ":")
        lines += [f'  - {b.get("id")} ({b.get("type")}): {core._snippet(b)}' for b in blocks if b.get("type") != "check"]
    return "\n".join(lines)


def prompt(cfg: dict, note: dict) -> str:
    c, t = cfg["chapter"], cfg["topic"]
    return (f"{SPEC}\n# The note: {c['subject']} Class {c['class']}, Chapter {c['number']} {c['name']}, section {t['number']} "
            f"{t['name']}\n\nOutline (block id, type, start of its text):\n{outline(note)}\n\n"
            f"# Source section (textbook text)\n<<<\n{cfg['source_text']}\n>>>\n")


def attach(note: dict, proposals: list) -> tuple:
    """A copy of the note with the proposals in block.see, and the proposals whose block does not exist."""
    n = json.loads(json.dumps(note, ensure_ascii=False))
    by_id = {b.get("id"): b for _, b in core._blocks(n)}
    unknown = []
    for p in proposals:
        b = by_id.get(p.get("block"))
        if b is None:
            unknown.append(p)
            continue
        b.setdefault("see", []).append({k: p[k] for k in ("type", "label", "data") if p.get(k) is not None})
    return n, unknown


def problems_of(note: dict, proposals: list, source: str) -> list:
    n, unknown = attach(note, proposals)
    probs = [f"block {p.get('block')!r} is not in the outline" for p in unknown]
    probs += core.see_problems(n, source)
    probs += [q for q in core.math_problems(n) if ".see." in q]
    return probs


def claims(p: dict) -> list:
    """Plain statements Jev can check against the source, one per fact the explainer shows."""
    t, d = p.get("type"), p.get("data") or {}
    if t == "word_roots":
        if not d.get("from_book"):
            return []   # standard etymology the book does not give: the reviewer checks it
        return [f"The word '{d.get('word')}' comes from {x.get('lang', '')} '{x.get('root') or x.get('piece')}', meaning '{x.get('meaning')}'."
                for x in d.get("parts") or []]
    if t == "timeline":
        return [f"{e.get('label')} ({e.get('when') or e.get('year')}{('-' + str(e['to'])) if e.get('to') else ''})" for e in d.get("events") or []]
    if t == "part_whole":
        return [f"{bar.get('label')}: {x.get('label')} is {x.get('value')} {d.get('unit', '')}" for bar in d.get("bars") or []
                for x in bar.get("parts") or []]
    if t == "sort":
        bins = {b.get("id"): b.get("label") for b in d.get("bins") or []}
        return [f"'{it.get('text')}' belongs to the group '{bins.get(it.get('bin'))}'." for it in d.get("items") or []]
    return []


def jev_check(proposals: list, source: str) -> dict:
    """{proposal index: [(claim, verdict, confidence)]} for verdicts other than supported."""
    from typesafe_sdk import Choice
    import verify_notes as v
    flat = [(i, c) for i, p in enumerate(proposals) for c in claims(p)]
    if not flat:
        return {}
    qs = {f"c{k:03d}": Choice(
        instructions=f"Does the textbook section (`source`) support claim `claims.c{k:03d}`, which a visual explainer for students shows?",
        criteria={"supported": "The source states it or it follows directly from what the source states",
                  "not_stated": "The source does not say this (it may be true, but it is not in the source)",
                  "contradicted": "The source says something different"}) for k in range(len(flat))}
    with core._JEV_LOCK:
        ans = v.Jev().ask("see claims", {"source": source, "claims": {f"c{k:03d}": c for k, (_, c) in enumerate(flat)}}, qs)
    out = {}
    for k, (i, c) in enumerate(flat):
        a = ans.get(f"c{k:03d}")
        if a is not None and a.choice != "supported":
            out.setdefault(i, []).append((c, a.choice, round(a.confidence, 2)))
    return out


def run_topic(cfg: dict, model: str) -> dict:
    num = cfg["topic"]["number"]
    note = json.load(open(cfg["out_path"], encoding="utf-8"))
    steps, t0 = [], time.perf_counter()
    raw, info = core.realtime(model, prompt(cfg, note))
    steps.append({"step": "propose", **info})
    body = g.parse_json(raw) if raw.strip() else {}
    props = body.get("see") if isinstance(body, dict) else None
    props = props if isinstance(props, list) else []
    probs = problems_of(note, props, cfg["source_text"])
    first = list(probs)
    if probs:   # one repair: the problems and its own proposals, nothing else
        raw2, info2 = core.realtime(model, "You proposed these visual explainers for a study note. An automatic check found the "
                                    "problems listed. Fix them (drop an explainer if it cannot be fixed) and return the "
                                    "COMPLETE corrected JSON, same shape.\n\nProblems:\n" + "\n".join(f"- {p}" for p in probs) +
                                    "\n\nThe rules:\n" + SPEC + "\n\nYour JSON:\n" + json.dumps({"see": props}, ensure_ascii=False) +
                                    f"\n\nSource section:\n<<<\n{cfg['source_text']}\n>>>\n")
        steps.append({"step": "repair", **info2})
        body2 = g.parse_json(raw2) if raw2.strip() else {}
        if isinstance(body2, dict) and isinstance(body2.get("see"), list):
            props = body2["see"]
            probs = problems_of(note, props, cfg["source_text"])
    try:
        jev = jev_check(props, cfg["source_text"])
    except Exception as e:  # Jev down must not lose the proposals
        jev = {"error": str(e)}
    total = {k: sum(s.get(k) or 0 for s in steps) for k in ("input_tokens", "output_tokens", "reasoning_tokens")}
    print(f"   {num}: {len(props)} explainers, problems {len(first)} -> {len(probs)}, Jev flags "
          f"{sum(len(v) for v in jev.values()) if isinstance(jev, dict) and 'error' not in jev else jev}, "
          f"in={total['input_tokens']} out={total['output_tokens']} {round(time.perf_counter() - t0)}s", flush=True)
    return {"topic": num, "model": model, "proposals": props, "first_problems": first, "problems": probs,
            "jev_flags": {str(k): v for k, v in jev.items()} if isinstance(jev, dict) else jev, "tokens": total, "steps": steps}


def apply(chapter_id: str):
    run = json.load(open(os.path.join(OUT, f"{chapter_id}.json"), encoding="utf-8"))
    _, cfgs, _ = cn.topic_configs(chapter_id, None, propose=False)
    paths = {c["topic"]["number"]: c["out_path"] for c in cfgs}
    for r in run["topics"]:
        note = json.load(open(paths[r["topic"]], encoding="utf-8"))
        for _, b in core._blocks(note):
            b.pop("see", None)
        keep = [p for p in r["proposals"] if not p.get("drop")]
        note, unknown = attach(note, keep)
        with open(paths[r["topic"]], "w", encoding="utf-8") as fh:
            json.dump(note, fh, ensure_ascii=False, indent=1)
        print(f"   {r['topic']}: {len(keep) - len(unknown)} attached" + (f", {len(unknown)} unknown blocks" if unknown else ""))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    chapter_id = args[0]
    if "--apply" in args:
        return apply(chapter_id)
    model = args[args.index("--model") + 1] if "--model" in args else "gpt-5.6-terra"
    only = set(args[args.index("--topics") + 1].split(",")) if "--topics" in args else None
    chapter, cfgs, _ = cn.topic_configs(chapter_id, only, propose=False)
    print(f"{chapter['subject']} Ch {chapter['number']} {chapter['name']}: {len(cfgs)} topics, model {model}", flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        topics = list(pool.map(lambda c: run_topic(c, model), cfgs))
    os.makedirs(OUT, exist_ok=True)
    total = {k: sum(t["tokens"][k] for t in topics) for k in ("input_tokens", "output_tokens", "reasoning_tokens")}
    with open(os.path.join(OUT, f"{chapter_id}.json"), "w", encoding="utf-8") as fh:
        json.dump({"chapter": chapter, "model": model, "date": time.strftime("%Y-%m-%d %H:%M"), "tokens": total,
                   "topics": topics}, fh, ensure_ascii=False, indent=1)
    print("TOTAL", json.dumps(total), "explainers", sum(len(t["proposals"]) for t in topics),
          "problems left", sum(len(t["problems"]) for t in topics))


if __name__ == "__main__":
    main()
