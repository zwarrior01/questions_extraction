#!/usr/bin/env python3
"""Crop a known region of a locally available PDF page. Does NOT extract text."""
import argparse
from pathlib import Path
import fitz

def main():
    p=argparse.ArgumentParser()
    p.add_argument("pdf",type=Path)
    p.add_argument("--page",type=int,required=True,help="1-based PDF page")
    p.add_argument("--bbox",nargs=4,type=float,required=True,metavar=("X0","Y0","X1","Y1"))
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--scale",type=float,default=2.5)
    a=p.parse_args()
    if a.out.exists():p.error("Output exists; refusing overwrite")
    with fitz.open(a.pdf) as doc:
        if not 1<=a.page<=len(doc):p.error("Page out of range")
        page=doc[a.page-1]
        rect=fitz.Rect(*a.bbox)
        if rect.is_empty or rect.is_infinite or not page.rect.contains(rect):p.error("Invalid bbox")
        if a.scale<=0 or a.scale>6:p.error("Scale out of range")
        a.out.parent.mkdir(parents=True,exist_ok=True)
        page.get_pixmap(matrix=fitz.Matrix(a.scale,a.scale),clip=rect,alpha=False).save(a.out)
    print(f"Cropped image to {a.out}; manually inspect and record figure filename in questions.csv")
if __name__=="__main__":main()
