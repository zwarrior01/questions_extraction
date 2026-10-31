"""Session-written notes. Reproducible chapter builder; no model calls or database writes."""
import json, pathlib, sys, importlib
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from build import P,D,L,T,FX,EX as plain_example,DER,TRAP,CHK,con,CHAPTER
from examples import rebuild
from links import apply as add_links
def EX(i,problem,steps,c=None,level="core"):
    return rebuild(i,problem,steps,CHAPTER,c,level) or plain_example(i,problem,steps,c,level)
CH='eb003ad4-1a17-4bdf-a66a-661c02ed2417'
ROOT=HERE.parents[3]
OUT=ROOT/'frontend/notes/data/chapters'/CH
AUTHOR={'kind':'llm','model':'gpt-6','mode':'written in session','spec':'v2 (professional)'}
def cfg(num): return json.loads((HERE.parent/'sources'/CH/(num+'.json')).read_text())
def F(num,index,caption):
    f=cfg(num)['figures'][index]
    return {'id':'blk-'+f['fig_id'],'type':'figure','level':'core','fig_id':f['fig_id'],'tool':f['tool'],'params':f['params'],'caption':caption}
def link(fid,part,words):return '{{'+fid+'.'+part+'|'+words+'}}'
def family_reference(num,index,ident,title):
    f=cfg(num)['figures'][index];fid=f['fig_id'];rows=[];current=None
    for part in f['parts']:
        if part.endswith('-label'):continue
        if part=='el-h' and f['tool']=='periodic_table':continue
        if part.startswith('group-'):
            group=part.removeprefix('group-').upper()
            current=[link(fid,part,'Group '+group),[]];rows.append(current)
        elif part in ['s_block','p_block','d_block','f_block']:
            current=None
        elif part in ['lanthanoids','actinoids']:
            current=[link(fid,part,part.capitalize()),[]];rows.append(current)
        elif current is not None and (part.startswith('el-') or part in ['eka_aluminium','eka_silicon']):
            word=part[3:].capitalize() if part.startswith('el-') else part.replace('_','-').capitalize()
            current[1].append(link(fid,part,word))
    return T(ident,['Family','Member symbols'],[[g,', '.join(es)] for g,es in rows if es],title=title,level='more')
def topic(num,groups,concepts,recap,intro=None):
    c=cfg(num)
    assert len(groups)==len(c['subtopics'])
    subs=[dict(s,blocks=[add_links(x) for x in b]) for s,b in zip(c['subtopics'],groups)]
    cs={}
    for sub,entries in zip(subs,concepts):
        for suffix,label,block,tip in entries:
            key=sub['key'].rstrip('-')+'-'+suffix
            cs[key]=con(block,label,tip)
            for b in sub['blocks']:
                if b['id']==block: b.setdefault('concepts',[]).append(key)
    return {'schema':'qx-notes/v1','id':CH[:8]+'-'+num,'status':'draft','generated_on':'2026-10-30','reading_level':'class11-neet','language':'en','source':c['source'],'chapter':c['chapter'],'topic':c['topic'],'author':AUTHOR,'concepts':cs,'intro':intro or [],'subtopics':subs,'recap':recap}
def save(notes):
    sys.path.insert(0,str(HERE.parent.parent))
    import notes_core as core
    notes=[core.autolink(core.balance_answers(n)) for n in notes]
    OUT.mkdir(parents=True,exist_ok=True)
    for n in notes:
        (OUT/(n['topic']['number']+'.note.json')).write_text(json.dumps(n,ensure_ascii=False,indent=1))
    manifest={'schema':'qx-notes-chapter/v1','chapter':notes[0]['chapter'],'updated':'2026-10-30','topics':[{'id':n['topic']['id'],'number':n['topic']['number'],'name':n['topic']['name'],'file':n['topic']['number']+'.note.json','status':'ready','subtopics':[{k:s[k] for k in ('id','key','name')} for s in n['subtopics']],'model':AUTHOR['model'],'mode':AUTHOR['mode'],'generated_on':n['generated_on']} for n in notes]}
    (OUT/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=1))
if __name__=='__main__':
    save([n for mod in ('t31_34','t35','t36','t37chemical') for n in importlib.import_module(mod).NOTES])
