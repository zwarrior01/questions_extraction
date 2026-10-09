""""Solve with me" from the notes (notes/notes-guided.html, fixture data/chapters/guided-70e43fcc) in a real browser,
against a running static preview of frontend/: the practice card after Example 4.9 (labelled as additional practice,
the textbook example unchanged), the ordinary worked solution, and the guided activity in one solving panel (beside
the notes on a laptop, full screen on a tablet and a phone): opening, closing and reopening mid-way, Escape and the
phone Back button, a reload, finishing, turning a tablet, and that the notes keep their place throughout.

Not collected by pytest (it needs Playwright, Chromium and a server):
    python -m http.server 8014 --bind 127.0.0.1 --directory frontend
    python experiments/notes_gen/tests/guided_notes_check.py [http://127.0.0.1:8014] [--shots <dir>]
Prints one line per check and exits 1 if any fails.
"""
import sys

from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8014").rstrip("/")
SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
URL = f"{BASE}/notes/notes-guided.html?chapter=guided-70e43fcc&topic=4.9&src=files"
DATA = ["m", "mu", "F", "th", "sin", "cos", "g", "a"]
# the fixture has no Jev check file: notes.js asks for it and gets a 404 (expected, read only)
EXPECTED_404 = "/data/chapters/guided-70e43fcc/verify/4.9.verify.json"
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}{f'  ({detail})' if detail else ''}", flush=True)


def shot(page, name):
    if SHOTS:
        page.screenshot(path=f"{SHOTS}/{name}.png")


def new_page(browser, width, height):
    touch = width < 1000
    ctx = browser.new_context(viewport={"width": width, "height": height}, has_touch=touch, is_mobile=width < 500)
    page = ctx.new_page()
    page.touch = touch
    page.seen, page.errors = [], []
    page.on("request", lambda r: page.seen.append(f"{r.method} {r.url}") if r.method != "GET" or "/api/" in r.url or "supabase" in r.url else None)
    page.on("response", lambda r: page.errors.append(f"{r.status} {r.url}") if r.status >= 400 and EXPECTED_404 not in r.url else None)
    page.on("pageerror", lambda e: page.errors.append(str(e)))
    return page


def load(page):
    page.goto(URL)
    page.wait_for_selector(".gp-card .gp-solve")
    page.wait_for_function("document.querySelector('.gp-card .katex') !== null")
    page.evaluate("document.querySelector('.gp-card').scrollIntoView({block: 'center', behavior: 'instant'})")
    page.wait_for_timeout(600)


def tap(page, sel):
    (page.tap if page.touch else page.click)(sel)


def card_top(page):
    return page.evaluate("Math.round(document.querySelector('.gp-card').getBoundingClientRect().top)")


def panel(page):
    return page.evaluate("""() => { const p = document.querySelector('.gs-panel'); if (!p) return {open: false};
        const r = p.getBoundingClientRect(), a = document.activeElement;
        return { open: p.open, modal: p.matches(':modal'), side: p.classList.contains('at-side'), left: Math.round(r.left), width: Math.round(r.width),
                 focusInside: p.contains(a), dialogs: document.querySelectorAll('dialog[open]').length,
                 sideways: p.querySelector('.gs-body').scrollWidth > p.querySelector('.gs-body').clientWidth + 1 }; }""")


def in_panel(page, sel):
    return f".gs-panel {sel}"


def num(page, value):
    sel = in_panel(page, ".gd-in:not([disabled])")
    page.fill(sel, value)
    page.press(sel, "Enter")


def fb(page):
    el = page.query_selector(in_panel(page, "#gd-fb"))
    return el.text_content() if el else ""


def step_title(page):
    return page.text_content(in_panel(page, "#gd-task-title"))


def close(page, how="button"):
    if how == "button":
        tap(page, ".gs-panel [data-gs-close]")
    elif how == "escape":
        page.keyboard.press("Escape")
    elif how == "back":
        page.go_back()
    page.wait_for_timeout(250)


def where(page):
    return page.text_content(".gp-card .gp-where")


def run(browser, width, height, tag):
    page = new_page(browser, width, height)
    load(page)
    # the textbook example is still there, unchanged, and the practice question follows it, labelled as such
    ex = page.text_content("#blk-kf-ex1")
    nxt = page.evaluate("document.querySelector('#blk-kf-ex1').nextElementSibling.id")
    card = page.text_content(".gp-card")
    check(f"{tag}: Example 4.9 kept; the database question follows it as additional practice", "Example 4.9" in ex and nxt == "blk-gp-d8c6cfe4"
          and "Additional practice" in card and "not a textbook example" in card)
    check(f"{tag}: entry point 'Solve with me'", page.text_content(".gp-solve").strip() == "Solve with me")
    # the ordinary worked solution, inline in the note
    tap(page, ".gp-card [data-gp-worked]")
    w = page.text_content(".gp-worked")
    check(f"{tag}: ordinary worked solution still available in the note", page.is_visible(".gp-worked") and "64" in w and "2.24" in w and "two decimal places" in w)
    tap(page, ".gp-card [data-gp-worked]")
    check(f"{tag}: worked solution closes again", not page.is_visible(".gp-worked"))

    top0, y0 = card_top(page), page.evaluate("scrollY")
    tap(page, ".gp-solve")
    page.wait_for_selector(".gs-panel[open] #gd-task-title")
    page.wait_for_timeout(250)
    p = panel(page)
    if width >= 1000:
        check(f"{tag}: opens beside the notes (non-modal panel)", p["open"] and p["side"] and not p["modal"], str(p))
        right = page.evaluate("Math.round(document.querySelector('.gp-card').getBoundingClientRect().right)")
        check(f"{tag}: the practice card stays in view, clear of the panel, at the same height", right <= p["left"] and abs(card_top(page) - top0) <= 2,
              f"card right {right}, panel left {p['left']}, moved {card_top(page) - top0}")
    else:
        check(f"{tag}: opens full screen (modal)", p["open"] and p["modal"] and p["width"] == width, str(p))
    check(f"{tag}: focus moves into the panel, to the step title", p["focusInside"] and page.evaluate("document.activeElement.id") == "gd-task-title")
    check(f"{tag}: one panel, nothing stacked on it", p["dialogs"] == 1)
    shot(page, f"{tag}-1-open")

    # the activity's own confirmations are inline, not a popup over the panel; Escape closes them first
    tap(page, in_panel(page, "[data-act='solution']"))
    pos = page.evaluate("getComputedStyle(document.querySelector('.gs-panel #gd-pop')).position")
    check(f"{tag}: 'Worked solution' confirmation is inline in the panel", page.is_visible(in_panel(page, "#gd-pop")) and pos == "static" and panel(page)["dialogs"] == 1, pos)
    page.keyboard.press("Escape")
    page.wait_for_timeout(150)
    check(f"{tag}: Escape closes the confirmation, the panel stays", not page.is_visible(in_panel(page, "#gd-pop")) and panel(page)["open"])

    # step 1 and the normal reaction, then close mid-way
    for k in DATA:
        tap(page, in_panel(page, f"[data-card='{k}']"))
        tap(page, in_panel(page, f"[data-slot='{k}']"))
    tap(page, in_panel(page, "[data-act='check-match']"))
    tap(page, in_panel(page, "[data-act='next']"))
    if width <= 600:
        b = page.query_selector(".gs-panel .gd-diagram [data-act='fig']")
        check(f"{tag}: phone: diagram collapsed at first, 'Show diagram' visible", page.query_selector(".gs-panel #gd-fig svg") is None
              and b.is_visible() and b.text_content() == "Show diagram")
        tap(page, ".gs-panel .gd-diagram [data-act='fig']")
    figN = page.evaluate("[...document.querySelectorAll('.gs-panel #gd-fig svg text')].map(t => t.textContent).join(' | ')")
    check(f"{tag}: the step's diagram is in the panel, N still unknown, angle marked", "N = ?" in figN and "64" not in figN and "θ = 37°" in figN, figN)
    check(f"{tag}: no sliders or value controls in the panel", page.locator(".gs-panel input[type=range], .gs-panel .fl-panel, .gs-panel .fig-controls").count() == 0)
    num(page, "64")
    tap(page, in_panel(page, "[data-act='next']"))
    check(f"{tag}: on the friction step", step_title(page).startswith("Find the friction"))
    check(f"{tag}: no sideways scroll in the panel", not panel(page)["sideways"])
    shot(page, f"{tag}-2-friction")
    close(page, "button")
    p = panel(page)
    check(f"{tag}: 'Back to notes' closes the panel", not p["open"] and not page.evaluate("document.body.classList.contains('gs-open')"))
    check(f"{tag}: the notes are where they were", abs(card_top(page) - top0) <= 2 and abs(page.evaluate("scrollY") - y0) <= 2,
          f"card moved {card_top(page) - top0}, scroll {page.evaluate('scrollY') - y0}")
    check(f"{tag}: focus back on the card's button", page.evaluate("document.activeElement.classList.contains('gp-solve')"))
    check(f"{tag}: the card says where the student is", page.text_content(".gp-solve").strip() == "Continue solving" and "step 3 of 4" in where(page), where(page))
    shot(page, f"{tag}-3-closed")

    # reopen: the same place, with the work done so far
    tap(page, ".gp-solve")
    page.wait_for_selector(".gs-panel[open] #gd-task-title")
    check(f"{tag}: reopening continues at the same step", step_title(page).startswith("Find the friction")
          and "64" in page.text_content(in_panel(page, "#gd-strip")))
    figF = page.evaluate("[...document.querySelectorAll('.gs-panel #gd-fig svg text')].map(t => t.textContent.replace(/\\u200b/g, '')).join(' | ')")
    check(f"{tag}: the diagram now shows N = 64 N, friction still unknown", "N = 64 N" in figF and "f_k = ?" in figF.replace("fk", "f_k"), figF)
    close(page, "escape")
    check(f"{tag}: Escape closes the panel; the notes stay put", not panel(page)["open"] and abs(card_top(page) - top0) <= 2, f"card moved {card_top(page) - top0}")

    # a reload resumes from this browser's copy
    page.reload()
    page.wait_for_selector(".gp-card .gp-solve")
    page.wait_for_function("document.querySelector('.gp-solve').textContent.trim() === 'Continue solving'", timeout=5000)
    check(f"{tag}: after a reload the card still says step 3", "step 3 of 4" in where(page), where(page))
    page.evaluate("document.querySelector('.gp-card').scrollIntoView({block: 'center', behavior: 'instant'})")
    tap(page, ".gp-solve")
    page.wait_for_selector(".gs-panel[open] #gd-task-title")
    check(f"{tag}: after a reload the activity resumes at the friction step", step_title(page).startswith("Find the friction"))

    # Back (phone gesture or browser button) closes the solving view and stays in the notes
    path0 = page.evaluate("location.pathname + location.search")
    close(page, "back")
    check(f"{tag}: Back closes the panel and stays on the notes", not panel(page)["open"] and page.evaluate("location.pathname + location.search") == path0
          and page.is_visible(".gp-card"))

    # finish
    tap(page, ".gp-solve")
    page.wait_for_selector(".gs-panel[open] #gd-task-title")
    num(page, "25.6")
    num(page, "22.4")
    tap(page, in_panel(page, "[data-act='next']"))
    num(page, "2.2")
    t = fb(page)
    check(f"{tag}: 2.2 not precise enough; two decimal places asked", "Not precise enough" in t and "two decimal places" in t and "significant" not in t, t)
    num(page, "2.24")
    tap(page, in_panel(page, "[data-act='next']"))
    t = page.text_content(in_panel(page, "#gd-task"))
    check(f"{tag}: finished: full solution with the diagram, all values", "Finished" in t and "option A" in t
          and page.query_selector(".gs-panel #gd-fig svg") is not None)
    shot(page, f"{tag}-4-finished")
    close(page, "button")
    check(f"{tag}: the card says it is solved", page.text_content(".gp-solve").strip() == "Review my solution" and "Solved" in where(page), where(page))

    # "Clear my practice data" in the notes also clears the guided attempt
    page.once("dialog", lambda d: (page.__setattr__("confirm_text", d.message), d.accept()))
    page.click("#ctl-reset")
    page.wait_for_function("document.querySelector('.gp-solve') && document.querySelector('.gp-solve').textContent.trim() === 'Solve with me'", timeout=5000)
    gone = page.evaluate("!Object.keys(localStorage).some(k => k.includes('guided'))")
    check(f"{tag}: clearing practice data clears the guided progress (and says so)", gone and where(page) == "" and "guided-solving progress" in getattr(page, "confirm_text", ""))
    page.evaluate("document.querySelector('.gp-card').scrollIntoView({block: 'center', behavior: 'instant'})")
    tap(page, ".gp-solve")
    page.wait_for_selector(".gs-panel[open] #gd-task-title")
    check(f"{tag}: after clearing, the activity starts again at step 1", step_title(page).startswith("Match the data"))
    close(page, "button")

    if width == 820:
        # turning the tablet: the open panel becomes a side panel, same state
        tap(page, ".gp-solve")
        page.wait_for_selector(".gs-panel[open] #gd-task-title")
        page.set_viewport_size({"width": 1180, "height": 820})
        page.wait_for_timeout(300)
        p = panel(page)
        check(f"{tag}: turned to landscape: the same panel, now beside the notes", p["open"] and p["side"] and not p["modal"]
              and step_title(page).startswith("Match the data"), str(p))
        close(page, "button")

    check(f"{tag}: no sideways page scroll", page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"))
    check(f"{tag}: no write, API or database request", not page.seen, "; ".join(page.seen))
    check(f"{tag}: no script errors or failed loads", not page.errors, "; ".join(page.errors[:4]))
    page.context.close()


with sync_playwright() as pw:
    b = pw.chromium.launch()
    for w, h, tag in [(1280, 800, "laptop"), (820, 1180, "tablet"), (390, 844, "phone")]:
        run(b, w, h, tag)
    b.close()

print(f"{sum(results)}/{len(results)} checks pass")
sys.exit(0 if all(results) else 1)
