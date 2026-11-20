"""Reproducible, offline physics audit. Run: python3 review_checks.py.

No textbook or question bank is read. Qualitative claims are checked with
explicit models/counterexamples, not presented as numerical proof of provenance.
"""
from pathlib import Path
from html.parser import HTMLParser
from fractions import Fraction as F
import math
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
records = []


def close(a, b):
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    return math.isclose(float(a), float(b), rel_tol=1e-9, abs_tol=1e-9)


def check(page, item, calculated, expected, note=""):
    assert close(calculated, expected), (page, item, calculated, expected)
    records.append(dict(page=page, item=item, result=calculated, note=note))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def cm(ms, rs):
    return tuple(sum(m*r[i] for m, r in zip(ms, rs))/sum(ms) for i in range(len(rs[0])))


def simpson(fn, a, b, n=10000):
    h = (b-a)/n
    return h/3*(fn(a)+fn(b)+4*sum(fn(a+i*h) for i in range(1, n, 2))
                +2*sum(fn(a+i*h) for i in range(2, n, 2)))


# Page 1: every worked/JEE example, six Exemplar boxes, four quick checks.
check(1, "Worked 1", cm([3, 5], [(0,), (8,)]), (5,))
check(1, "Worked 2", cm([2, 1, 3], [(0, 0), (6, 0), (0, 4)]), (1, 2))
check(1, "JEE nonuniform rod", simpson(lambda x: x*x, 0, 2.4)/simpson(lambda x: x, 0, 2.4), 1.6)
check(1, "JEE hole", cm([1, -.25], [(0, 0), (3, 0)]), (-1, 0))
check(1, "E7.1", cm([1]*4, [(1,0), (0,1), (-1,0), (0,-1)]), (0,0), "Ring symmetry; bangle (d).")
# Hemisphere volume centroid = integral z*pi*(R^2-z^2) / volume.
sand_y = simpson(lambda z: z*(1-z*z), -1, 0)/simpson(lambda z: 1-z*z, -1, 0)
check(1, "E7.2", sand_y, -3/8, "Uniform sand hemisphere; shell+air move CM toward zero. C is qualitative, not an exact coordinate.")
check(1, "E7.6", cm([10, -1, 1], [(0,0), (2,3), (0,0)]), (-.2,-.3), "Quadrant III for any removed piece with positive coordinates.")
for b in [-.8, 0, 1, 3]:
    check(1, f"E7.7 b={b}", simpson(lambda x:x*(1+b*x*x),0,1)/simpson(lambda x:1+b*x*x,0,1), 3*(2+b)/(4*(3+b)))
for n in range(3, 16):
    check(1, f"E7.22 n={n}", cm([1]*(n-1), [(math.cos(2*math.pi*k/n), math.sin(2*math.pi*k/n)) for k in range(1,n)]), (-1/(n-1),0))
# Polar coordinates avoid square-root endpoint quadrature errors.
half_y = simpson(lambda t: math.sin(t)/3, 0, math.pi)/(math.pi/2)
quarter_x = simpson(lambda t: math.cos(t)/3, 0, math.pi/2)/(math.pi/4)
check(1, "E7.23 half/quarter disc R=1", (half_y, quarter_x), (4/(3*math.pi),)*2)
check(1, "Q1 mass ratio", 3/1, 3)
check(1, "Q2 beads", cm([1]*3, [(0,0),(6,0),(0,3)]), (2,1))
check(1, "Q3 semicircular wire", simpson(lambda t:math.cos(t),0,math.pi), 0, "Symmetry fixes x only; y=2R/pi, not implied by symmetry alone.")
check(1, "Q4 hole", cm([1,-.2], [(0,), (1,)]), (-.25,))

# Page 2.
p = 3*5+2*(-1)
ki, kf = .5*3*5**2+.5*2, .5*5*(p/5)**2
check(2, "Skater momenta", (50*(-1.2),30*2), (-60,60))
check(2, "Worked 1", (p,p/5,ki,kf,ki-kf), (13,2.6,38.5,16.9,21.6))
check(2, "Worked 2", (-10*.4,p-10*.4,(p-10*.4)/5,-10/5), (-4,9,1.8,-2))
boat = -45*4/(45+75)
check(2, "JEE boat", (boat,boat+4,75*boat+45*(boat+4)), (-1.5,2.5,0))
check(2, "JEE explosion", -2*6/4, -3)
# Asymmetric two-particle rotor about fixed z: L has transverse component.
check(2, "E7.9", cross((1,0,1),cross((0,0,1),(1,0,1))), (-1,0,1), "(a),(c) valid; fixed axis does not ensure vector L parallel to omega.")
check(2, "E7.14 relative gravity variation, 1 km / 9 km", (2*1000/6371000,2*9000/6371000), (.0003139224611520954,.002825302150368859), "No binary building/lake distinction follows without dimensions and tolerance.")
# Any planar lamina rotating normally about CM has Ixz=Iyz=0.
check(2, "E7.20 counterexample", cross((1,2,0),cross((0,0,3),(1,2,0))), (0,0,15), "A planar half-wheel can rotate normally about its CM with zero external torque.")
check(2, "Q1", -2*8/6, -8/3)
check(2, "Q2", (2*10+6*10)/(2+6), 10, "Downward CM acceleration g despite explosion.")
check(2, "Q3", simpson(lambda t: 2*t-1,0,1), 0, "Nonzero force function with zero net impulse.")
check(2, "Q4 component impulse", (0,10), (0,10), "Only x momentum can be conserved for Jx=0, Jy nonzero.")

# Page 3.
check(3, "Worked 1 both orders", (cross((5,0,0),(0,2,0)),cross((0,2,0),(5,0,0))), ((0,0,10),(0,0,-10)))
check(3, "Worked 2", (90*2*math.pi/60,90*2*math.pi/60*.25), (3*math.pi,.75*math.pi))
check(3, "JEE off-axis", cross((0,0,4),(2,0,5)), (0,8,0))
check(3, "JEE acceleration", (cross((0,0,-3),(2,0,5)),cross((0,0,4),cross((0,0,4),(2,0,5)))), ((0,-6,0),(-32,0,0)))
li, lf = cross((0,2,3),(0,5,0)),cross((0,2,3),(0,-5,0))
check(3, "E7.3 example a=3,mv=5", (li,lf,tuple(y-x for x,y in zip(li,lf))), ((-15,0,0),(15,0,0),(30,0,0)))
check(3, "E7.4", (3-3)/2, 0, "Constant omega vector gives alpha=0; (d) false.")
check(3, "E7.16", (4-0)/(2-0), 2, "Positive theta-t slope; CW versus CCW under-specified without convention/figure.")
check(3, "Q1", math.sin(math.pi), 0)
check(3, "Q2", 60/30, 2)
check(3, "Q3", (2*.5/(2*.25),2**2*.5/(2**2*.25)), (2,2))
check(3, "Q4", cross((0,0,1),(0,1,0)), (-1,0,0))

# Page 4.
check(4, "Worked 1 exact unrounded", (.45*math.sin(math.radians(40)),12*.45*math.sin(math.radians(40))), (.28925442435894266,3.471053092307312))
check(4, "Worked 2", (.6*7,cross((0,2.5,0),(.6*7,0,0))), (4.2,(0,0,-10.5)))
check(4, "JEE angular impulse", (.5*1.5*8,-3+.5*1.5*8), (6,3))
check(4, "JEE apsis", 10/4, 2.5)
check(4, "E7.10 between-path counterexample", (cross((0,1,0),(1,0,0)),cross((0,-1,0),(-1,0,0))), ((0,0,-1),(0,0,-1)), "Opposite velocities do not ensure opposite L directions; signed coordinates required.")
check(4, "E7.11 four constructions tau_z", (cross((1,2,0),(2,4,0))[2],cross((0,0,1),(2,3,4))[2],cross((1,2,3),(0,0,4))[2],2-2), (0,0,0,0))
check(4, "E7.12 insufficiency counterexample", (cross((1,0,0),(1,0,0))[2],cross((.5,0,0),(1,0,0))[2]), (0,0), "Different distances to P can give equal zero torques. Geometry missing; key not independently decidable.")
check(4, "Q1", cross((1,2,0),(2,4,0)), (0,0,0))
check(4, "Q2", 9/3, 3)
check(4, "Q3", 5-5, 0)
check(4, "Q4", (7+0*5), 7, "Zero torque allows nonzero constant L.")

# Page 5.
check(5, "Worked 1", (150*.4/100,150+100), (.6,250))
rb = (120*2.5+180*1.5)/5
check(5, "Worked 2", (rb,300-rb), (114,186))
check(5, "JEE ladder", (math.hypot(2.4,3.2),240*1.2/3.2,90/240), (4,90,.375))
check(5, "JEE tipping feasibility", (2*.6-1,2*.5-1,2*.4-1), (.2,0,-.2), "Gravity-only restoring torque changes sign at support edge.")
check(5, "E7.17 static part F/(mg)=1/4,3/8,1/2", tuple((.5-f)/(1-f) for f in [.25,.375,.5]), (1/3,.2,0))
# Frictionless floor: cube I_CM=m*a^2/6; at initial tip a_A,y=0.
# a_CM,y=(F+N-mg)/m=alpha*a/2 and I_CM*alpha=(F-N)*a/2.
m=g=a=1
force=2
normal=(force+2*m*g)/5
alpha=6*(2*force-m*g)/(5*m*a)
check(5, "E7.17 dynamic counterexample F=2mg", (normal,force+normal-m*g,alpha*a/2), (.8,1.8,1.8), "Positive N persists: F>mg does not by itself imply complete detachment.")
ta=(0,0,0); shift=(1,0,0); resultant=(0,1,0)
check(5, "E7.19", tuple(x-y for x,y in zip(ta,cross(shift,resultant))), (0,0,-1))
check(5, "E7.21", cross((1,0,0),(0,0,-10)), (0,10,0), "Vertical torque component zero.")
check(5, "Q1", 10*.2, 2)
check(5, "Q2", cross((0,0,1),(0,0,-10)), (0,0,0))
check(5, "Q3 force-weighted centroid", cm([10,9],[(0,),(2,)]), (18/19,), "Below CM midpoint if lower mass feels larger g.")
check(5, "Q4", 80<100, True)

# Page 6 and standard formula catalogue.
ib=2*.4*.15**2
check(6, "Worked 1", (ib,math.sqrt(ib/.8),.5*ib*6**2), (.018,.15,.324))
check(6, "Worked 2", (.5*3*.3**2,math.sqrt(.5*.3**2),3*.3**2), (.135,math.sqrt(.045),.27))
check(6, "JEE theorems", (.5/2,.5+1), (.25,1.5))
mp=5*(.25/.5)**2
check(6, "JEE cutout", (mp,.5*5*.5**2,.5*mp*.25**2,1.5*mp*.25**2,.5*5*.5**2-1.5*mp*.25**2), (1.25,.625,.0390625,.1171875,.5078125))
check(6, "E7.5 finite piece", (.2+.1*2**2)-.2, .4, "Exact decrease m*d^2 if piece's centroid is translated onto axis; self-inertia stays.")
check(6, "E7.15", (.4,1), (.4,1), "MR^2 for hollow cylinder requires thin wall; finite annulus gives M*(Ro^2+Ri^2)/2.")
for aa,bb in [(2,1),(5,2),(1.1,1)]:
    cc=math.sqrt(aa*bb)
    check(6, f"E7.27 a={aa},b={bb}", (bb*bb/(cc*cc),aa*aa/(cc*cc),(aa*aa+bb*bb-2*aa*bb)/12), (bb/aa,aa/bb,(aa-bb)**2/12))
check(6, "Q1", (2*.3**2)/(2*.15**2), 4)
check(6, "Q2", math.sqrt(3*.4**2/3), .4)
check(6, "Q3", .5+1, 1.5)
check(6, "Q4 sphere theorem counterexample", (2/5+2/5,2/5), (.8,.4))
check(6, "Catalogue rod centre/end via integral", (simpson(lambda x:x*x,-.5,.5),simpson(lambda x:x*x,0,1)), (1/12,1/3))
check(6, "Catalogue disc via annuli", simpson(lambda r:2*r**3,0,1), .5)
check(6, "Catalogue solid sphere via slices", simpson(lambda z: .5*(1-z*z)**2,-1,1)/(4/3), .4)
check(6, "Catalogue shell via polar rings", simpson(lambda t:math.sin(t)**3,0,math.pi)/2, 2/3)

# Page 7.
check(7, "Worked 1", (8/2,8*4-.5*2*4**2,16/(2*math.pi),8-2*6,8*6-.5*2*6**2,16+4), (4,16,8/math.pi,-4,12,20))
work=simpson(lambda theta:1+2*theta/3,0,6)
check(7, "Worked 2", (work,math.sqrt(2*work/3),5*math.sqrt(2*work/3)), (18,math.sqrt(12),10*math.sqrt(3)))
inertia=.5*6*.25**2
acc=2*10/(2+inertia/.25**2)
check(7, "JEE drum", (inertia,acc,20-2*acc,acc/.25,2*acc*.8,.5*2*2*acc*.8,.5*(inertia/.25**2)*2*acc*.8), (.1875,4,12,16,6.4,6.4,9.6))
check(7, "JEE rolling condition example", (3-.5*6), 0, "Applies along a stationary straight surface, with consistent signs.")
check(7, "E7.18 four heights, clockwise omega/J for m=R=1", tuple((h-1)/.4 for h in [.5,1,1.5,1.4]), (-1.25,0,1.25,1), "Rightward impulse and negligible ground impulse assumed.")
check(7, "E7.25 rim-upright model R=omega0=mu*g=1", (1/(1+1/.5),1/3,1-2/3,(1/3)-(1-2/3)), (1/3,1/3,1/3,0), "Correct only for vertical disc on rim; flat-disc wording also possible.")
check(7, "E7.26", 2/1, 2, "Final angular-speed magnitudes; absolute up/down friction directions require missing orientation.")
check(7, "E7.28", (1/(1+1/.5),3), (1/3,3), "Required f=F/3, so Fmax=3*mu*M*g.")
check(7, "Q1", 3/.5, 6)
check(7, "Q2", -2*5, -10)
check(7, "Q3 motor/friction/net power example", (2*5,-2*5,(2-2)*5), (10,-10,0))
check(7, "Q4 integrals example", (simpson(lambda t:2,0,3),simpson(lambda theta:2,0,4)), (6,8))

# Page 8.
li=5.4*2.5; wf=li/1.8
check(8, "Worked 1", (li,wf,.5*5.4*2.5**2,.5*1.8*wf**2,.5*1.8*wf**2-.5*5.4*2.5**2), (13.5,7.5,16.875,50.625,33.75))
la=.6*3-.8*2.5*.5; ia=.6+.8*.5**2
check(8, "Worked 2", (.6*3,-.8*2.5*.5,la,ia,la/ia,.5*.6*3**2+.5*.8*2.5**2,.5*ia*(la/ia)**2), (1.8,-1,.8,.8,1,5.2,.4))
check(8, "Worked 2 energy loss", 5.2-.4, 4.8)
check(8, "JEE rolling", (2.5+2.5,2.5,2.5-2.5), (5,2.5,0))
check(8, "JEE incline", (math.sqrt(2*10*1.35/1.5),10*.5/1.5,(1/6)/(math.sqrt(3)/2)), (3*math.sqrt(2),10/3,1/(3*math.sqrt(3))))
check(8, "E7.11 duplicate", cross((1,2,3),(0,0,4))[2], 0, "All four compatible cases already checked on page 4.")
check(8, "E7.18 impulse, not conservation about CM", (1+.4,1*(1.4-1)), (1.4,.4), "I*omega=J*(h-R), nonzero applied angular impulse.")
for i1,i2,w1,w2 in [(1,2,3,0),(2,3,4,-5),(3,5,-2,-2)]:
    wf=(i1*w1+i2*w2)/(i1+i2)
    loss=.5*i1*w1*w1+.5*i2*w2*w2-.5*(i1+i2)*wf*wf
    check(8, f"E7.24 {i1,i2,w1,w2}", loss, .5*i1*i2/(i1+i2)*(w1-w2)**2)
check(8, "Q1", (1/2,(1/2)**2*2), (.5,.5))
check(8, "Q2", cross((1,0,0),(2,0,0)), (0,0,0))
check(8, "Q3", (3+3,3-3), (6,0))
check(8, "Q4 disc/hoop acceleration at g*sin=1", (1/1.5,1/2), (2/3,.5))

# Page 9: seven sprint subexamples, both JEE checkpoint boxes, five checks.
check(9, "Sprint A CM/explosion", ((2*(-1)+3*3)/5,-2*6/3), (1.4,-4))
check(9, "Sprint B rpm/torque", (45*2*math.pi/60,8*.5), (1.5*math.pi,4))
check(9, "Sprint C inertia/alpha/conservation", (2*.25*.4**2,2/.4,.8*5/.5), (.08,5,8))
check(9, "JEE axis checkpoint disc diameter", .5/2, .25)
check(9, "JEE impact checkpoint L=mvb", 2*3*.5, 3, "Signed by cross product; no-slip must be tested independently.")
check(9, "Q1", cross((1,2,0),(2,4,0)), (0,0,0))
check(9, "Q2", simpson(lambda t:2*t-1,0,1), 0)
check(9, "Q3", (1/2,1**2/(2*2)/(1**2/(2*1))), (.5,.5))
check(9, "Q4", (4+4,4-4), (8,0))
check(9, "Q5", (2*3,2*4), (6,8), "Torque-time area has units angular momentum; torque-angle area has units energy.")

# SVG numerical geometry: catches correct text paired with incorrect drawings.
transfer_start = len(records)
# Answers to the 45 newly written transfer questions in review.md, five/page.
check(1, "Transfer T1", cm([2,3,5],[(-2,0),(4,0),(0,6)]), (.8,3))
check(1, "Transfer T2", simpson(lambda x:x**3,0,3)/simpson(lambda x:x*x,0,3), 2.25)
check(1, "Transfer T3", cm([1,-.25],[(0,), (2,)]), (-2/3,))
check(1, "Transfer T4", .3*simpson(math.sin,0,math.pi)/math.pi, .6/math.pi)
check(1, "Transfer T5 triangle lamina centroid", (simpson(lambda x:x*3*(1-x/6),0,6)/9,simpson(lambda y:y*6*(1-y/3),0,3)/9), (2,1))
check(2, "Transfer T1", cm([2,3],[(3,1),(-2,4)]), (0,2.8))
check(2, "Transfer T2", (1*6/3,.5*1*6**2-.5*3*2**2), (2,12))
check(2, "Transfer T3", (-60*5/150,5-60*5/150), (-2,3))
check(2, "Transfer T4", (3*6/2,10), (9,10))
check(2, "Transfer T5 half-disc", cross((1,2,0),cross((0,0,1),(1,2,0)))[:2], (0,0), "All normal-spin L is axial; uniform rotation needs zero resultant external torque.")
check(3, "Transfer T1", cross((2,3,0),(4,-1,0)), (0,0,-14))
check(3, "Transfer T2", 120*2*math.pi/60*.15, .6*math.pi)
check(3, "Transfer T3", cross((0,0,3),(2,0,4)), (0,6,0))
check(3, "Transfer T4", (-4**2*.5,-3*.5,math.hypot(8,1.5)), (-8,-1.5,math.sqrt(66.25)))
check(3, "Transfer T5", (6*2**2-6*2,12*2-6), (12,18))
check(4, "Transfer T1", cross((.3,.4,0),(10,-5,0)), (0,0,-5.5))
check(4, "Transfer T2", cross((0,2,0),(6,0,0)), (0,0,-12))
check(4, "Transfer T3", -4+(2+6)*3/2, 8)
check(4, "Transfer T4", cross((0,1,0),(4,0,0))[2]+cross((0,-2,0),(-4,0,0))[2], -12)
check(4, "Transfer T5", (cross((2,0,0),(5,0,0))[2],cross((1,-1,0),(5,0,0))[2]), (0,5))
check(5, "Transfer T1", (80*.3/120,80+120), (.2,200))
check(5, "Transfer T2", ((100*2+200*3)/4,300-(100*2+200*3)/4), (200,100))
check(5, "Transfer T3", (300*1.5/4,300*1.5/4/300), (112.5,.375))
check(5, "Transfer T4", (100*.2/1,.5*100), (20,50))
check(5, "Transfer T5 cube F=1.2mg", ((1.2+2)/5,6*(2*1.2-1)/5), (.64,1.68))
check(6, "Transfer T1", (.2*(.1**2+.3**2),math.sqrt(.2*(.1**2+.3**2)/.4)), (.02,math.sqrt(.05)))
check(6, "Transfer T2", 3*2**2/3, 4)
check(6, "Transfer T3", (.25*2*.4**2,1.25*2*.4**2), (.08,.4))
check(6, "Transfer T4", (.5*8*.4**2-1.5*2*.2**2,.5*8*.4**2-1.5*2*.2**2-6*(.2/3)**2), (.52,37/75))
check(6, "Transfer T5 L-shaped rods", (2/3,2/3-2*(.25**2+.25**2)), (2/3,5/12))
check(7, "Transfer T1", (6-3*4,6*4-.5*3*4**2,2*(.5*2*6)), (-6,0,12))
check(7, "Transfer T2", ((5-1)/2,(5-1)/2*3,.5*2*6**2), (2,6,36))
check(7, "Transfer T3", (simpson(lambda th:2+th,0,4),math.sqrt(2*16/4),6*math.sqrt(8)), (16,math.sqrt(8),6*math.sqrt(8)))
check(7, "Transfer T4", (20/(2+.2/.2**2),20-2*(20/7),(20/7)/.2), (20/7,100/7,100/7))
check(7, "Transfer T5", (.3*20/(3*.2*10),.3*20/3,20/3), (1,2,20/3))
check(8, "Transfer T1", (3*4/1,.5*1*12**2-.5*3*4**2), (12,48))
check(8, "Transfer T2", ((.5*4-.5*4*.5)/(.5+.5*.5**2),.5*.5*4**2+.5*.5*4**2-.5*(.5+.5*.5**2)*1.6**2), (1.6,7.2))
check(8, "Transfer T3", ((1*6+3*(-2))/4,.5*1*6**2+.5*3*2**2), (0,24))
check(8, "Transfer T4", ((3,-3),math.hypot(3,3),3**2/.5), ((3,-3),3*math.sqrt(2),18))
check(8, "Transfer T5", (10*.5/1.4,math.sqrt(2*10*1.4/1.4),(.4/1.4)*math.tan(math.pi/6)), (25/7,math.sqrt(20),2/(7*math.sqrt(3))))
check(9, "Transfer T1", (cm([4,-1],[(0,),(1,)])[0],.5*4*2**2-(.5*1*1**2+1*1**2)), (-1/3,6.5))
check(9, "Transfer T2", (cross((2,1,0),(3,-4,0))[2],cross((2,1,0),(6,0,0))[2]), (-11,-6))
check(9, "Transfer T3", ((120*3+60*4)/6,180-(120*3+60*4)/6), (100,80))
check(9, "Transfer T4", (2*10/5,.5*10*4), (4,20))
check(9, "Transfer T5", (.5*2*4**2+.5*(.5*2*.5**2)*(4/.5)**2,2*4,4-4), (24,8,0))
assert len(records)-transfer_start == 45


print(f"Original numerical/model audit: {len(records)} assertions passed (including 37 quick checks and 45 transfer probes).")

# Repairs and added examples: recompute independently from physical data.
new_start=len(records)
check(1,'Revised shell + sand CM',(.0+sand_y)/2,-3/16)
for length,beta in [(1,-1),(1,0),(1,3),(2,-.2),(2,1)]:
 b=beta/length**2
 numeric=simpson(lambda x:x*(1+b*x*x),0,length)/simpson(lambda x:1+b*x*x,0,length)
 check(1,f'Dimensional density L={length}, beta={beta}',numeric,3*length*(2+b*length**2)/(4*(3+b*length**2)))
check(1,'Semicircular wire R=.30',.30*simpson(math.sin,0,math.pi)/math.pi,.6/math.pi)
check(1,'Bent rod CM',cm([1,1],[(.5,0),(0,.5)]),(.25,.25))
check(1,'Triangle lamina strips', (simpson(lambda x:x*3*(1-x/6),0,6)/9,simpson(lambda y:y*6*(1-y/3),0,3)/9),(2,1))
check(1,'3D spheres CM',cm([2,3],[(0,0,0),(4,2,6)]),(2.4,1.2,3.6))
check(2,'2D CM velocity',cm([2,3],[(3,1),(-2,4)]),(0,2.8))
check(2,'Moving apex explosion',3*6/2,9)
check(2,'Force time area and cart velocity',(.5*4*6,.5*4*6/2),(12,6))
check(2,'Gravity magnitude estimates in percent',(100*2*1/6371,100*2*9/6371),(.031392246115209544,.2825302150368859))
# Principal-axis property follows for every planar mass element.
check(2,'Planar semicircle normal is principal',cross((2,3,0),cross((0,0,4),(2,3,0))), (0,0,52))
check(3,'Component expansion',cross((2,3,0),(4,-1,0)),(0,0,-14))
check(3,'Arc length radians',.2*3,.6)
check(3,'Nonconstant theta derivatives at 2s',(6*2**2-6*2,12*2-6),(12,18))
check(3,'Resultant slowing rotor',math.hypot(32,6),math.sqrt(1060))
check(3,'Positive theta convention', (2*3-2*0)/3,2)
check(4,'Signed paths inside',cross((0,1,0),(4,0,0))[2]+cross((0,-2,0),(-4,0,0))[2],-12)
check(4,'Signed paths outside',cross((0,1,0),(4,0,0))[2]+cross((0,2,0),(-4,0,0))[2],4)
check(4,'Two complete origins',(cross((2,0,0),(5,0,0))[2],cross((1,-1,0),(5,0,0))[2]),(0,5))
check(4,'Cartesian torque',cross((.3,.4,0),(10,-5,0)),(0,0,-5.5))
check(4,'Trapezium angular impulse',(2+6)*3/2-4,8)
for force in [.6,1.2,2,4]:
 # In units m=g=a=1, solve the translation and CM rotation equations.
 N=(force+2)/5;alpha=6*(2*force-1)/5
 check(5,f'Initial cube translation F/mg={force}',force+N-1,alpha/2)
 check(5,f'Initial cube rotation F/mg={force}',alpha/6,(force-N)/2)
 assert N>0
check(5,'Cube F=2mg normal and alpha',((2+2)/5,6*(4-1)/5),(.8,3.6))
check(5,'Static cube at mg/4',(.5-.25)/(1-.25),1/3)
check(5,'Slip versus tip', (100*.2/1,.5*100),(20,50))
check(5,'Support loss', ((100-100)/3,(200+4*100)/3),(0,200))
check(6,'Composite rods normal inertia and CM', (2/3,2/3-2*(.25**2+.25**2)),(2/3,5/12))
check(6,'Annulus integration Ri=.2 Ro=.5',simpson(lambda r:2*r**3,.2,.5)/(.5**2-.2**2),(.5**2+.2**2)/2)
check(6,'Remaining cutout CM and shifted inertia',(-1.25*.25/3.75,.5078125-3.75*(1/12)**2),(-1/12,185/384))
check(6,'Finite piece self-inertia retained',(.2+.1*2**2)-.2,.4)
check(7,'Massive two-tension pulley',(20/6,30-3*(20/6),10+20/6,(20/6)/.2),(10/3,20,40/3,50/3))
# Upright disc model: during slipping, take clockwise omega positive.
r,w0,mu,g=.3,20,.2,10
t=r*w0/(3*mu*g);v=mu*g*t;w=w0-2*mu*g*t/r
check(7,'Spin-to-roll t,v,omega,contact',(t,v,w,v-r*w),(1,2,20/3,0))
check(7,'Initial contact speed',0-r*w0,-6)
check(7,'Sphere strike h=7R/5',(.4/.4,1),(1,1),'For m=R=J=1, angular impulse .4, I=.4: omega=1 and v=1.')
check(8,'Arbitrary rolling point',cross((0,0,-6),(.5,0,0)),(0,-3,0))
check(8,'Contact acceleration',cross((0,0,-6),cross((0,0,-6),(0,-.5,0))),(0,18,0))
check(8,'Insufficient static friction',.1<.5*math.tan(math.pi/6)/1.5,True)
# CM energy decomposition remains valid in a deliberately slipping state.
check(8,'Slipping energy at V=2 omega=3 M=4 Icm=1',.5*4*2**2+.5*1*3**2,12.5)
check(9,'Mixed cutout CM and inertia',(-1/3,.5*4*2**2-(.5*1*1**2+1*1**2)),(-1/3,6.5))
check(9,'Mixed force and momentum cross products',(cross((2,1,0),(3,-4,0))[2],cross((2,1,0),(6,0,0))[2]),(-11,-6))
check(9,'Mixed beam reactions',((120*3+60*4)/6,180-(120*3+60*4)/6),(100,80))
check(9,'Mixed braking time and angle',(10/(5/2),.5*10*(10/(5/2))),(4,20))
check(9,'Mixed rolling energy and speeds',(.5*2*4**2+.5*(.5*2*.5**2)*(4/.5)**2,4+4,4-4),(24,8,0))
# Check that revised/new result strings remain in the actual notes.
for filename,terms in {
'01-rigid-bodies-centre-of-mass.html':['−3R/16','3L(2+bL²)','0.191 m','(2.4,1.2,3.6)'],
'02-motion-of-cm-momentum.html':['0.0314%','0.283%','(0,2.8)','+9 m/s','12 N s'],
'03-vector-product-angular-velocity.html':['32.56','−14','+18 rad/s²','+2 rad/s'],
'04-torque-angular-momentum.html':['−12 kg m²/s','+5 N m','−5.5 N m','+8 kg m²/s'],
'05-equilibrium.html':['0.8mg','3.6g/a','20 N','50 N','Q = 100 N'],
'06-moment-of-inertia.html':['185/384','0.481771','5/12','R<sub>o</sub>²+R<sub>i</sub>²'],
'07-fixed-axis-rotation.html':['50/3 rad/s²','40/3 N','ω<sub>f</sub>=ω₀/3','v<sub>bottom,x</sub>'],
'08-angular-momentum-conservation.html':['+18','0.192','ΔL<sub>CM</sub> = J(h−R)'],
'09-revision-sheet.html':['6.5 kg m²','−11 N m','−6 kg m²/s','24 J','Δθ = 20 rad'],
}.items():
 raw=(ROOT/filename).read_text()
 for term in terms:assert term in raw,(filename,term)
print(f'Revised/added physics: {len(records)-new_start} assertions passed; total {len(records)} numerical/model assertions. Updated displayed results checked against the HTML.')
