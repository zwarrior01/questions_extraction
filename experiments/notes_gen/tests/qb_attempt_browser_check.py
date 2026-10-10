"""Regression checks for fresh-question feedback and first-attempt records.

Runs the real pilot page in Chromium against a temporary local static server.
No backend, model calls or student data are used.

    python3 experiments/notes_gen/tests/qb_attempt_browser_check.py
    # Optional when Playwright's browser is not installed:
    QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium python3 experiments/notes_gen/tests/qb_attempt_browser_check.py
"""
import functools
import json
import os
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlencode

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
POOLS = ROOT / "frontend/notes/data/qb/instances"


def instance(filename, variant=None):
    rows = json.loads((POOLS / filename).read_text())["instances"]
    return next(i for i in rows if variant is None or i["variant"] == variant)


def answer_parts(inst):
    return [p for s in inst["steps"] for p in s["parts"] if p["id"] in inst["check_parts"]]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


class AttemptBrowserChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = functools.partial(QuietHandler, directory=str(ROOT / "frontend"))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"
        cls.playwright = sync_playwright().start()
        launch = {"headless": True}
        if os.environ.get("QB_CHROMIUM_EXECUTABLE"):
            launch["executable_path"] = os.environ["QB_CHROMIUM_EXECUTABLE"]
        try:
            cls.browser = cls.playwright.chromium.launch(**launch)
        except Exception:
            cls.playwright.stop()
            cls.server.shutdown()
            cls.server.server_close()
            raise
        cls.numeric = instance("phys11.mip.xy_const.v1.json", "velocity")
        cls.choices = instance("phys11.mip.va_dir.v2.json", "projectile")
        cls.multi = instance("phys11.mip.proj_compare.v2.json")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.page = self.browser.new_page()
        self.errors = []
        self.bad_requests = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("request", lambda r: self.bad_requests.append(r.url)
                     if r.method != "GET" or "/api/" in r.url or "supabase" in r.url else None)
        # Fonts and typesetting are unrelated to these interaction checks.
        self.page.route("**/*", lambda route: route.continue_()
                        if route.request.url.startswith(self.base) else route.abort())

    def tearDown(self):
        self.page.close()
        self.assertEqual(self.errors, [])
        self.assertEqual(self.bad_requests, [])

    def open(self, inst, mode="check"):
        self.page.goto(self.base + "/notes/qb-pilot.html?" + urlencode({"i": inst["id"], "mode": mode}))
        self.page.wait_for_selector("#qbp-act .gd-title")

    def pick(self, part, option):
        self.page.locator(f'.qb-opt[data-pid="{part["id"]}"][data-opt="{option["id"]}"]').click()

    def fill_correct(self, inst):
        for p in answer_parts(inst):
            if p["kind"] == "choice":
                for o in p["options"]:
                    if o["correct"]:
                        self.pick(p, o)
            else:
                box = self.page.locator(f'form[data-pid="{p["id"]}"] input')
                if box.is_enabled():
                    dp = p["precision"].get("dp")
                    value = f'{p["value"]:.{dp}f}' if dp is not None else str(p["value"])
                    box.fill(value)

    def submit(self):
        self.page.locator('[data-act="submit"]').click()

    def record(self):
        return self.page.evaluate("QXQBRecords.all().slice(-1)[0]")

    def test_single_choices_are_neutral_until_checked(self):
        for width in (1280, 820, 390):
            with self.subTest(width=width):
                self.page.set_viewport_size({"width": width, "height": 900})
                self.open(self.choices)
                p = answer_parts(self.choices)[0]
                wrong = next(o for o in p["options"] if not o["correct"])
                right = next(o for o in p["options"] if o["correct"])
                for option in (wrong, right, wrong):
                    self.pick(p, option)
                    selected = self.page.locator(f'.qb-opt[data-pid="{p["id"]}"][aria-pressed="true"]')
                    self.assertIn("sel", selected.get_attribute("class").split())
                    self.assertEqual(self.page.locator("#qbp-act .qb-opt.right, #qbp-act .qb-opt.wrong").count(), 0)
                    self.assertEqual(self.page.locator("#qbp-act .gd-fb").count(), 0)
                self.submit()
                self.assertEqual(self.record()["first_attempt_correct"], False)
                self.assertEqual(self.page.locator(f'.qb-opt.wrong[data-pid="{p["id"]}"]').count(), 1)
                self.page.evaluate("QXQBRecords.clear()")

    def test_partial_wrong_number_stays_a_retry_after_reopening(self):
        self.open(self.numeric)
        p = answer_parts(self.numeric)[0]
        self.page.locator(f'form[data-pid="{p["id"]}"] input').fill("9999")
        self.submit()
        before = self.record()
        self.assertEqual(before["first_attempt_correct"], False)
        self.page.reload()
        self.page.wait_for_selector("#qbp-act .gd-title")
        self.assertEqual(self.record()["record_id"], before["record_id"])
        self.fill_correct(self.numeric)
        self.submit()
        after = self.record()
        self.assertEqual(after["first_attempt_correct"], False)
        self.assertEqual(after["outcome"], "success_after_retry")
        self.assertEqual(after["parts"][p["id"]]["first_try"], False)

    def test_partial_wrong_choice_stays_a_retry(self):
        self.open(self.choices)
        p = answer_parts(self.choices)[0]
        self.pick(p, next(o for o in p["options"] if not o["correct"]))
        self.submit()
        self.assertEqual(self.record()["first_attempt_correct"], False)
        self.fill_correct(self.choices)
        self.submit()
        self.assertEqual(self.record()["first_attempt_correct"], False)
        self.assertEqual(self.record()["outcome"], "success_after_retry")

    def test_all_correct_first_submission_is_independent_success(self):
        self.open(self.numeric)
        self.fill_correct(self.numeric)
        self.submit()
        self.assertEqual(self.record()["first_attempt_correct"], True)
        self.assertEqual(self.record()["outcome"], "first_attempt_success")

    def test_partial_correct_response_waits_for_remaining_answers(self):
        self.open(self.numeric)
        p = answer_parts(self.numeric)[0]
        self.page.locator(f'form[data-pid="{p["id"]}"] input').fill(str(p["value"]))
        self.submit()
        self.assertIsNone(self.record()["first_attempt_correct"])
        self.fill_correct(self.numeric)
        self.submit()
        self.assertEqual(self.record()["outcome"], "first_attempt_success")

    def test_saved_attempt_on_retired_version_still_reopens(self):
        old = instance("phys11.mip.va_dir.v1.json", "projectile")
        self.open(old)
        p = answer_parts(old)[0]
        self.pick(p, next(o for o in p["options"] if not o["correct"]))
        self.submit()
        before = self.record()
        self.page.reload()
        self.page.wait_for_selector("#qbp-act .gd-title")
        self.assertEqual(self.record()["record_id"], before["record_id"])
        self.assertEqual(self.record()["template_version"], 1)
        self.fill_correct(old)
        self.submit()
        self.assertEqual(self.record()["first_attempt_correct"], False)
        self.assertEqual(self.record()["outcome"], "success_after_retry")

    def test_empty_submission_is_not_an_attempt(self):
        self.open(self.numeric)
        self.submit()
        self.assertIsNone(self.record()["first_attempt_correct"])
        self.fill_correct(self.numeric)
        self.submit()
        self.assertEqual(self.record()["outcome"], "first_attempt_success")

    def test_help_first_is_assisted_not_independent(self):
        self.open(self.numeric)
        self.page.locator('[data-act="help"]').click()
        self.fill_correct(self.numeric)
        self.submit()
        self.assertIsNone(self.record()["first_attempt_correct"])
        self.assertEqual(self.record()["outcome"], "success_with_help")

    def test_guided_choices_still_give_immediate_feedback(self):
        self.open(self.choices, "guided")
        p = self.choices["steps"][0]["parts"][0]
        self.pick(p, next(o for o in p["options"] if not o["correct"]))
        self.assertEqual(self.page.locator(f'.qb-opt.wrong[data-pid="{p["id"]}"]').count(), 1)
        self.assertEqual(self.record()["parts"][p["id"]]["first_try"], False)

    def test_multiple_choice_selection_is_neutral_then_checked(self):
        self.open(self.multi)
        p = next(p for p in answer_parts(self.multi) if p.get("multi"))
        for o in p["options"]:
            if o["correct"]:
                self.pick(p, o)
        self.assertEqual(self.page.locator("#qbp-act .qb-opt.right, #qbp-act .qb-opt.wrong").count(), 0)
        if any(p["kind"] == "number" for p in answer_parts(self.multi)):
            self.fill_correct(self.multi)
        self.submit()
        self.assertEqual(self.record()["first_attempt_correct"], True)


if __name__ == "__main__":
    unittest.main()
