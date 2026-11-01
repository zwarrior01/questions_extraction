import json,threading,os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3]; OUT=Path(__file__).parent/'artifacts';OUT.mkdir(exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT)));threading.Thread(target=server.serve_forever,daemon=True).start()
origin=f'http://127.0.0.1:{server.server_port}';url=origin+'/frontend/solution_v2/index.html';errors=[];outside=[];checks=0

def check(v,msg):
 global checks
 assert v,msg
 checks+=1
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
 c=b.new_context(viewport={'width':400,'height':844})
 c.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin) or r.request.url.startswith('file:') else (outside.append(r.request.url),r.abort()))
 page=c.new_page();file_result='passed'
 try:page.goto((ROOT/'frontend/solution_v2/index.html').as_uri())
 except Exception as e:
  if 'ERR_BLOCKED_BY_ADMINISTRATOR' not in str(e):raise
  file_result='blocked by managed Chromium policy';page.close();page=c.new_page()
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
 page.goto(url);page.wait_for_selector('#scene-title')
 ids=page.evaluate('SOLUTION_V2.lessons.map(l=>l.id)');frames=0
 for width in [320,400,1000]:
  page.set_viewport_size({'width':width,'height':900})
  for id in ids:
   page.goto(url+'#'+id);page.wait_for_selector('#scene-title')
   count=page.evaluate('SOLUTION_V2.lessons.find(l=>l.id===V2Player.state.lesson).scenes.length')
   for i in range(count):
    page.evaluate('(i)=>V2Player.go(i)',i)
    for v in ['0','50','100']:
     page.locator('#scrub').fill(v)
     check(not page.evaluate('document.documentElement.scrollWidth>innerWidth+1'),f'overflow {id}/{i}/{v}/{width}')
     check(page.locator('#diagram svg').count()==1,f'diagram {id}/{i}')
     check(not page.locator('.fig-missing').count(),f'no tool error {id}/{i}')
     frames+=1
     if width==400 and v=='50' and (id,i) in [('MIPL_Q001R',2),('MIPL_Q024R',7)]:
      page.screenshot(path=str(OUT/f'{id}-{i}-half.png'),full_page=True)
    if width==400 and (id,i) in [('MIPL_Q001R',2),('MIPL_Q002R',5),('MIPL_Q005R',6),('MIPL_Q011R',4),('MIPL_Q017R',3),('MIPL_Q024R',3),('MIPL_Q024R',7),('MIPL_Q024R',8),('MIPL_Q027R',5),('MIPL_Q031R',5),('MIPL_Q033R',5),('MIPL_Q035R',4)]:
     page.screenshot(path=str(OUT/f'{id}-{i}.png'),full_page=True)
   check(page.locator('#phase').text_content()=='Answer',id+' final answer')
 # Roundtrip, no mutation, full source, reverse/forward links and clock.
 page.goto(url+'#MIPL_Q001R');page.locator('#legend [data-link=A]').click();check(page.evaluate('V2Player.state.focused')=='A','text → part')
 page.locator('#diagram [data-quantity=A][role=button]').click();check(page.evaluate('V2Player.state.index')==2,'part → step')
 page.evaluate('V2Player.go(2)');page.locator('#scrub').fill('42');old=page.locator('#math').inner_html();page.locator('#next').click();page.locator('#prev').click();page.locator('#scrub').fill('42');check(old==page.locator('#math').inner_html(),'rewind deterministic')
 page.locator('#play').click();page.wait_for_timeout(200);page.locator('#play').click();v=page.locator('#scrub').input_value();page.wait_for_timeout(150);check(v==page.locator('#scrub').input_value(),'pause stable')
 page.emulate_media(reduced_motion='reduce');page.locator('#play').click();v=page.locator('#scrub').input_value();page.wait_for_timeout(150);check(v==page.locator('#scrub').input_value(),'reduced motion discrete')
 page.locator('#scrub').focus();page.keyboard.press('ArrowRight');check(page.locator('#scrub').input_value()!=v,'keyboard scrub')
 page.locator('#browse').click();check(page.locator('#example-list a').count()==10,'all samples listed');check(page.locator('#coverage p').count()==63,'coverage');page.keyboard.press('Escape');check(not page.locator('#examples').is_visible(),'escape')
 page.set_viewport_size({'width':400,'height':844})
 for id in ids:
  page.goto(url+'#'+id);page.locator('#question summary').click();check(bool(page.locator('#source').inner_text()),'full source rendered')
  page.add_style_tag(content='body,button{font-family:Verdana,sans-serif!important;font-size:20px!important}')
  page.evaluate('V2Player.go(2)');page.locator('#finish').click();check(not page.evaluate('document.documentElement.scrollWidth>innerWidth+1'),'wide font '+id)
  page.locator('.ledger summary').click()
  expected=page.evaluate('SOLUTION_V2.lessons.find(l=>l.id===V2Player.state.lesson).scenes.filter(s=>s.math).length')
  check(page.locator('.ledger-math > svg').count()==expected,'ledger final maths '+id)
  check(not page.evaluate('document.documentElement.scrollWidth>innerWidth+1'),'ledger overflow '+id)
 check(not errors,str(errors));check(not outside,str(outside));b.close()
server.shutdown()
report=dict(checks=checks,frames=frames,widths=[320,400,1000],errors=errors,outside_requests=outside,file_navigation=file_result)
(OUT/'browser.json').write_text(json.dumps(report,indent=2)+'\n')
print(f'Browser: {checks} checks pass; {frames} scene frames; widths 320/400/1000; no errors or outside requests. File navigation: {file_result}.')
