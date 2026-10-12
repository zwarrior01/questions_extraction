"""Hover check for a labelled anatomy figure: hovering each label must light its own part and nothing else.

    # terminal 1 (serve only the frontend, on localhost):
    cd <checkout>/frontend && python3 -m http.server 8765 --bind 127.0.0.1
    # terminal 2:
    <venv>/bin/python experiments/exemplar_figs/hover_check.py \
        "http://127.0.0.1:8765/notes/gallery.html#bio11-18-fig-18-1" bio11-18-fig-18-1
    (the second argument is the start of the svg's data-fig, i.e. the bank figure id)

Needs Playwright's Chromium to start (on Linux: `<venv>/bin/python -m playwright install-deps chromium`, needs sudo).
Prints one line per label: label text, part id, number of lit elements, parts lit that are NOT this label's part.
Exit code 1 if any label lights nothing or lights another part.
"""
import sys
from playwright.sync_api import sync_playwright

url, base = sys.argv[1], sys.argv[2]
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1300, "height": 1000})
    pg.goto(url)
    pg.wait_for_timeout(2500)
    # the figure drawn from this base: its parts are tagged "<id>:<part>"; find the svg that carries the base's parts
    svg = pg.evaluate_handle(
        """(want) => [...document.querySelectorAll('svg[data-fig]')].find(s => (s.getAttribute('data-fig') || '').startsWith(want))""", base)
    el = svg.as_element()
    if el is not None:
        el.evaluate("e => e.scrollIntoView({block: 'center'})")   # centred: a sticky header must not cover top labels
        pg.wait_for_timeout(300)
    if el is None:
        print("no figure svg found on the page; pass a page that draws the base")
        sys.exit(2)
    labels = el.query_selector_all(".fig-label[data-figpart]")
    print(f"{len(labels)} labels")
    for lab in labels:
        part = lab.get_attribute("data-figpart")
        text = (lab.evaluate("e => e.textContent") or "").strip().replace("\n", " ")
        # a real pointer over the label's text (each text line is tried; the label passes if any lights its part)
        pts = []
        for t in lab.query_selector_all("text"):
            bb = t.bounding_box()
            if bb and bb["width"] > 0:
                pts.append((bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2))
        if not pts:
            bb = lab.bounding_box()
            if bb:
                pts.append((bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2))
        lit = []
        for (x, y) in pts:
            pg.mouse.move(0, 0)
            pg.mouse.move(x, y)
            pg.wait_for_timeout(150)
            lit = el.evaluate(
                "(s) => [...s.querySelectorAll('.lit[data-figpart]')].map(e => e.getAttribute('data-figpart'))")
            if any(v == part for v in lit):
                break
        others = sorted({x for x in lit if x != part})
        n = sum(1 for x in lit if x == part)
        status = "OK " if n >= 1 and not others else "BAD"
        bad += status == "BAD"
        print(f"{status} {text:<22} {part:<40} lit={n} others={others}")
        pg.mouse.move(0, 0)
    b.close()
sys.exit(1 if bad else 0)
