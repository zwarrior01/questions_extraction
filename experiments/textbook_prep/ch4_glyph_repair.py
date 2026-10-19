#!/usr/bin/env python3
"""Recover NCERT Chapter 4 text by TrueType glyph IDs, without OCR hallucination.

The official kech104.pdf embeds BookmanOldStyle in two PDF font resources:
a CID Type0 resource (xref 519, broken ToUnicode) and normal TrueType (xref 520).
They share glyph indices. The good resource's cmap recovers the actual letters
for both resource types. Keep original spatial line/page provenance and figures.

Read-only by default. --stage requires service-role key and writes a *new*
textbook_chunks_terra run, never changes the app-visible chunks until a separate
transaction verifies the complete replacement.
"""
from __future__ import annotations
import argparse
import collections
import hashlib
import io
import json
from pathlib import Path
import re
import sys
from fontTools.ttLib import TTFont
import fitz
import requests
import chem11_ch4 as old

CHAPTER="89087082-8c54-474e-a7b2-6ecf46e022e2"
SOURCE="https://ncert.nic.in/textbook/pdf/kech104.pdf"
SUPABASE="https://xuzzwexknlfkifsjkyyy.supabase.co"
OLD_RUN="chem11-ch4-github-pdftext-v1"
STAGED_RUN="ch4-glyph-recovery-v2"
counts=collections.Counter()

def get_glyph_maps(doc):
    resources={"BookmanOldStyle":520,"BookmanOldStyle-Bold":511,
               "BookmanOldStyle-Italic":521,"BookmanOldStyle-BoldItal":510}
    maps={}
    for name,xref in resources.items():
        ft=TTFont(io.BytesIO(doc.extract_font(xref)[3]))
        mapping={}
        for u,n in (ft.getBestCmap() or {}).items():
            if u in (173,894): continue  # prefer hyphen/semicolon over duplicates
            gid=ft.getGlyphID(n)
            if gid not in mapping or (u<128 and ord(mapping[gid])>128):
                mapping[gid]=chr(u)
        maps[name]=mapping
    return maps

def from_glyphs(page,maps):
    """Attach corrected Unicode to coordinates from actual rendered glyph IDs."""
    by_pos=collections.defaultdict(list)
    for s in page.get_texttrace():
        font=s["font"]
        mp=maps.get(font)
        if not mp: continue
        for c in s["chars"]:
            ucs,gid,origin,bbox=c
            text=mp.get(gid)
            if text:
                by_pos[(font,round(origin[0],2),round(origin[1],2))].append(text)
    return by_pos

def recover_blocks(page,maps):
    by_pos=from_glyphs(page,maps)
    data=page.get_text("rawdict")
    blocks=[]
    for b in data["blocks"]:
        if b.get("type")!=0: continue
        lines=[]
        for line in b["lines"]:
            fragments=[]
            for s in line["spans"]:
                font=s.get("font","")
                arr=[]
                for c in s["chars"]:
                    raw=c["c"]
                    k=(font,round(c["origin"][0],2),round(c["origin"][1],2))
                    found=by_pos.get(k)
                    if found:
                        decoded=found.pop(0)
                        counts["matched_glyphs"]+=1
                    else:
                        decoded=raw
                        counts["unmatched_chars"]+=1
                    counts["input_characters"]+=1
                    if decoded!=raw: counts["recovered_characters"]+=1
                    if 0<ord(raw)<32: counts["raw_control_chars"]+=1
                    if 0<ord(decoded)<32: counts["remaining_control_chars"]+=1
                    arr.append(decoded)
                fragments.append("".join(arr))
            text="".join(fragments).strip()
            if text:
                lines.append({"text":text,
                   "bbox":[round(z,2) for z in line["bbox"]],
                   "font_size":max((s["size"] for s in line["spans"]),default=0)})
        if lines:blocks.append({"bbox":[round(z,2) for z in b["bbox"]],"lines":lines})
    return blocks

def chunk_body(pages,heads):
    """Reuse original section line-splitting and prevent exercises creating fake 4.1..4.9 headings."""
    chunks=old.chunk_pages(pages[:33],heads,max_chars=2500)
    # Preserve source line order, but tag PDF pages 34..36 as end matter rather than section 4.X.
    for p in pages[33:]:
        ordered,_=old.order_blocks(p["blocks"],p["width"])
        lines=[ln["text"] for b in ordered for ln in b["lines"]]
        pieces=[];length=0
        for line in lines:
            if pieces and length+len(line)+1>2500:
                chunks.append({"section":"end","subsection":None,"page_start":p["page"],"page_end":p["page"],"text":"\n".join(pieces)})
                pieces=[];length=0
            pieces.append(line);length+=len(line)+1
        if pieces: chunks.append({"section":"end","subsection":None,"page_start":p["page"],"page_end":p["page"],"text":"\n".join(pieces)})
    return chunks

def supa_session():
    import os
    key=os.environ.get("SUPABASE_SERVICE_ROLE_KEY","")
    if not key:raise RuntimeError("GitHub SUPABASE_SERVICE_ROLE_KEY is missing")
    s=requests.Session()
    s.headers.update({"apikey":key,"Authorization":"Bearer "+key})
    return s

def fetch_existing(s):
    base=f"{SUPABASE}/rest/v1/textbook_chunks_terra"
    q={"chapter_id":"eq."+CHAPTER,"run_id":"eq."+OLD_RUN,
       "select":"chunk_index,section_number,subtopic_key,topic_id,subtopic_id,page_start,page_end,formulas,key_terms,figures,summary,source_model",
       "order":"chunk_index.asc","limit":"200"}
    r=s.get(base,params=q,timeout=45)
    r.raise_for_status()
    return r.json()

def normalize_source(text):
    """Normalize the original Bookman private-use glyphs using observed word forms."""
    exact={
      "con\uf001iguration":"configuration",
      "con\uf001gguration":"configuration",
      "de\uf001nned":"defined","de\uf001ined":"defined",
      "De\uf001nne":"Define","satis\uf001ies":"satisfies",
      "satis\uf001eed":"satisfied",
      "af\uf001nnity":"affinity","in\uf001nnite":"infinite",
      "dif\uf001iculty":"difficulty","dif\uf001icult":"difficult",
      "\uf001irst":"first","\uf001rrst":"first",
      "\uf001llled":"filled","\uf001illed":"filled",
      "\uf001llling":"filling","\uf001illing":"filling",
      "\uf001indings":"findings","\uf001ind":"find",
      "\uf001inds":"finds","\uf001eeld":"field",
      "\uf001vYe":"five","\uf001vve":"five","\uf001ive":"five",
      "classi\uf001ied":"classified",
      "signi\uf001icant":"significant",
      "signi\uf001ccant":"significant",
      "signi\uf001cFance":"significance",
      "signi\uf001icance":"significance",
      "rede\uf001ined":"redefined","re\uf001nned":"refined",
    }
    for a,b in exact.items():text=text.replace(a,b)
    # Embedded symbol PUA glyphs are standard chemistry/maths marks:
    # sigma orbitals, standard-state sign, arrow, +,-,= and fl ligature.
    chars={"\uf002":"fl","\uf001":"f","\uf106":"σ",
           "\uf056":"°","\uf02d":"−","\uf02b":"+",
           "\uf0ae":"→","\uf03d":"="}
    for a,b in chars.items():text=text.replace(a,b)
    return text

def align_original_chunks(session,pages,source_hash):
    """Use the exact saved 2,644 source positions to preserve all 78 chunk identities."""
    r=session.get(f"{SUPABASE}/rest/v1/textbook_source_staging",
                  params={"chapter_id":"eq."+CHAPTER,"select":"source_hash,run_key,chunks","limit":"2"},timeout=65)
    r.raise_for_status()
    matches=[x for x in r.json() if x["source_hash"]==source_hash and x["run_key"]==OLD_RUN]
    if len(matches)!=1:raise RuntimeError("Original source-position manifest missing or source PDF hash differs")
    src=matches[0]["chunks"]
    if len(src)!=78:raise RuntimeError("Unexpected source manifest chunk count")
    lines=collections.defaultdict(list)
    for page in pages:
        for b in page["blocks"]:
            for ln in b["lines"]:
                key=(page["page"],*tuple(round(float(x),2) for x in ln["bbox"]))
                lines[key].append(ln["text"])
    aligned=[]
    used=0
    for i,c in enumerate(src):
        decoded=[]
        for pos in c["source_positions"]:
            key=(pos["page"],*tuple(round(float(x),2) for x in pos["bbox"]))
            hits=lines.get(key,[])
            if not hits:
                raise RuntimeError(f"Source line-position mismatch in chunk {i} near {key}")
            decoded.append(hits.pop(0))
            used+=1
        text=normalize_source("\n".join(decoded))
        aligned.append({"chunk_index":i,"page_start":c["page_start"],
          "page_end":c["page_end"],"section":c["section"],
          "subsection":c.get("subsection"),"text":text})
    if used!=2644:raise RuntimeError(f"Recovered {used} lines; expected 2644")
    return aligned,used

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--stage",action="store_true")
    args=p.parse_args()
    out=args.out;out.mkdir(parents=True,exist_ok=True)
    pdf=out/"tmp_source.pdf"
    old.download(SOURCE,pdf)
    hash_=hashlib.sha256(pdf.read_bytes()).hexdigest()
    with fitz.open(pdf) as doc:
        assert len(doc)==36
        maps=get_glyph_maps(doc)
        pages=[]
        for i,page in enumerate(doc):
            blocks=recover_blocks(page,maps)
            ordered,order=old.order_blocks(blocks,page.rect.width)
            text="\n".join(l["text"] for b in ordered for l in b["lines"])
            pages.append({"page":i+1,"width":page.rect.width,"height":page.rect.height,
                          "text":text,"blocks":blocks,"order":order})
        cfg=json.loads((Path(__file__).parent/"config/chem11_ch4.json").read_text())
        heads,missing=old.locate_headings(pages[:33],cfg["expected_sections"])
        chunks=chunk_body(pages,heads)
    pdf.unlink()
    for i,c in enumerate(chunks):c["chunk_index"]=i
    # Prefer original, hash-verified positional boundaries over regenerated
    # chunk cuts: the recovered exercises contain headings 4.1..4.40.
    session=supa_session()
    chunks,aligned_lines=align_original_chunks(session,pages,hash_)
    print("POSITIONAL_ALIGNMENT",len(chunks),"chunks",aligned_lines,"lines",flush=True)
    remaining_pua=sum(len(re.findall(r"[\ue000-\uf8ff]",c["text"])) for c in chunks)
    print("RECOVERY_POSTNORMALIZE_PUA",remaining_pua,flush=True)
    if remaining_pua: raise RuntimeError(f"Unexpected private-use glyphs remain: {remaining_pua}")
    # Validate raw source against known problematic phrases and page/exercise coverage.
    all_text="\n".join(p["text"] for p in pages)
    suspect=[r"FoYalent",r"oYerlaS",r"7he",r"e\[Slain",r"Fhlorine",r"\bdiSole\b",r"\b1\+3\b"]
    bad_phrases={r:len(re.findall(r,all_text)) for r in suspect}
    pua_tokens=collections.Counter(re.findall(r"\S{0,11}[\ue000-\uf8ff]\S{0,11}",all_text))
    print("PUA_TOKENS",repr(pua_tokens.most_common(70)),flush=True)
    exercises="\n".join(p["text"] for p in pages[33:])
    questions=set(map(int,re.findall(r"(?m)^\s*4\.(\d{1,2})(?!\d)",exercises)))
    report={"source_hash":hash_,"total_pages":len(pages),"candidate_chunks":len(chunks),
       "source_glyph_counts":dict(counts),"missing_chapter_sections":missing,
       "question_numbers_found":sorted(questions),"missing_question_numbers":sorted(set(range(1,41))-questions),
       "bad_phrase_counts":bad_phrases,
       "samples":{str(i+1):pages[i]["text"][:700] for i in (2,12,21,34)},
       "chapter_id":CHAPTER,"status":"unverified: scientific equations and diagram quality require source-page audit"}
    (out/"recovery_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    (out/"repaired_chunks.json").write_text(json.dumps(chunks,ensure_ascii=False,indent=2))
    (out/"repaired_pages.json").write_text(json.dumps([{"page":p["page"],"text":p["text"]} for p in pages],ensure_ascii=False,indent=2))
    print("RECOVER_REPORT",json.dumps({k:v for k,v in report.items() if k!="samples"},ensure_ascii=False),flush=True)
    for i,txt in report["samples"].items():print("PAGE_SAMPLE",i,repr(txt[:380]),flush=True)
    for ix in (2,4,22,30,44,60,72,76):
        if ix<len(chunks):print("CHUNK_SAMPLE",ix,repr(chunks[ix]["text"][:330]),flush=True)
    # Staging requires a perfect structural match AND reasonable glyph recovery.
    if not args.stage:return 0
    if missing or len(questions)!=40 or counts["remaining_control_chars"]>5:
        raise RuntimeError("Recovered text did not pass initial structure or control-character checks")
    sess=session
    existing=fetch_existing(sess)
    # Row index mapping can change after exercises; only permit direct 1:1 staging.
    if len(existing)!=len(chunks):
        raise RuntimeError(f"Chunk alignment changed: old {len(existing)} new {len(chunks)}; do not import before alignment review")
    for i,(a,b) in enumerate(zip(existing,chunks)):
        if a["chunk_index"]!=i or a["page_start"]!=b["page_start"] or a["page_end"]!=b["page_end"]:
            raise RuntimeError(f"Chunk index/page mismatch at {i}")
        if a["section_number"] is not None and a["section_number"]!=b["section"]:
            raise RuntimeError(f"Section mismatch at chunk {i}: {a['section_number']}/{b['section']}")
    payload=[]
    for a,b in zip(existing,chunks):
        row={**a,"chapter_id":CHAPTER,"run_id":STAGED_RUN,
             "chunk_text":b["text"],"source_model":"ncert-pdf-glyph-id-recovered-v2",
             "summary":"REVIEW REQUIRED: exact glyph text recovered via matching embedded TTF cmap; chemistry equations and crop labels still need visual audit."}
        payload.append(row)
    for start in range(0,len(payload),8):
        r=sess.post(f"{SUPABASE}/rest/v1/textbook_chunks_terra?on_conflict=chapter_id,run_id,chunk_index",
                    json=payload[start:start+8],
                    headers={"Prefer":"resolution=merge-duplicates,return=minimal"},timeout=50)
        if r.status_code not in (200,201,204):raise RuntimeError(f"Staging failed {r.status_code}: {r.text[:300]}")
    # Stage the repaired textbook page text under the same new run. Never
    # overwrite app-facing original pages until database-side atomic switch.
    all_pages=[{"chapter_id":CHAPTER,"run_id":STAGED_RUN,"page":p["page"],
        "text":normalize_source(p["text"]),
        "figures":[],"model":"ncert-pdf-glyph-id-recovered-v2",
        "check_status":"needs_review",
        "problems":["Scientific formula glyphs, chemistry drawings and crop boundaries still need source-page review"]}
        for p in pages]
    for start in range(0,len(all_pages),6):
        r=sess.post(f"{SUPABASE}/rest/v1/textbook_pages?on_conflict=chapter_id,page,run_id",
            json=all_pages[start:start+6],
            headers={"Prefer":"resolution=merge-duplicates,return=minimal"},timeout=55)
        if r.status_code not in (200,201,204):raise RuntimeError(f"Page staging failed {r.status_code}: {r.text[:300]}")
    report["staged_records"]=len(payload)
    report["staged_pages"]=len(all_pages)
    report["source_lines_aligned"]=aligned_lines
    (out/"recovery_report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print("STAGED",len(payload),"to",STAGED_RUN,flush=True)
    return 0

if __name__=="__main__":
    sys.exit(main())
