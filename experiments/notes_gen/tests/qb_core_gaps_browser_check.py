"""Exercise all five gap variants, including wrong answers, retries and SVG drawing."""
import unittest,json,os
from pathlib import Path
import qb_attempt_browser_check as common
class CoreGapChecks(common.AttemptBrowserChecks):
 def setUp(self):
  super().setUp()
  katex=os.environ.get('QB_KATEX_DIR')
  if katex:
   self.page.route('https://cdn.jsdelivr.net/npm/katex@0.16.8/dist/**',lambda route: route.fulfill(path=str(Path(katex)/route.request.url.split('/dist/')[1])) if route.request.url.split('/dist/')[1].endswith(('.js','.css','.woff2')) else route.abort())

 def test_all_formats_wrong_then_correct(self):
  for name in ['position_function','trajectory_equation','graphical_addition']:
   pool=json.loads((common.POOLS/f'phys11.mip.{name}.v1.json').read_text())['instances']
   for variant in sorted({i['variant'] for i in pool}):
    i=next(i for i in pool if i['variant']==variant)
    with self.subTest(variant=variant):
     self.page.set_viewport_size({'width':390,'height':820});self.open(i);self.fill_correct(i);parts=common.answer_parts(i);p=parts[-1]
     inp=self.page.locator(f'form[data-pid="{p["id"]}"] input');inp.fill('99999');self.submit();self.assertFalse(self.record()['first_attempt_correct'])
     dp=p['precision'].get('dp');inp.fill(f"{p['value']:.{dp}f}" if dp is not None else str(p['value']));self.submit();self.assertEqual(self.record()['status'],'completed')
     if i.get('figure'):
      self.assertGreater(self.page.locator('#qbp-act svg').count(),0)
      self.assertEqual(self.page.locator('[data-figpart="qb-vector-construction:resultant"]').count(),0)
      self.assertIn('arrow',i['check_parts'])
      self.page.locator('#qbp-act').screenshot(path=f'/workspace/work/core-{variant}.png')
 def test_guided_hints_are_optional(self):
  for name in ['position_function','trajectory_equation','graphical_addition']:
   i=common.instance(f'phys11.mip.{name}.v1.json');self.open(i,'guided');p=i['steps'][0]['parts'][0]
   self.assertEqual(self.page.locator('#qbp-act .gd-hint').count(),0)
   self.page.locator(f'[data-act="hint"][data-pid="{p["id"]}"]').click();self.assertEqual(self.record()['parts'][p['id']]['hints'],1)
if __name__=='__main__':
 suite=unittest.TestSuite(CoreGapChecks(n) for n in ['test_all_formats_wrong_then_correct','test_guided_hints_are_optional'])
 result=unittest.TextTestRunner().run(suite);raise SystemExit(not result.wasSuccessful())
