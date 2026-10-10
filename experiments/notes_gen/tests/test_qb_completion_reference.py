"""Independent checks must detect corrupted values, options and figures."""
import copy
import importlib.util
from pathlib import Path
import json
import sys
P=Path(__file__).resolve().parents[2]/'qb';sys.path.insert(0,str(P))
import reference as R
from completion_reference import theorem_checks
QB=P.parents[1]/'frontend/notes/data/qb'
def pair(name,variant):
 t=json.loads((QB/'templates'/f'phys11.mip.{name}.v1.json').read_text());p=json.loads((QB/'instances'/f'phys11.mip.{name}.v1.json').read_text());return t,next(i for i in p['instances'] if i['variant']==variant)
def test_vector_and_motion_counterexamples():assert theorem_checks()
def test_numeric_answer_and_part_corruption_are_caught():
 t,i=pair('proj_synthesis','minimum');a=copy.deepcopy(i);a['steps'][0]['parts'][0]['value']*=1.1;assert R.check_generic(t,a)
 a=copy.deepcopy(i);a['answer']['value']+=2;assert R.check_generic(t,a)
def test_mcq_and_matching_truth_corruption_are_caught():
 for f,v in [('graph_vyt','height_mcq'),('vec_products','matching'),('motion_statements','assertion_reason')]:
  t,i=pair(f,v);a=copy.deepcopy(i);part=next(p for s in a['steps'] for p in s['parts'] if p['kind']=='choice');part['options'][0]['correct']=not part['options'][0]['correct'];assert R.check_generic(t,a)
def test_diagram_and_graph_corruption_are_caught():
 for f,v,k in [('graph_vyt','height','T'),('vec_basics','diagram','x')]:
  t,i=pair(f,v);a=copy.deepcopy(i);a['figure'][k]+=1;assert R.check_generic(t,a)
def test_inverse_rain_and_triple_product_are_checked():
 for f,v in [('relative_frames','inverse_rain'),('vec_products','triple')]:
  t,i=pair(f,v);assert not R.check_generic(t,i);a=copy.deepcopy(i);a['steps'][0]['parts'][0]['value']+=3;assert R.check_generic(t,a)

if __name__ == "__main__":
 import unittest
 tests=[unittest.FunctionTestCase(v) for k,v in sorted(globals().copy().items()) if k.startswith("test_")]
 result=unittest.TextTestRunner(verbosity=1).run(unittest.TestSuite(tests))
 raise SystemExit(not result.wasSuccessful())
