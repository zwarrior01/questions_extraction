"""Independent contract failures and frozen earlier bank checks."""
import copy,importlib.util,json,subprocess,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];HERE=ROOT/'experiments/qb/practice_store/redesign'
spec=importlib.util.spec_from_file_location('guided_check',HERE/'check.py');checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
BANK=json.loads((ROOT/'frontend/notes/data/qb/case-pilot/redesign/phase1-bank.v3.json').read_text())
class GuidedDataChecks(unittest.TestCase):
 def test_independent_22_cases(self):
  r=checker.check(BANK);self.assertEqual(r['errors'],[]);self.assertEqual(r['questions'],22);self.assertGreater(r['arithmetic_traces_checked'],150)
 def test_bad_stored_answer_and_printed_equality(self):
  b=copy.deepcopy(BANK);b['families'][0]['cases'][0]['values']['Fx']+=1;self.assertTrue(checker.check(b)['errors'])
  b=copy.deepcopy(BANK);b['families'][0]['variants'][0]['presentation']['steps'][0]['worked'][0]['tex']='F_x={{F}}+1=999';self.assertTrue(checker.check(b)['errors'])
 def test_missing_or_wrong_symbolic_relation_rejected(self):
  b=copy.deepcopy(BANK);w=b['families'][0]['variants'][0]['presentation']['steps'][0]['worked'][0];w['tex']=w['tex'].split('=',2)[2];self.assertTrue(any('symbolic formula' in x for x in checker.check(b)['errors']))
  b=copy.deepcopy(BANK);w=b['families'][0]['variants'][0]['presentation']['steps'][0]['worked'][0];w['formula']=r'F_x=F \sin(\theta)';w['tex']=w['formula']+'='+w['tex'].split('=',2)[2];self.assertTrue(checker.check(b)['errors'])
 def test_committed_phase1_bank_is_frozen(self):
  path='frontend/notes/data/qb/case-pilot/redesign/phase1-bank.v2.json';self.assertEqual((ROOT/path).read_bytes(),subprocess.check_output(['git','show','9c548ed:'+path],cwd=ROOT))
 def test_formula_coincidence_and_known_wrong_value_rejected(self):
  b=copy.deepcopy(BANK);f=b['families'][0];f['variants'][0]['presentation']['steps'][0]['formula']['choices'][1]=f['variants'][0]['presentation']['steps'][0]['formula']['choices'][0];self.assertTrue(any('coincides' in x for x in checker.check(b)['errors']))
  b=copy.deepcopy(BANK);f=b['families'][0];m=f['cases'][0]['presentation']['steps']['x/component']['mistakes'][0];m['value']=f['cases'][0]['values']['Fx'];m['trace']='F_x';self.assertTrue(checker.check(b)['errors'])
 def test_decision_key_and_missing_reasons_rejected(self):
  b=copy.deepcopy(BANK);f=next(f for f in b['families'] if f['id']=='core_feasibility');f['items'][0]['steps'][0]['answer']=[0];self.assertTrue(checker.check(b)['errors'])
  b=copy.deepcopy(BANK);f=next(f for f in b['families'] if f['id']=='core_motion_reasoning');f['items'][0]['steps'][0]['reasons']=[];self.assertTrue(checker.check(b)['errors'])
 def test_fake_highlights_and_unasked_slots_rejected(self):
  b=copy.deepcopy(BANK);b['families'][0]['variants'][0]['presentation']['givens'][0]['phrase']='Not in the question';self.assertTrue(checker.check(b)['errors'])
  b=copy.deepcopy(BANK);f=next(f for f in b['families'] if f['id']=='core_obstacle');f['variants'][0]['targets']=['t','y','margin'];self.assertTrue(any('slot' in x for x in checker.check(b)['errors']))
 def test_earlier_banks_and_attempt_renderers_are_byte_identical(self):
  paths=['frontend/notes/data/qb/case-pilot/bank.json','frontend/notes/data/qb/case-pilot/core-bank.json','experiments/qb/case_authoring/bank.reviewed.json','experiments/qb/case_authoring/core/bank.json','frontend/notes/llm-case-flow.js','frontend/notes/llm-case-pilot.js','frontend/notes/solve-view.js','frontend/notes/solve-guided.js']
  for p in paths:self.assertEqual((ROOT/p).read_bytes(),subprocess.check_output(['git','show','2d00557:'+p],cwd=ROOT),p)
if __name__=='__main__':unittest.main()
