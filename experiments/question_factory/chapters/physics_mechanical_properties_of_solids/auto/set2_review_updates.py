import json,os,pathlib,sys
CH=pathlib.Path(__file__).resolve().parents[1];ROOT=pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT/'experiments/figkit'))
import figkit
os.environ['LD_LIBRARY_PATH']=str(pathlib.Path.home()/'.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu')+':'+os.environ.get('LD_LIBRARY_PATH','')
out=CH/'auto/set2_figure_review'
r=json.loads((out/'report.json').read_text())
for level in ['C1','C2']:
 i=json.loads((CH/f'drafts/{level}-s2.json').read_text())['items'][0];f=i['figure']
 new=figkit.browser_half(f['fig'],[dict(name=i['variant']+'-s2',params=f['params'])],str(out/i['variant']))
 r=[x for x in r if x['example']!=i['variant']+'-s2']+new
 print(i['variant'],[x.get('problems') for x in new],flush=True)
figkit.contact_sheet('Updated stress–strain questions',[x for x in r if x['example'] in ['C1.1-s2','C2.1-s2']],str(out/'updated_graphs.png'))
(out/'report.json').write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
