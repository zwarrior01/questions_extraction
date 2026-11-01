import json, threading
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
OUT = Path('/tmp/solution-reference-review')
OUT.mkdir(exist_ok=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args): pass
server = ThreadingHTTPServer(('127.0.0.1', 0), partial(Quiet, directory=str(ROOT)))
threading.Thread(target=server.serve_forever, daemon=True).start()
origin = f'http://127.0.0.1:{server.server_port}'
errors, outside = [], []
checks = 0
def check(value, label):
    global checks
    assert value, label
    checks += 1
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    context = browser.new_context(viewport={'width':400, 'height':900})
    context.route('**/*', lambda r: r.continue_() if r.request.url.startswith(origin) else (outside.append(r.request.url),r.abort()))
    page = context.new_page()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(origin+'/frontend/solution_v2/reference/index.html')
    page.wait_for_selector('#figure svg')
    frames = 0
    for width in [320,400,1200]:
        page.set_viewport_size({'width':width,'height':900})
        for step in range(5):
            page.evaluate('(n)=>ReferenceSolution.go(n)',step)
            if page.locator('.tool-working').count(): page.locator('.tool-working summary').click()
            for progress in ['0','50','100']:
                page.locator('#timeline').fill(progress)
                check(not page.evaluate('document.documentElement.scrollWidth>innerWidth+1'),f'overflow {width}/{step}/{progress}')
                check(page.locator('#figure > svg').count()==1,'figure')
                check(not page.locator('.fig-missing').count(),'math tool rendered')
                check(not page.evaluate('/NaN|undefined|Infinity/.test(document.querySelector("#figure").innerHTML+document.querySelector("#working").innerHTML)'),'finite geometry')
                frames += 1
                if width==400 and step in [1,2,3] and progress=='50':
                    page.screenshot(path=str(OUT/f'tool-step-{step+1}-half.png'),full_page=True)
            if width==400:
                if page.locator('.tool-working').count(): page.locator('.tool-working summary').click()
                page.screenshot(path=str(OUT/f'step-{step+1}.png'),full_page=True)
    page.set_viewport_size({'width':400,'height':900})
    page.evaluate('ReferenceSolution.go(1)')
    page.locator('[data-link=Fy]').first.click()
    check(page.locator('#figure [data-force=Fy].lit').count()==1,'quantity highlights figure')
    page.locator('#figure [data-force=Fx]').focus();page.keyboard.press('Enter')
    check(page.locator('#figure [data-force=Fx].lit').count()==1,'keyboard figure link')
    page.locator('#formula-toggle').click();check(page.locator('#formula-panel').is_visible(),'formula sheet')
    page.locator('#idea-toggle').click();check(page.locator('#idea-panel').is_visible(),'key idea')
    page.locator('#save').click();page.reload();check(page.locator('#save').get_attribute('aria-pressed')=='true','saved persistently')
    page.locator('#more').click();check(page.locator('#info').is_visible(),'information');page.keyboard.press('Escape')
    page.locator('#play').click();page.wait_for_timeout(200);page.locator('#play').click()
    v=page.locator('#timeline').input_value();page.wait_for_timeout(100);check(v==page.locator('#timeline').input_value(),'pause')
    page.emulate_media(reduced_motion='reduce');page.locator('#play').click()
    check(not page.evaluate('ReferenceSolution.state.playing'),'reduced motion discrete')
    page.evaluate('ReferenceSolution.go(4)');check('1.90 m/s²' in page.locator('.answer').inner_text(),'final answer')
    page.locator('#similar').click();check(page.evaluate('ReferenceSolution.state.scale')==2,'similar question')
    check('10 kg' in page.locator('#question-text').inner_text(),'updated question')
    page.evaluate('ReferenceSolution.go(2)');page.locator('.tool-working summary').click();page.locator('#timeline').fill('100')
    check('78 N' in page.locator('#working').inner_text(),'updated normal reaction')
    # Independent numerical check of both variants; no rounded intermediate recycled.
    from math import sqrt
    for k in [1,2]:
        acceleration=(20*k*sqrt(3)/2-.2*(5*k*9.8-20*k/2))/(5*k)
        check(abs(acceleration-(50*sqrt(3)-39)/25)<1e-12,'exact expression')
        check(f'{acceleration:.2f}'=='1.90','rounded final answer')
    page.add_style_tag(content='body,button{font-family:Verdana!important;font-size:20px!important}')
    check(not page.evaluate('document.documentElement.scrollWidth>innerWidth+1'),'wide font')
    check(not errors,str(errors));check(not outside,str(outside))
    browser.close()
server.shutdown()
report={'checks':checks,'frames':frames,'widths':[320,400,1200],'errors':errors,'outside_requests':outside}
Path(__file__).with_name('results.json').write_text(json.dumps(report,indent=2)+'\n')
print(f'Reference page: {checks} checks pass; {frames} frames; widths 320/400/1200; no errors or outside requests.')
