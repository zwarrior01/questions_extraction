"""The solution page in a real browser (read-only), against a static server:

    python3 -m http.server 8020 --bind 127.0.0.1 --directory frontend
    .venv/bin/python experiments/solution_player/tests/browser_check.py [http://127.0.0.1:8020] [--shots <dir>]

Checks, for every built spec, at phone (390x844) and desktop (1280x800), light and dark:
  - no console errors, no KaTeX error spans, no horizontal scroll at phone width
  - the working is hidden behind the gate; steps not yet reached hide their formulas
  - 'Next' walks every block in order, and inside a step reveals one piece per tap; the figure shows exactly the
    layers the build chose for that point; the newest piece lights what it names in the figure; scrolling back up
    folds the pieces away again
  - links: tapping a symbol lights its part of the figure and the line under it explains it; tapping a part of
    the figure lights the symbol in the step; tapping a Given entry lights the figure
  - think first: a wrong pick is struck through and the build's right option is marked
  - the answer line shows the keyed option; the picked option's slip comes first
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8020")
SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "frontend", "solution")
fails = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


def shot(page, name):
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
        page.screenshot(path=os.path.join(SHOTS, name + ".png"))


ACTIVE = "[...document.querySelectorAll('.blk')].findIndex(c => c.classList.contains('active'))"
LAYERS = "[...document.querySelectorAll('#fig .lay.on')].map(g => g.dataset.layer)"
FIGQ = "q => !!document.querySelector(`#fig .lay.on .part[data-q='${q}']`)"
LIT = "q => !!document.querySelector(`#fig .part.hl[data-q='${q}']`)"


def run(p, qid, size, theme):
    spec = json.load(open(os.path.join(PAGE, "data", qid + ".json")))
    C, Q = spec["computed"], spec["computed"]["quantities"]
    print(f"{qid} {size[0]}x{size[1]} {theme}")
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": size[0], "height": size[1]})
    errors = []
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    missing = []   # 404s: only the API may be missing here (a static server); the page then reads data/<id>.json
    page.on("response", lambda r: missing.append(r.url) if r.status == 404 else None)
    picked = next(i for i in range(1, 9) if i != spec["question"]["answer"])
    page.goto(f"{BASE}/solution/index.html?q={qid}&theme={theme}&picked={picked}")
    page.wait_for_selector(".blk", state="attached")
    page.wait_for_function("window.katex !== undefined")
    check(page.is_hidden("#work"), "working hidden behind the gate")
    shot(page, f"{qid}_{size[0]}_{theme}_0_gate")
    page.wait_for_timeout(1200)
    ring = page.inner_text(".ring b")
    check(ring.isdigit() and int(ring) < (spec.get("gate") or {}).get("seconds", 8), f"gate counts down ({ring})")
    page.click(".g-btn")
    page.wait_for_timeout(500)
    check(page.is_visible("#work"), "skip opens the working")
    check(page.locator(".katex-error").count() == 0, "no KaTeX errors")
    hidden = page.evaluate("[...document.querySelectorAll('.step .pc, .step .why')].every(u => !u.classList.contains('in'))")
    check(hidden, "steps not yet reached show none of their pieces")
    names = set(page.evaluate("[...document.querySelectorAll('.flow [data-q]')].map(n => n.dataset.q)"))
    check(names and names <= set(Q), f"{len(names)} linked quantities, all known")

    kinds = page.evaluate("[...document.querySelectorAll('.blk')].map(b => b.dataset.fig + ':' + (b.dataset.step ?? ''))")
    want_layers = []
    for k in kinds:
        f, s = k.split(":")
        want_layers.append(set(C["layers"]["given"] if f == "given" else C["layers"]["steps"][int(s)] if f == "step" else C["layers"]["final"]))
    seen, unlit, jumps, full = [], [], [], {}
    for i in range(400):
        if i:
            if page.is_hidden(".next"):
                break
            page.click(".next")
        page.wait_for_timeout(650)
        act = page.evaluate(ACTIVE)
        seen.append(act)
        if act < 0:
            continue
        f, s_ = kinds[act].split(":")
        if f == "step":
            n = page.evaluate(f"+document.querySelectorAll('.blk')[{act}].dataset.shown")
            total = page.evaluate(f"document.querySelectorAll('.blk')[{act}]._units.length")
            prev = full.get(act, 0)
            if n - prev > 1:
                jumps.append((int(s_) + 1, prev, n))
            full[act] = max(prev, n)
            lit = [c["q"] for ln in C["steps"][int(s_)]["lines"] for c in ln["chunks"] if c["q"]]
            shown_q = page.evaluate(f"[...document.querySelectorAll('.blk')[{act}].querySelectorAll('.pc.in')].map(p => p.dataset.qs).filter(Boolean)")
            if shown_q and any(page.evaluate(FIGQ, q) for q in shown_q[-1].split()) and not page.evaluate("document.querySelectorAll('#fig .part.hl').length"):
                unlit.append(int(s_) + 1)
            if n in (1, total):
                shot(page, f"{qid}_{size[0]}_{theme}_step{int(s_) + 1}_{n}of{total}")
        else:
            shot(page, f"{qid}_{size[0]}_{theme}_{f}_{act}")
        if spec.get("figure"):
            layers = set(page.evaluate(LAYERS))
            want = set(want_layers[act])
            if f == "step" and int(s_) == C["reveal_step"] and n < total:
                want -= set(C["layers"]["answer"])     # answer labels wait for the revealing step's last piece
            if layers != want:
                check(False, f"block {act} ({kinds[act]}): figure {sorted(layers)} != {sorted(want)}")
    check(seen == sorted(seen) and set(seen) - {-1} == set(range(len(kinds))), f"Next walks every block in order ({len(seen)} taps)")
    steps_idx = [k for k, x in enumerate(kinds) if x.startswith("step")]
    totals = page.evaluate("[...document.querySelectorAll('.step')].map(b => b._units.length)")
    check(all(full.get(k, 0) == t for k, t in zip(steps_idx, totals)), f"Next reveals every piece of every step {[full.get(k, 0) for k in steps_idx]} of {totals}")
    check(not jumps, f"Next reveals one piece at a time {jumps or ''}")
    check(not unlit, f"the newest piece lights what it names in the figure {unlit or ''}")
    mvs = [c["move"] for st in C["steps"] for ln in st["lines"] for c in ln["chunks"] if c.get("move")]
    if mvs:
        on = page.evaluate("document.querySelectorAll('.step .ann.on').length")
        struck = page.evaluate("document.querySelectorAll('.step .pc.cx .v1 .katex svg').length")
        n_cancel = sum(m["kind"] == "cancel" for m in mvs)
        check(on == len(mvs), f"every move's note is shown by the end ({on}/{len(mvs)})")
        check(n_cancel == 0 or struck >= n_cancel, f"each cancel strikes through the piece before it ({struck} strike lines, {n_cancel} cancels)")
        drops = page.evaluate("document.querySelectorAll('.step .pc.in .subq').length")
        check(drops >= sum(m["kind"] == "substitute" for m in mvs), f"each substitution marks the value it drops in ({drops})")
    done = page.evaluate("[...document.querySelectorAll('.step .pc:not(.in), .step .why:not(.in), .step .mv:not(.in)')].length")
    check(done == 0, f"every piece written by the end ({done} left)")
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    check(overflow <= 0, f"no horizontal scroll (overflow {overflow}px)")
    key = spec["question"]["options"][spec["question"]["answer"] - 1]["tex"]
    check(f"option ({spec['question']['answer']})" in page.inner_text("#answer .ans"), "answer line names the keyed option")
    check(key.replace(":", "") in page.inner_text("#answer .ans").replace(":", "").replace(" ", "").replace("\n", ""), "answer line shows the keyed value")
    mine = page.locator("#answer .whys li").first
    check("mine" in (mine.get_attribute("class") or "") and f"({picked})" in mine.inner_text(), "the picked option's slip comes first")
    if spec.get("think"):
        check(page.is_visible(".think .reveal"), "think-first revealed after scrolling past it")
        check(page.locator(".think .pick.right").get_attribute("data-i") == str(C["think_right"]), "think-first marks the build's right option")

    # links, on the step that names the most quantities the figure can show
    best = max(range(len(C["steps"])), key=lambda i: len({q for ln in C["steps"][i]["lines"] for c in ln["chunks"] for q in c["q"]}))
    # scroll so the step is fully revealed but still the active one
    for _ in range(2):   # twice: the reading line moves once the figure is stuck to the top
        page.evaluate(f"""(() => {{ const b = document.querySelector('#s{best + 1}');
            const p = (b._units.length - 1) * QXSolution.STEP_PX + 10;
            scrollBy(0, b.getBoundingClientRect().top - (QXSolution.readingLine() - p)); }})()""")
        page.wait_for_timeout(300)
    page.wait_for_timeout(900)
    syms = page.evaluate(f"[...document.querySelectorAll('#s{best + 1} .pc [data-q]')].map(n => n.dataset.q)")
    vis = [q for q in dict.fromkeys(syms) if page.evaluate(FIGQ, q)]
    if vis:
        t = vis[0]
        # a real tap: what is under the centre of the symbol must be the symbol (KaTeX's layout boxes must not catch it)
        hit = page.evaluate(f"""(() => {{ const el = document.querySelector("#s{best + 1} .pc [data-q='{t}']");
            const r = el.getBoundingClientRect(); const x = r.left + r.width / 2, y = r.top + r.height / 2;
            const h = document.elementFromPoint(x, y); return [h && h.closest('[data-q]') ? h.closest('[data-q]').dataset.q : null, x, y]; }})()""")
        check(hit[0] == t, f"a tap on {t} reaches it (hit {hit[0]})")
        page.mouse.click(hit[1], hit[2])
        page.wait_for_timeout(300)
        check(page.evaluate(LIT, t), f"tapping {t} in a formula lights it in the figure")
        check(Q[t]["label"] in page.inner_text("#tip"), f"the line under the figure explains {t}")
        shot(page, f"{qid}_{size[0]}_{theme}_tap_{t}")
        if len(vis) > 1:
            o = vis[1]
            box = page.locator(f"#fig .part[data-q='{o}']").first.bounding_box()
            page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
            page.wait_for_timeout(150)
            check(page.evaluate(f"[...document.querySelectorAll('#s{best + 1} [data-q=\"{o}\"]')].some(n => n.classList.contains('hl'))"),
                  f"tapping the figure's {o} lights {o} in the step")
    else:
        check(False, f"no linked symbol in step {best + 1} has a visible figure part")
    page.evaluate("scrollTo(0, document.querySelector('.rail').getBoundingClientRect().top + scrollY - innerHeight)")
    page.wait_for_timeout(600)
    back = page.evaluate("[...document.querySelectorAll('.step')].map(b => +b.dataset.shown)")
    check(all(v == 0 for v in back), f"scrolling back above the steps folds them away again {back}")
    check(page.evaluate("document.querySelectorAll('.step .pc.cx, .step .ann.on').length") == 0, "and undoes the moves (no strike-through, no notes)")
    page.evaluate("document.querySelector('.given').scrollIntoView({block:'center'})")
    page.wait_for_timeout(700)
    gv = page.locator(".gv[data-qs]").first
    gq = gv.get_attribute("data-qs").split()[0]
    gv.click(position={"x": 3, "y": 6})
    page.wait_for_timeout(250)
    check(page.evaluate(LIT, gq), f"tapping Given {gq} lights the figure")
    other = [u for u in missing if "/api/solutions/" not in u and "favicon" not in u]
    check(not other, f"nothing else is missing {other[:2]}")
    check(not [e for e in errors if "favicon" not in e and "status of 404" not in e], f"no console errors {errors[:2]}")
    b.close()


with sync_playwright() as p:
    ids = json.load(open(os.path.join(PAGE, "data", "index.json")))["questions"]
    # numericals only (3.0); theory solutions (3.2) have tests/browser_check_tools.py
    ids = [i for i in ids if json.load(open(os.path.join(PAGE, "data", i + ".json")))["schema_version"] == "3.0"]
    for qid in ids:
        for size in ((390, 844), (1280, 800)):
            for theme in ("light", "dark"):
                run(p, qid, size, theme)
    # think first, tapped: a wrong pick is struck through
    b = p.chromium.launch()
    page = b.new_page(viewport={"width": 390, "height": 844})
    page.goto(f"{BASE}/solution/index.html?q={ids[0]}&gate=0")
    page.wait_for_selector(".think .pick")
    spec = json.load(open(os.path.join(PAGE, "data", ids[0] + ".json")))
    if spec.get("think"):
        wrong = next(i for i in range(3) if i != spec["computed"]["think_right"])
        page.locator(f".think .pick[data-i='{wrong}']").click()
        check("wrong" in page.locator(f".think .pick[data-i='{wrong}']").get_attribute("class"), "a wrong think-first pick is struck through")
    if SHOTS:
        pg = b.new_page(viewport={"width": 1100, "height": 900})
        pg.goto(f"{BASE}/solution/figlab.html")
        pg.wait_for_timeout(1500)
        pg.screenshot(path=os.path.join(SHOTS, "figlab.png"), full_page=True)
    b.close()

print("PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
