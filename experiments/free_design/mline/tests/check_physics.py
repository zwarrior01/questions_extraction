"""Independent exact checks of the authored numerical and symbolic derivations."""
from fractions import Fraction as F
import math
import sympy as s
n=0
def check(expr):
    global n
    assert expr
    n+=1
# Equal distances, escalator and a round trip.
L,V1,V2,t1,t2=s.symbols('L V1 V2 t1 t2', positive=True)
check(s.simplify(L/(L/(2*V1)+L/(2*V2))-2*V1*V2/(V1+V2))==0)
check(s.simplify(L/(L/t1+L/t2)-t1*t2/(t1+t2))==0)
t=s.symbols('t', real=True)
x=(t-2)**2
check(s.diff(x,t).subs(t,2)==0)
check(abs(x.subs(t,2)-x.subs(t,0))+abs(x.subs(t,4)-x.subs(t,2))==8)
check(s.diff(t-s.sin(t),t)==1-s.cos(t))
check((11*10+9*10)/20==10)
# Exponential and v(x), no finite-time extrema mistaken for limits.
x0,gamma,v0=s.symbols('x0 gamma v0', positive=True)
x=x0*(1-s.exp(-gamma*t)); v=s.diff(x,t); a=s.diff(v,t)
check(s.simplify(v-x0*gamma*s.exp(-gamma*t))==0)
check(s.simplify(a+x0*gamma**2*s.exp(-gamma*t))==0)
check(s.limit(x,t,s.oo)==x0)
z=s.symbols('z'); v=v0*(1-z/x0)
check(s.simplify(v*s.diff(v,z)+(v0**2/x0)*(1-z/x0))==0)
# Literal speed in 3.19, and the separately labelled corrected-unit scenario.
T=F(36)/(F(18,1000)+27)
check(T==F(2000,1501));check(36*T==F(72000,1501));check(F(18,1000)*T==F(36,1501))
check(F(36,45)*36==F(144,5));check(F(36,45)*18==F(72,5))
check(F(729,5)>100);check(F(500,81)<9)
g=s.symbols('g',positive=True)
check(s.simplify((40-g*t)-(-g*t))==40)
# Droplet order estimates, explicitly conditional models.
d=F(1,250); mass=1000*math.pi*float(d)**3/6; speed=math.sqrt(20000)
check(abs(mass-3.3510321638e-5)<1e-14)
check(abs(mass*speed-0.004739075134)<1e-10)
force=mass*speed**2/float(d)
check(abs(force-167.55160819)<1e-7)
check(52000<100*math.pi*force<54000)
# Braking: exact maximum closure, including every piece and final stops.
C=2*t*t-s.Rational(10,3)*(t-s.Rational(1,2))**2
check(s.solve(s.diff(C,t),t)==[s.Rational(5,4)])
check(C.subs(t,s.Rational(5,4))==s.Rational(5,4))
check(s.diff(C,t,2)<0)
check(C.subs(t,s.Rational(1,2))==s.Rational(1,2))
check(C.subs(t,s.Rational(7,2))==s.Rational(-11,2))
# Monkey: velocity peak, average peak, cycle gains and first arrival.
v=2*t*(3-t); h=s.integrate(v,(t,0,t)); avg=h/t
check(s.solve(s.diff(v,t),t)==[s.Rational(3,2)])
check(s.solve(s.diff(avg,t),t)==[s.Rational(9,4)])
check(avg.subs(t,s.Rational(9,4))==s.Rational(27,8))
check(h.subs(t,3)==9);check(s.integrate(-(t-3)*(6-t),(t,3,6))==-s.Rational(9,2))
roots=s.nroots(h-s.Rational(13,2)); root=next(float(r) for r in roots if abs(s.im(r))<1e-12 and 0<float(s.re(r))<3)
check(abs(root-1.95874708339175)<1e-12)
check(18<20<22.5);check(abs((18+root)/6-3.32645784723196)<1e-12)
# Delayed launches: both velocities and the gap match identically.
delay=s.sqrt(10/g); u=2*g*delay
v1=u-g*t;v2=u/2-g*(t-delay)
y1=100+u*t-g*t*t/2;y2=100+u/2*(t-delay)-g*(t-delay)**2/2
check(s.simplify(v1-v2)==0);check(s.simplify(y1-y2)==15)
check(s.simplify(u.subs(g,10))==20);check(s.simplify(delay.subs(g,10))==1)
print(f'Independent physics checks: {n} passed (SymPy + exact rational arithmetic).')
print(f'3.25 first arrival: {18+root:.10f} s; {(18+root)/6:.10f} cycles.')
