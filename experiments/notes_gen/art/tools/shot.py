import os, sys
from playwright.sync_api import sync_playwright
# shot.py fig_id out.png [part ...]  : element screenshot of the figure, plus one per lit part
fid, out, parts = sys.argv[1], sys.argv[2], sys.argv[3:]
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1300, "height": 1000})
    pg.goto(f"{os.environ.get('QX_PREVIEW', 'http://127.0.0.1:8017')}/notes/gallery.html#{fid}"); pg.wait_for_timeout(2500)
    el = pg.evaluate_handle("(w) => [...document.querySelectorAll('svg[data-fig]')].find(s => (s.getAttribute('data-fig')||'').startsWith(w))", fid).as_element()
    el.evaluate("e => e.scrollIntoView({block: 'center'})"); pg.wait_for_timeout(300)
    el.screenshot(path=out)
    for part in parts:
        lab = el.query_selector(f".fig-label[data-figpart$=':{part}']")
        bb = lab.query_selector('text').bounding_box(); pg.mouse.move(0, 0); pg.mouse.move(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2); pg.wait_for_timeout(250); el.screenshot(path=out.replace('.png', f'_{part}.png'))
    b.close()
