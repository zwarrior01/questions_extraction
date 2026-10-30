"""Mathematics Class 10, Ch 1 Real Numbers: study notes written by Claude in session, with live figures.
Sources for frontend/notes/data/chapters/<chapter>/; rebuild with: python experiments/notes_gen/claude_notes/math10_ch1/run.py
Builds notes for sections 1.1–1.3. Run from the repo root."""
import json
import os
import sys

CH = "cfdcaeb3-6a9e-47f8-a52b-060540f3fa68"
OUT = os.path.join("frontend", "notes", "data", "chapters", CH)
CHAPTER = {"id": CH, "number": 1, "name": "Real Numbers", "subject": "Mathematics", "class": 10}
AUTHOR = {"kind": "llm", "model": "gpt-6", "mode": "written in session", "spec": "v2 (professional)"}


# ---------------------------------------------------------------- block helpers
def P(i, text, level="core", quick=None, c=None):
    b = {"id": i, "type": "para", "level": level, "text": text}
    return _opt(b, quick, c)


def D(i, term, text, latex=None, quick=None, c=None):
    b = {"id": i, "type": "definition", "level": "core", "term": term, "text": text}
    if latex:
        b["latex"] = latex
    return _opt(b, quick, c)


def L(i, items, style="bullet", title=None, level="core", quick=None, c=None):
    b = {"id": i, "type": "list", "level": level, "style": style, "items": items}
    if title:
        b["title"] = title
    return _opt(b, quick, c)


def T(i, columns, rows, title=None, caption=None, level="core", quick=None, c=None):
    b = {"id": i, "type": "table", "level": level, "columns": columns, "rows": rows}
    if title:
        b["title"] = title
    if caption:
        b["caption"] = caption
    return _opt(b, quick, c)


def F(fig_id, tool, params, caption, c=None, controls=None):
    """A figure; tools with sliders get them in the notes. controls narrows or retunes them (see figures.js)."""
    b = {"id": "blk-" + fig_id, "type": "figure", "level": "core", "fig_id": fig_id, "tool": tool, "params": params, "caption": caption}
    if controls is not None:
        b["controls"] = controls
    return _opt(b, None, c)


def FX(i, name, latex, quick, where=None, note=None, c=None):
    """A key formula: its name, the LaTeX, what each symbol means and a one-line note."""
    b = {"id": i, "type": "formula", "level": "core", "name": name, "latex": latex}
    if where:
        b["where"] = [list(w) for w in where]
    if note:
        b["note"] = note
    return _opt(b, quick, c)


def EX(i, problem, steps, c=None, level="core", play=None):
    """A worked example: the problem and the solution step by step. play: one maths picture spec (or None) per step;
    the page then plays the steps with the scroll (worked_steps)."""
    b = {"id": i, "type": "example", "level": level, "problem": problem, "steps": steps}
    if play is not None:
        assert len(play) == len(steps), f"{i}: play needs one entry per step"
        b["play"] = play
    return _opt(b, None, c)


def EXS(i, code, n, ex, level="core", c=None):
    """A worked example played by the solution page's own player (inline in the notes). ex: problem, ask, steps, model
    (see examples.py): each step is (title, items); a string is a written line, a dict a moving maths picture, which
    may take a number from the lines before it ("in") and put its answer back into them ("out"). The solution is built
    and checked here with the solution build (experiments/solution_player/tools, blocks.run_checks); the plain steps
    (every written line) stay for Quick revision and the text edition."""
    tools = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "solution_player", "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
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
            "source": {"chapter_id": CH, "note_block": i},
            "meta": {"title": ex.get("title") or ex["ask"][:90], "chip": f"{CHAPTER['subject']} · Class {CHAPTER['class']} · {CHAPTER['name']}",
                     "subject": "Maths", "chapter": CHAPTER["name"], "class": CHAPTER["class"]},
            "question": {"type": "open", "stem": [ex["problem"]], "answer": None},
            "ask": ex["ask"], "steps": steps, "answer": {"model": ex["model"]}}
    rep, computed = blocks.run_checks(spec, i)
    if rep.errors:
        rep.print()
        raise SystemExit(f"{i}: the worked example's solution does not build")
    spec["computed"] = computed
    flat = [ln for st in steps for b in st["blocks"] if b["tool"] == "text" for ln in b["data"]["lines"]]
    return _opt({"id": i, "type": "example", "level": level, "problem": ex["problem"], "steps": flat, "solution": spec}, None, c)


def DER(i, title, given, steps, result, quick, level="core", c=None):
    b = {"id": i, "type": "derivation", "level": level, "title": title, "given": given,
         "steps": [{"latex": a, "why": w} for a, w in steps], "result": result}
    return _opt(b, quick, c)


def TRAP(i, text, quick, c=None):
    return _opt({"id": i, "type": "trap", "level": "more", "text": text}, quick, c)


def HOOK(i, text):
    return {"id": i, "type": "hook", "level": "more", "text": text}


def TIP(i, text):
    return {"id": i, "type": "tip", "level": "more", "text": text}


def TOP(i, prompt, average, topper, why, c=None):
    return _opt({"id": i, "type": "topper", "level": "more", "prompt": prompt, "average": average, "topper": topper, "why": why}, None, c)


def CHK(i, qs, explain=None, c=None):
    """qs: (question, [4 options], index of the correct option, why)."""
    b = {"id": i, "type": "check", "level": "more",
         "questions": [{"id": f"{i}-q{n + 1}", "q": q, "options": o, "answer": a, "why": w} for n, (q, o, a, w) in enumerate(qs)]}
    for q in b["questions"]:
        assert len(q["options"]) == 4 and 0 <= q["answer"] < 4, q["id"]
    if explain:
        b["explain"] = {"prompt": explain[0], "key_points": explain[1]}
    return _opt(b, None, c)


def _opt(b, quick, c):
    if quick:
        b["quick"] = quick
    if c:
        b["concepts"] = c
    return b


def note(number, topic_id, name, subtopics, concepts, recap, intro=None, intro_title=None):
    n = {"schema": "qx-notes/v1", "id": f"{CH[:8]}-{number}", "status": "draft", "generated_on": "2026-10-30",
         "reading_level": "class10-cbse", "language": "en",
         "source": f"NCERT Mathematics Class 10, Chapter 1 (Real Numbers), Section {number}",
         "chapter": CHAPTER, "topic": {"id": topic_id, "number": number, "name": name}, "author": AUTHOR,
         "concepts": concepts, "intro": intro or [], "subtopics": subtopics, "recap": recap}
    if intro_title:
        n["intro_title"] = intro_title
    return n


def sub(key, sid, name, blocks):
    return {"key": key, "id": sid, "name": name, "blocks": blocks}


def con(block, label, tip):
    return {"label": label, "block": block, "tip": tip}


NOTES = []
