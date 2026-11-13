"""Build the step-navigation comparison: the same 25 Sonnet solutions in four forms of moving through the steps.

  ~/manim-test/wordless/.venv/bin/python pilot/make_compare.py <out_dir>   -> <out_dir>/compare (publish this folder)

  tap.html     tap / swipe sideways, one fixed screen
  snap.html    swipe up, one step per snap point, one fixed screen
  scroll.html  reveal on scroll, a normal page whose layout never changes
  buttons.html the first player (play / back / next buttons), for reference
  index.html   the comparison page (landing.html beside this script)
  test.html, phone.html: headless QA pages (?nav=tap|snap|scroll)
"""
import json
import os
import shutil
import sys

W = os.path.expanduser("~/manim-test/wordless")
sys.path.insert(0, W)
from wsp.cli import build          # noqa: E402

S = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
IDS = [q["id"] for q in json.load(open(os.path.join(W, "pilot", "questions.json")))]
NAVS = {"flow": "Scroll Solutions", "tap": "Tap to continue", "snap": "Swipe pages", "scroll": "Reveal on scroll"}
# pages published beside index.html get no document skeleton, and KaTeX refuses to run in quirks mode
HEAD = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
        '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}</style>')


def page(html):
    """a player page as a whole document: everything up to the first </style> is head, the rest is body"""
    i = html.index("</style>") + len("</style>")
    return HEAD + html[:i] + "</head><body>" + html[i:] + "</body></html>"


def main():
    out = os.path.join(S, "compare")
    if os.path.exists(out):
        shutil.rmtree(out)
    specs, reports = build(out, [os.path.join(W, "pilot", "runs", "sonnet", i + ".json") for i in IDS])
    bad = [r["id"] for r in reports if not r["ok"]]
    assert not bad and len(specs) == len(IDS), bad
    player = open(os.path.join(out, "index.html")).read()
    assert player.startswith("<title>Wordless Solutions</title>")
    boot = '<script src="engine.js"></script>'
    for nav, name in NAVS.items():
        html = player.replace("<title>Wordless Solutions</title>", f"<title>{name}</title>", 1)
        html = html.replace(boot, f'<script>window.NAV = "{nav}"; window.HOME = "index.html";</script>\n' + boot, 1)
        open(os.path.join(out, nav + ".html"), "w").write(page(html))
    # the first player, unchanged, for reference (its own engine and page; same solutions and figures)
    shutil.copy2(os.path.join(W, "engine.js.bak_buttons"), os.path.join(out, "engine_buttons.js"))
    old = open(os.path.join(W, "index.html.bak_buttons")).read()
    old = old.replace("<title>Wordless Solutions</title>", "<title>Buttons</title>", 1)
    old = old.replace('<script src="engine.js"></script>', '<script src="engine_buttons.js"></script>', 1)
    old = old.replace('<div id="app"></div>', '<a class="b home" href="index.html" aria-label="all versions" '
                      'style="display:inline-flex;align-items:center;justify-content:center;text-decoration:none;margin-top:12px">⌂</a>'
                      '<div id="app"></div>', 1)
    open(os.path.join(out, "buttons.html"), "w").write(page(old))
    # a question straight from the database (pilot/db_sample/make_row.py), played from its stored row
    db = os.path.join(W, "pilot", "db_sample", "out", "player", "problems.js")
    if os.path.exists(db):
        shutil.copy2(db, os.path.join(out, "problems_db.js"))
        html = player.replace("<title>Wordless Solutions</title>", "<title>From the database</title>", 1)
        html = html.replace('<script src="problems.js"></script>', '<script src="problems_db.js"></script>', 1)
        html = html.replace(boot, '<script>window.NAV = "flow"; window.HOME = "index.html";</script>\n' + boot, 1)
        open(os.path.join(out, "db.html"), "w").write(page(html))
    shutil.copy2(os.path.join(W, "pilot", "landing.html"), os.path.join(out, "index.html"))
    print("compare:", out)


if __name__ == "__main__":
    main()
