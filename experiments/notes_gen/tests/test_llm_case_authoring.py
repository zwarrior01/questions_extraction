import copy,json,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'experiments/qb/case_authoring'))
from check import check
from trace import evaluate,trace_value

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
if __name__=='__main__':unittest.main()
