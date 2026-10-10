"""Actual stored-flow renderer; no solver libraries or external calls on the page."""
import json,os,unittest
from pathlib import Path
import qb_attempt_browser_check as common

class LLMCaseBrowserChecks(common.AttemptBrowserChecks):
 def setUp(self):
  super().setUp()
  kd=Path(os.environ.get('QB_KATEX_DIR','/workspace/work/chapter-completion/katex/dist'))
  if kd.exists():
   def katex(route):
    name=route.request.url.split('/')[-1]
    p=kd/'contrib'/name if 'auto-render' in name else kd/name
    if p.exists():route.fulfill(path=str(p),content_type='text/css' if name.endswith('.css') else 'application/javascript')
    else:route.abort()
   self.page.route('**/katex@*/dist/**',katex)
  self.page.goto(self.base+'/notes/llm-case-pilot.html')
  self.page.wait_for_function('window.QXCasePilot && window.QXCasePilot.instances.length===27')
 def step_through(self,index,wrong=False,hint=False,close=False):
  self.page.evaluate('(i)=>QXCasePilot.open(i,"guided")',index)
  i=self.page.evaluate('QXCasePilot.current.instance');moves=i['flow']['moves'];used_wrong=False;used_hint=False;used_close=False
  for k,m in enumerate(moves):
   section=self.page.locator(f'#activity section[data-i="{k}"]');self.assertTrue(section.is_visible())
   if m.get('asked'):
    if m['kind']=='match':
     for j,row in enumerate(m['rows']):section.locator(f'.sv-ask[data-ask="{k}-{j}"] .sv-choice[data-k="{row["ask"]["answer"]}"]').click()
    elif m['ask'].get('type')=='numeric':
     a=m['ask'];inp=section.locator('.sv-number');button=section.locator('[data-number-check]')
     if wrong and not used_wrong:
      inp.fill('9999');button.click();self.assertFalse(inp.is_disabled());self.assertIn('Not yet',section.locator('.sv-fb').inner_text());used_wrong=True
     if hint and not used_hint:
      section.locator('[data-ask-hint]').click();self.assertTrue(section.locator('.sv-ask-hints').inner_text());used_hint=True
     if close and a.get('practice_percent',0)>0 and not used_close:
      inp.fill(str(a['expected']*.99));button.click();self.assertIn('Close enough',section.locator('.sv-fb').inner_text());used_close=True
     else:
      inp.fill(str(a['expected']));button.click();self.assertTrue(inp.is_disabled())
    else:section.locator(f'.sv-choice[data-k="{m["ask"]["answer"]}"]').click()
   if k<len(moves)-1:self.page.locator('#activity [data-next]').click()
  self.assertTrue(self.page.evaluate('QXCasePilot.records.length>0'))
  return self.page.evaluate('QXCasePilot.records.at(-1)')
 def test_all_27_guided_flows_and_no_solver(self):
  self.assertTrue(self.page.evaluate('typeof QXMath==="undefined" && typeof QXSolve==="undefined"'))
  for i in range(27):
   with self.subTest(instance=i):
    r=self.step_through(i);self.assertEqual(r['outcome'],'guided_correct_without_help');self.assertEqual(r['llm_calls'],0)
 def test_wrong_retry_hint_and_close_separate(self):
  r=self.step_through(0,wrong=True,hint=True);self.assertEqual(r['outcome'],'completed_with_help_or_retries');self.assertEqual(r['hints'],1)
  ids=self.page.evaluate('QXCasePilot.instances.map(i=>i.family.id)');idx=ids.index('circular')
  r=self.step_through(idx,close=True);self.assertEqual(r['outcome'],'completed_with_close');self.assertEqual(r['close_count'],1)
 def test_independent_retry_and_short_option_working(self):
  self.page.evaluate('QXCasePilot.open(0,"independent")');i=self.page.evaluate('QXCasePilot.current.instance')
  options=self.page.locator('[data-final]');correct=f'{i["values"][i["variant"]["targets"][-1]]:.2f}'
  wrong=next(k for k,text in enumerate(options.all_text_contents()) if not text.startswith(correct+' '));options.nth(wrong).click();self.assertIn('This option comes from',self.page.locator('#activity .sv-fb').inner_text())
  options=self.page.locator('[data-final]');right=next(k for k,text in enumerate(options.all_text_contents()) if text.startswith(correct+' '));options.nth(right).click();self.assertEqual(self.page.evaluate('QXCasePilot.records.at(-1).first_try'),0)
 def test_independent_requires_every_requested_quantity(self):
  idx=self.page.evaluate('QXCasePilot.instances.findIndex(i=>i.family.id==="horizontal_release")');self.page.evaluate('(i)=>QXCasePilot.open(i,"independent")',idx);i=self.page.evaluate('QXCasePilot.current.instance');expected=i['values']['x']
  options=self.page.locator('[data-final]');right=next(k for k,text in enumerate(options.all_text_contents()) if text.startswith(f'{expected:.2f} '));options.nth(right).click();self.assertIn('other requested',self.page.locator('#activity .sv-fb').inner_text())
  self.page.locator('[data-target="t"]').fill(str(i['values']['t']*.99));options.nth(right).click();self.assertIn('other requested',self.page.locator('#activity .sv-fb').inner_text())
  self.page.locator('[data-target="t"]').fill(str(i['values']['t']));options.nth(right).click();self.assertEqual(self.page.evaluate('QXCasePilot.records.at(-1).first_try'),0)
 def test_mobile_colour_board_and_figure(self):
  self.page.set_viewport_size({'width':390,'height':844});self.page.evaluate('QXCasePilot.open(0,"guided")');self.assertEqual(self.page.locator('#activity svg').count(),1)
  i=self.page.evaluate('QXCasePilot.current.instance');m=i['flow']['moves'][0]
  for j,row in enumerate(m['rows']):self.page.locator(f'.sv-ask[data-ask="0-{j}"] .sv-choice[data-k="{row["ask"]["answer"]}"]').click()
  self.page.locator('#activity [data-next]').click();self.assertGreater(self.page.locator('#activity .katex .sv-bk').count(),0);self.assertGreater(self.page.locator('#activity .katex .sv-bt').count(),0)
  self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
  out=Path('/workspace/work/casepilot-mobile.png');self.page.locator('#activity').screenshot(path=str(out))
if __name__=='__main__':
 suite=unittest.TestSuite(LLMCaseBrowserChecks(x) for x in unittest.defaultTestLoader.getTestCaseNames(LLMCaseBrowserChecks) if x.startswith('test_') and x in LLMCaseBrowserChecks.__dict__)
 r=unittest.TextTestRunner().run(suite);raise SystemExit(not r.wasSuccessful())
