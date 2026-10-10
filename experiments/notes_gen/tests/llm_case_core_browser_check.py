"""Offline core flows: one guided case per variant, every decision, adversarial replies."""
import os,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import llm_case_browser_check as base
class CoreBrowserChecks(unittest.TestCase):
 setUpClass=classmethod(base.LLMCaseBrowserChecks.setUpClass.__func__)
 tearDownClass=classmethod(base.LLMCaseBrowserChecks.tearDownClass.__func__)
 setUp=base.LLMCaseBrowserChecks.setUp
 tearDown=base.LLMCaseBrowserChecks.tearDown
 index=base.LLMCaseBrowserChecks.index
 step_through=base.LLMCaseBrowserChecks.step_through
 def decision(self,family,item=None,mode='guided'):
  index=self.index(family,item);self.page.evaluate('(x)=>QXCasePilot.open(x[0],x[1])',[index,mode]);return self.page.evaluate('QXCasePilot.current.instance')
 def guided_decision(self,index,wrong=False,show=False):
  self.page.evaluate('(k)=>QXCasePilot.open(k,"guided")',index);i=self.page.evaluate('QXCasePilot.current.instance')
  for k,m in enumerate(i['flow']['moves']):
   sec=self.page.locator(f'#activity section[data-i="{k}"]')
   self.assertTrue(sec.is_visible())
   if m.get('asked'):
    self.assertFalse(sec.locator('.sv-body').is_visible());a=m['ask']
    if a.get('multi'):
     if wrong:
      sec.locator('[data-multi-check]').click();self.assertNotIn('right',sec.inner_text().lower());self.assertFalse(sec.locator('.sv-body').is_visible())
      sec.locator('[data-multi-check]').click()
      if show:sec.locator('[data-multi-show]').click()
     if not show:
      for j in a['correct_indices']:sec.locator(f'.sv-choice[data-k="{j}"]').click()
      sec.locator('[data-multi-check]').click()
    else:sec.locator(f'.sv-choice[data-k="{a["answer"]}"]').click()
    self.assertTrue(sec.locator('.sv-body').is_visible())
   if k<len(i['flow']['moves'])-1:self.page.locator('#activity [data-next]').click()
  return self.page.evaluate('QXCasePilot.records.at(-1)')
 def test_every_numeric_variant_and_no_physics_engine(self):
  self.assertTrue(self.page.evaluate('typeof QXMath==="undefined" && typeof QXSolve==="undefined"'))
  indices=self.page.evaluate('QXCasePilot.instances.map((i,k)=>({i,k})).filter(x=>x.i.family.id.startsWith("core_")&&x.i.kind!=="decision"&&x.i.case.id==="c1").map(x=>x.k)')
  self.assertEqual(len(indices),24)
  for index in indices:
   with self.subTest(index=index):self.assertEqual(self.step_through(index,wrong=True,hint=True)['outcome'],'completed_with_help_or_retries')
 def test_all_decision_guided_flows(self):
  indices=self.page.evaluate('QXCasePilot.instances.map((i,k)=>({i,k})).filter(x=>x.i.kind==="decision").map(x=>x.k)')
  self.assertEqual(len(indices),25)
  for index in indices:
   with self.subTest(index=index):self.assertEqual(self.guided_decision(index)['outcome'],'guided_correct_without_help')
 def test_multicorrect_retry_and_show_are_not_independent(self):
  idx=self.index('core_vector_reasoning','perpendicular')
  record=self.guided_decision(idx,wrong=True,show=True);self.assertEqual(record['outcome'],'completed_with_worked_steps');self.assertEqual(record['worked_steps'],1)
 def test_independent_decision_neutral_feedback_and_per_part_history(self):
  i=self.decision('core_motion_reasoning','projectile2','independent')
  first=i['decisions'][0];self.page.locator(f'[data-decision="0"] [data-pick="{first["correct_indices"][0]}"]').click()
  self.page.locator('[data-decisions-check]').click();text=self.page.locator('.sv-stage .sv-fb').inner_text();self.assertNotIn('gravity',text.lower());self.assertEqual(self.page.locator('.sv-stage .right').count(),0);self.assertEqual(self.page.evaluate('QXCasePilot.records.length'),0)
  for k,a in enumerate(i['decisions']):
   for j in a['correct_indices']:self.page.locator(f'[data-decision="{k}"] [data-pick="{j}"]').click()
  self.page.locator('[data-decisions-check]').click();r=self.page.evaluate('QXCasePilot.records.at(-1)');self.assertEqual(r['first_try'],1);self.assertEqual([x['misses'] for x in r['responses']],[0,1,1]);self.assertEqual(r['llm_calls'],0)
 def test_independent_multi_requires_all_choices(self):
  i=self.decision('core_vector_reasoning','perpendicular','independent');a=i['decisions'][0]
  j=a['correct_indices'][0];self.page.locator(f'[data-pick="{j}"]').click();self.page.locator('[data-decisions-check]').click();self.assertEqual(self.page.evaluate('QXCasePilot.records.length'),0)
  self.page.locator(f'[data-pick="{a["correct_indices"][1]}"]').click();self.page.locator('[data-decisions-check]').click();r=self.page.evaluate('QXCasePilot.records.at(-1)');self.assertEqual(r['outcome'],'completed_with_help_or_retries');self.assertEqual(r['responses'][0]['misses'],1)
 def test_decision_help_and_saved_snapshot(self):
  i=self.decision('core_feasibility','range1','independent');self.page.locator('[data-decisions-check]').click();self.page.locator('[data-guided]').click();self.assertEqual(self.page.evaluate('QXCasePilot.records.at(-1).outcome'),'help_requested');self.assertEqual(self.page.evaluate('QXCasePilot.records.at(-1).responses[0].misses'),1)
  index=self.index('core_feasibility','range1');self.guided_decision(index);before=self.page.evaluate('QXCasePilot.current.instance.flow');self.page.locator('[data-reopen="1"]').click();self.assertEqual(self.page.evaluate('QXCasePilot.current.instance.flow'),before)
 def test_graph_and_four_decimal_inverse_units(self):
  self.page.set_viewport_size({'width':390,'height':844});index=self.index('core_velocity_graph','c1','height');self.step_through(index);self.assertEqual(self.page.locator('#activity svg').count(),1);self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
  index=self.index('core_trajectory','c1','coefficients');self.page.evaluate('(i)=>QXCasePilot.open(i,"independent")',index);i=self.page.evaluate('QXCasePilot.current.instance');self.page.locator('[data-target="p"]').fill('0.6');options=self.page.locator('[data-final]');value=f'{i["values"]["z"]:.4f}';k=next(k for k,s in enumerate(options.all_text_contents()) if s.split()[0]==value);options.nth(k).click();self.page.locator('[data-independent-check]').click();self.assertEqual(self.page.evaluate('QXCasePilot.records.at(-1).outcome'),'independent_correct')
 def test_owner_review_export_and_mobile_layout(self):
  self.page.set_viewport_size({'width':390,'height':844});self.page.goto(self.base+'/notes/llm-case-core-review.html');self.page.wait_for_selector('#review details')
  self.assertEqual(self.page.locator('#review details').count(),97);self.assertIn('97 original core questions',self.page.locator('#summary').inner_text())
  card=self.page.locator('#review details').filter(has=self.page.locator('summary',has_text='Read vector constructions / parallelogram1')).first
  card.locator('summary').click();self.assertEqual(card.locator('.figure svg').count(),1);card.locator('select').select_option('change')
  self.assertTrue(self.page.evaluate('Object.values(JSON.parse(localStorage.getItem("qx-case-core-review.v1"))).some(x=>x.decision==="change")'))
  with self.page.expect_download() as download:self.page.locator('#export').click()
  self.assertEqual(download.value.suggested_filename,'chapter3-core-review.json')
  self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
  folder=Path(os.environ.get('QB_SCREENSHOT_DIR','/tmp/qb-core-screenshots'));folder.mkdir(parents=True,exist_ok=True)
  self.page.screenshot(path=str(folder/'review-mobile.png'));card.screenshot(path=str(folder/'review-parallelogram.png'))
 def test_core_missing_falls_back_to_original(self):
  self.page.route('**/core-bank.json',lambda route:route.fulfill(status=404,body='{}'));self.page.reload();self.page.wait_for_function('window.QXCasePilot && QXCasePilot.instances.length===27');self.assertEqual(self.page.locator('#families article').count(),6)
if __name__=='__main__':unittest.main()
