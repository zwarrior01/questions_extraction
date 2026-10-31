"""Session-written notes. Reproducible chapter builder; no model calls or database writes."""
import json, pathlib, sys, importlib
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from build import P,D,L,T,FX,DER,TRAP,CHK,con,CHAPTER
from examples import rebuild_example
from links import apply_links
def EX(i,problem,steps,c=None,level='core'):
    return rebuild_example(i,problem,steps,CHAPTER,c,level)
CH='74482fa9-7501-42fb-b013-6ca5ea25bb09'
ROOT=HERE.parents[3]
OUT=ROOT/'frontend/notes/data/chapters'/CH
AUTHOR={'kind':'llm','model':'gpt-6','mode':'written in session','spec':'v2 (professional)'}
def cfg(num): return json.loads((HERE.parent/'sources'/CH/(num+'.json')).read_text())
def F(num,index,caption):
    f=cfg(num)['figures'][index]
    return {'id':'blk-'+f['fig_id'],'type':'figure','level':'core','fig_id':f['fig_id'],'tool':f['tool'],'params':f['params'],'caption':caption}
def topic(num,groups,concepts,recap,intro=None):
    c=cfg(num)
    assert len(groups)==len(c['subtopics'])
    subs=[dict(s,blocks=[apply_links(x) for x in b]) for s,b in zip(c['subtopics'],groups)]
    cs={}
    for sub,entries in zip(subs,concepts):
        for suffix,label,block,tip in entries:
            key=sub['key'].rstrip('-')+'-'+suffix
            cs[key]=con(block,label,tip)
            for b in sub['blocks']:
                if b['id']==block: b.setdefault('concepts',[]).append(key)
    return {'schema':'qx-notes/v1','id':CH[:8]+'-'+num,'status':'draft','generated_on':'2026-10-30','reading_level':'class12-neet','language':'en','source':f'NCERT Chemistry Class 12, Chapter 1 (Solutions), Section {num}','chapter':dict(c['chapter'],subject='Chemistry', **{'class':12}),'topic':c['topic'],'author':AUTHOR,'concepts':cs,'intro':intro or [],'subtopics':subs,'recap':recap}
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
    save([n for mod in ('t11_12','t13','t14','t15','t16','t17') for n in importlib.import_module(mod).NOTES])
