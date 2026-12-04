#!/usr/bin/env python3
"""Import the unverified Thermodynamics source pack into existing SadhanaPath textbook tables.

No note generation. Supabase service-role credential comes from GitHub Actions secrets.
Every uploaded PNG is downloaded again and SHA-256 verified before its DB URL is saved.
Idempotent by chapter/run/section and figure label. Never commits the NCERT PDF.
"""
import hashlib
import json
import os
import pathlib
import re
import sys
from urllib.parse import quote

import requests

CHAPTER = "437781cc-2c72-41e0-898a-6485b299668d"
BUCKET = "textbook-figures"
URL = "https://xuzzwexknlfkifsjkyyy.supabase.co"
SECTIONS = {
    "5.1": "Thermodynamic Terms",
    "5.2": "Applications",
    "5.3": "Measurement of ΔU and ΔH: Calorimetry",
    "5.4": "Enthalpy Change, ΔrH of a Reaction – Reaction Enthalpy",
    "5.5": "Enthalpies for Different Types of Reactions",
    "5.6": "Spontaneity",
    "5.7": "Gibbs Energy Change and Equilibrium",
}

def api(session, method, table, *, query="", data=None, headers=None):
    path = f"{URL}/rest/v1/{table}"
    r = session.request(method, path + query, json=data, headers=headers or {}, timeout=55)
    if r.status_code >= 300:
        raise RuntimeError(f"Supabase {table} {method} failed [{r.status_code}]: {r.text[:350]}")
    return r.json() if r.text else []

def ensure_topic(session, section, name):
    result = api(session, "GET", "topics",
                 query=f"?select=id,name&chapter_id=eq.{CHAPTER}&section_number=eq.{section}")
    if result:
        return result[0]["id"]
    result = api(session, "POST", "topics", data={"chapter_id":CHAPTER,"section_number":section,
             "name":name,"source":"textbook"}, headers={"Prefer":"return=representation"})
    return result[0]["id"]

def ensure_subtopic(session, topic_id, number, name, anchor=None):
    result = api(session,"GET","subtopics",
                 query=f"?select=id,name&topic_id=eq.{topic_id}&section_number=eq.{number}")
    if result:
        return result[0]["id"]
    payload={"topic_id":topic_id,"section_number":number,"name":name,"source":"textbook"}
    if anchor: payload["anchor_text"]=anchor
    result=api(session,"POST","subtopics",data=payload,headers={"Prefer":"return=representation"})
    return result[0]["id"]

def write_batch(session, table, rows, conflict, size=8):
    for i in range(0,len(rows),size):
        api(session,"POST",table,query=f"?on_conflict={conflict}",data=rows[i:i+size],
            headers={"Prefer":"resolution=merge-duplicates,return=minimal"})

def canonical(label):
    m=re.search(r"(?i)\b(fig(?:ure)?s?\.?|table)\s*(5\.\d{1,2})\b",str(label))
    if not m: return ""
    return ("Table " if m.group(1).lower()=="table" else "Fig. ")+m.group(2)

def run(folder):
    key=os.environ.get("SUPABASE_SERVICE_ROLE_KEY","").strip()
    if not key: raise RuntimeError("Missing GitHub Actions SUPABASE_SERVICE_ROLE_KEY secret")
    folder=pathlib.Path(folder)
    read=lambda name: json.loads((folder/name).read_text(encoding="utf-8"))
    manifest=read("manifest.json")
    pages=read("pages.json")
    chunks=read("chunks.json")
    headings=read("heading_candidates.json")
    figures=read("figure_candidates.json")
    if manifest.get("chapter_id")!=CHAPTER or manifest.get("page_count")!=32:
        raise RuntimeError("Unexpected chapter or PDF page count")
    if manifest.get("missing_expected_sections"): raise RuntimeError("Missing expected section headings")
    if len(pages)!=32 or len(chunks)<20 or len({x["label"] for x in figures})!=len(figures):
        raise RuntimeError("Incomplete chapter extraction or duplicate figure labels")
    run_id="sourceprep-"+manifest["sha256"][:16]
    session=requests.Session()
    session.headers.update({"apikey":key,"Authorization":"Bearer "+key})
    # Once the human-edited mapping run is published, do not resurrect the
    # earlier 67-chunk source run or overwrite its linked figure metadata.
    mapped_run_id=run_id+"-mapped-v2"
    existing=api(session,"GET","textbook_chunks_terra",
                 query=f"?select=id&chapter_id=eq.{CHAPTER}&run_id=eq.{mapped_run_id}&limit=1")
    if existing:
        report={"chapter_id":CHAPTER,"run_id":mapped_run_id,
                "status":"skipped: reviewed topic/subtopic mapping already in standard textbook tables",
                "notes_generated":False}
        (folder/"supabase_import_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
        print("SKIPPED: enriched chapter already imported and mapped; refusing to reinsert raw chunks.",flush=True)
        return 0
    # Create textbook taxonomy, never notes.
    topic_ids={n:ensure_topic(session,n,name) for n,name in SECTIONS.items()}
    sub_ids={}
    for section,tid in topic_ids.items():
        sub_ids[section+".0"]=ensure_subtopic(session,tid,section+".0",
                                          "Section introduction and unnumbered material")
    sub_heads={}
    for heading in headings:
        n=heading["number"]
        if not re.fullmatch(r"5\.[1-7]\.\d{1,2}",n) or heading["page"]>=29: continue
        title=heading.get("title_fragment","").strip(" :-.\t")
        # The PDF can break a heading mid-line: never silently call a fragment verified.
        if len(title)<5: title="Subsection "+n+" (review heading)"
        if n not in sub_heads:
            sub_heads[n]={"title":title,"anchor":title,"page":heading["page"]}
    # Source headings can wrap; these full names are directly checked against the NCERT text.
    approved_titles={"5.1.4":"The Internal Energy as a State Function",
                     "5.2.1":"Work"}
    for n,h in sub_heads.items():
        if n in approved_titles: h["title"]=approved_titles[n]
        base=".".join(n.split(".")[:2])
        sub_ids[n]=ensure_subtopic(session,topic_ids[base],n,h["title"],h["anchor"])
    # End matter starts on PDF page 29 (SUMMARY), exercises from PDF page 30.
    page_rows=[{"chapter_id":CHAPTER,"page":p["page"],"run_id":run_id,
        "text":p["text"],"figures":[],
        "model":"pymupdf-offline-unverified","check_status":"needs_review",
        "problems":p.get("flags",[])+["PDF text layer may damage thermodynamic equations, symbols and table layouts"]}
        for p in pages]
    write_batch(session,"textbook_pages",page_rows,"chapter_id,page,run_id",size=4)
    # Ensure a figure is linked to its most closely positioned chunk on the source page,
    # even when a caption was extracted without a 'Fig.' textual reference.
    labels_by_chunk=[set() for _ in chunks]
    for i,c in enumerate(chunks):
        for ref in c.get("references",[]):
            lab=canonical(ref)
            if lab: labels_by_chunk[i].add(lab)
    for f in figures:
        lab=canonical(f["label"])
        if not lab: raise RuntimeError("Invalid crop label")
        page=f["page"]
        same=[(i,c) for i,c in enumerate(chunks)
              if c["page_start"]<=page<=c["page_end"]]
        if not same: raise RuntimeError(f"No matching chunk for image {lab} on page {page}")
        y=f["caption_bbox"][1]
        def distance(item):
            c=item[1]
            coords=[v["bbox"][1] for v in c.get("source_positions",[]) if v["page"]==page]
            return min((abs(z-y) for z in coords),default=100000)
        best=min(same,key=distance)[0]
        labels_by_chunk[best].add(lab)
    chunk_rows=[]
    for i,c in enumerate(chunks):
        sec=c.get("section")
        sub=c.get("subsection")
        pg=c["page_start"]
        if pg>=29: sec=None; sub=None
        if sec not in topic_ids: sec=None;sub=None
        if sec and sub not in sub_ids: sub=None
        key_id= sub if sub else sec+".0" if sec else ("CH5-SUMMARY" if pg==29 else "CH5-EXERCISES" if pg>=30 else "CH5-INTRO")
        chunk_rows.append({
            "chapter_id":CHAPTER,"run_id":run_id,"chunk_index":i,
            "section_number":sec,"topic_id":topic_ids.get(sec),
            "subtopic_id":sub_ids.get(key_id),"subtopic_key":key_id,
            "page_start":c["page_start"],"page_end":c["page_end"],
            "chunk_text":c["text"],"formulas":[],"key_terms":[],
            "figures":sorted(labels_by_chunk[i]),
            "source_model":"pymupdf-offline-unverified",
            "summary":"NEEDS_REVIEW: unverified source text; review equation glyphs, formulas, table content and crop bounds"})
    write_batch(session,"textbook_chunks_terra",chunk_rows,"chapter_id,run_id,chunk_index",size=8)
    # Upload figures and tables. Only store URLs AFTER content-hash read-back.
    verified=[]
    errors=[]
    for f in figures:
        try:
            label=canonical(f["label"])
            p=f["page"]
            data=(folder/f["candidate_png"]).read_bytes()
            if not data.startswith(b"\x89PNG\r\n\x1a\n"): raise ValueError("Not PNG")
            digest=hashlib.sha256(data).hexdigest()
            stub=label.replace("Fig.","Fig").replace(".","_").replace(" ","_")
            path=f"{CHAPTER}/p{p:02d}_{stub}.png"
            dest=quote(path,safe="/")
            r=session.post(f"{URL}/storage/v1/object/{BUCKET}/{dest}",
                data=data,headers={"Content-Type":"image/png","x-upsert":"true"},timeout=50)
            if r.status_code not in (200,201):
                raise RuntimeError(f"Upload status {r.status_code}: {r.text[:200]}")
            image_url=f"{URL}/storage/v1/object/public/{BUCKET}/{dest}"
            r=session.get(image_url,timeout=50)
            if r.status_code!=200 or hashlib.sha256(r.content).hexdigest()!=digest:
                raise RuntimeError("Uploaded image read-back SHA256 mismatch")
            pg=pages[p-1]
            box=f["suggested_crop_bbox"]
            norm=[round(val*1000/(pg["width"] if j%2==0 else pg["height"])) for j,val in enumerate(box)]
            matches=[c for i,c in enumerate(chunks) if label in labels_by_chunk[i] and c["page_start"]<=p<=c["page_end"]]
            sec=next((c["section"] for c in matches if c["section"] in topic_ids and c["page_start"]<29),None)
            row={"chapter_id":CHAPTER,"page":p,"section_number":sec,
                "topic_id":topic_ids.get(sec),"label":label,
                "caption":f.get("caption_text_layer") or label,"inner_labels":[],
                "box":norm,"crop_box":{"pdf_points":box,"page_pdf_points":[pg["width"],pg["height"]]},
                "storage_path":path,"image_url":image_url,
                "source_model":"offline-crop-unverified","check_status":"needs_review",
                "check_notes":"Auto-cropped NCERT candidate. Review boundary, nearby text, caption and labels; not scientifically verified."}
            api(session,"POST","textbook_figures",query="?on_conflict=chapter_id,label",data=row,
                headers={"Prefer":"resolution=merge-duplicates,return=minimal"})
            verified.append(label)
            print("VERIFIED "+label,flush=True)
        except Exception as exc:
            errors.append({"label":f["label"],"error":str(exc)})
            print("CROP FAILED "+f["label"]+": "+str(exc),file=sys.stderr,flush=True)
    report={"chapter_id":CHAPTER,"run_id":run_id,"pages":len(page_rows),
        "chunks":len(chunk_rows),"sections":len(topic_ids),"subtopics":len(sub_ids),
        "crops_expected":len(figures),"crops_verified":len(verified),"failures":errors,
        "qa_status":"needs_review","notes_generated":False}
    (folder/"supabase_import_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("IMPORT RESULT",json.dumps(report),flush=True)
    return 1 if errors else 0

if __name__=="__main__":
    try:
        sys.exit(run(sys.argv[1]))
    except Exception as exc:
        print("IMPORT BLOCKED: "+str(exc),file=sys.stderr,flush=True)
        sys.exit(2)
