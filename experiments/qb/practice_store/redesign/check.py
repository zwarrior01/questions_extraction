"""Independent Phase 1 mathematics + presentation contract. Offline only."""
import importlib.util,json,math,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];BASE=ROOT/'experiments/qb/case_authoring'
sys.path.insert(0,str(BASE))
from trace import validate_trace,trace_value,trace_dimensions

def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
basic=load('phase1_basic',BASE/'check.py');core=load('phase1_core',BASE/'core/check.py')

def check(bank):
 errors=[];traces=0;decisions=0;questions=0
 def fail(tag,msg):errors.append(tag+': '+msg)
 if bank.get('schema')!='qx-guided-cases/v2' or bank.get('status')!='in_review':fail('bank','schema or status')
 for f in bank['families']:
  if f.get('schema_version')!=2 or f['version']<=f['provenance']['previous_version']:fail(f['id'],'new schema/version required')
  if f.get('kind')=='decision':
   for c in f['items']:
    questions+=1;r=c['reference'];p=c.get('presentation',{})
    if not 1<=len(p.get('steps',[]))<=4:fail(c['id'],'tab count')
    for s in c['steps']:
     decisions+=1
     if not 3<=len(s['choices'])<=4 or len(s.get('reasons',[]))!=len(s['choices']) or not all(s['reasons']):fail(c['id'],'options need reasons')
     if r['rule']=='range_feasibility':
      fraction=r['R']*r['g']/r['u']**2;tag='none' if fraction>1 else 'one' if math.isclose(fraction,1) else 'two'
     else:
      if r['rule']=='circle_rightmost':
       # Derive v and a via the independent existing symbolic geometry.
       core.decision_reference(c)
       tag={'velocity':'up','acceleration':'left','why':'direction'}[s['id']]
      else:
       vx,vy=r['velocity'];ax,ay=r['acceleration'];dot=vx*ax+vy*ay
       tag={'velocity':'right_up' if vy>0 else 'right' if vy==0 else 'right_down','acceleration':'down','speed':'increasing' if dot>0 else 'decreasing' if dot<0 else 'stationary'}[s['id']]
     expected=[s['choice_tags'].index(tag)]
     if expected!=s['answer']:fail(c['id'],'independently derived decision key')
   continue
  qs={q['id']:q for q in f['quantities']}
  for c in f['cases']:
   values=c['values'];expected=basic.reference(f['id'],values) if not f['id'].startswith('core_') else core.reference(f['id'],values,c)
   for id,value in expected.items():
    if abs(values[id]-value)>0.00011:fail(f['id']+'/'+c['id'],'independent answer '+id)
   for v in f['variants']:
    questions+=1;tag=f['id']+'/'+c['id']+'/'+v['id'];p=v.get('presentation',{});available=set(v['givens']);slots=v['givens']+v['targets']
    if len(slots)>6 or not 1<=len(p.get('steps',[]))<=3 or len(v['targets'])>3:fail(tag,'slot/tab/asked limit')
    if not p.get('asked_phrase') or p['asked_phrase'] not in v['ask']:fail(tag,'asked highlight')
    if [g['quantity'] for g in p.get('givens',[])]!=v['givens']:fail(tag,'given registry')
    refs=set(re.findall(r'\{\{(\w+)\}\}',v['stem']+' '+v['ask']))
    if not refs<=available:fail(tag,'stem reveals unknown values')
    for g in p['givens']:
     if g['phrase'] not in v['stem']:fail(tag,'highlight phrase absent from stem')
     if not set(re.findall(r'\{\{(\w+)\}\}',g['phrase']))<=available:fail(tag,'highlight reveals answer')
    for s in p['steps']:
     target=s['target'];raw=next(x for x in v['steps'] if x['target']==target);dp=raw['grading']['dp'];tol=.5*10**-dp+.000001
     if raw['grading']['practice_percent']>0 and abs(values[target])<=raw['grading'].get('near_zero_below',0) and 'absolute_tolerance' not in raw['grading']:fail(tag,'near-zero rule')
     for hint in s['hints']:
      if not set(re.findall(r'\{\{(\w+)\}\}',hint))<=available:fail(tag,'hint leaks unsolved value')
     if s.get('formula'):
      form=s['formula']
      if len(form['choices'])!=3 or len(form['reasons'])!=3:fail(tag,'formula options/reasons')
      for k,tex in enumerate(form['choices']):
       try:
        val=validate_trace(tex,values,f['quantities'],degrees=True,target=target);traces+=1
        if k==form['answer'] and abs(val-values[target])>tol:fail(tag,'wrong formula key')
        if k!=form['answer'] and abs(val-values[target])<=tol:fail(tag,'wrong method coincides')
       except Exception as e:fail(tag,'formula trace '+str(e))
     for w in s['worked']:
      if f['provenance'].get('worked_formula_revision'):
       relation=w.get('formula','')
       if not relation or '{{' in relation or not w['tex'].startswith(relation+'='):
        fail(tag,'worked step must show the symbolic formula before substitution')
      try:
       val=validate_trace(w['tex'],values,f['quantities'],degrees=w.get('degrees',False),target=w['target']);traces+=1
       if abs(val-values[w['target']])>.0052:fail(tag,'worked answer differs')
      except Exception as e:fail(tag,'worked trace '+str(e))
      available.add(w['target'])
     entry=c['presentation']['steps'][v['id']+'/'+s['id']]
     for fig in entry['figures']:
      params=fig['params']
      if f['id'] in ['components','projectile']:
       vec=params['vectors'][0];magnitude=values['F'] if f['id']=='components' else values['u'];angle=values['theta'] if f['id']=='components' else math.degrees(math.atan2(values['sine'],values['cosine']))
       if not math.isclose(vec['magnitude'],magnitude) or not math.isclose(vec['angle'],angle) or params.get('show_components') or params.get('show_resultant'):fail(tag,'figure differs from givens or reveals components')
      elif f['id']=='core_obstacle':
       wall=next(x for x in params['items'] if x['id']=='wall')
       if wall['from']!=[values['d'],0] or wall['to']!=[values['d'],values['wall']]:fail(tag,'wall figure differs from givens')
     for m in entry['mistakes']:
      try:
       val=trace_value(m['trace'],values,f['quantities'],degrees=True);traces+=1
       if abs(val-m['value'])>.000001:fail(tag,'stored wrong-method value')
       if abs(val-values[target])<=tol:fail(tag,'known wrong method equals correct')
      except Exception as e:fail(tag,'mistake trace '+str(e))
     if s['figure_from_case'] and not entry['figures']:fail(tag,'missing step figure')
    if not set(v['targets'])<=available:fail(tag,'missing final answer')
    final=v['targets'][-1];opts=c['options'][v['id']];key=c['correct_option_index'][v['id']]
    if len(opts)!=4 or len({round(o['value'],2) for o in opts})!=4:fail(tag,'duplicate options')
    for k,o in enumerate(opts):
     try:
      val=validate_trace(o['working'],values,f['quantities'],target=final);traces+=1
      if abs(val-o['value'])>.0052:fail(tag,'option working')
      if not o.get('reason'):fail(tag,'missing option reason')
      if k!=key and abs(o['value']-values[final])<=.0052:fail(tag,'ambiguous option')
     except Exception as e:fail(tag,'option trace '+str(e))
  # Also run the pre-existing core reference for the rewritten obstacle family.
  if f['id']=='core_obstacle':errors.extend(core.check({'families':[f]})['errors'])
 return {'families':len(bank['families']),'questions':questions,'arithmetic_traces_checked':traces,'decision_steps_checked':decisions,'errors':errors,'paid_model_calls':0,'subject_approval':'pending'}
if __name__=='__main__':
 b=json.loads((ROOT/'frontend/notes/data/qb/case-pilot/redesign/phase1-bank.v3.json').read_text());r=check(b)
 out=Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'validation.json';out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='errors'}|{'errors':len(r['errors'])}))
 if r['errors']:print('\n'.join(r['errors'][:8]),file=sys.stderr)
 raise SystemExit(bool(r['errors']))
