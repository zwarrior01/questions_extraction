"""Draw every item's figure with the app's own figure page (frontend/solution/figure.html?spec=...), on white, as
PNGs, plus one contact sheet per chapter for a quick look.  Run with a Python that has playwright:

  ~/manim-test/.venv-shot/bin/python tools/render_figs.py <slug> [levels...]   -> chapters/<slug>/figs/<variant>.png
"""
import functools
import glob
import http.server
import json
import os
import sys
import threading
import urllib.parse

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(HERE))


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    from playwright.sync_api import sync_playwright
    slug = sys.argv[1]
    only = set(sys.argv[2:])
    d = os.path.join(HERE, "chapters", slug)
    os.makedirs(os.path.join(d, "figs"), exist_ok=True)
    jobs = []
    for f in sorted(glob.glob(os.path.join(d, "items", "*.json"))):
        lv = json.load(open(f))
        if only and lv["level"] not in only:
            continue
        for r in lv["items"]:
            it = r.get("item") or {}
            if isinstance(it.get("figure"), dict):
                jobs.append((r["variant"], {k: it["figure"][k] for k in ("fig", "params") if k in it["figure"]}))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=os.path.join(REPO, "frontend")))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 640, "height": 900}, device_scale_factor=2, color_scheme="light")
        for v, spec in jobs:
            url = f"http://127.0.0.1:{srv.server_port}/solution/figure.html?embed=1&spec={urllib.parse.quote(json.dumps(spec, ensure_ascii=False))}"
            page.goto(url)
            try:
                page.wait_for_selector("body[data-ready='1']", timeout=30000)
                el = page.query_selector(".qxf")
                if el and page.query_selector(".qxf svg"):
                    el.screenshot(path=os.path.join(d, "figs", v + ".png"))
                    print(v, "ok")
                else:
                    print(v, "DID NOT DRAW:", page.inner_text("#app")[:200])
            except Exception as e:
                print(v, "ERROR", e)
        b.close()
    srv.shutdown()


if __name__ == "__main__":
    main()
