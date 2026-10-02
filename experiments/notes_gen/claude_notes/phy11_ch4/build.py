"""Physics Class 11, Ch 4 Laws of Motion: study notes written by Claude in session, with live figures.
Sources for frontend/notes/data/chapters/<chapter>/; rebuild with: python experiments/notes_gen/claude_notes/phy11_ch4/run.py
Builds frontend/notes/data/chapters/<chapter>/<n>.note.json for 4.1-4.11. Run from the repo root.
Figures come from the chapter's figure bank (BF), so the notes and the bank never drift apart."""
import json
import os
import re
import sys

CH = "70e43fcc-4ea1-4294-8d81-b6a797b5ca8a"
OUT = os.path.join("frontend", "notes", "data", "chapters", CH)
CHAPTER = {"id": CH, "number": 4, "name": "Laws of Motion", "subject": "Physics", "class": 11}
AUTHOR = {"kind": "llm", "model": "claude-opus-5-5", "mode": "written in session", "spec": "v2 (professional)"}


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


_BANK = None
PREFIX = "phy11-04-"


def bank():
    global _BANK
    if _BANK is None:
        path = os.path.join("frontend", "notes", "data", "figures", f"{CH}.json")
        _BANK = {f["id"]: f for f in json.load(open(path, encoding="utf-8"))["figures"]}
    return _BANK


def BF(bank_id, caption, c=None, controls=None, **override):
    """A figure taken from the chapter's figure bank (same fig_id, tool and params), with the note's own caption.
    override: extra or changed params for an upgrade in the notes (the bank keeps the book version)."""
    f = bank()[bank_id]
    params = json.loads(json.dumps(f["params"]))
    params.update(override)
    return F(bank_id, f["tool"], params, caption, c=c, controls=controls)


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


LINK = re.compile(r"\{\{@([\w-]+)(?:/([\w-]+))?:([^|{}]+)\|(.+?)\}\}")


def _target(fig, panel, ref):
    """{{@fig-4-7/b:F_3|…}} → ("phy11-04-fig-4-7-b", "vector-4"). panel: a panel letter, or any sub-drawing id (a-fbd, fb).
    ref is a vector's label (or name) in a vector_diagram, else the part id itself (force-mg, path, A …); run.py checks
    that the part is really drawn."""
    f = bank()[PREFIX + fig]
    tool, params, target = f["tool"], f["params"], PREFIX + fig
    if panel and len(panel) == 1 and tool == "panels":
        q = params["panels"][ord(panel) - 97]
        tool, params, target = q["tool"], q.get("params") or {}, f"{target}-{panel}"
    elif panel:                       # a drawing inside a figure or a panel: its own part ids
        return f"{target}-{panel}", ref
    if tool == "vector_diagram":
        for i, v in enumerate(params.get("vectors") or []):
            if ref in (v.get("label"), v.get("name")):
                return target, f"vector-{i + 1}"
        if ref.startswith("vector-") or ref in ("points", "axes", "compass") or ref.startswith("curve-"):
            return target, ref
        raise KeyError(f"no vector labelled {ref!r} in {target}")
    return target, ref


def resolve_links(x):
    """Turn the short link form {{@fig/panel:label|text}} into {{figure.part|text}} everywhere in a note."""
    if isinstance(x, dict):
        return {k: resolve_links(v) for k, v in x.items()}
    if isinstance(x, list):
        return [resolve_links(v) for v in x]
    if isinstance(x, str) and "{{@" in x:
        def sub_(m):
            t, part = _target(m.group(1), m.group(2), m.group(3).strip())
            return "{{" + t + "." + part + "|" + m.group(4) + "}}"
        return LINK.sub(sub_, x)
    return x


def note(number, topic_id, name, subtopics, concepts, recap, intro=None, intro_title=None):
    subtopics, intro = resolve_links(subtopics), resolve_links(intro)
    n = {"schema": "qx-notes/v1", "id": f"{CH[:8]}-{number}", "status": "draft", "generated_on": "2026-10-02",
         "reading_level": "class11-neet", "language": "en",
         "source": f"NCERT Physics Class 11, Chapter 4 (Laws of Motion), Section {number}",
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
