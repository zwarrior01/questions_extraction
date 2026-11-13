"""Headless QA for a built wordless player (python -m wsp.qa <build_dir> [problem ids]).

For every problem: (1) autoplay with every animation (timers stand in for animation frames; headless Chrome does not
advance them in virtual time) must reach the last step; (2) the final screen at laptop width and (3) at a true phone
width (390 px, iframe harness) must have no touching figure labels, no label outside the figure, no line wider than
the board, no page scrolling sideways, and every shown figure slot must carry its label.
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

CHROME = os.environ.get("CHROME", os.path.expanduser("~/.cache/ms-playwright/chromium-1134/chrome-linux/chrome"))
if not os.path.exists(CHROME):            # another machine: the Chromium that Playwright installed
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as _p:
            CHROME = _p.chromium.executable_path
    except Exception:
        pass
EXTRA = os.environ.get("QA_EXTRA", "")      # e.g. "&nav=snap": test one navigation form of the player
FLAGS = ["--headless=new", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--hide-scrollbars"]


def _dump(url, w=1280, h=900, budget=8000):
    r = subprocess.run([CHROME, *FLAGS, f"--window-size={w},{h}", f"--virtual-time-budget={budget}", "--dump-dom", url],
                       capture_output=True, text=True, timeout=240)
    m = re.search(r'<pre id="qa">([^<]*)', r.stdout)
    if not m:
        return None
    raw = m.group(1).replace("&quot;", '"').replace("&amp;", "&")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw                  # e.g. "NO-QA": the page did not report in time


def shot(build, query, path, w=1280, h=900, budget=8000, phone=False):
    page = "phone.html" if phone else "test.html"
    subprocess.run([CHROME, *FLAGS, f"--window-size={w},{h}", f"--virtual-time-budget={budget}", f"--screenshot={path}",
                    f"file://{os.path.abspath(build)}/{page}?{query}"], capture_output=True, timeout=240)


def check_problem(build, pid, n_steps):
    base = f"file://{os.path.abspath(build)}"
    out = {"id": pid}
    a = _dump(f"{base}/test.html?p={pid}&auto=4{EXTRA}", budget=6000 + 2500 * n_steps)
    out["autoplay"] = a
    last = n_steps - 1
    out["desktop"] = _dump(f"{base}/test.html?p={pid}&step={last}&check=1{EXTRA}")
    out["phone"] = _dump(f"{base}/phone.html?p={pid}&step={last}&check=1{EXTRA}", w=600, h=860, budget=14000)
    probs = []
    if not a or a.get("done") != n_steps:
        probs.append(f"autoplay stopped at {a and a.get('done')} of {n_steps}")
    else:
        probs += ["autoplay: " + x for x in a.get("problems", [])]
    for k in ("desktop", "phone"):
        v = out[k]
        if v is None:
            probs.append(f"{k}: no QA result (the page did not load or crashed)")
        elif isinstance(v, list):
            probs += [f"{k}: {x}" for x in v]
        elif isinstance(v, str):
            probs.append(f"{k}: {v}")
    out["problems"] = probs
    return out


def run(build, ids=None, workers=2):
    txt = open(os.path.join(build, "problems.js")).read()
    specs = json.loads(txt[txt.index("["): txt.rindex("]") + 1])
    todo = [(s["id"], len(s["steps"])) for s in specs if not ids or s["id"] in ids]
    with ThreadPoolExecutor(workers) as ex:
        res = list(ex.map(lambda t: check_problem(build, *t), todo))
    return res


if __name__ == "__main__":
    res = run(sys.argv[1], sys.argv[2:] or None)
    bad = 0
    for r in res:
        print(("OK  " if not r["problems"] else "QA  ") + r["id"], "; ".join(r["problems"])[:600])
        bad += bool(r["problems"])
    print(f"{len(res) - bad} of {len(res)} clean")
