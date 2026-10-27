"""The solution player in a real browser (read-only), against a static server:

    python3 -m http.server 8020 --bind 127.0.0.1 --directory experiments/solution_player
    .venv/bin/python experiments/solution_player/tests/browser_check.py [http://127.0.0.1:8020] [--shots <dir>]

Checks, for every built spec, at phone (390x844) and desktop (1280x800), light and dark:
  - no console errors, no KaTeX error spans, no horizontal scroll at phone width
  - the working is hidden behind the gate and nothing marks the answer option before it
  - stepping with 'Next step' activates every beat in order; the figure shows exactly the layers of the beat's
    named state; every piece of every formula is written in; while a beat is written, its quantities light up
  - links: every linked symbol names a quantity; tapping a symbol lights its figure part and fills the readout;
    tapping a part of the figure flashes its symbols in the active card; tapping a chip lights the figure
  - predict: a wrong pick is struck through and the right one (from the build) is marked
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


def write_ms(spec, b):
    ls = spec["computed"]["lines"].get(b["id"], [])
    return 400 + sum(650 * bool(ln.get("why")) + 850 * len(ln["chunks"]) + 200 for ln in ls)


ACTIVE = "[...document.querySelectorAll('.beat')].findIndex(c => c.classList.contains('active'))"
LAYERS = "[...document.querySelectorAll('#fig .lay.on')].map(g => g.dataset.layer)"


def run(p, qid, size, theme):
    spec = json.load(open(os.path.join(ROOT, "player", "data", qid + ".json")))
    gi = next(i for i, b in enumerate(spec["beats"]) if b["kind"] == "gate")
    work = spec["beats"][gi + 1:]
    Q = spec["computed"]["quantities"]
    print(f"{qid} {size[0]}x{size[1]} {theme}")
    b = p.chromium.launch()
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
    page.wait_for_timeout(500)
    check(page.is_visible("#work"), "skip opens the working")
    check(page.locator(".katex-error").count() == 0, "no KaTeX errors")
    names = set(page.evaluate("[...document.querySelectorAll('.beat [data-q]')].map(n => n.dataset.q)"))
    check(names and names <= set(Q), f"{len(names)} linked quantities in the working, all known: {sorted(names - set(Q)) or 'yes'}")
    check(page.locator(".chip[data-qs]").count() == len({d.get("value") for d in Q.values() if d["role"] == "given"}), "one chip per given value")

    seen, lit_missing = [], []
    for i in range(len(work) + 3):
        if i:
            if page.is_hidden(".next"):
                break
            page.click(".next")
        page.wait_for_timeout(300)
        act = page.evaluate(ACTIVE)
        seen.append(act)
        if act < 0:
            page.wait_for_timeout(900)
            continue
        bt = work[act]
        page.wait_for_timeout(write_ms(spec, bt))
        layers = set(page.evaluate(LAYERS))
        if spec.get("figure") and layers != state_at(spec, work, act):
            check(False, f"beat {bt['id']}: figure layers {sorted(layers)} != state {sorted(state_at(spec, work, act))}")
        unwritten = page.evaluate(f"document.querySelectorAll('.beat')[{act}].querySelectorAll('.chunk:not(.in)').length")
        if unwritten:
            check(False, f"beat {bt['id']}: {unwritten} piece(s) not written in")
        # after writing, whatever the beat last named is lit in the figure (if the figure can show it now)
        lines = spec["computed"]["lines"].get(bt["id"], [])
        last = [q for ln in lines for ch in ln["chunks"] for q in ch["q"]]
        if last:
            lit = page.evaluate("document.querySelectorAll('#fig .part.hl').length")
            visible = page.evaluate("qs => [...document.querySelectorAll('#fig .lay.on .part')].some(p => qs.includes(p.dataset.q))",
                                    [q for ch in [c for ln in lines for c in ln["chunks"] if c["q"]][-1:] for q in ch["q"]])
            if visible and not lit:
                lit_missing.append(bt["id"])
        if bt["id"] in ("given_r", "area", "stress", "ratio", "result", "answer", "predict"):
            shot(page, f"{qid}_{size[0]}_{theme}_{act:02d}_{bt['id']}")
    check(seen == sorted(seen) and set(seen) - {-1} == set(range(len(work))),
          f"skip, then Next, walks every beat in order ({len(set(seen) - {-1})}/{len(work)}): {seen}")
    check(not lit_missing, f"each written beat lights its quantities in the figure {lit_missing or ''}")
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    check(overflow <= 0, f"no horizontal scroll (overflow {overflow}px)")
    key = page.inner_text("#b-answer .opts li.key")
    check(f"({spec['question']['answer']})" in key, "answer card keys the correct option")
    mine = page.locator("#b-answer .whys li.mine")
    check(mine.count() == 1 and "(2)" in mine.inner_text(), "picked option's slip is shown first")
    pr = next((x for x in work if x["kind"] == "predict"), None)
    if pr:
        check(page.is_visible(f"#b-{pr['id']} .reveal"), "prediction revealed after scrolling past it")
        right = spec["computed"]["predict"][pr["id"]]
        check(page.locator(f"#b-{pr['id']} .pick.right").get_attribute("data-i") == str(right), "predict marks the right option from the build")

    # links, tried on the step that names the most quantities
    sbeat = max((x for x in work if x["kind"] == "step"), key=lambda x: len({q for ln in spec["computed"]["lines"].get(x["id"], []) for c in ln["chunks"] for q in c["q"]}))
    page.evaluate(f"document.querySelector('#b-{sbeat['id']}').scrollIntoView({{block:'center'}})")
    page.wait_for_timeout(900)
    page.click(f"#b-{sbeat['id']}")
    page.wait_for_timeout(300)
    syms = page.evaluate(f"[...document.querySelectorAll('#b-{sbeat['id']} .chunk [data-q]')].map(n => n.dataset.q)")
    target = next((q for q in syms if page.evaluate(f"!!document.querySelector('#fig .lay.on .part[data-q=\"{q}\"]')")), None)
    if target:
        page.locator(f"#b-{sbeat['id']} .chunk [data-q='{target}']").first.click()
        page.wait_for_timeout(350)
        check(page.evaluate(f"!!document.querySelector('#fig .part.hl[data-q=\"{target}\"]')"), f"tapping {target} in a formula lights its part of the figure")
        check(Q[target]["label"] in page.inner_text("#readout"), f"readout explains {target}: {page.inner_text('#readout')!r}")
        shot(page, f"{qid}_{size[0]}_{theme}_tap_{target}")
        other = next((q for q in syms if q != target and page.evaluate(f"!!document.querySelector('#fig .lay.on .part[data-q=\"{q}\"]')")), None)
        if other:
            box = page.locator(f"#fig .part[data-q='{other}']").first.bounding_box()
            page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            page.wait_for_timeout(150)
            hl = page.evaluate(f"[...document.querySelectorAll('#b-{sbeat['id']} [data-q=\"{other}\"]')].some(n => n.classList.contains('hl'))")
            check(hl, f"tapping the figure's {other} lights {other} in the formula")
    else:
        check(False, f"no linked symbol in {sbeat['id']} has a visible figure part")
    chip = page.locator(".chip[data-qs]").first
    cq = chip.get_attribute("data-qs").split()[0]
    chip.click(position={"x": 4, "y": 4})
    page.wait_for_timeout(250)
    check(page.evaluate(f"!!document.querySelector('#fig .part.hl[data-q=\"{cq}\"]')"), f"tapping the {cq} chip lights the figure")

    # scrolling back by hand re-applies the earlier beat's figure state
    if spec.get("figure"):
        gr = next(i for i, x in enumerate(work) if (x.get("fig") or {}).get("state") == "radii")
        for _ in range(80):
            if page.evaluate(ACTIVE) <= gr:
                break
            page.mouse.wheel(0, -160)
            page.wait_for_timeout(110)
        page.wait_for_timeout(700)
        act = page.evaluate(ACTIVE)
        layers = set(page.evaluate(LAYERS))
        check(act >= 0 and layers == state_at(spec, work, act), f"scrolling back to {work[act]['id']} restores its figure {sorted(layers)}")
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
