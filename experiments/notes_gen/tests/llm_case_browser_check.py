"""Offline interaction regressions for supplied case data, including wrong answers.

Set QB_KATEX_DIR to a local KaTeX dist directory for the optional rendering test.
Screenshots, when requested, go to a temporary directory or QB_SCREENSHOT_DIR.
No model, backend or external network calls are allowed.
"""
import functools,json,os,tempfile,threading,unittest
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[3]
class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*_args):pass

class LLMCaseBrowserChecks(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(ROOT/'frontend')))
  cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True);cls.thread.start();cls.base=f'http://127.0.0.1:{cls.server.server_port}'
  cls.playwright=sync_playwright().start();launch={'headless':True}
  if os.environ.get('QB_CHROMIUM_EXECUTABLE'):launch['executable_path']=os.environ['QB_CHROMIUM_EXECUTABLE']
  try:cls.browser=cls.playwright.chromium.launch(**launch)
  except Exception:cls.playwright.stop();cls.server.shutdown();cls.server.server_close();raise
 @classmethod
 def tearDownClass(cls):
  cls.browser.close();cls.playwright.stop();cls.server.shutdown();cls.server.server_close();cls.thread.join()
 def setUp(self):
  self.page=self.browser.new_page();self.errors=[];self.writes=[]
  self.page.on('pageerror',lambda e:self.errors.append(str(e)))
  self.page.on('request',lambda r:self.writes.append(r.url) if r.method!='GET' or '/api/' in r.url or 'supabase' in r.url else None)
  self.page.add_init_script('Element.prototype.scrollIntoView=function(){};')
  self.page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(self.base) else route.abort())
  raw=os.environ.get('QB_KATEX_DIR');self.kd=Path(raw).resolve() if raw else None
  if self.kd and (self.kd/'katex.min.js').exists():
   def katex(route):
    rel=route.request.url.split('/dist/',1)[-1];p=(self.kd/rel).resolve()
    if p.is_relative_to(self.kd) and p.is_file():route.fulfill(path=str(p))
    else:route.abort()
   self.page.route('**/katex@*/dist/**',katex)
  self.page.goto(self.base+'/notes/llm-case-pilot.html');self.page.wait_for_function('window.QXCasePilot && QXCasePilot.instances.length>=27')
 def tearDown(self):
  self.page.close();self.assertEqual(self.errors,[]);self.assertEqual(self.writes,[])
 def index(self,family,case=None,variant=None):
  return self.page.evaluate('(a)=>QXCasePilot.instances.findIndex(i=>i.family.id===a[0]&&(!a[1]||i.case.id===a[1])&&(!a[2]||i.variant.id===a[2]))',[family,case,variant])
 def step_through(self,index,wrong=False,hint=False,close=False,show=False,probe=None):
  self.page.evaluate('(i)=>QXCasePilot.open(i,"guided")',index)
  i=self.page.evaluate('({...QXCasePilot.current.instance,flow:QXCasePilot.current.display_flow})');used_wrong=used_hint=used_close=used_show=False
  for k,m in enumerate(i['flow']['moves']):
   section=self.page.locator(f'#activity section[data-i="{k}"]');self.assertTrue(section.is_visible())
   if m.get('asked'):
    if m['kind']=='match':
     for j,row in enumerate(m['rows']):section.locator(f'.sv-ask[data-ask="{k}-{j}"] [data-value-match]').select_option(index=row['ask']['answer']+1)
    elif m['ask'].get('type')=='numeric':
     a=m['ask'];inp=section.locator('.sv-number');button=section.locator('[data-number-check]')
     if wrong and not used_wrong:
      inp.fill('9999');button.click();self.assertFalse(inp.is_disabled());self.assertTrue(section.locator('.sv-fb.bad').is_visible());self.assertTrue(section.locator('.sv-fb').inner_text());used_wrong=True
     if hint and not used_hint:section.locator('[data-ask-hint]').click();self.assertTrue(section.locator('.sv-ask-hints').inner_text());used_hint=True
     if probe and a['target']==probe[0]:
      inp.fill(probe[1]);button.click();self.assertFalse(inp.is_disabled());self.assertIn(probe[2],section.locator('.sv-fb').inner_text())
     if show and not used_show:
      for value in ['9998','9997']:inp.fill(value);button.click()
      section.locator('[data-number-show]').click();self.assertTrue(inp.is_disabled());used_show=True
     elif close and a.get('practice_percent',0)>0 and not used_close:
      inp.fill(str(a['expected']*.99));button.click();self.assertIn('Close enough',section.locator('.sv-fb').inner_text());used_close=True
     else:inp.fill(str(a['expected']));button.click();self.assertTrue(inp.is_disabled())
    else:section.locator(f'.sv-choice[data-k="{m["ask"]["answer"]}"]').click()
   if k<len(i['flow']['moves'])-1:self.page.locator('#activity [data-next]').click()
  return self.page.evaluate('QXCasePilot.records.at(-1)')
 def choose_final(self,i,good=True):
  correct=f'{i["values"][i["variant"]["targets"][-1]]:.2f}'
  options=self.page.locator('[data-final]');k=next(k for k,text in enumerate(options.all_text_contents()) if text.split()[0]==correct) if good else next(k for k,text in enumerate(options.all_text_contents()) if text.split()[0]!=correct)
  options.nth(k).click()
 def submit(self):self.page.locator('[data-independent-check]').click()
 def test_all_27_guided_flows_and_no_solver(self):
  self.assertTrue(self.page.evaluate('typeof QXMath==="undefined" && typeof QXSolve==="undefined"'))
  for i in range(27):
   with self.subTest(instance=i):
    r=self.step_through(i);self.assertEqual(r['outcome'],'guided_correct_without_help');self.assertEqual(r['llm_calls'],0);self.assertEqual(r['template_version'],2)
 def test_wrong_retry_hint_and_close_separate(self):
  r=self.step_through(0,wrong=True,hint=True);self.assertEqual(r['outcome'],'completed_with_help_or_retries');self.assertEqual(r['hints'],1)
  r=self.step_through(self.index('circular'),close=True);self.assertEqual(r['outcome'],'completed_with_close');self.assertEqual(r['close_count'],1)
 def test_known_mistake_35_01_and_sign_feedback(self):
  r=self.step_through(self.index('projectile','c3','range'),probe=('R','35.01','possible mistake'));history=next(x['history'] for x in r['responses'] if x.get('target')=='R' and x.get('type')=='numeric');self.assertEqual(history[0]['reason'],'mistake');self.assertEqual(history[0]['outcome'],'retry')
  r=self.step_through(self.index('components','c2','x'),probe=('Fx','12.5','sign'));self.assertEqual(next(x for x in r['responses'] if x.get('target')=='Fx' and x.get('type')=='numeric')['history'][0]['reason'],'sign')
 def test_show_me_on_number_marks_worked(self):
  r=self.step_through(self.index('horizontal_release'),show=True);self.assertEqual(r['outcome'],'completed_with_worked_steps');self.assertEqual(r['worked_steps'],1);self.assertTrue(any(x['outcome']=='shown' for x in r['responses']))
 def test_independent_does_not_leak_working_or_confirm_one_part(self):
  self.page.evaluate('(i)=>QXCasePilot.open(i,"independent")',self.index('horizontal_release','c2'));i=self.page.evaluate('QXCasePilot.current.instance')
  self.page.locator('[data-target="t"]').fill('1.98');self.choose_final(i,False);self.submit();first=self.page.locator('#activity .sv-fb').inner_text();self.assertNotIn('9.90',first);self.assertNotIn('working',first)
  self.choose_final(i,True);self.submit();self.assertEqual(self.page.locator('#activity .sv-fb').inner_text(),first);self.assertEqual(self.page.evaluate('QXCasePilot.records.length'),0)
  self.page.locator('[data-target="t"]').fill('2 s');self.submit();r=self.page.evaluate('QXCasePilot.records.at(-1)');by={x['target']:x for x in r['responses']};self.assertEqual(by['t']['misses'],2);self.assertEqual(by['x']['misses'],1);self.assertEqual(r['first_try'],0);self.assertIn('Correct',self.page.locator('#activity .sv-fb').inner_text())
 def test_independent_help_keeps_each_response_history(self):
  self.page.evaluate('(i)=>QXCasePilot.open(i,"independent")',self.index('river','rv1','drift'));i=self.page.evaluate('QXCasePilot.current.instance');self.page.locator('[data-target="td"]').fill('23.9');self.choose_final(i,True);self.submit();self.page.locator('[data-guided]').click();r=self.page.evaluate('QXCasePilot.records.at(-1)');self.assertEqual(r['outcome'],'help_requested');self.assertEqual(r['responses'][0]['misses'],1);self.assertEqual(r['responses'][1]['misses'],0);self.assertEqual(self.page.evaluate('QXCasePilot.current.mode'),'guided')
 def test_independent_compatible_units_and_neutral_selection(self):
  self.page.evaluate('(i)=>QXCasePilot.open(i,"independent")',self.index('river','rv1','opposite_time'));i=self.page.evaluate('QXCasePilot.current.instance');self.page.locator('[data-target="cross_speed"]').fill('14.4 km/h');self.choose_final(i,True);self.assertEqual(self.page.locator('#activity .sv-fb').inner_text(),'');self.assertEqual(self.page.locator('#activity .right').count(),0);self.submit();r=self.page.evaluate('QXCasePilot.records.at(-1)');self.assertEqual(r['outcome'],'independent_correct');self.assertEqual(r['asked'],2)
 def test_saved_v1_question_reopens_unchanged(self):
  row={'instance_id':'horizontal_release:c1:landing_distance','mode':'guided','outcome':'completed_with_help_or_retries','hints':0,'close_count':0}
  self.page.evaluate('(r)=>localStorage.setItem("qxsolve.llm-case-pilot.v1",JSON.stringify([r]))',row);self.page.reload();self.page.wait_for_function('window.QXCasePilot');self.page.locator('[data-reopen="0"]').click();self.page.wait_for_function('QXCasePilot.current?.instance.values.h===5');self.assertEqual(self.page.evaluate('QXCasePilot.current.instance.values.x'),4);self.assertEqual(self.page.evaluate('QXCasePilot.records[0]'),row)
 def test_new_snapshot_reopens_same_question_and_options(self):
  r=self.step_through(0);before=self.page.evaluate('QXCasePilot.current.instance.flow');self.page.locator('[data-reopen="0"]').click();self.assertEqual(self.page.evaluate('QXCasePilot.current.instance.flow'),before);self.assertEqual(self.page.evaluate('QXCasePilot.records[0]'),r)
 def test_mobile_colour_board_and_figure(self):
  if not self.kd or not (self.kd/'katex.min.js').exists():self.skipTest('Set QB_KATEX_DIR to local KaTeX dist for offline colour/rendering check')
  self.page.set_viewport_size({'width':390,'height':844});self.page.evaluate('QXCasePilot.open(0,"guided")');self.assertEqual(self.page.locator('#activity svg').count(),1)
  i=self.page.evaluate('QXCasePilot.current.instance');m=self.page.evaluate('QXCasePilot.current.display_flow.moves[0]')
  for j,row in enumerate(m['rows']):self.page.locator(f'.sv-ask[data-ask="0-{j}"] [data-value-match]').select_option(index=row['ask']['answer']+1)
  self.page.locator('#activity [data-next]').click();self.assertGreater(self.page.locator('#activity .katex .sv-bk').count(),0);self.assertGreater(self.page.locator('#activity .katex .sv-bt').count(),0);self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+2'))
  directory=os.environ.get('QB_SCREENSHOT_DIR')
  if directory:out=Path(directory);out.mkdir(parents=True,exist_ok=True);self.page.locator('#activity').screenshot(path=str(out/'llm-case-mobile.png'))
if __name__=='__main__':unittest.main()
