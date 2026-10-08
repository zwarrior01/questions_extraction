"""
Phase 2 of the "See it" explainers: a model proposes visual explainers for an existing chapter's notes, code checks the
data, Jev checks every fact against the textbook section, and the proposals wait in a review file.

    python experiments/notes_gen/fill_see.py <chapter_id> [--model gpt-5.6-terra] [--topics "4.1,4.2"] [--tag t]
    python experiments/notes_gen/fill_see.py <chapter_id> --apply              # dry run: what would change, what waits
    python experiments/notes_gen/fill_see.py <chapter_id> --decide <id,id|legacy-unflagged> accept|reject|remove
                                              [--facts-checked] [--by name] [--note "why"]
    python experiments/notes_gen/fill_see.py <chapter_id> --apply --write      # merge accepted proposals into the notes

Writes experiments/notes_gen/see_runs/<chapter_id>[.<tag>].json (proposals, problems, Jev verdicts, tokens); an existing
run file is never overwritten. --apply adds only proposals a reviewer accepted that pass the checks (and, when Jev
flagged a claim or did not run, were accepted with --facts-checked); it keeps everything already in the notes unless a
decision removes or replaces it, backs each changed note up under see_runs/backups/ and is idempotent. Review workflow:
EXPLAINER_TOOLS.md. Nothing goes to the database.
Tools: frontend/notes/explainers*.js (gallery: explainers.html; list: experiments/notes_gen/EXPLAINER_TOOLS.md);
checks: notes_core.see_problems. Chemistry tools are offered only for chemistry chapters (default_types).
"""

import hashlib
import json
import os
import shutil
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

HEAD = """# Visual explainers ("See it")

The study note outlined below teaches one textbook section. Propose a few small visual explainers that a student can
open under a block. They never replace the text; each makes ONE idea faster to grasp or lets the student practise it.

## The tools you may use (data shapes)
"""

# the data shape a model reads for each tool, in prompt order (frontend/notes/explainer-catalog.js)
TOOLS = {t["type"]: "\n" + "\n".join(t["prompt"]) for t in core.explainer_catalog()}
CHEM_TOOLS = [t["type"] for t in core.explainer_catalog() if t["subject"] == "chemistry"]

RULES = """
## Rules

- Only where it truly helps: at most 2 per subtopic, none where nothing fits ({"see": []} is a fine answer). A few
  good ones beat many weak ones. Ask: would a teacher draw this on the board for this idea?
- Do not repeat what a figure or table in the note already shows the same way, or an explainer the outline already
  lists (marked [has: ...]).
- Every fact, number, date and group membership comes from the source section.
- Attach each explainer to the block whose text it explains ("block": "<block id>" from the outline).
- Maths and chemical formulas go in $...$, except unit_chain units and the chemistry tools' equation, formula and
  amount fields, which are plain ("CH4 + 2O2 -> CO2 + 2H2O"). Keep every text short.
- "label" (optional): the chip text, e.g. "Try sorting: contact or non-contact".

Output ONLY JSON: {"see": [{"block": "<id>", "type": "<one of the tools above>", "label": "...", "data": {...}}]}
"""


def spec(types=None) -> str:
    return HEAD + "".join(TOOLS[t] for t in (types or TOOLS)) + "\n" + RULES


def default_types(subject: str) -> list:
    """The chemistry tools are offered only for chemistry chapters (the rest of the list suits every subject)."""
    return [t for t in TOOLS if t not in CHEM_TOOLS or "chem" in (subject or "").lower()]


SPEC = spec()


def outline(note: dict) -> str:
    lines = []
    for part, blocks in [("intro", note.get("intro") or [])] + [(f'subtopic "{s.get("name")}"', s.get("blocks") or [])
                                                                 for s in note.get("subtopics") or []]:
        if not blocks:
            continue
        lines.append(part + ":")
        lines += [f'  - {b.get("id")} ({b.get("type")}): {core._snippet(b)}'
                  + (f' [has: {", ".join(v.get("type", "?") for v in b["see"])}]' if b.get("see") else "")
                  for b in blocks if b.get("type") != "check"]
    return "\n".join(lines)


def prompt(cfg: dict, note: dict, types=None) -> str:
    c, t = cfg["chapter"], cfg["topic"]
    return (f"{spec(types)}\n# The note: {c['subject']} Class {c['class']}, Chapter {c['number']} {c['name']}, section {t['number']} "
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
    if t == "step_through":
        return [f"{s.get('say')} ({s.get('show')})" for s in d.get("steps") or []]
    if t == "scale":
        return [f"{x.get('label')} is {x.get('value')} {d.get('unit', '')}" for x in d.get("items") or []]
    if t == "compare":
        return ([f"This is true of {d.get('a')} but not of {d.get('b')}: {x}" for x in d.get("only_a") or []]
                + [f"This is true of both {d.get('a')} and {d.get('b')}: {x}" for x in d.get("both") or []]
                + [f"This is true of {d.get('b')} but not of {d.get('a')}: {x}" for x in d.get("only_b") or []])
    if t == "mnemonic":
        return [f"The list being remembered includes: {x.get('stands_for')}" for x in d.get("items") or []]
    if t in ("equation", "reaction_particles"):
        return [f"The source discusses the reaction {d.get('equation')}."]
    if t == "empirical":
        comp = ", ".join("%s%% %s" % (c.get("percent"), c.get("el")) for c in d.get("composition") or [])
        return [f"The source gives a compound with {comp}."]
    if t in ("mole_bridge", "limiting"):
        am = [d.get("given") or {}] if t == "mole_bridge" else d.get("amounts") or []
        amounts = ", ".join("%s %s of %s" % (a.get("amount"), a.get("unit"), a.get("formula")) for a in am)
        return [f"The source uses the reaction {d.get('equation')} with {amounts}."]
    if t == "faded":
        return [f"{s.get('say')} ({s.get('show')})" for s in d.get("steps") or []]
    if t == "spot_mistake":
        lines, w = d.get("lines") or [], d.get("wrong")
        bad = lines[w] if isinstance(w, int) and 0 <= w < len(lines) else ""
        return [f"This is a mistake: {bad}. Reason: {d.get('why')}", f"The correct working is: {d.get('fix')}"]
    return []   # unit_chain, formula_mass, electron_fill: code computes everything from the data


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


def run_topic(cfg: dict, model: str, types=None) -> dict:
    num = cfg["topic"]["number"]
    note = json.load(open(cfg["out_path"], encoding="utf-8"))
    steps, t0 = [], time.perf_counter()
    raw, info = core.realtime(model, prompt(cfg, note, types))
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
                                    "\n\nThe rules:\n" + spec(types) + "\n\nYour JSON:\n" + json.dumps({"see": props}, ensure_ascii=False) +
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


def run_files(chapter_id: str) -> list:
    """Every reviewed run of the chapter: <id>.json (Phase 2) and <id>.<tag>.json (later runs, e.g. new tools)."""
    return sorted(f for f in os.listdir(OUT) if f == f"{chapter_id}.json" or (f.startswith(chapter_id + ".") and f.endswith(".json")))


# ---------------------------------------------------------------------------- review and apply
# A proposal's id is a hash of what it shows (block, type, data), so the same explainer has the same id in every run
# and in the note. A reviewer decision is stored on the proposal as
#   "review": {"decision": "accept" | "reject" | "remove", "pid": <id when decided>, "facts": "checked" | null,
#              "by": "...", "date": "YYYY-MM-DD", "note": "..."}
# and binds to that content: a proposal edited after the decision needs a new one. Only accepted proposals that pass
# the checks are added; nothing already in a note is taken out unless a decision says "remove" (or an accepted
# proposal says "replaces": <id>). Run files written before reviews existed are "legacy": their kept proposals are
# what the notes hold now, and they stay there, unaccepted, until someone decides them (EXPLAINER_TOOLS.md, Review).
RUN_SCHEMA = "see-run/2"
NOTES = os.path.join(ROOT, "frontend", "notes", "data", "chapters")
BACKUPS = os.path.join(OUT, "backups")
DECISIONS = ("accept", "reject", "remove")


def proposal_id(block, type_, data) -> str:
    key = json.dumps({"block": block, "type": type_, "data": data}, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha1(key.encode("utf-8")).hexdigest()[:10]


def note_path(chapter_id: str, topic: str) -> str:
    return os.path.join(NOTES, chapter_id, f"{topic}.note.json")


def load_entries(chapter_id: str) -> list:
    """One entry per proposal id across the chapter's run files: where it appears, its decisions and its Jev result."""
    by_id = {}
    for f in run_files(chapter_id):
        run = json.load(open(os.path.join(OUT, f), encoding="utf-8"))
        legacy = run.get("schema") != RUN_SCHEMA
        for t in run.get("topics") or []:
            jev = t.get("jev_flags")
            for i, p in enumerate(t.get("proposals") or []):
                pid = proposal_id(p.get("block"), p.get("type"), p.get("data"))
                e = by_id.setdefault(pid, {"pid": pid, "topic": t["topic"], "proposal": p, "where": [], "decisions": [],
                                           "jev": [], "jev_missing": False, "legacy": True})
                e["where"].append(f"{f}#{t['topic']}[{i}]")
                e["legacy"] = e["legacy"] and legacy
                rv = p.get("review") or {}
                if rv.get("decision"):
                    e["decisions"].append(rv)
                elif p.get("drop"):   # dropped in a pre-review file: an explicit reviewer decision, never applied
                    e["decisions"].append({"decision": "reject", "pid": pid, "by": "legacy drop", "note": p.get("drop_reason")})
                if not claims(p):
                    continue   # code computes everything this tool shows: nothing for Jev
                if not isinstance(jev, dict) or "error" in jev:
                    e["jev_missing"] = True   # the fact check did not run for this topic
                else:
                    e["jev"] += jev.get(str(i)) or []
    return list(by_id.values())


def status_of(e: dict, note: dict, present: set) -> tuple:
    """(status, reasons). Status: accepted, rejected, remove, pending, legacy, or blocked."""
    p, pid = e["proposal"], e["pid"]
    kinds = {d.get("decision") for d in e["decisions"]}
    if len(kinds) > 1:
        return "blocked", [f"conflicting decisions: {sorted(kinds)} ({', '.join(e['where'])})"]
    if not kinds:
        return ("legacy" if e["legacy"] else "pending"), ["no review decision"]
    d = e["decisions"][-1]
    if d.get("pid") not in (None, pid):
        return "blocked", [f"edited after the {d['decision']} decision (decided as {d.get('pid')}); decide again"]
    if d["decision"] != "accept":
        return d["decision"], [d.get("note") or ""]
    reasons = []
    if e["jev"] or e["jev_missing"]:
        if d.get("facts") != "checked":
            reasons.append("fact check " + ("did not run" if e["jev_missing"] else f"flagged {len(e['jev'])} claim(s)")
                           + ": accept with --facts-checked after reading them")
    if p.get("replaces") and p["replaces"] not in present and pid not in present:
        reasons.append(f"replaces {p['replaces']}, which is not in the note")
    base = json.loads(json.dumps(note, ensure_ascii=False))
    for _, b in core._blocks(base):   # check it on its own: the note without it (or the one it replaces), plus it
        if b.get("see"):
            b["see"] = [v for v in b["see"] if proposal_id(b.get("id"), v.get("type"), v.get("data")) not in (pid, p.get("replaces"))]
    reasons += problems_of(base, [p], "")
    return ("blocked" if reasons else "accepted"), reasons


def _entry(p: dict) -> dict:
    return {k: p[k] for k in ("type", "label", "data") if p.get(k) is not None}


def merge(note: dict, entries: list) -> tuple:
    """The note with accepted proposals added (or put in place of what they replace) and "remove" decisions taken
    out; everything else in it untouched. → (new note, [action lines])"""
    n = json.loads(json.dumps(note, ensure_ascii=False))
    blocks = {b.get("id"): b for _, b in core._blocks(n)}
    ids = lambda b: [proposal_id(b.get("id"), v.get("type"), v.get("data")) for v in b.get("see") or []]
    actions = []
    for e in entries:
        p, pid, st = e["proposal"], e["pid"], e["status"]
        b = blocks.get(p.get("block"))
        if b is None:
            continue
        have = ids(b)
        if st == "remove" and pid in have:
            b["see"].pop(have.index(pid))
            if not b["see"]:
                b.pop("see")
            actions.append(f"remove {pid} {p.get('type')} from {p.get('block')}")
        elif st == "accepted" and pid not in have:
            if p.get("replaces") in have:
                b["see"][have.index(p["replaces"])] = _entry(p)
                actions.append(f"replace {p['replaces']} with {pid} {p.get('type')} in {p.get('block')}")
            else:
                b.setdefault("see", []).append(_entry(p))
                actions.append(f"add {pid} {p.get('type')} to {p.get('block')}")
    return n, actions


def note_problems(note: dict) -> list:
    return core.see_problems(note, "") + [q for q in core.math_problems(note) if ".see." in q]


def apply(chapter_id: str, write: bool = False):
    """Dry run unless write: per topic, what would change and why proposals wait. Writing backs each changed note up
    first, writes it whole (temp file + rename), and refuses a topic whose merged note has a problem it did not have."""
    entries = load_entries(chapter_id)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    counts, written = {}, []
    for topic in sorted({e["topic"] for e in entries}, key=lambda s: [int(x) if x.isdigit() else x for x in s.split(".")]):
        path = note_path(chapter_id, topic)
        mine = [e for e in entries if e["topic"] == topic]
        if not os.path.exists(path):
            print(f"   {topic}: no note file ({os.path.relpath(path, ROOT)}); {len(mine)} proposal(s) skipped")
            continue
        note = json.load(open(path, encoding="utf-8"))
        present = {proposal_id(b.get("id"), v.get("type"), v.get("data")) for _, b in core._blocks(note) for v in b.get("see") or []}
        for e in mine:
            e["status"], e["reasons"] = status_of(e, note, present)
            e["in_note"] = e["pid"] in present
            counts[e["status"]] = counts.get(e["status"], 0) + 1
        new, actions = merge(note, mine)
        manual = sum(1 for _, b in core._blocks(note) for v in b.get("see") or []
                     if proposal_id(b.get("id"), v.get("type"), v.get("data")) not in {e["pid"] for e in entries})
        waiting = [e for e in mine if e["status"] in ("pending", "legacy", "blocked")]
        print(f"   {topic}: {len(actions)} change(s), {len(present)} in the note ({manual} not from any run, kept)"
              + (f", {len(waiting)} waiting" if waiting else ""))
        for a in actions:
            print(f"      {a}")
        for e in waiting:
            where = "in the note, kept as is" if e["in_note"] else "not in the note"
            facts = "; fact check did not run" if e["jev_missing"] and e["status"] != "blocked" else ""
            print(f"      {e['status']:8} {e['pid']} {e['proposal'].get('type'):14} {e['proposal'].get('block')}: {where}; {'; '.join(e['reasons'])}{facts}")
            for c, verdict, conf in e["jev"]:
                print(f"               Jev {verdict} ({conf}): {c[:150]}")
        if not actions:
            continue
        before, after = set(note_problems(note)), note_problems(new)
        fresh = [q for q in after if q not in before]
        if fresh:
            print(f"      NOT WRITTEN: the merged note has new problems: {fresh}")
            continue
        if write:
            bdir = os.path.join(BACKUPS, chapter_id, stamp)
            os.makedirs(bdir, exist_ok=True)
            shutil.copy2(path, os.path.join(bdir, f"{topic}.note.json"))
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(new, fh, ensure_ascii=False, indent=1)
            os.replace(tmp, path)
            written.append(topic)
    print("   statuses:", json.dumps(counts, sort_keys=True))
    if write and written:
        bdir = os.path.relpath(os.path.join(BACKUPS, chapter_id, stamp), ROOT)
        print(f"   wrote {', '.join(written)}; backups in {bdir} (restore: cp {bdir}/<topic>.note.json "
              f"{os.path.relpath(os.path.join(NOTES, chapter_id), ROOT)}/)")
    elif not write:
        print("   dry run: nothing written (add --write to apply)")


def decide(chapter_id: str, which: list, decision: str, facts: bool, by: str, note: str):
    """Record a decision on proposals (by id, or "legacy-unflagged": every legacy proposal already in its note with no
    Jev flag, no missing fact check and no problem) in every run file that holds them."""
    if decision not in DECISIONS:
        raise SystemExit(f"decision must be one of {DECISIONS}")
    entries = load_entries(chapter_id)
    pick = set(which)
    if "legacy-unflagged" in pick:
        pick.discard("legacy-unflagged")
        for e in entries:
            path = note_path(chapter_id, e["topic"])
            if not e["legacy"] or e["decisions"] or e["jev"] or e["jev_missing"] or not os.path.exists(path):
                continue
            nt = json.load(open(path, encoding="utf-8"))
            present = {proposal_id(b.get("id"), v.get("type"), v.get("data")) for _, b in core._blocks(nt) for v in b.get("see") or []}
            if e["pid"] in present and status_of({**e, "decisions": [{"decision": "accept", "pid": e["pid"]}]}, nt, present)[0] == "accepted":
                pick.add(e["pid"])
    known = {e["pid"] for e in entries}
    missing = pick - known
    if missing:
        raise SystemExit(f"unknown proposal id(s): {sorted(missing)}")
    rv = {"decision": decision, "facts": "checked" if facts else None, "by": by, "date": time.strftime("%Y-%m-%d"), "note": note}
    changed = 0
    for f in run_files(chapter_id):
        path = os.path.join(OUT, f)
        run = json.load(open(path, encoding="utf-8"))
        hit = False
        for t in run.get("topics") or []:
            for p in t.get("proposals") or []:
                pid = proposal_id(p.get("block"), p.get("type"), p.get("data"))
                if pid in pick:
                    p["review"] = {**rv, "pid": pid}
                    hit, changed = True, changed + 1
        if hit:
            tmp = path + ".tmp"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump(run, fh, ensure_ascii=False, indent=1)
            os.replace(tmp, path)
    print(f"   {decision}: {len(pick)} proposal(s), {changed} run-file entr{'y' if changed == 1 else 'ies'} updated")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    chapter_id = args[0]
    if "--decide" in args:
        k = args.index("--decide")
        opt = lambda name, d=None: args[args.index(name) + 1] if name in args else d
        return decide(chapter_id, args[k + 1].split(","), args[k + 2], "--facts-checked" in args, opt("--by", "reviewer"), opt("--note"))
    if "--apply" in args:
        return apply(chapter_id, write="--write" in args)
    model = args[args.index("--model") + 1] if "--model" in args else "gpt-5.6-terra"
    only = set(args[args.index("--topics") + 1].split(",")) if "--topics" in args else None
    types = args[args.index("--types") + 1].split(",") if "--types" in args else None   # e.g. the Phase 3 tools only
    tag = args[args.index("--tag") + 1] if "--tag" in args else None                     # writes <id>.<tag>.json
    if types and any(t not in TOOLS for t in types):
        raise SystemExit(f"--types must be from {sorted(TOOLS)}")
    chapter, cfgs, _ = cn.topic_configs(chapter_id, only, propose=False)
    types = types or default_types(chapter.get("subject"))
    print(f"{chapter['subject']} Ch {chapter['number']} {chapter['name']}: {len(cfgs)} topics, model {model}, tools {types or 'all'}", flush=True)
    def safe(c):   # one failed call (e.g. the openai client's import race when threads start together) must not lose the rest
        for attempt in (1, 2):
            try:
                return run_topic(c, model, types)
            except Exception as e:
                err = f"{type(e).__name__}: {e}"
                print(f"   {c['topic']['number']}: attempt {attempt} failed: {err[:160]}", flush=True)
                time.sleep(5)
        return {"topic": c["topic"]["number"], "model": model, "proposals": [], "first_problems": [], "problems": [],
                "jev_flags": {}, "tokens": {"input_tokens": 0, "output_tokens": 0, "reasoning_tokens": 0}, "steps": [], "error": err}
    out_path = os.path.join(OUT, f"{chapter_id}{'.' + tag if tag else ''}.json")
    if os.path.exists(out_path):   # it may hold review decisions: a new run gets a new tag
        raise SystemExit(f"{os.path.relpath(out_path, ROOT)} exists; use a new --tag")
    with ThreadPoolExecutor(max_workers=4) as pool:
        topics = list(pool.map(safe, cfgs))
    for t in topics:
        for p in t["proposals"]:
            p["id"], p["review"] = proposal_id(p.get("block"), p.get("type"), p.get("data")), None
    os.makedirs(OUT, exist_ok=True)
    total = {k: sum(t["tokens"][k] for t in topics) for k in ("input_tokens", "output_tokens", "reasoning_tokens")}
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump({"schema": RUN_SCHEMA, "chapter": chapter, "model": model, "types": types, "date": time.strftime("%Y-%m-%d %H:%M"), "tokens": total,
                   "topics": topics}, fh, ensure_ascii=False, indent=1)
    print("TOTAL", json.dumps(total), "explainers", sum(len(t["proposals"]) for t in topics),
          "problems left", sum(len(t["problems"]) for t in topics))


if __name__ == "__main__":
    main()
