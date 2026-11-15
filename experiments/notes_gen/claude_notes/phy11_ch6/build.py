"""Builders for Class 11 Physics chapter 6 notes."""
import json
import os
import sys

CH = "947d3c10-b14d-41c0-a23c-59db601bf2be"
OUT = os.path.join("frontend", "notes", "data", "chapters", CH)
CHAPTER = {"id": CH, "number": 6, "name": "Systems Of Particles And Rotational Motion", "subject": "Physics", "class": 11}
AUTHOR = {"kind": "llm", "model": "gpt-6.1-terra", "mode": "written in session", "spec": "v2 (professional)"}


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


def EX(i, problem, steps, c=None, level="core"):
    """A worked example: the problem and the solution step by step."""
    return _opt({"id": i, "type": "example", "level": level, "problem": problem, "steps": steps}, None, c)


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
    n = {"schema": "qx-notes/v1", "id": f"{CH[:8]}-{number}", "status": "draft", "generated_on": "2026-11-14",
         "reading_level": "class11-neet", "language": "en",
         "source": f"NCERT Physics Class 11, Chapter 6 (Systems Of Particles And Rotational Motion), Section {number}",
         "chapter": CHAPTER, "topic": {"id": topic_id, "number": number, "name": name}, "author": AUTHOR,
         "concepts": concepts, "intro": intro or [], "subtopics": subtopics, "recap": recap}
    if intro_title:
        n["intro_title"] = intro_title
    return n


def sub(key, sid, name, blocks):
    return {"key": key, "id": sid, "name": name, "blocks": blocks}


def con(block, label, tip):
    return {"label": label, "block": block, "tip": tip}


# ---------------------------------------------------------------- spec v3 presentation helpers (see note_spec_v3.md)
def CORE(b):
    """Traps and tips the average student must not miss are shown open, not behind a chip."""
    b["level"] = "core"
    return b


def SEE(b, *items):
    """Attach the notes' existing explainer tools (explainer-catalog.js) under a block as "See it" chips."""
    b["see"] = list(items)
    return b


def CONTRAST(i, title, figure, sides, verdict, c=None, caption=None):
    """Presentation: one shared scene, two cases side by side under it (coloured title + facts), the verdict."""
    b = {"id": i, "type": "contrast", "level": "core", "title": title, "figure": figure, "sides": sides, "verdict": verdict}
    if caption:
        b["caption"] = caption
    return _opt(b, None, c)


def CARDS(i, title, cards, caption=None, c=None):
    """Presentation: twin formula cards, each with the story's numbers put in and the answer large in its colour."""
    b = {"id": i, "type": "cards", "level": "core", "title": title, "cards": cards}
    if caption:
        b["caption"] = caption
    return _opt(b, None, c)


NOTES = []


# Calculating worked examples use the shared solution player.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from solved_example import solved_example

def EXS(i, n, ex):
    return solved_example(i, CHAPTER, "PHYS", n, ex)
