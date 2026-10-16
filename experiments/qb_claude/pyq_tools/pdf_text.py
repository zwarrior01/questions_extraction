"""Text layer of every page of every PDF in a folder -> {file: [page texts]}.

    python pdf_text.py <pdf-dir> <text.json> [--glob 'ja_*.pdf']

Papers with almost no text (< 2000 characters) are scans: run ocr_scans.py on them.
"""
import glob, json, os, sys
import pypdfium2 as p

pat = sys.argv[sys.argv.index("--glob") + 1] if "--glob" in sys.argv else "*.pdf"
out = {}
for f in sorted(glob.glob(os.path.join(sys.argv[1], pat))):
    d = p.PdfDocument(f)
    out[os.path.basename(f)[:-4]] = [d[i].get_textpage().get_text_range() for i in range(len(d))]
json.dump(out, open(sys.argv[2], "w"))
for k, v in out.items():
    print(k, len(v), "pages", sum(map(len, v)), "chars", "(scan: OCR it)" if sum(map(len, v)) < 2000 else "")
