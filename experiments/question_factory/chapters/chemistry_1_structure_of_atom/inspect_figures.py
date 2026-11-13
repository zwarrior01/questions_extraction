"""Visual inspection of individual question figures using the existing figkit measurements.
Loads the app's figure CSS and initialises the existing chemistry data, which figkit's
stock browser harness omits. No chapter render, export or new figure tool is involved.
"""
import sys,pathlib,json,threading,http.server,functools
from playwright.sync_api import sync_playwright
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[2]/'figkit'))
import figkit
examples={}
for f in sorted((P/'drafts').glob('*.json')):
 for it in json.loads(f.read_text())['items']:
  if it.get('figure'):
   ex={'name':it['variant'],'params':it['figure']['params']}
   examples.setdefault(it['figure']['fig'],[]).append(ex)
out=P/'figure_review';out.mkdir(exist_ok=True)
allresults=[]
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(figkit.Quiet,directory=figkit.REPO))
threading.Thread(target=srv.serve_forever,daemon=True).start()
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch();page=b.new_page(viewport={'width':760,'height':1400},device_scale_factor=2)
  page.goto(f'http://127.0.0.1:{srv.server_port}/experiments/figkit/harness.html')
  page.wait_for_selector("body[data-ready='1']")
  page.add_style_tag(url='/frontend/notes/figures.css')
  page.evaluate("async () => QXFigures.chem.setData(await (await fetch('/frontend/notes/data/elements.json')).json())")
  for tool,exs in examples.items():
   results=[];shots=out/tool/'shots';shots.mkdir(parents=True,exist_ok=True)
   for i,ex in enumerate(exs):
    for w in (360,720):
     res=page.evaluate('([s,w]) => FK.draw(s,w)',[{'fig':tool,'params':ex['params']},w]);shot=shots/f'{i:02d}_{w}.png'
     if not res.get('error'):page.locator('#host').screenshot(path=str(shot))
     results.append({'example':ex['name'],'width':w,'shot':str(shot) if not res.get('error') else None,**res})
   figkit.contact_sheet(tool,results,str(out/(tool+'.png')));allresults+=results
   print(tool,[(r['example'],r['width'],r.get('error'),len(r.get('problems',[]))) for r in results])
  b.close()
finally:srv.shutdown()
(out/'measurements.json').write_text(json.dumps(allresults,ensure_ascii=False,indent=2))
