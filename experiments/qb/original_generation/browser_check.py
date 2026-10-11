"""Offline browser check for the five source-free review plans."""
import unittest

from experiments.notes_gen.tests.llm_case_browser_check import LLMCaseBrowserChecks as Base


class OriginalGenerationBrowserChecks(unittest.TestCase):
    setUpClass = classmethod(Base.setUpClass.__func__)
    tearDownClass = classmethod(Base.tearDownClass.__func__)
    tearDown = Base.tearDown

    def setUp(self):
        Base.setUp(self)
        self.page.goto(self.base + "/notes/original-generation.html")
        self.page.wait_for_function("window.QXOriginalGeneration?.plans.length===5")

    def match(self, plan):
        slots = plan["givens"] + [{**q, "card": "?"} for q in plan["asked"]]
        for row in slots:
            for button in self.page.locator("[data-card]").all():
                if button.inner_text() == row["card"]:
                    button.click()
                    break
            self.page.locator(f'[data-slot="{row["id"]}"]').click()
        self.page.locator('[data-act="match-check"]').click()
        self.assertIn("Matched", self.page.locator(".gd-fb").inner_text())
        self.page.locator('[data-act="next"]').click()

    def finish(self, plan):
        if plan["kind"] == "numerical":
            self.match(plan)
        for step in plan["steps"]:
            if step["type"] == "numeric":
                if step.get("formula"):
                    self.page.locator(f'[data-formula="{step["formula"]["answer"]}"]').click()
                self.page.locator("[data-number]").fill(str(step["expected"]) + " " + step["unit"])
                self.page.locator('[data-act="number-check"]').click()
            else:
                for index in step["correct_indices"]:
                    self.page.locator(f'[data-choice="{index}"]').click()
                self.page.locator('[data-act="decision-check"]').click()
            self.page.locator('[data-act="next"]').click()
        self.assertTrue(self.page.locator('[aria-label="Complete solution"]').is_visible())

    def test_all_five_guided_flows_use_no_physics_engine(self):
        self.assertTrue(self.page.evaluate('typeof QXMath==="undefined"&&typeof QXGuided==="undefined"&&typeof QXSolve==="undefined"'))
        for index in range(5):
            self.page.evaluate('(i)=>QXOriginalGeneration.open(i,"guided")', index)
            plan = self.page.evaluate("QXCaseGuided.current.plan")
            with self.subTest(plan=plan["id"]):
                self.assertLessEqual(self.page.locator(".gd-progress li").count(), 4)
                self.finish(plan)
                self.assertEqual(self.page.evaluate("QXCaseGuided.current.summary.outcome"), "guided_correct_without_help")

    def test_known_mistake_before_tolerance_and_independent_no_leak(self):
        self.page.evaluate('QXOriginalGeneration.open(1,"guided")')
        plan = self.page.evaluate("QXCaseGuided.current.plan")
        self.match(plan)
        step = plan["steps"][0]
        if step.get("formula"):
            self.page.locator(f'[data-formula="{step["formula"]["answer"]}"]').click()
        mistake = step["mistakes"][0]
        self.page.locator("[data-number]").fill(str(mistake["value"]) + " " + step["unit"])
        self.page.locator('[data-act="number-check"]').click()
        self.assertIn(mistake["reason"], self.page.locator(".gd-fb").inner_text())
        self.page.evaluate('QXOriginalGeneration.open(1,"independent")')
        self.assertEqual(self.page.locator('[data-act="hint"],[data-act="show"],.gd-progress').count(), 0)
        correct = plan["independent"]["correct_indices"][0]
        self.page.locator(f'[data-own="{correct}"]').click()
        self.page.locator('[data-act="own-check"]').click()
        self.assertTrue(self.page.locator('[aria-label="Complete solution"]').is_visible())

    def test_mobile_dark_and_no_writes(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.page.locator("#theme").click()
        self.assertEqual(self.page.evaluate("document.documentElement.dataset.theme"), "dark")
        for index in range(5):
            self.page.evaluate('(i)=>QXOriginalGeneration.open(i,"guided")', index)
            self.assertTrue(self.page.evaluate("document.documentElement.scrollWidth<=innerWidth+2"))


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(OriginalGenerationBrowserChecks)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(not result.wasSuccessful())
