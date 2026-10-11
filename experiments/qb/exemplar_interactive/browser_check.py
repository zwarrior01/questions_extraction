"""Offline browser smoke: supplied data, no paid/network APIs or physics engine."""
import json
import os
import unittest
from experiments.notes_gen.tests.llm_case_browser_check import LLMCaseBrowserChecks as Base

class ExemplarBrowserChecks(unittest.TestCase):
    setUpClass = classmethod(Base.setUpClass.__func__)
    tearDownClass = classmethod(Base.tearDownClass.__func__)
    tearDown = Base.tearDown
    # Reuse server/CDN interception helpers but not the older bank's test cases.
    def setUp(self):
        Base.setUp(self)
        self.page.goto(self.base+'/notes/exemplar-interactive.html')
        self.page.wait_for_function('window.QXExemplarSmoke && QXExemplarSmoke.plans.length===3')
    def match(self):
        self.page.locator('[data-act="hint"]').click()
        self.page.locator('[data-act="show"]').click()
        self.page.locator('[data-act="use"]').click()
    def test_numeric_wrong_reveal_units_and_full_solution(self):
        self.match()
        inp=self.page.locator('[data-number]')
        for value in ('9999','9998'):
            inp.fill(value);self.page.locator('[data-act="number-check"]').click()
        self.page.locator('[data-act="show"]').click()
        self.assertIn('2400',self.page.locator('.gd-worked').inner_text())
        self.page.locator('[data-act="use"]').click()
        self.page.locator('[data-number]').fill('0.008 m/s')
        self.page.locator('[data-act="number-check"]').click()
        self.assertIn('kilometres',self.page.locator('.gd-fb').inner_text())
        self.page.locator('[data-number]').fill('8 m/s')
        self.page.locator('[data-act="number-check"]').click()
        self.page.locator('[data-act="next"]').click()
        self.assertTrue(self.page.locator('[aria-label="Complete solution"]').is_visible())
        self.assertIn('Units and Measurement',self.page.locator('.gd-crumbs').inner_text())
        self.page.locator('.cg-attempts summary').click()
        self.page.locator('[data-reopen="0"]').click()
        self.assertTrue(self.page.locator('[aria-label="Complete solution"]').is_visible())
    def test_decision_retry_and_independent_submission(self):
        self.page.evaluate('QXExemplarSmoke.open(2)')
        self.page.locator('[data-choice="1"]').click()
        self.assertIn('momentum',self.page.locator('.gd-fb').inner_text())
        self.page.locator('[data-choice="0"]').click()
        self.page.locator('[data-act="next"]').click()
        self.assertTrue(self.page.locator('[aria-label="Complete solution"]').is_visible())
        self.page.evaluate('QXExemplarSmoke.open(0,"independent")')
        self.page.locator('[data-own="0"]').click();self.page.locator('[data-act="own-check"]').click()
        self.assertFalse(self.page.locator('[aria-label="Complete solution"]').count())
        self.page.locator('[data-own="1"]').click();self.page.locator('[data-act="own-check"]').click()
        self.assertTrue(self.page.locator('[aria-label="Complete solution"]').is_visible())
    def test_all_plans_mobile_dark_no_physics(self):
        self.page.set_viewport_size({'width':390,'height':844})
        self.page.locator('#theme').click()
        self.assertEqual(self.page.evaluate('document.documentElement.dataset.theme'),'dark')
        for k in range(3):
            self.page.evaluate('(k)=>QXExemplarSmoke.open(k)',k)
            if k<2:
                self.match()
                for s in self.page.evaluate('QXExemplarSmoke.plans['+str(k)+'].steps'):
                    self.page.locator('[data-number]').fill(str(s['expected']))
                    self.page.locator('[data-act="number-check"]').click()
                    self.assertTrue(self.page.locator('[data-number]').is_disabled(), self.page.locator('.gd-fb').inner_text())
                    self.page.locator('[data-act="next"]').click()
            else:
                self.page.locator('[data-choice="0"]').click();self.page.locator('[data-act="next"]').click()
            self.assertTrue(self.page.locator('[aria-label="Complete solution"]').is_visible())
            self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
        self.assertTrue(self.page.evaluate('typeof QXMath === "undefined" && typeof QXSolve === "undefined"'))
        self.assertEqual(self.page.locator('.katex-error').count(),0)

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(ExemplarBrowserChecks)
    result=unittest.TextTestRunner(verbosity=1).run(suite)
    raise SystemExit(not result.wasSuccessful())
