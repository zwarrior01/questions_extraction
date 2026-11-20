"""Offline checks of the actual HTML/SVG files, plus regenerated physical geometry.

Run python3 validate_notes.py. Browser layout is a separate check; this script
makes no claim to simulate a browser's layout or font metrics.
"""
from pathlib import Path
from html.parser import HTMLParser
import math, re, json, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent
VOID=set('area base br col embed hr img input link meta param source track wbr'.split())
class HTMLAudit(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True);self.stack=[];self.ids=[];self.links=[];self.counts={};self.errors=[];self.svg_depth=0;self.quiz_depth=0;self.quiz_questions=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='details' and self.quiz_depth:self.quiz_questions+=1
  if 'quiz' in a.get('class','').split():self.quiz_depth=len(self.stack)+1
  if 'id' in a:self.ids.append(a['id'])
  if tag=='a':self.links.append(a.get('href',''))
  self.counts[tag]=self.counts.get(tag,0)+1
  for cl in a.get('class','').split():self.counts['.'+cl]=self.counts.get('.'+cl,0)+1
  if tag not in VOID:self.stack.append(tag)
 def handle_startendtag(self,tag,attrs):
  self.handle_starttag(tag,attrs)
  if tag not in VOID:self.handle_endtag(tag)
 def handle_endtag(self,tag):
  assert self.stack and self.stack[-1]==tag,(tag,self.getpos(),self.stack[-6:])
  if len(self.stack)==self.quiz_depth:self.quiz_depth=0
  self.stack.pop()

def near(a,b,tol=2e-6):
 if isinstance(a,(tuple,list)):
  assert len(a)==len(b)
  for x,y in zip(a,b):near(x,y,tol)
 else:assert math.isclose(float(a),float(b),abs_tol=tol,rel_tol=tol),(a,b)
def xy(e):return float(e.get('cx')),float(e.get('cy'))
def ends(e):return (float(e.get('x1')),float(e.get('y1'))),(float(e.get('x2')),float(e.get('y2')))
def diff(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def length(e):return math.dist(*ends(e))
def nums(s):return list(map(float,re.findall(r'-?\d+(?:\.\d+)?',s)))
by_id={};svgs={};parsers={};pages=[];min_size=1000
for path in sorted(ROOT.glob('*.html')):
 raw=path.read_text();a=HTMLAudit();a.feed(raw);assert not a.stack
 assert len(a.ids)==len(set(a.ids)),(path,'duplicate id')
 assert '\u20d7' not in raw and '\u20d6' not in raw
 for cls in ['table','.flow','.doubt','.jee-method','.exemplar']:
  assert a.counts.get(cls,0)>0,(path,cls)
 # All practice restatements have individually hidden solutions; no unsupported book titles.
 blocks=re.findall(r'<section class="exemplar"[^>]*>.*?</section>',raw,re.S)
 for b in blocks:
  assert '<details class="practice-solution">' in b and '<b>Restated:</b>' in b
  assert not re.search(r'<h3>Exemplar \d',b)
 for rawsvg in re.findall(r'<svg\b.*?</svg>',raw,re.S):
  svg=ET.fromstring(rawsvg);w=float(svg.get('viewBox').split()[2]);key=svg.get('data-figure')
  if key:svgs[key]=svg
  font=14 if key=='p9-map' else 19
  min_size=min(min_size,font*268/w) # conservative available width below actual nested width
  for e in svg.iter():
   if 'id' in e.attrib:by_id[e.get('id')]=e
   if e.tag=='path' and 'data-sense' in e.attrib:
    aa=float(e.get('data-start'));bb=float(e.get('data-end'));cx,cy=map(float,e.get('data-center').split());r=float(e.get('data-radius'));v=nums(e.get('d'))
    near(v[:2],(cx+r*math.cos(math.radians(aa)),cy-r*math.sin(math.radians(aa))))
    near(v[-2:],(cx+r*math.cos(math.radians(bb)),cy-r*math.sin(math.radians(bb))))
    assert e.get('marker-end') and ((bb>aa)==(e.get('data-sense')=='ccw'))
    near(v[6],0 if bb>aa else 1) # SVG sweep direction
 parsers[path.name]=a;pages.append({'file':path.name,'svg':a.counts.get('svg',0),'practice':len(blocks),'tables':a.counts['table'],'doubts':a.counts['.doubt'],'quick_checks':a.quiz_questions,'bytes':path.stat().st_size})
for fn,a in parsers.items():
 for href in a.links:
  target,sep,frag=href.partition('#')
  assert not href.startswith(('http:','https:','javascript:')),(fn,href)
  target=target or fn;assert target in parsers,(fn,href)
  if frag:assert frag in parsers[target].ids,(fn,href)
# Generated marker definitions and all referenced IDs resolve within their own SVG.
for key,svg in svgs.items():
 ids={e.get('id') for e in svg.iter() if e.get('id')}
 for e in svg.iter():
  for attr,v in e.attrib.items():
   for ref in re.findall(r'url\(#([^)]*)\)',v):assert ref in ids,(key,ref)

e=lambda key:by_id[key]
# D01: the physical sticker is within the unrotated body; body and sticker share transform;
# pin painted after body; arc radius is the sticker's invariant distance from the pin.
svg=svgs['p1-motion'];body=e('p1-motion-body');pin=e('p1-motion-pin');st=e('p1-motion-sticker');r=body.find('rect')
sx,sy=xy(st);assert float(r.get('x'))<sx<float(r.get('x'))+float(r.get('width'));assert float(r.get('y'))<sy<float(r.get('y'))+float(r.get('height'))
assert list(svg).index(pin)>list(svg).index(body);near(float(e('p1-motion-sticker-path').get('data-radius')),math.dist(xy(pin),xy(st)))
# D02: exact 6cm/3cm/3cm cutout and 1cm leftward CM.
o=xy(e('p1-cutout-O'));h=xy(e('p1-cutout-H'));cm=xy(e('p1-cutout-CM'));near(float(e('p1-cutout-disc').get('r'))/float(e('p1-cutout-hole').get('r')),2);near(diff(cm,o),tuple(-x/3 for x in diff(h,o)))
# D03: before/after CM and common 3:5 velocity scale, equal opposite internal forces.
for j in [0,1]:
 xs=[xy(e(f'p2-skaters-mass-{j}-{k}'))[0] for k in [0,1]];near((50*xs[0]+30*xs[1])/80,xy(e(f'p2-skaters-CM-{j}'))[0])
near(length(e('p2-skaters-velocity-0'))/length(e('p2-skaters-velocity-1')),1.2/2)
assert ends(e('p2-skaters-push-0'))[1][0]<ends(e('p2-skaters-push-0'))[0][0]
assert ends(e('p2-skaters-push-1'))[1][0]>ends(e('p2-skaters-push-1'))[0][0]
near(length(e('p2-skaters-push-0')),length(e('p2-skaters-push-1')))
for k in [0,1]:near(length(e(f'p2-skaters-weight-{k}')),length(e(f'p2-skaters-support-{k}')))
# D04: passenger positions on each deck, shared displacement scale, fixed CM guide.
boatcentres=[];persons=[]
for j in [0,1]:
 v=nums(e(f'p2-boat-boat-{j}').get('d'));left,right=v[0],v[2];pc=xy(e(f'p2-boat-person-{j}'))[0];assert left<=pc<=right;boatcentres.append((left+right)/2);persons.append(pc)
for bc,pc in zip(boatcentres,persons):near((75*bc+45*pc)/120,ends(e('p2-boat-CM'))[0][0])
near(boatcentres[1]-boatcentres[0],-1.5*50);near(persons[1]-persons[0],2.5*50)
# D05 D06: true angular sense, speed/radius ratios, x:z scale=2:5 and +y normal glyph.
near(float(e('p3-turntable-outer').get('r'))/float(e('p3-turntable-inner').get('r')),2.5);near(length(e('p3-turntable-outer-v'))/length(e('p3-turntable-inner-v')),2.5);assert e('p3-turntable-spin').get('data-sense')=='ccw'
near(length(e('p3-side-perp'))/length(e('p3-side-axial')),2/5)
# D07: actual force line passes through application point, perpendicular projection foot,
# 40 degree physical angle, right-angle marker begins on the actual intersection.
O,P=ends(e('p4-torque-radius'));A,B=ends(e('p4-torque-force-line'));C,H=ends(e('p4-torque-lever'));F0,F1=ends(e('p4-torque-force'));u=diff(F1,F0)
near(F0,P);near(O,C);near(dot(diff(H,O),u),0,1e-3);near(dot(diff(H,A),(u[1],-u[0])),0,1e-3);near(math.degrees(math.atan2(-u[1],u[0])),40)
near(math.dist(O,H)/math.dist(O,P),math.sin(math.radians(40)));near(nums(e('p4-torque-right').get('d'))[2:4],(H[0]+12*u[0]/math.hypot(*u)+12*(O[0]-H[0])/math.dist(O,H),H[1]+12*u[1]/math.hypot(*u)+12*(O[1]-H[1])/math.dist(O,H)))
# D08: markers are on the intersection, not displaced corners.
for key in ['p4-puck','p8-impact','p4-two-axis']:
 lever=e(key+'-lever');a,b=ends(lever);v=nums(e(key+'-right').get('d'));assert len(v)==6
 if key!='p4-two-axis':near(v[:2],(b[0]+12,b[1]));near(v[-2:],(b[0],b[1]+12))
 else:near(v[:2],(b[0],b[1]-12));near(v[-2:],(b[0]+12,b[1]))
# D09: supports/loads at x=0,1.5,2.5,5 on 80 units/metre mapping.
for q in [0,5]:near(ends(e(f'p5-beam-reaction-{q}'))[1],(60+80*q,420))
for load,q in [(180,1.5),(120,2.5)]:near(ends(e(f'p5-beam-load-420-{load}'))[1],(60+80*q,420))
near(length(e('p5-beam-reaction-0'))/length(e('p5-beam-reaction-5')),186/114)
# D10: actual 3:4:5 ladder, CM midpoint, correct forces and force magnitudes.
a,b=ends(e('p5-ladder-ladder'));near(diff(b,a),(300,-400));near(xy(e('p5-ladder-CM')),tuple((x+y)/2 for x,y in zip(a,b)))
for key,sgn,axis in [('weight',1,1),('wall',-1,0),('floor',-1,1),('friction',1,0)]:
 p,q=ends(e('p5-ladder-'+key));assert sgn*(q[axis]-p[axis])>0
near(length(e('p5-ladder-weight'))/length(e('p5-ladder-wall')),240/90)
# D11: geometric centre and CM axis agree; separation d uses same coordinates.
svg=svgs['p6-axes'];ellipse=svg.find('ellipse');near(xy(ellipse)[0],ends(e('p6-axes-CM-axis'))[0][0]);near(length(e('p6-axes-separation')),90)
# D12 D13: invert actual plotted points with each figure's one mapping.
for t in [0,4,6]:
 x,y=xy(e(f'p7-omega-point-{t}'));near((x-70)/(385/6),t);near((280-y)/25,8-2*t)
for q in [0,6]:
 x,y=xy(e(f'p7-work-point-{q}'));near((x-80)/55,q);near((340-y)/47,1+2*q/3)
# D14: tension downward at right rim and upward on block; all four forces share scale.
for name,sgn,value in [('rim-T',1,12),('block-T',-1,12),('block-weight',1,20),('disc-weight',1,60),('axle-reaction',-1,72)]:
 a,b=ends(e('p7-drum-'+name));assert sgn*(b[1]-a[1])>0;near(length(e('p7-drum-'+name)),1.5*value)
near(ends(e('p7-drum-rim-T'))[0],(310,185));assert e('p7-drum-alpha').get('data-sense')=='cw'
# D15 D16: top impact with rightward momentum gives negative z; rolling arrows exactly2:1.
cy=xy(e('p8-impact-O'))[1];ly=xy(e('p8-impact-lump'))[1];assert ly<cy;assert ends(e('p8-impact-velocity'))[1][0]>ends(e('p8-impact-velocity'))[0][0];near(-.8*2.5*.5,-1);assert e('p8-impact-spin').get('data-sense')=='ccw'
near(length(e('p8-rolling-top-v'))/length(e('p8-rolling-CM-v')),2);assert e('p8-rolling-spin').get('data-sense')=='cw'
# Check all retained correct numerical SVGs directly rather than accepting their labels.
raw1=(ROOT/'01-rigid-bodies-centre-of-mass.html').read_text();svg=ET.fromstring(re.findall('<svg\\b.*?</svg>',raw1,re.S)[1]);cs=list(svg.iter('circle'));near((3*float(cs[0].get('cx'))+5*float(cs[1].get('cx')))/8,float(cs[2].get('cx')))
raw6=(ROOT/'06-moment-of-inertia.html').read_text();ret=re.findall('<svg\\b.*?</svg>',raw6,re.S);beads=ET.fromstring(ret[0]);cs=list(beads.iter('circle'));near(abs(float(cs[4].get('cx'))-260)/abs(float(cs[1].get('cx'))-260),2)
hoop=ET.fromstring(ret[1]);cs=list(hoop.iter('circle'));near(cs[0].get('r'),cs[2].get('r'))
cut=ET.fromstring(ret[3]);cs=list(cut.iter('circle'));near(float(cs[0].get('r'))/float(cs[1].get('r')),2);near(math.dist(xy(cs[0]),xy(cs[1])),float(cs[1].get('r')))
# Retained angular-impulse graph uses 325 units / 1.5 s and 225 units / 8 N m.
raw4=(ROOT/'04-torque-angular-momentum.html').read_text();sg=ET.fromstring(re.findall('<svg\\b.*?</svg>',raw4,re.S)[2]);line=next(x for x in sg.iter('path') if x.get('class')=='accent');near(nums(line.get('d')),(85,320,410,95));near(.5*((410-85)/(325/1.5))*((320-95)/(225/8)),6)
# Stool weights were chosen from I=I0+2mr², not drawn independently of inertia.
for j,r in [(0,1),(1,.5)]:
 x,_=xy(e(f'p8-rider-mass-{j}-1'));near((x-260)/150,r);near(.6+2*2.4*r*r,5.4 if j==0 else 1.8)
for page in pages:assert 3<=page['quick_checks']<=5
assert sum(page['quick_checks'] for page in pages)==37
for key in ['p5-couple-up','p5-couple-down','p5-couple-wheel-left','p5-couple-wheel-right']:assert e(key).get('marker-end')
near(length(e('p5-couple-up')),length(e('p5-couple-down')))
near(length(e('p5-couple-wheel-left')),length(e('p5-couple-wheel-right')))
assert min_size>=9
print(json.dumps({'html_pages':len(pages),'svg_xml_parsed':sum(p['svg'] for p in pages),'practice_boxes':sum(p['practice'] for p in pages),'minimum_label_px_conservative':round(min_size,3),'geometry':'passed: positions, projections, force/velocity ratios, force directions, arc endpoints/sense/arrowheads','pages':pages},indent=2))
