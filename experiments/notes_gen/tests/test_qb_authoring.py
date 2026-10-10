"""Small offline checks: no model calls, no source question inputs, protected maths stays fixed."""
import importlib.util,json,unittest,copy
from pathlib import Path
HERE=Path(__file__).resolve().parents[2]/'qb/authoring'
spec=importlib.util.spec_from_file_location('draft',HERE/'draft.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class AuthoringChecks(unittest.TestCase):
 def setUp(self):
  self.b=m.read(HERE/'trajectory-eliminate-time.blueprint.json');self.slots=m.read(HERE/'trajectory-wording-slots.json');self.t=m.read(m.ROOT/self.b['template_path'])
  self.d={f'field{i}':m.get(self.t,f['path']) for i,f in enumerate(self.slots['fields'])}
 def test_original_blueprint_payload_excludes_sources(self):
  payload=m.payload(self.b,self.slots);self.assertNotIn('source_refs',payload['blueprint']);self.assertNotIn('ncert',json.dumps(payload));self.assertNotIn('source_text',payload)
 def test_only_wording_changes(self):
  self.d['field3']='Consider what controls the horizontal motion.';t=m.merge(self.t,self.slots,self.d)
  self.assertEqual(t['chain'],self.t['chain']);self.assertEqual(t['params'],self.t['params']);self.assertEqual(t['steps']['coefficients']['parts'][0]['precision'],{'dp':4})
 def test_identical_patterns_merge_sources_without_source_order(self):
  b=copy.deepcopy(self.b);b['source_refs']=[{'source_id':'another','items':['item']}]
  merged=m.deduplicate([self.b,b]);self.assertEqual(len(merged),1);self.assertEqual(merged[0]['source_refs'],b['source_refs'])
 def test_extra_fields_rejected(self):
  self.d['formula']='malicious replacement'
  with self.assertRaises(ValueError):m.merge(self.t,self.slots,self.d)
 def test_changed_placeholder_rejected(self):
  self.d['field0']=self.d['field0'].replace('{ux:num}','{u:num}')
  with self.assertRaises(ValueError):m.merge(self.t,self.slots,self.d)
 def test_source_metadata_does_not_change_pattern_identity(self):
  b=copy.deepcopy(self.b);b['source_refs']=[{'source':'another'}];self.assertEqual(m.pattern_key(self.b),m.pattern_key(b));b['assumptions'].append('Include drag');self.assertNotEqual(m.pattern_key(self.b),m.pattern_key(b))
 def test_unknown_or_copied_blueprint_is_not_accepted(self):
  b=copy.deepcopy(self.b);b['question_copy_used']=True
  with self.assertRaises(ValueError):m.payload(b,self.slots)
if __name__=='__main__':unittest.main()
