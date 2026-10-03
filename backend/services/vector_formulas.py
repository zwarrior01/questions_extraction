"""
Vector notation for the stored formulas of textbook chunks.

The chunk check (chunk_verification) wrote every formula of a chunk in LaTeX, but from plain text: NCERT prints
vectors in bold, the PDF text has no bold, so r and F came out as plain letters, and a vector equation and its
scalar form (Eqs. 6.21 and 6.22) were stored the same way. pdf_text.extract_pages(mark_vectors=True) recovers
the bold letters as **r**; this module gives Muse each chunk's marked text with its stored formulas and asks for
the same formulas with \\vec{} on the vectors. One call per section, cached by prompt.

Code validates every answer, and keeps the stored formulas whenever it is not sure:
- each formula must be the stored one with only the vector notation changed (same skeleton), else the stored one
  is kept; a different number of formulas keeps the whole stored list;
- a \\vec{x} on a Latin letter is allowed only if x is printed bold somewhere in the chunk, else it is unwrapped
  (bold Greek letters are faked in the PDF and detected less reliably, so they are not checked).
The book is not always consistent (F3 printed plain in F1 + F2 + F3 = 0, f = μN printed bold), so the prompt asks
for consistent vector sums and scalar magnitude laws.

    python -m backend.services.vector_formulas <chapter_id> <pdf path> [--write]
    python -m backend.services.vector_formulas --drawn [--write]      (maths typed in from page images)
Without --write it is a dry run: the report (data/chunk_reports/<chapter_id>.vectors.json) shows every change.
"""

import json
import os
import re
import sys
import time
from typing import Any, Dict, List, Tuple

GREEK = {"alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "Delta": "Δ", "theta": "θ", "lambda": "λ", "mu": "μ",
         "tau": "τ", "omega": "ω", "Omega": "Ω", "phi": "φ", "rho": "ρ", "sigma": "σ", "epsilon": "ε", "nu": "ν"}
VEC = re.compile(r"\\(?:vec|mathbf|boldsymbol)\s*\{\s*(\\[A-Za-z]+|[A-Za-z])[^{}]*\}")


def section_prompt(chapter_name: str, section: str, items: List[Tuple[str, str, List[Dict[str, Any]]]]) -> str:
    body = "\n\n".join(f"[{cid}]\n<<<\n{text}\n>>>\nformulas: {json.dumps(forms, ensure_ascii=False)}"
                       for cid, text, forms in items)
    return (
        f"Below are text chunks of the NCERT chapter \"{chapter_name}\", section \"{section}\", each with the formulas "
        "already extracted from it. In the chunk text, **x** marks a letter printed in BOLD in the book: a vector. The "
        "same letter not bold is a magnitude (a scalar). Equations in the text can be garbled (fractions split over "
        "lines); use the marks only to know which symbols are vectors.\n\n"
        "For every chunk, return its formulas with each vector written as \\vec{x} (subscripts stay outside: "
        "\\vec{F}_{ext}; unit vectors stay \\hat{i}, \\hat{j}, \\hat{k}; a bold zero vector is \\vec{0}). Leave scalars "
        "plain. Keep every formula, its order, its meaning and its equation number; change nothing else (do not add "
        "terms, steps or labels). If a vector equation and its scalar form were written the same way, the marks tell "
        "you which one is the vector form. The book is sometimes inconsistent: in a vector sum such as F1 + F2 + F3 = 0, "
        "write every term as a vector even if one is printed plain; and a law between magnitudes (such as f = μN, "
        "W = Fd cos θ, v² = u² + 2as) stays scalar even where a letter is printed bold.\n\n"
        "Return ONLY JSON: {\"chunks\": [{\"id\": \"c0\", \"formulas\": [{\"latex\": \"\", \"meaning\": \"\"}]}]}\n\n"
        f"Chunks:\n{body}\n")


def bold_symbols(marked: str) -> set:
    return {ch for run in re.findall(r"\*\*([^\W\d_]+)\*\*", marked or "") for ch in run}


def _symbol(arg: str) -> str:
    return GREEK.get(arg[1:], arg[1:]) if arg.startswith("\\") else arg


def unwrap_vectors(latex: str) -> str:
    return re.sub(r"\\(?:vec|mathbf|boldsymbol)\s*\{([^{}]*)\}", r"\1", latex)


def skeleton(latex: str) -> str:
    """A formula with its vector notation and spacing removed, to check that only the notation changed."""
    t = unwrap_vectors(latex or "")
    t = re.sub(r"\\hat\s*\{([^{}]*)\}", r"\1", t)
    t = re.sub(r"\\tag\s*\{([^{}]*)\}", r"(\1)", t)
    t = re.sub(r"\\(?:quad|qquad|left|right|,|;|!|:)|\s", "", t)
    return t.replace("\\cdot", ".").replace("\\max", "max").replace("{", "").replace("}", "")


def check_formulas(old: List[Dict[str, Any]], new: List[Dict[str, Any]], text: str, marked: str) -> Tuple[List[Dict[str, Any]], List[str]]:
    """(formulas to keep, notes). Each answer formula must be the stored one with only the vector notation changed;
    otherwise the stored formula is kept. A different number of formulas keeps the whole stored list."""
    notes, bold = [], bold_symbols(marked)
    new = [f for f in new if isinstance(f, dict) and f.get("latex")]
    if len(new) != len(old):
        return old, [f"kept the stored formulas (answer had {len(new)} formulas, stored {len(old)})"]
    out = []
    for f_old, f in zip(old, new):

        def keep_if_bold(m):
            # bold Greek letters are the weak spot of the detection (faked bold), so only Latin ones are checked;
            # a name like OP or ds counts when any of its letters is bold
            inner = m.group(0)[m.group(0).index("{") + 1:-1]
            if m.group(1).startswith("\\") or m.group(1) == "0" or any(ch in bold for ch in re.sub(r"_.*", "", inner) if ch.isalpha()):
                return m.group(0)
            notes.append(f"unwrapped {m.group(0)} (not bold in the book here)")
            return inner
        latex = VEC.sub(keep_if_bold, f["latex"])
        if skeleton(latex) != skeleton(f_old["latex"]):
            notes.append(f"kept {f_old['latex']} (answer changed more than the notation: {latex})")
            out.append(f_old)
        else:
            out.append({**f_old, "latex": latex})
    return out, notes


def _cache_dir() -> str:
    from backend.services.chunk_verification import _data_dir
    return os.path.join(_data_dir(), "chunk_reports", "cache")


def refresh_chapter(chapter_id: str, pdf_bytes: bytes, write: bool = False) -> Dict[str, Any]:
    from backend.services.chunk_verification import _cached_ask, _data_dir
    from backend.services.pdf_text import extract_pages, marked_slices
    from backend.services.supabase_service import get_supabase_client
    client = get_supabase_client()
    from backend.services.chapter_sources import get_chapter_record
    name = (get_chapter_record(chapter_id) or {}).get("name") or chapter_id
    rows = client.table("textbook_chunks").select("id,section_number,page_start,chunk_text,formulas") \
        .eq("chapter_id", chapter_id).execute().data or []
    rows.sort(key=lambda r: (r.get("page_start") or 0))
    marked_pages, _ = extract_pages(pdf_bytes, mark_vectors=True)
    slices = marked_slices([r["chunk_text"] for r in rows], marked_pages)

    report: Dict[str, Any] = {"chapter": name, "checked_at": time.strftime("%Y-%m-%d %H:%M"), "chunks": len(rows),
                              "not_located": 0, "no_vectors": 0, "sections": {}, "changes": []}
    groups: Dict[str, List[int]] = {}
    for i, r in enumerate(rows):
        if not r.get("formulas"):
            continue
        if slices[i] is None:
            report["not_located"] += 1
            continue
        if not bold_symbols(slices[i]):
            report["no_vectors"] += 1
            continue
        groups.setdefault(r.get("section_number") or "end", []).append(i)
    prompts, members = {}, {}
    for sec, idx in groups.items():
        items = [(f"c{k}", slices[i], rows[i]["formulas"]) for k, i in enumerate(idx)]
        prompts[sec] = section_prompt(name, sec, items)
        members[sec] = idx
    answers, cost = _cached_ask(prompts, f"vectors {name}", _cache_dir())
    report["cost"] = cost

    updates = []
    for sec, idx in members.items():
        ans = answers.get(sec) or {}
        by_id = {c.get("id"): c for c in ans.get("chunks") or [] if isinstance(c, dict)}
        changed = 0
        for k, i in enumerate(idx):
            old = rows[i]["formulas"]
            new, notes = check_formulas(old, (by_id.get(f"c{k}") or {}).get("formulas") or [], rows[i]["chunk_text"], slices[i])
            if new != old:
                changed += 1
                updates.append((rows[i]["id"], new))
                report["changes"].append({"section": sec, "id": rows[i]["id"],
                                          "before": [f["latex"] for f in old], "after": [f["latex"] for f in new], "notes": notes})
            elif notes:
                report["changes"].append({"section": sec, "id": rows[i]["id"], "unchanged": True, "notes": notes})
        report["sections"][sec] = {"chunks": len(idx), "changed": changed, "model": ans.get("_model")}
    report["updated"] = len(updates)
    if write:
        for cid, forms in updates:
            client.table("textbook_chunks").update({"formulas": forms}).eq("id", cid).execute()
        report["written"] = True
    path = os.path.join(_data_dir(), "chunk_reports", f"{chapter_id}.vectors.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    report["report"] = path
    return report


def add_drawn_maths(path: str = None, write: bool = False) -> List[Dict[str, Any]]:
    """Adds the maths typed in from page images (data/drawn_maths.json: equations the PDF draws as shapes) to the
    formulas of the chunk containing each entry's anchor. Formulas already stored are not added twice."""
    from backend.services.chunk_verification import _data_dir
    from backend.services.supabase_service import get_supabase_client
    client = get_supabase_client()
    fixes = json.load(open(path or os.path.join(_data_dir(), "drawn_maths.json"), encoding="utf-8"))["fixes"]
    norm = lambda x: re.sub(r"\s", "", x)      # noqa: E731
    rows_by_chapter, out = {}, []
    for fx in fixes:
        rows = rows_by_chapter.setdefault(fx["chapter_id"], client.table("textbook_chunks").select("id,chunk_text,formulas")
                                          .eq("chapter_id", fx["chapter_id"]).execute().data or [])
        hits = [r for r in rows if fx["anchor"] in r["chunk_text"]]
        if not hits:
            out.append({"anchor": fx["anchor"], "error": "no chunk contains the anchor"})
            continue
        # chunks overlap: the drawn maths comes right after the anchor, so take the chunk with the most text after it
        r = max(hits, key=lambda h: len(h["chunk_text"]) - h["chunk_text"].index(fx["anchor"]))
        have = {norm(f["latex"]) for f in r.get("formulas") or []}
        new = [dict(f, source="page image") for f in fx["formulas"] if norm(f["latex"]) not in have]
        if new:
            r["formulas"] = (r.get("formulas") or []) + new
            if write:
                client.table("textbook_chunks").update({"formulas": r["formulas"]}).eq("id", r["id"]).execute()
        out.append({"anchor": fx["anchor"], "chunk": r["id"], "added": len(new)})
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["--drawn"]:
        for row in add_drawn_maths(write="--write" in sys.argv):
            print(row)
        sys.exit(0)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    rep = refresh_chapter(args[0], open(args[1], "rb").read(), write="--write" in sys.argv)
    print(json.dumps({k: rep[k] for k in ("chapter", "chunks", "not_located", "no_vectors", "updated", "report")}, ensure_ascii=False),
          "usd", rep["cost"].get("usd"), "errors", rep["cost"].get("errors"))
