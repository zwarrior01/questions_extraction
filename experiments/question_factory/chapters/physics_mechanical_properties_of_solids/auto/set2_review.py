"""Read-only validation through existing solution-page and figure harness APIs."""
import json
import os
import pathlib
import sys

CH=pathlib.Path(__file__).resolve().parents[1]
ROOT=pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'experiments/question_factory/tools'))
sys.path.insert(0,str(ROOT/'experiments/figkit'))

items=[i for f in sorted((CH/'drafts').glob('*-s2.json')) for i in json.loads(f.read_text())['items']]
if sys.argv[1]=='solutions':
    import solution32
    problems=[]
    for j,i in enumerate(items,1):
        meta=dict(subject='Physics',chapter='Mechanical Properties of Solids',subtopic=i['variant'],variant_name=i['solution']['title'],**{'class':11})
        p=solution32.check(solution32.spec(i,meta,f'QFAC_Q{j:03d}'))
        if p: problems.append({'variant':i['variant'],'problems':p})
    result=dict(solution_pages_checked=len(items),problems=problems)
    (CH/'auto/set2_solution_page_checks.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result),flush=True)
    sys.exit(bool(problems))

if sys.argv[1]=='figures':
    import figkit
    dep=pathlib.Path.home()/'.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu'
    if dep.exists(): os.environ['LD_LIBRARY_PATH']=str(dep)+':'+os.environ.get('LD_LIBRARY_PATH','')
    out=CH/'auto/set2_figure_review'
    out.mkdir(exist_ok=True)
    results=[]
    for i in items:
        f=i.get('figure')
        if not f: continue
        r=figkit.browser_half(f['fig'],[{'name':i['variant']+'-s2','params':f['params']}],str(out/i['variant']))
        results.extend(r)
        print(i['variant'], [(x['width'],x.get('error'),len(x.get('problems',[]))) for x in r],flush=True)
    (out/'report.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
    for j in range(0,len(results),6):
        figkit.contact_sheet('Set 2 question figures',results[j:j+6],str(out/f'sheet_{j//6+1}.png'))
    print('Figures:',len(results)//2,'at both 360 and 720 px.',flush=True)
