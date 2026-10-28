"""The question-figure page (frontend/solution/figure.html) and the question's figure on the solution page: always white, drawn,
no sideways scroll, the embed shows the figure only, a question without one falls back to its picture.

    python3 -m http.server 8027 --directory frontend &
    .venv/bin/python experiments/solution_player/tests/browser_check_figure.py http://127.0.0.1:8027
"""
import sys
import json
import urllib.parse

from playwright.sync_api import sync_playwright
B = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else "http://127.0.0.1:8027"
spec = urllib.parse.quote(json.dumps({"fig": "anatomy", "params": {"base": "agaricus", "labels": ["pileus", "gills"], "label_mode": "numbers"}}))
fails = []
def ok(c, m):
    print(("  ok   " if c else "  FAIL ") + m)
    if not c: fails.append(m)
with sync_playwright() as p:
    b = p.chromium.launch()
    for scheme in ("light", "dark"):
        pg = b.new_page(viewport={"width": 400, "height": 800}, color_scheme=scheme)
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        for url, what in [(f"/solution/figure.html?q=TEST_Q011", "question page"), (f"/solution/figure.html?spec={spec}&embed=1", "embed spec"),
                          ("/solution/figure.html?q=TEST_Q003", "picture fallback"), ("/solution/figure.html?q=NOPE_Q999", "missing")]:
            pg.goto(B + url); pg.wait_for_selector("body[data-ready='1']", timeout=20000)
            bg = pg.evaluate("getComputedStyle(document.body).backgroundColor")
            ok(bg == "rgb(255, 255, 255)", f"{scheme} {what}: white page ({bg})")
            if what in ("question page", "embed spec"):
                card = pg.evaluate("getComputedStyle(document.querySelector('.qxf')).backgroundColor")
                paper = pg.evaluate("getComputedStyle(document.querySelector('.qxf')).getPropertyValue('--paper').trim()")
                ok(card == "rgb(255, 255, 255)" and paper.upper() == "#FFFFFF", f"{scheme} {what}: white figure card, white paper")
                ok(pg.query_selector(".qxf svg") is not None and not pg.query_selector(".fig-missing"), f"{scheme} {what}: figure drawn")
                w = pg.evaluate("document.documentElement.scrollWidth")
                ok(w <= 400, f"{scheme} {what}: no sideways scroll ({w})")
            if what == "question page":
                ok(pg.locator(".opts li").count() == 4 and "Agaricus" in pg.inner_text(".q"), f"{scheme} question text and 4 options")
            if what == "embed spec":
                ok(pg.query_selector(".q") is None and pg.query_selector(".opts") is None, f"{scheme} embed: figure only")
            if what == "picture fallback":
                ok(pg.query_selector("#fig img.pic") is not None, f"{scheme} no figure: the picture is shown")
            if what == "missing":
                ok("No such question" in pg.inner_text("#app"), f"{scheme} unknown id: says so")
        ok(not errs, f"{scheme}: no page errors {errs[:1]}")
        # the solution page draws the question's figure on the same white card
        pg.goto(B + f"/solution/?q=TEST_Q011&theme={scheme}"); pg.wait_for_selector(".qfig svg", timeout=20000)
        card = pg.evaluate("getComputedStyle(document.querySelector('.qfig')).backgroundColor")
        ok(card == "rgb(255, 255, 255)", f"{scheme} solution page: question figure on white ({card})")
        pg.close()
    b.close()
print("PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
