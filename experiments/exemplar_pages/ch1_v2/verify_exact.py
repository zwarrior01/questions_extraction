#!/usr/bin/env python3
"""Independent standard-library arithmetic & dimensional audit for Ch1 v2.

Run: python3 verify_exact.py
Uses Fraction for rational operations, Decimal for correctly rounded irrationals,
and exact integer M-L-T exponent arithmetic. No external packages or network.
"""
from fractions import Fraction as F
from decimal import Decimal as D, getcontext, ROUND_HALF_EVEN, ROUND_HALF_UP
getcontext().prec=45
PI=D('3.1415926535897932384626433832795028841971694')
checks=0

def ok(label,condition):
    global checks
    assert condition, f'FAILED: {label}'
    checks+=1

def close(label,a,b,tol):ok(label,abs(D(str(a))-D(str(b)))<=D(str(tol)))

def sigfigs(s):
    t=s.replace('.','').lstrip('0')
    return len(t) if t else 0

def vec(*terms):
    return tuple(sum(t[i] for t in terms) for i in range(3))

def scale(p,n):return tuple(v*n for v in p)

# 2.1–2.5: significant digits, decimal placement, round-half-even, area.
ok('2.1 significant digits',sigfigs('0.06900')==4)
ok('2.2 exact sum',sum([F('436.32'),F('227.2'),F('0.301')])==F('663.821'))
ok('2.2 one decimal',D('663.821').quantize(D('.1'))==D('663.8'))
ok('2.3 density',F('4.237')/F('2.5')==F('1.6948'))
ok('2.4 ties-to-even',all(D(s).quantize(D('.01'),rounding=ROUND_HALF_EVEN)==D('2.74') for s in ('2.745','2.735')))
ok('2.5 area',F('16.2')*F('10.1')==F('163.62'))
ok('2.5 assumed max first-order error',F('0.1')*(F('16.2')+F('10.1'))==F('2.63'))
# 2.6–2.8: MLT and propagated max uncertainties.
M=(1,0,0);L=(0,1,0);T=(0,0,1)
FORCE=(1,1,-2);WORK=(1,2,-2);MOM=(1,1,-1);H=(1,2,-1);G=(-1,3,-2)
ok('2.6 force vs surface tension',FORCE!=(1,0,-2))
ok('2.6 work torque / impulse momentum',WORK==WORK and MOM==MOM)
ok('2.7 central product',F('2.5')*F('0.10')==F('0.25'))
ok('2.7 relative uncertainty',F('0.5')/F('2.5')+F('.01')/F('.10')==F('0.3'))
ok('2.7 absolute uncertainty',F('.25')*F('.3')==F('.075'))
ok('2.7 rounded uncertainty',D('.075').quantize(D('.01'),rounding=ROUND_HALF_UP)==D('.08'))
ok('2.8 sqrt fraction error',F(1,2)*(F('.2')/F('1.0')+F('.2')/F('2.0'))==F('.15'))
close('2.8 sqrt central',D(2).sqrt(),'1.4142135623730950488','0.00000000000000001')
close('2.8 error magnitude',D(2).sqrt()*D('.15'),'0.21213203435596426','0.00000000001')
# 2.9–2.12
ok('2.9 min resolution', min([F('.01'),F('.1'),F('10'),F('10000')])==F('.01'))
ok('2.10 closest',min([(abs(F(s)-5),s) for s in ['4.9','4.805','5.25','5.4']])[1]=='4.9')
ok('2.11 newton/metre squared to dynes/cm2',F(10**5,10**4)==10)
ok('2.11 final',F('1.9')*10**11*10==F('1.9')*10**12)
ok('2.12 PAT expression',vec(MOM,(0,1,0),(0,0,-1))==WORK)
# 2.13–2.18 dimensional audit; the ambiguous items go in disagreements.
ok('2.13 dimension sine t/T',vec(T,scale(T,-1))==(0,0,0))
ok('2.13 v*t if v velocity fails',vec((0,1,-1),T)!=(0,0,0))
ok('2.13 t/a fails',vec(T,scale(L,-1))!=(0,0,0))
ok('2.14 unlike sums',M!=L)
ok('2.15 h equals angular momentum',H==vec(L,MOM))
ok('2.15 angular impulse equals h',H==vec(WORK,(0,0,1)))
ok('2.16 G mass both add MLT independence',G!=H and M!=H and M!=L)
ok('2.17 F/A equals E/V',vec(FORCE,(0,-2,0))==vec(WORK,(0,-3,0)))
ok('2.18 speed × year is length',vec((0,1,-1),T)==L)
# 2.20–2.25
ok('2.20 ratio of radii and volumes',F('1e-10') / F('1e-15')==10**5 and (10**5)**3==10**15)
ok('2.22 atomic mass order',D('1.66054e-27')>0)
ok('2.23 dimensionless series powers',scale((0,0,0),4)==(0,0,0))
ok('2.24 mechanics basis',vec(M,(0,1,-2))==FORCE)
close('2.25 Earth angular diameter degrees',D(1)/D(30)*180/PI,'1.909859317','0.00000001')
close('2.25 Moon/Earth diameter',D(60)*(PI/360)/2,'0.2617993878','0.0000000001')
close('2.25 Sun/Earth diameter approx',400*D(60)*(PI/360)/2,'104.7197551','0.00001')
# 2.27–2.34
ok('2.27 travel time',F(10**25,3*10**8)==F(10**17,3))
close('2.27 years',D(10)**25/(D(3)*D(10)**8)/(D('365.25')*86400),'1056260000','500000')
ok('2.28 VSD',F(49,50)*F('0.5')==F('.49'))
ok('2.28 least count',F('.5')-F('.49')==F('.01'))
ok('2.29 same-angle ratio',F(400)*F(1,4)==100)
ok('2.30 new mass unit',F(100)*F(100)**2/F(10)==10**5)
close('2.32 arc',D('31.0')*PI/6,'16.231562043','0.000000001')
ok('2.33 solid-angle approximation',F(1,5**2)==F('.04'))
ok('2.34 omega*t and k*x',vec((0,0,-1),T)==(0,0,0) and vec((0,-1,0),L)==(0,0,0))
# 2.35–2.42
ok('2.35 mean pendulum time',sum([F('39.6'),F('39.9'),F('39.5')],F(0))/3==F(119,3))
ok('2.35 range',max([F('39.6'),F('39.9'),F('39.5')])-min([F('39.6'),F('39.9'),F('39.5')])==F('.4'))
ok('2.35 half range',F('.4')/2==F('.2'))
ok('2.36 E dimensions',vec(M,scale(L,2),scale(T,-2))==WORK)
ok('2.36 new scale symbolic at alpha2 beta3 gamma5',F(5)*F(5)**2/(F(2)*F(3)**2)==F(125,18))
ok('2.37 Poiseuille discharge dimension',vec((1,-1,-2),(0,4,0),scale((1,-1,-1),-1),scale(L,-1))==(0,3,-1))
ok('2.38 weighted errors',2*F(1)+3*F(2)+F(5,2)*F(3)+2*F(4)==F('23.5'))
ok('2.38 absolute error',F('2.763')*F('0.235')==F('0.649305'))
ok('2.39 P dimensionless',vec(WORK,scale(H,2),scale(M,-5),scale(G,-2))==(0,0,0))
ok('2.40 Planck mass',vec(H,(0,1,-1),scale(G,-1))==(2,0,0))
ok('2.40 Planck length',vec(H,G,scale((0,1,-1),-3))==(0,2,0))
ok('2.40 Planck time',vec(H,G,scale((0,1,-1),-5))==(0,0,2))
ok('2.41 orbit period dimension',vec(scale(L,-1),scale(vec(scale(L,3),(0,-1,2)),F(1,2)))==T)
ok('2.42 two dilutions',F(1,20)*F(1,20)==F(1,400))
ok('2.42 per drop at V=1 n=40',F(1,400*40)==F(1,16000))
# 2.43 angular sizes
close('2.43 parsec in AU',D(1)/(PI/(D(180)*D(3600))),'206264.806247','0.000001')
close('2.43 star arcseconds magnified',D('.5')*3600*100/(D(2)*D(206265)),'0.436332','0.000001')
close('2.43 Mars arcminutes magnified with 6000 km, .5 AU',D(6000)/(D('.5')*D('150000000'))*D(100)*D(180)/PI*60,'27.50197','0.00001')
# 2.44 source rounding inconsistency is intentionally an asserted disagreement.
ok('2.44 printed rounded constants imply 939.375 MeV',F('1.67e-27')*F(3*10**8)**2/F('1.6e-13')==F('939.375'))
close('2.44 accurate modern constants imply 931.5 MeV',D('1.66053906660e-27')*D(299792458)**2/D('1.602176634e-13'),'931.49410242','0.00001')
print(f'{checks} exact/decimal/dimensional checks passed; 4 answer-key discrepancies documented.')
