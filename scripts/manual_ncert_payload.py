"""Resolve reviewed manual chapter mappings and export schema-compatible import batches.

Requires the saved live taxonomy snapshot and resolved subtopic IDs; makes no API calls.
The source files remain the authority. Import batches exclude local-only audit fields.
"""
import hashlib
import argparse
import json
import pathlib
import re
import uuid

from manual_ncert_assets import ROOT, SOURCE, RUN, write_json

WORK=pathlib.Path('/workspace/ncert-completion')

def normal_math(text):
    return text.replace(r'\[','$$').replace(r'\]','$$').replace(r'\(','$').replace(r'\)','$')

def formulas(text):
    out=[]
    for m in re.finditer(r'\$\$(.*?)\$\$',text,re.S):
        expr=m.group(1).strip();number=re.search(r'\\tag\{([^}]+)\}',expr)
        out.append({'latex':re.sub(r'\\tag\{[^}]+\}','',expr).strip(),'number':number.group(1) if number else None})
    outside=re.sub(r'\$\$.*?\$\$','',text,flags=re.S)
    out += [{'latex':m.group(1),'number':None} for m in re.finditer(r'(?<!\$)\$([^$\n]*=[^$\n]*)\$(?!\$)',outside)]
    return out or None

def main():
    inputs=json.loads((SOURCE/'completion_inputs.json').read_text())
    state={'topics':inputs['topics']}
    added=inputs['added_subtopics']
    by_name={x['name']:x for x in added}
    # Four substantial concepts get their own subtopic; two short section lead-ins
    # follow attach_orphans() and join the next existing subtopic of that topic.
    resolved={
      9:{'P1':by_name['Fluid Pressure and Density']['id'],'P2':by_name['Bernoulli’s Equation and Energy Conservation']['id'],'P3':by_name['Viscosity and Shear Rate']['id'],'P4':'88110c06-e508-4d05-9cdb-734bd1a7b41d'},
      10:{'P1':by_name['Phase Changes, Phase Equilibrium and Triple Point']['id'],'P2':'580afa2f-e264-4074-b1ab-7bfa731b67b8'},
    }
    subs={s['id']:dict(s) for t in state['topics'] for s in t.get('subtopics') or []}
    subs.update({s['id']:s for s in added})
    all_props=[];all_chunks=[];all_pages=[]
    for ch in [8,9,10]:
        folder=SOURCE/f'ch{ch:02}'
        idx=json.loads((folder/'chunks.json').read_text());cid=idx['chapter_id']
        tax=json.loads((folder/'taxonomy.json').read_text())
        for topic in tax['topics']:
            for sub in added:
                if sub['topic_id']==topic['topic_id'] and sub['id'] not in {x['id'] for x in topic['subtopics']}:
                    topic['subtopics'].append({'id':sub['id'],'name':sub['name'],'section_number':None,'anchor_text':sub['anchor_text']})
        tax['source']='Live Supabase taxonomy checked and completed 2026-11-07'
        write_json(folder/'taxonomy.json',tax)
        pdata=json.loads((folder/'proposals.json').read_text())
        for p in pdata.get('proposals',[]):
            key=p['proposal_id'];sid=resolved[ch][key]
            pid=str(uuid.uuid5(uuid.NAMESPACE_URL,f'{cid}/{RUN}/{key}'))
            is_new=sid in {x['id'] for x in added}
            reason='Distinct substantial concept missing from the existing parent topic.' if is_new else 'Section lead-in attaches to the next existing subtopic, following the project’s attach_orphans convention.'
            p.update(subtopic_id=sid,database_proposal_id=pid,decision='create' if is_new else 'merge_existing',final_name=subs[sid]['name'],status='applied',review_reason=reason)
            all_props.append(dict(id=pid,chapter_id=cid,run_id=RUN,kind='subtopic',section_number=p.get('section_number',p.get('section')),proposed_name=p.get('suggested_name',p.get('name')),anchor_text=subs[sid].get('anchor_text'),pages=p['pdf_pages'],decision=p['decision'],final_name=p['final_name'],merged_into=None if is_new else sid,created_id=sid if is_new else None,reviewer='codex-manual-source-review',reason=reason,status='applied'))
        pdata['status']='resolved_and_applied_20261107'
        write_json(folder/'proposals.json',pdata)
        prop_ids={p['proposal_id']:p['database_proposal_id'] for p in pdata.get('proposals',[])}
        assets=json.loads((WORK/'assets'/f'ch{ch:02}_assets.json').read_text())
        labels={a['row']['label'] for a in assets};book_labels={a['row']['label'] for a in assets if a['kind']=='figure'}
        chunks=[]
        for file in sorted((folder/'chunks').glob('*.json')):
            payload=json.loads(file.read_text())
            for c in payload['chunks']:
                proposal=c.get('manual_proposal_key') or (c.get('proposal_id') if c.get('proposal_id') in prop_ids else None)
                if proposal:
                    c['manual_proposal_key']=proposal;c['proposal_id']=prop_ids[proposal];c['subtopic_id']=resolved[ch][proposal]
                section=c.get('source_section') or c['section_number']
                c['source_section']=section
                c['section_number']=section if section and re.fullmatch(r'\d+\.\d+(?:\.\d+)?',section) else None
                c['run_id']=RUN;c['source_model']='manual-source-fidelity-review-20261107'
                c['chunk_text']=normal_math(c['chunk_text'])
                # Ensure the second source-bold definition is retained as well.
                c['chunk_text']=c['chunk_text'].replace('The specific heat capacity is the property','The **specific heat capacity** is the property')
                c['formulas']=formulas(c['chunk_text'])
                terms=[x.strip() for x in re.findall(r'\*\*([^*\n]+)\*\*',c['chunk_text']) if 2<len(x.strip())<=80 and not re.match(r'(?i)(example|answer|fig|table|\d)',x)]
                c['key_terms']=sorted(set(terms)) or None
                refs=set(x for x in c.get('figures') or [] if x in book_labels)
                for number in re.findall(r'(?i)\bfig(?:ure)?s?\.?\s*(\d+\.\d+)',c['chunk_text']):
                    label='Fig. '+number
                    if label in book_labels:refs.add(label)
                # These wrong printed references are preserved in text; metadata
                # points at the diagram actually illustrating the passage.
                overrides={(8,4):('Fig. 8.2','Fig. 8.1'),(8,20):('Fig. 8.6','Fig. 8.5'),(8,31):('Fig. 8.9','Fig. 8.8'),(9,16):('Fig. 9.7','Fig. 9.6')}
                if (ch,c['chunk_index']) in overrides:
                    bad,good=overrides[ch,c['chunk_index']];refs.discard(bad);refs.add(good)
                    c['figure_link_note']=f'Source cross-reference {bad} retained; the illustrated figure is {good}.'
                refs.update(f'Source plate p{n:03}' for n in range(c['page_start'],c['page_end']+1))
                assert refs<=labels
                c['figures']=sorted(refs)
                lead=re.match(r'\*\*(Example \d+\.\d+|\d+\.\d+)\*\*',c['chunk_text'])
                name=subs.get(c.get('subtopic_id'),{}).get('name') or str(section or 'Chapter material').title()
                c['summary']=(f'{lead.group(1)}: {name}' if lead else name)[:300]
                c['subtopic_key']=f'manual:{c["subtopic_id"]}' if c.get('subtopic_id') else None
                assert 0<len(c['chunk_text'])<=2500,(ch,c['chunk_index'],len(c['chunk_text']))
                assert c['topic_id'] is None or c['subtopic_id'] is not None
                chunks.append(c)
            payload['run_id']=RUN;write_json(file,payload)
        chunks.sort(key=lambda x:x['chunk_index']);assert [x['chunk_index'] for x in chunks]==list(range(len(chunks)))
        idx.update(status='reviewed_images_linked_import_ready',manual_chunks_count=len(chunks),manual_pages_completed=list(range(1,len(list((folder/'pages').glob('*.md')))+1)),run_id=RUN,
          verification='All supplied pages visually reviewed; verified corrections applied; original book anomalies retained. Images include figure crops and original page source plates. Embeddings require a separately configured OpenAI credential.')
        for span in idx.get('source_passage_map',[]):
            p=span.get('proposal_id')
            if p in resolved.get(ch,{}):span['subtopic_id']=resolved[ch][p]
        write_json(folder/'chunks.json',idx)
        # Resolve exercise/example subject indexes as well as passage mappings.
        items=json.loads((folder/'items.json').read_text())
        for kind in ['examples','exercises']:
            for item in items[kind]:
                ids=[]
                for sid in item.get('subtopic_ids',[]):
                    if sid is not None:ids.append(sid)
                p=item.get('proposal_id')
                if p in resolved.get(ch,{}):ids.append(resolved[ch][p])
                item['subtopic_ids']=list(dict.fromkeys(ids))
        if ch==9:
            fixes={'Example 9.1':[resolved[9]['P1']],'Example 9.6':['e610899f-2d66-4f1f-b147-3c4e9108af6c'],'Example 9.8':[resolved[9]['P3']],
              '9.5':[resolved[9]['P1']],'9.11':[resolved[9]['P2']],'9.12':[resolved[9]['P2']],'9.13':[resolved[9]['P3']]}
            for kind in ['examples','exercises']:
                for item in items[kind]:
                    if item['label'] in fixes:item['subtopic_ids']=fixes[item['label']]
                    if item['label']=='9.3':item['subtopic_ids']=list(dict.fromkeys(item['subtopic_ids']+[resolved[9]['P3']]))
                    if item['label']=='9.15':item['subtopic_ids']=list(dict.fromkeys(item['subtopic_ids']+[resolved[9]['P2']]))
                    if item['label']=='9.4':item['subtopic_ids']=[resolved[9]['P2'],'2c2c6cb2-7079-43bb-8c89-e9ed0c770a3f',resolved[9]['P3'],'777cbf8b-2100-4998-bf3d-b709c79f45c3']
        if ch==8:
            for item in items['exercises']:
                if item['label']=='8.7':item['subtopic_ids']=['f92801be-991c-48ac-8112-79d25783e41d','705598d5-2bd0-4b15-b34f-8727eff6d4bf']
                if item['label']=='8.11':item['subtopic_ids']=['705598d5-2bd0-4b15-b34f-8727eff6d4bf']
        if ch==10:
            for item in items['exercises']:
                extra={'10.13':'237914a2-7977-4336-afb6-a61d19308862','10.16':'5fee0eda-0448-4837-9663-fd1d9b755d06','10.19':'069a8589-d4db-4003-9c48-bf7524c29183'}.get(item['label'])
                if extra and extra not in item['subtopic_ids']:item['subtopic_ids'].append(extra)
        assert all(i['subtopic_ids'] and None not in i['subtopic_ids'] for k in ['examples','exercises'] for i in items[k])
        write_json(folder/'items.json',items)
        allowed=['chapter_id','run_id','chunk_index','section_number','topic_id','subtopic_id','subtopic_key','proposal_id','page_start','page_end','chunk_text','formulas','key_terms','figures','embedding','source_model','summary']
        dbchunks=[{k:c.get(k) for k in allowed} for c in chunks]
        for n in range(0,len(dbchunks),15):write_json(WORK/'payloads'/f'ch{ch:02}_chunks_{n:03}.json',dbchunks[n:n+15])
        all_chunks+=dbchunks
        pages=[]
        for file in sorted((folder/'pages').glob('*.md')):
            n=int(file.stem[-3:]);text=normal_math(file.read_text()).replace('The specific heat capacity is the property','The **specific heat capacity** is the property');file.write_text(text,encoding='utf-8')
            pages.append(dict(chapter_id=cid,page=n,run_id=RUN,text=text,figures=[dict(label=a['row']['label'],caption=a['row']['caption'],box=a['row']['box'],image_url=a['row']['image_url']) for a in assets if a['row']['page']==n],model='manual-source-fidelity-review-20261107',check_status='ok',problems=[],tokens=None))
        for n in range(0,len(pages),5):write_json(WORK/'payloads'/f'ch{ch:02}_pages_{n:03}.json',pages[n:n+5])
        all_pages+=pages
        figures=[a['row'] for a in assets]
        for n in range(0,len(figures),20):write_json(WORK/'payloads'/f'ch{ch:02}_figures_{n:03}.json',figures[n:n+20])
        write_json(folder/'quality_review.json',dict(run_id=RUN,source_pdf_sha256=inputs['pdfs'][str(ch)]['sha256'],visual_pages_reviewed=list(range(1,len(pages)+1)),chunks=len(chunks),longest_chunk=max(len(c['chunk_text']) for c in chunks),unreadable_entries=0,unmapped_topic_chunks=0,figure_crops=sum(a['kind']=='figure' for a in assets),source_page_images=len(pages),image_links=sum(len(c['figures']) for c in chunks),embedding_status='pending_environment_credential',fidelity='Second visual pass completed; source anomalies retained. This is reviewed transcription, not a guarantee of zero typographic errors.'))
    write_json(WORK/'payloads/proposals.json',all_props)
    write_json(WORK/'all_chunks.json',all_chunks)
    print(json.dumps({'chunks':len(all_chunks),'pages':len(all_pages),'resolved_proposals':len(all_props),'new_subtopics':len(added),'payload_files':len(list((WORK/'payloads').glob('*.json')))}))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=pathlib.Path,default=WORK,help='Directory containing uploaded asset manifests and receiving import batches')
    WORK=parser.parse_args().out
    main()
