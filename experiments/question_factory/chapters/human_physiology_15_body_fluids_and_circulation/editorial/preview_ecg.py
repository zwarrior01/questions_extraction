"""Inspect the existing ECG tool with fonts loaded before measurement; no library edits."""
import functools,http.server,json,sys,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
REPO=P.parents[4]
sys.path.insert(0,str(REPO/'experiments/figkit'))
from figkit import Quiet,contact_sheet
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(REPO)))
threading.Thread(target=server.serve_forever,daemon=True).start()
spec=json.loads((P.parent/'drafts/D3.json').read_text())['items'][0]['figure']
rows=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  page=b.new_page(viewport={'width':760,'height':1000},device_scale_factor=2)
  page.goto(f'http://127.0.0.1:{server.server_port}/experiments/figkit/harness.html')
  page.wait_for_selector("body[data-ready='1']")
  page.evaluate("async () => { await document.fonts.load('500 20px Caveat'); await document.fonts.load('700 20px Caveat'); await document.fonts.load('400 20px Kalam'); await document.fonts.load('700 20px Kalam'); await document.fonts.ready; }")
  print('Fonts:',page.evaluate("() => ({caveat:document.fonts.check('20px Caveat'), kalam:document.fonts.check('20px Kalam')})"))
  for width in (360,720):
   result=page.evaluate('([s,w])=>FK.draw(s,w)',[spec,width])
   shot=str(P/f'ecg_{width}.png');page.locator('#host').screenshot(path=shot)
   rows.append({'example':'D3.1 letter-only ECG','width':width,'shot':shot,**result})
   print(width,result.get('problems',[]))
  b.close()
finally: server.shutdown()
(P/'ecg_preview_checks.json').write_text(json.dumps(rows,indent=2)+'\n')
contact_sheet('ecg',rows,str(P/'ecg_sheet.png'))
