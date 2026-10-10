"""The question-bank pilot (notes/qb-pilot.html, notes/notes-qb.html) in a real browser, against a running static
preview of frontend/ (no backend; attempts stay in localStorage).

Covers: a guided time-of-flight question with slips, a confirmed slip, hints and the review; the fresh question that
follows it (no help on screen, first attempt recorded, another setting); a fresh question with help and one after a
wrong first try; a guided conceptual question at the top of a projectile and its fresh check on a circle; reopening
an attempt on the same instance; the notes with the pilot off (identical to the real notes), on (cards open the
activity in a dialog) and broken (hidden again); phone width without sideways scrolling; and no request that writes
or reaches an API or the database.

Not collected by pytest (it needs Playwright, Chromium and a server):
    python -m http.server 8014 --bind 127.0.0.1 --directory frontend
    python experiments/notes_gen/tests/qb_browser_check.py [http://127.0.0.1:8014] [--shots <dir>] [--export <records.json>]
Prints one line per check and exits 1 if any fails.
"""
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8014").rstrip("/") + "/notes/"
SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
EXPORT = sys.argv[sys.argv.index("--export") + 1] if "--export" in sys.argv else None   # write this run's records (for metrics.py)
QB = Path(__file__).resolve().parents[3] / "frontend" / "notes" / "data" / "qb" / "instances"
# only the pools the pilot serves (index.json); older committed versions stay on disk as records
SERVED = [p["file"].split("/")[-1] for p in json.loads((QB / "index.json").read_text())["pools"]]
POOLS = {i["id"]: i for f in SERVED for i in json.loads((QB / f).read_text())["instances"]}
results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{f'  ({detail})' if detail else ''}", flush=True)


def shot(page, name):
    if SHOTS:
        page.screenshot(path=f"{SHOTS}/{name}.png", full_page=True)


def new_page(browser, width=1280, height=1000):
    page = browser.new_page(viewport={"width": width, "height": height}, is_mobile=width < 500, has_touch=width < 900)
    page.bad, page.errors = [], []
    page.on("request", lambda r: page.bad.append(f"{r.method} {r.url}") if r.method != "GET" or "/api/" in r.url or "supabase" in r.url else None)
    page.on("pageerror", lambda e: page.errors.append(str(e)))
    return page


def records(page):
    return page.evaluate("JSON.parse(localStorage.getItem('qxqb.v1.records') || '[]')")


def fb(page, pid):
    el = page.query_selector(f'.qb-part[data-part="{pid}"] .gd-fb')
    return el.text_content() if el else ""


def enter(page, pid, value):
    page.fill(f'form[data-pid="{pid}"] input', value)
    page.press(f'form[data-pid="{pid}"] input', "Enter")
    page.wait_for_timeout(120)


def pick(page, pid, opt):
    page.click(f'.qb-opt[data-pid="{pid}"][data-opt="{opt}"]')
    page.wait_for_timeout(120)


def nxt(page):
    page.click('[data-act="next"]')
    page.wait_for_timeout(150)


def part(inst, pid):
    return next(p for s in inst["steps"] for p in s["parts"] if p["id"] == pid)


def disp(p, v):
    dp = p["precision"].get("dp")
    return f"{v:.{dp}f}" if dp is not None else f"{round(v, 6):g}"


def tex(page):
    """The question as written, maths included (KaTeX keeps each formula's TeX in an annotation)."""
    return page.evaluate("(() => { const q = document.querySelector('.gd-qtext').cloneNode(true);"
                         " q.querySelectorAll('.katex').forEach(k => { const a = k.querySelector('annotation'); k.replaceWith(a ? a.textContent : k.textContent); });"
                         " return q.textContent; })()")


def open_inst(page, iid, mode):
    page.goto(f"{BASE}qb-pilot.html?i={iid}&mode={mode}")
    page.wait_for_selector("#qbp-act .gd-title")
    page.wait_for_function("document.querySelector('#qbp-act .katex') !== null || true")
    page.wait_for_timeout(300)


def run(browser):
    # ---------------- numerical, guided: km/h, a confirmed slip, a possible slip, a hint ----------------
    page = new_page(browser)
    page.goto(BASE + "qb-pilot.html")
    page.wait_for_selector("#qbp-fams .qbp-fam h2")   # the loaded families, not the static attempts heading
    served = json.loads((QB / "index.json").read_text())["pools"]
    check("pilot page lists every served family", page.locator("#qbp-fams .qbp-fam h2").count() == len(served), page.locator("#qbp-fams .qbp-fam h2").all_inner_texts())
    check("pilot page says in review and local only", "In review, local preview only" in page.inner_text(".qbp-banner"))
    g = next(i for i in POOLS.values() if i["variant"] == "find_T" and i["params"]["u"].endswith("km/h"))
    open_inst(page, g["id"], "guided")
    check("guided mode label", "Guided practice" in page.inner_text(".qb-mode"))
    check("question states g and precision", "g =" in page.inner_text(".gd-qtext") or "g=" in page.inner_text(".gd-qtext").replace(" ", ""))
    conv = part(g, "convert.u_si")
    enter(page, "convert.u_si", disp(conv, next(m for m in conv["mistakes"] if m["id"] == "conv_inverse")["value"]))
    t = fb(page, "convert.u_si")
    check("a value matching a slip is called a possible mistake, tentatively", "matches a possible mistake" in t and "may not be what you did" in t, t[:120])
    enter(page, "convert.u_si", disp(conv, conv["value"]))
    nxt(page)
    pick(page, "uy_rel", "cos")
    check("a wrong relation choice gets its own feedback", "Not this one" in fb(page, "uy_rel") and "horizontal" in fb(page, "uy_rel"))
    pick(page, "uy_rel", "sin")
    uy = part(g, "uy.uy")
    enter(page, "uy.uy", disp(uy, next(m for m in uy["mistakes"] if m["id"] == "swap")["value"]))
    t = fb(page, "uy.uy")
    check("a slip the student's own choice confirms is said plainly", "Earlier you chose" in t, t[:120])
    enter(page, "uy.uy", disp(uy, uy["value"]))
    nxt(page)
    pick(page, "T_rel", "land")
    Tp = part(g, "T.T")
    page.click('[data-act="hint"][data-pid="T.T"]')
    hint = page.inner_text(".gd-hint")
    check("a hint appears only when asked, and does not give the answer", g["answer"]["display"] not in hint and str(round(g["answer"]["value"], 4)) not in hint, hint[:80])
    enter(page, "T.T", disp(Tp, next(m for m in Tp["mistakes"] if m["id"] == "top_only")["value"]))
    check("time to the top is recognised as a possible slip", "time to reach the highest point" in fb(page, "T.T"))
    enter(page, "T.T", g["answer"]["display"])
    nxt(page)
    check("guided review shows the answer", g["answer"]["display"] in page.inner_text(".gd-answer"))
    shot(page, "guided-review")
    rec = [r for r in records(page) if r["instance_id"] == g["id"] and r["kind"] == "guided"][-1]
    check("guided record: exact instance and template version, outcome hinted, no model calls",
          rec["status"] == "completed" and rec["outcome"] == "hinted" and rec["template_version"] == 3 and rec["seed"] == g["seed"] and rec["llm_calls"] == 0, rec["outcome"])
    check("guided record keeps the slips and choices", "conv_inverse" in rec["parts"]["convert.u_si"]["slips"] and "cos" in rec["parts"]["uy_rel"]["chosen"])

    # ---------------- the fresh question that follows: no help on screen, another setting ----------------
    page.click('[data-act="fresh"]')
    page.wait_for_selector(".qb-mode.check")
    fresh_id = page.evaluate("new URL(location.href).searchParams.get('i')")
    f = POOLS[fresh_id]
    check("fresh question: same skill, another setting", f["variant"] == g["variant"] and f["context"] != g["context"], f"{g['context']} → {f['context']}")
    check("fresh question starts with no hints, steps or worked solution on screen",
          page.locator(".gd-hint, .gd-worked, [data-act='hint'], [data-act='worked']").count() == 0 and page.locator("#qb-progress").is_hidden())
    fp = f["check_parts"][0]
    enter(page, fp, f["answer"]["display"])
    page.click('[data-act="finish"]')
    page.wait_for_timeout(200)
    r2 = [r for r in records(page) if r["instance_id"] == f["id"] and r["kind"] == "check"][-1]
    check("fresh question: first attempt recorded as independent success, linked to the guided attempt",
          r2["first_attempt_correct"] is True and r2["outcome"] == "first_attempt_success" and r2["from_record"] == rec["record_id"], r2["outcome"])
    shot(page, "fresh-review")

    # ---------------- a fresh question with help, and one after a wrong first try ----------------
    h = next(i for i in POOLS.values() if i["variant"] == "find_R" and i["context"] == "sprinkler")
    open_inst(page, h["id"], "check")
    page.click('[data-act="help"]')
    page.wait_for_timeout(100)
    check("help appears only after asking", page.locator("[data-act='hint']").count() >= 1 and "assisted" in page.inner_text(".qb-note"))
    page.click("[data-act='hint']")
    enter(page, h["check_parts"][0], h["answer"]["display"])
    page.click('[data-act="finish"]')
    r3 = [r for r in records(page) if r["instance_id"] == h["id"] and r["kind"] == "check"][-1]
    check("help before answering: no independent attempt, outcome assisted", r3["first_attempt_correct"] is None and r3["outcome"] == "success_with_help", r3["outcome"])
    w = next(i for i in POOLS.values() if i["variant"] == "find_R" and i["context"] == "football")
    open_inst(page, w["id"], "check")
    enter(page, w["check_parts"][0], w["wrong_answers"][0]["display"])
    check("a wrong first answer gets tentative feedback", "possible mistake" in fb(page, w["check_parts"][0]))
    enter(page, w["check_parts"][0], w["answer"]["display"])
    page.click('[data-act="finish"]')
    r4 = [r for r in records(page) if r["instance_id"] == w["id"] and r["kind"] == "check"][-1]
    check("wrong first, right later, no help: recorded apart from first-attempt success", r4["first_attempt_correct"] is False and r4["outcome"] == "success_after_retry", r4["outcome"])

    # ---------------- conceptual: the top of a projectile, then a circle ----------------
    c = next(i for i in POOLS.values() if i["kind"] == "concept_choice" and i["params"].get("phase") == "top")
    open_inst(page, c["id"], "guided")
    check("conceptual figure shows P and the direction of travel", page.locator(".qb-fig .qb-p").count() == 1 and page.locator(".qb-fig .qb-arrow").count() >= 2)
    pick(page, "v", "zero")
    check("'velocity is zero at the top' is answered with why it is not", "not zero" in fb(page, "v"), fb(page, "v")[:100])
    pick(page, "v", "horizontal_travel"); nxt(page)
    pick(page, "a", "down"); nxt(page)
    pick(page, "angle", "eq90"); nxt(page)
    pick(page, "speed", "constant")
    check("'constant throughout' at the top is distinguished from 'not changing at this instant'", "not constant" in fb(page, "speed"), fb(page, "speed")[:100])
    pick(page, "speed", "momentary"); nxt(page)
    shot(page, "concept-review")
    page.click('[data-act="fresh"]')
    page.wait_for_selector(".qb-mode.check")
    cf = POOLS[page.evaluate("new URL(location.href).searchParams.get('i')")]
    check("conceptual fresh check is the other motion, asking two things", cf["variant"] == "ucm" and page.locator(".qb-part").count() == 2)
    for pid in cf["check_parts"]:
        pick(page, pid, cf["answer"][pid])
    page.click('[data-act="submit"]')
    page.wait_for_timeout(150)
    page.click('[data-act="finish"]')
    r5 = [r for r in records(page) if r["instance_id"] == cf["id"]][-1]
    check("conceptual fresh check: first attempt correct", r5["first_attempt_correct"] is True and r5["outcome"] == "first_attempt_success")

    # ---------------- practice tolerance (guided only): close, follow-through, a mistake inside 5%, outside the range ----------------
    k = next(i for i in POOLS.values() if i["variant"] == "find_R" and i["context"] == "sprinkler" and i["params"]["u"] == "7 m/s")
    open_inst(page, k["id"], "guided")
    pick(page, "ux_rel", "cos"); enter(page, "comp.ux", "5.6"); enter(page, "comp.uy", "4.2"); nxt(page)
    pick(page, "T_rel", "land")
    enter(page, "T.T", "0.83")
    t = fb(page, "T.T")
    check("guided: 3% off is 'close enough to continue', with the expected value and the difference",
          "Close enough to continue" in t and "0.86" in t and "3.2%" in t and "can't see your working" in t, t[:140])
    check("a close answer shows no hint by itself", page.locator('.qb-part[data-part="T.T"] .gd-hint').count() == 0)
    nxt(page)
    strip = page.inner_text(".qb-strip")
    check("later steps show the corrected value", "0.86" in strip and "you entered 0.83" in strip, strip[:120])
    pick(page, "R_rel", "uxT")
    enter(page, "R.R", "4.65")
    t = fb(page, "R.R")
    check("follow-through: the right relation on the student's own earlier value is close, not correct",
          "Close enough to continue" in t and "your earlier value" in t and "4.80" in t, t[:160])
    nxt(page)
    rk = [r for r in records(page) if r["instance_id"] == k["id"] and r["kind"] == "guided"][-1]
    check("records: close answers kept beside help use, not counted as exact independent success",
          rk["outcome"] == "independent" and rk["close_parts"] == 2 and rk["exact_independent_success"] is False
          and rk["parts"]["T.T"]["close"] and rk["parts"]["T.T"]["first_try"] is False and rk["parts"]["R.R"]["close_reason"] == "carried",
          f"outcome {rk['outcome']}, close_parts {rk['close_parts']}")
    shot(page, "close-review")
    m5 = next(i for i in POOLS.values() if i["variant"] == "find_R" and i["params"]["u"] == "18 m/s" and i["params"]["angle"] == "t7_24")
    open_inst(page, m5["id"], "guided")
    pick(page, "ux_rel", "cos")
    enter(page, "comp.ux", str(m5["values"]["ux"])); enter(page, "comp.uy", str(m5["values"]["uy"])); nxt(page)
    pick(page, "T_rel", "land"); enter(page, "T.T", f"{m5['values']['T']:.2f}"); nxt(page)
    pick(page, "R_rel", "uxT")
    wrong = next(w for w in m5["wrong_answers"] if w["id"] == "unresolved_R")
    enter(page, "R.R", wrong["display"])
    t = fb(page, "R.R")
    check("a known mistake inside 5% (full speed instead of u cos θ) still needs another attempt, worded as a possibility",
          "Not yet" in t and "possible mistake" in t and "Close enough" not in t, f"{wrong['display']} vs {m5['answer']['display']}: {t[:90]}")
    check("after a retry, hints stay available but none is shown automatically",
          page.locator('.qb-part[data-part="R.R"] .gd-hint').count() == 0 and page.locator('[data-act="hint"][data-pid="R.R"]').count() == 1)
    enter(page, "R.R", f"{m5['values']['R'] * 0.9:.2f}")
    check("10% off is outside the practice range", "outside the 5% practice range" in fb(page, "R.R"), fb(page, "R.R")[:100])
    enter(page, "R.R", m5["answer"]["display"])
    check("then the expected answer is correct", fb(page, "R.R").startswith("Correct"))
    fq = next(i for i in POOLS.values() if i["variant"] == "find_T" and i["context"] == "sprinkler" and i["id"] != f["id"])
    open_inst(page, fq["id"], "check")
    enter(page, fq["check_parts"][0], f"{fq['answer']['value'] * 1.03:.2f}")
    t = fb(page, fq["check_parts"][0])
    rq = [r for r in records(page) if r["instance_id"] == fq["id"] and r["kind"] == "check"][-1]
    check("fresh question: no practice tolerance; 3% off needs another attempt and is not a first-attempt success",
          "Not yet" in t and "Close" not in t and rq["first_attempt_correct"] is False, t[:80])

    # ---------------- Stage 2: inverse angles, an obstacle, constant acceleration in a plane ----------------
    two = next(i for i in POOLS.values() if i["variant"] == "two_angles")
    open_inst(page, two["id"], "guided")
    check("two angles: the question states g and the permitted angle interval",
          "g = " in tex(page) and "between 0^\\circ" in tex(page).replace("$", ""), tex(page)[:160])
    enter(page, "low.th_low", disp(part(two, "low.th_low"), two["values"]["th_low"]))
    nxt(page)
    hp = part(two, "high.th_high")
    enter(page, "high.th_high", disp(hp, next(m for m in hp["mistakes"] if m["id"] == "supplement")["value"]))
    t = fb(page, "high.th_high")
    check("two angles: 180° − θ is explained as outside the launch interval", "Not yet" in t and "between" in t, t[:120])
    enter(page, "high.th_high", disp(hp, hp["value"]))
    nxt(page)
    check("two angles: the review gives both angles", all(disp(hp, two["values"][k]) in page.inner_text(".gd-answer") for k in ("th_low", "th_high")), page.inner_text(".gd-answer")[:120])
    pos = next(i for i in POOLS.values() if i["variant"] == "possible" and i["answer"]["options"] == ["none"])
    open_inst(page, pos["id"], "guided")
    enter(page, "rmax.Rmax", disp(part(pos, "rmax.Rmax"), pos["values"]["Rmax"]))
    nxt(page)
    pick(page, "how_many", "two")
    check("out of reach: choosing two angles gets its own explanation", "Not this one" in fb(page, "how_many"), fb(page, "how_many")[:120])
    pick(page, "how_many", "none")
    check("out of reach: none is accepted", page.locator('.qb-opt[data-pid="how_many"].right').count() == 1)
    cl = next(i for i in POOLS.values() if i["variant"] == "clear")
    open_inst(page, cl["id"], "guided")
    for pid in ("tw.tw", "yw.yw"):
        enter(page, pid, disp(part(cl, pid), cl["values"][pid.split(".")[1]]))
        nxt(page)
    pick(page, "clears", "before")
    t = fb(page, "clears")
    check("obstacle: 'lands before it' is answered with the flight reaching the obstacle", "Not this one" in t and "still in the air" in t, t[:120])
    xs = next(i for i in POOLS.values() if i["variant"] == "spot_error" and i["template_id"] == "phys11.mip.xy_const")
    open_inst(page, xs["id"], "guided")
    check("xy spot the error: three worked lines shown", page.locator(".qb-lines li").count() == 3)
    pick(page, "which_line", f"L{xs['fault']['line']}")
    nxt(page)
    fx = xs["steps"][1]["parts"][0]["id"]
    enter(page, fx, disp(part(xs, fx), part(xs, fx)["value"]))
    check("xy spot the error: the corrected line is accepted", fb(page, fx).startswith("Correct"), fb(page, fx)[:80])
    for v in ("velocity", "position", "displacement", "parallel"):
        xi = next(i for i in POOLS.values() if i["variant"] == v and i["template_id"] == "phys11.mip.xy_const")
        open_inst(page, xi["id"], "check")
        check(f"xy {v}: renders with the starting point and no maths errors",
              "t = 0" in tex(page) and page.locator(".katex-error").count() == 0, tex(page)[:120])

    # ---------------- reopening continues the same instance ----------------
    z = next(i for i in POOLS.values() if i["variant"] == "find_R" and i["params"]["u"].endswith("m/s") and i["context"] == "football")
    open_inst(page, z["id"], "guided")
    pick(page, "ux_rel", "cos")
    before = [r for r in records(page) if r["instance_id"] == z["id"] and r["status"] == "in_progress"][-1]["record_id"]
    open_inst(page, z["id"], "guided")
    after = [r for r in records(page) if r["instance_id"] == z["id"] and r["status"] == "in_progress"]
    check("reopening continues the same attempt on the same instance", len(after) == 1 and after[0]["record_id"] == before
          and page.locator('.qb-opt[data-pid="ux_rel"].right').count() == 1)
    if EXPORT:
        Path(EXPORT).write_text(json.dumps(page.evaluate("QXQBRecords.export()"), indent=1))
    # a saved attempt on a RETIRED version still reopens (frozen records; the newer version is what is listed)
    old_id = json.loads((QB / "phys11.mip.vec_comp.v1.json").read_text())["instances"][0]["id"]
    open_inst(page, old_id, "guided")
    pick(page, "x_rel", next(o["id"] for o in json.loads((QB / "phys11.mip.vec_comp.v1.json").read_text())["instances"][0]["steps"][0]["parts"][0]["options"] if o["correct"]))
    open_inst(page, old_id, "guided")
    again = [r for r in records(page) if r["instance_id"] == old_id and r["status"] == "in_progress"]
    check("an attempt on a retired version reopens on the same instance", len(again) == 1 and again[0]["template_version"] == 1
          and page.locator('.qb-opt[data-pid="x_rel"].right').count() == 1)
    page.goto(BASE + "qb-pilot.html"); page.wait_for_selector("#qbp-fams .qbp-fam h2")
    check("the attempts table offers Reopen, marking earlier versions", page.locator("#qbp-recs [data-open]").count() >= 1 and "earlier version" in page.inner_text("#qbp-recs"))
    check("pilot page: no writes, no API or database requests", not page.bad, "; ".join(page.bad[:3]))
    check("pilot page: no script errors", not page.errors, "; ".join(page.errors[:2]))
    page.close()

    # ---------------- the notes: off, on, broken ----------------
    page = new_page(browser)
    page.goto(f"{BASE}index.html?chapter=0c443508-6b4d-40ed-9b39-957189f55164&topic=3.9&src=files")
    page.wait_for_selector("#nb-page h1, #nb-page .topic-title, #nb-page section", timeout=15000)
    page.wait_for_timeout(1500)
    real = page.inner_text("#nb-page")
    page.goto(f"{BASE}notes-qb.html?chapter=qb-0c443508&topic=3.9&src=files")
    page.wait_for_timeout(2500)
    off = page.inner_text("#nb-page")
    # the fixture's manifest lists only 3.9 and 3.10, so its "← 3.8" topic link is missing; nothing else may differ
    nav = lambda text: "\n".join(l for l in text.splitlines() if not l.startswith("← 3.8"))   # noqa: E731
    check("pilot off: the notes read exactly as the real notes (apart from the fixture's missing link to 3.8)", nav(off) == nav(real), f"{len(off)} vs {len(real)} characters")
    check("pilot off: no pilot card", page.locator(".qbn-card:visible").count() == 0)
    page.goto(f"{BASE}notes-qb.html?chapter=qb-0c443508&topic=3.9&src=files&qb=1")
    page.wait_for_selector(".qbn-card")
    page.wait_for_timeout(800)
    check("pilot on: two practice cards in §3.9", page.locator(".qbn-card").count() == 2)
    page.click('[data-qbn="guided"][data-block="qb-proj-T"]')
    page.wait_for_selector("dialog.qbn-dialog[open] .qb-mode")
    check("a card opens the guided activity in a dialog", "Guided practice" in page.inner_text("dialog.qbn-dialog .qb-mode"))
    shot(page, "notes-dialog")
    page.click("[data-qbn-close]")
    page.wait_for_timeout(200)
    check("closing returns to the card", page.evaluate("document.activeElement && document.activeElement.dataset.qbn") == "guided")
    card = page.locator('.qbn-card[data-qb-block="qb-proj-R"]')
    more = card.locator("details.qbn-more")
    check("a card stays small: further practice is optional and collapsed", more.count() == 1 and not more.evaluate("d => d.open"))
    more.locator("summary").click()
    item = more.locator("li", has_text="two launch angles").first if more.locator("li", has_text="two launch angles").count() else more.locator("li").nth(1)
    check("harder practice is suggested after a guided question, and can be started now",
          "suggested after a guided question above; you can start any of it now" in more.inner_text() and item.locator('[data-qbn="guided"]').is_enabled(), more.inner_text()[:120])
    item.locator('[data-qbn="guided"]').click()
    page.wait_for_selector("dialog.qbn-dialog[open] .qb-mode")
    check("a harder item opens directly", "Guided practice" in page.inner_text("dialog.qbn-dialog .qb-mode") and "Projectiles with a condition" in page.inner_text("dialog.qbn-dialog .gd-title"))
    page.click("[data-qbn-close]")
    page.wait_for_timeout(200)
    check("notes: no writes, no API or database requests", not page.bad, "; ".join(page.bad[:3]))
    page.close()

    page = new_page(browser)
    page.route("**/data/qb/templates/**", lambda route: route.fulfill(status=200, content_type="application/json", body='{"schema": "broken"}'))
    page.goto(f"{BASE}notes-qb.html?chapter=qb-0c443508&topic=3.9&src=files&qb=1")
    page.wait_for_timeout(3000)
    check("broken pilot template: cards hidden, the notes exactly as with the pilot off", page.locator(".qbn-card").count() == 0 and page.inner_text("#nb-page") == off)
    page.close()

    # ---------------- phone width ----------------
    for width in (390, 820):
        page = new_page(browser, width, 860)
        open_inst(page, c["id"], "guided")
        wide = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
        check(f"{width} px pilot: no sideways scrolling", not wide)
        shot(page, f"pilot-{width}")
        page.goto(f"{BASE}notes-qb.html?chapter=qb-0c443508&topic=3.10&src=files&qb=1")
        page.wait_for_selector(".qbn-card")
        page.click('[data-qbn="check"]')
        page.wait_for_selector("dialog.qbn-dialog[open] .qb-mode.check")
        box = page.evaluate("(() => { const d = document.querySelector('dialog.qbn-dialog'); return [d.scrollWidth, d.clientWidth]; })()")
        check(f"{width} px notes dialog fits", box[0] <= box[1] + 1, box)
        shot(page, f"notes-check-{width}")
        page.close()


with sync_playwright() as p:
    b = p.chromium.launch(**({'executable_path':os.environ['QB_CHROMIUM_EXECUTABLE']} if os.environ.get('QB_CHROMIUM_EXECUTABLE') else {}))
    try:
        run(b)
    finally:
        b.close()
print(f"\n{sum(results)}/{len(results)} checks pass")
sys.exit(0 if all(results) else 1)
