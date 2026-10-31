"""Read-only audit of the generated files; does not access a model or the database."""
from pathlib import Path
import json,re,subprocess
ROOT=Path(__file__).resolve().parents[4]
CH='74482fa9-7501-42fb-b013-6ca5ea25bb09'
FOLDER=ROOT/'frontend/notes/data/chapters'/CH
SRC=ROOT/'experiments/notes_gen/claude_notes/sources'/CH
clean=lambda s:re.sub(r'\{\{[^|}]+\|([^}]*)\}\}',r'\1',s)
rows=[];all_ex=[];picture_count=0
for p in sorted(FOLDER.glob('*.note.json')):
    n=json.loads(p.read_text());b=n.get('intro',[])+[x for s in n['subtopics'] for x in s['blocks']]
    raw=json.dumps(n,ensure_ascii=False);cfg=json.loads((SRC/(n['topic']['number']+'.json')).read_text())
    figs=[x for x in b if x['type']=='figure'];examples=[x for x in b if x['type']=='example']
    for f in cfg['figures']:
        found=next(x for x in figs if x['fig_id']==f['fig_id'])
        assert all(found[k]==f[k] for k in ['fig_id','tool','params'])
        for part in f['parts']:assert '{{'+f['fig_id']+'.'+part+'|' in raw,(f['fig_id'],part)
    old=json.loads(subprocess.check_output(['git','show','origin/codex/notes-chem12-solutions:'+str(p.relative_to(ROOT))],cwd=ROOT))
    old_ex={x['id']:x for s in old['subtopics'] for x in s['blocks'] if x['type']=='example'}
    for x in examples:
        assert 'solution' in x
        assert clean(x['problem'])==clean(old_ex[x['id']]['problem'])
        assert all(clean(line) in [clean(y) for y in x['steps']] for line in old_ex[x['id']]['steps'])
        ss=x['solution']['steps'];assert len(ss)<=8
        maths=[z['data'] for st in ss for z in st['blocks'] if z['tool']=='maths'];assert maths
        for m in maths:
            assert 'in' in m and 'out' in m
            if 'tool' in m:assert m['params']['at']==0
        picture_count+=len(maths);all_ex.append(x['id'])
    rows.append({'topic':n['topic']['number'],'subtopics':[s['key'] for s in n['subtopics']],
                 'blocks':len(b),'figures':[x['fig_id'] for x in figs],
                 'links':len(re.findall(r'\{\{[\w-]+\.[\w-]+\|',raw)),
                 'solved_examples':len(examples),'maths_pictures':sum(z['tool']=='maths' for x in examples for st in x['solution']['steps'] for z in st['blocks'])})
assert len(rows)==7 and sum(len(x['subtopics']) for x in rows)==15 and len(all_ex)==15
result={'scope':CH,'topics':rows,'total_examples':len(all_ex),'total_maths_pictures':picture_count,
        'original_example_questions_and_all_working_lines_retained':True,
        'all_bank_params_exact_and_all_parts_linked':True,
        'all_maths_have_in_out_and_all_figure_tools_at_zero':True}
Path(__file__).with_name('02_audit.json').write_text(json.dumps(result,indent=1)+'\n')
print(json.dumps(result,indent=1))
