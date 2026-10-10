"""Explicit v2 editorial repair of the measured v1 trial. No model calls.

The immutable v1 bank and original provider replies remain available. Arithmetic
used to repair stored review data is authoring-only; students receive supplied JSON.
"""
import copy,json,math
from pathlib import Path
from trace import trace_value
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def repair():
 bank=json.loads((HERE/'archive/bank.reviewed.v1.json').read_text())
 original=copy.deepcopy(bank)
 for f in bank['families']:
  f['version']=2
  f['provenance']['v2_review']='Editorial repair of the original Muse draft; no additional model call'
  for variant in f['variants']:
   for step in variant['steps']:
    step['grading']={'dp':2,'practice_percent':5 if step['target'] in variant['targets'] and f['id']!='components' else 0}
  if f['id']=='circular':
   s=f['variants'][0]['steps'][0]
   s['formula_choices']=[r'a_c=\frac{v^2}{2r}',r'a_c=\frac{v^2}{r}',r'a_c=\frac{4v^2}{r}'];s['correct_formula_index']=1
   s['substitution_choices']=[r'\frac{{{v}}^2}{2\times {{r}}}',r'\frac{{{v}}^2}{{{r}}}',r'\frac{4\times {{v}}^2}{{{r}}}'];s['correct_substitution_index']=1
   for c,v,r in zip(f['cases'],[4.5,6.4,5.5],[3.5,7.5,3]):c['values']={'v':v,'r':r,'ac':round(v*v/r,10)}
   expressions=[
    [r'{{v}}^2 / {{r}}',r'{{v}}^2 / ({{r}}/2)',r'(2{{v}})^2 / {{r}}',r'(3{{v}})^2 / {{r}}'],
    [r'{{v}}^2 / (4{{r}})',r'{{v}}^2 / (2{{r}})',r'{{v}}^2 / {{r}}',r'(2{{v}})^2 / {{r}}'],
    [r'{{v}}^2 / (2{{r}})',r'{{v}}^2 / {{r}}',r'{{v}}^2 / ({{r}}/2)',r'(2{{v}})^2 / {{r}}']]
   for c,exprs in zip(f['cases'],expressions):set_options(c,'acceleration','ac',exprs)
  if f['id']=='projectile':
   c=f['cases'][0]
   set_options(c,'range','R',[r'{{ux}}\times {{T}}',r'{{uy}}\times {{T}}',r'{{ux}}\times {{T}}/2',r'{{uy}}\times {{T}}/2'])
  if f['id']=='horizontal_release':
   f['cases'][0]['values']={'u':4.5,'h':11.25,'g':10,'t':1.5,'x':6.75}
   t,x=f['variants'][0]['steps']
   t['formula_choices']=[r't=\frac{h}{u}',r't=\sqrt{\frac{2h}{g}}',r't=\sqrt{\frac{h}{g}}'];t['correct_formula_index']=1
   t['substitution_choices']=[r'\sqrt{\frac{{{h}}}{{{g}}}}',r'\frac{{{h}}}{{{u}}}',r'\sqrt{\frac{2\times {{h}}}{{{g}}}}'];t['correct_substitution_index']=2
   x['formula_choices']=[r'x=u\times t',r'x=2u\times t',r'x=\frac{u^2}{g}'];x['correct_formula_index']=0
   x['substitution_choices']=[r'{{u}}\times {{t}}',r'2\times {{u}}\times {{t}}',r'\frac{{{u}}^2}{{{g}}}'];x['correct_substitution_index']=0
   expressions=[
    [r'{{u}}\times {{t}}',r'2{{u}}\times {{t}}',r'{{u}}^2/{{g}}',r'{{u}}\sqrt{ {{h}}/{{g}} }'],
    [r'{{u}}\times {{t}}',r'2{{u}}\times {{t}}',r'{{u}}\times {{t}}/2',r'{{u}}\sqrt{ {{h}}/{{g}} }'],
    [r'{{u}}\times {{t}}',r'{{u}}^2/{{g}}',r'{{u}}^2/(2{{g}})',r'{{u}}\sqrt{ {{h}}/{{g}} }']]
   for c,exprs in zip(f['cases'],expressions):set_options(c,'landing_distance','x',exprs)
  if f['id']=='range_comparison':
   ratio,out=f['variants'][0]['steps']
   ratio['formula_choices']=[r'r=\frac{s_2}{s_1}',r'r=\frac{s_2 c_2}{s_1 c_1}',r'r=\frac{c_2}{c_1}'];ratio['correct_formula_index']=1
   # Braced labels keep quantity colouring and independent substitution unambiguous.
   ratio['formula_choices']=[s.replace('s_1','s_{1}').replace('s_2','s_{2}').replace('c_1','c_{1}').replace('c_2','c_{2}') for s in ratio['formula_choices']]
   ratio['substitution_choices']=[r'{{s2}}/{{s1}}',r'{{c2}}/{{c1}}',r'({{s2}}\times {{c2}})/({{s1}}\times {{c1}})'];ratio['correct_substitution_index']=2
   ratio['reasoning_after_choice']=r'$R=u^2\sin(2\theta)/g$. The launch speed and gravity are shared, so $R_2/R_1=\sin(2\theta_2)/\sin(2\theta_1)=s_2c_2/(s_1c_1)$.'
   out['formula_choices']=[r'R_{2}=R_{1}\frac{s_{2}}{c_{2}}',r'R_{2}=R_{1}\frac{c_{2}}{s_{2}}',r'R_{2}=R_{1}\times r'];out['correct_formula_index']=2
   out['substitution_choices']=[r'{{R1}}\times {{ratio}}',r'{{R1}}\times {{s2}}/{{c2}}',r'{{R1}}\times {{c2}}/{{s2}}'];out['correct_substitution_index']=0
   expressions=[
    [r'{{R1}}\times {{ratio}}',r'{{R1}}\times {{s2}}',r'{{R1}}\times {{c2}}',r'{{R1}}\times {{s2}}\times {{c2}}'],
    [r'{{R1}}\times {{ratio}}',r'{{R1}}/{{ratio}}',r'{{R1}}\times {{s2}}\times {{c2}}',r'{{R1}}\times {{s2}}/{{c2}}'],
    [r'{{R1}}\times {{ratio}}',r'{{R1}}/{{ratio}}',r'{{R1}}\times {{c2}}/{{s2}}',r'{{R1}}\times {{s1}}/{{s2}}']]
   for c,exprs in zip(f['cases'],expressions):set_options(c,'new_range','R2',exprs)
  if f['id']=='river':
   for c in f['cases']:
    exprs=[r'{{vr}}\times {{td}}',r'{{vb}}\times {{td}}',r'{{vr}}\times {{width}}/({{vb}}+{{vr}})',r'{{vr}}\times {{to}}']
    if c['id']=='rv2':exprs=[r'{{vr}}\times {{td}}',r'{{vb}}\times {{td}}',r'{{vr}}\times {{width}}/({{vb}}-{{vr}})',r'{{vr}}\times {{to}}']
    set_options(c,'drift','drift',exprs)
 edits=[]
 def diff(a,b,path):
  if isinstance(a,dict) and isinstance(b,dict):
   for k in b:
    if k not in a:edits.append({'path':path+'.'+k,'before':None,'after':b[k]})
    else:diff(a[k],b[k],path+'.'+k)
  elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
   for j,(x,y) in enumerate(zip(a,b)):diff(x,y,path+'.'+str(j))
  elif a!=b:edits.append({'path':path,'before':a,'after':b})
 diff(original,bank,'bank')
 report={'source':'immutable reviewed v1 bank','model_calls':0,'paid_tokens':0,'paid_cost_usd':0,'editorial_fields_changed':len(edits),'edits':edits,'policy':'All v2 answers remain in_review; original provider outputs and v1 questions unchanged.'}
 for path,value in [(HERE/'bank.reviewed.json',bank),(HERE/'fixes.review.json',report),(ROOT/'frontend/notes/data/qb/case-pilot/bank.json',bank),(ROOT/'frontend/notes/data/qb/case-pilot/bank.v2.json',bank)]:path.write_text(json.dumps(value,indent=2)+'\n')
 return report

def set_options(case,variant,target,expressions):
 opts=[]
 for expression in expressions:
  value=round(trace_value(expression,case['values']),2)
  opts.append({'value':value,'working':expression+' = '+format(value,'.2f')})
 case['options'][variant]=opts
 hits=[k for k,o in enumerate(opts) if abs(o['value']-case['values'][target])<.0051]
 if len(hits)!=1:raise ValueError('Ambiguous option set '+case['id']+'/'+variant)
 case['correct_option_index'][variant]=hits[0]

if __name__=='__main__':
 r=repair();print(json.dumps({'fields_changed':r['editorial_fields_changed'],'paid_calls':0}))
