"""Regenerate reviewed SVG geometry from physical inputs; run from this folder."""
from pathlib import Path
from math import sin, cos, radians, hypot, sqrt, atan2, degrees
from html import escape
import re
FILES=sorted(Path(__file__).parent.glob('*.html'))
def f(v):return f'{v:.6f}'.rstrip('0').rstrip('.') if isinstance(v,float) else str(v)
def pt(p):return ' '.join(map(f,p))
def vecadd(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,s):return tuple(x*s for x in a)
class Fig:
 def __init__(self,key,h,label,w=520):
  self.key=key;self.h=h;self.w=w
  self.s=[f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label,quote=True)}" data-figure="{key}">', '<defs>']
  for c,col in [('a','accent'),('g','good'),('d','danger'),('s','text')]:
   self.s.append(f'<marker id="{key}-{c}" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="13" markerHeight="13" markerUnits="userSpaceOnUse" orient="auto"><path d="M1 1 L11 6 L1 11 Z" fill="var(--{col})"/></marker>')
  self.s.append('</defs>')
 def raw(self,s):self.s.append(s)
 def text(self,x,y,s,anchor='start'):
  self.s.append(f'<text x="{f(x)}" y="{f(y)}" text-anchor="{anchor}">{escape(s)}</text>')
 def line(self,a,b,cl='thin',id=None,arrow=None):
  self.s.append(f'<line class="{cl}" x1="{f(a[0])}" y1="{f(a[1])}" x2="{f(b[0])}" y2="{f(b[1])}"'+(f' id="{self.key}-{id}"' if id else '')+(f' marker-end="url(#{self.key}-{arrow})"' if arrow else '')+'/>')
 def circle(self,c,r,cl='fill',id=None,fill=None):
  self.s.append(f'<circle class="{cl}" cx="{f(c[0])}" cy="{f(c[1])}" r="{f(r)}"'+(f' id="{self.key}-{id}"' if id else '')+(f' style="fill:var(--{fill})"' if fill else '')+'/>')
 def path(self,d,cl='thin',id=None,extra=''):
  self.s.append(f'<path class="{cl}" d="{d}"'+(f' id="{self.key}-{id}"' if id else '')+f' {extra}/>')
 def arc(self,c,r,a,b,cl='danger',id='spin',color='d'):
  # Angles are mathematical: increasing angles are CCW; SVG y points down.
  p=lambda t:(c[0]+r*cos(radians(t)),c[1]-r*sin(radians(t)))
  sweep=0 if b>a else 1
  self.path(f'M{pt(p(a))} A{f(r)} {f(r)} 0 {int(abs(b-a)>180)} {sweep} {pt(p(b))}',cl,id,
   f'data-center="{pt(c)}" data-radius="{f(r)}" data-start="{a}" data-end="{b}" data-sense="'+('ccw' if b>a else 'cw')+f'" marker-end="url(#{self.key}-{color})"')
 def right(self,corner,u,v,size=12,id='right'):
  # u and v are orthogonal unit vectors from the true intersection.
  a=vecadd(corner,mul(u,size));b=vecadd(a,mul(v,size));c=vecadd(corner,mul(v,size))
  self.path(f'M{pt(a)} L{pt(b)} L{pt(c)}','thin',id)
 def axisdot(self,c,out=True):
  self.circle(c,14,'thin')
  if out:self.circle(c,3,'thin',fill='text')
  else:
   self.line((c[0]-7,c[1]-7),(c[0]+7,c[1]+7));self.line((c[0]-7,c[1]+7),(c[0]+7,c[1]-7))
 def done(self):return '\n'.join(self.s+['</svg>'])
D={}
# P01: rigid body stickers share its transformation, pin overlays body.
g=Fig('p1-motion',700,'Translation, fixed-pin rotation with a true circular sticker path, and translation plus spin')
g.text(20,30,'A. translation only')
for dx,dy in [(0,0),(220,20)]:
 g.raw(f'<g transform="translate({dx} {dy})"><rect class="fill" x="65" y="55" width="170" height="90" rx="10"/><line class="stroke" x1="105" y1="92" x2="190" y2="112"/><circle cx="105" cy="92" r="7" fill="var(--accent)"/><circle cx="190" cy="112" r="7" fill="var(--good)"/></g>')
g.line((242,102),(276,102),'accent',arrow='a');g.text(260,190,'unchanged orientation','middle');g.line((20,210),(500,210));g.text(20,240,'B. rotation about a fixed pin')
c=(258,340);r=hypot(50,33)
g.raw('<g id="p1-motion-body" transform="rotate(-18 258 340)"><rect class="goodfill" x="170" y="275" width="176" height="86" rx="10"/><circle id="p1-motion-sticker" cx="208" cy="307" r="7" fill="var(--accent)"/><circle cx="307" cy="337" r="7" fill="var(--good)"/></g>')
g.arc(c,r,110,235,'dash','sticker-path','s');g.circle(c,7,'thin','pin','text');g.text(275,385,'fixed pin');g.text(260,435,'sticker follows a circle about the pin','middle');g.line((20,460),(500,460));g.text(20,490,'C. tossed while spinning')
g.path('M75 610 Q250 495 445 580','dash')
mid=(255,545)
g.raw('<g transform="rotate(28 255 545)"><rect class="fill" x="202.5" y="517.5" width="105" height="55" rx="8"/><circle cx="255" cy="545" r="6" fill="var(--danger)"/></g>')
for p in [(75,610),(445,580)]:g.circle(p,6,'thin',fill='danger')
g.arc(mid,75,-10,-70,id='toss-spin');g.text(260,675,'CM moves; orientation changes','middle');D[1,0]=g.done()
# P01 numerical cutout: one length scale 17.5 units/cm.
g=Fig('p1-cutout',340,'Radius 6 cm disc, radius 3 cm hole at x=3 cm, remaining CM at x=-1 cm',540)
s=17.5;o=(250,155);h=(o[0]+3*s,o[1]);cm=(o[0]-s,o[1])
g.circle(o,6*s,'fill','disc');g.circle(h,3*s,'danger','hole','bg')
for c,cl,n in [(o,'accent','O'),(h,'danger','H'),(cm,'good','CM')]:g.circle(c,5,'thin',n,cl)
g.text(180,35,'O: x = 0');g.line((235,40),(250,145));g.text(365,125,'H: +3 cm');g.line((362,130),(h[0]+7,h[1]-4));g.text(45,205,'CM: −1 cm');g.line((165,200),(cm[0]-5,cm[1]+8))
g.line((40,280),(500,280),'thin',arrow='s');g.text(475,310,'+x');g.line((o[0],300),(h[0],300));g.text(275,327,'3 cm','middle');D[1,2]=g.done()
# P01 self-contained shell / sand data; y coordinates share radius scale.
g=Fig('p1-sand',300,'Shell mass M and sand mass M; C is at y=-3R/16',360);o=(180,145);R=105
g.circle(o,R,'stroke','shell');g.path(f'M75 145 A105 105 0 0 0 285 145 Z','warnfill');g.line((75,145),(285,145));g.text(65,30,'shell: M');g.text(215,245,'sand: M');g.text(105,80,'air: negligible')
for name,y in [('A',3/16),('B',0),('C',-3/16),('D',-.75)]:
 p=(180,145-y*R);g.circle(p,3,'thin',name,'accent' if name=='C' else 'text');g.text(165 if name=='B' else 195,p[1]+6,name,'end' if name=='B' else 'start')
D[1,3]=g.done()
# P02 skaters: same physical x scale in both snapshots, arrows use 30 units/(m/s).
g=Fig('p2-skaters',650,'Skaters push outward; computed CM stays at 240; velocities are scaled 1.2 to 2.0')
x0=[180,340];m=[50,30];v=[-1.2,2];t=35/(30*1.2);x1=[x+30*vv*t for x,vv in zip(x0,v)];cm=sum(a*b for a,b in zip(m,x0))/sum(m)
for j,(xs,y) in enumerate([(x0,150),(x1,470)]):
 g.text(20,y-115,'during push' if j==0 else 'after push: CM unchanged')
 g.raw(f'<rect class="dash" x="25" y="{y-90}" width="470" height="220" rx="20"/>')
 for k,(x,mass) in enumerate(zip(xs,m)):
  g.circle((x,y),30,'fill' if k==0 else 'goodfill',f'mass-{j}-{k}');g.text(x,y+6,f'{mass} kg','middle')
  if j==0:
   # Forces start on the outer sides, away from each other; equal lengths.
   st=(x-32 if k==0 else x+32,y);en=(st[0]+(-42 if k==0 else 42),y)
   g.line(st,en,'accent' if k==0 else 'good',f'push-{k}',arrow='a' if k==0 else 'g')
   # Weight/support lengths scale with the actual 50:30 mass ratio.
   for sign,n in [(-1,'support'),(1,'weight')]:
    g.line((x,y+sign*33),(x,y+sign*(33+mass)),'thin',f'{n}-{k}',arrow='s')
  else:
   st=(x-32 if k==0 else x+32,y);en=(st[0]+30*v[k],y)
   g.line(st,en,'accent' if k==0 else 'good',f'velocity-{k}',arrow='a' if k==0 else 'g');g.text(x,y-49,('−1.2' if k==0 else '+2.0')+' m/s','middle')
 g.circle((cm,y+100),6,'thin',f'CM-{j}','danger');g.text(cm+15,y+106,'CM')
g.text(260,292,'support ↑    weight ↓','middle');g.text(260,625,'momenta: −60 and +60 kg m/s','middle');D[2,0]=g.done()
# P02 boat: 50 units/m, boats have the same hull about their own centres.
g=Fig('p2-boat',470,'Passenger stays on deck, boat moves -1.5 m and passenger +2.5 m; fixed system CM')
scale=50;boat0=260;person0=160;b=-45*4/(75+45);boat1=boat0+b*scale;person1=person0+(b+4)*scale;cm=(75*boat0+45*person0)/120
for j,(bc,pc,y) in enumerate([(boat0,person0,135),(boat1,person1,315)]):
 g.text(20,y-65,'before' if j==0 else 'after')
 g.path(f'M{f(bc-110)} {y} H{f(bc+110)} l-28 50 H{f(bc-82)} Z','fill',f'boat-{j}')
 g.circle((pc,y-23),18,'goodfill',f'person-{j}');g.text(pc,y-50,'person','middle')
g.line((cm,55),(cm,375),'danger','CM');g.text(cm+12,390,'system CM')
g.line((boat0,210),(boat1,210),'accent','boat-shift',arrow='a');g.text(315,220,'boat −1.5 m')
g.line((person0,415),(person1,415),'good','person-shift',arrow='g');g.text(220,450,'person +2.5 m','middle');D[2,1]=g.done()
# P03 top view: exact radii and tangent-velocity scales.
g=Fig('p3-turntable',520,'CCW turntable at 90 rpm; radii and tangent velocity arrows both in ratio 2.5')
o=(260,260);s=680;g.text(260,30,'90 rpm, CCW; +z out','middle');g.circle(o,.25*s,'stroke','outer');g.circle(o,.1*s,'dash','inner');g.axisdot(o);g.text(275,300,'axis')
for r,v,key,cl,col in [(.25,.75,'outer','accent','a'),(.1,.3,'inner','good','g')]:
 p=(o[0]+r*s,o[1]);g.line(o,p,cl);g.circle(p,6,'thin',fill='accent' if col=='a' else 'good');g.line(p,(p[0],p[1]-v*(100/.75)),cl,key+'-v',arrow=col)
g.text(350,145,'0.75π m/s');g.text(280,205,'0.30π m/s');g.text(345,330,'0.25 m');g.text(285,370,'0.10 m');g.arc(o,150,35,75,id='spin');g.text(260,465,'speed ratio = radius ratio = 2.5','middle');D[3,0]=g.done()
# P03 x-z view: one scale for all vector components, y points into the page.
g=Fig('p3-side',520,'x-z side view: P at x=2 m,z=5 m; +y is into page and velocity is +8j m/s')
s=48;o=(180,390);p=(o[0]+2*s,o[1]-5*s)
g.text(260,30,'x–z view; +y into page','middle');g.line((180,440),(180,70),'stroke',arrow='s');g.text(195,80,'+z, ω = 4');g.line(o,(440,390),'thin',arrow='s');g.text(450,396,'+x');g.circle(o,6,'thin','origin','text');g.text(145,420,'O');g.line(o,p,'accent','r',arrow='a');g.circle(p,6,'thin','P','good');g.text(p[0]+15,p[1]+5,'P');g.line((o[0],p[1]),p,'dash','perp');g.line(o,(o[0],p[1]),'dash','axial');g.text(195,130,'2 m');g.text(125,275,'5 m','end');g.axisdot((365,200),False);g.text(365,240,'v: +8j m/s','middle');g.text(260,470,'⊗ = +y (away from viewer)','middle');D[3,1]=g.done()
# P04 oblique force: generate the perpendicular foot by projection on the force line.
g=Fig('p4-torque',650,'Force at 40 degrees, exact perpendicular lever arm and CCW torque; second line passes through O')
o=(90,155);p=(390,155);u=(cos(radians(40)),-sin(radians(40)));delta=(o[0]-p[0],o[1]-p[1]);dot=sum(a*b for a,b in zip(delta,u));foot=vecadd(p,mul(u,dot))
g.text(20,30,'A. oblique push: positive CCW torque');g.line(o,p,'stroke','radius');g.line(vecadd(p,mul(u,-270)),vecadd(p,mul(u,110)),'dash','force-line');g.line(p,vecadd(p,mul(u,110)),'accent','force',arrow='a');g.line(o,foot,'dash','lever');
v=mul((o[0]-foot[0],o[1]-foot[1]),1/hypot(o[0]-foot[0],o[1]-foot[1]));g.right(foot,u,v,id='right');g.circle(o,7,'thin',fill='text');g.text(55,135,'O');g.text(210,130,'r = 0.45 m');g.text(390,65,'12 N');g.text(115,345,'d⊥ = 0.45 sin40°');g.text(340,195,'40°');g.arc(o,55,15,80,id='torque-sense');g.text(20,390,'B. line of action through O: zero torque');g.line((20,365),(500,365));g.line((90,520),(470,520),'dash');g.line((90,520),(390,520),'stroke');g.line((390,520),(250,520),'good','radial-force',arrow='g');g.circle((90,520),7,'thin',fill='text');g.text(65,500,'O');g.text(290,490,'12 N');g.text(260,590,'d⊥ = 0; τ = 0','middle');D[4,0]=g.done()
# P04 numerical puck: fixed linear map x=250+94x_phys, y=390-94y_phys.
g=Fig('p4-puck',500,'Puck moving +x along y=2.5 m; true right angle at momentum line, L into page')
s=94;o=(250,390);y=o[1]-s*2.5;g.text(260,30,'puck: p = 4.2 kg m/s right','middle');g.line((55,y),(470,y),'dash','momentum-line')
for j,x in enumerate([140,365]):
 g.circle((x,y),8,'thin',f'puck-{j}','accent');g.line((x,y),(x+80,y),'accent',f'p-{j}',arrow='a');g.line(o,(x,y),'good',f'r-{j}')
g.circle(o,7,'thin',fill='text');g.text(265,400,'O');g.line(o,(o[0],y),'thin','lever');g.right((o[0],y),(1,0),(0,1));g.text(270,285,'b = 2.5 m');g.axisdot((440,390),False);g.text(260,465,'L: −10.5 kg m²/s, into page','middle');D[4,1]=g.done()
# Additional fully specified C06 example, one metre = 130 units.
g=Fig('p4-two-axis',360,'A=(0,0), B=(1,1), P=(2,0); F=5i; force line passes through A')
o=(90,270);s=130;B=(o[0]+s,o[1]-s);P=(o[0]+2*s,o[1]);g.text(260,30,'+z out; F = +5i N','middle');g.line((50,270),(475,270),'dash','force-line');g.line(P,(465,270),'accent','force',arrow='a')
for c,label in [(o,'A (0,0)'),(B,'B (1,1)'),(P,'P (2,0)')]:g.circle(c,5,'thin',fill='text');g.text(c[0],c[1]-20,label,'middle')
g.line(B,(B[0],270),'thin','lever');g.right((B[0],270),(0,-1),(1,0));g.text(235,215,'1 m');g.text(260,330,'τA = 0; τB = +5 N m','middle');TWO=g.done()
# P05 beam: 80 units/m, reactions and loads use one 0.55 units/N force scale.
g=Fig('p5-beam',620,'Beam with supports at x=0 and 5m, weight at 2.5m and load at 1.5m')
s=80;x=lambda q:60+s*q
for panel,y in [('physical beam',130),('free-body diagram',420)]:
 g.text(20,y-90,panel) if y==130 else g.text(500,y-90,panel,'end')   # right-aligned: clear of the 180 N label
 if y==130:
  g.raw('<rect class="fill" x="60" y="115" width="400" height="30" rx="6"/>')
  for q in [0,5]:g.path(f'M{f(x(q))} 145 l-18 30 h36 Z','thin')
 else:g.line((x(0),y),(x(5),y),'stroke','beam')
 for q,load in [(1.5,180),(2.5,120)]:
  g.line((x(q),y-0.55*load),(x(q),y),'danger',f'load-{y}-{load}',arrow='d')
  # Stagger labels to prevent overlap.
  g.text(x(q),y-0.55*load-12,str(load)+' N','middle')
 if y==420:
  for q,R in [(0,186),(5,114)]:
   g.line((x(q),y+.55*R),(x(q),y),'accent',f'reaction-{q}',arrow='a');g.text(x(q),y+.55*R+26,'186 N' if q==0 else '114 N','middle')
for q in [0,1.5,2.5,5]:g.text(x(q),225,f(q)+' m','middle')
g.text(60,585,'A');g.text(460,585,'B');D[5,1]=g.done()
# P05 ladder, common length scale 125 units/m; force scale 0.4 units/N.
g=Fig('p5-ladder',620,'Ladder foot at (0,0), top (2.4,3.2) metres; forces at actual contacts and CM')
s=125;origin=(130,520);ladder_map=lambda x,y:(origin[0]+s*x,origin[1]-s*y);a=ladder_map(0,0);b=ladder_map(2.4,3.2);c=ladder_map(1.2,1.6)
g.line((80,520),(480,520),'stroke');g.line((430,80),(430,520),'stroke');g.line(a,b,'accent','ladder');g.circle(c,5,'thin','CM','danger');g.line(c,(c[0],c[1]+240*.4),'danger','weight',arrow='d');g.line(b,(b[0]-90*.4,b[1]),'good','wall',arrow='g');g.line(a,(a[0],a[1]-240*.4),'accent','floor',arrow='a');g.line(a,(a[0]+90*.4,a[1]),'accent','friction',arrow='a');g.text(300,400,'240 N');g.text(335,95,'90 N ←');g.text(75,405,'240 N ↑');g.text(150,492,'f = 90 N');g.text(270,565,'base 2.4 m','middle');g.text(405,305,'3.2 m','end');g.text(225,290,'4.0 m','end');g.text(435,65,'smooth wall','end');g.text(95,600,'rough floor; foot is pivot');D[5,2]=g.done()
# P06 parallel axis: draw the CM normal through ellipse centre.
g=Fig('p6-axes',650,'Parallel axes through actual centre of a uniform lamina and shifted by d; perpendicular axes concurrent')
g.text(20,30,'A. parallel axes of a uniform lamina');g.raw('<ellipse class="fill" cx="260" cy="175" rx="120" ry="72"/>');g.line((260,75),(260,275),'stroke','CM-axis');g.line((350,75),(350,275),'accent','shift-axis');g.circle((260,175),6,'thin','CM','text');g.text(235,305,'CM','end');g.text(355,305,'shifted');g.line((260,335),(350,335),'thin','separation');g.text(305,365,'d','middle');g.line((20,390),(500,390));g.text(20,425,'B. plane lamina, concurrent axes');g.raw('<rect class="goodfill" x="150" y="465" width="220" height="125" rx="12"/>');g.line((120,528),(400,528),'stroke','x-axis',arrow='s');g.text(410,535,'x');g.line((260,610),(260,455),'stroke','y-axis',arrow='s');g.text(275,465,'y');g.axisdot((260,528));g.text(285,565,'+z out');D[6,2]=g.done()
# P07 equation-generated graphs. Explicit independent x and y scales.
g=Fig('p7-omega',530,'omega(t)=8-2t, with zero at 4 seconds and endpoint (6,-4)')
x=lambda t:70+(455-70)*t/6;y=lambda w:280-25*w
for a,b in [((70,280),(490,280)),((70,50),(70,425))]:g.line(a,b,'stroke')
g.text(20,30,'ω = 8−2t (rad/s)');g.path(f'M{pt((x(0),y(0)))} L{pt((x(0),y(8)))} L{pt((x(4),y(0)))} Z','fill','positive-area');g.path(f'M{pt((x(4),y(0)))} L{pt((x(6),y(-4)))} L{pt((x(6),y(0)))} Z','warnfill','negative-area');g.path(f'M{pt((x(0),y(8)))} L{pt((x(6),y(-4)))}','accent','line')
for t,w in [(0,8),(4,0),(6,-4)]:
 g.circle((x(t),y(w)),3,'thin',f'point-{t}','text')
 if t:g.line((x(t),y(w)),(x(t),y(0)),'dash');g.text(x(t),310,str(t),'middle')
 g.text(55,y(w)+6,str(w),'end')
g.text(480,345,'t (s)','end');g.text(160,240,'+16 rad');g.text(385,420,'−4 rad');g.text(260,480,'net +12 rad; distance 20 rad','middle');D[7,0]=g.done()
g=Fig('p7-work',430,'Net torque tau(theta)=1+2theta/3, from (0,1) to (6,5); work 18 J')
x=lambda q:80+55*q;y=lambda q:340-47*q
g.text(20,30,'net torque τ (N m)');g.line((80,340),(480,340),'stroke');g.line((80,340),(80,70),'stroke');g.path(f'M80 340 L{pt((x(0),y(1)))} L{pt((x(6),y(5)))} L410 340 Z','fill','area');g.path(f'M{pt((x(0),y(1)))} L{pt((x(6),y(5)))}','accent','line')
for theta,tau in [(0,1),(6,5)]:g.circle((x(theta),y(tau)),3,'thin',f'point-{theta}','text');g.text(65,y(tau)+6,str(tau),'end')
g.line((410,105),(410,340),'dash');g.text(410,370,'6','middle');g.text(475,403,'θ (rad)','end');g.text(260,265,'work = 18 J','middle');D[7,1]=g.done()
# P07 separate actual FBDs; a single force scale, 1.5 units/N.
g=Fig('p7-drum',700,'Separate disc and block FBDs: downward rim tension, disc weight and axle reaction; upward block tension and downward weight')
o=(205,185);R=105;g.text(20,30,'Disc FBD: fixed axle');g.circle(o,R,'fill','disc');g.line(o,(310,185),'thin','radius');g.text(225,165,'R = 0.25 m');fs=1.5
g.line((310,185),(310,185+12*fs),'good','rim-T',arrow='g');g.text(330,220,'T = 12 N ↓');g.line(o,(205,185+60*fs),'danger','disc-weight',arrow='d');g.text(45,285,'60 N ↓');g.line(o,(205,185-72*fs),'accent','axle-reaction',arrow='a');g.text(330,80,'72 N ↑');g.arc(o,135,155,65,id='alpha');g.text(50,355,'α = 16 rad/s² clockwise');g.line((20,385),(500,385));g.text(20,420,'Block FBD: 2 kg');c=(260,530);g.raw('<rect class="goodfill" x="225" y="495" width="70" height="70" rx="8"/>');g.line(c,(c[0],c[1]-12*fs),'good','block-T',arrow='g');g.line(c,(c[0],c[1]+20*fs),'danger','block-weight',arrow='d');g.text(305,510,'T = 12 N ↑');g.text(305,565,'mg = 20 N ↓');g.text(260,635,'a = 4 m/s² down; a = Rα','middle');g.text(260,670,'+z out; ωz and αz negative','middle');D[7,2]=g.done()
# P08 impact: incoming at the top, +z out. All lengths 300 units/m.
g=Fig('p8-impact',570,'Disc spins CCW with +z out; lump above O moves right, supplying negative incoming angular momentum')
o=(270,300);s=300;R=.5*s;y=o[1]-R;g.text(260,30,'+z out; positive spin CCW','middle');g.circle(o,R,'fill','disc');g.circle(o,6,'thin','O','text');g.text(285,315,'O');g.arc(o,170,-60,30,'accent','spin','a');g.text(305,80,'ω = +3 rad/s');g.line((40,y),(465,y),'dash','incoming-line');g.circle((80,y),18,'goodfill','lump');g.line((80,y),(200,y),'good','velocity',arrow='g');g.text(90,115,'v = +2.5 m/s');g.text(40,190,'0.80 kg');g.line(o,(o[0],y),'thin','lever');g.right((o[0],y),(1,0),(0,1));g.text(285,240,'R = 0.50 m');g.text(260,510,'incoming Lz = −1.0 kg m²/s','middle');g.text(260,545,'disc Lz = +1.8 kg m²/s','middle');D[8,1]=g.done()
# P08 rolling: ratio of total ground-frame velocities is exactly 2:1.
g=Fig('p8-rolling',540,'Wheel rolling right; top and CM velocities have ratio 2:1; clockwise rotation, bottom velocity zero')
o=(260,270);r=150;g.line((40,420),(480,420),'stroke');g.circle(o,r,'fill','wheel');g.circle(o,6,'thin','CM','text');g.circle((260,120),6,'thin','top','good');vs=38
g.line(o,(o[0]+2.5*vs,o[1]),'accent','CM-v',arrow='a');g.text(290,305,'2.5 m/s');g.line((260,120),(260+5*vs,120),'good','top-v',arrow='g');g.text(350,80,'5.0 m/s');g.arc(o,175,150,75,id='spin');g.text(75,65,'CW, −z');g.circle((260,420),6,'thin','contact','danger');g.text(260,475,'contact: v = 0','middle');D[8,2]=g.done()
# P08 weights: choose concrete m,I0,r data consistent with both stated inertias.
# I0=0.6 kg m², two masses m=2.4 kg; r 1->0.5 m gives I 5.4->1.8.
g=Fig('p8-rider',630,'Rider model I0=0.6 kg m2 plus two 2.4kg masses at 1m then 0.5m; inertia 5.4 then 1.8')
s=150
for j,(yy,r,ival,w) in enumerate([(190,1,5.4,2.5),(470,.5,1.8,7.5)]):
 o=(260,yy);g.text(20,yy-130,f'I = {ival} kg m²; ω = +{w} rad/s');g.circle(o,55,'fill');g.axisdot(o)
 for sign in [-1,1]:
  c=(o[0]+sign*r*s,yy);g.line(o,c,'accent');g.circle(c,22,'goodfill',f'mass-{j}-{sign}');g.text(c[0],yy+6,'m','middle')
 g.text(260,yy+75,f'r = {r} m','middle');g.arc(o,100,40,130,id=f'spin-{j}')
g.text(260,605,'+z out, CCW; Lz = 13.5 kg m²/s','middle');D[8,0]=g.done()
# P09 map: local scalar axial labels; 320-unit layout needs its own readable fonts.
g=Fig('p9-map',355,'Linear and fixed-axis scalar rotational quantities; net axial torque and axial angular momentum',320)
g.raw('<style>#p9-map-labels text{font-size:14px}</style><g id="p9-map-labels">');g.text(70,20,'Linear','middle');g.text(250,20,'Fixed-axis scalar','middle')
for row,(a,b) in enumerate([('x, v, a','θ, ω, α'),('mass m','I = Σmr⊥²'),('Fnet = ma','τnet,axis = Iα'),('p = mv','Laxis = Iaxisω')]):
 y=40+row*70
 for x,label in [(10,a),(190,b)]:g.raw(f'<rect class="fill" x="{x}" y="{y}" width="120" height="40" rx="8"/>');g.text(x+60,y+25,label,'middle')
 g.line((135,y+20),(182,y+20),'accent',arrow='a')
g.text(160,97,'speed = |ω|r⊥','middle');g.text(160,327,'zero external axial torque','middle');g.text(160,348,'⇒ Laxis constant','middle');g.raw('</g>');D[9,0]=g.done()
# Recompute the already-correct numerical figures as well, preserving their geometry.
g=Fig('p1-cm',285,'3 kg at x=0 m and 5 kg at x=8 m; centre of mass at x=5 m')
s=45;x=lambda q:80+s*q;xc=(3*0+5*8)/8
for a,b in [((45,140),(480,140))]:g.line(a,b,'stroke')
for mass,q,rad,cl in [(3,0,26,'fill'),(5,8,34,'goodfill')]:
 g.circle((x(q),140),rad,cl);g.text(x(q),146,f'{mass} kg','middle')
g.circle((x(xc),140),7,'thin',fill='danger');g.text(x(xc),111,'CM','middle')
for q,qq,y in [(0,xc,198),(xc,8,238)]:
 g.line((x(q),y),(x(qq),y),'thin');g.path(f'M{f(x(q)+8)} {y-6} l-8 6 8 6 M{f(x(qq)-8)} {y-6} l8 6 -8 6','thin');g.text((x(q)+x(qq))/2,y+24,f'{qq-q:g} m','middle')
for q,label in [(0,'x = 0 m'),(xc,'xCM = 5 m'),(8,'x = 8 m')]:g.text(x(q),42,label,'middle')
D[1,1]=g.done()
g=Fig('p4-impulse',400,'Net torque rises from 0 to 8 N m over 1.5 s, angular impulse +6 kg m2/s')
x=lambda t:85+(325/1.5)*t;y=lambda tau:320-(225/8)*tau
g.text(20,30,'external torque about fixed z-axis');g.line((85,320),(470,320),'stroke');g.line((85,320),(85,65),'stroke');g.text(480,380,'t (s)','end');g.text(18,60,'τz (N m)');g.path(f'M{pt((x(0),y(0)))} L{pt((x(1.5),y(8)))} L{pt((x(1.5),y(0)))} Z','fill');g.path(f'M{pt((x(0),y(0)))} L{pt((x(1.5),y(8)))}','accent');g.line((x(1.5),y(8)),(x(1.5),y(0)),'dash');g.line((x(0),y(8)),(x(1.5),y(8)),'dash');g.text(410,350,'1.5','middle');g.text(60,101,'8');g.text(220,245,'ΔLz = +6');D[4,2]=g.done()
g=Fig('p5-couple',560,'Equal opposite forces give zero force and a nonzero couple; same forces on a steering wheel')
g.text(20,30,'A. zero net force can still turn a body');g.raw('<rect class="fill" x="80" y="105" width="360" height="38" rx="8"/>');g.line((145,170),(145,90),'accent','up',arrow='a');g.line((375,78),(375,158),'danger','down',arrow='d');g.text(92,191,'+F upward');g.text(335,191,'−F downward');g.line((145,215),(375,215),'dash');g.text(260,243,'separation d','middle');g.text(260,275,'ΣF = 0; couple moment = Fd','middle');g.line((20,310),(500,310));g.text(20,330,'B. steering-wheel couple');g.circle((260,425),82,'stroke');g.line((178,425),(178,360),'accent','wheel-left',arrow='a');g.line((342,425),(342,490),'accent','wheel-right',arrow='a');g.text(82,365,'F');g.text(360,490,'F');g.text(260,545,'net force 0; torque ≠ 0','middle');D[5,0]=g.done()
g=Fig('p6-beads',600,'Two equal 0.40 kg beads at 0.15 m then 0.30 m from the same central axle')
s=400;g.text(20,30,'two 0.40 kg beads; fixed axle')
for j,(r,yy) in enumerate([(.15,150),(.30,420)]):
 g.text(20,70 if j==0 else 325,'A. beads at r = 0.15 m' if j==0 else 'B. radii doubled: 0.30 m');g.line((90 if j==0 else 55,yy),(430 if j==0 else 465,yy),'stroke');g.circle((260,yy),10,'thin',fill='text');g.text(260,116 if j==0 else 462,'axle','middle')
 for sign in [-1,1]:
  c=(260+sign*s*r,yy);g.circle(c,24,'fill' if j==0 else 'goodfill');g.text(c[0],yy+6,'m','middle')
 if j==0:
  g.line((260-s*r,210),(260,210));g.line((260,210),(260+s*r,210));g.text(176,237,'0.15 m');g.text(276,267,'0.15 m')
 else:
  g.line((198,385),(155,385),'accent',arrow='a');g.line((322,385),(365,385),'accent',arrow='a')
g.line((20,285),(500,285));g.text(260,510,'doubling r makes each mr² term','middle');g.text(260,536,'four times larger','middle');D[6,0]=g.done()
g=Fig('p6-hoop',430,'Hoop and disc of equal radius and mass about their own central normal axes')
g.text(20,30,'same M, same R, same central axle')
for cx,cl,name,formula in [(150,'stroke','thin hoop','I = MR²'),(370,'fill','solid disc','I = ½MR²')]:
 g.circle((cx,205),100,cl);g.circle((cx,205),7,'thin',fill='text');g.text(cx,335,name,'middle');g.text(cx,365,formula,'middle')
# Draw axis glyphs after the bodies; all use the exact body centres.
for cx in [150,370]:g.axisdot((cx,205))
g.text(260,405,'⊙ central normal axle','middle');D[6,1]=g.done()
g=Fig('p6-cutout',430,'Original radius 0.50m disc with radius 0.25m hole whose centre is 0.25m from original normal axle')
o=(230,215);s=300;h=(o[0]+.25*s,o[1]);g.text(20,30,'target: original normal axle O');g.circle(o,.50*s,'fill');g.circle(h,.25*s,'danger',fill='bg');g.circle(o,7,'thin',fill='text');g.text(196,190,'O');g.circle(h,7,'thin',fill='danger');g.text(330,190,'hole CM');g.line((o[0],325),(h[0],325));g.text((o[0]+h[0])/2,352,'d = 0.25 m','middle');g.text(260,400,'R = 0.50 m; hole r = 0.25 m','middle');D[6,3]=g.done()

# Replace generated figures; unaffected teaching content stays in place.
for i,p in enumerate(FILES,1):
 s=p.read_text();k=0
 def change(m):
  global k
  ans=TWO if 'data-figure="p4-two-axis"' in m[0] else D.get((i,k),m[0]);k+=1;return ans
 s=re.sub(r'<svg\b.*?</svg>',change,s,flags=re.S)
 if i==4:s=s.replace('<!-- TWO_AXIS_FIGURE -->',TWO)
 # Update accompanying prose whose old claims required extra assumptions or labels.
 if i==5:
  s=s.replace('viewBox="0 0 520 520"','viewBox="0 0 520 560"',1).replace('<text x="20" y="342">B. a pure couple on a steering wheel</text>','<text x="20" y="330">B. steering-wheel couple</text>').replace('<text x="198" y="510">net force 0; torque ≠ 0</text>','<text x="260" y="545" text-anchor="middle">net force 0; torque ≠ 0</text>')
  s=s.replace('The drawn positions are the actual worked values: span 5.0 m, beam weight at 2.5 m, and the added load at 1.5 m from A.','The supports are exactly 5.0 m apart. Beam weight acts at 2.5 m and the added load at 1.5 m from A. Because the extra load is nearer A, expect R<sub>A</sub> &gt; R<sub>B</sub>. Force arrows share one scale.')
 if i==8:
  s=s.replace('The numbers are internally matched: L<sub>z</sub>=Iω=13.5 kg m²/s in both states.','The pictured model has a stool/rider core inertia I₀ = 0.60 kg m² and two point weights of 2.4 kg each, moved from r = 1.0 m to r = 0.50 m. Thus I = I₀+2mr² gives 5.4 then 1.8 kg m², and L<sub>z</sub> = 13.5 kg m²/s in both states. The model treats the core inertia as constant.')
 # Repair long labels in retained, correct SVGs. Values/structure stay intact.
 short={'same two 0.40 kg beads; same axle':'two 0.40 kg beads; fixed axle', 'B. slide both outward to r = 0.30 m':'B. radii doubled: 0.30 m', '⊙ axle normal to the page through the centre':'⊙ central normal axle', 'target axis stays at original centre O':'target: original normal axle O', 'removed-piece CM':'hole CM', 'R = 0.50 m; removed radius = 0.25 m':'R = 0.50 m; hole r = 0.25 m'}
 for a,b in short.items():s=s.replace(a,b)
 # Avoid clipping endpoint labels in the correct two-mass CM figure.
 if i==1:
  s=s.replace('<text x="282" y="42">xCM = 5 m</text>','<text x="305" y="42" text-anchor="middle">xCM = 5 m</text>')
  s=s.replace('<text x="411" y="42">x = 8 m</text>','<text x="440" y="42" text-anchor="middle">x = 8 m</text>')
 # Space adjacent radius labels while retaining both dimensions.
 if i==6:s=s.replace('<text x="212" y="237">0.15 m</text>','<text x="176" y="237">0.15 m</text>').replace('<text x="272" y="237">0.15 m</text>','<text x="276" y="267">0.15 m</text>')
 # Exact recalculation of the already-correct figures from their numeric scales.
 if i==1:
  scale=360/8;cmx=80+scale*(3*0+5*8)/(3+5)
  s=s.replace('cx="305" cy="140"',f'cx="{f(cmx)}" cy="140"')
 if i==6:
  # Beads: r=.15/.30 m, 400 units/m; cutout: r=.25, R=.50, 300 units/m.
  assert 260-400*.15==200 and 260+400*.30==380
  assert 300*.50==150 and 300*.25==75
 p.write_text(s)
print('Regenerated',len(D)+1,'figures from common coordinate/force mappings.')
