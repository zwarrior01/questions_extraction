"""Reproducible original draft data; numerical results are evaluated by SymPy, then independently checked by qf's plan engine."""
import json,pathlib,sys,sympy as sp
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[3]/"wordless"))
from wsp.units import convert_value
D=pathlib.Path(__file__).parent
tree=json.loads((D/'pattern_tree.json').read_text());V={v['code']:v for m in tree['models'] for l in m['levels'] for v in l['variants']};items={}
SUPER=str.maketrans('-0123456789','⁻⁰¹²³⁴⁵⁶⁷⁸⁹')
def fmt(value):
 value=float(value)
 if value and (abs(value)<.001 or abs(value)>=1e5):
  s=f'{value:.2e}';a,b=s.split('e');return f'{a.rstrip("0").rstrip(".")} × 10{str(int(b)).translate(SUPER)}'
 s=f'{value:.3g}'
 return format(float(s),'f').rstrip('0').rstrip('.') if 'e' in s else s
def base(code,q,opts,lines,why,remember,fig=None):
 v=V[code];assert len(opts)==4 and len(why)==3 and 2<=len(lines)<=5
 # Cycle original key positions; finalizer shuffles ordinary MCQs again.
 pos=(list(V).index(code)*3+1)%4
 pairs=[(opts[0],None)]+list(zip(opts[1:],why));pairs=pairs[-pos:]+pairs[:-pos] if pos else pairs
 a=next(i+1 for i,(_,w) in enumerate(pairs) if w is None)
 result=dict(variant=code,question=q,options=[p[0] for p in pairs],answer=a,nature=v['nature'],difficulty=v['difficulty'],figure=fig,explanation=lines,distractors={str(i+1):w for i,(_,w) in enumerate(pairs) if w is not None},chunk_ids=v['chunk_ids'],plan=None,solution=dict(title=v['name'],ask=q.split('?')[0]+'?' if len(q)<100 else 'Determine the requested '+v['name'].lower()+'.',plan=lines[0],steps=[dict(title=f'Step {i+1}',lines=[s]) for i,s in enumerate(lines)],mistake=why[0],remember=remember))
 items[code]=result;return result,pairs

def c(code,q,opts,lines,why,remember,fig=None):return base(code,q,opts,lines,why,remember,fig)[0]
def n(code,q,giv,steps,findunit,opts_expr,why,lines,remember,mode='si',fig=None):
 # giv entries: id, printed value, unit, literal quote. All calculations use the declared equations.
 quantities=[dict(id=k,symbol=k,value=str(val),unit=unit,quote=quote,role='given') for k,val,unit,quote in giv]
 vals={k:sp.sympify(str(val)) for k,val,_,_ in giv}
 for k,val,unit,quote in giv:
  if unit=='%': vals[k]=vals[k]/100
  if unit=='kW': vals[k]=sp.Rational(str(convert_value(vals[k],unit,'W')))
  if unit=='°C': vals[k]=sp.Rational(str(round(convert_value(vals[k],unit,'K'),8)))
 ss=[]
 for i,(k,unit,eq,law) in enumerate(steps):
  role='find' if i==len(steps)-1 else 'intermediate'
  quantities.append(dict(id=k,symbol=k,unit=unit,role=role,**({'quote':q[q.rfind('.')+1:].strip() or q} if role=='find' else {})))
  symbols={x:sp.Symbol(x) for x in list(vals)+[k]}
  left,right=eq.split('=');expr=sp.sympify(left.replace('^','**'),locals=symbols)-sp.sympify(right.replace('^','**'),locals=symbols)
  roots=sp.solve(expr.subs({symbols[x]:v for x,v in vals.items()}),symbols[k]);positive=[x for x in roots if x.is_real and x>=0];ans=positive[0] if positive else roots[0]
  vals[k]=ans;ss.append(dict(find=k,equation=eq,law=law))
 
 for quant in quantities:
  if quant['role']=='given' and quant['id'] in ('tlo','thi','zero') and quant.get('quote') in ('ice point','steam point','ice'):
   quant['role']='constant';quant.pop('quote',None)
 output=steps[-1][0];number=fmt(vals[output]);unit_display=findunit[1]
 opts=[fmt(sp.sympify(ex.replace('^','**'),locals=vals))+((' '+unit_display) if unit_display else '') for ex in opts_expr]
 correct=number+((' '+unit_display) if unit_display else '')
 assert opts[0]==correct,(code,opts,correct)
 lines=[s.replace('{answer}',correct) for s in lines]
 it,pairs=base(code,q,opts,lines,why,remember,fig)
 optionvals={opt:str(float(sp.sympify(ex.replace('^','**'),locals=vals))) for opt,ex in zip(opts,opts_expr)}
 # The machine sees exactly the same three-significant-figure values as the student.
 def plain(opt):
  raw=opt.removesuffix(' '+unit_display) if unit_display else opt
  if ' × 10' in raw:
   a,b=raw.split(' × 10');return a+'e'+b.translate(str.maketrans('⁻⁰¹²³⁴⁵⁶⁷⁸⁹','-0123456789'))
  return raw
 it['plan']=dict(schema='wsp-1',id='physics_thermal_properties_of_matter-'+code,subject='physics',question=q,unit_mode=('si' if any(g[2]=='°C' for g in giv) else mode),quantities=quantities,steps=ss,figure=None,options=[dict(label=chr(97+i),value=plain(opt),unit=findunit[0]) for i,(opt,_) in enumerate(pairs)],answer_for_options=output)
 return it

def graph(x,y,items):return dict(fig='graph',params=dict(x=x,y=y,items=items),caption='Given data')
# A — calibration, expansion and thermal constraints.
n('A1.1','A linear thermometer reads −12 at the ice point and 148 at the steam point. Its reading in a bath is 52. What is the bath temperature in K?',
 [('lo',-12,'','−12'),('hi',148,'','148'),('r',52,'','52'),('tlo',273.15,'K','ice point'),('thi',373.15,'K','steam point')],
 [('T','K','(T-tlo)/(thi-tlo)=(r-lo)/(hi-lo)','linear calibration')],('K','K'),['T','r+tlo','thi-T+tlo','T-tlo'],
 ['Adding 273.15 directly to the faulty reading treats it as a Celsius reading.','This uses the complementary fraction of the calibration interval.','This is the Celsius reading, not the requested absolute temperature.'],
 ['Compare fractions of the interval between the two fixed points.','(T − 273.15)/(373.15 − 273.15) = (52 + 12)/(148 + 12).','The bath temperature is {answer}.'],'Calibrate the origin and the interval size separately.',mode='as_given')
c('A1.2','The graph shows calibration points of a linear temperature scale X against Celsius temperature. Which description correctly converts a temperature rise from Celsius degrees to X divisions?',
 ['Multiply the rise by 2','Divide the rise by 2','Add 20 to the rise','Multiply by 2 and then add 20'],
 ['Use the slope between the two calibration points.','The slope is (100 − 20)/(40 − 0) = 2 divisions per Celsius degree.','An interval has no zero offset: multiply the rise by 2.'],
 ['This uses the reciprocal slope.','The intercept affects readings, not temperature differences.','Adding the intercept twice counts the origin in a temperature difference.'],'Scale offsets cancel when taking differences.',graph(dict(label='θ / °C',min=0,max=50,ticks=10),dict(label='X / divisions',min=0,max=120,ticks=20),[{'id':'calibration','type':'line','from':[0,20],'to':[40,100],'color':'ink'},{'id':'p','type':'point','at':[0,20]},{'id':'q','type':'point','at':[40,100]}]))
c('A1.3','A fixed amount of dilute gas is sealed in a rigid bulb. Its pressure is plotted against Celsius temperature and extrapolated. Which conclusion about the straight line is correct?',
 ['Its temperature-axis intercept is absolute zero','It passes through the Celsius origin','Its slope is independent of the gas amount','Its pressure becomes negative in a physically attainable equilibrium state'],
 ['At fixed amount and volume, the ideal-gas equation gives P = nRT/V.','Absolute temperature vanishes at −273.15 °C in the extrapolated ideal relation.','The temperature-axis intercept is absolute zero.'],
 ['At 0 °C the absolute temperature and the pressure are positive.','The slope nR/V depends on the amount and volume.','The extrapolation does not establish physically attainable negative absolute temperatures.'],'Use absolute temperature in the ideal-gas equation.')
n('A2.1','An isotropic metal plate has a circular hole of diameter 0.080 m. It is heated by 75 K. For α = 1.6 × 10⁻⁵ K⁻¹, the increase in hole diameter is',
 [('d',.080,'m','0.080 m'),('rise',75,'K','75 K'),('alpha',1.6e-5,'K^-1','1.6 × 10⁻⁵ K⁻¹')],[('inc','m','inc=d*alpha*rise','linear expansion')],('m','m'),['inc','2*inc','3*inc','inc/2'],
 ['A diameter is a length, so the area expansion coefficient does not apply.','The factor three belongs to volume expansion.','A diameter expands by its own fractional linear expansion, without halving.'],
 ['Treat the hole as though it were filled with the same metal.','Δd = dαΔT; the hole expands with the plate.','The diameter increases by {answer}.'],'Holes expand on uniform heating just like the missing material.')
c('A2.2','A solid initially floats partly submerged in a liquid. Both are heated slightly. The liquid’s volume expansion coefficient exceeds the solid’s. What happens before the solid becomes fully submerged?',
 ['The submerged fraction increases','The submerged fraction decreases','The submerged fraction stays constant','The mass of displaced liquid decreases'],
 ['Floating equilibrium requires ρₗV_sub g = mg.','The liquid density falls faster than the solid density.','V_sub/V_s = ρ_s/ρₗ therefore increases.'],
 ['The liquid loses relative density and must displace a larger fraction of the solid volume.','Equal coefficients would keep the submerged fraction constant.','The displaced liquid always has the same mass as the floating solid.'],'Floating depends on the density ratio, not on one expansion coefficient alone.')
n('A2.3','A crystal has principal linear expansion coefficients 1.2 × 10⁻⁵ K⁻¹, 2.0 × 10⁻⁵ K⁻¹ and 2.8 × 10⁻⁵ K⁻¹. Its first-order volume expansion coefficient is',
 [('ax',1.2e-5,'K^-1','1.2 × 10⁻⁵ K⁻¹'),('ay',2e-5,'K^-1','2.0 × 10⁻⁵ K⁻¹'),('az',2.8e-5,'K^-1','2.8 × 10⁻⁵ K⁻¹')],[('beta','K^-1','beta=ax+ay+az','volume expansion')],('K^-1','K⁻¹'),['beta','3*ax','3*az','beta/3'],
 ['Three times one directional coefficient assumes isotropy.','The largest directional coefficient does not describe all directions.','The mean coefficient describes an averaged length change, not volume change.'],
 ['Multiply the expansion factors for the three perpendicular lengths.','Neglecting products of small changes gives ΔV/V = (αₓ + αᵧ + α_z)ΔT.','The volume expansion coefficient is {answer}.'],'For anisotropic expansion, add the three principal coefficients.')
n('A3.1','Two rods have linear expansion coefficients 1.5 × 10⁻⁵ K⁻¹ and 2.4 × 10⁻⁵ K⁻¹. The first is 0.80 m long. What second length keeps their length difference constant during uniform heating?',
 [('a1',1.5e-5,'K^-1','1.5 × 10⁻⁵ K⁻¹'),('a2',2.4e-5,'K^-1','2.4 × 10⁻⁵ K⁻¹'),('l1',.80,'m','0.80 m')],[('l2','m','a1*l1=a2*l2','differential expansion')],('m','m'),['l2','l1*a2/a1','l1','l2/2'],
 ['This reverses the compensation ratio.','Equal lengths have unequal expansions when their coefficients differ.','There is no factor one-half in the equality of expansions.'],
 ['A constant difference requires equal absolute expansions.','α₁L₁ΔT = α₂L₂ΔT, so L₂ = α₁L₁/α₂.','The required second length is {answer}.'],'Compensation equates absolute changes, not fractional changes.')
c('A3.2','A straight bimetallic strip has bonded layers P and Q with α_P > α_Q. It is free to bend when heated uniformly. Which layer lies on the outside of the curved strip?',
 ['P, because the outside arc is longer','Q, because the outside arc is shorter','P, because it contracts on heating','Q, because bonding forces equal free expansions'],
 ['Layer P would acquire the greater length if separated and heated.','Bonding permits bending so that the higher-expansion layer occupies the longer arc.','P lies on the outside of the curve.'],
 ['The outside arc has a greater radius and length.','A positive expansion coefficient describes expansion on heating.','Bonding creates internal stresses; it does not make the free expansion coefficients equal.'],'The higher-expansion layer becomes the outer arc on heating.')
n('A3.3','A pendulum clock is correct at one temperature. Its rod has α = 1.8 × 10⁻⁵ K⁻¹. After a 15 K rise, its first-order time loss during 8.0 × 10⁴ s is',
 [('alpha',1.8e-5,'K^-1','1.8 × 10⁻⁵ K⁻¹'),('rise',15,'K','15 K'),('duration',8e4,'s','8.0 × 10⁴ s')],[('loss','s','loss=duration*alpha*rise/2','pendulum period')],('s','s'),['loss','2*loss','loss/2','4*loss'],
 ['The period depends on the square root of length.','The square-root approximation introduces only one factor one-half.','This compounds the missing square-root factor with an extra factor two.'],
 ['For a pendulum, period is proportional to √L.','Δperiod/period ≈ αΔT/2; the longer period makes the clock run slow.','The clock loses {answer}.'],'Heating a pendulum rod makes its clock lose time.')
n('A4.1','A steel rod of cross-section 2.5 × 10⁻⁵ m² is held at fixed length and heated by 30 K. Take Y = 2.0 × 10¹¹ Pa and α = 1.2 × 10⁻⁵ K⁻¹. The compressive force is',
 [('area',2.5e-5,'m^2','2.5 × 10⁻⁵ m²'),('rise',30,'K','30 K'),('Y',2e11,'Pa','2.0 × 10¹¹ Pa'),('alpha',1.2e-5,'K^-1','1.2 × 10⁻⁵ K⁻¹')],[('force','N','force=Y*area*alpha*rise','thermal stress')],('N','N'),['force','force/2','2*force','3*force'],
 ['A factor one-half belongs to elastic energy, not force.','The mechanical strain need only cancel the free thermal strain once.','The axial strain uses α, not the volume coefficient 3α.'],
 ['The elastic contraction must cancel the free thermal expansion.','Compressive stress = YαΔT and force = AYαΔT.','The compressive force is {answer}.'],'A rigid constraint turns free thermal strain into elastic stress.')
n('A4.2','Equal-area rods of length 0.60 m each are joined between rigid walls; buckling is prevented. Their (Y, α) values are (2.0 × 10¹¹ Pa, 1.0 × 10⁻⁵ K⁻¹) and (1.0 × 10¹¹ Pa, 2.4 × 10⁻⁵ K⁻¹). After heating by 40 K, the compressive stress is',
 [('length',.60,'m','0.60 m'),('Y1',2e11,'Pa','2.0 × 10¹¹ Pa'),('a1',1e-5,'K^-1','1.0 × 10⁻⁵ K⁻¹'),('Y2',1e11,'Pa','1.0 × 10¹¹ Pa'),('a2',2.4e-5,'K^-1','2.4 × 10⁻⁵ K⁻¹'),('rise',40,'K','40 K')],[('stress','Pa','stress*(length/Y1+length/Y2)=rise*(a1*length+a2*length)','strain compatibility')],('Pa','Pa'),['stress','stress/2','2*stress','stress*1.5'],
 ['Each rod contributes free expansion; omitting one underestimates the stress.','The total elastic compliance is the sum, not half the sum.','An arithmetic mean of moduli is not the series stiffness.'],
 ['Equal areas and axial equilibrium give a common compressive stress σ.','Zero total extension requires ΔT(α₁L₁ + α₂L₂) = σ(L₁/Y₁ + L₂/Y₂).','Solving the compatibility equation gives {answer}.'],'In a series composite, add free expansions and elastic compliances.')
c('A4.3','A uniform elastic rod is heated while its length is held fixed. If the temperature rise is doubled, with Y and α unchanged and buckling prevented, how does its elastic strain energy change?',
 ['It becomes four times as large','It becomes twice as large','It remains unchanged','It becomes eight times as large'],
 ['The constraint produces mechanical strain of magnitude αΔT.','Elastic energy density is ½Y(αΔT)².','Doubling ΔT makes the stored elastic energy four times as large.'],
 ['Elastic energy is quadratic in strain.','Zero net length change does not mean zero mechanical strain.','The rod volume is effectively constant here; no cubic factor appears.'],'Separate mechanical strain from the net observed length change.')
n('A5.1','A 6.0 × 10⁻⁴ m³ flask is filled to its brim. Liquid and flask volume expansion coefficients are 9.0 × 10⁻⁴ K⁻¹ and 3.0 × 10⁻⁵ K⁻¹. For a 25 K rise, the first-order overflow volume is',
 [('vol',6e-4,'m^3','6.0 × 10⁻⁴ m³'),('bl',9e-4,'K^-1','9.0 × 10⁻⁴ K⁻¹'),('bv',3e-5,'K^-1','3.0 × 10⁻⁵ K⁻¹'),('rise',25,'K','25 K')],[('overflow','m^3','overflow=vol*(bl-bv)*rise','apparent expansion')],('m^3','m³'),['overflow','vol*bl*rise','vol*(bl+bv)*rise','vol*bv*rise'],
 ['The flask capacity also increases.','Vessel expansion reduces overflow rather than increasing it.','This is the increase in flask capacity, not the overflow.'],
 ['Subtract the extra flask capacity from the liquid expansion.','ΔV_over = V₀(β_liquid − β_flask)ΔT.','The overflow volume is {answer}.'],'Apparent expansion is liquid expansion relative to the vessel.')
c('A5.2','A vessel is partly filled with a liquid. Its empty volume stays constant over a small temperature rise. If βₗ and βᵥ are the liquid and vessel volume coefficients, what initial filled fraction is required?',
 ['βᵥ/βₗ','βₗ/βᵥ','1 − βᵥ/βₗ','1 − βₗ/βᵥ'],
 ['The empty volume equals vessel capacity minus liquid volume.','Constant empty volume requires βᵥVᵥ = βₗVₗ.','Hence the filled fraction Vₗ/Vᵥ = βᵥ/βₗ.'],
 ['This reverses the ratio of the two expansion rates.','This is the empty fraction, not the filled fraction.','This reverses the ratio and then subtracts it from unity.'],'Match the absolute volume changes when empty volume stays constant.')
# A–R option order is the mandated fixed order.
it=c('A5.3','Assertion (A): A fixed mass of water contracts when warmed from 1 °C to 3 °C. Reason (R): Water’s density increases as its temperature approaches 4 °C from below.',
 ['Both A and R are true and R is the correct explanation of A','Both A and R are true but R is not the correct explanation of A','A is true but R is false','A is false but R is true'],
 ['Water has maximum density near 4 °C.','Between 1 °C and 3 °C, density increases, so V = m/ρ decreases.','Both statements are true, and the density increase explains the contraction.'],
 ['The density increase directly explains the volume decrease.','Water density does increase over this interval.','A fixed mass decreases in volume as its density rises.'],'Water below 4 °C contracts on warming toward 4 °C.')
# Restore the standard unshuffled A–R options.
it['options']=['Both A and R are true and R is the correct explanation of A','Both A and R are true but R is not the correct explanation of A','A is true but R is false','A is false but R is true'];it['answer']=1;it['distractors']={'2':'The density increase directly explains the contraction.','3':'Water density increases over this interval.','4':'A fixed mass contracts when its density increases.'}
# B — capacity and conservation of energy.
n('B1.1','A 0.24 kg calorimeter has specific heat 350 J kg⁻¹ K⁻¹. If water has specific heat 4.2 × 10³ J kg⁻¹ K⁻¹, the water equivalent of the calorimeter is',
 [('mass',.24,'kg','0.24 kg'),('cc',350,'J kg^-1 K^-1','350 J kg⁻¹ K⁻¹'),('cw',4200,'J kg^-1 K^-1','4.2 × 10³ J kg⁻¹ K⁻¹')],[('we','kg','we*cw=mass*cc','water equivalent')],('kg','kg'),['we','we*10','mass','we/10'],
 ['This is a factor-ten error in matching heat capacities.','Equal mass does not imply equal heat capacity for different materials.','This underestimates the calorimeter heat capacity by a factor ten.'],
 ['Water equivalent means the water mass with the same heat capacity.','Wc_water = m_cal c_cal.','The water equivalent is {answer}.'],'Equal water equivalents represent equal heat capacities.')
c('B1.2','Equal masses of P and Q receive equal constant heating powers without losses. Their temperature rises are plotted against time. What does the graph imply about their specific heats?',
 ['c_Q = 2c_P','c_P = 2c_Q','c_P = c_Q','c_Q = 4c_P'],
 ['For fixed power, dT/dt = P/(mc).','The graph shows that P warms twice as rapidly as Q.','With equal masses and powers, c_Q = 2c_P.'],
 ['The larger slope corresponds to the smaller specific heat.','Different slopes at equal mass and power exclude equal specific heats.','The specific heat ratio is inverse to the slope ratio, without squaring.'],'At equal mass and power, heating slope is inversely proportional to specific heat.',graph(dict(label='t / s',min=0,max=12,ticks=2),dict(label='ΔT / K',min=0,max=24,ticks=4),[{'id':'P','type':'line','from':[0,0],'to':[10,20],'label':'P','color':'a'},{'id':'Q','type':'line','from':[0,0],'to':[10,10],'label':'Q','color':'v'}]))
c('B1.3','Two equal masses of the same solid at T₁ and T₂ (T₂ > T₁) are placed in thermal contact in insulation. Its specific heat increases continuously with temperature. Relative to (T₁ + T₂)/2, the equilibrium temperature is',
 ['Higher','Lower','Equal','Undetermined even if the heat capacity stays positive'],
 ['Conservation equates integrals of mc(T)dT on the two sides of equilibrium.','At the arithmetic mean, the hotter half-interval releases more energy than the colder half-interval absorbs.','The balance therefore occurs at a temperature higher than the arithmetic mean.'],
 ['This would correspond to specific heat decreasing with temperature.','The arithmetic mean requires constant specific heat for equal masses.','Positive increasing specific heat fixes the direction of the inequality.'],'When c grows with temperature, the hotter part carries greater thermal weight.')
n('B2.1','A 1.2 kW heater transfers 70% of its electrical energy to 0.75 kg of water. With c = 4.2 × 10³ J kg⁻¹ K⁻¹, the time for a 48 K rise is',
 [('power',1.2,'kW','1.2 kW'),('eff',70,'%','70%'),('mass',.75,'kg','0.75 kg'),('cw',4200,'J kg^-1 K^-1','4.2 × 10³ J kg⁻¹ K⁻¹'),('rise',48,'K','48 K')],[('time','s','eff*power*time=mass*cw*rise','energy balance')],('s','s'),['time','time*eff','time*eff^2','2*time'],
 ['Ignoring losses treats all electrical power as useful heat.','Multiplying by efficiency instead of dividing predicts faster heating with poorer efficiency.','The stated water mass already accounts for all the heated water.'],
 ['Useful heating power is ηP.','Set ηPt = mcΔT and solve for t.','The heating time is {answer}.'],'Efficiency reduces the heating power available to the sample.')
n('B2.2','A 0.020 kg pellet at 300 K stops in a target at 500 m s⁻¹. It retains 40% of its kinetic energy as heat. With melting point 600 K, c = 130 J kg⁻¹ K⁻¹ and L = 2.5 × 10⁴ J kg⁻¹, the melted mass is',
 [('mass',.020,'kg','0.020 kg'),('initial',300,'K','300 K'),('speed',500,'m s^-1','500 m s⁻¹'),('eff',40,'%','40%'),('mp',600,'K','600 K'),('cp',130,'J kg^-1 K^-1','130 J kg⁻¹ K⁻¹'),('latent',2.5e4,'J kg^-1','2.5 × 10⁴ J kg⁻¹')],[('heat','J','heat=eff*mass*speed^2/2','kinetic energy conversion'),('melt','kg','heat=mass*cp*(mp-initial)+melt*latent','heating and fusion')],('kg','kg'),['melt','melt/2','mass','mass*3/4'],
 ['The retained energy is already the useful fraction; it should not be halved again.','Heating the pellet to its melting point consumes energy, leaving too little to melt it all.','This assumes a melted fraction without subtracting the sensible-heating requirement.'],
 ['Find the retained kinetic energy, then heat the entire pellet to its melting point.','Only the remaining energy supplies latent heat: ηmv²/2 = mc(T_m − T_i) + m_melt L.','The melted mass is {answer}.'],'Subtract sensible heating before assigning the remaining energy to fusion.')
c('B2.3','An immersion heater supplies constant power P to a liquid in a room at T₀. Heat escapes at rate h(T − T₀). With constant heat capacity and no boiling, the limiting liquid temperature is',
 ['T₀ + P/h','T₀ + h/P','T₀ + P/(mc)','T₀ − P/h'],
 ['At the limiting temperature, the internal energy stops increasing.','Input power balances the loss: P = h(T − T₀).','The limiting temperature is T₀ + P/h.'],
 ['The units of h/P are inverse temperature.','P/(mc) is a temperature rate, not a temperature rise.','A positive heater power raises the steady temperature above the surroundings.'],'Steady temperature balances powers; heat capacity sets the approach time.')
n('B3.1','In insulation, a 0.12 kg metal block at 90 °C is put into 0.20 kg water and a calorimeter at 20 °C; its heat capacity is 60 J K⁻¹. Equilibrium is 24 °C. Take c_water = 4200 J kg⁻¹ K⁻¹. The metal’s specific heat is',
 [('mm',.12,'kg','0.12 kg'),('hot',90,'°C','90 °C'),('mw',.20,'kg','0.20 kg'),('cold',20,'°C','20 °C'),('cal',60,'J K^-1','60 J K⁻¹'),('final',24,'°C','24 °C'),('cw',4200,'J kg^-1 K^-1','4200 J kg⁻¹ K⁻¹')],[('cm','J kg^-1 K^-1','mm*cm*(hot-final)=(mw*cw+cal)*(final-cold)','calorimetry')],('J kg^-1 K^-1','J kg⁻¹ K⁻¹'),['cm','cm*mw*cw/(mw*cw+cal)','2*cm','cm*(hot-final)/(hot-cold)'],
 ['The calorimeter absorbs heat as well as the water.','This doubles the received energy without justification.','The metal cools to the final mixture temperature, not to the initial water temperature.'],
 ['Assume negligible heat exchange with the surroundings.','m_m c_m(90 − 24) = (m_w c_w + C_cal)(24 − 20).','The metal specific heat is {answer}.'],'Include the calorimeter in the heat gained.',mode='as_given')
c('B3.2','Equal masses of liquids P and Q, with constant specific heats, at 20 °C and 80 °C mix to 40 °C. For equal masses of P at 80 °C and Q at 20 °C, what is the final temperature? Neglect vessel capacity and losses.',
 ['Closer to 80 °C than to 20 °C','Closer to 20 °C than to 80 °C','Exactly midway between 20 °C and 80 °C','Outside the interval from 20 °C to 80 °C'],
 ['The first mixture gives c_P(40 − 20) = c_Q(80 − 40), so c_P = 2c_Q.','After swapping the initial temperatures, the higher-capacity liquid is the hotter one.','The final temperature is closer to 80 °C than to 20 °C.'],
 ['The greater heat capacity now belongs to the hotter liquid.','The midpoint requires equal heat capacities.','An isolated mixture without phase changes stays between its initial temperatures.'],'Infer heat-capacity ratios before changing initial conditions.')
c('B3.3','A hot metal sample is transferred into cooler water in a calorimeter. Some released energy escapes to the room. If this loss is ignored, how does the inferred specific heat compare with the true value?',
 ['It is underestimated','It is overestimated','It is unchanged','Its sign becomes negative'],
 ['The sample releases energy to both the measured contents and the surroundings.','Using only the measured heat gain undercounts the sample’s released energy for its observed temperature fall.','The inferred specific heat is underestimated.'],
 ['The unmeasured loss makes measured heat gain too small, not too large.','The energy loss is absent from the assumed balance.','Both observed temperature changes still correspond to a positive inferred heat capacity.'],'Uncounted heat loss biases a hot sample’s inferred specific heat downward.')
n('B4.1','In an insulated vessel of negligible heat capacity, 0.16 kg of ice at 0 °C is added to 0.24 kg water at 35 °C. Take c = 4200 J kg⁻¹ K⁻¹ and L = 3.36 × 10⁵ J kg⁻¹. The mass of ice remaining is',
 [('mi',.16,'kg','0.16 kg'),('mw',.24,'kg','0.24 kg'),('zero',0,'°C','0 °C'),('hot',35,'°C','35 °C'),('cw',4200,'J kg^-1 K^-1','4200 J kg⁻¹ K⁻¹'),('latent',3.36e5,'J kg^-1','3.36 × 10⁵ J kg⁻¹')],[('remain','kg','(mi-remain)*latent=mw*cw*(hot-zero)','partial fusion')],('kg','kg'),['remain','mi-remain','mi','remain/2'],
 ['This is the melted mass, not the remaining mass.','Warm water provides energy to melt some ice.','The latent heat balance requires the full available heat from the water.'],
 ['First test the energy available when the water cools to 0 °C.','It is insufficient to melt all the ice, so the final temperature is 0 °C.','Use m_remaining = m_initial − m_water cΔT/L to obtain {answer}.'],'Ice remaining at equilibrium fixes the temperature at the melting point.',mode='as_given')
n('B4.2','In an insulated vessel of negligible heat capacity, 0.040 kg ice at −10 °C mixes with 0.20 kg water at 50 °C. Take c_ice = 2100, c_water = 4200 J kg⁻¹ K⁻¹ and L = 3.36 × 10⁵ J kg⁻¹. The final temperature in K is',
 [('mi',.040,'kg','0.040 kg'),('ti',-10,'°C','−10 °C'),('mw',.20,'kg','0.20 kg'),('tw',50,'°C','50 °C'),('ci',2100,'J kg^-1 K^-1','c_ice = 2100'),('cw',4200,'J kg^-1 K^-1','c_water = 4200 J kg⁻¹ K⁻¹'),('latent',3.36e5,'J kg^-1','3.36 × 10⁵ J kg⁻¹'),('zero',0,'°C','ice')],[('T','K','mw*cw*(tw-T)=mi*ci*(zero-ti)+mi*latent+mi*cw*(T-zero)','calorimetry with fusion')],('K','K'),['T','(mw*cw*tw+mi*cw*zero-mi*ci*(zero-ti))/(cw*(mw+mi))','zero','tw'],
 ['This warms the ice and liquid but omits the latent heat of fusion.','The available energy is sufficient to melt all the ice and warm the liquid above freezing.','The initially warm water must cool to supply energy to the ice.'],
 ['Water cooling to 0 °C can supply more than the energy needed to warm and melt all the ice.','Balance water cooling against ice warming, fusion and warming of the melted ice.','The equilibrium liquid temperature is {answer}.'],'Check melting first, then include the heat capacity of the melted ice.',mode='as_given')
n('B4.3','Steam at 100 °C enters 0.30 kg water at 25 °C in an insulated vessel of negligible heat capacity. All steam condenses and equilibrium is 55 °C. With c = 4200 J kg⁻¹ K⁻¹ and L = 2.26 × 10⁶ J kg⁻¹, the steam mass is',
 [('ts',100,'°C','100 °C'),('mw',.30,'kg','0.30 kg'),('tw',25,'°C','25 °C'),('tf',55,'°C','55 °C'),('cw',4200,'J kg^-1 K^-1','4200 J kg⁻¹ K⁻¹'),('latent',2.26e6,'J kg^-1','2.26 × 10⁶ J kg⁻¹')],[('ms','kg','ms*(latent+cw*(ts-tf))=mw*cw*(tf-tw)','steam condensation')],('kg','kg'),['ms','mw*cw*(tf-tw)/latent','mw*(tf-tw)/(ts-tf)','ms/2'],
 ['Condensed steam releases additional energy when its water cools to equilibrium.','This treats incoming steam as liquid water and omits condensation.','The heat required by the initial water must be supplied in full.'],
 ['Each kilogram of incoming steam condenses, then cools as water.','m_s[L + c(100 − 55)] = m_w c(55 − 25).','The required steam mass is {answer}.'],'Include both condensation and cooling of the condensate.',mode='as_given')
n('B5.1','A 0.025 kg ice sample at −8 °C becomes water at 20 °C. With c_ice = 2100 J kg⁻¹ K⁻¹, c_water = 4200 J kg⁻¹ K⁻¹ and L = 3.36 × 10⁵ J kg⁻¹, the required heat is',
 [('mass',.025,'kg','0.025 kg'),('ti',-8,'°C','−8 °C'),('tf',20,'°C','20 °C'),('ci',2100,'J kg^-1 K^-1','2100 J kg⁻¹ K⁻¹'),('cw',4200,'J kg^-1 K^-1','4200 J kg⁻¹ K⁻¹'),('latent',3.36e5,'J kg^-1','3.36 × 10⁵ J kg⁻¹'),('zero',0,'°C','ice')],[('heat','J','heat=mass*(ci*(zero-ti)+latent+cw*(tf-zero))','staged heating and fusion')],('J','J'),['heat','mass*latent','mass*(latent+cw*(tf-zero))','mass*cw*(tf-ti)'],
 ['The ice must be warmed before melting and its water warmed afterwards.','This omits the heat needed to warm the initially cold ice.','Using one specific heat throughout omits the phase change.'],
 ['Separate ice warming, fusion and liquid warming.','Q = mc_ice(0 − T_i) + mL + mc_water(T_f − 0).','The required heat is {answer}.'],'Add sensible heat separately on each side of a phase transition.')
c('B5.2','A sealed cell contains pure water as ice, liquid and vapour in equilibrium. Which set of properties must be the same in all three phases?',
 ['Temperature and pressure','Temperature and density','Pressure and specific heat','Density and specific heat'],
 ['Equilibrium excludes a temperature or pressure imbalance between the phases.','The phases retain distinct structures and generally different densities and specific heats.','Temperature and pressure are common to all three phases.'],
 ['Ice, liquid and vapour do not have equal densities.','Specific heat depends on phase and need not be equal.','Neither density nor specific heat must match across phases.'],'Coexisting phases share equilibrium temperature and pressure.')
n('B5.3','A 0.060 kg sample melts reversibly at 320 K. Its latent heat of fusion is 1.6 × 10⁵ J kg⁻¹. Using ΔS = Q_rev/T, its entropy increase is',
 [('mass',.060,'kg','0.060 kg'),('temp',320,'K','320 K'),('latent',1.6e5,'J kg^-1','1.6 × 10⁵ J kg⁻¹')],[('entropy','J K^-1','entropy=mass*latent/temp','entropy of reversible fusion')],('J K^-1','J K⁻¹'),['entropy','2*entropy','entropy/2','entropy*10'],
 ['There is no factor two in Q_rev/T for this single transition.','The entire stated mass melts, so its full latent heat is absorbed.','This is a power-of-ten error in the latent heat or mass.'],
 ['Reversible fusion absorbs latent heat Q_rev = mL at fixed absolute temperature.','Use the supplied entropy relation ΔS = mL/T.','The entropy increase is {answer}.'],'Divide reversible latent heat by the absolute transition temperature.')
V['B5.3']['nature']='numerical';items['B5.3']['nature']='numerical'
# C — steady conduction, networks and moving boundaries.
n('C1.1','A uniform rod has k = 160 W m⁻¹ K⁻¹, length 0.40 m and area 3.0 × 10⁻⁴ m². Its ends differ by 60 K. With insulated sides, its steady heat current is',
 [('k',160,'W m^-1 K^-1','160 W m⁻¹ K⁻¹'),('length',.40,'m','0.40 m'),('area',3e-4,'m^2','3.0 × 10⁻⁴ m²'),('drop',60,'K','60 K')],[('H','W','H=k*area*drop/length','Fourier conduction')],('W','W'),['H','H/2','2*H','H*length^2'],
 ['The given cross-section is already an area, not a diameter.','There is no extra factor two in the uniform-rod heat current.','The length must divide the current, not multiply it.'],
 ['Use Fourier conduction in the steady state.','H = kAΔT/L.','The heat current is {answer}.'],'Heat current grows with area and temperature drop and decreases with length.')
c('C1.2','A wire is recast into a rod of the same material and volume with three times its original length. With the same end temperatures and insulated sides, how does its steady heat current change?',
 ['It becomes one-ninth of the original','It becomes one-third of the original','It becomes three times the original','It remains unchanged'],
 ['Conserved volume gives A_new L_new = A_old L_old.','Tripling length reduces area to one-third; heat current scales as A/L.','The new heat current is one-ninth of the original.'],
 ['This accounts for the length increase but omits the reduced cross-section.','A longer rod has greater resistance, not greater heat current.','Constant volume does not mean constant thermal resistance.'],'At fixed volume, a uniform rod’s thermal resistance scales as length squared.')
c('C1.3','In an orbiting laboratory, a fan moves warm air past a cool surface. Which description of heat transfer is correct when buoyancy effects are negligible?',
 ['Forced convection remains possible','All convection becomes impossible','Only radiation can transfer energy to air','Natural convection is enhanced by the fan’s presence'],
 ['Natural convection needs buoyancy to drive bulk fluid motion.','A fan supplies the driving force directly, so forced convection does not require buoyancy.','Forced convection remains possible.'],
 ['Negligible buoyancy suppresses natural convection, not fan-driven flow.','Conduction and forced convection can both transfer energy involving air.','A fan drives forced flow; it does not restore a gravity-driven natural circulation.'],'Distinguish the source of fluid motion in natural and forced convection.')
n('C2.1','Two insulated rods in series have thermal resistances 3.0 K W⁻¹ and 5.0 K W⁻¹. The first touches a 390 K reservoir, the second a 310 K reservoir. Their steady junction temperature is',
 [('r1',3,'K W^-1','3.0 K W⁻¹'),('r2',5,'K W^-1','5.0 K W⁻¹'),('hot',390,'K','390 K'),('cold',310,'K','310 K')],[('H','W','H=(hot-cold)/(r1+r2)','series thermal resistance'),('T','K','T=hot-H*r1','temperature drop')],('K','K'),['T','(hot+cold)/2','cold+H*r1','hot-H*r1/2'],
 ['The midpoint applies only to equal thermal resistances.','This assigns the hot-side resistance to the cold-side temperature rise.','The entire heat current crosses the hot-side resistance.'],
 ['The same heat current passes through both rods.','H = (390 − 310)/(3 + 5), and T_j = 390 − 3H.','The junction temperature is {answer}.'],'In series, temperature drops are proportional to thermal resistances.')
c('C2.2','Two slabs of equal thickness and equal area have conductivities k and 4k. They are placed side by side between the same hot and cold planes. Their equivalent axial conductivity is',
 ['k_eq = 5k/2','k_eq = 8k/5','k_eq = 5k','k_eq = 4k/5'],
 ['Both slabs have the same end temperature difference, so their currents add.','The combined cross-section is twice the individual slab area.','k_eq = (kA + 4kA)/(2A) = 5k/2.'],
 ['This is the harmonic mean for the corresponding series arrangement.','This omits the doubled total cross-sectional area.','This incorrectly combines a series denominator with the parallel geometry.'],'Parallel conductivity is weighted by cross-sectional area.')
n('C2.3','An insulating wall has area 0.80 m², thickness 0.040 m and k = 0.030 W m⁻¹ K⁻¹. With faces at 30 °C and 0 °C, its steady heat leak melts ice at its melting point. For L = 3.36 × 10⁵ J kg⁻¹, the melting rate is',
 [('area',.80,'m^2','0.80 m²'),('length',.040,'m','0.040 m'),('k',.030,'W m^-1 K^-1','0.030 W m⁻¹ K⁻¹'),('hot',30,'°C','30 °C'),('cold',0,'°C','0 °C'),('latent',3.36e5,'J kg^-1','3.36 × 10⁵ J kg⁻¹')],[('H','W','H=k*area*(hot-cold)/length','Fourier conduction'),('rate','kg s^-1','rate=H/latent','latent heat')],('kg s^-1','kg s⁻¹'),['rate','rate/2','rate*2','rate*length^2'],
 ['All the stated heat leak supplies latent heat, without a factor one-half.','The wall area is already the total conducting area.','Wall thickness appears in the denominator of the heat current.'],
 ['Evaluate the steady conduction power through the wall.','The ice is already at its melting point, so H = L dm/dt.','The mass melting rate is {answer}.'],'A heat current divided by latent heat gives a phase-change mass rate.')
n('C3.1','Three insulated rods meet at one junction. Their thermal conductances to reservoirs at 480 K, 300 K and 240 K are respectively 2.0 W K⁻¹, 1.0 W K⁻¹ and 3.0 W K⁻¹. The steady junction temperature is',
 [('g1',2,'W K^-1','2.0 W K⁻¹'),('g2',1,'W K^-1','1.0 W K⁻¹'),('g3',3,'W K^-1','3.0 W K⁻¹'),('t1',480,'K','480 K'),('t2',300,'K','300 K'),('t3',240,'K','240 K')],[('T','K','(g1+g2+g3)*T=g1*t1+g2*t2+g3*t3','junction energy balance')],('K','K'),['T','(t1+t2+t3)/3','t2','(t1+t3)/2'],
 ['An arithmetic average neglects the unequal conductances.','The middle reservoir need not equal the junction temperature.','The third arm carries heat as well and cannot be omitted.'],
 ['No energy accumulates at a steady junction.','Sum the signed incoming currents: ΣGᵢ(Tᵢ − T_j) = 0.','The conductance-weighted junction temperature is {answer}.'],'Junction temperatures are weighted by conductance, not resistance.')
c('C3.2','Four identical insulated rods form square PQRS. Opposite vertices P and R are held at different fixed temperatures. A fifth identical rod joins Q to S. In steady state, what is its heat current?',
 ['Zero','Equal to the current in PQ','Twice the current in PQ','Half the current in PQ'],
 ['Interchanging Q and S leaves the thermal boundary conditions unchanged.','Symmetry therefore gives T_Q = T_S.','The rod QS has no temperature difference, so its heat current is zero.'],
 ['The current in PQ is driven by a nonzero temperature drop.','The diagonal has no temperature drop to drive any current.','Resistance alone cannot create heat current between equal-temperature junctions.'],'A branch between equal-temperature nodes carries no steady heat current.')
c('C3.3','Three identical rods, each of thermal resistance R, first form one series chain between reservoirs. They are rearranged as one rod in series with two parallel rods. With unchanged reservoir temperatures, the new heat current is',
 ['Twice the original','Half the original','Three times the original','Unchanged'],
 ['The original total resistance is 3R.','The rearranged total is R + R/2 = 3R/2.','At fixed temperature difference the current doubles.'],
 ['The rearrangement reduces resistance rather than increasing it.','The single series rod prevents the full threefold increase.','The equivalent resistance changes from 3R to 3R/2.'],'Combine thermal resistances before using the reservoir temperature difference.')
c('C4.1','An insulated rod of length L and area A has k(x) = k₀(1 + x/L). With end temperature difference ΔT, which steady heat current follows from Fourier’s law?',
 ['k₀AΔT/(L ln 2)','k₀AΔT ln 2/L','2k₀AΔT/L','k₀AΔT/(2L)'],
 ['The same current crosses every section; an element has dR = dx/[Ak(x)].','Integrating from 0 to L gives R = L ln 2/(Ak₀).','Hence H = ΔT/R = k₀AΔT/(L ln 2).'],
 ['The integral supplies ln 2 in resistance, so it divides the heat current.','Using only the conductivity at the far end ignores the other sections.','This treats the entire rod as though it had twice its actual resistance scale.'],'Add local resistances when conductivity varies along the path.')
c('C4.2','A spherical insulating shell has inner radius a, outer radius b and constant conductivity k. Its inner and outer surfaces are held at T_h and T_c. The steady radial thermal resistance is',
 ['(b − a)/(4πkab)','(b − a)/(4πka²)','ln(b/a)/(2πk)','4πkab/(b − a)'],
 ['At radius r, the conduction area is 4πr².','Integrate dR = dr/(4πkr²) from a to b.','R = (1/4πk)(1/a − 1/b) = (b − a)/(4πkab).'],
 ['This holds the conducting area at its inner-surface value throughout the shell.','A logarithm describes cylindrical rather than spherical radial area.','This is conductance, the reciprocal of resistance.'],'Radial thermal resistance requires the area at each radius.')
n('C4.3','Lake ice grows by conduction, with fixed surface temperature and water at its freezing point. Growth from 0.020 m to 0.040 m takes 6.0 h. The time to grow from 0.040 m to 0.060 m is',
 [('a',.020,'m','0.020 m'),('b',.040,'m','0.040 m'),('c',.060,'m','0.060 m'),('t1',6,'h','6.0 h')],[('t2','h','t2/t1=(c^2-b^2)/(b^2-a^2)','conductive freezing')],('h','h'),['t2','t1','2*t1','t2/2'],
 ['The thicker layer insulates more strongly, so equal added thicknesses do not take equal times.','The interval scales with the difference of squared thicknesses, not just the final thickness ratio.','The latent energy to freeze the full added layer must be removed.'],
 ['Conduction through thickness y gives H/A = kΔT/y.','Equate this to ρL dy/dt, then integrate: elapsed time ∝ y_final² − y_initial².','The second growth interval takes {answer}.'],'Ice growth slows because the conducting path becomes longer.',mode='as_given')
# D — emission and power balances.
c('D1.1','A small opening in a thick-walled isothermal cavity absorbs nearly all incoming radiation, although the wall material is only moderately absorbing. What best explains this behaviour?',
 ['Radiation undergoes repeated internal reflections and absorption','The opening has a lower temperature than the walls','The walls reflect every photon without absorption','Only one wavelength can enter the opening'],
 ['A ray entering the small opening is unlikely to escape immediately.','Repeated wall encounters progressively absorb its energy.','Repeated internal reflections and absorption make the opening nearly black.'],
 ['The cavity is isothermal; a lower opening temperature is not the explanation.','Perfect reflection would prevent absorption.','The opening admits a broad range of wavelengths.'],'A cavity opening can be nearly black even when its walls are imperfect absorbers.')
c('D1.2','Consider thermal radiation: I. A body below 0 °C can emit radiation. II. A body in thermal equilibrium with its surroundings stops emitting. III. Radiation can cross a vacuum. Which statements are correct?',
 ['I and III only','I and II only','II and III only','I, II and III'],
 ['All ordinary bodies above absolute zero emit thermal radiation.','At thermal equilibrium, emission continues and is balanced by absorption.','Radiation needs no material medium, so I and III are correct.'],
 ['Emission does not stop at thermal equilibrium.','The first statement is also true, whereas the second is false.','The equilibrium statement is false.'],'Zero net exchange does not mean zero emission.')
n('D1.3','At a specified wavelength, a surface reflects 0.25 and transmits 0.15 of the incident radiant energy. The fraction absorbed at that wavelength is',
 [('r',.25,'','0.25'),('t',.15,'','0.15')],[('a','','a=1-r-t','radiant energy conservation')],('',''),['a','1-r','1-t','r+t'],
 ['The transmitted fraction must also be removed from the incident energy.','The reflected fraction must also be removed.','This gives the unabsorbed fraction.'],
 ['Partition the incident radiant energy into reflected, transmitted and absorbed parts.','Absorptance = 1 − reflectance − transmittance.','The absorbed fraction is {answer}.'],'At each wavelength, absorption, reflection and transmission fractions sum to one.')
n('D2.1','A surface of area 0.020 m² and emissivity 0.60 is at 500 K. Taking σ = 5.67 × 10⁻⁸ W m⁻² K⁻⁴, its total emitted radiant power is',
 [('area',.020,'m^2','0.020 m²'),('em',.60,'','0.60'),('T',500,'K','500 K'),('sigma',5.67e-8,'W m^-2 K^-4','5.67 × 10⁻⁸ W m⁻² K⁻⁴')],[('power','W','power=em*sigma*area*T^4','Stefan-Boltzmann law')],('W','W'),['power','power/em','power/2','power*em'],
 ['This treats the surface as a perfect black body.','The emission law has no extra factor one-half.','The emissivity multiplies the blackbody power only once.'],
 ['Use the total-emission form of Stefan–Boltzmann law.','P = eσAT⁴; no surrounding-temperature subtraction is needed for emitted power.','The emitted radiant power is {answer}.'],'Distinguish emitted power from net radiative heat loss.')
c('D2.2','Spheres P and Q have radii R and 3R, temperatures 3T and T, and emissivities e and 3e, with 0 < e ≤ 1/3. Their emitted powers obey',
 ['P_P = 3P_Q','P_P = 9P_Q','P_P = P_Q/3','P_P = 27P_Q'],
 ['Emission scales as emissivity × radius squared × absolute temperature to the fourth power.','P_P/P_Q = (e/3e)(R/3R)²(3T/T)⁴.','The ratio is three, so P_P = 3P_Q.'],
 ['This ignores the smaller sphere’s lower emissivity.','This reverses the combined area-temperature scaling.','This omits the factor nine from the larger surface area.'],'Apply emissivity, area and temperature factors separately.')
n('D2.3','A body loses 12 W by net radiation at 600 K in a 300 K enclosure. With area and emissivity unchanged, its net loss at 900 K in the same enclosure is',
 [('p1',12,'W','12 W'),('t1',600,'K','600 K'),('ts',300,'K','300 K'),('t2',900,'K','900 K')],[('p2','W','p2/p1=(t2^4-ts^4)/(t1^4-ts^4)','net Stefan-Boltzmann law')],('W','W'),['p2','p1*(t2/t1)^4','p1*((t2-ts)/(t1-ts))^4','p2/2'],
 ['The reference power is net loss, so the enclosure term cannot be omitted.','A difference of fourth powers is not the fourth power of a difference.','No extra factor one-half enters the radiation balance.'],
 ['Net loss is eσA(T⁴ − T_s⁴).','Take a ratio to eliminate emissivity, area and σ.','The new net radiative loss is {answer}.'],'Subtract absolute-temperature fourth powers before comparing net losses.')
n('D3.1','A star supplies irradiance 720 W m⁻² at distance d. If its radius stays fixed, its temperature increases by a factor 1.2 and the detector moves to 2d, the new irradiance is',
 [('s1',720,'W m^-2','720 W m⁻²'),('tf',1.2,'','1.2'),('df',2,'','2d')],[('s2','W m^-2','s2=s1*tf^4/df^2','radiation dilution')],('W m^-2','W m⁻²'),['s2','s2*4','s2*2','s1*tf/df^2'],
 ['This includes the temperature change but omits inverse-square dilution.','Doubling distance reduces irradiance by four, not two.','The source emission scales as temperature to the fourth power.'],
 ['At fixed source radius, luminosity scales as T⁴.','Irradiance is luminosity divided by 4πd².','The new irradiance is {answer}.'],'Combine fourth-power source emission with inverse-square spatial dilution.')
c('D3.2','A rapidly rotating black spherical planet receives parallel stellar rays of irradiance S. Its surface temperature is uniform, internal heating is negligible and surrounding space is cold. Its equilibrium temperature is',
 ['[S/(4σ)]¹ᐟ⁴','[S/σ]¹ᐟ⁴','[S/(2σ)]¹ᐟ⁴','[4S/σ]¹ᐟ⁴'],
 ['The planet intercepts radiation over projected area πR².','It radiates from its full surface 4πR², so SπR² = 4πR²σT⁴.','The equilibrium temperature is [S/(4σ)]¹ᐟ⁴.'],
 ['This uses projected area for emission as well as absorption.','A sphere’s emitting area is four times its projected area, not twice.','This reverses the ratio of absorbing and emitting areas.'],'Use projected area for a beam and full exposed area for emission.')
c('D3.3','Two large parallel black plates at fixed temperatures exchange radiation in vacuum. A thin black shield is inserted between them. Neglect edge effects and let the shield reach equilibrium. The heat transfer rate becomes',
 ['Half its previous value','One-quarter its previous value','Twice its previous value','Equal to its previous value'],
 ['The shield emits from both faces; steady balance gives 2T_s⁴ = T_h⁴ + T_c⁴.','The hot-to-shield current is σA(T_h⁴ − T_s⁴).','Substitution gives half the original σA(T_h⁴ − T_c⁴).'],
 ['One black shield adds one radiation resistance, which doubles the total.','Adding a shield reduces heat transfer rather than increasing it.','An equilibrated shield changes the temperature drops and current.'],'A two-sided equilibrium radiation shield divides the fourth-power drop.')
# E — spectral peaks and cooling histories.
n('E1.1','Two blackbody stars have radii in the ratio 3:2. Their peak wavelengths are 600 nm and 400 nm respectively. The ratio of the first star’s total luminosity to the second’s is',
 [('rf',1.5,'','3:2'),('lam1',600,'nm','600 nm'),('lam2',400,'nm','400 nm')],[('ratio','','ratio=rf^2*(lam2/lam1)^4','Wien and Stefan-Boltzmann laws')],('',''),['ratio','rf^2*(lam1/lam2)^4','(lam2/lam1)^4','rf^2*(lam2/lam1)^2'],
 ['Wien’s law makes temperature inversely proportional to peak wavelength.','This omits the emitting-area ratio.','The total emitted power uses the fourth power of temperature.'],
 ['Use Wien’s law to convert the peak-wavelength ratio into the inverse temperature ratio.','Luminosity scales as R²T⁴.','The luminosity ratio is {answer}.'],'A spectral peak determines temperature, while total luminosity also depends on area.',mode='as_given')
c('E1.2','The entire spectral emissive-power curve of a black body is integrated over wavelength. If its absolute temperature is tripled, how does this integral change?',
 ['It becomes eighty-one times as large','It becomes three times as large','It becomes nine times as large','It becomes two hundred forty-three times as large'],
 ['The spectral integral is the total emitted power per unit area.','Stefan–Boltzmann law makes it proportional to T⁴.','Tripling temperature multiplies the integral by 3⁴, or eighty-one.'],
 ['A linear change does not describe integrated blackbody emission.','A squared law omits two temperature factors.','The fifth power describes spectral peak height, not the area under the whole curve.'],'Distinguish spectral peak height from integrated emissive power.')
c('E1.3','The figure shows blackbody spectra P and Q on a common vertical scale. Which temperature ordering follows from their peak wavelengths?',
 ['T_P > T_Q','T_P < T_Q','T_P = T_Q','The ordering depends on their radii'],
 ['Wien’s displacement law gives λ_peak T = constant.','The smaller peak wavelength therefore corresponds to the higher temperature.','Thus T_P > T_Q.'],
 ['Peak wavelength varies inversely with temperature.','Equal temperatures would give equal peak wavelengths.','Blackbody peak wavelength depends on temperature, not radius.'],'Read temperature from peak position, not object size.',graph(dict(label='Wavelength / μm',min=0,max=2.5,ticks=0.5),dict(label='Spectral power / arb. units',min=0,max=18,ticks=3),[{'id':'P','type':'curve','fn':'100/(x^5*(exp(8/(3*x))-1))','from':0.06,'to':2.5,'color':'a'},{'id':'Q','type':'curve','fn':'100/(x^5*(exp(4/x)-1))','from':0.06,'to':2.5,'color':'v'},{'id':'labelP','type':'text','at':[0.72,16],'text':'P'},{'id':'labelQ','type':'text','at':[1.02,2.8],'text':'Q'}]))
n('E2.1','A body obeying Newton’s cooling law falls from 46 °C to 38 °C in 4.0 min in a room at 30 °C. Its temperature excess above the room after another 4.0 min is',
 [('first',46,'°C','46 °C'),('second',38,'°C','38 °C'),('room',30,'°C','30 °C'),('interval',4,'min','4.0 min')],[('rate','min^-1','rate=ln((first-room)/(second-room))/interval','Newton cooling'),('factor','','factor=exp(-rate*interval)','equal time intervals'),('third','K','third=(second-room)*factor','temperature excess')],('K','K'),['third','second-room','third*factor','(second-room)/factor'],
 ['This is the excess at the start of the second interval.','This applies two more intervals instead of one.','This reverses the decay factor and predicts warming.'],
 ['Subtract room temperature before comparing cooling intervals.','The excess falls from 16 K to 8 K in one interval, so it halves again.','After the next interval the temperature excess is {answer}.'],'Equal times give equal ratios of excess temperature.',mode='as_given')
n('E2.2','A body obeys Newton’s cooling law with surroundings at 290 K. It cools from 310 K to 300 K in 180 s. Its time to cool from 300 K to 295 K is',
 [('room',290,'K','290 K'),('a',310,'K','310 K'),('b',300,'K','300 K'),('time1',180,'s','180 s'),('c',295,'K','295 K')],[('time2','s','time2=time1*ln((b-room)/(c-room))/ln((a-room)/(b-room))','integrated Newton cooling')],('s','s'),['time2','time2/2','2*time2','time2*3/2'],
 ['Halving the absolute temperature drop does not halve time when the excess also halves.','Both intervals reduce excess by the same factor.','This uses a mean-temperature estimate where the exact excess ratios already match.'],
 ['For Newton cooling, t = ln(θ_initial/θ_final)/K.','Each interval halves the excess over the surroundings.','The two cooling intervals have equal duration: {answer}.'],'The logarithm involves excess temperature, not absolute temperature.')
c('E2.3','Equal-mass bodies P and Q cool under Newton’s law with the same heat-loss coefficient h. The plotted logarithms use θ = T − T_room. Which specific-heat relation follows from the slopes?',
 ['c_Q = c_P/2','c_Q = 2c_P','c_Q = c_P','c_Q = c_P/4'],
 ['The slope of ln θ against time is −h/(mc).','The magnitude of Q’s slope is twice that of P.','At the same mass and h, c_Q = c_P/2.'],
 ['A steeper cooling line means a smaller heat capacity.','Equal heat capacities would give equal slopes.','The heat capacity depends on the first power of the inverse slope, not its square.'],'The magnitude of a log-cooling slope is inversely proportional to heat capacity.',graph(dict(label='t / min',min=0,max=6,ticks=1),dict(label='ln(θ / K)',min=0,max=4,ticks=1),[{'id':'P','type':'line','from':[0,3.6],'to':[5,2.6],'label':'P','color':'a'},{'id':'Q','type':'line','from':[0,3.6],'to':[5,1.6],'label':'Q','color':'v'}]))
c('E3.1','Uniform-temperature solid spheres P and Q have radii r and 3r, identical material and surface finish. In vacuum at the same temperature in the same enclosure, what is the ratio of their instantaneous temperature-fall rates?',
 ['P cools three times as fast as Q','Q cools three times as fast as P','P cools nine times as fast as Q','Their temperature-fall rates are equal'],
 ['At equal temperature and emissivity, radiative loss scales with area, hence radius squared.','Heat capacity scales with volume, hence radius cubed.','The temperature-fall rate scales as 1/r, so P cools three times as fast as Q.'],
 ['This reverses the area-to-volume effect.','Nine is the area ratio, not the temperature-rate ratio.','Equal material and temperature do not make their area-to-capacity ratios equal.'],'A heat-loss rate and a temperature-fall rate are different quantities.')
c('E3.2','For a body losing energy only by radiation to an enclosure at absolute temperature T₀, which condition justifies replacing the net fourth-power law by Newton’s linear cooling law?',
 ['|T − T₀| is much smaller than T₀','T is much larger than T₀','T₀ is zero','The emissivity is exactly unity'],
 ['Write T = T₀ + δT and expand T⁴ about T₀.','When |δT| ≪ T₀, terms beyond 4T₀³δT are negligible.','The net radiation becomes linear when |T − T₀| is much smaller than T₀.'],
 ['A large temperature difference invalidates the linear expansion.','At zero enclosure temperature, the net loss remains proportional to T⁴.','Being a black body fixes emissivity but does not make the fourth-power law linear.'],'Newton’s radiative limit is a small fractional absolute-temperature excess.')
c('E3.3','A uniform-temperature black body with constant heat capacity cools only by radiation into space at 0 K. If its initial temperature is doubled, the time to reach half its own initial temperature becomes',
 ['One-eighth of the former time','One-sixteenth of the former time','Half the former time','Twice the former time'],
 ['The energy balance is C dT/dt = −σAT⁴.','Integrating from T_i to T_i/2 gives t = [C/(3σA)]·7/T_i³.','Doubling T_i reduces this time to one-eighth of its former value.'],
 ['Fourth-power instantaneous power must be integrated while temperature changes.','The integrated time scales as T_i⁻³, not T_i⁻¹.','The hotter body radiates faster and takes less time for the specified fractional cooling.'],'Integrated radiative cooling into cold space scales with inverse initial temperature cubed.')

exec((D/'additional_items.py').read_text(),globals())
for code,diff in {'A4.2':4,'D1.1':1,'D1.3':1,'B5.2':1}.items():
 items[code]['difficulty']=diff;V[code]['difficulty']=diff
assert set(items)==set(V),(set(V)-set(items))
items['D1.2']['nature']='statements';V['D1.2']['nature']='statements'
V['B5.3']['name']='Reversible heat and entropy';V['B5.3']['form']='Identify reversible heat transfer and use supplied entropy relation for an isothermal phase transition'
# Attach formula and misconception metadata directly to their authored forms.
for code,it in items.items():
 V[code]['formulas']=[s['equation'] for s in it['plan']['steps']] if it['plan'] else []
 V[code]['common_mistakes']=list(it['distractors'].values())
 if it['figure']:
  V[code]['figure']=True
  V[code]['figure_idea']=it['figure']['caption']
(D/'pattern_tree.json').write_text(json.dumps(tree,ensure_ascii=False,indent=2)+'\n')
(D/'drafts').mkdir(exist_ok=True)
for m in tree['models']:
 for l in m['levels']:
  (D/'drafts'/f'{l["code"]}.json').write_text(json.dumps(dict(items=[items[v['code']] for v in l['variants']]),ensure_ascii=False,indent=2)+'\n')
print('Wrote',len(items),'items;',sum(bool(x['plan']) for x in items.values()),'numeric plans;',sum(bool(x['figure']) for x in items.values()),'figures')
for code,it in items.items():
 if it['plan']: print(code,it['options'][it['answer']-1])
