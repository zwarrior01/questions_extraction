"""OCR the scanned papers (those with no text layer) -> {file: [page texts]}. Resumable.

    <ocr-venv>/bin/python -I ocr_scans.py <text.json> <pdf-dir> <ocr.json>

Uses RapidOCR (see requirements.txt). About 20-30 s per page on CPU; run it in the background.
"""
import glob, json, os, sys
import numpy as np, pypdfium2 as p
from rapidocr_onnxruntime import RapidOCR

ocr = RapidOCR()
text = json.load(open(sys.argv[1]))
out_path = sys.argv[3]
out = json.load(open(out_path)) if os.path.exists(out_path) else {}
for f in sorted(glob.glob(os.path.join(sys.argv[2], "*.pdf"))):
    k = os.path.basename(f)[:-4]
    if sum(map(len, text.get(k, []))) >= 2000 or k in out or k.endswith("_keys"):
        continue
    d = p.PdfDocument(f); pages = []
    for i in range(len(d)):
        res, _ = ocr(np.array(d[i].render(scale=2).to_pil().convert("RGB")))
        pages.append("\n".join(r[1] for r in (res or [])))
    out[k] = pages
    json.dump(out, open(out_path, "w"))
    print(k, len(pages), "pages", flush=True)
