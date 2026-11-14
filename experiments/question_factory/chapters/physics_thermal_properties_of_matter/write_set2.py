"""Set 2 authoring helper. Only writes the 17 previously missing levels.

Numerical keys/options are evaluated from declared equations, then independently
checked by qf. Existing sets and completed set 2 levels are never rewritten.
"""
import json
import pathlib
import sys
import sympy as sp

D = pathlib.Path(__file__).parent
sys.path.insert(0, str(D.parents[2] / 'wordless'))
from wsp.units import parse_unit, si_unit_str, convert_value

V = {v['code']: v for m in json.loads((D/'pattern_tree.json').read_text())['models']
     for l in m['levels'] for v in l['variants']}
items = {}
SUP = str.maketrans('-0123456789', '⁻⁰¹²³⁴⁵⁶⁷⁸⁹')

def fmt(x):
    x = float(x)
    if x and (abs(x) < .001 or abs(x) >= 1e5):
        a, b = f'{x:.2e}'.split('e')
        return a.rstrip('0').rstrip('.') + ' × 10' + str(int(b)).translate(SUP)
    s = f'{x:.3g}'
    return f'{float(s):f}'.rstrip('0').rstrip('.') if 'e' in s else s

def base(code, q, opts, lines, why, remember, ask, fig=None, fixed=False):
    v = V[code]
    pairs = [(opts[0], None)] + list(zip(opts[1:], why))
    pos = (list(V).index(code) + 2) % 4
    if not fixed:
        pairs = pairs[-pos:] + pairs[:-pos] if pos else pairs
    it = dict(variant=code, question=q, options=[p[0] for p in pairs],
              answer=next(i+1 for i, p in enumerate(pairs) if p[1] is None),
              nature=v['nature'], difficulty=v['difficulty'], figure=fig,
              explanation=lines, distractors={str(i+1): p[1] for i, p in enumerate(pairs) if p[1]},
              chunk_ids=v['chunk_ids'], plan=None,
              solution=dict(title=v['name'], ask=ask, plan=lines[0],
                            steps=[dict(title=t, lines=[line]) for t, line in zip(
                                ['Set up', 'Apply the relation', 'Evaluate', 'Conclude', 'Check'], lines)],
                            mistake=why[0], remember=remember))
    assert len(opts) == 4 and len(why) == 3 and 2 <= len(lines) <= 5
    items[code] = it
    return it, pairs

def c(code, q, opts, lines, why, remember, ask, fig=None):
    return base(code, q, opts, lines, why, remember, ask, fig)[0]

def n(code, q, giv, steps, unit, display, exprs, why, lines, remember, ask, mode='si', fig=None):
    quantities = [dict(id=k, symbol=k, value=str(value), unit=u, quote=quote, role=('given' if quote else 'constant'))
                  for k, value, u, quote in giv]
    vals = {}
    for k, value, u, quote in giv:
        val = sp.sympify(str(value))
        if mode == 'si':
            val = sp.Rational(str(convert_value(val, u, si_unit_str(parse_unit(u), u))))
        vals[k] = val
    ss = []
    for i, (k, u, eq) in enumerate(steps):
        role = 'find' if i == len(steps)-1 else 'intermediate'
        quantities.append(dict(id=k, symbol=k, unit=u, role=role,
                               **({'quote': ask if ask in q else q} if role == 'find' else {})))
        symbols = {x: sp.Symbol(x) for x in [*vals, k]}
        left, right = eq.split('=')
        expression = sp.sympify(left.replace('^', '**'), locals=symbols) - sp.sympify(right.replace('^', '**'), locals=symbols)
        roots = sp.solve(expression.subs({symbols[x]: value for x, value in vals.items()}), symbols[k])
        good = [r for r in roots if r.is_real and r >= 0]
        vals[k] = good[0] if good else roots[0]
        ss.append(dict(find=k, equation=eq))
    out = steps[-1][0]
    workunit = si_unit_str(parse_unit(unit), unit) if mode == 'si' else unit
    numbers = [convert_value(sp.sympify(e.replace('^', '**'), locals=vals), workunit, unit)
               if mode == 'si' else sp.sympify(e.replace('^', '**'), locals=vals) for e in exprs]
    opts = [fmt(x) + (' '+display if display else '') for x in numbers]
    expected = convert_value(vals[out], workunit, unit) if mode == 'si' else vals[out]
    assert fmt(numbers[0]) == fmt(expected), (code, numbers, expected)
    lines = [line.replace('{answer}', opts[0]) for line in lines]
    it, pairs = base(code, q, opts, lines, why, remember, ask, fig)
    def plain(s):
        s = s.removesuffix(' '+display) if display else s
        if ' × 10' in s:
            a,b = s.split(' × 10')
            return a+'e'+b.translate(str.maketrans('⁻⁰¹²³⁴⁵⁶⁷⁸⁹','-0123456789'))
        return s
    it['plan'] = dict(schema='wsp-1', id='physics_thermal_properties_of_matter-'+code+'-s2',
                      subject='physics', question=q, unit_mode=mode, quantities=quantities,
                      steps=ss, figure=None, options=[dict(label=chr(97+i), value=plain(p[0]), unit=unit)
                                                   for i,p in enumerate(pairs)], answer_for_options=out)
    return it

def graph(x, y, curves, caption='Given graph'):
    return dict(fig='graph', params=dict(x=x, y=y, items=curves), caption=caption)

def diagram(points, edges, texts=None):
    return dict(fig='vector_diagram', params=dict(
        points=[dict(id=k, at=xy, label=k, pos=pos, dot=True) for k,xy,pos in points],
        values=False,
        **{'lines':[{'from':a, 'to':b, 'dashed':False, 'color':'ink'} for a,b in edges]},
        texts=texts or []), caption='Insulated conducting rods')

# A3: compensation through the length difference, cooling clocks, expanded tapes.
n('A3.1', 'An iron rod is 10 cm longer than a brass rod at every temperature. Their linear expansion coefficients are 1.2 × 10⁻⁵ K⁻¹ and 1.8 × 10⁻⁵ K⁻¹, respectively. The length of the iron rod is',
  [('gap',10,'cm','10 cm'),('ab',1.8e-5,'K^-1','1.8 × 10⁻⁵ K⁻¹'),('ai',1.2e-5,'K^-1','1.2 × 10⁻⁵ K⁻¹')],
  [('length','cm','ai*length=ab*(length-gap)')], 'cm','cm', ['length','gap*ai/(ab-ai)','gap*(ab+ai)/(ab-ai)','gap'],
  ['This is the brass rod length; the iron rod is longer.','This uses the sum instead of the brass coefficient in the numerator.','The length difference alone is not either rod length.'],
  ['A constant difference requires equal increases in length: αᵢLᵢ = αᵦLᵦ.', 'Substitute Lᵦ = Lᵢ − 10 cm and solve for Lᵢ.', 'The iron rod length is {answer}.'],
  'The rod with the greater expansion coefficient must be shorter.', 'Find the iron rod length.')

c('A3.2', 'A brass–steel bimetallic strip is straight at 40 °C. It is cooled to 10 °C. If α_brass > α_steel, the strip bends with',
  ['Brass on the concave side','Steel on the concave side','Both layers retaining equal lengths','Brass on the convex side only if it is thicker'],
  ['Compare the lengths the two layers would have if cooled separately.', 'Brass contracts more, so it must form the shorter, inner arc.', 'Brass is on the concave side.'],
  ['This gives the bending direction on heating rather than cooling.','Bonding keeps the layers together but permits different arc lengths.','Thickness affects the curvature, not which positive-expansion layer contracts more.'],
  'Cooling reverses the bending of a bimetallic strip.', 'Identify the concave layer after cooling.')

n('A3.3', 'A pendulum clock keeps correct time at 25 °C. Its rod has linear expansion coefficient 1.0 × 10⁻⁵ K⁻¹. At 5 °C, the approximate time gained in one week is',
  [('ref',25,'°C','25 °C'),('use',5,'°C','5 °C'),('alpha',1e-5,'K^-1','1.0 × 10⁻⁵ K⁻¹'),('duration',1,'week','one week')],
  [('gain','s','gain=duration*alpha*(ref-use)/2')], 's','s', ['gain','gain/7','gain*2','gain/2'],
  ['This is the gain in one day rather than one week.','This equates fractional period change to fractional length change.','The square-root dependence contributes one factor of one-half, not two.'],
  ['Cooling shortens the pendulum, so its period decreases and the clock gains.', 'For a small change, the fractional period change is αΔT/2.', 'Gain = (one week) × α(25 − 5)/2 = {answer}.'],
  'A shorter pendulum makes a clock run fast.', 'Find the gain in one week.')

n('A3.4', 'A steel tape is correct at 15 °C. At 40 °C it records a wooden board as 4 m long. If the tape has α = 1.2 × 10⁻⁵ K⁻¹, the actual length minus the recorded length is',
  [('ref',15,'°C','15 °C'),('use',40,'°C','40 °C'),('reading',4,'m','4 m'),('alpha',1.2e-5,'K^-1','1.2 × 10⁻⁵ K⁻¹')],
  [('error','mm','error=reading*alpha*(use-ref)')], 'mm','mm', ['error','-error','reading*alpha*use','-reading*alpha*ref'],
  ['An expanded tape underreads; the correction is positive.','Expansion depends on the rise above the calibration temperature.','The calibration temperature itself is not the temperature change.'],
  ['At 40 °C each tape division is longer than its calibrated length.', 'Actual length = reading × [1 + α(40 − 15)].', 'Actual minus recorded length = {answer}.'],
  'An expanded measuring tape underreads the length being measured.', 'Find actual length minus recorded length.')

# A4: restoring a cooled wire and compatibility of unequal rods.
n('A4.1', 'A copper wire cools through 50 K. What tensile force restores its original length? Its area is 0.5 mm², Young’s modulus is 1.2 × 10¹¹ Pa and linear expansion coefficient is 1.6 × 10⁻⁵ K⁻¹.',
  [('fall',50,'K','50 K'),('area',.5,'mm^2','0.5 mm²'),('modulus',1.2e11,'Pa','1.2 × 10¹¹ Pa'),('alpha',1.6e-5,'K^-1','1.6 × 10⁻⁵ K⁻¹')],
  [('force','N','force=area*modulus*alpha*fall')], 'N','N', ['force','force*pi*area/(4*1e-6)','force/10','modulus*alpha*fall/1e6'],
  ['This treats the numerical cross-sectional area in mm² as a diameter in mm.','This makes a power-of-ten error in the thermal strain.','This is the numerical stress in MPa, incorrectly labelled as force in newtons.'],
  ['The tensile extension must equal the thermal contraction.', 'FL/(AY) = LαΔT, hence F = AYαΔT.', 'The required tensile force is {answer}.'],
  'Restoring the original length requires mechanical strain equal to the thermal strain.', 'Find the restoring tensile force.')

n('A4.2', 'Two equal-area rods are joined between rigid walls. Their lengths are 1 m and 2 m, Young’s moduli 2 × 10¹¹ Pa and 1 × 10¹¹ Pa, and linear expansion coefficients 1 × 10⁻⁵ K⁻¹ and 3 × 10⁻⁵ K⁻¹, respectively. For a 30 K cooling, the tensile stress is',
  [('l1',1,'m','1 m'),('l2',2,'m','2 m'),('y1',2e11,'Pa','2 × 10¹¹ Pa'),('y2',1e11,'Pa','1 × 10¹¹ Pa'),('a1',1e-5,'K^-1','1 × 10⁻⁵ K⁻¹'),('a2',3e-5,'K^-1','3 × 10⁻⁵ K⁻¹'),('fall',30,'K','30 K')],
  [('stress','Pa','stress*(l1/y1+l2/y2)=(l1*a1+l2*a2)*fall')], 'Pa','Pa', ['stress','y1*a1*fall','y2*a2*fall','(y1*a1+y2*a2)*fall'],
  ['This treats the first rod as separately fixed at both ends.','This treats the second rod as separately fixed at both ends.','The stresses do not add; both equal-area rods carry the same tensile force.'],
  ['Cooling produces tension because the walls prevent total contraction.', 'The common stress σ produces extensions σL₁/Y₁ and σL₂/Y₂.', 'Compatibility gives σ(L₁/Y₁ + L₂/Y₂) = (α₁L₁ + α₂L₂)ΔT.', 'The tensile stress is {answer}.'],
  'In series, forces are equal and the total length change is constrained.', 'Find the tensile stress.',
  fig=dict(fig='rods_between_plates',params=dict(arrangement='series',rods=[dict(name='P',L=1,Y=200,A_cm2=1),dict(name='Q',L=2,Y=100,A_cm2=1)],values=False,forces=False),caption='Rods P and Q between rigid walls'))

n('A4.3', 'Two rods of equal volume are clamped between rigid walls and heated through the same small temperature rise. Their Young’s moduli are Y and 2Y, and linear expansion coefficients α and α/2, respectively. The ratio of their stored elastic energies, first to second, is',
  [('ym',2,'','2Y'),('ad',2,'','α/2')], [('ratio','','ratio=ad^2/ym')], '', '', ['ratio','1/ratio','1','ad^2'],
  ['This compares only the moduli and ignores the squared thermal strains.','The stresses are equal, but the energy also depends on the modulus.','This compares only the squared coefficients and ignores the moduli.'],
  ['Prevented expansion produces mechanical strain of magnitude αΔT.', 'The elastic energy is U = ½YV(αΔT)².', 'Thus U₁/U₂ = Yα²/[2Y(α/2)²] = {answer}.'],
  'Equal thermal stress does not imply equal elastic energy.', 'Compare the stored elastic energies.')

c('A4.4', 'A metal rod is fixed at one end and has its other end free. It is heated uniformly. Which of the following statements is correct?',
  ['It expands without thermal stress','Its length remains unchanged','It develops compressive stress YαΔT','Its Young’s modulus becomes zero'],
  ['One free end allows the rod to increase its length.', 'No force is required to oppose that free expansion.', 'It expands without thermal stress.'],
  ['A single fixed end does not prevent the other end from moving.','This stress requires expansion to be prevented at both ends.','Heating does not generally make an elastic solid lose all stiffness.'],
  'Thermal stress arises when free expansion or contraction is prevented.', 'Identify the effect of heating the rod.')

# A5: infer liquid expansion, empty volume and vessel coefficients.
n('A5.1', 'A 250 cm³ glass flask, filled with oil, spills 4 cm³ when heated through 40 K. The linear expansion coefficient of glass is 1 × 10⁻⁵ K⁻¹. The coefficient of volume expansion of the oil is',
  [('volume',250,'cm^3','250 cm³'),('spill',4,'cm^3','4 cm³'),('rise',40,'K','40 K'),('alpha',1e-5,'K^-1','1 × 10⁻⁵ K⁻¹')],
  [('beta','K^-1','spill=volume*(beta-3*alpha)*rise')], 'K^-1','K⁻¹', ['beta','spill/(volume*rise)','spill/(volume*rise)+alpha','spill/(volume*rise)-3*alpha'],
  ['This is the apparent coefficient, which omits expansion of the flask.','The flask’s volume coefficient is three times its linear coefficient.','Vessel expansion must be added to the apparent coefficient.'],
  ['Overflow equals liquid expansion minus the increase in flask capacity.', 'V_spill = V(β_oil − 3α_glass)ΔT.', 'The oil’s volume expansion coefficient is {answer}.'],
  'Convert the vessel’s linear coefficient to its volume coefficient.', 'Find the oil’s volume expansion coefficient.')

c('A5.2', 'A vessel is half-filled with a liquid. Their coefficients of volume expansion are βᵥ and βₗ, respectively. On a small temperature rise, the empty volume decreases if',
  ['βₗ > 2βᵥ','βₗ > βᵥ/2','βₗ < βᵥ','βₗ = βᵥ'],
  ['Write empty volume as vessel capacity minus liquid volume.', 'Its change is VβᵥΔT − (V/2)βₗΔT.', 'This is negative when βₗ > 2βᵥ.'],
  ['This reverses the factor caused by the half-filled vessel.','A liquid expanding more slowly than the vessel cannot reduce the empty volume.','Equal fractional expansions increase the initial empty volume.'],
  'Compare absolute volume changes, including the fill fraction.', 'Find the condition for the empty volume to decrease.')

aropts = ['Both A and R are true and R is the correct explanation of A', 'Both A and R are true but R is not the correct explanation of A', 'A is true but R is false', 'A is false but R is true']
it,_ = base('A5.3', 'Assertion (A): Water expands on cooling from 4 °C to 2 °C. Reason (R): The coefficient of volume expansion of water is positive between 0 °C and 4 °C.',
  [aropts[2], aropts[0], aropts[1], aropts[3]],
  ['Below 4 °C, water’s density decreases on cooling.', 'Its volume therefore increases, so the assertion is true.', 'Since volume decreases when temperature increases in this interval, its expansion coefficient is negative; the reason is false.'],
  ['The reason has the wrong sign for water below 4 °C.','The reason is false, so both statements cannot be true.','The assertion is true: cooling below 4 °C increases the volume.'],
  'Water has a negative volume expansion coefficient below 4 °C.', 'Assess the assertion and reason.', fixed=True)
it['options']=aropts;it['answer']=3;it['distractors']={'1':'The reason has the wrong sign below 4 °C.','2':'The reason is false, so both statements cannot be true.','4':'The assertion is true: water expands on cooling below 4 °C.'}

n('A5.4', 'For the same temperature rise, a liquid in two identical-capacity vessels shows apparent expansions in the ratio 3 : 4. Its true volume expansion coefficient is 3.0 × 10⁻⁴ K⁻¹. If the first vessel has linear expansion coefficient 4 × 10⁻⁵ K⁻¹, that of the second is',
  [('ratio','3/4','','3 : 4'),('beta',3e-4,'K^-1','3.0 × 10⁻⁴ K⁻¹'),('a1',4e-5,'K^-1','4 × 10⁻⁵ K⁻¹')],
  [('a2','K^-1','ratio=(beta-3*a1)/(beta-3*a2)')], 'K^-1','K⁻¹', ['a2','a1','(beta-(beta-3*a1)*ratio)/3','(beta-(beta-a1)/ratio)/3'],
  ['Equal vessel coefficients would give equal apparent expansions.','This reverses the ratio of the apparent coefficients.','This uses the first vessel’s linear coefficient as its volume coefficient.'],
  ['For equal initial volumes and temperature rises, apparent expansion is proportional to β − 3α.', '(β − 3α₁)/(β − 3α₂) = 3/4.', 'The second vessel’s linear expansion coefficient is {answer}.'],
  'Greater apparent liquid expansion means smaller vessel expansion.', 'Find the second vessel’s linear expansion coefficient.')

# B1: molar conversion, unequal graph masses, integrated capacity, gas statements.
n('B1.1', 'A 54 g aluminium sample requires 972 J for a temperature rise of 20 K. If its molar mass is 27 g mol⁻¹, its molar heat capacity is',
  [('mass',54,'g','54 g'),('heat',972,'J','972 J'),('rise',20,'K','20 K'),('molar',27,'g mol^-1','27 g mol⁻¹')],
  [('capacity','J mol^-1 K^-1','capacity=heat*molar/(mass*rise)')], 'J mol^-1 K^-1','J mol⁻¹ K⁻¹',
  ['capacity','heat/rise','heat/(mass*rise)','capacity/2'],
  ['This is the heat capacity of the whole sample, not of one mole.','This is the mass-specific heat expressed as though it were molar heat capacity.','This divides by the amount of substance twice.'],
  ['The amount of aluminium is n = m/M.', 'Use Q = nCΔT, so C = QM/(mΔT).', 'The molar heat capacity is {answer}.'],
  'Molar heat capacity is specific heat multiplied by molar mass.', 'Find the molar heat capacity.')

c('B1.2', 'Samples P and Q of masses m and 3m are heated by identical constant-power heaters. Their temperature rises are shown. The ratio c_P/c_Q is',
  ['3/2','2/3','1/2','6'],
  ['For each sample, heating power equals mc times the slope of its temperature–time graph.', 'The slopes for P and Q are 4 K s⁻¹ and 2 K s⁻¹.', 'Equal powers give m c_P × 4 = 3m c_Q × 2, so c_P/c_Q = 3/2.'],
  ['This reverses the mass factor in the equal-power relation.','This neglects the different sample masses.','This multiplies by the slope ratio instead of dividing by it.'],
  'A heating graph measures total heat capacity; divide by mass for specific heat.', 'Find the ratio of specific heats.',
  graph(dict(label='t / s',min=0,max=6,ticks=1),dict(label='ΔT / K',min=0,max=24,ticks=4),[
      dict(id='P',type='line',**{'from':[0,0],'to':[5,20]},label='P',color='ink'),
      dict(id='Q',type='line',**{'from':[0,0],'to':[5,10]},label='Q',color='a')]))
# The graph data and mass ratio also form a numerical plan.
it=items['B1.2']
it['plan']=dict(schema='wsp-1',id='physics_thermal_properties_of_matter-B1.2-s2',subject='physics',question=it['question'],unit_mode='si',
    quantities=[dict(id='mr',symbol='mr',value='3',unit='',role='given',quote='3m'),
                dict(id='sp',symbol='sp',value='4',unit='K s^-1',role='constant'),
                dict(id='sq',symbol='sq',value='2',unit='K s^-1',role='constant'),
                dict(id='ratio',symbol='ratio',unit='',role='find',quote='ratio c_P/c_Q')],
    steps=[dict(find='ratio',equation='ratio=mr*sq/sp')],figure=None,
    options=[dict(label=chr(97+i),value=s,unit='') for i,s in enumerate(it['options'])],answer_for_options='ratio')

c('B1.3', 'The specific heat of a solid is c = aT, where a is constant and T is in kelvin. Equal masses at T₁ and T₂ are mixed in an insulated vessel. The equilibrium temperature is',
  ['√[(T₁² + T₂²)/2]','(T₁ + T₂)/2','√(T₁T₂)','(T₁² + T₂²)/(T₁ + T₂)'],
  ['Use heat balance with the temperature-dependent specific heat.', 'Integrating maT dT gives ma(T₂² − T_f²)/2 = ma(T_f² − T₁²)/2.', 'Therefore T_f = √[(T₁² + T₂²)/2].'],
  ['The arithmetic mean assumes a temperature-independent specific heat.','Equal masses do not lead to a geometric mean for c proportional to T.','This treats the initial specific heats as constant throughout the exchanges.'],
  'Integrate c(T) over the full temperature interval.', 'Find the equilibrium temperature.')

c('B1.4', 'For an ideal gas of molar mass M: I. cₚ − cᵥ = R/M for mass-specific heats. II. Molar heat capacity equals cM. III. An adiabatic temperature rise implies zero Cᵥ. Which statements are correct?',
  ['I and II only','II and III only','I and III only','I, II and III'],
  ['Convert the molar relation Cₚ − Cᵥ = R by dividing by M.', 'Since m = nM, molar heat capacity C = Mc; the first two statements are true.', 'An adiabatic path has δQ = 0, but Cᵥ remains a nonzero property of the gas. Thus only I and II are correct.'],
  ['The mass-specific difference is R/M, and adiabatic heat transfer does not set Cᵥ to zero.','Molar heat capacity is cM, while the claim about Cᵥ is false.','The third statement confuses a process with constant-volume heat capacity.'],
  'Adiabatic heat transfer is zero; a gas’s Cᵥ is not.', 'Identify the correct statements.')

# B2: flow heating, a bullet that emerges, combined heaters, two moving ice pellets.
n('B2.1', 'Water flows through a 3.5 kW electric heater at 600 g per minute. If 72% of the electrical power heats the water and c = 4200 J kg⁻¹ K⁻¹, its temperature rise is',
  [('power',3.5,'kW','3.5 kW'),('flow',600,'g min^-1','600 g per minute'),('eff',72,'%','72%'),('cp',4200,'J kg^-1 K^-1','4200 J kg⁻¹ K⁻¹')],
  [('rise','K','eff*power=flow*cp*rise')], 'K','K', ['rise','power/(flow*cp)','rise*eff','rise/60'],
  ['This assumes all the electrical power heats the water.','Efficiency multiplies the input power once, not twice.','This mixes a per-minute flow rate with power in joules per second.'],
  ['In continuous flow, the useful power raises the temperature of each incoming mass.', 'ηP = ṁcΔT, with ṁ expressed in kg s⁻¹.', 'The water’s temperature rise is {answer}.'],
  'Use mass flow rate rather than the total water mass in a flow heater.', 'Find the temperature rise.')

n('B2.2', 'A 15 g bullet at 100 °C slows from 400 to 200 m s⁻¹ inside wood. Half the lost kinetic energy heats it. Given c = 125 J kg⁻¹ K⁻¹, melting point 300 °C and L = 25000 J kg⁻¹, the melted mass is',
  [('mass',15,'g','15 g'),('initial',100,'°C','100 °C'),('u',400,'m s^-1','400'),('v',200,'m s^-1','200 m s⁻¹'),('fraction','1/2','','Half'),('cp',125,'J kg^-1 K^-1','125 J kg⁻¹ K⁻¹'),('meltpoint',300,'°C','300 °C'),('latent',25000,'J kg^-1','25000 J kg⁻¹')],
  [('heat','J','heat=fraction*mass*(u^2-v^2)/2'),('melt','g','heat=mass*cp*(meltpoint-initial)+melt*latent')],
  'g','g', ['melt','heat/latent','(fraction*mass*u^2/2-mass*cp*(meltpoint-initial))/latent','mass*cp*(meltpoint-initial)/latent'],
  ['This assigns all the retained energy to fusion before warming the bullet.','The bullet emerges with kinetic energy that is unavailable as heat.','This uses the sensible heating energy as though it were available for melting.'],
  ['Only half of the decrease in kinetic energy heats the bullet.', 'First warm the whole bullet to 300 °C; only the remaining heat causes fusion.', '½[m(u² − v²)/2] = mc(300 − 100) + m_meltL.', 'The melted mass is {answer}.'],
  'Subtract both residual kinetic energy and sensible heating before using latent heat.', 'Find the melted mass.')

c('B2.3', 'Two heaters used separately keep water at steady temperatures T₁ and T₂ in a room at T₀. If heat loss obeys Newton’s law, the steady temperature with both heaters operating is',
  ['T₁ + T₂ − T₀','(T₁ + T₂)/2','T₁ + T₂','T₁ + T₂ − 2T₀'],
  ['At a steady temperature, each heater’s power equals the rate of heat loss.', 'P₁ = h(T₁ − T₀) and P₂ = h(T₂ − T₀).', 'Adding the powers gives h(T − T₀) = h(T₁ + T₂ − 2T₀), hence T = T₁ + T₂ − T₀.'],
  ['This averages temperatures rather than adding heater powers.','Temperature excesses add; absolute temperatures do not.','This is the final excess above room temperature, not the final temperature.'],
  'For linear heat leakage, heater powers add their steady temperature excesses.', 'Find the steady temperature with both heaters.')

n('B2.4', 'Two ice pellets, each 42 g at 0 °C, approach each other at 40 m s⁻¹ and 20 m s⁻¹ and stick together. If the kinetic energy lost melts ice, the mass melted is (L = 336 J g⁻¹)',
  [('mass',42,'g','42 g'),('zero',0,'°C','0 °C'),('u',40,'m s^-1','40 m s⁻¹'),('v',20,'m s^-1','20 m s⁻¹'),('latent',336,'J g^-1','336 J g⁻¹')],
  [('speed','m s^-1','2*mass*speed=mass*u-mass*v'),('heat','J','heat=mass*(u^2+v^2)/2-(2*mass)*speed^2/2'),('melt','g','melt=heat/latent')],
  'g','g', ['melt','mass*(u^2+v^2)/(2*latent)','mass*(u-v)^2/(4*latent)','mass*(u+v)^2/(2*latent)'],
  ['The joined pellets retain kinetic energy because their total initial momentum is nonzero.','The pellets approach each other, so the relative speed is u + v.','This treats one pellet as fixed rather than sharing momentum between equal masses.'],
  ['Take the initial velocities as +40 m s⁻¹ and −20 m s⁻¹.', 'Conservation of momentum gives the common speed v_f = (u − v)/2.', 'The energy for melting is ½m(u² + v²) − ½(2m)v_f².', 'Dividing this energy by L gives a melted mass of {answer}.'],
  'Heat comes from kinetic energy lost, not from total initial kinetic energy.', 'Find the mass melted.')

# B3: include the vessel, combine two mixtures, and identify experimental biases.
n('B3.1', 'A calorimeter of water equivalent 100 g contains 100 g water at 20 °C. Into it, 100 g water at 80 °C is poured. Neglecting heat loss, the equilibrium temperature in kelvin is',
  [('equiv',100,'g','100 g'),('coldmass',100,'g','100 g'),('cold',20,'°C','20 °C'),('hotmass',100,'g','100 g'),('hot',80,'°C','80 °C')],
  [('final','K','hotmass*(hot-final)=(coldmass+equiv)*(final-cold)')], 'K','K',
  ['final','(hotmass*hot+coldmass*cold)/(hotmass+coldmass)','((hotmass+equiv)*hot+coldmass*cold)/(hotmass+coldmass+equiv)','final-273.15'],
  ['This neglects the heat absorbed by the calorimeter.','This places the calorimeter initially at the hot-water temperature.','This is the Celsius reading expressed incorrectly in kelvin.'],
  ['The calorimeter and cold water together have the heat capacity of 200 g water.', 'Heat balance gives 100(80 − t) = 200(t − 20).', 'Convert the resulting Celsius temperature to kelvin: {answer}.'],
  'Add water equivalent to the water initially in the calorimeter.', 'Find the equilibrium temperature.')

c('B3.2', 'Equal masses of liquids A and B at 20 °C and 80 °C mix to 40 °C. Equal masses of B and C at 20 °C and 80 °C mix to 60 °C. Neglect heat loss. Their specific heats satisfy',
  ['c_A = c_C = 2c_B','c_B = 2c_A = 2c_C','c_A = 2c_B = 4c_C','c_C = 2c_B = 4c_A'],
  ['For the first mixture, c_A(40 − 20) = c_B(80 − 40), so c_A = 2c_B.', 'For the second, c_B(60 − 20) = c_C(80 − 60), so c_C = 2c_B.', 'Combining gives c_A = c_C = 2c_B.'],
  ['This reverses which liquid undergoes the smaller temperature change in each mixture.','The second mixture gives c_C greater than c_B, not smaller.','The first mixture gives c_A greater than c_B, not smaller.'],
  'Infer each capacity ratio from its own heat balance before combining them.', 'Compare the three specific heats.')

c('B3.3', 'A hot metal is added to cold water in a copper calorimeter. Heat loss is negligible, but the calorimeter’s heat capacity is omitted in the calculation. The calculated specific heat of the metal is',
  ['Less than its true value','Greater than its true value','Equal to its true value','Negative'],
  ['The metal supplies heat to both the water and the copper vessel.', 'Omitting the vessel counts too little heat gained for the measured metal temperature fall.', 'The calculated specific heat is less than its true value.'],
  ['The omitted vessel heat reduces the inferred heat released by the metal.','Negligible external heat loss does not remove the vessel’s heat capacity.','The water warms and the metal cools, so the inferred heat capacity remains positive.'],
  'Include every body whose temperature changes in the heat balance.', 'Identify the bias in the calculated specific heat.')

c('B3.4', 'A thin copper calorimeter is surrounded by glass wool. The main purpose of the glass wool is to',
  ['Reduce heat exchange with the surroundings','Make the water and copper reach the same temperature faster','Increase the heat capacity of the copper vessel','Absorb heat released by the water'],
  ['Copper helps the inner vessel reach a uniform temperature.', 'Glass wool is a poor conductor and acts as an insulating jacket.', 'It reduces heat exchange with the surroundings.'],
  ['Thermal contact and copper’s conductivity equalise the inner temperatures.','The jacket is used for insulation, not to increase the measured heat capacity.','Absorbing the sample’s heat would defeat the calorimeter’s isolation.'],
  'The inner vessel conducts well; the outer jacket insulates.', 'Identify the purpose of the outer jacket.')

# B4: endpoint checks before and after sensible heating.
n('B4.1', 'An insulated vessel contains 90 g ice at 0 °C and 120 g water at 40 °C. Take c_water = 4.2 J g⁻¹ K⁻¹ and L = 336 J g⁻¹. The mass of ice left at equilibrium is',
  [('ice',90,'g','90 g'),('water',120,'g','120 g'),('zero',0,'°C','0 °C'),('hot',40,'°C','40 °C'),('cw',4.2,'J g^-1 K^-1','4.2 J g⁻¹ K⁻¹'),('latent',336,'J g^-1','336 J g⁻¹')],
  [('melt','g','melt=water*cw*(hot-zero)/latent'),('left','g','left=ice-melt')], 'g','g', ['left','melt','ice','ice-water*cw*(hot-zero)/(latent+cw*(hot-zero))'],
  ['This is the ice melted rather than the ice remaining.','Warm water releases enough heat to melt part of the ice.','As some ice remains, the melted ice water does not warm to 40 °C.'],
  ['Compare the heat released by water on cooling to 0 °C with that needed to melt all the ice.', 'The available heat melts only part of the ice, so equilibrium is at 0 °C.', 'Remaining ice = 90 g − m_water c_water(40 − 0)/L = {answer}.'],
  'If some ice remains, the final water–ice temperature is 0 °C.', 'Find the mass of ice remaining.')

n('B4.2', 'Ice at −10 °C is added to 200 g water at 40 °C in an insulated vessel. Equilibrium is 10 °C. Given c_ice = 2.1 J g⁻¹ K⁻¹, c_water = 4.2 J g⁻¹ K⁻¹ and L = 336 J g⁻¹, the initial ice mass is',
  [('initial',-10,'°C','−10 °C'),('water',200,'g','200 g'),('hot',40,'°C','40 °C'),('final',10,'°C','10 °C'),('ci',2.1,'J g^-1 K^-1','2.1 J g⁻¹ K⁻¹'),('cw',4.2,'J g^-1 K^-1','4.2 J g⁻¹ K⁻¹'),('latent',336,'J g^-1','336 J g⁻¹'),('zero',0,'°C','')],
  [('mass','g','water*cw*(hot-final)=mass*(ci*(zero-initial)+latent+cw*(final-zero))')], 'g','g',
  ['mass','water*cw*(hot-final)/(latent+cw*(final-zero))','water*cw*(hot-final)/(ci*(zero-initial)+latent)','water*cw*(hot-final)/latent'],
  ['This neglects heating the ice from −10 °C to 0 °C.','This neglects warming the melted ice to 10 °C.','The latent heat alone omits heating before and after fusion.'],
  ['The positive final temperature shows that all the ice melts.', 'Each gram needs heat for warming the ice, melting it, and warming the resulting water.', '200c_water(40 − 10) = m[c_ice × 10 + L + c_water × 10].', 'The initial ice mass is {answer}.'],
  'Account for every stage undergone by the initially cold ice.', 'Find the initial ice mass.')

n('B4.3', 'Steam at 100 °C is passed into 40 g ice at 0 °C until the final temperature is 20 °C. Neglect heat loss. Take L_f = 336 J g⁻¹, L_v = 2268 J g⁻¹ and c_water = 4.2 J g⁻¹ K⁻¹. The steam mass is',
  [('steamtemp',100,'°C','100 °C'),('ice',40,'g','40 g'),('zero',0,'°C','0 °C'),('final',20,'°C','20 °C'),('fusion',336,'J g^-1','336 J g⁻¹'),('vap',2268,'J g^-1','2268 J g⁻¹'),('cw',4.2,'J g^-1 K^-1','4.2 J g⁻¹ K⁻¹')],
  [('mass','g','mass*(vap+cw*(steamtemp-final))=ice*(fusion+cw*(final-zero))')], 'g','g',
  ['mass','ice*(fusion+cw*(final-zero))/vap','ice*fusion/(vap+cw*(steamtemp-final))','ice*(fusion+cw*(final-zero))/(vap-cw*(steamtemp-final))'],
  ['Condensed steam also gives out heat as it cools from 100 °C.','The water formed from the ice must also warm to 20 °C.','Cooling the condensate releases heat, so this term must be added.'],
  ['Steam first condenses, then the condensate cools to the final temperature.', 'The ice melts and its resulting water warms to 20 °C.', 'm_s[L_v + c(100 − 20)] = 40[L_f + c(20 − 0)].', 'The required steam mass is {answer}.'],
  'Both sides of the heat balance can contain a latent stage and a sensible stage.', 'Find the steam mass.')

c('B4.4', 'At 1 atm, 10 g steam at 100 °C mixes with 100 g ice at 0 °C in an insulated vessel. Take L_v = 540 cal g⁻¹, L_f = 80 cal g⁻¹ and c_water = 1 cal g⁻¹ °C⁻¹. The final state is',
  ['Ice and water at 0 °C','Water alone between 0 °C and 100 °C','Water and steam at 100 °C','Ice, water and steam at 0 °C'],
  ['Condensing and cooling all the steam to 0 °C releases 10(540 + 100) = 6400 cal.', 'Melting all the ice would require 100 × 80 = 8000 cal.', 'Only 80 g ice melts, leaving ice and water at 0 °C.'],
  ['There is insufficient energy to melt all the ice.','Even cooling all the condensate to 0 °C cannot melt all the ice.','The stated pressure does not allow all three phases to coexist at 0 °C.'],
  'Check whether all the ice can melt before solving for a liquid temperature.', 'Identify the final phases and temperature.')

# B5: a boiling plateau, pressure, reversible condensation and heating-curve slopes.
n('B5.1', 'A 200 W heater warms 50 g water from 20 °C to 100 °C and then boils away 10 g. Neglect heat loss. Given c = 4.2 J g⁻¹ K⁻¹ and L_v = 2260 J g⁻¹, the total time taken is',
  [('power',200,'W','200 W'),('mass',50,'g','50 g'),('initial',20,'°C','20 °C'),('boil',100,'°C','100 °C'),('vapor',10,'g','10 g'),('cw',4.2,'J g^-1 K^-1','4.2 J g⁻¹ K⁻¹'),('latent',2260,'J g^-1','2260 J g⁻¹')],
  [('time','s','power*time=mass*cw*(boil-initial)+vapor*latent')], 's','s',
  ['time','vapor*latent/power','(mass*cw*(boil-initial)+mass*latent)/power','(mass-vapor)*cw*(boil-initial)/power+vapor*latent/power'],
  ['This includes only the boiling stage.','Only 10 g, not the full initial mass, evaporates.','All 50 g must reach 100 °C before any of the specified boiling occurs.'],
  ['First heat all the water to its boiling point.', 'Then supply latent heat to only the mass boiled away.', 'Pt = mc(100 − 20) + m_vL_v, giving {answer}.'],
  'Use the mass present in each separate heating stage.', 'Find the total heating time.')

c('B5.2', 'Water begins to boil when a flask containing hot water is evacuated. Which explanation is correct?',
  ['The boiling point falls as pressure falls','The boiling point rises as pressure falls','Evacuation supplies the latent heat','Boiling requires the water to reach 100 °C'],
  ['Boiling occurs when the vapour pressure equals the pressure over the liquid.', 'Evacuation lowers that external pressure and hence the boiling point.', 'The hot water can therefore boil below 100 °C.'],
  ['A lower external pressure lowers the boiling point.','Energy for boiling comes from the liquid and its surroundings, not from pressure removal itself.','100 °C is the normal boiling point at 1 atm, not at every pressure.'],
  'Boiling temperature depends on external pressure.', 'Explain boiling on evacuation.')

n('B5.3', 'Steam of mass 7.46 g condenses reversibly at 373 K. If L_v = 2240 J g⁻¹ and ΔS = Q_rev/T, the magnitude of its entropy decrease is',
  [('mass',7.46,'g','7.46 g'),('temp',373,'K','373 K'),('latent',2240,'J g^-1','2240 J g⁻¹')],
  [('entropy','J K^-1','entropy=mass*latent/temp')], 'J K^-1','J K⁻¹',
  ['entropy','mass*latent','mass*latent/(2*temp)','latent/temp'],
  ['This is the heat released, not entropy change.','The temperature division introduces no factor of two.','This omits the condensing mass.'],
  ['Reversible condensation releases latent heat of magnitude mL_v.', 'The steam’s entropy decreases, with magnitude mL_v/T.', 'The magnitude of the entropy decrease is {answer}.'],
  'Use absolute temperature and the heat entering the system for the entropy sign.', 'Find the magnitude of the entropy decrease.')

c('B5.4', 'A pure solid is heated at constant power. The graph shows its temperature. Comparing the solid and liquid portions, its specific heats satisfy',
  ['c_liquid > c_solid','c_liquid < c_solid','c_liquid = c_solid','c_liquid = 0'],
  ['The initial rising segment heats the solid; the later rising segment heats the liquid.', 'At fixed mass and power, the slope is inversely proportional to specific heat.', 'The liquid segment is less steep, so c_liquid > c_solid.'],
  ['The shallower temperature–time slope corresponds to the greater specific heat.','The two rising portions have different slopes.','Zero specific heat is inconsistent with a finite rising temperature segment.'],
  'Plateaux show latent heat; rising slopes compare specific heats.', 'Compare the solid and liquid specific heats.',
  graph(dict(label='t / min',min=0,max=14,ticks=2),dict(label='T / °C',min=0,max=120,ticks=20),[
      dict(id='solid',type='line',**{'from':[0,0],'to':[2,40]},color='ink'),
      dict(id='fusion',type='line',**{'from':[2,40],'to':[6,40]},color='ink'),
      dict(id='liquid',type='line',**{'from':[6,40],'to':[12,100]},color='ink'),
      dict(id='boiling',type='line',**{'from':[12,100],'to':[14,100]},color='ink')]))

# C1: infer conductivity, combine geometric factors, convection and rod position.
n('C1.1', 'A rod with insulated sides conducts 180 J in one minute between ends differing by 45 K. Its length is 30 cm and area is 2 cm². The thermal conductivity is',
  [('heat',180,'J','180 J'),('time',1,'min','one minute'),('difference',45,'K','45 K'),('length',30,'cm','30 cm'),('area',2,'cm^2','2 cm²')],
  [('conductivity','W m^-1 K^-1','heat/time=conductivity*area*difference/length')], 'W m^-1 K^-1','W m⁻¹ K⁻¹',
  ['conductivity','conductivity*60','conductivity/100','conductivity*100'],
  ['This uses heat energy as though it were power, omitting the elapsed time.','This converts cm² with a length conversion instead of an area conversion.','This converts the rod length from centimetres incorrectly.'],
  ['The rate of heat flow is the conducted energy divided by time.', 'Use Q/t = kAΔT/L and solve for k.', 'The thermal conductivity is {answer}.'],
  'Thermal conductivity follows from power, not total transferred heat.', 'Find the thermal conductivity.')

n('C1.2', 'Two cylindrical rods P and Q of the same material connect the same two heat reservoirs. Their radii are 2r and r, and lengths L and 2L, respectively. The ratio of rates of heat flow H_P/H_Q is',
  [('rr',2,'','2r'),('lr',2,'','2L')], [('ratio','','ratio=rr^2*lr')], '', '',
  ['ratio','rr*lr','rr^2/lr','1/(rr^2*lr)'],
  ['Conducting area depends on the square of radius.','A shorter rod conducts faster; the length ratio multiplies here.','This reverses the requested ratio of the two rods.'],
  ['For the same material and end temperatures, H is proportional to r²/L.', 'Thus H_P/H_Q = (2r/r)² × (2L/L).', 'The required ratio is {answer}.'],
  'Apply area and length factors separately in Fourier’s law.', 'Find the heat-flow-rate ratio.')

c('C1.3', 'On a clear night near the coast, the sea remains warmer than the land. The surface breeze due to natural convection blows',
  ['From land towards sea','From sea towards land','Vertically down over the warmer sea','Only if a fan operates'],
  ['Air over the warmer sea is heated, expands and rises.', 'Cooler surface air from the land moves in to replace it.', 'The surface breeze blows from land towards sea.'],
  ['This is the usual daytime surface direction, when the land is warmer.','Warm, less dense air rises over the sea.','Buoyancy can drive natural convection without forced airflow.'],
  'The surface flow replaces air rising over the warmer region.', 'Identify the direction of the surface breeze.')

n('C1.4', 'A uniform rod of length 90 cm has ends at 450 K and 300 K. Its sides are insulated. In steady state, the point at 390 K lies at what distance from the colder end?',
  [('length',90,'cm','90 cm'),('hot',450,'K','450 K'),('cold',300,'K','300 K'),('target',390,'K','390 K')],
  [('distance','cm','distance=length*(target-cold)/(hot-cold)')], 'cm','cm',
  ['distance','length-distance','length/2','length*(target-cold)/target'],
  ['This measures from the hotter end rather than the colder end.','The midpoint is at the average end temperature, not 390 K.','Position depends on the total end-to-end temperature difference, not absolute temperature.'],
  ['A steady temperature profile in a uniform rod is linear.', 'x/L = (390 − 300)/(450 − 300) for x measured from the cold end.', 'The required distance is {answer}.'],
  'Measure both temperature and distance from the same end.', 'Find the distance from the colder end.')

# C2: solve for an unknown material, parallel core and sleeve, insulated ice box.
n('C2.1', 'Insulated rods P and Q of equal area are joined in series. Their lengths are 10 cm and 30 cm. The free ends are at 400 K and 300 K, and the junction at 360 K. If k_P = 120 W m⁻¹ K⁻¹, k_Q is',
  [('lp',10,'cm','10 cm'),('lq',30,'cm','30 cm'),('hot',400,'K','400 K'),('cold',300,'K','300 K'),('junction',360,'K','360 K'),('kp',120,'W m^-1 K^-1','120 W m⁻¹ K⁻¹')],
  [('kq','W m^-1 K^-1','kp*(hot-junction)/lp=kq*(junction-cold)/lq')], 'W m^-1 K^-1','W m⁻¹ K⁻¹',
  ['kq','kp*(hot-junction)/(junction-cold)','kp*lq/lp','kp*(junction-cold)*lq/((hot-junction)*lp)'],
  ['This ignores the unequal rod lengths.','This assumes the temperature drops across the rods are equal.','This reverses the two temperature drops in the equal-rate condition.'],
  ['The same rate of heat flow passes through both rods.', 'k_PA(400 − 360)/L_P = k_QA(360 − 300)/L_Q.', 'Solving gives k_Q = {answer}.'],
  'The more conductive rod need not have the smaller temperature drop if its length differs.', 'Find the conductivity of rod Q.')

c('C2.2', 'A cylindrical core of radius r and conductivity 3k fits inside a coaxial sleeve of outer radius 2r and conductivity k. Both have length L. For heat flowing along their common axis, the equivalent conductivity is',
  ['3k/2','2k','6k/5','3k'],
  ['The core and sleeve conduct in parallel between the same end planes.', 'Their cross-sectional areas are πr² and 3πr².', 'The area-weighted conductivity is (3k × 1 + k × 3)/4 = 3k/2.'],
  ['This averages the conductivities without weighting their unequal areas.','This applies a series resistance calculation to parallel paths.','This assigns the core conductivity to the sleeve as well.'],
  'For axial conduction through a core and sleeve, add kA for the parallel paths.', 'Find the equivalent axial conductivity.')

n('C2.3', 'An ice box has total wall area 1.4 m², wall thickness 7 cm and conductivity 0.025 W m⁻¹ K⁻¹. The inside and outside temperatures are 0 °C and 28 °C. With L_f = 336 J g⁻¹, the ice melted in one day is',
  [('area',1.4,'m^2','1.4 m²'),('thickness',7,'cm','7 cm'),('k',.025,'W m^-1 K^-1','0.025 W m⁻¹ K⁻¹'),('cold',0,'°C','0 °C'),('hot',28,'°C','28 °C'),('latent',336,'J g^-1','336 J g⁻¹'),('time',1,'day','one day')],
  [('mass','kg','mass*latent=k*area*(hot-cold)*time/thickness')], 'kg','kg',
  ['mass','mass/24','mass*100','mass/1000'],
  ['This is the melt over one hour rather than one day.','The wall thickness in centimetres has been converted incorrectly.','This confuses grams and kilograms in the latent-heat conversion.'],
  ['Heat entering through the walls supplies the latent heat of fusion.', 'mL_f = (kAΔT/d)t, using one day for t.', 'The mass of ice melted is {answer}.'],
  'A steady heat leak becomes total latent heat only after multiplying by time.', 'Find the ice melted in one day.')

c('C2.4', 'Two equal-area slabs of thicknesses 2d and d have conductivities k and 3k, respectively. If the temperature difference across the combination is ΔT, the drop across the first slab in steady state is',
  ['6ΔT/7','ΔT/7','2ΔT/3','ΔT/2'],
  ['In series, the common rate of heat flow gives temperature drops proportional to resistances.', 'R₁:R₂ = (2d/kA):(d/3kA) = 6:1.', 'The first slab has a temperature drop of 6ΔT/7.'],
  ['This is the drop across the second slab.','This uses only thicknesses and ignores conductivity.','Equal areas do not make the thermal resistances equal.'],
  'Divide the total temperature drop in the ratio L/(kA).', 'Find the first slab’s temperature drop.')

# C3: networks are shown with the existing general line-and-point drawing tool.
n('C3.1', 'Four identical insulated rods, each of thermal resistance 5 K W⁻¹, meet at O. Their ends A, B, C and D are at 500 K, 400 K, 300 K and 200 K. The steady rate of heat flow from O to D is',
  [('resistance',5,'K W^-1','5 K W⁻¹'),('ta',500,'K','500 K'),('tb',400,'K','400 K'),('tc',300,'K','300 K'),('td',200,'K','200 K')],
  [('junction','K','junction=(ta+tb+tc+td)/4'),('rate','W','rate=(junction-td)/resistance')], 'W','W',
  ['rate','(ta-td)/resistance','(tc-td)/resistance','(junction-td)/(4*resistance)'],
  ['The rod OD begins at the junction temperature, not the hottest reservoir temperature.','The junction is not held at the temperature of end C.','The four rods are not a single series chain.'],
  ['At O, the sum of rates of heat flow into the junction is zero.', 'Equal resistances give T_O = (500 + 400 + 300 + 200)/4.', 'The rate through OD is (T_O − 200)/R = {answer}.'],
  'First balance all junction flows, then use the temperature drop across the requested arm.', 'Find the rate of heat flow from O to D.',
  fig=diagram([('O',[0,0],'ne'),('A',[-2,0],'w'),('B',[0,2],'n'),('C',[2,0],'e'),('D',[0,-2],'s')],[('A','O'),('B','O'),('C','O'),('D','O')]))

c('C3.2', 'Five rods of equal thermal resistance form square ABCD and diagonal BD, as shown. A and B are maintained at different temperatures. If the rate of heat flow through AB is H, its magnitude through BD in steady state is',
  ['2H/5','H/5','H/2','Zero'],
  ['The direct branch AB is in parallel with the rest of the network.', 'Between D and B, rod DB of resistance R is parallel to DCB of resistance 2R, giving 2R/3.', 'Branch ADB therefore has resistance R + 2R/3 = 5R/3; its rate is 3H/5.', 'Two-thirds of that rate passes through DB, giving 2H/5.'],
  ['This is the rate through the two-rod path DCB.','The diagonal changes the division of temperature drops.','The fixed-temperature vertices are adjacent, so B and D are not symmetry-equivalent.'],
  'Check which vertices are held fixed before using a symmetry argument.', 'Find the rate of heat flow through the diagonal.',
  diagram([('A',[-2,2],'nw'),('B',[2,2],'ne'),('C',[2,-2],'se'),('D',[-2,-2],'sw')],[('A','B'),('B','C'),('C','D'),('D','A'),('B','D')]))

c('C3.3', 'In the figure, each rod has thermal resistance R. The solid paths AB and ACB carry total heat at rate H between fixed-temperature ends A and B. Two more rods AD and DB are added. The new total rate is',
  ['4H/3','3H/4','2H','3H/2'],
  ['Initially R is parallel to 2R, so the total conductance is 3/(2R).', 'The added two-rod branch contributes conductance 1/(2R).', 'The new-to-old conductance ratio is [2/R]/[3/(2R)] = 4/3; the new rate is 4H/3.'],
  ['This reverses the conductance ratio.','The added branch has two rods in series and does not double the initial conductance.','This counts only two initial rods rather than the full parallel network.'],
  'Adding a path adds conductance while the end temperatures stay fixed.', 'Find the total rate after adding the branch.',
  diagram([('A',[-2,0],'w'),('B',[2,0],'e'),('C',[0,2],'n'),('D',[0,-2],'s')],[('A','B'),('A','C'),('C','B'),('A','D'),('D','B')]))
for line in items['C3.3']['figure']['params']['lines'][-2:]: line['dashed']=True
items['C3.3']['figure']['caption']='Thermal network: dashed rods are added'

c('C3.4', 'A conductor with insulated sides becomes narrower towards its cold end. Its conductivity is constant. In steady state, the magnitude of the temperature gradient towards the cold end',
  ['Increases','Decreases','Remains constant','Becomes zero'],
  ['The rate of heat flow is the same across every section.', 'Fourier’s law gives |dT/dx| = H/[kA(x)].', 'As the area decreases towards the cold end, the gradient magnitude increases.'],
  ['A smaller area requires a larger gradient to carry the same heat per second.','A constant gradient would require constant cross-sectional area.','A zero gradient cannot carry a nonzero rate of heat flow through finite conductivity.'],
  'Constant rate of heat flow does not mean constant temperature gradient.', 'Determine how the temperature gradient changes.')

# C4: change the integration geometry and infer a midpoint rather than repeat a law.
c('C4.1', 'An insulated rod of length L and area A has conductivity k(x) = k₀/(1 + x/L), measured from its hot end. For end temperature difference ΔT, its steady rate of heat flow is',
  ['2k₀AΔT/(3L)','3k₀AΔT/(2L)','k₀AΔT/(L ln 2)','k₀AΔT/(2L)'],
  ['Add the resistances of thin elements in series: dR = dx/[Ak(x)].', 'R = (1/Ak₀)∫₀ᴸ(1 + x/L)dx = 3L/(2Ak₀).', 'Therefore H = ΔT/R = 2k₀AΔT/(3L).'],
  ['This interchanges resistance and conductance factors.','This integrates k rather than 1/k along the rod.','This uses the cold-end conductivity for the entire rod.'],
  'Spatially varying conductivity enters the integral of 1/k(x).', 'Find the steady rate of heat flow.')

c('C4.2', 'A long cylindrical pipe of radius a is covered by insulation up to radius 3a. The insulation has conductivity k and length L. Neglecting end losses, its radial thermal resistance is',
  ['ln 3/(2πkL)','1/(πkL)','ln 3/(4πkL)','2/(3πkL)'],
  ['At radius r the area for radial flow is 2πrL.', 'An element has resistance dr/(2πkLr).', 'Integrating from a to 3a gives R = ln 3/(2πkL).'],
  ['This holds the conducting area at its inner-radius value.','This introduces an extra factor two in the cylindrical area.','This replaces the changing radius by an arithmetic mean instead of integrating.'],
  'Radial cylindrical conduction involves the area 2πrL at each radius.', 'Find the radial thermal resistance.')

n('C4.3', 'A pond initially has 3 cm of ice. With its upper surface at a constant temperature below freezing, the thickness reaches 5 cm in 8 h. If freezing is controlled by conduction through the ice, its thickness after another 12 h is',
  [('initial',3,'cm','3 cm'),('middle',5,'cm','5 cm'),('time1',8,'h','8 h'),('time2',12,'h','12 h')],
  [('final','cm','(final^2-middle^2)/(middle^2-initial^2)=time2/time1')], 'cm','cm',
  ['final','middle+(middle-initial)*time2/time1','sqrt(middle^2+(middle^2-initial^2)*(time1+time2)/time1)','middle*sqrt(time2/time1)'],
  ['This assumes a constant ice-growth speed rather than a rate decreasing with thickness.','The 12 h is measured after the layer reaches 5 cm; it is not another 20 h.','The growth law applies to differences of squared thicknesses, including the initial ice.'],
  ['The conducted heat per unit area is kΔT/x, while freezing releases ρL_f dx/dt.', 'Equating and integrating gives x² − x₀² proportional to elapsed time.', '(x² − 5²)/(5² − 3²) = 12/8.', 'The final ice thickness is {answer}.'],
  'Use differences of squared thicknesses for each elapsed time interval.', 'Find the final ice thickness.')

c('C4.4', 'The conductivity of a uniform rod is proportional to its absolute temperature. Its ends are at T₀ and 3T₀ and its sides are insulated. The steady temperature at its midpoint is',
  ['√5 T₀','2T₀','√3 T₀','5T₀/2'],
  ['For k = aT, the constant rate H = −AaT dT/dx makes T² linear in x.', 'At the midpoint, T_m² = [T₀² + (3T₀)²]/2 = 5T₀².', 'The midpoint temperature is √5 T₀.'],
  ['This assumes a linear temperature profile, appropriate to constant conductivity.','This uses a geometric mean instead of averaging the squares.','This averages the squared temperatures without taking the correct square root.'],
  'When k is proportional to T, interpolate T² rather than T.', 'Find the midpoint temperature.')

# D2: infer emissivity, combine scalings, change the enclosure, identify dimensions.
n('D2.1', 'A surface of area 20 cm² at 1000 K emits 48 W of thermal radiation. Taking σ = 6 × 10⁻⁸ W m⁻² K⁻⁴, its emissivity is',
  [('area',20,'cm^2','20 cm²'),('temp',1000,'K','1000 K'),('power',48,'W','48 W'),('sigma',6e-8,'W m^-2 K^-4','6 × 10⁻⁸ W m⁻² K⁻⁴')],
  [('emissivity','','power=emissivity*sigma*area*temp^4')], '', '',
  ['emissivity','1-emissivity','2*emissivity','emissivity/2'],
  ['This gives the reflected fraction for an opaque surface, not its emissivity.','The stated emitting area must not be halved.','The stated area already includes the entire emitting surface.'],
  ['Use the total emitted power P = eσAT⁴.', 'Rearrange to e = P/(σAT⁴), with area in m².', 'The emissivity is {answer}.'],
  'Emissivity is a dimensionless ratio of actual to blackbody emission.', 'Find the emissivity.')

c('D2.2', 'A sphere emits power P. Another sphere has twice its radius, twice its emissivity and half its absolute temperature. The power emitted by the second sphere is',
  ['P/2','2P','P/4','P/8'],
  ['Emission scales as e r²T⁴.', 'The power ratio is 2 × 2² × (1/2)⁴ = 1/2.', 'The second sphere emits P/2.'],
  ['This uses a temperature-squared dependence instead of the fourth power.','This includes the area factor but omits the changed emissivity.','This includes emissivity and temperature but omits the changed area.'],
  'Combine emissivity, surface area and the fourth power of absolute temperature.', 'Find the emitted power of the second sphere.')

n('D2.3', 'A body maintained at 800 K loses 34 W by radiation in a black enclosure at 200 K. If the enclosure is heated to 400 K, the new net rate of radiative heat loss is',
  [('bodytemp',800,'K','800 K'),('power',34,'W','34 W'),('oldroom',200,'K','200 K'),('newroom',400,'K','400 K')],
  [('newpower','W','newpower/power=(bodytemp^4-newroom^4)/(bodytemp^4-oldroom^4)')], 'W','W',
  ['newpower','power','power*(bodytemp-newroom)/(bodytemp-oldroom)','power*((bodytemp-newroom)/(bodytemp-oldroom))^4'],
  ['This ignores the increased radiation absorbed from the enclosure.','This uses a linear temperature-difference law over a large range.','Net radiation depends on a difference of fourth powers, not the fourth power of a difference.'],
  ['Net loss equals emitted power minus absorbed enclosure radiation.', 'For unchanged body temperature, area and emissivity, P₂/P₁ = (800⁴ − 400⁴)/(800⁴ − 200⁴).', 'The new net heat-loss rate is {answer}.'],
  'Change the enclosure temperature in the absorbed-radiation term.', 'Find the new net radiative heat-loss rate.')

c('D2.4', 'The dimensions of the Stefan–Boltzmann constant are (Θ denotes temperature)',
  ['[M T⁻³ Θ⁻⁴]','[M L⁻² T⁻³ Θ⁻⁴]','[M T⁻² Θ⁻⁴]','[M T⁻³ Θ⁴]'],
  ['From P = σAT⁴, [σ] = [power]/([area][temperature]⁴).', '[Power] = M L² T⁻³ and [area] = L².', 'Hence [σ] = [M T⁻³ Θ⁻⁴].'],
  ['The L² in power cancels the area dimension.','This uses energy rather than power in the numerator.','The fourth power of temperature belongs in the denominator.'],
  'The SI unit W m⁻² K⁻⁴ has dimensions M T⁻³ Θ⁻⁴.', 'Identify the dimensions of the Stefan–Boltzmann constant.')

# D3: infer stellar temperature, a two-sided disc, two shields, a powered inner shell.
n('D3.1', 'Two blackbody stars of equal radius give equal irradiance at a detector. Their distances from it are d and 4d. If the nearer star is at 3500 K, the surface temperature of the farther star is',
  [('distancefactor',4,'','4d'),('near',3500,'K','3500 K')],
  [('far','K','far^4/distancefactor^2=near^4')], 'K','K',
  ['far','near*distancefactor','near/distancefactor','near'],
  ['This equates the distance factor directly to the temperature factor.','A farther star must be hotter, not cooler, to give equal irradiance at equal radius.','Equal observed irradiances do not imply equal surface temperatures at different distances.'],
  ['At equal stellar radius, irradiance is proportional to T⁴/d².', 'Equal irradiances require T_far⁴/(4d)² = T_near⁴/d².', 'The farther star’s temperature is {answer}.'],
  'Observed flux includes inverse-square dilution as well as source temperature.', 'Find the farther star’s surface temperature.')

c('D3.2', 'A thin black disc in cold space receives a parallel beam of irradiance S normally on one face. Both faces radiate at the same temperature. Its equilibrium temperature is',
  ['[S/(2σ)]¹ᐟ⁴','[S/σ]¹ᐟ⁴','[S/(4σ)]¹ᐟ⁴','[2S/σ]¹ᐟ⁴'],
  ['If one face has area A, the disc absorbs power SA.', 'Both faces emit, giving total emitted power 2AσT⁴.', 'Balance gives T = [S/(2σ)]¹ᐟ⁴.'],
  ['This counts emission from only one face.','The factor four is appropriate to a uniformly emitting sphere, not this disc.','The two emitting faces reduce the equilibrium temperature rather than increase it.'],
  'Distinguish the illuminated area from the total emitting area.', 'Find the disc’s equilibrium temperature.')

c('D3.3', 'Two thin black shields are placed between large parallel black plates maintained at T and 0 K. After radiative equilibrium is reached, the temperature of the shield nearer the hot plate is',
  ['(2/3)¹ᐟ⁴ T','(1/3)¹ᐟ⁴ T','(1/2)¹ᐟ⁴ T','(2/3)T'],
  ['The same net rate of radiation passes through all three gaps.', 'Writing the shield temperatures as T₁ and T₂ gives T⁴ − T₁⁴ = T₁⁴ − T₂⁴ = T₂⁴.', 'Thus T₁⁴ = 2T⁴/3, and the hotter shield is at (2/3)¹ᐟ⁴ T.'],
  ['This is the temperature of the shield nearer the cold plate.','This is the equilibrium temperature for a single shield.','The equally divided quantity is the fourth power of temperature, not temperature itself.'],
  'Equal black shields divide the total fourth-power temperature drop equally among gaps.', 'Find the temperature of the hotter shield.')

c('D3.4', 'A black spherical heater of radius a releases constant power P inside a concentric thin black shell of radius 2a. The shell radiates into space at 0 K. The heater’s equilibrium temperature is',
  ['[5P/(16πa²σ)]¹ᐟ⁴','[P/(4πa²σ)]¹ᐟ⁴','[P/(16πa²σ)]¹ᐟ⁴','[5P/(4πa²σ)]¹ᐟ⁴'],
  ['At equilibrium the outer shell emits P to space, so its temperature θ satisfies 16πa²σθ⁴ = P.', 'The heater receives radiation from the shell: P = 4πa²σ(T⁴ − θ⁴).', 'Therefore T⁴ = P/(4πa²σ) + P/(16πa²σ).', 'The heater temperature is [5P/(16πa²σ)]¹ᐟ⁴.'],
  ['This neglects radiation returned to the heater by the outer shell.','This is the outer shell temperature, not the heater temperature.','The outer shell’s area is four times the heater’s area.'],
  'Use the outer energy balance and the inner net-exchange balance together.', 'Find the heater’s equilibrium temperature.')

# E1: infer radii, connect peak shift to total power and compare complete spectra.
n('E1.1', 'Two blackbody stars P and Q have equal total luminosities. Their peak wavelengths are 480 nm and 960 nm, respectively. The ratio of their radii R_P/R_Q is',
  [('lp',480,'nm','480 nm'),('lq',960,'nm','960 nm')],
  [('ratio','','ratio=(lp/lq)^2')], '', '', ['ratio','lp/lq','(lq/lp)^2','(lq/lp)^4'],
  ['This uses only the temperature ratio and omits the squared radius in luminosity.','This reverses the radius ratio; the hotter star needs a smaller area for the same luminosity.','The fourth power of temperature balances the square of radius.'],
  ['Wien’s law gives T_P/T_Q = λ_Q/λ_P.', 'Equal luminosities require R_P²T_P⁴ = R_Q²T_Q⁴.', 'Hence R_P/R_Q = (λ_P/λ_Q)² = {answer}.'],
  'At equal luminosity, stellar radius varies inversely as temperature squared.', 'Find the ratio of stellar radii.')

n('E1.2', 'A black body is heated until its peak wavelength becomes half its initial value. The area under its spectral emissive-power versus wavelength curve increases by a factor of',
  [('waveratio','1/2','','half')], [('factor','','factor=1/waveratio^4')], '', '',
  ['factor','1/waveratio^5','1/waveratio^3','1/waveratio'],
  ['The fifth power describes the peak height of a wavelength spectrum, not its integral.','Total emission follows the fourth power of temperature.','This gives only the temperature factor, not the total-emission factor.'],
  ['Wien’s law makes the absolute temperature double when the peak wavelength halves.', 'The area under the spectrum is total emission per unit area, proportional to T⁴.', 'The required factor is {answer}.'],
  'Peak position, peak height and total spectral area are different quantities.', 'Find the factor by which the spectral area increases.')

import math
# Keep both spectral curves visible on a common scale without temperature labels.
spectra=[]
for name,beta,color in [('P',4.5,'ink'),('Q',3,'a')]:
    spectrum=lambda x:100/(x**5*math.expm1(beta/x))
    peakx=max([.1+i*.002 for i in range(1450)],key=spectrum)
    peaky=spectrum(peakx)
    spectra.extend([dict(id=name,type='curve',fn=f'100/(x^5*(exp({beta}/x)-1))',**{'from':.1,'to':3},color=color),
                    dict(id='label'+name,type='text',at=[peakx+.15,peaky+.7],text=name)])
c('E1.3', 'Blackbody spectra P and Q are shown on the same scale. If E denotes total emission per unit area, which relation is correct?',
  ['T_P < T_Q; E_P < E_Q','T_P < T_Q; E_P > E_Q','T_P > T_Q; E_P < E_Q','T_P > T_Q; E_P > E_Q'],
  ['The spectrum Q peaks at a shorter wavelength than P.', 'Wien’s law therefore gives T_Q > T_P.', 'Total emission per unit area follows σT⁴, so T_P < T_Q and E_P < E_Q.'],
  ['The hotter black body has a greater total emission per unit area.','This reverses the temperature ordering and contradicts the spectral areas.','The shorter-wavelength peak belongs to the hotter body Q.'],
  'Use peak position for temperature and the full spectral area for total emission.', 'Compare the temperatures and total emissions.',
  graph(dict(label='λ / μm',min=0,max=3,ticks=.5),dict(label='Spectral emission / arb. units',min=0,max=12,ticks=2),spectra))

n('E1.4', 'The peak wavelength of a black body at 127 °C is 8 μm. When its temperature rises to 527 °C, the peak wavelength is approximately',
  [('initial',127,'°C','127 °C'),('wave',8,'um','8 μm'),('final',527,'°C','527 °C')],
  [('newwave','um','newwave=wave*initial/final')], 'um','μm',
  ['newwave','wave*final/initial','wave','wave*initial/(2*final)'],
  ['Wien’s law makes peak wavelength decrease as absolute temperature increases.','The peak shifts when temperature changes.','The temperature ratio already accounts for the full change.'],
  ['Use absolute temperatures in Wien’s law λ_mT = constant.', 'The two temperatures are approximately 400 K and 800 K.', 'The new peak wavelength is {answer}.'],
  'Convert Celsius readings to kelvin before forming temperature ratios.', 'Find the new peak wavelength.')

# E2: infer the room temperature, multiple half-lives, unequal graph masses.
n('E2.1', 'A body obeying Newton’s law cools from 50 °C to 42 °C in 5 min and to 38 °C in the next 5 min. The room temperature in kelvin is',
  [('first',50,'°C','50 °C'),('second',42,'°C','42 °C'),('third',38,'°C','38 °C')],
  [('room','K','(second-room)^2=(first-room)*(third-room)')], 'K','K',
  ['room','(first+third)/2','first','room-273.15'],
  ['This averages body temperatures instead of using equal fractional decreases in excess temperature.','The initial body temperature is not the room temperature.','This gives the Celsius room reading rather than its kelvin value.'],
  ['Equal time intervals multiply the temperature excess by the same factor.', '(42 − t_room)/(50 − t_room) = (38 − t_room)/(42 − t_room).', 'Solving for the room temperature and expressing it in kelvin gives {answer}.'],
  'Successive temperature drops shrink as the body approaches room temperature.', 'Find the room temperature.')

n('E2.2', 'A body in a room at 310 K cools from 350 K to 330 K in 6 min. If it obeys Newton’s law, the time to cool from 350 K to 315 K is',
  [('room',310,'K','310 K'),('initial',350,'K','350 K'),('middle',330,'K','330 K'),('time',6,'min','6 min'),('target',315,'K','315 K')],
  [('total','min','total=time*ln((initial-room)/(target-room))/ln((initial-room)/(middle-room))')], 'min','min',
  ['total','time*(initial-target)/(initial-middle)','2*time','time*(initial-room)/(target-room)'],
  ['This assumes a constant temperature-fall rate throughout cooling.','Reaching 315 K requires three halvings of the excess, not two.','This treats the excess ratio as a linear time factor rather than taking its logarithm.'],
  ['The first interval halves the temperature excess from 40 K to 20 K.', 'Reaching 315 K means reducing the excess from 40 K to 5 K: three halvings.', 'The required time is {answer}.'],
  'Equal fractional reductions of temperature excess take equal times.', 'Find the cooling time to 315 K.')

c('E2.3', 'Bodies P and Q of masses m and 2m obey Newton’s law with the same heat-loss coefficient. Their logarithmic cooling plots are shown, with θ the temperature excess. Their specific heats satisfy',
  ['c_P = 3c_Q','c_Q = 3c_P','2c_P = 3c_Q','c_P = 2c_Q'],
  ['For Newton cooling, the magnitude of the logarithmic slope is h/(mc).', 'The graph gives slope magnitudes 0.2 min⁻¹ for P and 0.3 min⁻¹ for Q.', 'Thus c_P/c_Q = (2m × 0.3)/(m × 0.2) = 3, so c_P = 3c_Q.'],
  ['This reverses the relation between cooling slope and heat capacity.','This uses the slope ratio but ignores the mass ratio.','This uses only the masses and ignores the different cooling slopes.'],
  'A logarithmic cooling slope measures the reciprocal of total heat capacity.', 'Compare the specific heats.',
  graph(dict(label='t / min',min=0,max=6,ticks=1),dict(label='ln(θ / K)',min=0,max=5,ticks=1),[
      dict(id='P',type='line',**{'from':[0,4],'to':[5,3]},label='P',color='ink'),
      dict(id='Q',type='line',**{'from':[0,4],'to':[5,2.5]},label='Q',color='a')]))

n('E2.4', 'A liquid cools from 52 °C to 50 °C in 2 min and from 42 °C to 40 °C in 3 min. Using the mean-temperature approximation to Newton’s law, the room temperature in kelvin is',
  [('a',52,'°C','52 °C'),('b',50,'°C','50 °C'),('time1',2,'min','2 min'),('c',42,'°C','42 °C'),('d',40,'°C','40 °C'),('time2',3,'min','3 min')],
  [('room','K','((a-b)/time1)/((c-d)/time2)=((a+b)/2-room)/((c+d)/2-room)')], 'K','K',
  ['room','((a+b)*time2-(c+d)*time1)/(2*(time2-time1))','(a+b+c+d)/4','room-273.15'],
  ['This reverses the cooling-time ratio when comparing the two mean excesses.','This averages the liquid temperatures instead of finding the surroundings temperature.','This is the Celsius reading, not the room temperature in kelvin.'],
  ['Replace each short interval by its mean temperature: 51 °C and 41 °C.', 'The equal 2 °C falls give 2(51 − t_room) = 3(41 − t_room).', 'The room temperature, expressed in kelvin, is {answer}.'],
  'For a fixed short temperature fall, time is inversely proportional to mean excess.', 'Find the room temperature using mean temperatures.')

# E3: volume redistribution, ambient-temperature scaling and full radiative cooling.
c('E3.1', 'A metal sphere is recast into eight equal spheres. At the same temperature in the same evacuated enclosure, with unchanged surface finish, their total radiated power and each small sphere’s cooling rate, compared with the original sphere, are, respectively,',
  ['Doubled, doubled','Doubled, unchanged','Halved, doubled','Quadrupled, doubled'],
  ['Each small sphere has half the original radius and one-eighth its mass.', 'Their combined area is 8 × (1/2)² = 2 times the original area, so total power doubles.', 'Each has one-quarter the original power but one-eighth the heat capacity, so its cooling rate doubles.'],
  ['Each small sphere’s heat capacity falls faster than its emitting area.','The combined surface area increases when one sphere becomes eight.','The area of each sphere falls to one-quarter, so eight spheres give twice the total area.'],
  'Cooling rate depends on surface area divided by heat capacity.', 'Compare total power and the cooling rate of each small sphere.')

c('E3.2', 'A body cools only by radiation, at rate r when slightly hotter than an enclosure at T₀. In an enclosure at 2T₀, with the same small temperature excess, its approximate cooling rate is',
  ['8r','2r','4r','16r'],
  ['For small excess θ, (T₀ + θ)⁴ − T₀⁴ ≈ 4T₀³θ.', 'Area, emissivity, heat capacity and θ are unchanged, so cooling rate is proportional to T₀³.', 'Doubling the enclosure temperature makes the rate 8r.'],
  ['This assumes the linearised coefficient is proportional to enclosure temperature.','The linearised coefficient involves the cube, not square, of enclosure temperature.','The fourth-power factor applies to emission into cold space, not the small-excess coefficient.'],
  'The radiative Newton-cooling coefficient depends on the cube of ambient absolute temperature.', 'Find the cooling rate in the hotter enclosure.')

c('E3.3', 'A black body of constant heat capacity cools by radiation into space at 0 K. It takes time t to cool from T to T/2. The total time to cool from T to T/3 is',
  ['26t/7','19t/7','3t/2','8t/27'],
  ['Write C dT/dt = −σAT⁴ and separate variables.', 'The elapsed time is proportional to 1/T_final³ − 1/T_initial³.', 'The ratio of the two requested times is (3³ − 1)/(2³ − 1) = 26/7.', 'The total time to reach T/3 is 26t/7.'],
  ['This is only the additional time from T/2 to T/3.','Radiative cooling does not give time proportional to the inverse temperature alone.','This applies an initial-temperature scaling to the wrong pair of endpoints.'],
  'For radiation into 0 K, compare differences of inverse cubes of temperature.', 'Find the total time to cool to T/3.')

n('E3.4', 'A solid sphere and a thin spherical shell have the same outer radius R, material and surface finish. The shell’s wall thickness is R/60. At the same temperature in an evacuated enclosure, the ratio of shell to solid cooling rates is approximately',
  [('divisor',60,'','R/60')], [('ratio','','ratio=divisor/3')], '', '',
  ['ratio','divisor','1/ratio','1'],
  ['This compares radius with thickness without the factor three in the solid sphere volume.','This reverses the ratio of heat capacities and hence the cooling rates.','Equal outer areas give equal net heat loss, but the heat capacities differ.'],
  ['The equal outer areas and temperatures give equal net radiative powers.', 'The solid volume is 4πR³/3; the thin shell volume is approximately 4πR²(R/60).', 'The shell has one-twentieth the heat capacity and therefore cools faster.', 'The shell-to-solid cooling-rate ratio is {answer}.'],
  'At equal heat-loss power, the smaller heat capacity gives the larger temperature-fall rate.', 'Find the shell-to-solid cooling-rate ratio.')

if __name__ == '__main__':
    for level in sorted({k.split('.')[0] for k in items}):
        (D/'drafts'/f'{level}-s2.json').write_text(json.dumps(
            {'items':[it for code,it in items.items() if code.startswith(level+'.')]}, ensure_ascii=False, indent=2)+'\n')
