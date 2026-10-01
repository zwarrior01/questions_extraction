"""
Put the plain-text maths in existing notes into $...$ LaTeX, without changing a word of the note.

    python experiments/notes_gen/latex_fix.py <chapter_id> [--topics 2.4] [--dry] [--no-store]

Fields like quick lines, MCQ options, hooks, steps and figure labels often carry maths typed as text ("v0²/2|a|"),
which shows raw. Finds them in code (notes_core.plain_math_fields), asks the notes model to wrap only the maths,
then code accepts a field only if the prose words are unchanged (none added, none reworded; only maths words such
as "squared" may go), the letters and digits match closely, and the **/==/__/{{}} markup counts are the same.
A rejected field keeps its old text. The note keeps its content, so it stays the reusable base note; the fixed
note is published as a new version (the old version stays in chapter_notes as superseded).
"""

import difflib
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
import notes_core as core  # noqa: E402  (loads backend/.env)
import generate_notes as g  # noqa: E402
from backend.services.model_registry import get_task_model  # noqa: E402

NOTES = os.path.join(ROOT, "frontend", "notes", "data", "chapters")
RUNS = os.path.join(HERE, "latex_fix_runs.json")
UNI = {"½": "12", "¼": "14", "¾": "34", "²": "2", "³": "3", "¹": "1", "⁰": "0", "₀": "0", "₁": "1", "₂": "2", "₃": "3"}
MATH_WORDS = {"squared", "cubed", "square", "root", "over", "times", "into", "per", "delta", "theta", "half", "sqrt",
              "pi", "alpha", "beta", "omega", "lambda", "mu", "propto", "dot", "vector", "hat", "bar", "minus", "plus"}
MARKUP = ("**", "==", "__", "{{", "}}")
SPAN = re.compile(r"\$\$[\s\S]+?\$\$|\$[^$]+?\$")


FUNCS = ("lim", "sin", "cos", "tan", "log", "ln", "exp", "max", "min")


def letters(s: str) -> str:
    """Letters and digits a reader sees: LaTeX commands vanish, except function names such as \\lim."""
    s = re.sub(r"\\([A-Za-z]+)", lambda m: m.group(1) if m.group(1) in FUNCS else "", s)
    s = "".join(UNI.get(ch, ch) for ch in s)
    return re.sub(r"[^A-Za-z0-9]", "", s).lower()


def prose_words(s: str) -> list:
    out = SPAN.sub(" ", s)
    return [w.lower() for w in re.findall(r"(?<![\w\\])[A-Za-z]{3,}(?![\w])", out) if not re.search(r"\d", w)]


def accept(old: str, new: str) -> str:
    """'' if `new` only moved maths into LaTeX, else the reason it is rejected."""
    if not isinstance(new, str) or not new.strip():
        return "empty"
    if any(old.count(m) != new.count(m) for m in MARKUP):
        return "markup changed"
    ow, nw = prose_words(old), prose_words(new)
    it = iter(ow)
    if not all(w in it for w in nw):
        return f"prose words added or reordered: {[w for w in nw if w not in ow][:4]}"
    math_letters = letters(" ".join(SPAN.findall(new)))
    dropped = list(ow)
    for w in nw:
        dropped.remove(w)
    whole = letters(new)   # "nth" → "$n$th" keeps its letters in place
    bad = [w for w in dropped if w not in MATH_WORDS and w not in math_letters and w not in whole]
    if bad:
        return f"prose words dropped: {bad[:4]}"
    spoken = re.compile(r"\b(" + "|".join(sorted(MATH_WORDS)) + r")\b", re.I)   # "r squared" → $r^2$
    said = re.sub(r"\bsquared\b", "2", re.sub(r"\bcubed\b", "3", re.sub(r"\bhalf\b", "12", old, flags=re.I), flags=re.I), flags=re.I)
    if sorted(re.sub(r"\D", "", letters(said))) != sorted(re.sub(r"\D", "", letters(new))):
        return "numbers changed"
    ratio = difflib.SequenceMatcher(None, letters(spoken.sub(" ", old)), letters(spoken.sub(" ", new))).ratio()
    if ratio < 0.85:
        return f"letters changed too much ({ratio:.2f})"
    return ""


def prompt_for(fields: dict) -> str:
    return ("These strings come from a student study note. Their maths is typed as plain text, which the app cannot "
            "display properly. Rewrite each string with ONLY its maths turned into LaTeX inside $...$.\n\n"
            "Rules:\n"
            "- Change nothing else: the same words, in the same order, with the same punctuation.\n"
            "- Keep the markup exactly: **bold**, ==highlight==, __underline__, {{fig.part|text}} links. "
            "Text already inside $...$ stays as it is.\n"
            "- Wrap every symbol and expression: v0 → $v_0$, x0 → $x_0$, m1 m2 → $m_1 m_2$, vav → $v_{av}$, "
            "t² → $t^2$, ½at² → $\\frac{1}{2}at^2$, Δt → $\\Delta t$, θ → $\\theta$, F ∝ 1/r² → $F \\propto 1/r^2$, "
            "v = v0 + at → $v = v_0 + at$ (one $...$ for a whole equation), m/s² → $\\text{m/s}^2$, "
            "\"r squared\" → $r^2$.\n"
            "- Plain words stay outside $...$. Units without a power (m, s, km/h) may stay as text.\n"
            "- Write LaTeX with doubled backslashes as JSON requires (\"\\\\frac\").\n\n"
            "Return ONLY a JSON object with exactly the same keys and the rewritten strings.\n\n"
            + json.dumps(fields, ensure_ascii=False, indent=1))


def set_path(obj, path, value):
    for k in path[:-1]:
        obj = obj[k]
    obj[path[-1]] = value


def fix_note(path: str, model: str, dry: bool) -> dict:
    note = json.load(open(path, encoding="utf-8"))
    found = core.plain_math_fields(note)
    if not found:
        return {"fields": 0}
    keys = {f"f{i}": (p, s) for i, (p, s) in enumerate(found)}
    if dry:
        return {"fields": len(found)}
    raw, info = core.realtime(model, prompt_for({k: s for k, (_, s) in keys.items()}))
    body = core.repair_latex_escapes(g.parse_json(raw) or {})
    done, rejected = 0, []
    for k, (p, old) in keys.items():
        new = body.get(k)
        why = accept(old, new)
        if why:
            rejected.append({"field": ".".join(map(str, p)), "old": old, "new": new, "why": why})
            continue
        if new != old:
            set_path(note, p, new)
            done += 1
    problems = [x for b in [b for s in note.get("subtopics") or [] for b in s.get("blocks") or []] for x in core.shape_problems(b)]
    if not problems:
        note.setdefault("edits", []).append({"by": "latex_fix", "model": model, "date": time.strftime("%Y-%m-%d"),
                                             "what": f"maths in {done} fields moved into LaTeX, words unchanged"})
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(note, fh, ensure_ascii=False, indent=1)
        problems = core.figure_problems(path)
    left = core.plain_math_fields(note)
    return {"fields": len(found), "changed": done, "rejected": rejected, "still_plain": [".".join(map(str, p)) for p, _ in left],
            "problems": problems, "usd": info.get("usd"), "seconds": info.get("seconds")}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    chapter_id = args[0]
    only = set(args[args.index("--topics") + 1].split(",")) if "--topics" in args else None
    dry = "--dry" in args
    manifest = json.load(open(os.path.join(NOTES, chapter_id, "manifest.json"), encoding="utf-8"))
    model, results = get_task_model("notes"), {}
    for t in manifest["topics"]:
        if t.get("status") != "ready" or (only and t["number"] not in only):
            continue
        r = fix_note(os.path.join(NOTES, chapter_id, t["file"]), model, dry)
        results[t["number"]] = r
        print(f"{t['number']}: {r['fields']} fields with plain maths"
              + ("" if dry or not r["fields"] else f", {r['changed']} fixed, {len(r['rejected'])} rejected, "
                 f"{len(r['still_plain'])} still plain, problems {r['problems']}, ${r['usd']}"), flush=True)
        for x in r.get("rejected") or []:
            print(f"   rejected {x['field']}: {x['why']}\n      old: {x['old'][:100]}\n      new: {str(x['new'])[:100]}")
    if dry:
        return
    old = json.load(open(RUNS, encoding="utf-8")) if os.path.exists(RUNS) else []
    with open(RUNS, "w", encoding="utf-8") as fh:
        json.dump(old + [{"chapter": chapter_id, "date": time.strftime("%Y-%m-%d %H:%M"), "results": results}], fh, ensure_ascii=False, indent=1)
    changed = {n for n, r in results.items() if r.get("changed") and not r.get("problems")}
    if changed and "--no-store" not in args:
        import chapter_notes
        chapter_notes.store_in_db(chapter_id, changed)


if __name__ == "__main__":
    main()
