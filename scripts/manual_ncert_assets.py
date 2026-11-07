"""Prepare or upload reviewed manual NCERT chapter images without rerunning extraction.

python scripts/manual_ncert_assets.py --pdf-dir /path/to/pdfs --out /workspace/ncert-completion/assets
python scripts/manual_ncert_assets.py --out /workspace/ncert-completion/assets --upload

Uploads only immutable, content-addressed PNG paths. It does not mutate database rows.
Database payloads and public-download checks are saved for the separate import step.
"""
import argparse
import concurrent.futures
import hashlib
import json
import os
import pathlib
import re
import time
from urllib.parse import quote

import fitz
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT/'experiments/manual_chunks'
RUN = 'manual-visual-20261107-fidelity-v2'
BUCKET = 'textbook-figures'

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def crop_rect(page, boxes):
    for b in boxes:
        if len(b)!=4 or not (0<=b[0]<b[2]<=1000 and 0<=b[1]<b[3]<=1000):
            raise ValueError(f'Invalid figure box: {b}')
    union=fitz.Rect(min(b[0] for b in boxes)*page.rect.width/1000,
                    min(b[1] for b in boxes)*page.rect.height/1000,
                    max(b[2] for b in boxes)*page.rect.width/1000,
                    max(b[3] for b in boxes)*page.rect.height/1000)
    # Match the project's generous 5%-page-width crop convention.
    margin=page.rect.width*.05
    return (union+(-margin,-margin,margin,margin)) & page.rect

def prepare(pdf_dir, out):
    records=[]
    for ch in [8,9,10]:
        folder=SOURCE/f'ch{ch:02}'
        index=json.loads((folder/'chunks.json').read_text())
        cid=index['chapter_id']
        name={8:'keph201.pdf',9:'keph202.pdf',10:'keph203.pdf'}[ch]
        candidates=list(pdf_dir.glob('*'+name))
        if len(candidates)!=1:raise ValueError(f'Expected one {name} in {pdf_dir}')
        pdf=candidates[0];doc=fitz.open(pdf); digest=hashlib.sha256(pdf.read_bytes()).hexdigest()
        inv=json.loads((folder/'figures.json').read_text())
        tax=json.loads((folder/'taxonomy.json').read_text())
        topic_of={t.get('section',t.get('section_number')):t['topic_id'] for t in tax['topics']}
        per_ch=[]
        figures=list(inv['figures'])
        figures += [dict(label=f'Source plate p{n:03}',pdf_page=n,box=[0,0,1000,1000],caption=f'Original NCERT page {n+{8:166,9:179,10:201}[ch]} (chapter PDF page {n}).',section_number=None,topic_id=None,asset_kind='source_page') for n in range(1,len(doc)+1)]
        for fig in figures:
            n=fig['pdf_page'];page=doc[n-1];boxes=[fig['box']]+fig.get('additional_boxes',[])
            rect=page.rect if fig.get('asset_kind')=='source_page' else crop_rect(page,boxes)
            pix=page.get_pixmap(matrix=fitz.Matrix(2,2),clip=rect,alpha=False)
            slug=re.sub(r'[^A-Za-z0-9]+','_',fig['label']).strip('_')
            data=pix.tobytes('png'); sha=hashlib.sha256(data).hexdigest()
            rel=f'{cid}/manual-20261107/p{n:03}_{slug}_{sha[:16]}.png'
            file=out/rel;file.parent.mkdir(parents=True,exist_ok=True);file.write_bytes(data)
            sec=fig.get('section_number');parent=topic_of.get('.'.join(str(sec).split('.')[:2])) if sec else None
            row=dict(chapter_id=cid,page=n,section_number=sec,topic_id=fig.get('topic_id') or parent,
                label=fig['label'],caption=fig.get('caption'),inner_labels=fig.get('inner_labels') or [],box=fig['box'],
                crop_box=dict(px=[round(x*2) for x in rect],page_px=[round(page.rect.width*2),round(page.rect.height*2)],regions_1000=boxes),
                storage_path=rel,image_url=None,source_model='manual-source-fidelity-review-20261107',check_status='ok',
                check_notes=f'All source panels and labels retained; source PDF SHA-256 {digest}; PNG SHA-256 {sha}.')
            asset=dict(chapter=ch,kind=fig.get('asset_kind','figure'),file=str(file),sha256=sha,width=pix.width,height=pix.height,row=row)
            records.append(asset);per_ch.append(asset)
        write_json(out/f'ch{ch:02}_assets.json',per_ch)
        # A visual gallery to check all diagram crops before uploading.
        thumbs=[]
        for a in per_ch:
            if a['kind']!='figure':continue
            im=Image.open(a['file']).convert('RGB');im.thumbnail((340,390))
            tile=Image.new('RGB',(360,425),'white');tile.paste(im,((360-im.width)//2,25));ImageDraw.Draw(tile).text((8,5),a['row']['label'],fill='black');thumbs.append(tile)
        sheet=Image.new('RGB',(360*4,425*((len(thumbs)+3)//4)),'white')
        for i,t in enumerate(thumbs):sheet.paste(t,((i%4)*360,(i//4)*425))
        sheet.save(out/f'ch{ch:02}_crops.jpg')
    write_json(out/'assets.json',records)
    print(json.dumps({'images':len(records),'figures':sum(x['kind']=='figure' for x in records),'source_pages':sum(x['kind']=='source_page' for x in records)}),flush=True)

def upload(out):
    # The connector exposes SQL but no binary Storage upload; use Storage's HTTP API.
    import httpx
    url=os.environ['SUPABASE_URL'].rstrip('/')
    key=os.environ['SUPABASE_SERVICE_ROLE_KEY']
    if url!='https://xuzzwexknlfkifsjkyyy.supabase.co':raise ValueError('Unexpected Supabase project')
    records=json.loads((out/'assets.json').read_text())
    auth={'apikey':key,'Authorization':'Bearer '+key}
    def one(asset):
        row=asset['row'];path=quote(row['storage_path'],safe='/')
        public=f'{url}/storage/v1/object/public/{BUCKET}/{path}'
        data=pathlib.Path(asset['file']).read_bytes()
        assert hashlib.sha256(data).hexdigest()==asset['sha256']
        with httpx.Client(timeout=60) as client:
            existing=client.get(public)
            if existing.status_code!=200 or hashlib.sha256(existing.content).hexdigest()!=asset['sha256']:
                # No upsert: an existing different object is never overwritten.
                res=client.post(f'{url}/storage/v1/object/{BUCKET}/{path}',headers={**auth,'Content-Type':'image/png','Cache-Control':'max-age=31536000'},content=data)
                res.raise_for_status()
            check=client.get(public)
            check.raise_for_status()
            if hashlib.sha256(check.content).hexdigest()!=asset['sha256']:raise ValueError('Public image checksum mismatch: '+row['label'])
        row['image_url']=public
        asset['verified_public_sha256']=asset['sha256']
        return asset
    complete=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for asset in pool.map(one,records):
            complete.append(asset)
            write_json(out/'uploaded.json',complete)
            print(f'Uploaded and public-download verified {len(complete)}/{len(records)}',flush=True)
    write_json(out/'assets.json',complete)
    for ch in [8,9,10]:
        group=[a for a in complete if a['chapter']==ch]
        write_json(out/f'ch{ch:02}_assets.json',group)
        write_json(SOURCE/f'ch{ch:02}/uploaded_images.json',{'run_id':RUN,'figures':[dict(a['row'],asset_kind=a['kind'],sha256=a['sha256']) for a in group]})
    return complete

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf-dir',type=pathlib.Path)
    parser.add_argument('--out',type=pathlib.Path,required=True)
    parser.add_argument('--upload',action='store_true')
    args=parser.parse_args()
    if args.upload:upload(args.out)
    elif args.pdf_dir:prepare(args.pdf_dir,args.out)
    else:parser.error('--pdf-dir is required for preparation')
