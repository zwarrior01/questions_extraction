"""Independent closed forms and theorem checks; does not interpret template calculation chains."""
import math
from fractions import Fraction

def n(p,k):return float(Fraction(str(p[k]).split()[0]))
def basics(p):
 ax,ay,bx,by,k=[n(p,x) for x in ('ax','ay','bx','by','k')];m=math.hypot(ax,ay)
 return dict(kx=k*ax,ky=k*ay,sx=ax+bx,sy=ay+by,dx=ax-bx,dy=ay-by,mag=m,nx=ax/m,ny=ay/m,readx=ax,ready=ay,classflag=int(p['quantity'] in ('displacement','force','momentum')))
def statements(p):return {'one':1,'aranswer':{'direction':0,'axes':1,'average':2,'top':3}.get(p.get('arcase','direction'),0)}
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
TRUE_STATEMENTS={'normeq','sumdiff','reverse','equalpath','orthogonal','circlepossible','vdefinition','adefinition','constantformula'}
def extra_checks(template,inst):
 errors=[]
 for s in inst['steps']:
  for p in s['parts']:
   if p['kind']!='choice':continue
   if p['id']=='classification':want=['vector'] if inst['params']['quantity'] in ('displacement','force','momentum') else ['scalar']
   elif p['id']=='assertion_reason':want=[str(statements(inst['params'])['aranswer'])]
   elif p['id'] in ('vector_truth','speed_truth','acc_truth'):want=sorted(o['id'] for o in p['options'] if o['id'] in TRUE_STATEMENTS)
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
 return True
