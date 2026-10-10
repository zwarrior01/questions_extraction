"""Independent closed forms and theorem checks; does not interpret template calculation chains."""
import math
from fractions import Fraction

def n(p,k):return float(Fraction(str(p[k]).split()[0]))
def basics(p):
 ax,ay,bx,by,k=[n(p,x) for x in ('ax','ay','bx','by','k')];m=math.hypot(ax,ay)
 return dict(kx=k*ax,ky=k*ay,sx=ax+bx,sy=ay+by,dx=ax-bx,dy=ay-by,mag=m,nx=ax/m,ny=ay/m,readx=ax,ready=ay,classflag=int(p['quantity'] in ('displacement','force','momentum')))
def assertion_evidence(case):
 """Compute truth from independent examples/identities; explanation links are explicitly reviewed judgements.
 These cases are specifications, not a natural-language theorem prover. No template arflag is read.
 """
 v=(0.,1.); a=(-1.,0.); acceleration=math.hypot(*a)
 if case in ('direction','circle'):
  assertion=acceleration>0 and math.isclose(math.hypot(*v),1)
  reason=any(x!=0 for x in a); explains=True
 elif case=='top':
  assertion=math.isclose(math.hypot(0,-10),0); reason=math.isclose(6-10*.6,0); explains=False
 elif case=='axes':
  # Legacy: ideal projectile horizontal acceleration is zero. v2: triangle inequality.
  # Both follow from their respective equations; downward constant acceleration alone does not explain ax=0.
  A=(2.,3.);B=(-2.,-3.);dot=sum(x*y for x,y in zip(A,B));cross=A[0]*B[1]-A[1]*B[0]
  # Cauchy-Schwarz follows from |A|^2|B|^2-(A.B)^2 = cross^2 >= 0.
  assertion=math.isclose(math.hypot(*A)**2*math.hypot(*B)**2-dot**2,cross**2,abs_tol=1e-12) and cross**2>=0
  reason=math.isclose(math.hypot(*A),math.hypot(*B));explains=False
 elif case=='average':
  route=((0,0),(3,0),(3,4),(0,0));length=sum(math.dist(x,y) for x,y in zip(route,route[1:]))
  assertion=math.dist(route[0],route[-1])==0;reason=length==0;explains=False
 elif case=='unrelated':
  uy,g=6,10;up=uy/g;total=2*uy/g
  assertion=math.isclose(up,total-up);reason=math.isclose(8,8+0*total);explains=False
 elif case=='endpoint':
  u,a,T=2,3,4;integral=u*T+.5*a*T*T
  assertion=math.isclose(integral/T,(u+(u+a*T))/2);reason=math.isclose(abs(u),abs(u+a*T));explains=False
 elif case=='closedpath':
  length=3+4+5;duration=6
  assertion=math.isclose(length/duration,0);reason=math.dist((0,0),(0,0))==0;explains=False
 else:raise ValueError('Unreviewed assertion/reason case: '+case)
 return assertion,reason,explains

def statements(p):
 a,r,e=assertion_evidence(p.get('arcase','direction'))
 if not a and not r:raise ValueError('Both-false case requires a fifth answer category')
 return {'one':1,'aranswer':(0 if e else 1) if a and r else 2 if a else 3}

def products(p):
 ax,ay,bx,by=[n(p,x) for x in ('ax','ay','bx','by')];d=ax*bx+ay*by;c=ax*by-ay*bx
 triple=n(p,'ax')*(n(p,'by')*n(p,'cz')-n(p,'bz')*n(p,'cy'))+n(p,'ay')*(n(p,'bz')*n(p,'cx')-n(p,'bx')*n(p,'cz'))+n(p,'az')*(n(p,'bx')*n(p,'cy')-n(p,'by')*n(p,'cx'))
 return dict(triple=triple,dot=d,cross=c,angle=math.degrees(math.acos(max(-1,min(1,d/(math.hypot(ax,ay)*math.hypot(bx,by)))))))
def displacement(p):
 a,b,t=[n(p,x) for x in ('a','b','t')]
 return dict(dx=a,dy=b,disp=math.hypot(a,b),length=a+b,vx=a/t,vy=b/t,speed=(a+b)/t,roundSpeed=2*(a+b)/t,zero=0)
def graph(p):
 uy,g=[n(p,x) for x in ('uy','g')];return dict(tTop=uy/g,T=2*uy/g,H=uy**2/(2*g))
def synthesis(p):
 u,r,d,hw=[n(p,x) for x in ('u','Rgiven','D','hWall')];s,c={'a':(.6,.8),'b':(.8,.6),'c':(.28,.96)}[p['angle']];g=10
 tw=d/(u*c);yw=d*s/c-g*d*d/(2*u*u*c*c);t=2*u*s/g
 return dict(H=u*u*s*s/(2*g),requiredU=math.sqrt(r*g/(2*s*c)),tw=tw,yw=yw,margin=yw-hw,T=t,R=u*c*t,neededHeight=g*r*r/(2*u*u*c*c)-r*s/c,minU=math.sqrt(g*(math.hypot(d,hw)+hw)),bestAngle=math.degrees(math.atan2(math.hypot(d,hw)+hw,d)))
def incline(p):
 ut,un=[n(p,x) for x in ('ut','un')];sa,ca={'gentle':(.28,.96),'steep':(.6,.8)}[p['slope']];g=10;t=2*un/(g*ca);tb=.8*t
 return dict(T=t,L=ut*t-g*sa*t*t/2,reboundT=tb,reboundL=ut*tb-g*sa*tb*tb/2,bestHorizontal=45+math.degrees(math.atan2(sa,ca))/2,Lmax=n(p,"u")**2/(g*(1+sa)))
def frames(p):
 rx,down,o,ux,uy=[n(p,x) for x in ('rx','down','observer','ux','uy')];x=rx-o;t=2*uy/10
 inv=2*o/(n(p,'ta')+n(p,'tb'))
 return dict(inverseDown=inv,inverseEast=inv*n(p,'ta')-o,relx=x,rainSpeed=math.hypot(x,down),tilt=math.degrees(math.atan(x/down)),groundX=ux+o,T=t,groundRange=(ux+o)*t,observerRange=ux*t)
def circle_transfer(p):
 r,t,v=[n(p,k) for k in ('r','period','v')];w=2*3.14/t;dt=3.14*r/(2*v)
 return dict(omega=w,speed=w*r,a=w*w*r,quarterT=dt,avgx=-v/dt,avgy=v/dt,avgMag=math.sqrt(2)*v/dt,instMag=v*v/r)
REFERENCES={f'phys11.mip.{k}':v for k,v in dict(vec_basics=basics,motion_statements=statements,vec_products=products,disp_2d=displacement,graph_vyt=graph,proj_synthesis=synthesis,proj_incline=incline,relative_frames=frames,ucm_transfer=circle_transfer).items()}
def statement_evidence():
 """Independent identities and explicit counterexamples, tied to each supported statement ID.
 Universal proofs are algebra/definitions stated below; finite examples only check their implementation.
 Changing statement wording or adding IDs still requires subject review.
 """
 A=(2.,0.);B=(-2.,0.);dt=2.;constant_speed=3.
 dot=lambda a,b:sum(x*y for x,y in zip(a,b))
 add=lambda a,b:tuple(x+y for x,y in zip(a,b))
 sub=lambda a,b:tuple(x-y for x,y in zip(a,b))
 norm=lambda a:math.hypot(*a)
 v=(0.,1.);a=(-1.,0.) # unit circle at t=0
 # ||A+B||^2-||A-B||^2 = 4 A.B proves the iff, including zeros.
 identity=norm(add(A,B))**2-norm(sub(A,B))**2
 return {
  'normeq':norm(A)==norm(B) and A!=B,
  'sumdiff':math.isclose(identity,4*dot(A,B)),
  'reverse':add(A,tuple(-x for x in A))==(0.,0.) and A!=(0.,0.),
  'larger':norm(add(A,B))>max(norm(A),norm(B)),
  'same':not(norm(A)==norm(B)) or A==B,
  'perp':not(dot((0,0),A)==0) or norm((0,0))>0,
  # s=v0*t gives equal path lengths; d(v.v)/dt=2 v.a=0 at constant nonzero speed.
  'equalpath':math.isclose(constant_speed*dt,constant_speed*((2*dt)-dt)),
  'orthogonal':math.isclose(dot(v,a),0),
  'circlepossible':norm(v)>0 and norm(a)>0,
  'zeronecessary':norm(a)==0,
  'samevector':(0.,1.)==(-1.,0.),
  'avgpositive':math.dist((1,0),(1,0))/(2*math.pi)>0,
  # Definitions: averages are integrals/duration; a constant derivative integrates to u+a*t.
  'vdefinition':math.isclose((5-1)/dt,2),
  'adefinition':math.isclose((7-1)/dt,3),
  'constantformula':math.isclose(1+3*dt,7),
  'endpointalways':math.isclose(1/3,(0+1)/2), # vx=t^2, interval [0,1]
  'zeroforces':math.hypot(0,-10)==0, # vertical throw at its apex
  'unchangeddirection':math.isclose(math.atan2(6,8),math.atan2(-6,8)),
 }

def extra_checks(template,inst):
 errors=[]
 for s in inst['steps']:
  for p in s['parts']:
   if p['kind']!='choice':continue
   if p['id']=='classification':want=['vector'] if inst['params']['quantity'] in ('displacement','force','momentum') else ['scalar']
   elif p['id']=='assertion_reason':want=[str(statements(inst['params'])['aranswer'])]
   elif p['id']=='time' and template['id']=='phys11.mip.trajectory_equation':want=['ratio']
   elif p['id']=='arrow' and template['id']=='phys11.mip.graphical_addition':
    label=next(o for o in template['params']['labels']['options'] if o['id']==inst['params']['labels'])
    want=[o['id'] for o in p['options'] if o.get('text')==label['start']+' → '+label['end']]
   elif p['id'] in ('vector_truth','speed_truth','acc_truth'):want=sorted(o['id'] for o in p['options'] if statement_evidence()[o['id']])
   elif p.get('rule')=='calculated_mcq':
    ref=REFERENCES[template['id']](inst['params']);val=ref[p['target']]
    want=sorted(o['id'] for o in p['options'] if abs(o['value']-val)<1e-9*max(1,abs(val)))
    if len(want)!=1:errors.append('MCQ must have exactly one numerically correct option')
   else:continue
   got=sorted(o['id'] for o in p['options'] if o['correct'])
   if sorted(want)!=got:errors.append(f'{p["id"]}: reference {want}, stored {got}')
 f=inst.get('figure',{})
 if f.get('type')=='velocity_graph':
  ref=graph(inst['params'])
  for k in ('T','tTop'):
   if abs(f[k]-ref[k])>1e-9:errors.append(f'graph {k} differs from reference')
 elif f.get('type')=='component_grid':
  if (f['x'],f['y'])!=(n(inst['params'],'ax'),n(inst['params'],'ay')):errors.append('diagram endpoint differs from given vector')
 elif f.get('type')=='route_grid':
  p=inst['params'];x,y,a,b=[n(p,k) for k in ('x0','y0','a','b')]
  if f['points']!=[[x,y],[x+a,y],[x+a,y+b]]:errors.append('route diagram differs from stated legs')
 elif f.get('type')=='vector_construction':
  p=inst['params'];a=(n(p,'ax'),n(p,'ay'));b=(n(p,'bx'),n(p,'by'))
  for v,components in zip(f['params']['vectors'],[a,b]):
   drawn=(v['magnitude']*math.cos(math.radians(v['angle'])),v['magnitude']*math.sin(math.radians(v['angle'])))
   if math.dist(drawn,components)>1e-9:errors.append('constructed arrow differs from the input vector')
  end=f['params']['vertices'][2]
  if math.dist((end['x'],end['y']),(a[0]+b[0],a[1]+b[1]))>1e-9:errors.append('constructed endpoint differs from independently added components')
  if f['params']['show_resultant']:errors.append('resultant arrow is revealed')
 return errors

def theorem_checks():
 """Algebra proves universal statements; explicit counterexamples refute the others.
 Enumeration below is a regression check, never a proof of an arbitrary universal assertion.
 """
 for ax in range(-3,4):
  for ay in range(-3,4):
   for bx in range(-3,4):
    for by in range(-3,4):assert (ax+bx)**2+(ay+by)**2-(ax-bx)**2-(ay-by)**2==4*(ax*bx+ay*by)
 assert math.hypot(1-1,0)==0
 assert (1,0)!=(-1,0) and math.hypot(1,0)==math.hypot(-1,0)
 assert 0*2+0*3==0
 assert abs(1/3-.5)>0.1
 for t in (0,.3,1.2,2.4):
  v=(-math.sin(t),math.cos(t));a=(-math.cos(t),-math.sin(t))
  assert abs(sum(x*y for x,y in zip(v,a)))<1e-12 and math.hypot(*a)>0
 # The smoke check now exercises the actual statement evaluator, not an unrelated truth list.
 e=statement_evidence()
 assert e['sumdiff'] and e['orthogonal'] and e['circlepossible']
 assert not e['perp'] and not e['endpointalways'] and not e['zeroforces']
 assert statements({'arcase':'top'})['aranswer']==3
 assert statements({'arcase':'endpoint'})['aranswer']==2
 return True

def xy_fault_checks(inst, ref):
 """Independently reconstruct each displayed student's value and first incorrect line.
 Closed forms only; does not execute any JS chain, template change or stored answer flag.
 """
 import re
 p=inst['params'];num=lambda k:n(p,k)
 x0,y0,ux,uy,ax,ay,t=[num(k) for k in ('x0','y0','ux','uy','ax','ay','t')]
 x=x0+ux*t+.5*ax*t*t;y=y0+uy*t+.5*ay*t*t
 wrong=dict(x=x,y=y);mistake=inst['fault']['mistake']
 if mistake=='no_half':wrong['x']=x0+ux*t+ax*t*t
 elif mistake=='no_start':wrong['x']=ux*t+.5*ax*t*t
 elif mistake=='axis_mix':wrong['y']=y0+uy*t+.5*ax*t*t
 elif mistake!='add_coordinates':return ['Unknown XY fault: '+mistake]
 wrong['from_origin']=wrong['x']+wrong['y'] if mistake=='add_coordinates' else math.hypot(wrong['x'],wrong['y'])
 keys=['x','y']+(['from_origin'] if len(inst['worklines'])==3 else [])
 correct={'x':x,'y':y,'from_origin':math.hypot(x,y)}
 differences=[k+1 for k,key in enumerate(keys) if not math.isclose(wrong[key],correct[key],rel_tol=1e-9,abs_tol=1e-9)]
 if not differences:return ['XY fault makes no difference']
 first=differences[0];errs=[]
 if inst['fault']['line']!=first:errs.append('XY fault metadata has wrong first line')
 opts=inst['steps'][0]['parts'][0]['options']
 if [o['id'] for o in opts if o['correct']]!=[f'L{first}']:errs.append('XY which_line truth differs from independent reconstruction')
 for index,(key,line) in enumerate(zip(keys,inst['worklines'])):
  rhs=line.rsplit('=',1)[-1]
  found=re.match(r'\s*([+-]?\d+(?:\.\d+)?)',rhs)
  if not found or not math.isclose(float(found[1]),wrong[key],rel_tol=5e-4,abs_tol=.00005):errs.append(f'XY displayed line {index+1} differs from independent carried value')
 return errs

# Core gap references: analytic derivatives and eliminated time, independent of the JS chain.
def position_function(p):
 t=n(p,'t');out={}
 for axis in ['x','y']:
  out['v'+axis]=n(p,'b'+axis)+2*n(p,'c'+axis)*t+3*n(p,'d'+axis)*t*t
  out['a'+axis]=2*n(p,'c'+axis)+6*n(p,'d'+axis)*t
 return out
def trajectory_equation(p):
 return {'p':n(p,'uy')/n(p,'ux'),'q':-n(p,'g')/(2*n(p,'ux')**2)}
def graphical_addition(p):
 return {'sx':n(p,'ax')+n(p,'bx'),'sy':n(p,'ay')+n(p,'by')}
REFERENCES.update({'phys11.mip.position_function':position_function,'phys11.mip.trajectory_equation':trajectory_equation,'phys11.mip.graphical_addition':graphical_addition})
