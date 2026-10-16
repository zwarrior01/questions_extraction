"""Render the pages that may hold a chapter's questions, using a keyword file.

    python find_pages.py <keywords.txt> <pdf-dir> <out-dir> <text.json> [<ocr.json>]

keywords.txt: one regular expression per line (case-insensitive); '#' starts a comment. A page is kept if any
keyword matches its text (text layer, or OCR for scans). Keep the keywords broad: the reading agent discards false
hits, while a missed page is a missed question. Writes PNGs (2x) and <out-dir>/pages.json.
"""
import json, os, re, sys
import pypdfium2 as p

kw_file, pdf_dir, out_dir, *texts = sys.argv[1:]
kws = [l.split("#")[0].strip() for l in open(kw_file)]
KW = re.compile("|".join(k for k in kws if k), re.I)
pages = {}
for n, f in enumerate(texts):
    is_ocr = n == 1                      # second file is OCR output: use every paper in it
    for k, pg in json.load(open(f)).items():
        if is_ocr or sum(map(len, pg)) >= 2000:
            pages.setdefault(k, set()).update(i for i, t in enumerate(pg) if KW.search(t))
os.makedirs(out_dir, exist_ok=True)
for k, idx in pages.items():
    if not idx:
        continue
    d = p.PdfDocument(os.path.join(pdf_dir, k + ".pdf"))
    for i in sorted(idx):
        d[i].render(scale=2).to_pil().save(os.path.join(out_dir, f"{k}_p{i + 1:02d}.png"))
json.dump({k: sorted(i + 1 for i in v) for k, v in pages.items()}, open(os.path.join(out_dir, "pages.json"), "w"), indent=1)
print(sum(map(len, pages.values())), "pages rendered")
