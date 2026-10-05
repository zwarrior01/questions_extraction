"""
Is anything in the replaced (classic) chunks missing from the new Terra chunks? Code only, no models.
Old rows: backend/data/chunk_backups/<chapter_id>-<stamp>.json (latest); new rows: textbook_chunks now.

1. Text: every old prose passage of 6+ words that is not in the new text (formulas compared separately).
2. Subtopics: for each old chunk with a subtopic, the new chunk its text landed in, and whether the subtopic agrees.
3. Formulas: old (Muse) formulas whose normalised LaTeX is not among the new formulas or in the new text.
4. Key terms: old key terms that appear nowhere in the new chapter text.

python experiments/terra_extract/compare_old_new.py
"""
import difflib
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
CHAPTERS = {"002ac91b-31ff-47fa-8e9e-8c008f559dcc": "Gravitation", "947d3c10-b14d-41c0-a23c-59db601bf2be": "Rotation"}


def prose(s):
    s = re.sub(r"\$\$.*?\$\$|\$[^$]*\$", " ", s or "", flags=re.S)
    return re.findall(r"[a-z]{2,}", s.replace("**", "").lower())


def norm_latex(s):
    s = (s or "").replace("\\dfrac", "\\frac").replace("\\vec", "\\mathbf").replace("\\boldsymbol", "\\mathbf")
    s = re.sub(r"\\(left|right|,|;|!|quad|qquad|text|mathrm|displaystyle)", "", s)
    s = re.sub(r"\\mathbf\{(\w)\}", r"\1", s)        # bold vector or plain letter: same symbol
    s = re.sub(r"\(\s*Eq\.?.*?\)|\(\d+\.\d+\)", "", s)
    return re.sub(r"[\s{}]", "", s)


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, "backend", ".env"))
    from backend.services.supabase_service import get_supabase_client
    sb = get_supabase_client()
    names = {s["id"]: s["name"] for s in sb.table("subtopics").select("id,name").execute().data}
    out = {}
    for cid, title in CHAPTERS.items():
        path = sorted(f for f in glob.glob(os.path.join(ROOT, "backend", "data", "chunk_backups", f"{cid}-2026*.json"))
                      if not f.endswith(".report.json"))[-1]
        old = json.load(open(path, encoding="utf-8"))["rows"]
        new = sb.table("textbook_chunks").select("chunk_text,subtopic_id,section_number,formulas,key_terms").eq("chapter_id", cid).execute().data
        old.sort(key=lambda r: ([int(x) for x in re.findall(r"\d+", r.get("section_number") or "")] or [999], r["page_start"] or 0))
        # 1. text
        ow = [w for r in old for w in prose(r["chunk_text"])]
        nw_by_chunk = [prose(r["chunk_text"]) for r in new]
        nw = [w for ws in nw_by_chunk for w in ws]
        new_set_text = " ".join(nw)
        sm = difflib.SequenceMatcher(None, ow, nw, autojunk=False)
        missing = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag in ("delete", "replace") and i2 - i1 >= 6:
                run = " ".join(ow[i1:i2])
                # chunk overlap repeats text in the old rows: a run that exists anywhere in the new text is not missing
                probes = [" ".join(ow[k:k + 6]) for k in range(i1, i2 - 5, 3)]
                if sum(p in new_set_text for p in probes) / max(1, len(probes)) < 0.5:
                    missing.append(run)
        # 2. subtopic placement: the new chunk sharing most 5-word shingles with each old chunk
        def shingles(ws):
            return {" ".join(ws[k:k + 5]) for k in range(len(ws) - 4)}
        new_sh = [shingles(ws) for ws in nw_by_chunk]
        agree = disagree = 0
        moves = []
        for r in old:
            if not r.get("subtopic_id"):
                continue
            sh = shingles(prose(r["chunk_text"]))
            if not sh:
                continue
            best = max(range(len(new)), key=lambda j: len(sh & new_sh[j]))
            if len(sh & new_sh[best]) / len(sh) < 0.3:
                continue
            if new[best]["subtopic_id"] == r["subtopic_id"]:
                agree += 1
            else:
                disagree += 1
                moves.append({"old": names.get(r["subtopic_id"]), "new": names.get(new[best]["subtopic_id"]),
                              "text": " ".join(prose(r["chunk_text"])[:14])})
        # 3. formulas
        new_forms = {norm_latex(f["latex"]) for r in new for f in r.get("formulas") or []}
        new_text_norm = norm_latex(" ".join(r["chunk_text"] for r in new))
        old_forms = [(f["latex"], f.get("meaning") or "") for r in old for f in r.get("formulas") or []]
        lost = [(l, m) for l, m in old_forms if norm_latex(l) not in new_forms and norm_latex(l) not in new_text_norm]
        # 4. key terms
        plain_new = " ".join(r["chunk_text"] for r in new).replace("**", "").lower()
        old_terms = sorted({t for r in old for t in r.get("key_terms") or []})
        terms_gone = [t for t in old_terms if t.lower() not in plain_new]
        out[title] = {"old_rows": len(old), "new_rows": len(new), "old_words": len(ow), "new_words": len(nw),
                      "text_missing_runs": missing, "subtopic_agree": agree, "subtopic_disagree": disagree, "moves": moves,
                      "old_formulas": len(old_forms), "old_formulas_not_in_new": lost, "old_key_terms": len(old_terms),
                      "old_key_terms_not_in_new_text": terms_gone}
        print(f"\n=== {title}: {len(old)} old rows -> {len(new)} new rows; words {len(ow)} -> {len(nw)}")
        print(f"text: {len(missing)} old passages (6+ words) not in the new text")
        for m in missing[:12]:
            print("   -", m[:150])
        print(f"subtopics: {agree} old chunks land in the same subtopic, {disagree} in a different one")
        for m in moves[:40]:
            print(f"   - '{m['text']}...'  old: {m['old']}  ->  new: {m['new']}")
        print(f"formulas: {len(lost)} of {len(old_forms)} old formulas not found in the new chunks")
        for l, m in lost[:40]:
            print(f"   - {l}   [{m}]")
        print(f"key terms: {len(terms_gone)} of {len(old_terms)} old key terms appear nowhere in the new text: {terms_gone[:30]}")
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "compare_old_new.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
