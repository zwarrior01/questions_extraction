"""Inspect the two existing-tool question diagrams without rendering/exporting the chapter."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[3]/'experiments/figkit'))
from figkit import browser_half,contact_sheet
examples=[]
for name in ('A3','B2'):
 for it in json.loads((P/'drafts'/f'{name}.json').read_text())['items']:
  if it.get('figure'):
   examples.append(dict(name=it['variant'],params=it['figure']['params']))
out=P/'figure_review';out.mkdir(exist_ok=True)
results=browser_half('graph',examples,str(out/'shots'))
(out/'measurements.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
contact_sheet('graph',results,str(out/'sheet.png'))
for r in results:
 print(r['example'],r['width'],'error:',r.get('error'),'problems:',json.dumps(r.get('problems',[])))
