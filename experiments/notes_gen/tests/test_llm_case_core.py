import copy,importlib.util,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HERE=ROOT/'experiments/qb/case_authoring/core'
spec=importlib.util.spec_from_file_location('case_core_check',HERE/'check.py');checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
class CoreReferenceChecks(unittest.TestCase):
 def setUp(self):self.bank=json.loads((HERE/'bank.json').read_text())
 def family(self,id):return next(f for f in self.bank['families'] if f['id']==id)
 def test_independent_references_and_workings(self):
  result=checker.check(self.bank);self.assertEqual(result['errors'],[]);self.assertEqual(result['numeric_questions'],72);self.assertEqual(result['decision_questions'],25);self.assertGreater(result['arithmetic_traces_checked'],1000)
 def test_wrong_stored_answer_detected(self):
  self.family('core_planar_motion')['cases'][0]['values']['vx']+=1
  self.assertTrue(any('independent answer disagrees: vx' in e for e in checker.check(self.bank)['errors']))
 def test_printed_option_equality_detected(self):
  c=self.family('core_resultant')['cases'][0];c['options']['magnitude'][0]['working']+=' = 999'
  self.assertTrue(any('Printed equality' in e for e in checker.check(self.bank)['errors']))
 def test_method_coincidence_detected(self):
  s=self.family('core_projectile_vertical')['variants'][0]['steps'][0];s['formula_choices'][1]=s['formula_choices'][0]
  self.assertTrue(any('wrong method coincides' in e for e in checker.check(self.bank)['errors']))
 def test_graph_geometry_checked_independently(self):
  self.family('core_velocity_graph')['cases'][0]['figures'][0]['params']['items'][0]['to'][1]+=2
  self.assertTrue(any('independent answer disagrees' in e for e in checker.check(self.bank)['errors']))
 def test_vector_diagram_endpoint_tampering_caught(self):
  self.family('core_vector_diagrams')['items'][0]['figures'][0]['params']['items'][0]['to'][0]+=1
  self.assertTrue(any('reference AssertionError' in e for e in checker.check(self.bank)['errors']))
 def test_assertion_verdict_not_a_copied_key(self):
  self.family('core_assertion_reason')['items'][0]['steps'][0]['answer']=[0]
  self.assertTrue(any('decision key disagrees' in e for e in checker.check(self.bank)['errors']))
 def test_multicorrect_truth_derived(self):
  self.family('core_vector_reasoning')['items'][-1]['steps'][0]['answer']=[0,1,2]
  self.assertTrue(any('decision key disagrees' in e for e in checker.check(self.bank)['errors']))
 def test_range_possibility_boundary_derived(self):
  item=self.family('core_feasibility')['items'][0];item['reference']['R']=10000
  self.assertTrue(any('decision key disagrees' in e for e in checker.check(self.bank)['errors']))
 def test_schema_both_banks(self):
  import jsonschema
  schema=json.loads((HERE.parent/'schema.v1.json').read_text())
  for b in [self.bank,json.loads((HERE.parent/'bank.reviewed.json').read_text())]:jsonschema.validate(b,schema)
if __name__=='__main__':unittest.main()
