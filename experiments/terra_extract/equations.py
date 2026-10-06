"""
Per numbered equation: Terra's LaTeX next to what the current pipeline stored (chunk text around the number + the
chunk's checked `formulas`). Written to out/<key>.equations.json for the image check and the Jev judge.

python experiments/terra_extract/equations.py gravitation
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from run import CHAPTERS, OUT, stored_chunks  # noqa: E402


def terra_equations(text, seq):
    """{number: (page, latex)}: the display maths just before each printed (seq.n)."""
    out, page = {}, 0
    for part in re.split(r"(<<<PAGE \d+>>>)", text):
        m = re.match(r"<<<PAGE (\d+)>>>", part)
        if m:
            page = int(m.group(1))
            continue
        for em in re.finditer(r"((?:\$\$[^$]+\$\$\s*)+)\(\s*(%d\.\d+)\s*\)" % seq, part):
            out.setdefault(em.group(2), (page, " ".join(x.strip() for x in re.findall(r"\$\$([^$]+)\$\$", em.group(1)))))
    return out


def stored_equations(rows, seq):
    """{number: {page, text, formulas}}: ~220 chars of stored chunk text before (seq.n) and that chunk's formulas."""
    out = {}
    for r in rows:
        t = r["chunk_text"]
        for m in re.finditer(r"\(\s*(%d\s*\.\s*\d+)\s*\)" % seq, t):
            num = re.sub(r"\s", "", m.group(1))
            if num in out:
                continue
            before = t[max(0, m.start() - 220):m.start()]
            if re.search(r"(?i)(eq\.?|equation|from|using)\s*$", before):   # a reference to the equation, not the equation
                continue
            out[num] = {"page": r["page_start"], "text": before + m.group(0),
                        "formulas": [f"{f['latex']}" for f in (r.get("formulas") or [])]}
    return out


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else "gravitation"
    ch = next(c for c in CHAPTERS if c["key"] == key)
    terra = terra_equations(json.load(open(os.path.join(OUT, f"{key}.terra.json"), encoding="utf-8"))["text"], ch["seq"])
    old = stored_equations(stored_chunks(ch), ch["seq"])
    nums = sorted(set(terra) | set(old), key=lambda n: int(n.split(".")[1]))
    rows = [{"number": n, "terra_page": terra.get(n, (None, None))[0], "terra": terra.get(n, (None, None))[1],
             "old_page": (old.get(n) or {}).get("page"), "old_text": (old.get(n) or {}).get("text"),
             "old_formulas": (old.get(n) or {}).get("formulas")} for n in nums]
    json.dump(rows, open(os.path.join(OUT, f"{key}.equations.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in rows:
        print(f"\n=== ({r['number']})  terra p{r['terra_page']} | old p{r['old_page']}")
        print("TERRA:", r["terra"])
        print("OLD  :", (r["old_text"] or "")[-160:].replace("\n", " "))
        print("OLD F:", r["old_formulas"])
