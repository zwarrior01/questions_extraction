"""The separate authoring preview uses the same live step-by-step activity."""
import unittest,json
import qb_attempt_browser_check as common
class AuthoringBrowserChecks(common.AttemptBrowserChecks):
 def test_fresh_retry_and_guided_hint(self):
  self.page.goto(self.base+'/notes/qb-authoring.html');self.page.wait_for_function('window.QXAuthoringPilot && window.QXAuthoringPilot.instances.length===12')
  i=self.page.evaluate('window.QXAuthoringPilot.instances[0]');self.page.locator('[data-i="0"][data-mode="check"]').click()
  self.fill_correct(i);p=common.answer_parts(i)[-1];inp=self.page.locator(f'form[data-pid="{p["id"]}"] input');inp.fill('99');self.submit()
  self.assertFalse(self.record()['first_attempt_correct']);inp.fill(f"{p['value']:.4f}");self.submit();self.assertEqual(self.record()['status'],'completed');self.assertEqual(self.record()['llm_calls'],0)
  self.page.locator('[data-i="1"][data-mode="guided"]').click();i=self.page.evaluate('window.QXAuthoringPilot.instances[1]');p=i['steps'][0]['parts'][0]
  self.assertEqual(self.page.locator('#qbp-act .gd-hint').count(),0);self.page.locator(f'[data-act="hint"][data-pid="{p["id"]}"]').click();self.assertEqual(self.record()['parts'][p['id']]['hints'],1)
if __name__=='__main__':
 suite=unittest.TestSuite([AuthoringBrowserChecks('test_fresh_retry_and_guided_hint')]);r=unittest.TextTestRunner().run(suite);raise SystemExit(not r.wasSuccessful())
