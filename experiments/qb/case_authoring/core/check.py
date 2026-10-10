"""Independent, offline checks of stored core items, including graph geometry.
Does not import build.py or a runtime physics engine. Numerical and decision
references are derived from definitions/equations, except explicit quantity
classification, whose vector/scalar definitions are recorded separately.
"""
import json,math,re,sys
from pathlib import Path
import sympy as S
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from trace import validate_trace,trace_value,trace_dimensions
UNITS={'1':(0,0,0),'m':(0,1,0),'m^-1':(0,-1,0),'m/s':(0,1,-1),'m/s^2':(0,1,-2),'s':(0,0,1),'N':(1,1,-2),'rad/s':(0,0,-1),'deg':(0,0,0)}

def reference(fid,v,c):
 if fid=='core_vector_operations':
  A=S.Matrix([v['ax'],v['ay']]);B=S.Matrix([v['bx'],v['by']]);s=A+B;d=A-B
  return {'sx':float(s[0]),'sy':float(s[1]),'dx':float(d[0]),'dy':float(d[1]),'mag':float(s.norm()),'nx':float(s[0]/s.norm()),'ny':float(s[1]/s.norm())}
 if fid=='core_resultant':
  resultant=S.Matrix([v['a']+v['b']*v['cosine'],v['b']*math.sqrt(1-v['cosine']**2)])
  return {'R':float(resultant.norm())}
 if fid=='core_vector_products':
  A=S.Matrix([v['ax'],v['ay'],0]);B=S.Matrix([v['bx'],v['by'],0]);cosine=float(A.dot(B)/(A.norm()*B.norm()));return {'dot':float(A.dot(B)),'cross':float(A.cross(B)[2]),'na':float(A.norm()),'nb':float(B.norm()),'cosine':cosine,'theta':math.degrees(math.acos(cosine))}
 if fid=='core_vector_averages':
  delta=S.Matrix([v['xe']-v['xs'],v['ye']-v['ys']]);dv=S.Matrix([v['vx1']-v['vx0'],v['vy1']-v['vy0']]);assert v['dt']>0 and v['path']>=float(delta.norm())
  avg=delta/v['dt'];acc=dv/v['dt'];return {'avx':float(avg[0]),'avy':float(avg[1]),'vmag':float(avg.norm()),'avg_speed':v['path']/v['dt'],'aax':float(acc[0]),'aay':float(acc[1]),'amag':float(acc.norm())}
 if fid in ['core_planar_motion','core_position_function']:
  t=S.Symbol('t',real=True)
  if fid=='core_planar_motion':x=v['x0']+v['vx0']*t+S.Rational(1,2)*v['ax']*t*t;y=v['y0']+v['vy0']*t+S.Rational(1,2)*v['ay']*t*t
  else:x=v['x0']+v['bx']*t+v['cx']*t*t;y=v['y0']+v['by']*t+v['cy']*t*t
  vx=float(S.diff(x,t).subs(t,v['t']));vy=float(S.diff(y,t).subs(t,v['t']))
  out={'vx':vx,'vy':vy}
  if fid=='core_position_function':out.update(ax=float(S.diff(x,t,2)),ay=float(S.diff(y,t,2)))
  else:out.update(speed=math.hypot(vx,vy),x=float(x.subs(t,v['t'])),y=float(y.subs(t,v['t'])),dx=float(x.subs(t,v['t'])-x.subs(t,0)),dy=float(y.subs(t,v['t'])-y.subs(t,0)))
  return out
 if fid=='core_projectile_vertical':
  uy=S.Symbol('u_y',real=True);t=S.Symbol('t',real=True);y=uy*t-S.Rational(1,2)*v['g']*t*t
  inferred=S.solve(S.Eq(y.subs(t,v['t1']),y.subs(t,v['t2'])),uy)[0]
  component=v['u']*v['sine'];top=component/v['g'];H=float(y.subs({uy:component,t:top}))
  return {'uy':float(inferred),'H':H,'T':2*top,'t2':2*top-v['t1']}
 if fid=='core_trajectory':
  t,x=S.symbols('t x',real=True);yt=v['uy']*t-S.Rational(1,2)*v['g']*t*t
  poly=S.Poly(yt.subs(t,x/v['ux']),x);roots=S.solve(poly.as_expr(),x)
  return {'p':float(poly.nth(1)),'z':float(poly.nth(2)),'R':float(max(roots))}
 if fid=='core_obstacle':
  t=S.Symbol('t',real=True);event=float(S.solve(S.Eq(v['ux']*t,v['d']),t)[0]);height=float((v['uy']*t-v['g']*t*t/2).subs(t,event))
  return {'t':event,'y':height,'margin':height-v['wall']}
 if fid=='core_circular_period':
  distance=2*v['pi']*v['r'];speed=distance/v['period'];omega=speed/v['r'];return {'omega':omega,'v':speed,'ac':speed*omega}
 if fid=='core_velocity_graph':
  p=c['figures'][0]['params']['items'][0];a,b=p['from'],p['to'];slope=(b[1]-a[1])/(b[0]-a[0]);top=a[0]-a[1]/slope
  return {'uy':a[1],'g':-slope,'top':top,'T':2*top,'H':a[1]*(top-a[0])/2,'vend':b[1],'tend':b[0]}
 raise ValueError('Unregistered numerical reference '+fid)

def decision_reference(item):
 r=item['reference'];rule=r['rule']
 if rule=='quantity_classification':return [[{'displacement':1,'speed':0,'acceleration':1}[r['quantity']]]]
 if rule=='equal_magnitude_implications':
  A=S.Matrix([2,1]);B=-A
  assert A.norm()==B.norm() and A!=B and A-B!=S.zeros(2,1)
  return [[1,3]]
 if rule=='perpendicular_relations':
  a,b=S.symbols('a b',positive=True);A=S.Matrix([a,0,0]);B=S.Matrix([0,b,0]);assert A.dot(B)==0
  truths=[A.dot(B)==0,S.simplify((A+B).dot(A+B)-(A-B).dot(A-B))==0,A.cross(B)==S.zeros(3,1),S.simplify((A+B).norm()-A.norm()-B.norm())==0]
  return [[i for i,x in enumerate(truths) if x]]
 if rule=='triangle_segments':
  A=S.Matrix(r['A']);B=S.Matrix(r['B']);fig=item['figures'][0]['params']['items'];lines=[x for x in fig if x['type']=='line'];points={x['id']:S.Matrix(x['at']) for x in fig if x['type']=='point'}
  assert points['P']-points['O']==A and points['Q']-points['P']==B
  assert S.Matrix(lines[0]['to'])-S.Matrix(lines[0]['from'])==A
  assert S.Matrix(lines[1]['to'])-S.Matrix(lines[1]['from'])==B
  assert points['Q']-points['O']==A+B and points['O']-points['Q']==-(A+B)
  return [[0],[1]]
 if rule=='parallelogram_segments':
  A=S.Matrix(r['A']);B=S.Matrix(r['B']);fig=item['figures'][0]['params']['items'];points={x['id']:S.Matrix(x['at']) for x in fig if x['type']=='point'};lines=[x for x in fig if x['type']=='line']
  assert points['P']-points['O']==A and points['R']-points['O']==B and points['Q']-points['O']==A+B
  for line,vector in zip(lines,[A,B,A,B]):assert S.Matrix(line['to'])-S.Matrix(line['from'])==vector
  return [[0],[1]]
 if rule=='velocity_acceleration':
  vx,vy=r['velocity'];ax,ay=r['acceleration'];assert vx>0 and ax==0 and ay<0
  direction=0 if vy>0 else 1 if vy==0 else 2;dot=vx*ax+vy*ay;speed=0 if dot>0 else 1 if dot<0 else 2
  return [[direction],[1],[speed]]
 if rule=='circle_rightmost':
  t=S.Symbol('t',real=True);omega=r['speed']/r['radius'];pos=S.Matrix([r['radius']*S.cos(omega*t),r['radius']*S.sin(omega*t)]);v=pos.diff(t).subs(t,0);a=pos.diff(t,2).subs(t,0)
  assert v[1]>0 and v[0]==0 and a[0]<0 and a[1]==0
  return [[0],[3],[0]]
 if rule=='assertion_reason':
  key=r['case'];t=S.Symbol('t',real=True)
  if key=='gravity_top':A=(S.Matrix([0,-10])==S.zeros(2,1));R=(8-10*S.Rational(4,5)==0);explains=False
  elif key in ['circular','constant_speed']:
   vel=S.Matrix([-S.sin(t),S.cos(t)]);acc=vel.diff(t);speed_squared=S.simplify(vel.dot(vel));direction_changes=(acc!=S.zeros(2,1))
   if key=='circular':A=(speed_squared==1 and direction_changes);R=direction_changes;explains=True
   else:A=not(speed_squared==1 and direction_changes);R=(speed_squared==1);explains=False
  elif key=='uniform_line':A=(S.Matrix([3,4]).diff(t)==S.zeros(2,1));R=True;explains=True
  elif key=='unrelated':
   pos=S.Matrix([S.cos(t),S.sin(t)]);vel=pos.diff(t);acc=vel.diff(t);A=S.simplify(vel.dot(acc))==0;R=S.Matrix([3,4]).norm()==(-S.Matrix([3,4])).norm();explains=False
  elif key in ['horizontal_apex','both_false']:
   vel=S.Matrix([8,4-10*t]);acc=vel.diff(t);apex=vel.subs(t,S.Rational(2,5))
   if key=='horizontal_apex':A=apex[0]!=0;R=acc==S.zeros(2,1)
   else:A=apex==S.zeros(2,1);R=acc.subs(t,S.Rational(2,5))==S.zeros(2,1)
   explains=False
  else:raise ValueError('Unregistered assertion case')
  key=0 if A and R and explains else 1 if A and R else 2 if A else 3 if R else 4
  return [[key]]
 if rule=='range_feasibility':
  s=r['R']*r['g']/r['u']**2
  return [[0 if s>1+1e-9 or s<=0 else 1 if abs(s-1)<1e-9 else 2]]
 raise ValueError('Unregistered decision reference '+rule)

def check(bank):
 errors=[];traces=0;numeric_questions=0;decision_questions=0;decision_steps=0;ranks=[]
 def fail(name,msg):errors.append(name+': '+msg)
 for f in bank['families']:
  if f.get('kind')=='decision':
   for item in f['items']:
    decision_questions+=1;name=f['id']+'/'+item['id']
    try:keys=decision_reference(item)
    except Exception as e:fail(name,'reference '+type(e).__name__);continue
    if len(keys)!=len(item['steps']):fail(name,'decision count disagrees');continue
    for key,s in zip(keys,item['steps']):
     decision_steps+=1
     if sorted(key)!=sorted(s['answer']):fail(name,'decision key disagrees with its referenced proof/geometry')
   continue
  qs={q['id']:q for q in f['quantities']}
  for c in f['cases']:
   name=f['id']+'/'+c['id'];values=c['values']
   if set(values)!=set(qs) or any(type(x) not in [int,float] or not math.isfinite(x) for x in values.values()):fail(name,'missing or nonfinite quantity');continue
   try:expected=reference(f['id'],values,c)
   except Exception as e:fail(name,'reference '+type(e).__name__);continue
   for target,x in expected.items():
    if abs(values[target]-x)>1e-8*max(1,abs(x)):fail(name,'independent answer disagrees: '+target)
   if f['id']=='core_projectile_vertical' and not (0<values['t1']<values['t2']<values['T'] and abs(values['sine']**2+values['cosine']**2-1)<1e-10):fail(name,'invalid same-height events or angle pair')
   if f['id']=='core_obstacle' and not (0<values['t']<2*values['uy']/values['g']):fail(name,'obstacle beyond landing')
   for v in f['variants']:
    numeric_questions+=1;tag=name+'/'+v['id'];available=set(v['givens'])
    refs=set(re.findall(r'\{\{(\w+)\}\}',v['stem']+' '+v['ask']))
    if not refs<=available:fail(tag,'unknown target leaked into stem')
    for s in v['steps']:
     if not set(re.findall(r'\{\{(\w+)\}\}',s['hint']))<=available:fail(tag,'hint reveals unavailable answer')
     target=s['target'];available.add(target);tol=.5*10**-s['grading']['dp']+1e-9
     if s['correct_formula_index'] not in range(3) or s['correct_substitution_index'] not in range(3):fail(tag,'invalid relation key');continue
     for key,index in [('formula_choices','correct_formula_index'),('substitution_choices','correct_substitution_index')]:
      for j,expression in enumerate(s[key]):
       try:
        x=validate_trace(expression,values,f['quantities'],target=target);traces+=1
        if j==s[index] and abs(x-values[target])>tol:fail(tag,'correct '+key+' disagrees')
        if j==s[index]:
         displayed={a:float(format(n,'.4f')) for a,n in values.items()}
         shown=validate_trace(expression,displayed,f['quantities'],target=target)
         if round(shown,s['grading']['dp'])!=round(values[target],s['grading']['dp']):fail(tag,'displayed data change the requested rounded answer: '+target)
        if j!=s[index] and round(x,s['grading']['dp'])==round(values[target],s['grading']['dp']):fail(tag,'wrong method coincides: '+target)
       except Exception as e:fail(tag,'unsupported '+key+': '+str(e))
     try:
      x=validate_trace(s['working'],values,f['quantities'],target=target);traces+=1
      if abs(x-values[target])>tol:fail(tag,'stored working disagrees')
     except Exception as e:fail(tag,'working: '+str(e))
    target=v['targets'][-1];s=next(s for s in v['steps'] if s['target']==target);dp=s['grading']['dp'];tol=.5*10**-dp+1e-9
    opts=c['options'][v['id']];key=c['correct_option_index'][v['id']]
    if len(opts)!=4 or key not in range(4):fail(tag,'invalid final key');continue
    if len({round(o['value'],dp) for o in opts})!=4:fail(tag,'duplicate final values')
    hits=[]
    for j,o in enumerate(opts):
     try:
      calc=validate_trace(o['working'],values,f['quantities'],target=target);traces+=1
      if abs(calc-o['value'])>tol:fail(tag,'option working disagrees')
      if trace_dimensions(o['working'],f['quantities'])!=UNITS[qs[target]['unit']]:fail(tag,'wrong option dimensions')
     except Exception as e:fail(tag,'option: '+str(e))
     if abs(o['value']-values[target])<=tol:hits.append(j)
    if hits!=[key]:fail(tag,'wrong/ambiguous stored final answer')
    ranks.append(1+sum(o['value']<opts[key]['value'] for o in opts))
 return {'numeric_questions':numeric_questions,'decision_questions':decision_questions,'decision_steps_checked':decision_steps,'arithmetic_traces_checked':traces,'option_value_rank_counts':{str(i):ranks.count(i) for i in range(1,5)},'errors':errors,'paid_model_calls':0,'subject_review':'pending','exam_difficulty':'not calibrated','scope':'Stored cases checked independently; quantity classification uses standard definitions. Proof text still requires subject review.'}
if __name__=='__main__':
 bank=json.loads((HERE/'bank.json').read_text());report=check(bank);(HERE/'validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));raise SystemExit(bool(report['errors']))
