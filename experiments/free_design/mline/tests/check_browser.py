"""Try file://, then loopback if managed policy blocks it; forbid outside HTTP(S).
Usage: python3 experiments/free_design/mline/tests/check_browser.py
Requires Playwright and a Chromium executable (CHROMIUM_PATH overrides the default).
"""
import json, os, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'tests/artifacts'; OUT.mkdir(exist_ok=True)
FILE_URL=(ROOT/'pages/index.html').as_uri()
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(ROOT.parents[2])))
threading.Thread(target=server.serve_forever,daemon=True).start()
ORIGIN=f'http://127.0.0.1:{server.server_port}'
URL=FILE_URL
file_open='not attempted'
errors=[]; network=[]; report=[]; checks=0

def check(value,message):
    global checks
    assert value,message
    checks+=1

def overflow(page):
    return page.evaluate('''() => ({body:document.documentElement.scrollWidth>innerWidth+1,
      bad:[...document.querySelectorAll('main p,main h1,main h3,.option,.readout,main .step,main .visual')].filter(e=>e.getClientRects().length).filter(e=>{const r=e.getBoundingClientRect();return r.left < -1 || r.right > innerWidth+1;}).map(e=>e.outerHTML.slice(0,120)),
      math:[...document.querySelectorAll('.math-wrap')].filter(e=>e.scrollWidth>e.clientWidth+2).length})''')

def svg_check(page):
    return page.evaluate('''() => [...document.querySelectorAll('#figure svg')].flatMap(svg=>{
      const vb=svg.viewBox.baseVal;return [...svg.querySelectorAll('text')].filter(e=>{const b=e.getBBox();return b.x < -1 || b.y < -1 || b.x+b.width>vb.width+1 || b.y+b.height>vb.height+1;}).map(e=>e.textContent);
    })''')
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':400,'height':844},device_scale_factor=1)
    context.route('http://**/*',lambda route:route.continue_() if route.request.url.startswith(ORIGIN+'/') else (network.append(route.request.url),route.abort()))
    context.route('https://**/*',lambda route:(network.append(route.request.url),route.abort()))
    page=context.new_page();page.on('pageerror',lambda error:errors.append(str(error)))
    page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
    try:
        page.goto(FILE_URL)
        file_open='passed'
    except Exception as exc:
        if 'ERR_BLOCKED_BY_ADMINISTRATOR' not in str(exc): raise
        file_open='blocked by managed Chromium policy (ERR_BLOCKED_BY_ADMINISTRATOR)'
        URL=ORIGIN+'/experiments/free_design/mline/pages/index.html'
        page.close()
        page=context.new_page()
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
        page.goto(URL)
    page.wait_for_selector('.home-hero')
    check(page.locator('.topic-card').count()==6,'six conceptual entry points')
    page.screenshot(path=str(OUT/'home-400.png'),full_page=True)
    for width,height in [(320,740),(400,844),(768,1024),(1440,1000)]:
        page.set_viewport_size({'width':width,'height':height})
        for n in range(1,27):
            page.goto(URL+f'#3.{n}');page.wait_for_selector('#reveal')
            check(not page.locator('#working').is_visible(),f'3.{n}: no unsolicited answer')
            if page.locator('[data-choice]').count():page.locator('[data-choice]').first.click()
            page.locator('#reveal').click();page.wait_for_selector('#working:not([hidden])')
            check(page.locator('.step').count()>=2,f'3.{n}: working')
            check(page.locator('.answer').is_visible(),f'3.{n}: answer or hold visible')
            shape=overflow(page);check(not shape['body'] and not shape['bad'],f'{width} / 3.{n}: {shape}')
            if page.locator('#clock').count():
                for fraction in [0,.25,.5,.75,1]:
                    page.locator('#clock').evaluate('(e,f)=>{e.value=Number(e.max)*f;e.dispatchEvent(new Event("input",{bubbles:true}));}',fraction)
                    check(not svg_check(page),f'{width} / 3.{n}: clipped SVG text {svg_check(page)}')
                    check('NaN' not in page.locator('#figure').inner_html(),f'3.{n}: finite frame')
                page.locator('#reset').click();check(page.locator('#clock').input_value()=='0','reset clock')
                page.locator('#end').click();check(float(page.locator('#clock').input_value())>0,'end control')
            if page.locator('[data-transfer]').count():
                page.locator('[data-transfer]').first.click();check(bool(page.locator('#transfer-feedback').inner_text()),'retrieval feedback')
            if page.locator('#eq-progress').count():
                page.locator('.eq-box summary').click();page.locator('#eq-progress').fill('1');check(page.locator('#equation svg').count()==1,'shared arithmetic renders')
            report.append({'width':width,'question':f'3.{n}','locally_scrollable_equations':shape['math']})
            if width==400 and n in [5,19,23,24,25,26]:
                page.locator('#working').scroll_into_view_if_needed();page.screenshot(path=str(OUT/f'q{n}-400.png'),full_page=True)
        if width==1440:
            page.goto(URL);page.screenshot(path=str(OUT/'home-1440.png'),full_page=True)
    # Navigation, multi-choice, local review storage, search and source filter.
    page.set_viewport_size({'width':400,'height':844});page.goto(URL+'#3.9')
    page.locator('[data-choice="0"]').click();page.locator('[data-choice="3"]').click()
    check(page.locator('.option[aria-pressed=true]').count()==2,'multi-select')
    page.locator('#bottom-action').click();check('matches' in page.locator('.feedback').inner_text(),'multi-select result')
    page.locator('#review').click();page.reload();page.locator('#reveal').click();check(page.locator('#review').get_attribute('aria-pressed')=='true','review survives reload')
    page.locator('#browse').click();page.locator('[data-filter=review]').click();check(page.locator('.map-item').count()==7,'seven source checks')
    page.locator('#search').fill('3.24');check(page.locator('.map-item').count()==1,'search in filter')
    page.keyboard.press('Escape');check(not page.locator('#chapter').is_visible(),'escape closes dialog')
    check(page.evaluate('document.activeElement.id')=='browse','dialog focus restored')
    page.locator('#bottom-action').click();check(page.url.endswith('#3.10'),'next navigation')
    page.locator('#prev').click();check(page.url.endswith('#3.9'),'previous navigation')
    # Wider system font and larger text, including long mathematics.
    for n in [4,5,18,19,23,24,25,26]:
        page.goto(URL+f'#3.{n}');page.locator('#reveal').click()
        page.add_style_tag(content='body,button,input {font-family:Verdana,sans-serif!important;font-size:20px!important;}')
        shape=overflow(page);check(not shape['body'] and not shape['bad'],f'large type 3.{n}: {shape}')
    # Reduced motion advances only by an explicit small step, never autoplay.
    page.emulate_media(reduced_motion='reduce');page.goto(URL+'#3.5');page.locator('#reveal').click();page.locator('#play').click()
    v=page.locator('#clock').input_value();page.wait_for_timeout(350)
    check(v==page.locator('#clock').input_value() and 0<float(v)<4,'reduced motion uses a discrete step')
    page.emulate_media(reduced_motion='no-preference');page.locator('#reset').click();page.locator('#play').click();page.wait_for_timeout(180);page.locator('#play').click()
    v=page.locator('#clock').input_value();page.wait_for_timeout(180);check(float(v)>0 and v==page.locator('#clock').input_value(),'play and pause')
    # Keyboard slider: one-handed touch has a keyboard equivalent.
    page.locator('#reset').click();page.locator('#clock').focus();page.keyboard.press('ArrowRight');check(float(page.locator('#clock').input_value())>0,'keyboard range')
    # Storage failure must not block the page.
    isolated=browser.new_context(viewport={'width':400,'height':844})
    isolated.add_init_script('Storage.prototype.getItem=()=>{throw Error("blocked")};Storage.prototype.setItem=()=>{throw Error("blocked")};')
    pp=isolated.new_page();pp.goto(URL+'#3.5');pp.locator('#reveal').click();pp.locator('#review').click();check(pp.locator('#review').get_attribute('aria-pressed')=='true','works when storage blocked');isolated.close()
    check(not errors,f'browser errors: {errors}');check(not network,f'network attempts: {network}')
    browser.close()
server.shutdown()
result={'file_open':file_open,'checks':checks,'question_viewports':len(report),'widths':[320,400,768,1440],'browser_errors':errors,'http_requests':network,'rows':report}
(OUT/'browser-report.json').write_text(json.dumps(result,indent=2)+'\n')
print(f'Browser checks: {checks} passed; {len(report)} question/viewport combinations; 0 browser errors; 0 outside HTTP(S) requests.')
print('File open: '+file_open)
print('Chromium local static server; widths 320, 400, 768, 1440; Verdana 20px; reduced motion; keyboard; storage blocked.')
