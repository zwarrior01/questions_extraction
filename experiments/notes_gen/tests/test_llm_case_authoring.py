import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'experiments/qb/case_authoring'))
from check import check
from trace import evaluate,trace_value,validate_trace

class CaseAuthoringChecks(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.bank=json.loads((ROOT/'experiments/qb/case_authoring/bank.reviewed.json').read_text())
 def test_all_values_and_workings(self):
  result=check(self.bank);self.assertEqual(result['errors'],[]);self.assertEqual(result['questions'],27);self.assertEqual(result['arithmetic_traces_checked'],261)
 def test_tampered_answer(self):
  b=copy.deepcopy(self.bank);b['families'][0]['cases'][0]['values']['Fx']+=2;self.assertTrue(check(b)['errors'])
 def test_tampered_option_calculation(self):
  b=copy.deepcopy(self.bank);b['families'][0]['cases'][0]['options']['x'][0]['working']='20 + 5 = 10.00';self.assertTrue(check(b)['errors'])
 def test_answer_leak(self):
  b=copy.deepcopy(self.bank);b['families'][0]['variants'][0]['ask']='Find {{Fx}} to two decimal places.';self.assertTrue(check(b)['errors'])
 def test_hint_leak(self):
  b=copy.deepcopy(self.bank);b['families'][0]['variants'][0]['steps'][0]['hint']='Use {{Fx}}.';self.assertTrue(check(b)['errors'])
 def test_bad_figure(self):
  b=copy.deepcopy(self.bank);b['families'][0]['cases'][0]['figures'][0]['params']['vectors'][0]['angle']=90;self.assertTrue(check(b)['errors'])
 def test_bad_unit(self):
  b=copy.deepcopy(self.bank);b['families'][0]['quantities'][0]['unit']='s';self.assertTrue(check(b)['errors'])
 def test_no_expression_code_execution(self):
  for expr in ['__import__("os").system("true")','open("x")','(lambda:1)()','2**1000']:
   with self.assertRaises((ValueError,SyntaxError)):evaluate(expr)
 def test_trace_checks_expression_not_printed_answer(self):
  self.assertEqual(trace_value('2 + 3 = 99',{}),5)
 def test_source_and_case_coverage(self):
  for f in self.bank['families']:
   self.assertTrue(f['provenance']['exemplar_consulted']);self.assertFalse(f['provenance']['source_text_sent']);self.assertEqual(len(f['cases']),3)
 def test_tampered_printed_result(self):
  b=copy.deepcopy(self.bank);c=b['families'][0]['cases'][0];idx=c['correct_option_index']['x'];c['options']['x'][idx]['working']='{{F}} \\cos({{theta}}^\\circ) = 99.00'
  self.assertTrue(any('Printed equality' in s for s in check(b)['errors']))
 def test_target_cannot_compute_itself(self):
  with self.assertRaisesRegex(ValueError,'itself'):validate_trace('x={{x}}={{x}}',{'x':5},target='x')
  with self.assertRaisesRegex(ValueError,'itself'):validate_trace('x=x+0',{'x':5},[{'id':'x','label':'x'}],target='x')
 def test_dimensionally_wrong_option(self):
  b=copy.deepcopy(self.bank);f=next(f for f in b['families'] if f['id']=='circular');c=f['cases'][0];o=c['options']['acceleration'][1];o['value']=15.75;o['working']='{{v}} \\times {{r}} = 15.75'
  self.assertTrue(any('wrong dimensions' in s for s in check(b)['errors']))
 def test_method_coincidence_is_rejected(self):
  b=copy.deepcopy(self.bank);f=next(f for f in b['families'] if f['id']=='horizontal_release');f['cases'][0]['values'].update(h=5,u=4,t=1,x=4);f['variants'][0]['steps'][0]['formula_choices'][0]='t=2h/g'
  self.assertTrue(any('coincides' in s for s in check(b)['errors']))
 def test_equal_range_case_stays_but_wrong_methods_differ(self):
  f=next(f for f in self.bank['families'] if f['id']=='range_comparison');self.assertEqual(f['cases'][0]['values']['ratio'],1)
  self.assertEqual(check(self.bank)['wrong_method_collisions'],0)
 def test_v1_archive_matches_original_browser_bank(self):
  a=(ROOT/'experiments/qb/case_authoring/archive/bank.reviewed.v1.json').read_bytes();b=(ROOT/'frontend/notes/data/qb/case-pilot/bank.v1.json').read_bytes();self.assertEqual(a,b)
  self.assertTrue(all(f['version']==1 for f in json.loads(a)['families']));self.assertTrue(all(f['version']==2 for f in self.bank['families']))
 def test_schema_matches_v2_grading_data(self):
  import jsonschema
  schema=json.loads((ROOT/'experiments/qb/case_authoring/schema.v1.json').read_text());jsonschema.validate(self.bank,schema)
if __name__=='__main__':unittest.main()
