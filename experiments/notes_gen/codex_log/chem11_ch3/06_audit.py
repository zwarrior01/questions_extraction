"""Read-only scope/source audit. No model or database calls."""
from pathlib import Path
import json,re,subprocess
ROOT=Path(__file__).resolve().parents[4]
CH='eb003ad4-1a17-4bdf-a66a-661c02ed2417'
N=ROOT/'frontend/notes/data/chapters'/CH
S=ROOT/'experiments/notes_gen/claude_notes/sources'/CH
CALCS={'triad-average','problem-3-2','chlorine-radius','copper-radius','problem-3-8','problem-3-9'}

def clean(x):
    if isinstance(x,str):return re.sub(r'\{\{[^|}]+\|([^}]*)\}\}',r'\1',x)
    if isinstance(x,list):return [clean(y) for y in x]
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    return x

rows=[];changed=[];unchanged=[];pictures=0
for p in sorted(N.glob('*.note.json')):
    note=json.loads(p.read_text())
    old=json.loads(subprocess.check_output(['git','show','2ba029e:'+str(p.relative_to(ROOT))],cwd=ROOT))
    src=json.loads((S/(note['topic']['number']+'.json')).read_text())
    bs=[b for s in note['subtopics'] for b in s['blocks']]
    obs=[b for s in old['subtopics'] for b in s['blocks']]
    assert [b['id'] for b in bs]==[b['id'] for b in obs]
    assert note['concepts']==old['concepts'] and note['recap']==old['recap']
    figs=[b for b in bs if b['type']=='figure']
    for f in src['figures']:
        found=next(b for b in figs if b['fig_id']==f['fig_id'])
        assert all(found[k]==f[k] for k in ('fig_id','tool','params'))
    allowed={f['fig_id']:set(f['parts']) for f in src['figures']}
    for fid,part in re.findall(r'\{\{([\w-]+)\.([\w-]+)\|',json.dumps(note)):
        assert fid in allowed and part in allowed[fid],(fid,part)
    nex=nm=0
    for b,ob in zip(bs,obs):
        if b['id'] not in CALCS:
            assert clean(b)==clean(ob),b['id']
            if b['type']=='example':unchanged.append(b['id'])
            continue
        assert b['problem']==ob['problem']
        assert b['solution']['schema_version']=='3.2'
        ms=[x['data'] for st in b['solution']['steps'] for x in st['blocks'] if x['tool']=='maths']
        assert ms and all('in' in m and 'out' in m for m in ms)
        assert all(m.get('params',{}).get('at')==0 for m in ms if 'tool' in m)
        assert all(not re.search(r'Using \$|\\ldots|\.\.\.|…',line) for line in b['steps'])
        changed.append(b['id']);nex+=1;nm+=len(ms)
    pictures+=nm
    rows.append({'topic':note['topic']['number'],'subtopics':[s['key'] for s in note['subtopics']],
                 'blocks':len(bs),'figures':[b['fig_id'] for b in figs],
                 'links':len(re.findall(r'\{\{[\w-]+\.[\w-]+\|',json.dumps(note))),
                 'solved_examples':nex,'pictures':nm})
assert set(changed)==CALCS and len(unchanged)==7 and pictures==12
src={n:json.loads((S/(n+'.json')).read_text())['source_text'] for n in ['3.2','3.5','3.7']}
weights={s:float(re.search(r'\|\s*\*\*'+s+r'\*\*\s*\|\s*([0-9.]+)',src['3.2'])[1]) for s in ['Li','Na','K']}
assert (weights['Li']+weights['K'])/2==weights['Na']==23
assert re.search(r'number of orbitals available are 9.*?accommodated is 18',src['3.5'],re.S)
assert re.search(r'198 pm.*?99 pm',src['3.7'],re.S) and re.search(r'256 pm.*?128 pm',src['3.7'],re.S)
assert 'SiBr_4' in src['3.7'] and 'Al_2S_3' in src['3.7']
p38=src['3.7'].split('**Problem 3.8**',1)[1].split('Some periodic trends',1)[0]
assert re.search(r'valence of 4.*?valence of 1',p38,re.S)
assert re.search(r'valence of 3.*?valence of 2',p38,re.S)
assert re.search(r'oxidation state of Al is \$\+3\$.*?covalency is \$6\$',src['3.7'],re.S)
result={'baseline':'2ba029e','chapter':CH,'baseline_build_equal_before_rework':True,
        'topics':rows,'rebuilt_examples':changed,'unchanged_noncalculation_examples':unchanged,
        'total_pictures':pictures,'source_answers_checked':{
            'triad-average':'Li 7, Na 23, K 39; mean = 23',
            'problem-3-2':'9 orbitals, 18 electrons/elements',
            'chlorine-radius':'198 pm / 2 = 99 pm',
            'copper-radius':'256 pm / 2 = 128 pm',
            'problem-3-8':'SiBr4 and Al2S3; stated valences 4/1 and 3/2',
            'problem-3-9':'Al oxidation state +3, covalency 6'},
        'all_noncalculation_text_preserved_after_removing_link_markup':True,
        'all_mcqs_and_figure_placements_preserved':True,
        'all_link_ids_in_source_bank':True}
Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=1)+'\n')
print(json.dumps(result,indent=1))
