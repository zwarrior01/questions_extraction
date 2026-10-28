"""Theory solutions (schema 3.2, explanation tools) and the tool gallery in a real browser (read-only):

    python3 -m http.server 8027 --bind 127.0.0.1 --directory frontend
    .venv/bin/python experiments/solution_player/tests/browser_check_tools.py [http://127.0.0.1:8027] [--shots <dir>] [--only ID]

For every built 3.2 solution, at phone (390x844) and desktop (1280x800), light and dark:
  - no console errors or missing files, no KaTeX error spans, no horizontal scroll
  - the working is hidden behind the gate; no beat of any step shows before you reach it
  - 'Next' walks every block in order, and inside a step shows the next beat (never skipping one); at the end every
    beat is in, and the parts that go with a beat (pins, ring nodes, curves) show exactly when it does
  - the answer block shows the key (option, True/False, or the model answer) and puts the picked option first
  - scrolling back to the top folds every beat away; a flowchart box opens when tapped, and Expand all / Collapse all
    work; figures from the library draw (the question's own figure too)
The gallery (tools.html): a card for every tool in data/tools.json, each drawn without errors; Next shows one beat;
every example of every tool renders; no horizontal scroll.
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8027")
SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
ONLY = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "frontend", "solution")
fails = []

ACTIVE = "[...document.querySelectorAll('.blk')].findIndex(c => c.classList.contains('active'))"
BEATS_IN = "document.querySelectorAll('.flow .step .bt.in').length"
BEATS = "document.querySelectorAll('.flow .step .bt').length"
# every .bt2 shows exactly when its beat does
PARTNERS = """[...document.querySelectorAll('.tool')].every(t => [...t.querySelectorAll('.bt2')].every(x => {
    const p = t.querySelector(`.bt[data-g="${x.dataset.g}"]`); return !!p && p.classList.contains('in') === x.classList.contains('in'); }))"""


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


def page_for(b, size, errors, missing):
    ctx = b.new_context(viewport={"width": size[0], "height": size[1]}, reduced_motion="reduce")
    page = ctx.new_page()
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: missing.append(r.url) if r.status == 404 else None)
    return page


def run(p, qid, size, theme):
    spec = json.load(open(os.path.join(PAGE, "data", qid + ".json")))
    q = spec["question"]
    print(f"{qid} ({q['type']}) {size[0]}x{size[1]} {theme}")
    b = p.chromium.launch()
    errors, missing = [], []
    page = page_for(b, size, errors, missing)
    n_opts = len(q.get("options") or []) or (2 if q["type"] == "true_false" else 0)
    key = (1 if q["answer"] else 2) if q["type"] == "true_false" else q["answer"]
    picked = next((i for i in range(1, n_opts + 1) if i != key), 0)
    page.goto(f"{BASE}/solution/index.html?q={qid}&theme={theme}&picked={picked}")
    page.wait_for_selector(".blk", state="attached")
    page.wait_for_function("window.katex !== undefined")
    check(page.is_hidden("#work"), "working hidden behind the gate")
    if SHOTS:
        page.screenshot(path=os.path.join(SHOTS, f"{qid}_{size[0]}_{theme}_0.png"))
    page.click(".g-btn")
    page.wait_for_timeout(300)
    check(page.is_visible("#work"), "skip opens the working")
    check(page.locator(".katex-error").count() == 0, "no KaTeX errors")
    check(page.locator(".tool-missing").count() == 0, "every tool has a renderer")
    total = page.evaluate(BEATS)
    check(total > 0, f"{total} beats in the steps")
    page.evaluate("scrollTo(0, 0)")
    page.wait_for_timeout(200)
    check(page.evaluate(BEATS_IN) == 0, "no beat shows before its step is reached")

    kinds = page.evaluate("[...document.querySelectorAll('.blk')].map(b => b.dataset.fig)")
    seen, prev_in, prev_act, skipped, shot_k, bad_light = [], 0, -1, [], 0, []
    page.click(".g-btn")   # 'Show': to the first block
    page.wait_for_timeout(250)
    for tap in range(total + len(kinds) + 10):
        act = page.evaluate(ACTIVE)
        now = page.evaluate(BEATS_IN)
        if act == prev_act and now - prev_in > 1:
            skipped.append((act, prev_in, now))
        if spec.get("figure") and kinds[act] == "step":
            want = page.evaluate("""() => { const b = document.querySelectorAll('.blk')[%s]; const u = [...b.querySelectorAll('.bt.in')].pop();
                return u ? [...new Set([...u.querySelectorAll('.fl')].map(w => w.dataset.part))].sort() : []; }""" % act)
            got = page.evaluate("[...new Set([...document.querySelectorAll('.stage svg [data-figpart].lit')].map(n => n.dataset.figpart.split(':').pop()))].sort()")
            if want and not set(want) <= set(got):
                bad_light.append((tap, want, got))
        if not page.evaluate(PARTNERS):
            check(False, f"tap {tap}: a picture part shows without its beat")
        seen.append(act)
        prev_in, prev_act = now, act
        if SHOTS and size[0] == 390 and theme == "light" and kinds[act] == "step" and shot_k < 12:
            page.screenshot(path=os.path.join(SHOTS, f"{qid}_390_walk_{shot_k:02d}.png"))
            shot_k += 1
        if page.is_hidden(".next"):
            break
        page.click(".next")
        page.wait_for_timeout(260)
    check(not skipped, f"Next shows beats one at a time {skipped or ''}")
    if spec.get("figure"):
        check(not bad_light, f"each line lights the figure parts it names {bad_light[:2]}")
    order = [s for i, s in enumerate(seen) if not i or s != seen[i - 1]]
    check(order == sorted(order) and set(order) >= set(range(1, len(kinds))), f"Next walks every block in order ({len(seen)} taps)")
    check(page.evaluate(BEATS_IN) == total, f"every beat is in at the end ({page.evaluate(BEATS_IN)}/{total})")
    check(page.evaluate(PARTNERS), "picture parts match their beats at the end")

    ans = page.inner_text("#answer")
    if "option" in spec["answer"]:
        check(f"option ({key})" in ans, f"answer block names option ({key})")
        rows = page.locator("#answer .whys li")
        if rows.count() and picked and q["options"][picked - 1].get("why_wrong"):
            check(f"({picked})" in rows.first.inner_text(), "the picked option's reason comes first")
    elif q["type"] == "true_false":
        check(ans.split("\n")[1].strip().startswith(spec["answer"]["value"]), f"answer block says {spec['answer']['value']}")
    elif "model" in spec["answer"]:
        check(page.locator("#answer .model li").count() == len(spec["answer"]["model"]), "answer block shows the model answer")
    if SHOTS and size[0] == 390:
        page.locator("#answer").screenshot(path=os.path.join(SHOTS, f"{qid}_390_{theme}_answer.png"))

    # a flowchart box with more to say opens on a tap; "Expand all" opens every box
    fx = page.locator(".flow .step .fc-x")
    if fx.count():
        fx.first.scroll_into_view_if_needed()
        fx.first.click()
        check(fx.first.get_attribute("aria-expanded") == "true" and fx.first.locator(".fc-d").is_visible(), "a tapped flowchart box opens")
        page.locator(".flow .step .fc-all").first.click()
        tool = page.locator(".flow .step .fc-all").first.locator("xpath=ancestor::div[contains(@class,'tool')]")
        check(tool.locator(".fc-x[aria-expanded='false']").count() == 0, "Expand all opens every box")
        page.locator(".flow .step .fc-all").first.click()
        check(tool.locator(".fc-x[aria-expanded='true']").count() == 0, "Collapse all closes them")
    if spec["question"].get("figure"):
        check(page.locator(".qcard .q-fig svg").count() == 1, "the question shows its own figure")
    if spec.get("figure"):
        if spec["figure"].get("image"):   # the question's own diagram: pinned, and it really loads
            page.wait_for_function("(() => { const i = document.querySelector('.stage.has-sfig img'); return i && i.complete; })()", timeout=15000)
            check(page.evaluate("document.querySelector('.stage.has-sfig img').naturalWidth") > 0 and page.is_visible(".stage"), "the picture is pinned in the stage and loads")
        else:
            check(page.locator(".stage.has-sfig svg[data-fig]").count() == 1 and page.is_visible(".stage"), "the figure is pinned in the stage")
            check(page.locator(".fig-missing").count() == 0, "the figure from the library draws")
    if spec.get("figure") and page.locator(".flow .step .fl").count():
        # the beat that names a part lights it in the figure
        w = page.locator(".flow .step .fl").first
        part = w.get_attribute("data-part")
        w.evaluate("e => e.scrollIntoView({block: 'center'})")   # not under the pinned figure
        page.wait_for_timeout(400)   # let the page finish its own scroll update first
        w.click()
        lit = page.evaluate("p => [...document.querySelectorAll('.stage svg [data-figpart].lit')].map(n => n.dataset.figpart.split(':').pop())", part)
        check(lit == [part] or part in lit, f"tapping a linked word lights its part ({part})")
        zb = page.locator(".stage .sf-zoom")
        zb.click()
        check(page.locator(".sf-ov svg").count() == 1, "Enlarge opens the figure full screen")
        page.locator(".sf-ov-x").click()
        check(page.locator(".sf-ov").count() == 0, "Close shuts it")

    width = page.evaluate("document.documentElement.scrollWidth")
    check(width <= size[0], f"no horizontal scroll ({width}px)")
    page.evaluate("scrollTo(0, 0)")
    page.wait_for_timeout(300)
    # a step above the reading line at the very top (short page, tall screen) may already show its first beats
    folded = page.evaluate("""[...document.querySelectorAll('.flow .step')].every(s =>
        s.getBoundingClientRect().top < QXSolution.readingLine() || !s.querySelector('.bt.in'))""")
    check(folded and page.evaluate(BEATS_IN) < total, "scrolling back to the top folds the beats away")
    # the page asks the API first; a static server has none, so that 404 is expected
    other = [u for u in missing if "/api/solutions/" not in u and "favicon" not in u]
    check(not other, f"nothing else is missing {other[:2]}")
    check(not [e for e in errors if "favicon" not in e and "status of 404" not in e], f"no console errors {errors[:2]}")
    b.close()


def gallery(p, size, theme):
    print(f"gallery {size[0]}x{size[1]} {theme}")
    cat = json.load(open(os.path.join(PAGE, "data", "tools.json")))
    b = p.chromium.launch()
    errors, missing = [], []
    page = page_for(b, size, errors, missing)
    page.goto(f"{BASE}/solution/tools.html?theme={theme}")
    page.wait_for_selector(".gx")
    page.wait_for_function("window.katex !== undefined")
    page.wait_for_timeout(300)
    ids = page.evaluate("[...document.querySelectorAll('.gx')].map(x => x.id.slice(5))")
    check(sorted(ids) == sorted(t["name"] for t in cat["tools"]), f"a card for each of the {len(cat['tools'])} tools")
    n_ex = 0
    for t in cat["tools"]:
        el = page.locator(f"#tool-{t['name']}")
        for i in range(len(t["examples"])):
            if i:
                el.locator(f".gx-ex button[data-i='{i}']").click()
            n_ex += 1
            ok = el.locator(".gx-demo .tool").count() == 1 and el.locator(".tool-missing").count() == 0 and el.locator(".katex-error").count() == 0
            if not ok:
                check(False, f"{t['name']} example {i + 1} draws")
            if SHOTS and size[0] == 390 and theme in ("light", "dark"):
                el.screenshot(path=os.path.join(SHOTS, f"tool_{t['name']}_{i + 1}_{theme}.png"))
        if t["name"] == "reaction":
            el.locator(".rx-b summary").click()
            if "✗" in el.locator(".rx-b").inner_text() or el.locator(".rx-b td").count() == 0:
                check(False, "reaction: the balance table counts every atom equal on both sides")
        if t["name"] == "figure" and el.locator(".fig-missing").count():
            check(False, "figure: the library draws every example")
        el.locator(".gx-next").click()
        if el.locator(".gx-count").inner_text() != f"beat 1 of {el.locator('.gx-demo .bt').count()}":
            check(False, f"{t['name']}: Next starts the beats from one")
    check(True, f"{n_ex} examples drawn, Next steps through each tool")
    width = page.evaluate("document.documentElement.scrollWidth")
    check(width <= size[0], f"no horizontal scroll ({width}px)")
    # the page asks the API first; a static server has none, so that 404 is expected
    other = [u for u in missing if "/api/solutions/" not in u and "favicon" not in u]
    check(not other, f"nothing else is missing {other[:2]}")
    check(not [e for e in errors if "favicon" not in e and "status of 404" not in e], f"no console errors {errors[:2]}")
    b.close()


with sync_playwright() as p:
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
    ids = json.load(open(os.path.join(PAGE, "data", "index.json")))["questions"]
    ids = [i for i in ids if json.load(open(os.path.join(PAGE, "data", i + ".json")))["schema_version"] == "3.2"]
    if ONLY:
        ids = [i for i in ids if i == ONLY]
    for qid in ids:
        for size in ((390, 844), (1280, 800)):
            for theme in ("light", "dark"):
                run(p, qid, size, theme)
    if not ONLY:
        for size in ((390, 844), (1280, 800)):
            for theme in ("light", "dark"):
                gallery(p, size, theme)

print("PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
