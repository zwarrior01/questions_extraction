"""Biology Class 11, Ch 2 Biological Classification: study notes written by Claude in session (no house style).
Sources for frontend/notes/data/chapters/<chapter>/; rebuild with: python experiments/notes_gen/claude_notes/bio11_ch2/run.py
Builds frontend/notes/data/chapters/<chapter>/<n>.note.json for 2.1-2.6. Run from the repo root."""
import json
import os
import sys

CH = "1d2be7d4-68f4-4734-9583-f72f2d553df1"
OUT = os.path.join("frontend", "notes", "data", "chapters", CH)
CHAPTER = {"id": CH, "number": 2, "name": "Biological Classification", "subject": "Biology", "class": 11}
AUTHOR = {"kind": "llm", "model": "claude-opus-5-5", "mode": "written in session", "spec": "free (no house style)"}


# ---------------------------------------------------------------- block helpers
def P(i, text, level="core", quick=None, c=None):
    b = {"id": i, "type": "para", "level": level, "text": text}
    return _opt(b, quick, c)


def D(i, term, text, quick, c=None, latex=None):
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


def F(fig_id, tool, params, caption, c=None):
    b = {"id": "blk-" + fig_id, "type": "figure", "level": "core", "fig_id": fig_id, "tool": tool, "params": params, "caption": caption}
    return _opt(b, None, c)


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
    n = {"schema": "qx-notes/v1", "id": f"{CH[:8]}-{number}", "status": "draft", "generated_on": "2026-10-01",
         "reading_level": "class11-neet", "language": "en",
         "source": f"NCERT Biology Class 11, Chapter 2 (Biological Classification), Section {number}",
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
