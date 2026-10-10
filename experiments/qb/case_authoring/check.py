"""Independent authoring-only arithmetic checks. Never used by the student page."""
import json, math, re
from pathlib import Path
from author import PROFILES
from trace import trace_value,validate_trace,trace_dimensions

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def reference(fid,v):
 if fid=='components':
  return {'Fx':v['F']*math.cos(math.radians(v['theta'])),'Fy':v['F']*math.sin(math.radians(v['theta']))}
 if fid=='circular':return {'ac':v['v']**2/v['r']}
 if fid=='projectile':
  ux,uy=v['u']*v['cosine'],v['u']*v['sine'];T=2*uy/v['g']
  return {'ux':ux,'uy':uy,'T':T,'R':ux*T}
 if fid=='range_comparison':
  r=v['s2']*v['c2']/(v['s1']*v['c1']);return {'ratio':r,'R2':v['R1']*r}
 if fid=='horizontal_release':
  t=math.sqrt(2*v['h']/v['g']);return {'t':t,'x':v['u']*t}
 if fid=='river':
  cross=math.sqrt(v['vb']**2-v['vr']**2);td=v['width']/v['vb'];return {'td':td,'drift':v['vr']*td,'cross_speed':cross,'to':v['width']/cross}
 raise ValueError('No independent checker registered for '+fid)

def check(bank):
 errors=[];cases=0;questions=0;traces=0;collisions=0;ranks=[]
 if sorted(f['id'] for f in bank['families'])!=sorted(PROFILES):errors.append('Expected six registered families')
 for f in bank['families']:
  fid=f['id'];p=PROFILES[fid];qs={q['id']:q for q in f['quantities']}
  if set(qs)!=set(p['values']):errors.append(fid+': quantity IDs differ')
  for k,q in qs.items():
   if q['unit']!=p['units'][k]:errors.append(fid+': wrong unit for '+k)
  variants={v['id']:v for v in f['variants']}
  if set(variants)!=set(p['variants']):errors.append(fid+': variant IDs differ')
  if len(f['cases'])!=3:errors.append(fid+': expected three cases')
  for variant in variants.values():
   vid=variant['id']
   if variant['givens']!=p['given']:errors.append(fid+'/'+vid+': expected given roles')
   if variant['targets']!=p['variants'][vid]:errors.append(fid+'/'+vid+': expected targets')
   if [s['target'] for s in variant['steps']]!=p['steps'][vid]:errors.append(fid+'/'+vid+': wrong solving sequence')
   if '2' not in variant['ask'] and 'two' not in variant['ask'].lower():errors.append(fid+'/'+vid+': state two decimal places')
   refs=set(re.findall(r'\{\{(\w+)\}\}',variant['stem']+' '+variant['ask']))
   if not refs.issubset(set(variant['givens'])):errors.append(fid+'/'+vid+': answer leak in question')
   available=set(variant['givens'])
   for step in variant['steps']:
    if f['version']>=2:
     grading=step.get('grading',{})
     if not isinstance(grading.get('dp'),int) or not 0<=grading.get('dp',-1)<=8 or not 0<=grading.get('practice_percent',-1)<=10:errors.append(fid+'/'+vid+': invalid grading')
    if not set(re.findall(r'\{\{(\w+)\}\}',step['hint'])).issubset(available):errors.append(fid+'/'+vid+': answer leak in hint')
    available.add(step['target'])
    for key,idx in [('formula_choices','correct_formula_index'),('substitution_choices','correct_substitution_index')]:
     if len(step[key])!=3 or len(set(step[key]))!=3 or step[idx] not in range(3):errors.append(fid+': invalid choices')
    if len(step['hint'])>220:errors.append(fid+': oversized hint')
  seen=set()
  for c in f['cases']:
   cases+=1;v=c['values'];name=fid+'/'+c['id']
   if set(v)!=set(p['values']) or any(not isinstance(n,(int,float)) or isinstance(n,bool) or not math.isfinite(n) for n in v.values()):errors.append(name+': invalid values');continue
   inputs=tuple(v[k] for k in p['given'])
   if inputs in seen:errors.append(name+': repeated inputs')
   seen.add(inputs)
   if fid=='components' and not (10<=v['F']<=40 and v['theta'] in [30,120,210]):errors.append(name+': component bounds')
   if fid=='circular' and not (2<=v['v']<=8 and 2<=v['r']<=10 and 0<v['ac']<=15):errors.append(name+': circular bounds')
   if fid in ['projectile','horizontal_release'] and v['g']!=10:errors.append(name+': gravity')
   if fid=='projectile' and not (8<=v['u']<=25 and abs(v['sine']**2+v['cosine']**2-1)<1e-8):errors.append(name+': projectile values')
   if fid=='range_comparison':
    if not 10<=v['R1']<=45:errors.append(name+': R1 bounds')
    for n in [1,2]:
     if abs(v['s'+str(n)]**2+v['c'+str(n)]**2-1)>1e-8:errors.append(name+': angle pair')
   if fid=='horizontal_release' and not (5<=v['h']<=50 and 3<=v['u']<=12):errors.append(name+': release values')
   if fid=='river' and not (2<=v['vb']<=8 and 0<v['vr']<v['vb'] and 30<=v['width']<=200):errors.append(name+': crossing values');continue
   try:expected=reference(fid,v)
   except (ValueError,ZeroDivisionError):errors.append(name+': unphysical inputs');continue
   for key,value in expected.items():
    if abs(v[key]-value)>0.00011:errors.append(name+': '+key+' disagrees: '+str(v[key])+' vs '+str(round(value,6)))
   for vid,variant in variants.items():
    questions+=1;opts=c['options'][vid];idx=c['correct_option_index'][vid];target=variant['targets'][-1]
    if len(opts)!=4 or idx not in range(4):errors.append(name+'/'+vid+': invalid option key');continue
    if len({round(o['value'],2) for o in opts})!=4:errors.append(name+'/'+vid+': duplicate options')
    hits=[i for i,o in enumerate(opts) if abs(o['value']-v[target])<0.0051]
    if hits!=[idx]:errors.append(name+'/'+vid+': answer key mismatch')
    ranks.append(1+sum(o['value']<opts[idx]['value'] for o in opts))
    if any(len(o['working'])>200 for o in opts):errors.append(name+'/'+vid+': oversized option working')
    for o in opts:
     try:
      result=validate_trace(o['working'],v,f['quantities'],target=target);traces+=1
      if abs(result-o['value'])>.0052:errors.append(name+'/'+vid+': option working disagrees with option')
      if f['version']>=2:
       dims={'1':(0,0,0),'N':(1,1,-2),'m':(0,1,0),'s':(0,0,1),'m/s':(0,1,-1),'m/s^2':(0,1,-2)}
       if trace_dimensions(o['working'],f['quantities'])!=dims[qs[target]['unit']]:errors.append(name+'/'+vid+': option calculation has the wrong dimensions')
     except Exception as e:errors.append(name+'/'+vid+': unsupported option working: '+str(e))
    for step in variant['steps']:
     for tex,kind in [(step['working'],'working'),(step['substitution_choices'][step['correct_substitution_index']],'substitution'),(step['formula_choices'][step['correct_formula_index']],'formula')]:
      try:
       result=validate_trace(tex,v,f['quantities'],degrees=kind=='formula',target=step['target']);traces+=1
       if abs(result-v[step['target']])>.0052:errors.append(name+'/'+vid+': '+kind+' disagrees with expected step')
      except Exception as e:errors.append(name+'/'+vid+': unsupported '+kind+': '+str(e))
     if f['version']>=2:
      for key,index,degrees in [('formula_choices','correct_formula_index',True),('substitution_choices','correct_substitution_index',False)]:
       for choice_index,tex in enumerate(step[key]):
        if choice_index==step[index]:continue
        try:
         wrong=trace_value(tex,v,f['quantities'],degrees=degrees)
         if abs(wrong-v[step['target']])<.0052:errors.append(name+'/'+vid+': wrong method coincides with correct step');collisions+=1
        except Exception as e:errors.append(name+'/'+vid+': unsupported wrong-method probe: '+str(e))
   for fig in c.get('figures',[]):
    if fig['tool']!='vectors':errors.append(name+': unregistered figure tool')
    if fid=='components':
     fv=fig['params']['vectors'][0]
     if fv['magnitude']!=v['F'] or fv['angle']!=v['theta'] or fig['params'].get('show_components') or fig['params'].get('show_resultant'):errors.append(name+': figure differs/leaks answer')
  if fid=='range_comparison':
   ratios=[c['values']['ratio'] for c in f['cases']]
   if not (any(abs(x-1)<1e-8 for x in ratios) and any(x<1 for x in ratios) and any(x>1 for x in ratios)):errors.append(fid+': missing equal/increase/decrease')
 # Model text is treated as data: no generated HTML, JS, or privileged TeX commands.
 def texts(x):
  if isinstance(x,str):yield x
  elif isinstance(x,dict):
   for y in x.values():yield from texts(y)
  elif isinstance(x,list):
   for y in x:yield from texts(y)
 for s in texts(bank):
  if re.search(r'<(?:script|iframe|img)|javascript:|\\(?:href|url|htmlClass|htmlId|htmlData|includegraphics)',s,re.I):errors.append('Untrusted markup in author content')
 return {'families':len(bank['families']),'cases':cases,'questions':questions,'arithmetic_traces_checked':traces,'wrong_method_collisions':collisions,'option_rank_counts':{str(i):ranks.count(i) for i in range(1,5)},'errors':errors,'independent_math_pass':not errors,'subject_approval':'pending','exam_difficulty':'uncalibrated','runtime_calculations':0}

if __name__=='__main__':
 bank=json.loads((HERE/'bank.reviewed.json').read_text());result=check(bank)
 (HERE/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result));raise SystemExit(bool(result['errors']))
