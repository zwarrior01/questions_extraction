"""The solution player in a real browser (read-only), against a static server:

    python3 -m http.server 8020 --bind 127.0.0.1 --directory experiments/solution_player
    .venv/bin/python experiments/solution_player/tests/browser_check.py [http://127.0.0.1:8020] [--shots <dir>]

Checks, for every built spec, at phone (390x844) and desktop (1280x800), light and dark:
  - no console errors, no KaTeX error spans, no horizontal scroll at phone width
  - the working is hidden behind the gate and nothing shows the answer option as keyed before it
  - stepping with 'Next step' activates every beat in order, and the figure shows exactly the layers of the
    beat's named state (the spec's states, not a hand list)
  - every narration file the spec references loads, and Listen starts playback after a tap
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8020")
SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
fails = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


def shot(page, name):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        page.screenshot(path=os.path.join(SHOTS, name + ".png"))


def state_at(spec, work, i):
    for k in range(i, -1, -1):
        st = (work[k].get("fig") or {}).get("state")
        if st:
            return set(spec["figure"]["states"][st])
    return {"base"}


def run(p, qid, size, theme):
    spec = json.load(open(os.path.join(ROOT, "player", "data", qid + ".json")))
    gi = next(i for i, b in enumerate(spec["beats"]) if b["kind"] == "gate")
    work = spec["beats"][gi + 1:]
    tag = f"{qid} {size[0]}x{size[1]} {theme}"
    print(tag)
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    page = b.new_page(viewport={"width": size[0], "height": size[1]})
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(f"{BASE}/player/index.html?q={qid}&theme={theme}&picked=2")
    page.wait_for_selector(".beat", state="attached")
    page.wait_for_function("window.katex !== undefined")
    check(page.is_hidden("#work"), "working hidden behind the gate")
    check(page.locator(".q-wrap .opts li.key").count() == 0, "question card does not mark the answer")
    shot(page, f"{qid}_{size[0]}_{theme}_0_gate")
    page.wait_for_timeout(1200)
    ring = page.inner_text(".ring b")
    check(ring.isdigit() and int(ring) < spec["gate"]["seconds"], f"gate counts down ({ring})")
    page.click(".g-skip")
    page.wait_for_timeout(700)
    check(page.is_visible("#work"), "skip opens the working")
    check(page.locator(".katex-error").count() == 0, "no KaTeX errors")
    seen = []
    for i in range(len(work) + 3):
        if i:
            if page.is_hidden(".next"):
                break
            page.click(".next")
        page.wait_for_timeout(1300)
        act = page.evaluate("[...document.querySelectorAll('.beat')].findIndex(c => c.classList.contains('active'))")
        layers = set(page.evaluate("[...document.querySelectorAll('#fig .lay.on')].map(g => g.dataset.layer)"))
        want = state_at(spec, work, act) if act >= 0 else {"base"}
        seen.append(act)
        if spec.get("figure") and act >= 0:
            if layers != want:
                check(False, f"beat {work[act]['id']}: figure layers {sorted(layers)} != state {sorted(want)}")
        if act >= 0 and work[act]["id"] in ("given_r", "step1", "step5", "check", "answer", "trap"):
            shot(page, f"{qid}_{size[0]}_{theme}_{act:02d}_{work[act]['id']}")
    check(seen == sorted(seen) and set(seen) == set(range(len(work))), f"skip, then Next, walks every beat in order ({len(set(seen))}/{len(work)}): {seen}")
    tex_unwritten = page.evaluate("[...document.querySelectorAll('.beat .tex')].filter(t => !t.classList.contains('written')).length")
    check(tex_unwritten == 0, "every formula was written in")
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    check(overflow <= 0, f"no horizontal scroll (overflow {overflow}px)")
    # predict reveal shown once scrolled past; answer card keys the right option and lists the picked one first
    check(page.is_visible("#b-predict .reveal"), "prediction revealed after scrolling past it")
    key = page.inner_text("#b-answer .opts li.key")
    check(f"({spec['question']['answer']})" in key, "answer card keys the correct option")
    mine = page.locator("#b-answer .why li.mine")
    check(mine.count() == 1 and "(2)" in mine.inner_text(), "picked option's slip is shown first")
    # scrolling back by hand re-applies the earlier beat's figure state
    if spec.get("figure"):
        gr = next(i for i, b in enumerate(work) if (b.get("fig") or {}).get("state"))
        for _ in range(60):
            act = page.evaluate("[...document.querySelectorAll('.beat')].findIndex(c => c.classList.contains('active'))")
            if act <= gr:
                break
            page.mouse.wheel(0, -160)
            page.wait_for_timeout(120)
        page.wait_for_timeout(700)
        act = page.evaluate("[...document.querySelectorAll('.beat')].findIndex(c => c.classList.contains('active'))")
        layers = set(page.evaluate("[...document.querySelectorAll('#fig .lay.on')].map(g => g.dataset.layer)"))
        check(act >= 0 and layers == state_at(spec, work, act), f"scrolling back to {work[act]['id']} restores its figure {sorted(layers)}")
    # audio: every file loads; Listen plays after a tap
    srcs = page.evaluate("[...document.querySelectorAll('.listen[data-src]')].map(b => b.dataset.src)")
    bad = [s for s in srcs if page.request.get(f"{BASE}/player/{s}").status != 200]
    check(not bad and len(srcs) > 0, f"{len(srcs)} narration files load")
    page.evaluate("document.querySelector('#b-step1').scrollIntoView({block:'center'})")
    page.click("#b-step1 > .listen")
    page.wait_for_timeout(800)
    check("playing" in (page.get_attribute("#b-step1 > .listen", "class") or ""), "Listen starts the step's clip")
    page.click("#b-step1 > .listen")
    check(not [e for e in errors if "favicon" not in e], f"no console errors {errors[:2]}")
    b.close()


with sync_playwright() as p:
    ids = json.load(open(os.path.join(ROOT, "player", "data", "index.json")))["questions"]
    for qid in ids:
        for size in ((390, 844), (1280, 800)):
            for theme in ("light", "dark"):
                run(p, qid, size, theme)
    if SHOTS:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1100, "height": 900})
        pg.goto(f"{BASE}/player/figlab.html")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(SHOTS, "figlab.png"), full_page=True)
        b.close()

print("PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
