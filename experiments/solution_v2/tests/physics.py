import sympy as s
from pathlib import Path
import importlib.util,json
n=0
def check(x):
 global n
 assert x;n+=1
u,g,a,b,T,v0,th=s.symbols('u g a b T v0 th',positive=True)
check(s.Matrix([1,1]).dot(s.Matrix([1,-1]))==0)
check(s.sin(s.pi/2)/s.sin(s.pi/6)==2)
check(s.Rational(720)*1000/3600==200)
t=s.sqrt(s.Rational(3000)/s.Rational('9.8'));x=200*t
check(s.simplify(t-50*s.sqrt(6)/7)==0)
check(s.simplify(x*x-s.Rational(600000000,49))==0)
angle=float(s.atan(1500/x)*180/s.pi);check(abs(angle-23.20291180377577)<1e-10)
check(s.sqrt(5**2+5**2)==5*s.sqrt(2));check(s.tan(s.pi/4)==1)
for product,angle0 in [(0,90),(8,0),(4,60),(-8,180)]:check(8*s.cos(angle0*s.pi/180)==product)
tplane=2*u*s.sin(b)/(g*s.cos(a))
L=u*s.cos(b)*tplane-g*s.sin(a)*tplane**2/2
check(s.trigsimp(L-2*u*u*s.sin(b)*s.cos(a+b)/(g*s.cos(a)**2))==0)
check(s.simplify(s.expand_trig(s.diff(L,b).subs(b,s.pi/4-a/2)))==0)
check(s.simplify((v0*s.sin(th)*(2*v0*s.sin(th)/g)-g*(2*v0*s.sin(th)/g)**2/2))==0)
check(s.expand((u+v0*s.cos(th))*2*v0*s.sin(th)/g-2*v0*s.sin(th)*(u+v0*s.cos(th))/g)==0)
# Converter is structural only and flags its output; preserve the exact source.
base=Path(__file__).resolve().parents[1];spec=importlib.util.spec_from_file_location('converter',base/'tools/convert.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
for file in (base/'samples/specs').glob('*.json'):
 old=json.loads(file.read_text());out=m.convert(old);check(out['legacy_source']==old);check(out['question']==old['question']);check(out['review_required'] is True)
print(f'Physics / migration: {n} checks pass. Sight angle = {angle:.10f}° (g = 9.8).')
