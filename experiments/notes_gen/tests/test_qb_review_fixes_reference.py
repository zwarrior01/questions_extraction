"""Review regressions: independent statement evidence and XY wrong-line reconstruction."""
import json,copy,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'experiments/qb'))
import reference as R
from completion_reference import statement_evidence,assertion_evidence
QB=ROOT/'frontend/notes/data/qb'
def pair(name,version,variant):
 t=json.loads((QB/'templates'/f'phys11.mip.{name}.v{version}.json').read_text());pool=json.loads((QB/'instances'/f'phys11.mip.{name}.v{version}.json').read_text())
 return t,[i for i in pool['instances'] if i['variant']==variant]
class ReferenceReviewChecks(unittest.TestCase):
 def test_each_statement_truth_is_checked_and_flips_are_caught(self):
  for variant in ['vectors','speed','acceleration','assertion_reason']:
   t,rows=pair('motion_statements',2,variant)
   for i in rows:
    self.assertFalse(R.check_generic(t,i),i['id'])
    for k in range(len(i['steps'][0]['parts'][0]['options'])):
     bad=copy.deepcopy(i);o=bad['steps'][0]['parts'][0]['options'][k];o['correct']=not o['correct'];self.assertTrue(R.check_generic(t,bad),i['id'])
 def test_zero_and_circle_counterexamples_are_tied_to_statements(self):
  evidence=statement_evidence()
  for id in ['perp','larger','same','zeronecessary','samevector','avgpositive','endpointalways','zeroforces','unchangeddirection']:self.assertFalse(evidence[id],id)
  self.assertTrue(evidence['sumdiff']);self.assertTrue(evidence['orthogonal'])
  self.assertEqual(assertion_evidence('top')[:2],(False,True));self.assertEqual(assertion_evidence('closedpath')[:2],(False,True))
  with self.assertRaises(ValueError):assertion_evidence('unreviewed_new_claim')
 def test_xy_fault_line_option_and_display_tampering_are_caught(self):
  for version in [1,2,3]:
   t,rows=pair('xy_const',version,'spot_error')
   for i in rows:
    self.assertFalse(R.check_generic(t,i),i['id'])
    bad=copy.deepcopy(i);bad['fault']['line']=bad['fault']['line']%len(bad['worklines'])+1;self.assertTrue(R.check_generic(t,bad))
    bad=copy.deepcopy(i);bad['steps'][0]['parts'][0]['options'][0]['correct']=not bad['steps'][0]['parts'][0]['options'][0]['correct'];self.assertTrue(R.check_generic(t,bad))
    bad=copy.deepcopy(i);prefix=bad['worklines'][-1].rsplit('=',1)[0];bad['worklines'][-1]=prefix+'=99999\\,\\mathrm{m}$';self.assertTrue(R.check_generic(t,bad))
if __name__=='__main__':unittest.main()
