"""The student path in a real browser, against a running static preview of frontend/ (no backend, nothing saved):
question → explanation (Watch) → guided solution (Solve along) → similar question (Try one, hints) → feedback and
Reflect, on desktop and phone widths; the Laws of Motion notes' unit chain; the explainer gallery.

Not collected by pytest (it needs Playwright, Chromium and a server):
    python -m http.server 8014 --bind 127.0.0.1 --directory frontend
    python experiments/notes_gen/tests/browser_check.py [http://127.0.0.1:8014] [--shots <dir>]
Prints one line per check and exits 1 if any fails.
"""
import json
import re
import sys

from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8014").rstrip("/")
SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
LAWS = "70e43fcc-4ea1-4294-8d81-b6a797b5ca8a"   # Physics 11 Ch 4, Laws of Motion
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}{f'  ({detail})' if detail else ''}", flush=True)


def nums(text):
    return [float(x) for x in re.findall(r"\d+(?:\.\d+)?", text.replace("−", "-"))]


def no_sideways_scroll(page):
    return page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")


def watch_requests(page, label):
    """Record anything that would write or reach our APIs: a static preview must never do either."""
    seen = []
    page.on("request", lambda r: seen.append(f"{r.method} {r.url}") if r.method != "GET" or "/api/" in r.url or "supabase" in r.url else None)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" and "404" not in m.text and "Failed to load resource" not in m.text else None)
    return seen, errors


def open_item(page, item_id):
    page.goto(f"{BASE}/notes/solve-lab.html#{item_id}")
    page.wait_for_selector(f'#nav button[data-id="{item_id}"]')
    page.click(f'#nav button[data-id="{item_id}"]')
    page.wait_for_selector(".sv-mode")


def solve_along(page, label):
    page.click('[data-mode="along"]')
    page.wait_for_selector(".sv-walk")
    asked = wrong_fb = 0
    for _ in range(40):   # step through; each decision: try choices in order until solved; a wrong pick explains itself
        box = next((b for b in page.query_selector_all(".sv-ask:not(.solved)") if b.is_visible()), None)
        if not box:
            nxt = page.query_selector("[data-next]")
            if nxt and nxt.is_visible() and nxt.is_enabled():
                nxt.click()
                continue
            break
        asked += 1
        for b in box.query_selector_all(".sv-choice"):
            if b.is_disabled():
                continue
            b.click()
            if "solved" in (box.get_attribute("class") or ""):
                break
            fb = box.query_selector(".sv-fb").inner_text().strip()
            wrong_fb += bool(fb and fb != "Not this one. Try again.")
            page.wait_for_timeout(50)
    check(f"{label}: guided solution asks decisions and explains wrong picks", asked >= 1 and wrong_fb >= 1, f"{asked} decisions, {wrong_fb} explained misses")


def try_one(page, label, original_answer):
    page.click('[data-mode="try"]')
    page.wait_for_selector(".sv-try")
    problem = page.inner_text(".sv-try .sv-problem")
    changed = page.inner_text(".sv-changed")
    hint_btn = page.query_selector("[data-hint]")
    hints = []
    while hint_btn and "No more" not in hint_btn.inner_text():
        hint_btn.click()
        hints = [h.inner_text() for h in page.query_selector_all(".sv-hint")]
        if len(hints) > 6:
            break
    check(f"{label}: similar question has new numbers and hints", bool(changed) and len(hints) >= 2, f"{changed}; {len(hints)} hints")
    # answer wrong on purpose (the last choice that is not right after answering): first pick choice 0
    page.click(".sv-try .sv-choice.opt[data-k='0']")
    right = page.inner_text(".sv-try .sv-choice.right")
    msg = page.inner_text(".sv-out .sv-msg")
    # the worked answer's answer line and note (its working may legitimately contain any given, e.g. 2 × 10 m)
    ans = page.inner_text("[data-twin-worked] .sv-answer") if page.query_selector("[data-twin-worked] .sv-answer") else ""
    note = page.inner_text("[data-twin-worked] .sv-sub") if page.query_selector("[data-twin-worked] .sv-sub") else ""
    right_n = nums(right)[0] if nums(right) else None
    ans_n, note_n = {abs(x) for x in nums(ans)}, {abs(x) for x in nums(note)} - {2.0}   # m/s² prints a 2
    check(f"{label}: the worked answer gives the marked option's value", right_n is not None and right_n in ans_n,
          f"option {right.strip()!r}; answer {' '.join(ans.split())[:60]!r}")
    check(f"{label}: the note under it agrees (no old answer {original_answer})", note_n <= {right_n} and (original_answer not in note_n or original_answer == right_n),
          f"note {' '.join(note.split())!r}")
    if "Not quite" in msg:
        check(f"{label}: a wrong pick gets a diagnosis", len(msg) > 20, msg[:120])
    page.click("[data-reflect]")
    page.wait_for_selector(".sv-reflect")
    refl = page.inner_text(".sv-reflect")
    check(f"{label}: Reflect shows the path and a key-step question", "your path" in refl.lower() and "which step decided" in refl.lower())
    page.click("[data-again]")
    page.wait_for_function("p => document.querySelector('.sv-try .sv-problem') && document.querySelector('.sv-try .sv-problem').innerText !== p", arg=problem)
    check(f"{label}: Another one gives a different question", page.inner_text(".sv-try .sv-problem") != problem)
    return problem


def numerical_flow(page, item_id, label, original_answer):
    seen, errors = watch_requests(page, label)
    open_item(page, item_id)
    page.click('[data-mode="watch"]')
    page.click("[data-all]")
    watch = page.inner_text("#item")
    check(f"{label}: worked example (Watch) reaches the answer", "Answer" in watch, watch.split("Answer")[-1][:80].replace("\n", " "))
    bad_units = page.query_selector_all("#item .ex-missing")
    check(f"{label}: unit conversions draw without a fault", not bad_units, "; ".join(b.inner_text()[:100] for b in bad_units))
    solve_along(page, label)
    try_one(page, label, original_answer)
    check(f"{label}: no writes or API calls", not seen, "; ".join(seen[:3]))
    check(f"{label}: no script errors", not errors, "; ".join(errors[:3]))


def practice_flow(page):
    seen, errors = watch_requests(page, "e1")
    open_item(page, "e1")
    page.wait_for_selector(".sv-try")
    opts = [b.inner_text() for b in page.query_selector_all(".sv-try .sv-choice.opt")]
    wrong = next(i for i, t in enumerate(opts) if "97.2" in t)
    page.click(f".sv-try .sv-choice.opt[data-k='{wrong}']")
    msg = page.inner_text(".sv-out .sv-msg")
    right = page.inner_text(".sv-try .sv-choice.right")
    check("e1 exam question: 97.2 m/s² is diagnosed (km/h not changed to m/s)", "Not quite" in msg and "m/s" in msg, msg[:140])
    check("e1 exam question: the marked answer is 7.5 m/s²", "7.5" in right, right)
    page.click("[data-reflect]")
    page.wait_for_selector(".sv-reflect")
    check("e1 Reflect: shows the worked example it mirrors (n2)", "worked example" in page.inner_text(".sv-reflect").lower())
    check("e1: no writes or API calls, no script errors", not seen and not errors, "; ".join(seen[:2] + errors[:2]))


def notes_flow(page, label):
    seen, errors = watch_requests(page, label)
    page.goto(f"{BASE}/notes/index.html?chapter={LAWS}&topic=4.10")
    # the chip carries the note's own label; its icon comes from the catalogue (unit_chain: fa-link)
    chip = page.wait_for_selector(".see-chip:has(i.fa-link)", timeout=20000)
    chip.scroll_into_view_if_needed()
    chip.click()
    panel = page.wait_for_selector(".ex-units")
    text = panel.inner_text()
    page.click("[data-ex-cancel]")
    page.wait_for_timeout(400)
    cut = len(page.query_selector_all(".ex-units .cut"))
    check(f"{label}: Laws of Motion 4.10 unit chain (18 km/h → 5 m/s) opens and cancels units", "18" in text and "5" in text and cut >= 4, f"{cut} units struck")
    check(f"{label}: no sideways scrolling", no_sideways_scroll(page))
    check(f"{label}: no writes or API calls except the read-only notes lookup",
          all(s.startswith("GET ") for s in seen), "; ".join(seen[:3]))
    check(f"{label}: no script errors", not errors, "; ".join(errors[:3]))


# The reported wrong conversion, added in the browser only (Playwright rewrites one response; no file is changed)
WRONG = {"start": {"value": 1, "unit": "m"}, "factors": [{"num": {"value": 2, "unit": "cm"}, "den": {"value": 1, "unit": "m"}}],
         "result": {"value": 2, "unit": "cm"}}


def with_fixture(page, pattern, edit):
    def handle(route):
        resp = route.fetch()
        body = resp.json()
        edit(body)
        route.fulfill(response=resp, body=json.dumps(body))
    page.route(pattern, handle)


def wrong_chain_notes(page, label):
    def add(note):
        for s in note["subtopics"]:
            for blk in s["blocks"]:
                if blk["id"] == "lv-ex1":
                    blk["see"].append({"type": "unit_chain", "label": "Fixture: 1 m to cm (wrong)", "data": WRONG})
    with_fixture(page, f"**/data/chapters/{LAWS}/4.10.note.json", add)
    page.goto(f"{BASE}/notes/index.html?chapter={LAWS}&topic=4.10")
    chips = page.wait_for_selector(".see-chip:has(i.fa-link)", timeout=20000) and page.query_selector_all(".see-chip:has(i.fa-link)")
    check(f"{label}: the fixture adds a second unit-chain chip", len(chips) == 2, f"{len(chips)} chips")
    chips[0].click()
    good = page.wait_for_selector(".see-panel:not([hidden]) .ex-units").inner_text()
    chips[1].scroll_into_view_if_needed()
    chips[1].click()
    page.wait_for_timeout(300)
    bad = [p.inner_text() for p in page.query_selector_all(".see-panel:not([hidden])")][-1]
    check(f"{label}: the book's chain (18 km/h → 5 m/s) still draws", "18" in good and "5" in good)
    check(f"{label}: the wrong chain is rejected on the notes page", "does not check" in bad and "2 cm is not equal to 1 m" in bad, bad[:120])
    page.unroute(f"**/data/chapters/{LAWS}/4.10.note.json")


def wrong_chain_gallery(page):
    def add(g):
        t = next(t for t in g["tools"] if t["type"] == "unit_chain")
        t["examples"].append({"for": "Fixture (wrong on purpose)", "data": WRONG})
    with_fixture(page, "**/data/explainer_gallery.json*", add)
    page.goto(f"{BASE}/notes/explainers.html")
    page.wait_for_selector(".xg-head", timeout=20000)
    missing = [m.inner_text() for m in page.query_selector_all(".ex-missing")]
    check("gallery: the wrong chain is rejected, and it is the only fault on the page",
          len(missing) == 1 and "2 cm is not equal to 1 m" in missing[0], "; ".join(x[:100] for x in missing))
    page.unroute("**/data/explainer_gallery.json*")


def gallery(page):
    seen, errors = watch_requests(page, "gallery")
    page.goto(f"{BASE}/notes/explainers.html")
    page.wait_for_selector(".xg-head", timeout=20000)
    heads = [h.inner_text() for h in page.query_selector_all(".xg-head h3")]
    missing = page.query_selector_all(".ex-missing")
    check("gallery: 18 tools, each with its catalogue label", len(heads) == 18 and "See the units cancel" in heads and "Balance it" in heads, f"{len(heads)} tools")
    check("gallery: every example draws (no error boxes)", not missing, "; ".join(m.inner_text()[:80] for m in missing[:3]))
    check("gallery: no script errors", not errors, "; ".join(errors[:3]))


with sync_playwright() as p:
    browser = p.chromium.launch()
    desk = browser.new_page(viewport={"width": 1280, "height": 900})
    numerical_flow(desk, "n2", "n2 braking (desktop)", 10.0)
    numerical_flow(desk, "trig-sym-1", "Laws of Motion: masses m and 3m on a pulley (desktop)", 5.0)
    practice_flow(desk)
    notes_flow(desk, "notes (desktop)")
    wrong_chain_notes(desk, "notes fixture (desktop)")
    gallery(desk)
    wrong_chain_gallery(desk)
    if SHOTS:
        desk.goto(f"{BASE}/notes/solve-lab.html#n2"); desk.wait_for_selector(".sv-mode"); desk.click('[data-mode="try"]'); desk.click(".sv-try .sv-choice.opt[data-k='0']")
        desk.screenshot(path=f"{SHOTS}/desktop-try-one.png", full_page=True)
    phone = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    open_item(phone, "n2")
    check("phone: Solve it lab has no sideways scrolling", no_sideways_scroll(phone))
    try_one(phone, "n2 (phone)", 10.0)
    check("phone: after answering, still no sideways scrolling", no_sideways_scroll(phone))
    if SHOTS:
        phone.screenshot(path=f"{SHOTS}/phone-try-one.png", full_page=True)
    notes_flow(phone, "notes (phone)")
    wrong_chain_notes(phone, "notes fixture (phone)")
    if SHOTS:
        phone.screenshot(path=f"{SHOTS}/phone-notes-unit-chain.png", full_page=False)
    browser.close()

print(f"\n{sum(results)} of {len(results)} checks pass")
sys.exit(0 if all(results) else 1)
