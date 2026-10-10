"""Wrong answers, retries, guided steps and neutral explanations in current review-fix pools."""
import unittest,json
import qb_attempt_browser_check as common
class ReviewFixBrowserChecks(common.AttemptBrowserChecks):
 # Reuse browser setup and helpers; do not rerun inherited test methods here.
 def test_new_variants_retry_before_correct_answer(self):
  names={'vec_basics':1,'motion_statements':2,'vec_products':2,'disp_2d':1,'graph_vyt':2,'proj_synthesis':2,'proj_incline':1,'relative_frames':1,'ucm_transfer':1}
  total=0
  for name,version in names.items():
   rows=json.loads((common.POOLS/f'phys11.mip.{name}.v{version}.json').read_text())['instances']
   for variant in sorted({i['variant'] for i in rows}):
    i=next(i for i in rows if i['variant']==variant)
    with self.subTest(instance=i['id']):
     self.open(i);parts=common.answer_parts(i);self.fill_correct(i);p=parts[0]
     if p['kind']=='number':self.page.locator(f'form[data-pid="{p["id"]}"] input').fill('99999')
     elif p.get('multi'):
      wrong=next(o for o in p['options'] if not o['correct']);self.pick(p,wrong)
     else:self.pick(p,next(o for o in p['options'] if not o['correct']))
     self.assertEqual(self.page.locator('#qbp-act .qb-opt.wrong, #qbp-act .qb-opt.right').count(),0)
     self.submit();self.assertFalse(self.record()['first_attempt_correct']);self.assertNotEqual(self.record()['status'],'completed')
     if p.get('multi'):self.pick(p,wrong)
     elif p['kind']=='choice':self.pick(p,next(o for o in p['options'] if o['correct']))
     else:
      dp=p['precision'].get('dp');value=f"{p['value']:.{dp}f}" if dp is not None else str(p['value']);self.page.locator(f'form[data-pid="{p["id"]}"] input').fill(value)
     self.submit();self.assertEqual(self.record()['status'],'completed');self.assertFalse(self.record()['first_attempt_correct'])
     self.assertEqual(self.record()['llm_calls'],0);total+=1
  print(f'Wrong-answer and retry verified: {total} variants',flush=True)
 def test_guided_number_choice_and_matching_retries_with_requested_hints(self):
  for name,version,variant in [('vec_products',2,'matching'),('graph_vyt',2,'height_mcq'),('motion_statements',2,'assertion_reason'),('xy_const',3,'spot_error'),('proj_synthesis',2,'screen')]:
   i=common.instance(f'phys11.mip.{name}.v{version}.json',variant);self.open(i,'guided');p=i['steps'][0]['parts'][0]
   if p['kind']=='choice':self.pick(p,next(o for o in p['options'] if not o['correct']))
   else:
    inp=self.page.locator(f'form[data-pid="{p["id"]}"] input');inp.fill('99999');inp.press('Enter')
   self.assertEqual(self.record()['parts'][p['id']]['misses'],1);self.assertEqual(self.page.locator('#qbp-act .gd-hint').count(),0)
   self.page.locator(f'[data-act="hint"][data-pid="{p["id"]}"]').click();self.assertEqual(self.record()['parts'][p['id']]['hints'],1)
   if p['kind']=='choice':self.pick(p,next(o for o in p['options'] if o['correct']))
   else:
    inp=self.page.locator(f'form[data-pid="{p["id"]}"] input');inp.fill(str(p['value']));inp.press('Enter')
   self.assertTrue(self.record()['parts'][p['id']]['done'])
 def test_prompts_and_numeric_option_ids_do_not_reveal_answers(self):
  for variant in ['speed','acceleration']:
   i=common.instance('phys11.mip.motion_statements.v2.json',variant);self.open(i)
   prompt=self.page.locator('.qb-reflection label').inner_text();self.assertNotIn('endpoint',prompt);self.assertNotIn('accelerate while',prompt)
   self.page.locator('#qb-explanation').fill('My own reasoning.');self.assertEqual(self.record()['reflection']['assessment'],'self_review_only');self.assertIsNone(self.record()['first_attempt_correct'])
  for f in ['graph_vyt','proj_synthesis']:
   i=common.instance(f'phys11.mip.{f}.v2.json','height_mcq');self.open(i)
   ids=self.page.locator('#qbp-act .qb-opt').evaluate_all('(bs)=>bs.map(b=>b.dataset.opt)')
   self.assertTrue(all(id.startswith('value_') for id in ids));self.assertNotIn('answer',ids)
if __name__=='__main__':
 suite=unittest.TestSuite(ReviewFixBrowserChecks(n) for n in ['test_new_variants_retry_before_correct_answer','test_guided_number_choice_and_matching_retries_with_requested_hints','test_prompts_and_numeric_option_ids_do_not_reveal_answers'])
 result=unittest.TextTestRunner(verbosity=1).run(suite);raise SystemExit(not result.wasSuccessful())
