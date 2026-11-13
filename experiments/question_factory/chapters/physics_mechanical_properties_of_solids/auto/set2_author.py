"""Set 2 authoring data; numerical keys come from the unchanged wordless solver."""
import copy
import json
import pathlib
import sys
import sympy as sp

ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / 'experiments/wordless'))
from wsp.cli import check
from wsp.units import factor

CH = pathlib.Path(__file__).resolve().parents[1]
TREE = json.loads((CH / 'pattern_tree.json').read_text())
VAR = {v['code']: v for m in TREE['models'] for l in m['levels'] for v in l['variants']}
ITEMS = {}
EVIDENCE = {}
SUP = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')
UNITS = {'mm^2': 'mm²', 'cm^2': 'cm²', 'cm^3': 'cm³', 'm s^-1': 'm s⁻¹',
         'J m^-3': 'J m⁻³', 'kg m^-3': 'kg m⁻³'}

def fmt(v):
    s = format(float(v), '.3g')
    n = float(s)
    if n and (abs(n) < .001 or abs(n) >= 1e5):
        a, b = format(n, '.2e').split('e')
        return a.rstrip('0').rstrip('.') + ' × 10' + str(int(b)).translate(SUP)
    return format(n, '.12f').rstrip('0').rstrip('.') if '.' in format(n, '.12f') else str(n)

def given(i, value, unit, quote, symbol=None):
    return dict(id=i, symbol=symbol or i, value=str(value), unit=unit, role='given', quote=quote)

def unknown(i, unit, quote=None, symbol=None):
    d = dict(id=i, symbol=symbol or i, unit=unit, role='find' if quote else 'intermediate')
    if quote: d['quote'] = quote
    return d

def fig(tool, **params): return {'fig': tool, 'params': params}

def base(code, question, figure):
    v = VAR[code]
    return dict(variant=code, question=question, nature=v['nature'], difficulty=v['difficulty'],
                chunk_ids=v['chunk_ids'], figure=figure)

def numerical(code, question, quantities, steps, wrongs, approach, teaching, remember, figure=None, title=None):
    """wrongs: expressions in SI working values and explanations of the mistakes."""
    quantities = copy.deepcopy(quantities)
    ask_label = next(q['quote'] for q in quantities if q['role']=='find')
    for q in quantities:
        if q['role']=='find' and q['quote'] not in question:
            # Quote the actual asking clause when the human-readable label is abbreviated.
            start = question.lower().rfind('what')
            assert start >= 0, (code, 'missing asking clause')
            q['quote'] = question[start:]
    p = dict(schema='wsp-1', id=code+'-s2', subject='physics', question=question, unit_mode='si',
             quantities=quantities, steps=steps, figure=None)
    r = check(p)
    if not r.ok: raise ValueError((code, r.report()))
    answer_id = next(q['id'] for q in quantities if q['role']=='find')
    target = next(q for q in quantities if q['id']==answer_id)
    value = r.report()['answers'][answer_id]['value']
    env = {sp.Symbol(k): q['work_value'] for k, q in r.model['Q'].items()}
    conversion = factor(r.model['Q'][answer_id]['work'], target['unit'])
    values = [value]
    for expr, reason in wrongs:
        values.append(float(sp.sympify(expr.replace('^','**'), locals={k: sp.Symbol(k) for k in r.model['Q']}).subs(env))*conversion)
    assert len(values)==4
    for a in range(4):
        for b in range(a):
            if abs(values[a]-values[b]) <= .025*max(abs(values[a]),abs(values[b]),1e-30):
                raise ValueError((code,'options too close', values))
    # Vary draft key positions, without using random state.
    pos = sum(ord(c) for c in code) % 4
    order = list(range(1,4)); order.insert(pos,0)
    unit = target['unit']; display_unit = UNITS.get(unit,unit)
    options = [(fmt(values[i]) + (' '+display_unit if unit else '')) for i in order]
    p['options'] = [dict(label='abcd'[j],value=format(float(format(values[i],'.3g')),'.12g'),unit=unit) for j,i in enumerate(order)]
    p['answer_for_options'] = answer_id
    rr = check(p)
    if not rr.ok: raise ValueError((code,rr.report()))
    result = options[pos]
    pedagogical = [dict(title=t,lines=ls) for t,ls in teaching]
    pedagogical.append(dict(title='Evaluate in consistent units', lines=[f'The required value is {result}.']))
    assert 2 <= len(pedagogical) <= 5
    it = base(code,question,figure)
    it.update(options=options, answer=pos+1, plan=p,
              distractors={str(j+1):wrongs[i-1][1] for j,i in enumerate(order) if i},
              explanation=[line for st in pedagogical for line in st['lines']],
              solution=dict(title=title or VAR[code]['name'], ask='Find '+ask_label.rstrip('?.')+'.',
                            plan=approach, steps=pedagogical, mistake=wrongs[0][1], remember=remember))
    ITEMS[code]=it
    EVIDENCE[code]={'answer': value, 'unit':unit, 'distractor_expressions':[w[0] for w in wrongs], 'option_values':values}

def concept(code, question, options, answer, reasons, approach, teaching, remember, figure=None, title=None):
    it=base(code, question, figure)
    it.update(options=options,answer=answer,plan=None,distractors={str(k):v for k,v in reasons.items()},
              explanation=[x for _,lines in teaching for x in lines],
              solution=dict(title=title or VAR[code]['name'], ask='Choose the correct description.', plan=approach,
                            steps=[dict(title=t,lines=ls) for t,ls in teaching],
                            mistake=next(iter(reasons.values())),remember=remember))
    ITEMS[code]=it

def step(i,e,law): return dict(find=i,equation=e,law=law)

# A: restoring stress, deformation and material response.
numerical('A1.1',
 'In a testing machine, two grips pull the ends of a light metal ribbon in opposite directions with 48 N each. The ribbon remains at rest, and its cross-sectional area is 0.80 mm². What tensile stress acts across a section midway between the grips?',
 [given('F','48','N','48 N'),given('A','0.80','mm^2','0.80 mm²'),unknown('s','Pa','the tensile stress',r'\sigma')],
 [step('s','s=F/A','normal stress')],
 [('0*s','Zero resultant external force does not mean zero internal restoring force.'),
  ('2*F/A','Adding the two grip pulls counts the same transmitted force twice.'),
  ('F/(A*1e6)','Using the numerical area in mm² as though it were in m² misses the squared unit conversion.')],
 'Isolate either half of the ribbon and identify the force transmitted through the cut.',
 [('Cut the ribbon mentally',['The internal force on one half balances the pull of its grip.']),
  ('Divide by the section area',[r'$\sigma=F/A$; use the force from one grip.'])],
 'Stress can be present even when the whole object has zero acceleration.')

concept('A1.2',
 'A moulding pad keeps the imprint of a stamp after the stamp is lifted. A spring in the stamp handle regains its initial shape after release. Which observation identifies plastic deformation?',
 ['The recovery of the handle spring','The retained imprint in the pad','The fact that a force was needed to press the stamp','The downward motion of the stamp before contact'],2,
 {1:'Returning to the original shape identifies elastic recovery.',3:'Both elastic and plastic deformation require a deforming force.',4:'Motion before contact does not describe deformation of either body.'},
 'Look for a change in shape that remains after the force is removed.',
 [('Inspect the unloaded objects',['The pad remains deformed, whereas the handle spring recovers.']),
  ('Identify the response',['The retained imprint in the pad is plastic deformation.'])],
 'A permanent change after unloading identifies plastic deformation.')

concept('A2.1',
 'Match the test to the strain used to describe the stated change.\nP: A pillar of initial height 1.5 m shortens by 0.20 mm under an axial press.\nQ: The lid of a bonded block shifts sideways relative to its fixed base.\nR: A solid bead shrinks under liquid pressure from all directions.\nS: The width of a narrow tensile specimen decreases as it is stretched.\n1: Lateral strain. 2: Volume strain. 3: Shearing strain. 4: Longitudinal strain.',
 ['P-4, Q-3, R-2, S-1','P-4, Q-1, R-2, S-3','P-2, Q-3, R-4, S-1','P-1, Q-3, R-2, S-4'],1,
 {2:'Sideways sliding of opposite faces is shear, whereas narrowing across an axial pull is lateral contraction.',
  3:'Axial shortening uses longitudinal strain; all-round compression is described by volume strain.',
  4:'The pillar change is along the load and the width change is transverse to it.'},
 'Identify whether the measured change is axial, transverse, angular or volumetric.',
 [('Resolve the directions',['Axial shortening is longitudinal strain; relative sideways shift is shear strain.']),
  ('Complete the matching',['All-round shrinkage gives volume strain; transverse narrowing gives lateral strain.','P-4, Q-3, R-2, S-1.'])],
 'The direction and type of deformation determine the strain to use.')

numerical('A2.2',
 'The initial gauge length marked on a polymer filament is 75 cm. During a tensile test the separation of the marks increases by 0.90 mm. What is the longitudinal strain between the marks?',
 [given('L','75','cm','75 cm'),given('x','0.90','mm','0.90 mm'),unknown('e','','the longitudinal strain',r'\epsilon')],
 [step('e','e=x/L','longitudinal strain')],
 [('e/100','Treating the centimetre gauge length as metres while converting the extension correctly makes strain 100 times too small.'),
  ('e*10','Dividing the printed millimetre value by the printed centimetre value without converting them overestimates strain tenfold.'),
  ('e*1000','Expressing strain as extension in millimetres per length in metres leaves a hidden factor of 1000.')],
 'Put the gauge length and extension in the same unit before taking their ratio.',
 [('Use the initial gauge length',[r'$\epsilon=\Delta L/L$.']),('Cancel the units',['Convert both measured lengths to metres before division.'])],
 'Strain is dimensionless, so numerator and denominator must use the same length unit.')

concept('A3.1',
 'A laboratory compares rods of one material at a fixed temperature. Judge the statements.\nI. In a Hookean test, doubling longitudinal strain doubles stress.\nII. Young’s modulus has dimensions [ML⁻¹T⁻²].\nIII. Cutting a uniform rod to half its length halves the material’s Young’s modulus.\nIV. Full recovery after unloading guarantees a straight stress–strain curve over the whole loading range.\nWhich statements are correct?',
 ['I, II and III only','II and IV only','I and II only','I, III and IV only'],3,
 {1:'Length changes stiffness but not the modulus of the same material.',2:'Recovery can be nonlinear; it does not establish Hooke’s law.',4:'The modulus is independent of specimen length, and elastic recovery does not require a straight loading curve.'},
 'Separate the stress–strain law and material modulus from geometry and recovery.',
 [('Check proportionality and dimensions',['I is true by Hooke’s law. II is true because strain is dimensionless and modulus has stress dimensions.']),
  ('Check the proposed generalisations',['III is false: modulus is a material property. IV is false: an elastomer can recover after nonlinear deformation.','I and II only are correct.'])],
 'Elasticity means recovery; Hooke’s law is the additional condition of proportional stress and strain.')

AR=['Both A and R are true and R is the correct explanation of A','Both A and R are true but R is not the correct explanation of A','A is true but R is false','A is false but R is true']
concept('A3.2',
 'A steel fibre and a rubber fibre are each stretched to the same very small longitudinal strain within their linear ranges. Steel has the higher Young’s modulus.\nAssertion (A): The rubber fibre needs the greater tensile stress because it can undergo a larger recoverable stretch.\nReason (R): At a fixed small longitudinal strain, a higher Young’s modulus means a higher tensile stress.',
 AR,4,
 {1:'The reason is true, but the assertion reverses the actual stress comparison.',2:'The assertion is false; the rubber needs less stress for this specified strain.',3:'The assertion is false and the reason is true.'},
 'Use the same specified strain to compare stresses, independently of the maximum stretch each fibre can withstand.',
 [('Compare at the specified strain',[r'$\sigma=Y\epsilon$ gives a larger stress in steel, so A is false.']),
  ('Assess the reason',['R states the correct dependence at fixed strain and is true.','A is false but R is true.'])],
 'A material’s ability to stretch far does not imply a high Young’s modulus.')

# B: direct, comparative and combined longitudinal elasticity.
numerical('B1.1',
 'A copper suspension filament in an instrument has unloaded length 85 cm and metal area 0.25 mm². A steady axial force of 11 N is applied. Take its Young’s modulus as 1.1 × 10¹¹ Pa. Ignore its weight and assume linear elasticity. What extension does the filament acquire?',
 [given('L','85','cm','85 cm'),given('A','0.25','mm^2','0.25 mm²'),given('F','11','N','11 N'),given('Y','1.1e11','Pa','1.1 × 10¹¹ Pa'),unknown('x','mm','the extension')],
 [step('x','x=F*L/(A*Y)','Young modulus')],
 [('x/1000','Converting mm² with the length factor 10⁻³ rather than the area factor 10⁻⁶ makes the section area 1000 times too large.'),
  ('x*100','Using 85 as a length in metres instead of converting centimetres overestimates extension by 100.'),
  ('x*1e-6','Using the numerical area in mm² as an SI area grossly overestimates stiffness.')],
 'Relate tensile stress to strain using the unloaded length.',
 [('Write the longitudinal law',[r'$F/A=Yx/L$.']),('Isolate the extension',[r'$x=FL/(AY)$, with all inputs in SI units.'])],
 'The original length belongs in the numerator of the extension formula.')

numerical('B1.2',
 'A fine alloy suspension wire is tested in two separate trials, not with simultaneous loads. Its natural length is 1.25 m and cross-sectional area is 0.30 mm². Trial 1 gives total length l₁ = 1.2504 m with W₁ = 9.0 N; trial 2 gives l₂ = 1.2510 m with W₂ = 22.5 N. Both loads are within the linear range. What Young’s modulus follows from the change between the two trials?',
 [given('L','1.25','m','1.25 m'),given('A','0.30','mm^2','0.30 mm²'),given('l1','1.2504','m','1.2504 m',r'\ell_1'),given('l2','1.2510','m','1.2510 m',r'\ell_2'),given('F1','9.0','N','9.0 N','W_1'),given('F2','22.5','N','22.5 N','W_2'),unknown('Y','Pa','the Young’s modulus')],
 [step('Y','F2-F1=Y*A*(l2-l1)/L','incremental Hooke law')],
 [('F1*L/(A*(l2-l1))','Using the smaller load rather than the increase in load with the measured length change gives too small a modulus.'),
  ('(F2-F1)*L/(A*(l2-L))','The length difference between trials must accompany the load difference; the larger trial’s total extension is a different change.'),
  ('(F2-F1)*L/(A*(l1+l2-2*L))','Adding the two extensions incorrectly replaces their difference in the incremental test.')],
 'Subtract the two load–length equations so the natural-length offset cancels.',
 [('Take corresponding differences',[r'$\Delta W=W_2-W_1$, $\Delta\ell=\ell_2-\ell_1$.']),
  ('Infer the material modulus',[r'$Y=\dfrac{(W_2-W_1)L}{A(\ell_2-\ell_1)}$.'])],
 'Use matching load and length differences from separate trials.',
 fig('wire_load_tests',tests=[dict(F=9,length=1.2504),dict(F=22.5,length=1.2510)],name='Alloy wire',values=False))

numerical('B1.3',
 'In a wire experiment, a travelling microscope reads 1.120 mm before an extra load and 1.920 mm afterwards. Each reading has maximum absolute uncertainty 0.0040 mm. The maximum fractional uncertainties of the load increment, unloaded wire length and wire diameter are respectively 0.015, 0.0030 and 0.0040. What is the maximum fractional uncertainty in the inferred Young’s modulus, using first-order worst-case propagation?',
 [given('r1','1.120','mm','1.120 mm','r_1'),given('r2','1.920','mm','1.920 mm','r_2'),given('dr','0.0040','mm','0.0040 mm',r'\delta r'),given('aF','0.015','','0.015',r'\delta F/F'),given('aL','0.0030','','0.0030',r'\delta L/L'),given('ad','0.0040','','0.0040',r'\delta d/d'),unknown('ax','',symbol=r'\delta x/x'),unknown('aY','','the maximum fractional uncertainty in Young’s modulus',r'\delta Y/Y')],
 [step('ax','ax=2*dr/(r2-r1)','uncertainty in a difference'),step('aY','aY=aF+aL+2*ad+ax','worst-case fractional uncertainty')],
 [('aF+aL+2*ad+2*dr/(r2+r1)','Gauge offsets do not add to form the extension; use the difference of readings in its fractional error.'),
  ('aF+aL+2*ad','Ignoring the two microscope uncertainties leaves out the extension error.'),
  ('aF+aL+ad/2+ax','A squared diameter doubles its fractional contribution; it does not halve it.')],
 'Find the uncertainty of the difference of microscope readings, then add the fractional contributions in the modulus formula.',
 [('Propagate the measured difference',[r'$x=r_2-r_1$, $\delta x=2\delta r$, so $\delta x/x=2\delta r/(r_2-r_1)$.']),
  ('Propagate the modulus',[r'$Y=4FL/(\pi d^2x)$ gives $\delta Y/Y=\delta F/F+\delta L/L+2\delta d/d+\delta x/x$.'])],
 'Offsets cancel in a difference, but independent worst-case absolute errors add.')

numerical('B2.1',
 'Two replacement filaments are made of the same alloy. Filament B has 0.80 times the original length and 1.5 times the diameter of filament A, and carries 3.0 times its axial force. Both remain linearly elastic. What is the extension of B divided by that of A?',
 [given('lr','0.80','','0.80',r'L_B/L_A'),given('dr','1.5','','1.5',r'd_B/d_A'),given('fr','3.0','','3.0',r'F_B/F_A'),unknown('q','','the extension ratio',r'x_B/x_A')],
 [step('q','q=fr*lr/dr^2','extension scaling')],
 [('fr/(lr*dr^2)','The extension is proportional to unloaded length, not inversely proportional to it.'),
  ('fr*lr*dr^2','Increasing diameter reduces extension, so the area factor belongs in the denominator.'),
  ('lr/dr^2','The force also changes; omitting its factor underestimates the extension ratio.')],
 'Take the ratio of FL/(YA) and use area proportional to diameter squared.',
 [('Eliminate the common modulus',[r'$x_B/x_A=(F_B/F_A)(L_B/L_A)(A_A/A_B)$.']),
  ('Use diameters correctly',[r'$A_B/A_A=(d_B/d_A)^2$, hence $x_B/x_A=f\ell/r^2$.'])],
 'Area ratios require the square of the diameter ratio.')

numerical('B2.2',
 'Equal volumes of one metal are drawn into uniform wires U and V. Before loading, V is 1.5 times as long as U. Each is then given the same small absolute extension in the linear range. What is the tensile force in V divided by that in U?',
 [given('lr','1.5','','1.5',r'L_V/L_U'),unknown('q','','the force ratio',r'F_V/F_U')],
 [step('q','q=1/lr^2','equal-volume wire scaling')],
 [('1/lr','This includes the longer length but ignores the reduction in area at fixed volume.'),
  ('lr','The longer equal-volume wire is less stiff, not more stiff.'),
  ('1/lr^3','Area is inversely proportional to length at fixed volume; adding another inverse length factor overcorrects.')],
 'Use volume conservation to replace area, then compare the forces required for equal extensions.',
 [('Conserve the metal volume',[r'$A_U L_U=A_V L_V$, so $A_V/A_U=L_U/L_V$.']),
  ('Compare the stiffnesses',[r'$F=YAx/L$; equal $Y$ and $x$ give $F_V/F_U=(L_U/L_V)^2$.'])],
 'For equal material volumes, axial stiffness varies as the inverse square of length.')

numerical('B2.3',
 'A calibration jig pulls two different metal wires M and N with equal forces and records equal extensions. Their unloaded lengths are 60 cm and 100 cm respectively, while their diameters are 0.80 mm and 1.20 mm respectively. Assume small linear elastic strains. What is Y_M/Y_N?',
 [given('L1','60','cm','60 cm','L_M'),given('L2','100','cm','100 cm','L_N'),given('d1','0.80','mm','0.80 mm','d_M'),given('d2','1.20','mm','1.20 mm','d_N'),unknown('q','','the modulus ratio Y_M/Y_N',r'Y_M/Y_N')],
 [step('q','q=L1*d2^2/(L2*d1^2)','equal-extension comparison')],
 [('L1*d2/(L2*d1)','The section area depends on diameter squared, not diameter.'),
  ('L1*d1^2/(L2*d2^2)','The diameter ratio has been placed the wrong way round after equating extensions.'),
  ('L2*d2^2/(L1*d1^2)','Inverting the length ratio conflicts with Y being proportional to L at fixed force, area and extension.')],
 'Equate the two extensions and cancel the common force.',
 [('Equate elongations',[r'$FL_M/(A_M Y_M)=FL_N/(A_N Y_N)$.']),
  ('Rearrange the material ratio',[r'$Y_M/Y_N=L_M d_N^2/(L_N d_M^2)$.'])],
 'Equal extension under equal force does not imply equal modulus when geometry differs.')

numerical('B3.1',
 'An instrument hangs from two light wires joined end to end. The upper brass wire has length 0.60 m and diameter 0.80 mm; the lower aluminium wire has length 1.20 m and diameter 1.00 mm. A downward force of 18 N acts at the bottom, and the top end is fixed. Use Young’s moduli 9.0 × 10¹⁰ Pa for brass and 7.0 × 10¹⁰ Pa for aluminium. Both wires remain linearly elastic. What is their total extension?',
 [given('L1','0.60','m','0.60 m','L_b'),given('L2','1.20','m','1.20 m','L_a'),given('d1','0.80','mm','0.80 mm','d_b'),given('d2','1.00','mm','1.00 mm','d_a'),given('Y1','9.0e10','Pa','9.0 × 10¹⁰ Pa','Y_b'),given('Y2','7.0e10','Pa','7.0 × 10¹⁰ Pa','Y_a'),given('F','18','N','18 N'),unknown('x','mm','the total extension')],
 [step('x','x=4*F/pi*(L1/(d1^2*Y1)+L2/(d2^2*Y2))','series-wire extension')],
 [('4*F*L2/(pi*d2^2*Y2)','Counting only the lower aluminium wire ignores the extension of the brass suspension.'),
  ('2*F/pi*(L1/(d1^2*Y1)+L2/(d2^2*Y2))','The full force passes through both series wires; it is not shared equally between them.'),
  ('F/pi*(L1/(d1^2*Y1)+L2/(d2^2*Y2))','Using each diameter as its radius makes both cross-sectional areas four times too large.')],
 'Use the same transmitted force in both wires and add their separate extensions.',
 [('Find the loading',['A cut through either light wire transmits the same 18 N bottom force.']),
  ('Add the series extensions',[r'$x=\dfrac{4F}{\pi}\left(\dfrac{L_b}{d_b^2Y_b}+\dfrac{L_a}{d_a^2Y_a}\right)$.'])],
 'Series elements share force, while their extensions add.',
 fig('hanging_wires',wires=[dict(L=.6,d_mm=.8,Y=90,name='Brass'),dict(L=1.2,d_mm=1,Y=70,name='Aluminium')],F=18))

numerical('B3.2',
 'A two-stage vertical hanger has its upper end fixed. Its upper light steel wire has length 1.10 m and area 0.50 mm²; its lower light steel wire has length 0.70 m and area 0.80 mm². A 1.5 kg tray is attached at their junction, and a 2.5 kg object hangs from the lower end. Take Y = 2.0 × 10¹¹ Pa and g = 10 m s⁻². In the linear range, what is the total downward displacement of the bottom end?',
 [given('L1','1.10','m','1.10 m','L_u'),given('A1','0.50','mm^2','0.50 mm²','A_u'),given('L2','0.70','m','0.70 m','L_l'),given('A2','0.80','mm^2','0.80 mm²','A_l'),given('m1','1.5','kg','1.5 kg','m_j'),given('m2','2.5','kg','2.5 kg','m_b'),given('Y','2.0e11','Pa','2.0 × 10¹¹ Pa'),given('g','10','m s^-2','g = 10 m s⁻²'),unknown('Tu','N',symbol='T_u'),unknown('Tl','N',symbol='T_l'),unknown('x','mm','the bottom-end displacement')],
 [step('Tu','Tu=(m1+m2)*g','equilibrium of upper wire'),step('Tl','Tl=m2*g','equilibrium of lower wire'),step('x','x=Tu*L1/(A1*Y)+Tl*L2/(A2*Y)','series extension')],
 [('m1*g*L1/(A1*Y)+m2*g*L2/(A2*Y)','The upper wire supports the bottom object as well as the tray; using only the tray weight misses part of its load.'),
  ('Tl*L1/(A1*Y)+Tu*L2/(A2*Y)','The upper and lower tensions have been interchanged.'),
  ('Tl*L2/(A2*Y)','The extension of the lower wire alone omits the downward motion of its junction with the upper wire.')],
 'Find each tension from the masses below it, then sum the two elastic length changes.',
 [('Identify supported masses',[r'$T_u=(m_j+m_b)g$ and $T_l=m_b g$.']),
  ('Combine the deformations',[r'$x=T_u L_u/(A_uY)+T_l L_l/(A_lY)$.'])],
 'The tension in each hanging segment depends on everything below that segment.',
 fig('hanging_wires',wires=[dict(L=1.1,d_mm=(4*.5/float(sp.pi))**.5,Y=200,name='Upper',m=1.5),dict(L=.7,d_mm=(4*.8/float(sp.pi))**.5,Y=200,name='Lower',m=2.5)],g=10,values=False))

numerical('B3.3',
 'A level equipment rail is hung symmetrically by three vertical wires with the same unloaded length. The two outer wires are aluminium with Y_a = 7.0 × 10¹⁰ Pa, and the central wire is brass with Y_b = 9.0 × 10¹⁰ Pa. A load is applied at the rail’s centre. The wire diameters are to be chosen so that each carries the same tension while the rigid rail stays horizontal. What must d_a/d_b be? Assume small elastic extensions and negligible wire weights.',
 [given('Ya','7.0e10','Pa','7.0 × 10¹⁰ Pa','Y_a'),given('Yb','9.0e10','Pa','9.0 × 10¹⁰ Pa','Y_b'),unknown('q','','the diameter ratio d_a/d_b',r'd_a/d_b')],
 [step('q','q^2=Yb/Ya','equal-extension compatibility')],
 [('1','Equal diameters would give unequal stiffnesses because the material moduli differ.'),
  ('2*sqrt(Yb/Ya)','There are two outer wires, but equality is required for each individual tension; their areas must not be combined.'),
  ('Yb/Ya','This is the area ratio; the diameter ratio is its square root.')],
 'A horizontal rigid rail imposes equal extensions, and equal tensions then require equal AY for each wire.',
 [('Apply compatibility',[r'$x=TL/(AY)$; equal $x$, $T$ and $L$ require $A_aY_a=A_bY_b$.']),
  ('Convert area to diameter',[r'$(d_a/d_b)^2=Y_b/Y_a$.'])],
 'For equal length and extension, equal tensions require equal axial stiffness.')

numerical('B4.1',
 'A straight brass spacer is installed without stress between two immovable abutments. It has area 0.75 cm², Young’s modulus 9.0 × 10¹⁰ Pa and linear expansion coefficient 1.9 × 10⁻⁵ K⁻¹. Its temperature is raised by 40 K. A guide prevents buckling while permitting axial stress, and linear elasticity holds. What compressive force develops in the spacer?',
 [given('A','0.75','cm^2','0.75 cm²'),given('Y','9.0e10','Pa','9.0 × 10¹⁰ Pa'),given('alpha','1.9e-5','K^-1','1.9 × 10⁻⁵ K⁻¹',r'\alpha'),given('dT','40','K','40 K',r'\Delta T'),unknown('F','N','the compressive force')],
 [step('F','F=Y*A*alpha*dT','prevented thermal expansion')],
 [('0*F','Fixed ends prevent the length change by developing stress; they do not eliminate the tendency to expand.'),
  ('3*Y*A*alpha*dT','The supplied coefficient is linear; tripling it uses the volume expansion coefficient in an axial constraint.'),
  ('Y*A*alpha*dT/40','Using only the coefficient for one kelvin ignores the full stated temperature rise.')],
 'Balance the free thermal strain by an equal compressive elastic strain.',
 [('Impose the fixed-length condition',[r'$\alpha\Delta T-F/(AY)=0$.']),('Find the reaction magnitude',[r'$F=AY\alpha\Delta T$.'])],
 'Prevented linear thermal expansion gives compressive stress YαΔT.',
 fig('rods_between_plates',arrangement='series',rods=[dict(name='Brass',Y=90,A_cm2=.75,L=1,alpha=1.9e-5)],dT=40,values=False))

numerical('B4.2',
 'A precision brace consists of rods R and S joined end to end between fixed walls, initially fitting without stress. R has length 0.40 m, area 1.0 cm², Young’s modulus 2.0 × 10¹¹ Pa and linear expansion coefficient 1.2 × 10⁻⁵ K⁻¹. S has length 0.80 m, area 2.0 cm², Young’s modulus 7.0 × 10¹⁰ Pa and coefficient 2.4 × 10⁻⁵ K⁻¹. Both are warmed by 25 K. The joint may move, the walls do not, buckling is suppressed and elasticity is linear. What is the common compressive force?',
 [given('L1','0.40','m','0.40 m','L_R'),given('A1','1.0','cm^2','1.0 cm²','A_R'),given('Y1','2.0e11','Pa','2.0 × 10¹¹ Pa','Y_R'),given('a1','1.2e-5','K^-1','1.2 × 10⁻⁵ K⁻¹',r'\alpha_R'),given('L2','0.80','m','0.80 m','L_S'),given('A2','2.0','cm^2','2.0 cm²','A_S'),given('Y2','7.0e10','Pa','7.0 × 10¹⁰ Pa','Y_S'),given('a2','2.4e-5','K^-1','2.4 × 10⁻⁵ K⁻¹',r'\alpha_S'),given('dT','25','K','25 K',r'\Delta T'),unknown('F','N','the common compressive force')],
 [step('F','F*(L1/(A1*Y1)+L2/(A2*Y2))=dT*(a1*L1+a2*L2)','thermal compatibility')],
 [('dT*(a1*L1+a2*L2)/(L1/(A1*Y1))','Both rods shorten elastically; omitting the compliance of S makes the predicted force too large.'),
  ('dT*(a1*L1+a2*L2)/(L2/(A2*Y2))','Ignoring the elastic shortening of R underestimates total compliance.'),
  ('dT*(a1*L1)/(L1/(A1*Y1)+L2/(A2*Y2))','The free thermal expansion of S also has to be cancelled; leaving it out underestimates the force.')],
 'Equate the sum of free thermal expansions to the sum of elastic shortenings under the same force.',
 [('Use series equilibrium',['The movable joint transmits a common force; the individual length changes need not vanish.']),
  ('Impose zero net length change',[r'$F\left(\dfrac{L_R}{A_RY_R}+\dfrac{L_S}{A_SY_S}\right)=\Delta T(\alpha_R L_R+\alpha_S L_S)$.'])],
 'Fixed walls constrain total length, while a free internal joint can move.',
 fig('rods_between_plates',arrangement='series',rods=[dict(name='R',Y=200,A_cm2=1,L=.4,alpha=1.2e-5),dict(name='S',Y=70,A_cm2=2,L=.8,alpha=2.4e-5)],dT=25))

numerical('B5.1',
 'A 0.12 kg test mass whirls on a light metal wire in a vertical plane. At the bottom of its path its speed is 8.0 m s⁻¹. The wire’s unloaded length is 1.25 m, its area is 0.15 mm² and its Young’s modulus is 1.1 × 10¹¹ Pa. Take g = 10 m s⁻² and use the unloaded length as the circular radius to first order in the small elastic strain. What is the wire’s extension at that instant?',
 [given('m','0.12','kg','0.12 kg'),given('v','8.0','m s^-1','8.0 m s⁻¹'),given('L','1.25','m','1.25 m'),given('A','0.15','mm^2','0.15 mm²'),given('Y','1.1e11','Pa','1.1 × 10¹¹ Pa'),given('g','10','m s^-2','g = 10 m s⁻²'),unknown('T','N'),unknown('x','mm','the wire’s extension')],
 [step('T','T-m*g=m*v^2/L','radial Newton second law'),step('x','x=T*L/(A*Y)','Young modulus')],
 [('(m*v^2/L-m*g)*L/(A*Y)','At the bottom, tension must exceed the weight by the required inward force; subtracting weight gives the top-point relation.'),
  ('2*T*L/(A*Y)','The tension is the force across one section; counting the support reaction again doubles the extension.'),
  ('m*g*L/(A*Y)','Using static weight alone omits the radial acceleration of the moving mass.')],
 'Find the bottom tension from radial dynamics before applying the elastic law.',
 [('Resolve forces toward the centre',[r'$T-mg=mv^2/L$, so $T=mg+mv^2/L$.']),
  ('Use this tension in the wire law',[r'$x=TL/(AY)$.'])],
 'The centripetal force is the net radial force, not an extra force added to the diagram.',
 fig('vertical_circle',L=1.25,v0=8,m=.12,g=10,hints=False,values=True))

numerical('B5.2',
 'A uniform steel sensing wire hangs vertically from a fixed support. It is 12 m long before loading, has area 0.40 mm², density 7.8 × 10³ kg m⁻³ and Young’s modulus 2.0 × 10¹¹ Pa. A 0.030 kg probe is attached at the bottom. Include the wire’s weight and use g = 10 m s⁻². Neglect lateral strain and work to first order in elastic strain. What is the total extension?',
 [given('L','12','m','12 m'),given('A','0.40','mm^2','0.40 mm²'),given('rho','7.8e3','kg m^-3','7.8 × 10³ kg m⁻³',r'\rho'),given('Y','2.0e11','Pa','2.0 × 10¹¹ Pa'),given('M','0.030','kg','0.030 kg'),given('g','10','m s^-2','g = 10 m s⁻²'),unknown('x','mm','the total extension')],
 [step('x','x=M*g*L/(A*Y)+rho*g*L^2/(2*Y)','integrated longitudinal strain')],
 [('(M+rho*A*L)*g*L/(2*A*Y)','Only the wire self-weight is averaged over height; halving the bottom probe’s constant tension contribution is incorrect.'),
  ('rho*g*L^2/(2*Y)','This includes wire self-weight but omits the probe’s tension contribution.'),
  ('M*g*L/(A*Y)+rho*g*L^2/(3*Y)','The wire tension varies linearly with height, so its mean is one-half of its maximum self-weight contribution, not one-third.')],
 'Integrate the strain from a tension that grows with the weight of wire below the section.',
 [('Write the varying tension',[r'At height $z$ above the bottom, $T(z)=Mg+\rho A gz$.']),
  ('Integrate along the natural length',[r'$x=\int_0^L T(z)/(AY)\,dz=MgL/(AY)+\rho gL^2/(2Y)$.'])],
 'A bottom load contributes constant tension; the wire’s own weight contributes a linear tension profile.')

# C: reading curves and failure mechanisms.
numerical('C1.1',
 'A tensile test on an alloy gives the calibrated straight stress–strain line shown. Two points on it are (strain 4.0 × 10⁻⁴, stress 32 MPa) and (strain 1.0 × 10⁻³, stress 80 MPa). What is the Young’s modulus of the alloy?',
 [given('e1','4.0e-4','','4.0 × 10⁻⁴',r'\epsilon_1'),given('e2','1.0e-3','','1.0 × 10⁻³',r'\epsilon_2'),given('s1','32','MPa','32 MPa',r'\sigma_1'),given('s2','80','MPa','80 MPa',r'\sigma_2'),unknown('Y','Pa','the Young’s modulus')],
 [step('Y','Y=(s2-s1)/(e2-e1)','slope of stress-strain line')],
 [('(s2-s1)/(e2+e1)','The slope uses the difference of strains, not their sum.'),
  ('(s2-s1)/e2','Pairing the stress increment with the final strain uses inconsistent endpoints.'),
  ('Y/1e6','The stress values are in MPa; reading them as Pa misses a factor of one million.')],
 'Take the slope using two points and include the calibration factors on both axes.',
 [('Read consistent increments',[r'$\Delta\sigma=\sigma_2-\sigma_1$ and $\Delta\epsilon=\epsilon_2-\epsilon_1$.']),
  ('Find the straight-line slope',[r'$Y=\Delta\sigma/\Delta\epsilon$; convert MPa to Pa.'])],
 'Young’s modulus is the physical slope after axis calibration.',
 fig('stress_strain',curve='points',points=[[0,0],[10,80]],straight=1,x=dict(label='ε (10⁻⁴)',max=12,ticks=4,scale=1e-4),y=dict(label='σ (MPa)',max=100,ticks=20,scale=1e6),grid=True))

concept('C1.2',
 'A laboratory obtains the two engineering tensile stress–strain curves K and M on common axes. Each curve stops at fracture. A designer needs both a large initial Young’s modulus and a large ultimate tensile stress. Which comparison follows from these tests?',
 ['K has the larger modulus, but M has the larger ultimate stress','M has the larger modulus, but K has the larger ultimate stress','M has both the larger modulus and the larger ultimate stress','K has both the larger modulus and the larger ultimate stress'],4,
 {1:'Ultimate stress is the curve’s peak height, not the strain reached at fracture.',
  2:'M has the smaller initial stress-to-strain slope.',
  3:'M extends farther before fracture but has both a smaller initial slope and a lower peak stress.'},
 'Compare initial slopes for stiffness and peak ordinates for tensile strength.',
 [('Read the initial slopes',['K rises more steeply from the origin, so K has the larger Young’s modulus.']),
  ('Read the peak heights',['K also reaches the higher maximum stress; M’s greater fracture strain does not reverse that comparison.','K has both the larger modulus and the larger ultimate stress.'])],
 'Initial slope, peak stress and fracture strain measure different properties.',
 fig('stress_strain',curve='points',points=[[0,0],[1,4.5],[2,6.5],[3,8],[4,6.7]],straight=1,name='K',also=dict(points=[[0,0],[3,2.5],[5,5],[6,6],[7,5]],straight=1,name='M'),x=dict(label='Strain',max=8),y=dict(label='Stress',max=9)))

concept('C2.1',
 'A quality-control report must distinguish loss of proportional response from loss of complete recovery, and greatest stress from final separation. For the metal specimen whose lettered tensile curve is shown, which report is correct?',
 ['Proportionality and complete recovery both end at A; D is greatest stress and E is separation',
  'Proportionality ends at A and complete recovery ends at B; D is greatest stress and E is separation',
  'Proportionality ends at A and complete recovery ends at B; E is greatest stress and D is separation',
  'Proportionality ends at B and complete recovery ends at C; D is greatest stress and E is separation'],2,
 {1:'Between A and B the response is nonlinear but still recoverable; A and B mark different limits.',
  3:'D is the maximum-stress point, while E is the endpoint where the specimen fractures.',
  4:'A is the proportional limit and B is the elastic limit; C already lies in the plastic region.'},
 'Read the proportional and elastic limits separately, then compare the peak with the end of the curve.',
 [('Distinguish the two limits',['OA is proportional; AB is nonlinear but recoverable. A is the proportional limit and B is the elastic limit.']),
  ('Distinguish strength from fracture',['D is the peak engineering stress and E is fracture.','Proportionality ends at A and complete recovery ends at B; D is greatest stress and E is separation.'])],
 'Proportional limit, elastic limit, maximum stress and fracture are distinct landmarks.',
 fig('stress_strain',curve='metal',labels=False,regions=False))

numerical('C2.2',
 'A 65 cm long alloy flexure is used as an axial tension element. Its specified elastic-limit stress is 1.8 × 10⁸ Pa and Young’s modulus is 9.0 × 10¹⁰ Pa. The stress–strain relation may be treated as linear all the way to that limit. What is the largest recoverable increase in its length?',
 [given('L','65','cm','65 cm'),given('s','1.8e8','Pa','1.8 × 10⁸ Pa',r'\sigma_e'),given('Y','9.0e10','Pa','9.0 × 10¹⁰ Pa'),unknown('x','mm','the largest recoverable increase in length')],
 [step('x','x=s*L/Y','elastic-limit extension')],
 [('x*100','Using the centimetre length directly as metres makes the predicted extension 100 times too large.'),
  ('x/1000','This value is the extension expressed in metres but has been labelled as millimetres.'),
  ('x*10','A one-power-of-ten error in the stress-to-modulus ratio makes the limit extension ten times too large.')],
 'Convert the maximum elastic stress into a strain and multiply by the original length.',
 [('Find the recoverable strain bound',[r'$\epsilon_{\max}=\sigma_e/Y$.']),
  ('Convert strain to extension',[r'$x_{\max}=L\epsilon_{\max}=L\sigma_e/Y$.'])],
 'A limiting stress becomes a limiting extension only after using modulus and length.')

concept('C3.1',
 'A workshop must draw a metal blank into a thin wire. In trial tension tests, blank X has almost no plastic elongation before snapping, whereas blank Z can be permanently elongated over a wide range before it breaks. Which conclusion is supported?',
 ['X is preferable because brittleness makes wire drawing easier','Z is preferable because it shows ductility','Z is preferable because the test proves its Young’s modulus is larger','X is preferable because little plastic strain proves a higher ultimate strength'],2,
 {1:'Brittleness gives little permanent extension before failure and does not favour wire drawing.',
  3:'The observations concern deformation before failure, not the initial stress–strain slope.',
  4:'Little plastic deformation identifies brittleness; it does not establish the maximum tensile stress.'},
 'Use the amount of permanent elongation before fracture to assess suitability for drawing.',
 [('Interpret the tensile tests',['X is brittle in this test; Z permits substantial plastic elongation.']),
  ('Relate the property to the task',['Wire drawing requires permanent extension without immediate fracture.','Z is preferable because it shows ductility.'])],
 'Ductility describes substantial plastic deformation before fracture.')

concept('C3.2',
 'A rubber seal is loaded and unloaded slowly at fixed temperature. Its tensile stress–strain plot curves throughout the measured range, yet it returns fully to its initial dimensions. Judge the statements.\nI. A single constant Young’s modulus describes the entire measured loading curve.\nII. The observed recovery is consistent with elastic deformation.\nIII. Failure of stress to be proportional to strain rules out calling the seal an elastomer.\nIV. Recovery and Hooke’s law are separate tests of behaviour.\nWhich statements are correct?',
 ['I and II only','II and III only','II and IV only','I, III and IV only'],3,
 {1:'A curved stress–strain plot cannot be represented throughout by one constant stress-to-strain ratio.',
  2:'Elastomers can recover after large nonlinear deformations.',
  4:'I and III incorrectly require a linear law for recoverable elastomer deformation.'},
 'Test recovery from the unloading observation and proportionality from the loading graph.',
 [('Assess the graph',['The curved loading plot makes I false; nonlinear response is compatible with an elastomer, so III is false.']),
  ('Assess the recovery',['Full recovery makes II true; IV correctly distinguishes recovery from proportionality.','II and IV only are correct.'])],
 'Nonlinear elastic response is characteristic of many elastomers.')

concept('C4.1',
 'Four sensor wires A, B, C and D are cut to the same unloaded length from the same metal. Their measured axial force–extension lines are plotted with identical scales. If all tests stay in the linear elastic range, which sensor wire has the smallest diameter?',
 ['Wire A','Wire B','Wire C','Wire D'],2,
 {1:'The steepest force–extension line corresponds to the greatest area for fixed material and length.',
  3:'C has a larger force-to-extension slope than B, so its section area is larger.',
  4:'The line ending farthest to the right need not have the smallest slope when final forces differ.'},
 'Compare F/x for each line, rather than comparing the endpoints’ extensions alone.',
 [('Relate slope to geometry',[r'$F/x=YA/L$; the common $Y$ and $L$ make slope proportional to area.']),
  ('Select the thinnest wire',['B has the smallest slope, hence the smallest area and diameter.','Wire B has the smallest diameter.'])],
 'For equal material and length, the least steep F–x line represents the thinnest wire.',
 fig('graph',x=dict(label='Extension x',min=0,max=6),y=dict(label='Force F',min=0,max=12),items=[
     dict(type='line',id='a',from_=[0,0],to=[1.5,10],label='A',color='ink'),
     dict(type='line',id='b',from_=[0,0],to=[4,2],label='B',color='a'),
     dict(type='line',id='c',from_=[0,0],to=[3,6],label='C',color='amber'),
     dict(type='line',id='d',from_=[0,0],to=[5.5,9],label='D',color='v')]))
# Python reserves "from"; the graph contract requires that exact key.
for it in ITEMS['C4.1']['figure']['params']['items']:
    it['from'] = it.pop('from_')

# D: shear, hydraulic and transverse response.
numerical('D1.1',
 'A lead mounting slab is bonded to a rigid floor. Its vertical height and horizontal width are both 25 cm, and its thickness perpendicular to the width is 4.0 cm. A 6.0 kN force is spread uniformly over its top face and acts horizontally parallel to the width. Take the shear modulus as 5.6 GPa. In the small elastic shear range, what is the horizontal displacement of the top relative to the base?',
 [given('L','25','cm','25 cm'),given('t','4.0','cm','4.0 cm'),given('F','6.0','kN','6.0 kN'),given('G','5.6','GPa','5.6 GPa'),unknown('x','mm','the horizontal displacement of the top')],
 [step('x','x=F*L/(L*t*G)','shear modulus')],
 [('F*L/(L^2*G)','The loaded top area is width times thickness, not the square vertical side face.'),
  ('F*L/(2*L*t*G)','The force acts on the top face; adding the fixed base area incorrectly doubles the area used to calculate stress.'),
  ('F*L/(t^2*G)','The top is not a square of side equal to the thickness; this underestimates its area.')],
 'Identify the area receiving the tangential force and the vertical separation of the moving faces.',
 [('Choose the shear geometry',[r'$A=L t$ is the top-face area; the displacement strain is $x/L$.']),
  ('Use the modulus',[r'$G=(F/A)/(x/L)$ gives $x=FL/(AG)$.'])],
 'Shear area is the loaded face; strain uses the separation between sliding faces.',
 fig('shear_slab',F=6000,side=.25,thickness=.04,G=5.6))

concept('D1.2',
 'An instructor uses a steel wire, a rubber cord, a close-coiled spring and a liquid in a demonstration. Assess the claims.\nI. Easier stretching makes rubber’s Young’s modulus greater than steel’s.\nII. An ideal liquid at rest cannot maintain a tangential restoring stress.\nIII. An axial pull on a close-coiled spring mainly shears the material of its wire.\nIV. A liquid’s finite bulk modulus implies a finite static shear modulus.\nWhich claims are correct?',
 ['I and III only','II and IV only','I, II and III only','II and III only'],4,
 {1:'Easy extension corresponds to a smaller Young’s modulus, and the liquid statement II is true.',
  2:'A finite resistance to volume change does not imply static resistance to shear.',
  3:'I reverses the steel–rubber modulus comparison.'},
 'Distinguish bulk response, wire material deformation and the stiffness of an assembly.',
 [('Check the materials',['Steel has the larger Young’s modulus; an ideal static liquid has zero shear modulus but can have finite bulk modulus.']),
  ('Check the spring mechanism',['The spring’s overall extension mainly involves shear of its coiled wire.','II and III only are correct.'])],
 'The deformation of an assembly need not match the local deformation of its material.')

numerical('D2.1',
 'An aluminium calibration block of volume 1.5 L is placed in a pressure vessel. Its bulk modulus is 7.0 × 10¹⁰ Pa. The liquid pressure surrounding every face rises by 28 MPa at constant temperature. What volume is lost by the block, assuming small elastic compression?',
 [given('V','1.5','L','1.5 L'),given('B','7.0e10','Pa','7.0 × 10¹⁰ Pa'),given('p','28','MPa','28 MPa',r'\Delta p'),unknown('v','cm^3','the volume lost')],
 [step('v','v=V*p/B','bulk compression')],
 [('v/3','The bulk law gives fractional volume change directly; dividing by three unnecessarily converts it to a linear strain.'),
  ('3*v','Multiplying a volumetric compression by three counts the directional changes twice.'),
  ('v/1e6','Treating the printed pressure in MPa as Pa underestimates compression by one million.')],
 'Use the surrounding pressure increment with the bulk modulus to obtain fractional volume loss.',
 [('Use the appropriate modulus',[r'$|\Delta V|/V=\Delta p/B$.']),
  ('Scale by the initial volume',[r'$|\Delta V|=V\Delta p/B$, then express the result in cm³.'])],
 'Bulk modulus links all-round pressure to fractional volume change.')

numerical('D2.2',
 'A sealed hydraulic oil charge starts at density 8.8 × 10² kg m⁻³. A pressure increment of 48 MPa is then applied uniformly. Take its bulk modulus as 1.6 GPa over this interval and use the model ΔV/V_initial = −Δp/B. No oil enters or escapes. What final density does this model predict?',
 [given('rho','8.8e2','kg m^-3','8.8 × 10² kg m⁻³',r'\rho_0'),given('p','48','MPa','48 MPa',r'\Delta p'),given('B','1.6','GPa','1.6 GPa'),unknown('f','',symbol='f'),unknown('r','kg m^-3','the final density',r'\rho_f')],
 [step('f','f=p/B','fractional volume loss'),step('r','r*(1-f)=rho','mass conservation')],
 [('rho','Unchanged mass does not imply unchanged density when the volume contracts.'),
  ('rho/(1+f)','Compression reduces the volume; using a larger volume predicts the wrong direction of density change.'),
  ('rho/(1-3*f)','The supplied bulk law already gives the total volume strain; multiplying it by three overcounts compression.')],
 'Find the remaining volume fraction, then conserve the mass of oil.',
 [('Determine the volume ratio',[r'$V_f/V_0=1-\Delta p/B$.']),
  ('Conserve mass',[r'$\rho_fV_f=\rho_0V_0$ gives $\rho_f=\rho_0/(1-\Delta p/B)$.'])],
 'For fixed mass, density varies inversely with volume.')

concept('D3.1',
 'Three calibration fluids called Amber, Blue and Clear have bulk moduli 2.0 GPa, 0.80 GPa and 1.2 GPa respectively at the test temperature. Which sequence gives increasing compressibility?',
 ['Blue < Clear < Amber','Clear < Amber < Blue','Amber < Clear < Blue','Amber < Blue < Clear'],3,
 {1:'This places the smallest bulk modulus first, reversing the order of compressibility.',
  2:'Amber has the largest bulk modulus and therefore must be the least compressible.',
  4:'Blue has the smallest modulus and must be the most compressible, after Clear.'},
 'Rank the reciprocal of each bulk modulus.',
 [('Use the definition',[r'Compressibility is $\kappa=1/B$.']),
  ('Reverse the modulus ordering',['The largest modulus belongs to Amber and the smallest to Blue.','Increasing compressibility is Amber < Clear < Blue.'])],
 'A large bulk modulus means low compressibility.')

numerical('D3.2',
 'A small solid pressure marker is lowered from the surface into a tank of oil of constant density 8.0 × 10² kg m⁻³. The marker has bulk modulus 4.0 × 10⁸ Pa. Take g = 10 m s⁻², keep temperature constant and use the small-compression bulk law. What depth below the surface produces a volume decrease equal to 0.12% of its surface volume?',
 [given('rho','8.0e2','kg m^-3','8.0 × 10² kg m⁻³',r'\rho'),given('B','4.0e8','Pa','4.0 × 10⁸ Pa'),given('g','10','m s^-2','g = 10 m s⁻²'),given('f','0.12','%','0.12%'),unknown('h','m','the depth below the surface')],
 [step('h','rho*g*h=B*f','hydrostatics and bulk law')],
 [('h*100','Using a percentage as an ordinary fraction makes the required pressure and depth 100 times too large.'),
  ('h/100','The percent unit already supplies the factor of one hundred; applying it twice makes the depth too small.'),
  ('3*h','The stated decrease is a volume fraction; treating it as a linear strain and tripling it overestimates depth.')],
 'Match the extra hydrostatic pressure at depth to the pressure needed for the specified volume fraction.',
 [('Measure pressure from the surface',[r'$\Delta p=\rho gh$; surface pressure is already included in the reference volume.']),
  ('Apply bulk compression',[r'$\Delta p=Bf$, so $h=Bf/(\rho g)$ with $f$ expressed as a fraction.'])],
 'A change relative to the surface volume depends on the pressure increase from the surface.')

numerical('D4.1',
 'An aluminium tension-test coupon has a circular gauge section of initial diameter 3.0 mm and Poisson’s ratio 0.33. Its measured longitudinal strain under a small axial load is 6.0 × 10⁻⁴. What decrease in diameter is expected in the linear elastic range?',
 [given('d','3.0','mm','3.0 mm'),given('nu','0.33','','0.33',r'\nu'),given('e','6.0e-4','','6.0 × 10⁻⁴',r'\epsilon'),unknown('x','mm','the decrease in diameter')],
 [step('x','x=nu*e*d','Poisson ratio')],
 [('e*d','Using the longitudinal strain as the transverse strain omits Poisson’s ratio.'),
  ('nu^2*e*d','Poisson’s ratio relates the two strains once; squaring it applies the contraction factor twice.'),
  ('nu*e*d*1000','Converting the computed metre change to millimetres twice overstates the contraction by 1000.')],
 'Use Poisson’s ratio to find the magnitude of transverse strain, then multiply by the initial diameter.',
 [('Relate the strain magnitudes',[r'$|\epsilon_{\perp}|=\nu\epsilon_{\parallel}$.']),
  ('Recover the diameter change',[r'$|\Delta d|=d\nu\epsilon_{\parallel}$.'])],
 'Poisson’s ratio is a strain ratio, so a diameter is still needed for a dimensional contraction.')

numerical('D4.2',
 'A short aluminium rod is compressed axially between smooth platens. Its longitudinal shortening strain has magnitude 9.0 × 10⁻⁴, and its Poisson’s ratio is 0.33. The curved side is free. Neglect products of strains. What is the magnitude of the fractional decrease in the rod’s volume?',
 [given('e','9.0e-4','','9.0 × 10⁻⁴',r'|\epsilon_z|'),given('nu','0.33','','0.33',r'\nu'),unknown('f','','the fractional decrease in volume')],
 [step('f','f=e*(1-2*nu)','first-order volume strain')],
 [('e*(1+2*nu)','Axial compression produces lateral expansion; the lateral strains oppose the volume decrease rather than reinforcing it.'),
  ('2*nu*e','This counts the lateral area increase alone and omits axial shortening.'),
  ('e*nu','A single lateral strain is not the sum of all three signed normal strains.')],
 'Add the negative axial strain and the two positive transverse strains, then take the magnitude.',
 [('Assign the strain signs',[r'$\epsilon_z=-e$, while $\epsilon_x=\epsilon_y=\nu e$.']),
  ('Add the three first-order contributions',[r'$\Delta V/V=\epsilon_x+\epsilon_y+\epsilon_z=-e(1-2\nu)$.','The decrease has magnitude e(1 − 2ν).'])],
 'To first order, volume strain is the sum of three signed perpendicular strains.')

numerical('D5.1',
 'A solid calibration pellet initially occupies 80 cm³. Increasing the surrounding liquid pressure uniformly by 12 MPa reduces its volume by 0.016 cm³ at fixed temperature. Assuming small elastic compression, what bulk modulus is inferred?',
 [given('V','80','cm^3','80 cm³'),given('p','12','MPa','12 MPa',r'\Delta p'),given('v','0.016','cm^3','0.016 cm³',r'|\Delta V|'),unknown('B','Pa','the bulk modulus')],
 [step('B','B=p*V/v','bulk modulus')],
 [('p*v/V','The modulus is pressure divided by fractional volume loss, not multiplied by it.'),
  ('3*p*V/v','The measured change is volumetric already; treating it as a change in one direction inserts an extra factor of three.'),
  ('p*V/(3*v)','Adding three identical volume changes counts the measured loss three times.')],
 'Divide the pressure increment by the observed volume loss as a fraction of the initial volume.',
 [('Calculate the measured volume strain',[r'$|\epsilon_V|=|\Delta V|/V_0$.']),
  ('Infer resistance to compression',[r'$B=\Delta p/|\epsilon_V|=\Delta p\,V_0/|\Delta V|$.'])],
 'Bulk modulus uses fractional, rather than absolute, volume change.')

numerical('D5.2',
 'An isothermal pressure test is planned for a liquid of bulk modulus 1.8 × 10⁹ Pa. The target volume loss is one part in 1500 of the initial volume. Using the small elastic compression law, what pressure increment is required?',
 [given('B','1.8e9','Pa','1.8 × 10⁹ Pa'),given('n','1500','','1500'),unknown('p','Pa','the pressure increment')],
 [step('p','p=B/n','bulk compression')],
 [('B*n','One part in 1500 is a reciprocal fraction, not 1500 times the initial volume.'),
  ('3*B/n','The target is volume loss; it must not be tripled as if it were linear strain.'),
  ('B/(3*n)','Dividing the volume fraction by three gives a linear strain, which cannot be used directly in the bulk law.')],
 'Express the one-part-in statement as a volume fraction and multiply it by the bulk modulus.',
 [('Identify the target fraction',[r'$|\Delta V|/V_0=1/n$.']),
  ('Use the pressure-volume relation',[r'$\Delta p=B|\Delta V|/V_0=B/n$.'])],
 'Use the full fractional volume loss with the bulk modulus.')

# E: elastic work and dynamic energy transfer.
numerical('E1.1',
 'A fine tension wire in a balance is loaded quasistatically from its unloaded state. It obeys Hooke’s law, and the final force is 75 N when its extension is 0.12 cm. What elastic energy has been stored in the wire?',
 [given('F','75','N','75 N'),given('x','0.12','cm','0.12 cm'),unknown('U','J','the stored elastic energy')],
 [step('U','U=F*x/2','elastic work')],
 [('F*x','The final force was not present throughout loading; its mean value was one-half of its final value.'),
  ('U/10','Interpreting the extension in centimetres as millimetres makes the stored energy ten times too small.'),
  ('U*100','Using the printed centimetre value as a distance in metres makes the work 100 times too large.')],
 'Find the area under the straight force–extension line from zero load.',
 [('Identify the average loading force',['In Hookean loading from zero, the mean force is half the final force.']),
  ('Calculate the elastic work',[r'$U=\tfrac12 Fx$; convert the extension in cm to metres.'])],
 'Elastic work during slow Hookean loading uses the mean force.')

numerical('E1.2',
 'A copper take-up wire in a measuring device has unloaded length 0.80 m, area 0.18 mm² and Young’s modulus 1.1 × 10¹¹ Pa. It already has an extension of 0.20 mm. It is pulled slowly until its extension is 0.50 mm, remaining linearly elastic. What extra work is supplied during this adjustment?',
 [given('L','0.80','m','0.80 m'),given('A','0.18','mm^2','0.18 mm²'),given('Y','1.1e11','Pa','1.1 × 10¹¹ Pa'),given('x1','0.20','mm','0.20 mm','x_1'),given('x2','0.50','mm','0.50 mm','x_2'),unknown('W','J','the extra work')],
 [step('W','W=Y*A*(x2^2-x1^2)/(2*L)','change in elastic energy')],
 [('Y*A*x1*(x2-x1)/L','Holding the force at its initial value underestimates work because the force rises during the adjustment.'),
  ('Y*A*x2*(x2-x1)/L','Holding the force at its final value overestimates work over the adjustment.'),
  ('Y*A*(x2+x1)^2/(2*L)','The required change is the difference of squared extensions, not the square of their sum.')],
 'Subtract the stored energy at the initial extension from that at the final extension.',
 [('Use the wire stiffness',[r'$k=YA/L$, and $U(x)=kx^2/2$.']),
  ('Subtract the two energy states',[r'$W=\Delta U=YA(x_2^2-x_1^2)/(2L)$.'])],
 'For an already stretched wire, work added is a difference of energies.')

numerical('E2.1',
 'An aluminium tie is held at a small longitudinal strain of 3.0 × 10⁻⁴. Its Young’s modulus is 7.0 × 10¹⁰ Pa, and the response is Hookean. What is the stored elastic energy per unit initial volume?',
 [given('e','3.0e-4','','3.0 × 10⁻⁴',r'\epsilon'),given('Y','7.0e10','Pa','7.0 × 10¹⁰ Pa'),unknown('u','J m^-3','the elastic energy per unit initial volume')],
 [step('u','u=Y*e^2/2','elastic energy density')],
 [('9*u','The strain in the uniaxial energy formula is the longitudinal strain; replacing it by three times that value and squaring overcounts energy.'),
  ('u/1e6','Converting the modulus to MPa and then treating that numerical value as Pa makes it one million times too small.'),
  ('Y*e^2','Omitting the factor one-half ignores the force increase from zero during loading.')],
 'Use the triangular area under the linear stress–strain line.',
 [('Relate stress and strain',[r'$\sigma=Y\epsilon$.']),
  ('Find the energy per volume',[r'$u=\tfrac12\sigma\epsilon=\tfrac12Y\epsilon^2$.'])],
 'The area under a stress–strain loading curve is energy per unit volume.')

numerical('E2.2',
 'Two light metal fibres in a force sensor are made from the same material. Fibre H has diameter 0.40 mm and fibre J has diameter 0.70 mm. Equal axial forces are applied, with both fibres in the linear range. What is the stored elastic energy per unit volume in H divided by that in J?',
 [given('d1','0.40','mm','0.40 mm','d_H'),given('d2','0.70','mm','0.70 mm','d_J'),unknown('q','','the energy-density ratio',r'u_H/u_J')],
 [step('q','q=(d2/d1)^4','energy-density scaling')],
 [('(d2/d1)^2','This is the stress ratio; energy density at fixed modulus is proportional to stress squared.'),
  ('(d1/d2)^4','The thinner fibre has greater stress at equal force, so it has greater energy density, not smaller.'),
  ('(d2/d1)^8','Squaring the diameter factor twice after forming the fourth-power dependence overcounts the area effect.')],
 'Use energy density proportional to stress squared and stress inversely proportional to area.',
 [('Cancel the common material modulus',[r'$u=\sigma^2/(2Y)$ and $\sigma=F/A$.']),
  ('Apply the diameter dependence',[r'$u_H/u_J=(A_J/A_H)^2=(d_J/d_H)^4$.'])],
 'At equal force and modulus, elastic energy density varies as diameter to the power −4.')

numerical('E3.1',
 'A 15 g slider on a frictionless horizontal guide is attached to a light brass wire whose other end is fixed. The wire has unloaded length 0.90 m, area 0.12 mm² and Young’s modulus 9.0 × 10¹⁰ Pa. A catch holds the slider at rest with the wire under an axial tension of 6.0 N. The catch is released. Assume linear elasticity, negligible wire inertia and complete conversion of elastic energy to slider kinetic energy. What speed does the slider have as the wire first reaches its unloaded length?',
 [given('m','15','g','15 g'),given('L','0.90','m','0.90 m'),given('A','0.12','mm^2','0.12 mm²'),given('Y','9.0e10','Pa','9.0 × 10¹⁰ Pa'),given('F','6.0','N','6.0 N'),unknown('x','m'),unknown('v','m s^-1','the slider speed')],
 [step('x','x=F*L/(A*Y)','Young modulus'),step('v','F*x/2=m*v^2/2','conservation of mechanical energy')],
 [('v^2','This is the numerical value of speed squared; a square root is still needed to obtain speed.'),
  ('v/sqrt(1000)','Using the printed gram mass as kilograms makes the inertia 1000 times too large.'),
  ('sqrt(F*L/m)','The elastic work is one-half force times extension, not one-half force times the full natural wire length.')],
 'Infer the stored energy from the initial tension and wire stiffness, then transfer that energy to the slider.',
 [('Find the initial extension',[r'$x=FL/(AY)$, so $U_i=Fx/2=F^2L/(2AY)$.']),
  ('Evaluate the release state',[r'$U_f=0$, so $\tfrac12mv^2=F^2L/(2AY)$ and $v=F\sqrt{L/(AYm)}$.'])],
 'Use energy transfer for the speed reached during release, rather than static force balance.')

numerical('E3.2',
 'A 0.080 kg instrument package is released from rest while attached to a slack vertical elastic safety cord with its top fixed. The package falls 0.12 m before the cord becomes taut. Beyond its natural length the cord has constant stiffness 160 N m⁻¹. Take g = 10 m s⁻² and neglect air resistance and energy loss. The cord remains elastic. What maximum extension beyond its natural length occurs?',
 [given('m','0.080','kg','0.080 kg'),given('h','0.12','m','0.12 m'),given('k','160','N m^-1','160 N m⁻¹'),given('g','10','m s^-2','g = 10 m s⁻²'),unknown('x','m','the maximum extension')],
 [step('x','m*g*(h+x)=k*x^2/2','energy at maximum extension')],
 [('sqrt(2*m*g*h/k)','Gravity continues doing work while the cord stretches; omitting that work underestimates the maximum extension.'),
  ('2*m*g/k','The sudden-load extension from zero drop height ignores the energy acquired during the initial free fall.'),
  ('(m*g+sqrt((m*g)^2+4*k*m*g*h))/(2*k)','This follows from using kx² for elastic energy instead of one-half kx² and therefore underestimates the extension.')],
 'At the lowest point the package is instantaneously at rest; account for gravity over both the slack fall and the elastic stretch.',
 [('Set the energy change',[r'$mg(h+x)=\tfrac12kx^2$.']),
  ('Choose the physical root',[r'$x=\dfrac{mg+\sqrt{(mg)^2+2kmgh}}{k}$; take the positive root.'])],
 'Maximum extension is a turning point with zero speed, not generally a point of force balance.')

# F: safe design and material failure.
numerical('F1.1',
 'A single vertical metal tether is to hold a stationary 650 kg service gondola. The tether material has yield strength 3.2 × 10⁸ Pa. The specified factor of safety on yield strength is 4.0, meaning allowable stress is the yield strength divided by this factor. Use g = 9.8 m s⁻² and neglect tether weight. What is the minimum load-bearing metal area?',
 [given('M','650','kg','650 kg'),given('s','3.2e8','Pa','3.2 × 10⁸ Pa',r'\sigma_y'),given('n','4.0','','4.0'),given('g','9.8','m s^-2','g = 9.8 m s⁻²'),unknown('A','mm^2','the minimum load-bearing area')],
 [step('A','A=n*M*g/s','yield-based safety factor')],
 [('M*g/s','Ignoring the safety factor sizes the tether only for the onset of yield.'),
  ('n^2*M*g/s','The safety factor applies once to allowable stress; applying it again to the load oversizes the area by another factor.'),
  ('n*M/s','Using the numerical mass as a force omits the conversion from kilograms to newtons.')],
 'Calculate the allowed working stress and require the load divided by area to stay below it.',
 [('Find the design stress',[r'$\sigma_{\rm allow}=\sigma_y/n$.']),
  ('Apply the load constraint',[r'$Mg/A\leq\sigma_{\rm allow}$, so $A_{\min}=nMg/\sigma_y$.'])],
 'A safety factor on yield strength reduces the permitted working stress.')

concept('F1.2',
 'A laboratory cuts an unused uniform wire into unequal pieces of lengths L/5 and 4L/5 without altering either cross-section or material. The pieces are separately tested in axial tension; self-weight and defects are neglected. How do the forces needed to break the two pieces compare?',
 ['The longer piece needs four times the force','The shorter piece needs four times the force','The forces are equal','The shorter piece needs sixteen times the force'],3,
 {1:'Breaking force depends on breaking stress and area, not on the specimen length.',
  2:'The shorter piece is stiffer, but greater stiffness does not mean a greater breaking force at the same area.',
  4:'A squared length ratio belongs to neither the section area nor the material breaking stress in this test.'},
 'Compare the material breaking stress and the cross-sectional area of the two pieces.',
 [('Identify what cutting changes',['The lengths differ, but the breaking stress and cross-sectional area are the same.']),
  ('Compare breaking loads',[r'$F_{\rm break}=\sigma_{\rm break}A$ for each piece.','The forces are equal.'])],
 'Changing specimen length changes extension at a given load, not ideal breaking force at fixed area.')

numerical('F1.3',
 'A machine of mass 9.0 × 10³ kg rests equally on four identical short hollow steel legs. Each leg has outer diameter 8.0 cm and inner diameter 6.0 cm. Use Young’s modulus 2.0 × 10¹¹ Pa and g = 10 m s⁻². Neglect leg weight and buckling, and assume uniform elastic compression. What is the magnitude of the longitudinal strain in a leg?',
 [given('M','9.0e3','kg','9.0 × 10³ kg'),given('n','4','','four'),given('D','8.0','cm','8.0 cm'),given('d','6.0','cm','6.0 cm'),given('Y','2.0e11','Pa','2.0 × 10¹¹ Pa'),given('g','10','m s^-2','g = 10 m s⁻²'),unknown('e','','the longitudinal strain in a leg',r'\epsilon')],
 [step('e','e=4*M*g/(n*pi*(D^2-d^2)*Y)','hollow-column compression')],
 [('M*g/(n*pi*(D^2-d^2)*Y)','The given sizes are diameters; using them as radii makes the annular area four times too large.'),
  ('4*M*g/(n*pi*(D-d)^2*Y)','The annular area is a difference of squared diameters, not the square of their difference.'),
  ('4*M*g/(n*pi*d^2*Y)','Using the hollow core’s circular area counts the space rather than the load-bearing metal.')],
 'Share the weight equally, find the metal area of one hollow leg and divide its stress by Young’s modulus.',
 [('Identify force and metal area',[r'$F=Mg/n$ and $A=\pi(D^2-d^2)/4$.']),
  ('Find compressive strain',[r'$|\epsilon|=F/(AY)=4Mg/[n\pi(D^2-d^2)Y]$.'])],
 'A hollow column carries load through its annular metal section.')

numerical('F2.1',
 'A model footbridge uses a rectangular beam supported at its ends with a load at midspan. A revised beam uses the same material and central load, but its span is 1.2 times, breadth 0.80 times and vertical depth 1.5 times the original values. Work in the small-bending regime and neglect beam weight and instability. What is the revised midspan sag divided by the original sag?',
 [given('lr','1.2','','1.2',r'l_2/l_1'),given('br','0.80','','0.80',r'b_2/b_1'),given('dr','1.5','','1.5',r'd_2/d_1'),unknown('q','','the revised-to-original sag ratio',r'\delta_2/\delta_1')],
 [step('q','q=lr^3/(br*dr^3)','beam-bending scaling')],
 [('lr^3*br/dr^3','Breadth reduces sag when increased; multiplying by its ratio reverses that dependence.'),
  ('(lr/(br*dr))^3','The breadth enters to the first power, not the third power.'),
  ('br*dr^3/lr^3','This reverses the requested ratio of revised sag to original sag.')],
 'Take a ratio of the sag law and cancel the unchanged material modulus and load.',
 [('Use the beam relation',[r'$\delta=Wl^3/(4bd^3Y)$.']),
  ('Keep each geometric power',[r'$\delta_2/\delta_1=(l_2/l_1)^3/[(b_2/b_1)(d_2/d_1)^3]$.'])],
 'Span and vertical depth enter cubically; breadth enters linearly.',
 fig('beam_bending',W=300,l=1,b=.04,d=.06,Y=200,values=False))

concept('F2.2',
 'A designer reviews a bridge beam and its supporting pillars. Judge the proposals using the textbook discussion.\nI. Replacing a solid rectangle by a suitable I-section can save material while retaining useful depth and load-bearing flanges.\nII. Raising a beam’s depth without considering sideways instability is always a safe design rule.\nIII. Pillars with suitably distributed ends may carry more load than comparable pillars with rounded ends.\nIV. The bending sag formula alone is sufficient to certify every beam against buckling.\nWhich proposals are correct?',
 ['I and III only','I and II only','II and IV only','I, III and IV only'],1,
 {2:'A deep thin beam can buckle; increasing depth does not remove the need to assess instability.',
  3:'II and IV both ignore the separate possibility of instability.',
  4:'The sag relation describes bending under its assumptions and is not a general buckling test.'},
 'Distinguish reduced bending from stability and compare the proposed structural shapes.',
 [('Assess the useful shapes',['I is supported by material-efficient I-section design, and III by the distributed-end pillar comparison.']),
  ('Reject unconditional stability claims',['A beam may buckle even if its calculated vertical sag is small, so II and IV are false.','I and III only are correct.'])],
 'Reducing sag and preventing instability are separate design requirements.')

numerical('F3.1',
 'For a rocky peak on a moon, use the chapter’s approximate condition that base shear stress equals ρgh. The rock density is 3.2 × 10³ kg m⁻³ and the critical shearing stress is 1.6 × 10⁸ Pa. Surface gravity is 4.0 m s⁻² and is treated as constant. What limiting height follows from this model?',
 [given('rho','3.2e3','kg m^-3','3.2 × 10³ kg m⁻³',r'\rho'),given('s','1.6e8','Pa','1.6 × 10⁸ Pa',r'\tau_c'),given('g','4.0','m s^-2','4.0 m s⁻²'),unknown('h','km','the limiting height')],
 [step('h','s=rho*g*h','mountain-base shear estimate')],
 [('s/(rho*g^2)','Counting the gravity factor twice underestimates the limiting height.'),
  ('s/rho','Using stress divided by density alone omits gravity from the height estimate.'),
  ('h/1000','The solved height in kilometres has been divided by 1000 a second time.')],
 'Set the base shear estimate equal to the critical rock stress and solve for height.',
 [('Use the limiting condition',[r'$\tau_c=\rho gh$.']),
  ('Solve for the height bound',[r'$h=\tau_c/(\rho g)$, then convert metres to kilometres.'])],
 'At the same rock strength and density, lower gravity permits a greater height in this model.')

concept('F3.2',
 'A student proposes using a rock sample under equal pressure on all faces to reproduce the stress state at the base of a dry, freestanding hill. Which limitation of this proposal matters in the chapter’s height estimate?',
 ['Equal pressure produces the same shear stress as the weight of any hill','The laboratory pressure must always be zero because the sides of a hill are free','The hill’s density alone fixes its strength, so the loading arrangement is irrelevant','A hill has weight loading above and free sides, allowing a shear component that equal all-round pressure does not reproduce'],4,
 {1:'Equal all-round pressure describes hydraulic compression and does not reproduce the hill’s nonuniform loading.',
  2:'Free sides do not remove the stress caused by the overlying weight at the base.',
  3:'Density determines weight per volume; the loading geometry and material failure strength also matter.'},
 'Compare the directions and boundary conditions of the two loading arrangements.',
 [('Describe the laboratory state',['Equal pressure on all faces gives hydraulic compression.']),
  ('Describe the hill state',['The hill is loaded by overlying weight and has free sides, so its base experiences a shear component.','Equal all-round pressure does not reproduce the hill’s base stress state.'])],
 'Failure depends on the stress state as well as on the size of the applied load.')

def write():
    for m in TREE['models']:
        for l in m['levels']:
            if all(v['code'] in ITEMS for v in l['variants']):
                path=CH/'drafts'/f"{l['code']}-s2.json"
                path.write_text(json.dumps({'items':[ITEMS[v['code']] for v in l['variants']]},ensure_ascii=False,indent=2)+'\n')
    (CH/'auto/set2_calculations.json').write_text(json.dumps(EVIDENCE,ensure_ascii=False,indent=2)+'\n')
    print(f'Wrote {len(ITEMS)} items.')

if __name__=='__main__': write()
