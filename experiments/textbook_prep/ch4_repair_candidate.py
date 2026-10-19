#!/usr/bin/env python3
"""Deterministic original-PDF text repair for NCERT Class 11 Chemistry Chapter 4.

Read-only. Produces candidate JSON and QA report. No Supabase writes or notes.
A font's glyph codes were PDF-extracted with a -29 shift; recover only spans
matching strong corruption signatures and retain all source page/line positions.
"""
import collections
import json
import pathlib
import re
import sys
import unicodedata

import fitz
import chem11_ch4 as original

CHAPTER="89087082-8c54-474e-a7b2-6ecf46e022e2"
URL="https://ncert.nic.in/textbook/pdf/kech104.pdf"

# +29 maps '7he'->'The', 'FoYalent'->'covalent', 'e[Slain'->'explain',
# control-code digits 0x14->1, 0x1c->9, raw punctuation -> readable Latin.
# A span is decoded only if unmistakably drawn from the damaged encoding.
BAD_MIDCASE=re.compile(r"[a-z][FSY][a-z]|[a-z][FYS]\b|\b[0-9][a-z]{2,}|\b[a-z]{1,4}[\[\]\\|][a-z]")
BAD_PREFIX=re.compile(r"^[0-9:$%&/)+*][a-z]{2,}")
BAD_PUNCT=re.compile(r"[\[\]<>\\|]|[\x0b-\x1f]")
PROTECTED=re.compile(r"^[A-Z][a-z]?[0-9]*[A-Z][a-z]?[0-9]*$|^\[[A-Z][a-z]?\]$")

def is_encoded(span):
    if any(11<=ord(x)<=31 for x in span): return True
    token=span.strip()
    if not token: return False
    if PROTECTED.fullmatch(token): return False
    return bool(BAD_MIDCASE.search(token) or BAD_PREFIX.search(token) or BAD_PUNCT.search(token) or
        re.search(r"\b[.:\-$%/+][a-z]{3,}",token))

def shift(c):
    if c in "\n\t\r ": return c
    if 11 <= ord(c) <= 96: return chr(ord(c)+29)
    return c

def repair(s, font):
    if font!="BookmanOldStyle": return s
    if not is_encoded(s): return s.replace("\x87","•")
    return "".join(shift(c) for c in s).replace("\x87","•")

stats=collections.Counter()
examples=[]
def corrected_block_data(page):
    data=page.get_text("dict")
    result=[]
    for b in data["blocks"]:
        if b.get("type")!=0: continue
        lines=[]
        for line in b["lines"]:
            ss=[]
            for span in line["spans"]:
                before=span.get("text","")
                after=repair(before,span.get("font",""))
                stats["original_characters"]+=len(before)
                stats["corrected_characters"]+=sum(a!=b for a,b in zip(before,after))
                stats["original_controls"]+=sum(0<ord(c)<32 and c not in "\n\r\t" for c in before)
                stats["remaining_controls"]+=sum(0<ord(c)<32 and c not in "\n\r\t" for c in after)
                if before!=after:
                    stats["corrected_spans"]+=1
                    if len(examples)<65: examples.append({"font":span.get("font"),"before":before[:60],"after":after[:60]})
                ss.append(after)
            value="".join(ss).strip()
            if value:
                lines.append({"text":value,
                    "bbox":[round(v,2) for v in line["bbox"]],
                    "font_size":max((s["size"] for s in line["spans"]),default=0)})
        if lines: result.append({"bbox":[round(v,2) for v in b["bbox"]],"lines":lines})
    return result

def main(folder):
    out=pathlib.Path(folder);out.mkdir(parents=True,exist_ok=True)
    pdf=out/"source.pdf";original.download(URL,pdf)
    with fitz.open(pdf) as doc:
        if len(doc)!=36: raise RuntimeError(f"Unexpected PDF pages: {len(doc)}")
        original.block_data=corrected_block_data
        # No page previews (saves space); source page PDF retained on runner only.
        pages=[]
        for i,page in enumerate(doc):
            blocks=corrected_block_data(page)
            ordered,order=original.order_blocks(blocks,page.rect.width)
            page_text="\n".join(line["text"] for b in ordered for line in b["lines"])
            pages.append({"page":i+1,"width":page.rect.width,"height":page.rect.height,
              "text":page_text,"blocks":blocks,"order":order})
        cfg=json.loads((pathlib.Path(__file__).parent/"config/chem11_ch4.json").read_text())
        headings,missing=original.locate_headings(pages,cfg["expected_sections"])
        chunks=original.chunk_pages(pages,headings)
    # Preserve source PDF hash but do not upload it.
    import hashlib
    digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
    pdf.unlink()
    for c in chunks:
        c.pop("source_positions",None)
    source_chars=sum(len(x["text"]) for x in chunks)
    corrupt_samples=[x for x in chunks if re.search(r"FoYalent|oYerlaS|7he|\x14|\x1c|\x13|e\[Slain",x["text"])]
    long_controls=sum(len(re.findall(r"[\x01-\x08\x0b\x0c\x0e-\x1f]",c["text"])) for c in chunks)
    endings="\n".join(p["text"] for p in pages[33:])
    exercise_ids=sorted(set(int(x) for x in re.findall(r"(?m)^\s*4\.(\d{1,2})(?!\d)",endings)))
    report={"source_sha256":digest,"page_count":len(pages),"chunk_count":len(chunks),
      "headings":len(headings),"missing_section_headings":missing,
      "stats":dict(stats),"remaining_bad_character_count":long_controls,
      "corrupt_phrase_chunks":len(corrupt_samples),
      "exercise_numbers":exercise_ids,
      "missing_exercises":[x for x in range(1,41) if x not in exercise_ids],
      "examples":examples,
      "notes":"OCR and page image checks still required for formula glyphs, scientific superscripts, and Lewis structures."}
    (out/"candidate_chunks.json").write_text(json.dumps(chunks,ensure_ascii=False,indent=2))
    (out/"candidate_pages.json").write_text(json.dumps([{"page":p["page"],"text":p["text"]} for p in pages],ensure_ascii=False,indent=2))
    (out/"repair_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print("REPAIR_REPORT",json.dumps({k:v for k,v in report.items() if k!="examples"},ensure_ascii=False),flush=True)
    for e in examples[:32]: print("FIX_SAMPLE",repr(e["before"]),"->",repr(e["after"]),flush=True)
    for ix in (2,4,10,30,44,60,72,76):
        if ix<len(chunks):print("CHUNK",ix,repr(chunks[ix]["text"][:230]),flush=True)
    return 0

if __name__=="__main__":
    sys.exit(main(sys.argv[1]))
