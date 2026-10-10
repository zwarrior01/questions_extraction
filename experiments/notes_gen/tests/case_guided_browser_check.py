"""Design-A supplied plans: wrong answers, help, saved progress and responsive screenshots."""
import json,os,re,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import llm_case_browser_check as base
ROOT=base.ROOT
class GuidedChecks(unittest.TestCase):
 setUpClass=classmethod(base.LLMCaseBrowserChecks.setUpClass.__func__)
 tearDownClass=classmethod(base.LLMCaseBrowserChecks.tearDownClass.__func__)
 tearDown=base.LLMCaseBrowserChecks.tearDown
 def setUp(self):
  base.LLMCaseBrowserChecks.setUp(self)
  self.page.goto(self.base+'/notes/case-guided.html')
  self.page.wait_for_function('window.QXGuidedPreview?.instances.length===22')
 def open(self,family,case='c1',variant=None,mode='guided'):
  index=self.page.evaluate('(a)=>QXGuidedPreview.instances.findIndex(i=>i.family.id===a[0]&&i.case.id===a[1]&&(!a[2]||i.variant?.id===a[2]))',[family,case,variant])
  self.assertGreaterEqual(index,0)
  self.page.evaluate('(a)=>QXGuidedPreview.open(a[0],a[1])',[index,mode]);return self.page.evaluate('QXCaseGuided.current.plan')
 def givens(self,plan):
  for g in plan['givens']+[{**q,'card':'?'} for q in plan['asked']]:
   cards=self.page.locator('[data-card]');cards.filter(has_text=g['card']).first # select by exact text to avoid numeric substrings
   for button in cards.all():
    if button.inner_text()==g['card']:button.click();break
   self.page.locator(f'[data-slot="{g["id"]}"]').click()
  self.page.locator('[data-act="match-check"]').click();self.assertIn('Matched.',self.page.locator('.gd-fb').inner_text());self.page.locator('[data-act="next"]').click()
 def finish(self,plan):
  if plan['kind']=='numerical':self.givens(plan)
  for s in plan['steps']:
   if s['type']=='numeric':
    if s.get('formula'):self.page.locator(f'[data-formula="{s["formula"]["answer"]}"]').click()
    self.page.locator('[data-number]').fill(str(s['expected'])+' '+s['unit']);self.page.locator('[data-act="number-check"]').click();self.assertTrue(self.page.locator('[data-number]').is_disabled())
   else:
    for j in s['correct_indices']:self.page.locator(f'[data-choice="{j}"]').click()
    if s.get('multi'):self.page.locator('[data-act="decision-check"]').click()
   self.page.locator('[data-act="next"]').click()
  self.assertEqual(self.page.locator('.gd-task-title').inner_text(),'Answer')
 def test_all_22_guided_flows_and_no_physics_engine(self):
  self.assertTrue(self.page.evaluate('typeof QXMath==="undefined"&&typeof QXGuided==="undefined"&&typeof QXSolve==="undefined"'))
  for index in range(22):
   self.page.evaluate('(i)=>QXGuidedPreview.open(i,"guided")',index);p=self.page.evaluate('QXCaseGuided.current.plan')
   with self.subTest(question=p['id']):
    self.assertLessEqual(self.page.locator('.gd-progress li').count(),4);self.finish(p)
    self.assertEqual(self.page.evaluate('QXCaseGuided.current.summary.outcome'),'guided_correct_without_help')
 def test_known_mistake_inside_5_percent_and_unit_suffix(self):
  p=self.open('projectile','c3','range');self.givens(p)
  self.page.locator('[data-number]').fill('1400 ms');self.page.locator('[data-act="number-check"]').click();self.page.locator('[data-act="next"]').click()
  self.page.locator('[data-number]').fill('35.01 m');self.page.locator('[data-act="number-check"]').click()
  self.assertIn('full launch speed',self.page.locator('.gd-fb').inner_text());self.assertFalse(self.page.locator('[data-number]').is_disabled())
  self.assertEqual(self.page.evaluate('QXCaseGuided.current.state.steps[1].history.at(-1).reason'),'mistake')
  self.page.locator('[data-number]').fill('34 m');self.page.locator('[data-act="number-check"]').click();self.assertIn('Close enough',self.page.locator('.gd-fb').inner_text());self.page.locator('[data-act="next"]').click()
  self.assertEqual(self.page.evaluate('QXCaseGuided.current.summary.outcome'),'completed_with_close')
 def test_two_misses_reveal_then_use_and_reopen_progress(self):
  p=self.open('core_obstacle','c1','clearance');self.assertEqual(self.page.locator('[data-slot]').count(),6);self.assertEqual(self.page.locator('[data-slot="t"],[data-slot="y"]').count(),0);self.givens(p)
  for value in ['999 s','998 s']:self.page.locator('[data-number]').fill(value);self.page.locator('[data-act="number-check"]').click()
  self.page.locator('[data-act="show"]').click();self.assertIn('0.75',self.page.locator('.gd-worked').inner_text());self.page.locator('[data-act="use"]').click()
  self.assertEqual(self.page.locator('.gd-task-title').inner_text(),'Height there');self.assertIn('0.75',self.page.locator('.gd-strip').inner_text())
  saved=self.page.evaluate('JSON.parse(localStorage.getItem("qx.case-guided.v2"))[0]');self.page.reload();self.page.wait_for_function('window.QXGuidedPreview');self.page.locator('details summary').click();self.page.locator('[data-reopen="0"]').click()
  self.assertEqual(self.page.evaluate('QXCaseGuided.current.state'),saved['state']);self.assertEqual(self.page.locator('.gd-task-title').inner_text(),'Height there')
 def test_worked_vertical_component_shows_formula_substitution_result(self):
  p=self.open('projectile','c1','flight_time');self.givens(p)
  self.page.locator('[data-act="hint"]').click();self.page.locator('[data-act="show"]').click()
  tex=''.join(self.page.locator('.gd-worked annotation[encoding="application/x-tex"]').all_text_contents())
  tex=re.sub(r'\\htmlClass\{cg-(?:known|target|unknown)\}\{([^{}]+)\}',r'\1',tex)
  # Each side is braced so a phone wraps only after "="; the step's answer carries its unit.
  tex=re.sub(r'\}(=|$)',r'\1',re.sub(r'(^|=)\{',r'\1',tex.replace('\\displaystyle ','')))
  self.assertEqual(tex,r'u_y=u \sin\theta=20\times 0.6=12\,\mathrm{m/s}')
  self.assertEqual(self.page.locator('.gd-worked .katex-error').count(),0)
  self.page.set_viewport_size({'width':390,'height':844});self.page.locator('#theme').click()
  self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
  folder=Path(os.environ.get('QB_WORKED_SCREENSHOT_DIR',ROOT/'experiments/qb/practice_store/redesign/formula-followup'));folder.mkdir(parents=True,exist_ok=True)
  self.page.locator('#app').screenshot(path=str(folder/'worked-formula-phone.png'))
 def test_complete_solution_is_shown_only_after_finishing_and_colours_change_by_step(self):
  p=self.open('projectile','c1','range');self.assertEqual(self.page.locator('.cg-solution').count(),0);self.finish(p)
  review=self.page.locator('.cg-solution');self.assertEqual(review.locator('h4').all_text_contents(),['Given','Find','Time in the air','Horizontal range'])
  self.assertIn('Found along the way',review.inner_text());self.assertEqual(review.locator('.cg-equation').evaluate_all('es=>es.filter(e=>e.scrollWidth>e.clientWidth+1||getComputedStyle(e).overflowX!=="visible").length'),0);self.assertGreater(review.locator('.cg-known').count(),0);self.assertGreater(review.locator('.cg-target').count(),0);self.assertGreater(review.locator('.cg-unknown').count(),0)
  equations=review.locator('.cg-solution-steps .cg-equation');self.assertEqual(equations.count(),4)
  tex=''.join(equations.nth(1).locator('annotation[encoding="application/x-tex"]').all_text_contents());self.assertIn(r'\htmlClass{cg-known}{u_y}',tex);self.assertIn(r'\htmlClass{cg-target}{T}',tex)
  self.assertEqual(review.locator('.katex-error').count(),0)
  record=self.page.evaluate('JSON.parse(localStorage.getItem("qx.case-guided.v2"))[0]');self.page.reload();self.page.wait_for_function('window.QXGuidedPreview');self.page.locator('details summary').click();self.page.locator('[data-reopen="0"]').click()
  self.assertEqual(self.page.evaluate('QXCaseGuided.current.plan'),record['plan']);self.assertEqual(self.page.locator('.cg-solution-steps .cg-equation').count(),4)
  folder=ROOT/'experiments/qb/practice_store/redesign/solution-followup';folder.mkdir(parents=True,exist_ok=True)
  for width,name in [(1280,'desktop'),(390,'phone')]:
   self.page.set_viewport_size({'width':width,'height':844});self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'));self.page.locator('#app').screenshot(path=str(folder/f'solution-{name}.png'))
  self.page.locator('#theme').click();self.assertEqual(self.page.evaluate('document.documentElement.dataset.theme'),'dark');self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'));self.page.locator('#app').screenshot(path=str(folder/'solution-phone-dark.png'))
  self.assertFalse(self.writes)
 def test_independent_solution_waits_for_correct_submission_and_decisions_get_explanations(self):
  p=self.open('projectile','c1','range',mode='independent');self.assertEqual(self.page.locator('.cg-solution').count(),0)
  wrong=next(j for j in range(len(p['independent']['choices'])) if j not in p['independent']['correct_indices']);self.page.locator(f'[data-own="{wrong}"]').click();self.page.locator('[data-act="own-check"]').click();self.assertEqual(self.page.locator('.cg-solution').count(),0)
  self.page.locator(f'[data-own="{p["independent"]["correct_indices"][0]}"]').click();self.page.locator('[data-act="own-check"]').click();self.assertEqual(self.page.locator('.cg-solution-steps .cg-equation').count(),4)
  p=self.open('core_motion_reasoning','projectile1');self.finish(p);self.assertEqual(self.page.locator('.cg-solution-steps li').count(),3)
 def test_prior_version_saved_plan_reopens_without_rewriting(self):
  old=self.page.evaluate('async()=>{const b=await (await fetch("data/qb/case-pilot/redesign/phase1-bank.v2.json")).json();const f=b.families.find(x=>x.id==="projectile");return QXCaseGuidedData.compile(f,f.cases[0],"flight_time",1)}')
  self.page.evaluate('(p)=>QXCaseGuided.mount(document.getElementById("app"),p)',old)
  self.givens(old)
  state=self.page.evaluate('QXCaseGuided.current.state');record={'plan':old,'state':state,'summary':{'mode':'guided','outcome':'in_progress'}}
  self.page.evaluate('(r)=>localStorage.setItem("qx.case-guided.v2",JSON.stringify([r]))',record)
  self.page.reload();self.page.wait_for_function('window.QXGuidedPreview');self.page.locator('details summary').click();self.page.locator('[data-reopen="0"]').click()
  self.assertEqual(self.page.evaluate('QXCaseGuided.current.plan'),old);self.assertEqual(self.page.evaluate('QXCaseGuided.current.state'),state)
 def test_wrong_decision_reason_and_independent_no_help_or_tolerance(self):
  p=self.open('core_motion_reasoning','projectile1');wrong=next(j for j in range(len(p['steps'][0]['choices'])) if j not in p['steps'][0]['correct_indices']);self.page.locator(f'[data-choice="{wrong}"]').click();self.assertEqual(self.page.locator('.gd-fb').inner_text(),p['steps'][0]['reasons'][wrong])
  p=self.open('core_feasibility','range1',mode='independent');self.assertEqual(self.page.locator('.gd-progress,[data-act="hint"],[data-act="show"]').count(),0)
  wrong=next(j for j in range(len(p['steps'][0]['choices'])) if j not in p['steps'][0]['correct_indices']);self.page.locator(f'[data-own="{wrong}"]').click();self.page.locator('[data-act="own-check"]').click();self.assertIn('Not yet',self.page.locator('.gd-fb').inner_text());self.assertNotIn('maximum',self.page.locator('.gd-fb').inner_text())
  self.page.locator(f'[data-own="{p["steps"][0]["correct_indices"][0]}"]').click();self.page.locator('[data-act="own-check"]').click();self.assertFalse(self.page.evaluate('QXCaseGuided.current.summary.independent_first_try'))
 def test_negative_component_and_formula_feedback(self):
  p=self.open('components','c2','x');self.givens(p);s=p['steps'][0];wrong=next(j for j in range(3) if j!=s['formula']['answer']);self.page.locator(f'[data-formula="{wrong}"]').click();self.assertIn(s['formula']['reasons'][wrong],self.page.locator('.gd-fb').inner_text())
  self.page.locator(f'[data-formula="{s["formula"]["answer"]}"]').click();self.page.locator('[data-number]').fill('12.5 N');self.page.locator('[data-act="number-check"]').click();self.assertIn('sign',self.page.locator('.gd-fb').inner_text());self.page.locator('[data-number]').fill('−12.5 N');self.page.locator('[data-act="number-check"]').click();self.assertTrue(self.page.locator('[data-number]').is_disabled())
 def test_database_version_2_delivery_and_missing_table_no_fallback(self):
  rows=json.loads((Path(os.environ['QB_GUIDED_READY'])/'questions.json').read_text())
  envelope={'schema':'qx-interactive-practice/v1','source':'database','chapter_id':rows[0]['chapter_id'],'count':124,'preview':True,'questions':rows}
  self.page.route('**/api/interactive-practice/**',lambda r:r.fulfill(status=200,content_type='application/json',body=json.dumps(envelope)))
  self.page.goto(self.base+'/notes/case-guided.html?source=db&preview=1');self.page.wait_for_function('window.QXGuidedPreview?.instances.length===22')
  self.assertIn('102 await Phase 2',self.page.locator('.cg-preview').inner_text());self.assertTrue(self.page.evaluate('QXGuidedPreview.instances.every(i=>i.database_id&&i.subtopic_id)'))
  self.page.unroute('**/api/interactive-practice/**');self.page.route('**/api/interactive-practice/**',lambda r:r.fulfill(status=503,content_type='application/json',body=json.dumps({'detail':'Practice table is not installed.'})))
  self.page.reload();self.page.wait_for_function('document.getElementById("app").textContent.includes("not installed")');self.assertTrue(self.page.evaluate('typeof QXGuidedPreview==="undefined"'))
  self.assertEqual(len(self.writes),2);self.assertTrue(all('/api/interactive-practice/' in u for u in self.writes));self.writes=[]
 def test_phone_dark_theme_and_before_after_screenshots(self):
  folder=Path(os.environ.get('QB_GUIDED_SCREENSHOT_DIR',ROOT/'experiments/qb/practice_store/redesign/screenshots'));folder.mkdir(parents=True,exist_ok=True)
  families=[('components','c1','x'),('projectile','c1','range'),('core_obstacle','c1','clearance'),('core_motion_reasoning','projectile1',None),('core_feasibility','range1',None)]
  for width,label in [(1280,'desktop'),(390,'phone')]:
   self.page.set_viewport_size({'width':width,'height':900 if width>400 else 844})
   for family,case,variant in families:
    self.page.goto(self.base+'/notes/llm-case-pilot.html');self.page.wait_for_function('window.QXCasePilot');self.page.evaluate('(a)=>QXCasePilot.open(QXCasePilot.instances.findIndex(i=>i.family.id===a[0]&&i.case.id===a[1]&&(!a[2]||i.variant.id===a[2])),"guided")',[family,case,variant]);self.page.locator('#activity').screenshot(path=str(folder/f'{family}-before-{label}.png'))
    self.page.goto(self.base+'/notes/case-guided.html');self.page.wait_for_function('window.QXGuidedPreview');self.open(family,case,variant);self.page.locator('#app').screenshot(path=str(folder/f'{family}-after-{label}.png'))
    self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
   self.page.locator('#theme').click();self.assertEqual(self.page.evaluate('document.documentElement.dataset.theme'),'dark');self.page.locator('#app').screenshot(path=str(folder/f'dark-after-{label}.png'));self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'));self.page.locator('#theme').click()
  self.page.set_viewport_size({'width':390,'height':844});p=self.open('components','c2','x');self.givens(p);self.page.locator('#theme').click()
  self.assertEqual(self.page.locator('[data-formula]').count(),3);self.assertGreater(self.page.locator('.cg-known').count(),0);self.assertGreater(self.page.locator('.cg-target').count(),0);self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
  self.page.locator('#app').screenshot(path=str(folder/'components-solving-dark-phone.png'))
if __name__=='__main__':unittest.main()
