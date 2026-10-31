"""Worked examples played by the solution page's own player inside the notes, in any subject (a physics or chemistry
example with a calculation too). Shared by every chapter's build.py.

    import os, sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    from solved_example import solved_example

    EX1 = {
        "problem": "Express 96 as a product of its prime factors.",
        "ask": "96 as a product of primes",
        "steps": [
            ("Split 96 into primes", [
                "$96=2^5\\times3$",
                {"tool": "factor_tree", "params": {"n": 96}, "in": "96", "out": "$2^5\\times3$"},
            ]),
        ],
        "model": ["$96=2^5\\times3$"],
    }
    block = solved_example("e-1-1", CHAPTER, "RNUM", 1, EX1)

Each step is (title, items): a string is a written line (maths in $...$), a dict a moving maths picture in the format
of experiments/solution_player/explain_tools/maths.json ({"eq": ..., "solve": ...}, {"longdiv": [a, b]},
{"tool": ..., "params": ...}). "in" is a number written in the lines before it (else in "ask", else the problem);
"out" is the answer exactly as written inside $...$ in those lines. The solution is built and checked with the solution
build (experiments/solution_player/tools, blocks.run_checks); a failure stops the build. The plain steps (every written
line) stay on the block for Quick revision and the text edition."""
import os
import sys

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "solution_player", "tools")


def solved_example(i, chapter, code, n, ex, level="core"):
    """The example block for note block id i. chapter: {"id", "name", "subject", "class"}; code + n give the
    solution's question id (RNUM, 1 → RNUM_Q001); ex: problem, ask, steps, model (a list of lines; optional title)."""
    if TOOLS not in sys.path:
        sys.path.insert(0, TOOLS)
    import blocks
    steps = []
    for title, items in ex["steps"]:
        bl = []
        for it in items:
            if isinstance(it, str):
                if bl and bl[-1]["tool"] == "text":
                    bl[-1]["data"]["lines"].append(it)
                else:
                    bl.append({"tool": "text", "data": {"lines": [it]}})
            else:
                bl.append({"tool": "maths", "data": dict(it)})
        steps.append({"title": title, "blocks": bl})
    spec = {"schema": "qx-solution", "schema_version": "3.2", "question_id": f"{code}_Q{n:03d}",
            "source": {"chapter_id": chapter["id"], "note_block": i},
            "meta": {"title": ex.get("title") or ex["ask"][:90],
                     "chip": f"{chapter['subject']} · Class {chapter['class']} · {chapter['name']}",
                     "subject": "Maths" if chapter["subject"] == "Mathematics" else chapter["subject"], "chapter": chapter["name"], "class": chapter["class"]},
            "question": {"type": "open", "stem": [ex["problem"]], "answer": None},
            "ask": ex["ask"], "steps": steps, "answer": {"model": ex["model"]}}
    rep, computed = blocks.run_checks(spec, i)
    if rep.errors:
        rep.print()
        raise SystemExit(f"{i}: the worked example's solution does not build")
    spec["computed"] = computed
    flat = [ln for st in steps for b in st["blocks"] if b["tool"] == "text" for ln in b["data"]["lines"]]
    return {"id": i, "type": "example", "level": level, "problem": ex["problem"], "steps": flat, "solution": spec}
