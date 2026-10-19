#!/usr/bin/env python3
"""Diagnose original NCERT PDF font encoding and compare OCR. Read only."""
import collections
import pathlib
import fitz
from chem11_ch4 import download

dest=pathlib.Path("/tmp/ch4_original_ncert.pdf")
download("https://ncert.nic.in/textbook/pdf/kech104.pdf",dest)
with fitz.open(dest) as doc:
    print("PAGE_COUNT",len(doc),flush=True)
    for i in (0,2,12,21,32,34):
        p=doc[i]
        d=p.get_text("dict")
        print("FONT_XREF_PAGE",i+1,repr(p.get_fonts(full=True)),flush=True)
        spans=[s for b in d["blocks"] if b["type"]==0 for line in b["lines"] for s in line["spans"]]
        counts=collections.Counter()
        samples=collections.defaultdict(list)
        for span in spans:
            key=span["font"]
            counts[key]+=len(span["text"])
            if len(samples[key])<12:
                samples[key].append(repr(span["text"][:100]))
        print("\nPDF PAGE",i+1, "fonts=",dict(counts),flush=True)
        for f,ss in samples.items():
            print(" FONT",repr(f)," | ".join(ss[:8]),flush=True)
    for i in (2,12,21):
        p=doc[i]
        img=p.get_pixmap(matrix=fitz.Matrix(2,2),alpha=False)
        fn=f"/tmp/ch4_test_{i+1:02}.png";img.save(fn)
        import subprocess
        ocr=subprocess.run(["tesseract",fn,"stdout","-l","eng","--psm","3"],capture_output=True,text=True,timeout=110)
        print("OCR PAGE",i+1,ocr.returncode,repr(ocr.stdout[:1900]),flush=True)
