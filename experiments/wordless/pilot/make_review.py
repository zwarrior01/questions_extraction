"""Assemble the pilot review artifact: Sonnet's 25 plans on the main page, Haiku's 25 on haiku.html.

  ~/manim-test/wordless/.venv/bin/python pilot/make_review.py <out_dir>   -> <out_dir>/wsp_review (publish this folder)
"""
import json
import os
import shutil
import sys

W = os.path.expanduser("~/manim-test/wordless")
sys.path.insert(0, W)
from wsp.cli import build          # noqa: E402
import build as B                  # noqa: E402

S = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.getcwd()
IDS = [q["id"] for q in json.load(open(os.path.join(W, "pilot", "questions.json")))]
TITLE = "<title>Wordless Numericals Pilot</title>"
STYLE = """<style>
.models { max-width: 1280px; margin: 12px auto 0; display: flex; flex-wrap: wrap; align-items: center; gap: 6px; font-size: .9rem; color: var(--muted); }
.models span { margin-right: 4px; }
.models a { padding: 4px 12px; border: 1px solid var(--line); border-radius: 999px; color: var(--muted); text-decoration: none; }
.models a[aria-current] { background: var(--panel2); color: var(--ink); border-color: var(--muted); }
.models a:focus-visible { outline: 2px solid #ffd166; outline-offset: 2px; }
</style>
"""


def nav(current):
    a = lambda name, href: f'<a href="{href}"' + (' aria-current="page"' if name == current else "") + f">{name}</a>"
    return ('<nav class="models" aria-label="Which model wrote the plans"><span>Plans written by</span>'
            + a("Sonnet", "./") + a("Haiku", "haiku.html") + "</nav>\n")


def make(model, out):
    if os.path.exists(out):
        shutil.rmtree(out)
    specs, reports = build(out, [os.path.join(W, "pilot", "runs", model, i + ".json") for i in IDS])
    bad = [r["id"] for r in reports if not r["ok"]]
    assert not bad and len(specs) == len(IDS), bad
    p = os.path.join(out, "index.html")
    html = open(p).read()
    assert html.startswith("<title>Wordless Solutions</title>")
    html = html.replace("<title>Wordless Solutions</title>", TITLE, 1)
    html = html.replace('<div id="app"></div>', nav(model.capitalize()) + '<div id="app"></div>', 1)
    html = html.replace("<style>", STYLE + "<style>", 1)
    open(p, "w").write(html)
    B.vendor(out)                  # test pages again, from the page as published
    return html


if __name__ == "__main__":
    main = os.path.join(S, "wsp_review")
    side = os.path.join(S, "wsp_review_haiku")
    make("sonnet", main)
    h = make("haiku", side)
    shutil.copy2(os.path.join(side, "problems.js"), os.path.join(main, "problems_haiku.js"))
    h = h.replace('<script src="problems.js"></script>', '<script src="problems_haiku.js"></script>', 1)
    head = ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}</style>')
    h = h.replace('<nav class="models"', '</head><body><nav class="models"', 1)
    open(os.path.join(main, "haiku.html"), "w").write(head + h + "</body></html>")
    print("review:", main)
