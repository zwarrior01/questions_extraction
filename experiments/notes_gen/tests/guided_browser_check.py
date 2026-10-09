"""The guided-solve prototype (notes/solve-guided.html) in a real browser, against a running static preview of
frontend/ (no backend, nothing saved): four steps (match the data, normal reaction, friction and resultant,
acceleration) for a student who answers correctly, one who slips and needs hints and a worked step, the optional help,
the worked-solution button and starting again with less help, at phone, tablet and laptop widths.

Not collected by pytest (it needs Playwright, Chromium and a server):
    python -m http.server 8014 --bind 127.0.0.1 --directory frontend
    python experiments/notes_gen/tests/guided_browser_check.py [http://127.0.0.1:8014] [--shots <dir>]
Prints one line per check and exits 1 if any fails.
"""
import re
import sys

from playwright.sync_api import sync_playwright

BASE = next((a for a in sys.argv[1:] if a.startswith("http")), "http://127.0.0.1:8014").rstrip("/")
SHOTS = sys.argv[sys.argv.index("--shots") + 1] if "--shots" in sys.argv else None
QID = "d8c6cfe4-1b2a-4ac8-aee3-912ac3db9f64"
URL = f"{BASE}/notes/solve-guided.html?q={QID}"
DATA = ["m", "mu", "F", "th", "sin", "cos", "g", "a"]
results = []


def check(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}{f'  ({detail})' if detail else ''}", flush=True)


def shot(page, name):
    if SHOTS:
        page.screenshot(path=f"{SHOTS}/{name}.png", full_page=True)


def open_page(browser, width, height=900):
    touch = width < 900
    page = browser.new_page(viewport={"width": width, "height": height}, has_touch=touch, is_mobile=width < 500)
    page.touch = touch
    page.seen, page.errors = [], []
    # anything that would write, or reach an API or the database: a static preview must never do either
    page.on("request", lambda r: page.seen.append(f"{r.method} {r.url}") if r.method != "GET" or "/api/" in r.url or "supabase" in r.url else None)
    page.on("pageerror", lambda e: page.errors.append(str(e)))
    page.goto(URL)
    page.wait_for_selector("#gd-task-title")
    page.wait_for_function("document.querySelector('.katex') !== null")
    return page


def task(page):
    return page.text_content("#gd-task")   # DOM text: innerText would give the CSS-uppercased labels


def fb(page):
    el = page.query_selector("#gd-fb")
    return el.text_content() if el else ""


def title(page):
    return page.inner_text("#gd-task-title")


def tap(page, sel):
    (page.tap if page.touch else page.click)(sel)


def put(page, card, slot, slot_first=False):
    if slot_first:
        tap(page, f"[data-slot='{slot}']")
        tap(page, f"[data-card='{card}']")
    else:
        tap(page, f"[data-card='{card}']")
        tap(page, f"[data-slot='{slot}']")


def num(page, value):
    sel = ".gd-in:not([disabled])"
    page.fill(sel, value)
    page.press(sel, "Enter")


def nxt(page):
    tap(page, "[data-act='next']")


def page_text(page):
    return page.evaluate("document.body.innerText")


def no_sideways_scroll(page):
    return page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")


def unit_beside_input(page):
    a = page.query_selector(".gd-in:not([disabled])").bounding_box()
    u = page.query_selector(".gd-in:not([disabled]) + .gd-unit").bounding_box()
    return abs((a["y"] + a["height"] / 2) - (u["y"] + u["height"] / 2)) < 6 and 0 <= u["x"] - (a["x"] + a["width"]) < 30


def figure_info(page):
    return page.evaluate("""() => { const svg = document.querySelector('#gd-fig svg'); if (!svg) return null;
        const k = svg.getBoundingClientRect().width / svg.viewBox.baseVal.width, box = svg.closest('.gd-task, .gd') .getBoundingClientRect();
        const r = svg.getBoundingClientRect();
        return { texts: [...svg.querySelectorAll('text')].map(t => t.textContent.replace(/\u200b/g, '')),
                 min: Math.min(...[...svg.querySelectorAll('text')].map(t => +t.getAttribute('font-size') * k)),
                 lit: svg.querySelectorAll('.gd-lit').length, ranges: document.querySelectorAll('.gd input[type=range], .gd .fl-panel').length,
                 fits: r.left >= box.left - 1 && r.right <= box.right + 1, label: svg.getAttribute('aria-label') }; }""")


def correct_student(browser, width, tag):
    page = open_page(browser, width)
    check(f"{tag}: four steps, step 1 is matching", page.locator(".gd-progress li").count() == 4 and title(page).startswith("Match the data"))
    check(f"{tag}: one task on screen; step 1 has no diagram", page.locator(".gd-task").count() == 1 and page.query_selector(".gd-fig svg") is None)
    shot(page, f"{tag}-1-match")
    leaks = []

    def guard(where, *later):
        text = page_text(page)
        leaks.extend(f"{x} at {where}" for x in later if re.search(rf"(?<![\d.]){re.escape(x)}(?![\d])", text))

    guard("start", "64", "25.6", "22.4", "2.24")
    for i, k in enumerate(DATA):
        put(page, k, k, slot_first=(i % 2 == 1))   # both ways of placing a card
    tap(page, "[data-act='check-match']")
    check(f"{tag}: all data matched", "All matched" in fb(page))
    check(f"{tag}: matched data listed under the question, with a = ?", page.is_visible("#gd-strip") and "?" in page.inner_text("#gd-strip"))
    nxt(page)
    check(f"{tag}: unit beside the input", unit_beside_input(page) and page.inner_text(".gd-in:not([disabled]) + .gd-unit") == "N")
    guard("normal reaction", "64", "25.6", "22.4", "2.24")
    if width <= 600:
        btn = page.query_selector(".gd-diagram [data-act='fig']")
        check(f"{tag}: phone: diagram starts collapsed, 'Show diagram' visible", figure_info(page) is None and btn and btn.is_visible()
              and btn.text_content() == "Show diagram" and btn.get_attribute("aria-expanded") == "false")
        tap(page, ".gd-diagram [data-act='fig']")
    fig = figure_info(page)
    check(f"{tag}: diagram on the step: N = ?, vertical forces lit, no sliders", fig and "N = ?" in fig["texts"] and fig["lit"] >= 2 and fig["ranges"] == 0, str(fig))
    check(f"{tag}: the stated angle is marked: θ = 37°", fig and "θ = 37°" in fig["texts"], str(fig and fig["texts"]))
    check(f"{tag}: diagram labels readable (at least 12 px)", fig and fig["min"] >= 12, str(fig and fig["min"]))
    check(f"{tag}: diagram fits the panel width", fig and fig["fits"], str(fig))
    num(page, "64")
    check(f"{tag}: N = 64 N accepted", fb(page).startswith("Correct"))
    nxt(page)
    guard("friction", "25.6", "22.4", "2.24")
    check(f"{tag}: the diagram choice is kept on the next step", figure_info(page) is not None)
    num(page, "25.6")
    check(f"{tag}: f_k accepted, resultant asked next in the same step", fb(page).startswith("Correct") and page.locator(".gd-in:not([disabled])").count() == 1)
    guard("resultant", "22.4", "2.24")
    num(page, "22.4 N")
    nxt(page)
    guard("acceleration", "2.24")
    check(f"{tag}: unit m/s² beside the last input", unit_beside_input(page) and page.inner_text(".gd-in:not([disabled]) + .gd-unit") == "m/s²")
    shot(page, f"{tag}-4-acceleration")
    num(page, "2.24")
    check(f"{tag}: a = 2.24 m/s² accepted", fb(page).startswith("Correct"))
    nxt(page)
    t = task(page)
    check(f"{tag}: full solution with the stored option", "2.24" in t and "option A" in t)
    check(f"{tag}: attempt summary: all first try", t.count("first try") == 4, t[t.find("Your attempt"):][:300])
    check(f"{tag}: no later number shown early", not leaks, "; ".join(leaks))
    check(f"{tag}: no sideways scroll", no_sideways_scroll(page))
    shot(page, f"{tag}-5-review")
    check(f"{tag}: no write, API or database request", not page.seen, "; ".join(page.seen))
    check(f"{tag}: no script errors", not page.errors, "; ".join(page.errors))
    page.close()


def struggling_student(browser, width=390):
    page = open_page(browser, width, 844)
    # matching with slips: a number in the wrong number slot, a unit mismatch, a value in the unknown's slot
    put(page, "sin", "mu"); put(page, "g", "m"); put(page, "m", "a"); put(page, "a", "g")
    for k in ["F", "th", "cos"]:
        put(page, k, k)
    put(page, "mu", "sin")
    tap(page, "[data-act='check-match']")
    t = fb(page)
    check("match: number slot mix-up named", "0.6" in t and "is not" in t, t)
    check("match: units mismatch explained", "an acceleration" in t and "a mass" in t, t)
    check("match: unknown explained", "what the question asks for" in t and "for the unknown" in t, t)
    check("match: wrong cards back in the tray, right ones kept", page.locator(".gd-tray .gd-card").count() == 5 and page.locator(".gd-slot.ok").count() == 3)
    shot(page, "match-feedback")
    for k in ["m", "mu", "sin", "g", "a"]:
        put(page, k, k)
    tap(page, "[data-act='check-match']")
    nxt(page)
    # optional help on the normal reaction
    tap(page, ".gd-diagram [data-act='fig']")   # phone: collapsed at first
    tap(page, "[data-help='forces']")
    fig = figure_info(page)
    check("help: forces panel lights all four forces on the step's diagram", "kinetic" in page.text_content(".gd-panel") and fig and fig["lit"] == 4 and page.query_selector(".gd-panel svg") is None, str(fig and fig["lit"]))
    shot(page, "help-forces")
    tap(page, "[data-help='split']")
    p = page.text_content(".gd-panel")
    check("help: split panel uses the question's 0.8 and 0.6", "0.8" in p and "0.6" in p and page.query_selector(".gd-panel .gd-fig") is None)
    check("help: split panel lights the pull and its dashed parts", page.query_selector("#gd-fig [data-figpart='gdfig:components'].gd-lit") is not None)
    tap(page, "[data-act='close-help']")
    num(page, "100")
    t = fb(page)
    check("slip: 100 N said to match a slip, not claimed", "matches a common slip" in t and "full weight" in t and "If you did something else" in t, t)
    shot(page, "slip-N-100")
    num(page, "80")
    check("unrecognised value: no diagnosis claimed", "can't tell" in fb(page))
    num(page, "63.89")
    t = fb(page)
    check("63.89 N: supplied-ratio convention, said tentatively, not called a slip or a wrong method", "not the value this exercise expects" in t and "may be" in t
          and "method itself is right" in t and "0.6" in t and "slip" not in t, t)
    num(page, "64")
    nxt(page)
    # friction: two hints, then the worked step, then go on with the worked value
    tap(page, "[data-act='hint']")
    tap(page, "[data-act='hint']")
    check("hints: two, using the N found", "Hint 2" in task(page) and "0.4" in task(page) and "64" in task(page))
    tap(page, "[data-act='worked']")
    check("worked step: shows f_k and offers to go on", "Worked step" in task(page) and "25.6" in task(page) and page.is_visible("[data-act='next']"))
    shot(page, "worked-friction")
    nxt(page)
    check("worked step: resultant asked next, f_k filled", page.input_value("#gd-in-0") == "25.6" and page.query_selector("#gd-in-1:not([disabled])") is not None)
    num(page, "48")
    check("slip: resultant without friction matched", "matches a common slip" in fb(page))
    num(page, "22")
    t = fb(page)
    check("precision: 22 N not precise enough; enter it unrounded", "Not precise enough" in t and "without rounding" in t and "significant" not in t, t)
    num(page, "22.4")
    nxt(page)
    num(page, "2.2")
    t = fb(page)
    check("precision: 2.2 not precise enough; two decimal places asked, not accepted", "Not precise enough: 2.2" in t and "two decimal places" in t and "has one" in t
          and "significant" not in t and page.query_selector("[data-act='next']") is None, t)
    check("precision: two decimal places stated in the step itself", "two decimal places" in page.text_content(".gd-intro"))
    num(page, "0.8")
    check("slip: 0.8 matches the N = mg value", "matches a common slip" in fb(page))
    num(page, "2.236")
    t = fb(page)
    check("2.236 accepted: rounds to 2.24; calculator ratios mentioned tentatively, as a correct method", "Accepted" in t and "rounds to" in t and "two decimal places" in t
          and "may come from" in t and "correct method" in t and page.query_selector("[data-act='next']") is not None, t)
    nxt(page)
    t = task(page)
    check("summary: friction step marked as worked", re.search(r"Friction and resultant\s*worked step shown", t) is not None, t[t.find("Your attempt"):][:400])
    check("summary: optional help listed without counting against", "looked at: show the forces, why split the pull?" in t)
    check("summary: one wrong matching check", re.search(r"Givens\s*1 wrong try", t) is not None)
    check("summary: precision try counted", re.search(r"Acceleration\s*2 wrong tries", t) is not None)
    tap(page, "summary:has-text('Does the answer make sense?')")
    check("deeper reasoning is optional, in the solution", "stays on the floor" in page.inner_text(".gd-more"))

    # start again with less help
    tap(page, "[data-act='again-solo']")
    check("less help: one step, straight to the answer", page.locator(".gd-progress li").count() == 1 and "Step 1 of 1" in task(page) and title(page).startswith("Find the acceleration"))
    check("less help: no data strip, input empty", not page.is_visible("#gd-strip") and page.input_value(".gd-in") == "")
    num(page, "0.8")
    check("less help: slip still matched", "matches a common slip" in fb(page))
    tap(page, "[data-act='hint']")
    check("less help: hint points to the normal reaction", "Start with the normal reaction" in task(page))
    shot(page, "solo-hint")
    tap(page, "[data-act='steps']")
    check("less help → steps: opens at the normal reaction, data shown", title(page).startswith("Find the normal reaction") and page.is_visible("#gd-strip") and page.locator(".gd-progress li").count() == 4)
    tap(page, "[data-act='restart']")
    tap(page, "#gd-pop [data-act='again-guided']")
    check("start again: step 1, all cards back", title(page).startswith("Match the data") and page.locator(".gd-tray .gd-card").count() == 8)
    check("struggling: no sideways scroll", no_sideways_scroll(page))
    check("struggling: no write, API or database request", not page.seen, "; ".join(page.seen))
    check("struggling: no script errors", not page.errors, "; ".join(page.errors))
    page.close()


def worked_solution_button(browser):
    page = open_page(browser, 1280)
    page.click("[data-act='solution']")
    check("worked solution: asks first", page.is_visible("#gd-pop") and "2.24" not in page_text(page))
    page.click("#gd-pop [data-act='close-pop']")
    check("worked solution: Keep working closes it", not page.is_visible("#gd-pop") and title(page).startswith("Match the data"))
    page.click("[data-act='solution']")
    page.click("#gd-pop [data-act='open-solution']")
    check("worked solution: shows the answer", "2.24" in task(page) and "The full solution" in title(page))
    page.click("[data-act='back']")
    check("worked solution: back to the same step", title(page).startswith("Match the data"))
    page.close()


with sync_playwright() as p:
    browser = p.chromium.launch()
    correct_student(browser, 1280, "laptop")
    correct_student(browser, 820, "tablet")
    correct_student(browser, 390, "phone")
    struggling_student(browser)
    worked_solution_button(browser)
    browser.close()

print(f"\n{sum(results)}/{len(results)} checks pass")
sys.exit(0 if all(results) else 1)
