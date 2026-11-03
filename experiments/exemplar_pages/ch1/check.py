"""Independent exact verification: Fraction arithmetic, Decimal rounding; no floats."""
import ast,json,re
from fractions import Fraction as F
from decimal import Decimal as D, localcontext, ROUND_HALF_EVEN
from pathlib import Path
P=Path(__file__).parent;data=json.loads((P/'questions.json').read_text())
def evaluate(expr):
 def ev(n):
  if isinstance(n,ast.Expression):return ev(n.body)
  if isinstance(n,ast.Constant):return F(ast.get_source_segment(expr,n))
  if isinstance(n,ast.UnaryOp):return -ev(n.operand) if isinstance(n.op,ast.USub) else ev(n.operand)
  a,b=ev(n.left),ev(n.right)
  return {ast.Add:lambda:a+b,ast.Sub:lambda:a-b,ast.Mult:lambda:a*b,ast.Div:lambda:a/b,ast.Pow:lambda:a**int(b)}[type(n.op)]()
 return ev(ast.parse(expr,mode='eval'))
def value(row):
 terms=['('+t['text']+')' if re.fullmatch(r'-?\d+/\d+',t['text']) else t['text'] for t in row['tokens']]
 return evaluate(' '.join(terms).replace('×','*').replace('÷','/').replace('−','-').replace('^','**'))
counts={'questions':44,'arithmetic_rows':0,'operations':0,'roundings':0,'lineage_edges':0}
assert [q['number'] for q in data['questions']]==['2.'+str(i) for i in range(1,45)]
source=json.loads((P/'source.json').read_text())
assert [q['source_question'] for q in data['questions']]==[q['text'] for q in source['questions']]
for q in data['questions']:
 assert q['idea'] and q['answer'] and q['steps']
 for s in q['steps']:
  if 'motion' not in s:continue
  m=s['motion'];previous=set();expected=evaluate(m['expression']) if m['kind']=='arithmetic' else None
  for i,r in enumerate(m['rows']):
   ids=[t['id'] for t in r['tokens']];assert len(ids)==len(set(ids))
   for t in r['tokens']:
    if i:assert set(t['from'])<=previous,(q['number'],t)
    counts['lineage_edges']+=len(t['from'])
   previous=set(ids)
   if m['kind']=='arithmetic':
    if 'round' not in r:assert value(r)==expected,(q['number'],i,value(r),expected)
    counts['arithmetic_rows']+=1
   for c in r.get('checks',[]):
    a,b=F(c['operands'][0]),F(c['operands'][-1]);result={'+':lambda:a+b,'−':lambda:a-b,'×':lambda:a*b,'÷':lambda:a/b,'^':lambda:a**int(b),'neg':lambda:-a}[c['op']]()
    assert result==F(c['result'])
    assert any(re.fullmatch(r'-?[0-9]+(?:\.[0-9]+|/[0-9]+)?',t['text']) and F(t['text'])==result for t in r['tokens'])
    counts['operations']+=1
   if 'round' in r:
    z=r['round'];v=F(z['value'])
    with localcontext() as c:
     c.prec=100;rounded=(D(v.numerator)/D(v.denominator)).quantize(D(1).scaleb(-z['places']),rounding=ROUND_HALF_EVEN)
    assert rounded==D(z['result']),(q['number'],z,rounded)
    assert value(r)==F(z['result']);counts['roundings']+=1
with localcontext() as c:
 c.prec=90
 assert D(2).sqrt().quantize(D('.001'))==D('1.414')
 def atan(x):
  total=D(0);term=x;n=0
  while abs(term)>D('1e-85'):total+=term/(2*n+1);term*=-x*x;n+=1
  return total
 pi=16*atan(D(1)/5)-4*atan(D(1)/239)
 assert pi.quantize(D('1e-15'))==D('3.141592653589793')
 energy=D('1.66053906660')*D('2.99792458')**2
 assert energy==D('14.92418085601551330980014824')
 assert (energy/D('1.602176634')*100).quantize(D('.1'))==D('931.5')
 assert D('1.67')*D(3)**2/D('1.6')*100==D('939.375')
for expr,result in [('11+1','12'),('-10-(-15)','5'),('5*3','15'),('25-8','17'),('-27+8+8','-11'),('-11-(-13)','2'),('16.2*10.1','163.62'),('1/15+7/30+1/6','7/15'),('(39.6+39.9+39.5)/3','119/3'),('2.763*23.5/100','0.649305'),('49*0.5','24.5'),('24.5/50','0.49'),('2*206265','412530')]:assert evaluate(expr)==F(result)
def dimensions(*parts):return tuple(sum(F(power)*v[i] for v,power in parts) for i in range(3))
h=(1,2,-1);c=(0,1,-1);G=(-1,3,-2)
assert dimensions((h,F(1,2)),(c,F(1,2)),(G,F(-1,2)))==(1,0,0)
assert dimensions((h,F(1,2)),(G,F(1,2)),(c,F(-3,2)))==(0,1,0)
assert dimensions((h,F(1,2)),(G,F(1,2)),(c,F(-5,2)))==(0,0,1)
assert dimensions(((1,2,-2),1),((1,2,-1),2),((1,0,0),-5),(G,-2))==(0,0,0)
assert dimensions(((1,-1,-2),1),((0,1,0),4),((1,-1,-1),-1),((0,1,0),-1))==(0,3,-1)
page=(P/'index.html').read_text();embedded=re.search(r'<script id="chapter-data" type="application/json">(.*?)</script>',page,re.S).group(1)
assert json.loads(embedded)==data
assert (P/'tools.js').read_text() in page and (P/'styles.css').read_text() in page
assert not re.search(r'<(?:script|link|img)[^>]+(?:src|href)=["\']https?://',page)
print(json.dumps({'status':'PASS',**counts},indent=2))
