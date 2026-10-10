"""Ensure the independent checker catches corrupted derivatives, coefficients and drawings."""
import json,sys,unittest,copy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'experiments/qb'))
import reference
class CoreReferenceChecks(unittest.TestCase):
 def test_each_family_detects_changed_answer(self):
  for name in ['position_function','trajectory_equation','graphical_addition']:
   t=json.loads((reference.QB/'templates'/f'phys11.mip.{name}.v1.json').read_text());p=json.loads((reference.QB/'instances'/f'phys11.mip.{name}.v1.json').read_text())
   self.assertFalse(reference.check_reference_cases(t))
   for i in p['instances']:self.assertFalse(reference.check_generic(t,i),i['id'])
   i=copy.deepcopy(p['instances'][0]);i['answer']['value']+=1;self.assertTrue(reference.check_generic(t,i))
 def test_drawing_and_choice_are_independently_checked(self):
  t=json.loads((reference.QB/'templates'/'phys11.mip.graphical_addition.v1.json').read_text());i=json.loads((reference.QB/'instances'/'phys11.mip.graphical_addition.v1.json').read_text())['instances'][0]
  bad=copy.deepcopy(i);bad['figure']['params']['vertices'][2]['x']+=1;self.assertTrue(reference.check_generic(t,bad))
  bad=copy.deepcopy(i);p=bad['steps'][0]['parts'][0]
  for o in p['options']:o['correct']=not o['correct']
  self.assertTrue(reference.check_generic(t,bad))
if __name__=='__main__':unittest.main()
