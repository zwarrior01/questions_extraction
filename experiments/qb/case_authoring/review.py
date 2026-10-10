"""Explicit, repeatable editorial fixes. Original provider replies remain unchanged."""
import copy,json
from pathlib import Path
from author import PROFILES,write
HERE=Path(__file__).resolve().parent
STAGES={
 'components':(1,'Single relation, then signs from the stated direction.'),
 'circular':(1,'Apply one circular-motion relation.'),
 'projectile':(2,'Resolve launch velocity, then connect vertical and horizontal motion.'),
 'horizontal_release':(2,'Choose the physical time from vertical motion, then use horizontal motion.'),
 'range_comparison':(3,'Compare two launches and eliminate an unknown shared speed.'),
 'river':(3,'Distinguish headings and combine perpendicular velocity components.')}
REFS={
 'components':['4.3','4.4'], 'circular':['4.14','4.16'], 'projectile':['4.11','4.17'],
 'range_comparison':['4.5','4.11'], 'horizontal_release':['4.24'], 'river':['4.34']}

def review():
 families=[]
 for name in ['foundation','projectile','horizontal_release','transfer']:
  families.extend(json.loads((HERE/'runs'/name/'draft.json').read_text())['families'])
 raw={'schema':'qx-llm-cases/v1','status':'in_review','chapter':'Class 11 Physics — Motion in a Plane','families':families}
 write(HERE/'bank.raw.json',raw)
 bank=copy.deepcopy(raw);edits=[]
 def change(obj,key,value,why,path):
  old=obj[key]
  if old!=value:obj[key]=value;edits.append({'path':path+'.'+key,'before':old,'after':value,'reason':why})
 for f in bank['families']:
  fid=f['id'];f['stage'],f['stage_reason']=STAGES[fid];f['version']=1
  f['provenance']={'origin':'original LLM-authored case family, editorially reviewed','exemplar_consulted':True,'source_items':REFS[fid],'source_text_sent':False,'subject_approval':'pending','difficulty_claim':'Reasoning progression, not calibrated exam difficulty'}
  q={x['id']:x for x in f['quantities']}
  if fid=='range_comparison':
   for k in ['s1','c1','s2','c2']:change(q[k],'label',k[0]+'_{'+k[1]+'}','Use the same shorthand in formulas and quantity definitions',fid+'.quantities.'+k)
  for v in f['variants']:
   path=fid+'.'+v['id']
   replacements={
    'components':{'x':'Find the signed x-component in N to two decimal places.','y':'Find the signed y-component in N to two decimal places.'},
    'circular':{'acceleration':'Find the magnitude of centripetal acceleration in m/s^2 to two decimal places.'},
    'projectile':{'flight_time':'Find the total flight time in seconds to two decimal places.','range':'Find the horizontal range in metres to two decimal places.'},
    'horizontal_release':{'landing_distance':'Find the flight time in seconds and the horizontal landing distance in metres. Give each to two decimal places.'},
    'river':{'drift':'Find the crossing time in seconds and downstream drift in metres, both to two decimal places.','opposite_time':'Find the cross-river speed in m/s and crossing time in seconds, both to two decimal places.'}}
   if fid in ['components','circular']:
    cleaned=v['stem'].rsplit(' What is ',1)[0]
    if cleaned!=v['stem']:change(v,'stem',cleaned,'Avoid repeating the question before the explicit ask',path)
   if fid in replacements:change(v,'ask',replacements[fid][v['id']],'Remove answer-value placeholders; make all requested units and precision explicit',path)
   if fid=='horizontal_release':change(v,'stem','A simulation releases a small particle horizontally at {{u}} m/s from a height of {{h}} m above a level surface. Its initial vertical velocity is zero. Ignore air resistance and take g = {{g}} m/s^2.','State units and use a setting that accommodates the full height range',path)
   for si,s in enumerate(v['steps']):
    sp=path+'.steps.'+str(si)
    import re
    symbolic=[re.sub(r'\{\{(\w+)\}\}',lambda m:q[m[1]]['label'],t) for t in s['formula_choices']]
    change(s,'formula_choices',symbolic,'Formula choices must contain symbols, not filled answer values',sp)
    if fid=='components':
     target=s['target'];change(s,'hint','The angle is measured from positive x. Identify the adjacent/opposite component and its sign.','Avoid revealing the expected numeric component in a hint',sp)
     change(s,'substitution_choices',[t.replace('{{theta}}','{{theta}}^\\circ') for t in s['substitution_choices']],'Specify degrees in the substituted trigonometric expressions',sp)
    if fid=='circular':change(s,'hint','The acceleration depends on speed and the curvature of the path. Check which relationship has acceleration units.','Avoid the expected-value placeholder in a hint',sp)
    if fid=='horizontal_release':
     change(s,'working',s['working'].replace('{{'+s['target']+'}}=',q[s['target']]['label']+'=',1),'Use the quantity symbol on the left of a worked equation',sp)
    if fid=='range_comparison' and s['target']=='ratio':
     change(s,'hint','Write a range relation for each launch. Which quantities are shared and cancel in their ratio?','Ask for reasoning before revealing the proportionality',sp)
   # Keep ratio denominator and step values internally consistent at the displayed precision.
  if fid=='range_comparison':
   for c in f['cases']:
    if c['id']=='rc2':change(c['values'],'ratio',1.7857142857,'Keep additional intermediate digits so the shown multiplication rounds to 50.00',fid+'.'+c['id']+'.values')
  if fid=='river':
   for v in f['variants']:
    if v['id']=='opposite_time':change(v['steps'][-1],'hint','Use the component that moves the boat across the river, rather than its full speed relative to water.','Explain the relevant quantity rather than give an answer comparison',fid+'.opposite_time.steps.1')
 bank['families'].sort(key=lambda f:(f['stage'],list(PROFILES).index(f['id'])))
 write(HERE/'bank.reviewed.json',bank)
 write(HERE/'review.json',{'reviewer':'Codex','subject_approval':'pending','fields_changed':len(edits),'edits':edits,'raw_provider_replies_unchanged':True})
 return bank
if __name__=='__main__':
 b=review();print(json.dumps({'families':len(b['families']),'review_edits':len(json.loads((HERE/'review.json').read_text())['edits'])}))
