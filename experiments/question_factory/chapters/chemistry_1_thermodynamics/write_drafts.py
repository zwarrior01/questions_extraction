"""Original chapter questions and reproducible numerical plans. No reference wording is imported."""
from pathlib import Path
import json,sys,copy
P=Path(__file__).resolve().parent
T=json.loads((P/'pattern_tree.json').read_text())
V={v['code']:v for m in T['models'] for l in m['levels'] for v in l['variants']}
ROOT=P.parents[3]
sys.path.insert(0,str(ROOT/'experiments/wordless'))
from wsp.cli import check
ITEMS={}
ASKS={
 'A1.1':'Classify the vessel and its contents by their permitted exchanges.',
 'A1.2':'Identify the energy combination fixed by the two endpoint states.',
 'A1.3':'Identify the pair of properties unchanged by dividing the sample.',
 'A1.4':'Identify the correct statements about energy and process constraints.',
 'A2.1':'Find the signed change in internal energy.',
 'A2.2':'Identify the signs of heat, work and internal-energy change during stirring.',
 'A2.3':'Relate net heat input to work output over the cycle.',
 'A2.4':'Find the enthalpy change from the endpoint properties.',
 'A3.1':'Find the pressure–volume work on the expanding gas.',
 'A3.2':'Compare the heat absorbed on reversible and irreversible isothermal paths.',
 'A3.3':'Compare signed work and heat along the two plotted paths.',
 'A4.1':'Identify the reaction with an enthalpy correction of −2RT.',
 'A4.2':'Find the molar combustion internal energy from the calorimeter readings.',
 'A4.3':'Identify which heating constraint gives the greater temperature rise.',
 'A4.4':'Find the final temperature after reversible adiabatic expansion.',
 'B1.1':'Identify the equation defining a standard molar formation enthalpy.',
 'B1.2':'Find the enthalpy after reversing and rescaling the reaction.',
 'B1.3':'Express the reaction enthalpy using the given formation enthalpies.',
 'B1.4':'Compare the heat released per gram by the two fuels.',
 'B2.1':'Express the missing signed enthalpy step in terms of the two given steps.',
 'B2.2':'Find the target reaction enthalpy by combining the supplied reactions.',
 'B2.3':'Infer the relative enthalpies and the sign of the isomer conversion.',
 'B2.4':'Find the combustion heat of the mixture from its oxygen uptake.',
 'B3.1':'Relate mean bond enthalpy to atomisation and successive bond dissociation.',
 'B3.2':'Express the reaction enthalpy using the given bond enthalpies.',
 'B3.3':'Find the H−Br bond enthalpy.',
 'B4.1':'Identify the lattice dissociation process with gaseous ions.',
 'B4.2':'Find the positive lattice dissociation enthalpy.',
 'B4.3':'Determine the dissolution heat sign and whether spontaneity is possible.',
 'B5.1':'Determine how doubling both concentrations changes the temperature rise.',
 'B5.2':'Find the weak-acid neutralisation enthalpy.',
 'B5.3':'Find the enthalpy per mole for dilution from the first solution to the second at T₂.',
 'C1.1':'Identify the process that does not increase the substance’s entropy.',
 'C1.2':'Identify the reaction expected to have positive standard reaction entropy.',
 'C1.3':'Explain what the slow diamond conversion implies about spontaneity and rate.',
 'C2.1':'Find the molar entropy of fusion at equilibrium.',
 'C2.2':'Express standard reaction entropy using the supplied molar entropies.',
 'C2.3':'Find the molar entropy change between the stated gas states.',
 'C2.4':'Compare the normal boiling temperatures using Trouton’s rule.',
 'C3.1':'Identify the restriction on the sum of the two entropy changes.',
 'C3.2':'Determine energy, temperature and entropy changes on ideal-gas mixing.',
 'C3.3':'Find the condition for the process to be spontaneous.',
 'D1.1':'Identify the temperature range of thermodynamic favourability.',
 'D1.2':'Find the temperature above which the Gibbs-energy change is negative.',
 'D1.3':'Express reaction Gibbs energy using internal energy and entropy.',
 'D2.1':'Find the standard reaction Gibbs energy from the equilibrium constant.',
 'D2.2':'Determine the signs of standard and actual reaction Gibbs energies.',
 'D2.3':'Determine how heating changes the equilibrium constant.',
 'D3.1':'Find the coupling ratio required for a favourable overall change.',
 'D3.2':'Infer reaction entropy and heat-capacity change from the temperature dependence.',
 'E1.1':'Compare the perfect crystal’s molar entropy at 0 K and 298 K.',
 'E1.2':'Explain the residual entropy caused by frozen orientation disorder.',
 'E1.3':'Express absolute molar entropy including the melting contribution.',
 'E2.1':'Find the maximum electrical work delivered per mole of reaction.',
 'E2.2':'Find reaction entropy and enthalpy from the cell’s temperature dependence.',
 'E3.1':'Determine the efficiency change when both reservoir temperatures rise equally.',
 'E3.2':'Find the heat rejected by the reversible refrigerator.',
 'E3.3':'Find the intermediate temperature from the engines’ work-output ratio.'
}

def add(code,q,right,wrong,steps,attack,remember,figure=None,plan=None):
 v=V[code]; assert len(wrong)==3 and 2<=len(steps)<=5
 # Rotate the answer position; distractor explanations travel with their options.
 opts=[right]+[x[0] for x in wrong]; reasons=[None]+[x[1] for x in wrong]
 r=len(ITEMS)%4; opts=opts[-r:]+opts[:-r] if r else opts; reasons=reasons[-r:]+reasons[:-r] if r else reasons
 ans=next(i+1 for i,x in enumerate(reasons) if x is None)
 if plan:
  # Plan option metadata is rotated together with the displayed choices.
  po=plan['options']; po=po[-r:]+po[:-r] if r else po
  plan['options']=[dict(x,label='abcd'[i]) for i,x in enumerate(po)]
  rep=check(plan).report(); assert rep['ok'],(code,rep)
 sol=dict(title=v['name'],ask=ASKS[code],plan=attack,steps=[dict(title=t,lines=ls if isinstance(ls,list) else [ls]) for t,ls in steps],mistake=v['common_mistakes'][0],remember=remember)
 ITEMS[code]=dict(variant=code,question=q,options=opts,answer=ans,nature=v['nature'],difficulty=v['difficulty'],figure=figure,explanation=[s for _,ls in steps for s in (ls if isinstance(ls,list) else [ls])],distractors={str(i+1):x for i,x in enumerate(reasons) if x},chunk_ids=v['chunk_ids'],solution=sol,plan=plan)
 assert v['nature']=='statements' or len(q.split())<=39,(code,len(q.split()))

def quantity(i,unit,role,quote=None,value=None,symbol=None):
 d=dict(id=i,symbol=symbol or i,unit=unit,role=role)
 if quote is not None:d['quote']=quote
 if value is not None:d['value']=str(value)
 if role in ('find','intermediate'):d['allow_negative']=True
 return d

def num(code,q,qs,eqs,target,unit,display_unit,bad_factors,bad_reasons,steps,attack,remember):
 plan=dict(schema='wsp-1',id=code,subject='chemistry',question=q,unit_mode='si',quantities=qs,steps=[dict(find=i,equation=e,law=law) for i,e,law in eqs],figure=None)
 rep=check(plan).report(); assert rep['ok'],(code,rep)
 value=rep['answers'][target]['value']
 # The solver supplies the key value. Arithmetic for distractors is performed by Python.
 vals=[value]+[value*f for f in bad_factors]
 def fmt(x):return format(x,'.3g').replace('e+','e')
 def display(x):
  s=fmt(x)
  if 'e' in s:
   a,b=s.split('e'); sup=str(int(b)).translate(str.maketrans('-0123456789','⁻⁰¹²³⁴⁵⁶⁷⁸⁹'));s=a+' × 10'+sup
  return s.replace('-','−')+' '+display_unit
 plan['options']=[dict(label='abcd'[i],value=fmt(x),unit=unit) for i,x in enumerate(vals)]
 plan['answer_for_options']=target
 answer=display(value)
 worksteps=[(title,[s.replace('{answer}',answer) for s in (lines if isinstance(lines,list) else [lines])]) for title,lines in steps]
 add(code,q,answer,[(display(x),reason) for x,reason in zip(vals[1:],bad_reasons)],worksteps,attack,remember,plan=plan)

add('A1.1','A sealed copper vessel containing a reacting mixture is immersed in a water bath. Taking the vessel and contents as the system, it is',
 'closed, since energy can cross its boundary but matter cannot',[
 ('open, since heat can cross its boundary','An open system must also permit matter transfer.'),
 ('isolated, since its contents cannot escape','Sealing prevents matter transfer; the conducting wall still permits heat transfer.'),
 ('isolated, since the bath maintains its temperature','Constant temperature does not prevent heat exchange.')],
 [('Inspect the boundary','The seal prevents matter from crossing the boundary.'),('Identify permitted exchange','Copper permits heat exchange with the bath, so the system is closed.')],
 'Classify the system by the exchanges allowed across its boundary.','A closed system may exchange energy without exchanging matter.')
add('A1.2','An ideal gas passes between the same initial and final states by two different paths. Which quantity must have the same value for both paths?',
 'q + w', [('q','Heat depends on the path followed.'),('w','Work depends on the path followed.'),('q − w','The chemistry first law fixes the sum, not the difference, of heat and work.')],
 [('Apply conservation of energy','With work positive on the gas, ΔU = q + w.'),('Use state independence','The endpoints fix ΔU; therefore q + w is the same for both paths.')],
 'Identify the combination equal to a state-function change.','A fixed change in internal energy can have different heat and work contributions.')
add('A1.3','A homogeneous liquid sample is divided into two equal portions at unchanged temperature and pressure. Which pair remains unchanged for either portion?',
 'Density and molar heat capacity', [('Volume and heat capacity','Volume and total heat capacity each fall to half their original values.'),('Internal energy and density','Density stays fixed, but internal energy is extensive.'),('Enthalpy and molar volume','Molar volume stays fixed, but total enthalpy is halved.')],
 [('Separate total from molar properties','Mass, volume, enthalpy and total heat capacity scale with the amount.'),('Compare intensive properties','Density and molar heat capacity depend on the state and composition, so both remain unchanged.')],
 'Check which properties scale with the amount of liquid.','Dividing a homogeneous sample changes extensive properties, not intensive ones.')
num('A2.1','A closed system releases 360 J of heat while 220 J of work is done on it. Its change in internal energy is',
 [quantity('Qout','J','given','360 J','360'),quantity('win','J','given','220 J','220'),quantity('q','J','intermediate'),quantity('dU','J','find','change in internal energy')],
 [('q','q = -Qout','heat sign convention'),('dU','dU = q+win','first law')],'dU','J','J',[-1,580/140,-580/140],
 ['Reversing the signs of both energy transfers gives this value.','Adding the magnitudes treats work supplied as another energy loss.','Adding the magnitudes treats heat released as heat absorbed.'],
 [('Assign transfer signs','Heat leaves the system, so q = −360 J; work on it is w = +220 J.'),('Apply the first law','ΔU = q + w = {answer}.')],
 'Assign chemistry signs to heat and work, then add them.','Energy entering the system contributes positively to ΔU.')
add('A2.2','A liquid warms when a paddle is rotated in a closed, rigid, thermally insulated vessel. Which relation describes the liquid during stirring?',
 'q = 0, w > 0 and ΔU > 0', [('q > 0, w = 0 and ΔU > 0','Warming alone does not prove heat entered; the insulating wall prevents heat transfer.'),('q = 0, w = 0 and ΔU = 0','Rigidity prevents volume work, but the paddle still supplies shaft work.'),('q = 0, w < 0 and ΔU < 0','The paddle does work on the liquid, which is positive in the chemistry convention.')],
 [('Identify the transfer','Insulation gives q = 0; the paddle transfers energy as work on the liquid.'),('Apply the first law','ΔU = w > 0, hence q = 0, w > 0 and ΔU > 0.')],
 'Distinguish work through the paddle from heat through the wall.','A rigid insulated system can still receive non-expansion work.')
add('A2.3','A gas completes a cycle and delivers net work W to the surroundings. Taking W as positive, which statement about the cycle is correct?',
 'ΔU = 0 and net heat absorbed is W', [('ΔU = W and net heat absorbed is zero','Internal energy returns to its starting value over a cycle.'),('ΔU = 0 and net heat released is W','Work output requires equal net heat input, not heat output.'),('ΔU = −W and net heat absorbed is W','The return to the starting state requires zero net change in internal energy.')],
 [('Use the endpoint condition','A cycle returns the gas to its initial state, giving ΔU = 0.'),('Balance transfers','Work on the gas is −W; 0 = q − W gives net heat absorbed equal to W.')],
 'Use the cyclic change in internal energy before applying energy conservation.','Net heat input equals net work output for a complete cycle.')
num('A3.1','A gas expands from 2.0 L to 5.0 L against a constant external pressure of 1.5 bar. The pressure–volume work on the gas is',
 [quantity('Vi','L','given','2.0 L','2.0'),quantity('Vf','L','given','5.0 L','5.0'),quantity('p','bar','given','1.5 bar','1.5'),quantity('w','J','find','work on the gas')],
 [('w','w = -p*(Vf-Vi)','pressure-volume work')],'w','J','J',[-1,0.01,2],
 ['Expansion work on the gas is negative, not positive.','The bar-litre to joule conversion has been omitted.','The volume change has been doubled.'],
 [('Choose the pressure','For constant external pressure, w = −p_ext(Vf − Vi).'),('Use compatible units','Substitute the given pressure and volume change to obtain w = {answer}.')],
 'Use external pressure and let the solver convert bar and litres.','Expansion makes pressure–volume work on the gas negative.')
add('A3.2','Identical ideal-gas samples expand isothermally between the same two volumes, reversibly or against constant external pressure equal to the final pressure. Which comparison of heat absorbed is correct?',
 'q_rev > q_irr > 0', [('q_irr > q_rev > 0','The reversible expansion delivers the greatest work between these states.'),('q_rev = q_irr > 0','Equal endpoints fix ΔU, but do not fix heat for different paths.'),('q_rev = q_irr = 0','Isothermal ideal-gas expansion has ΔU = 0, but heat balances nonzero work.')],
 [('Use the isothermal condition','For an ideal gas ΔU = 0, so heat absorbed equals work delivered.'),('Compare work areas','The reversible curve lies above the final-pressure line during expansion; therefore q_rev > q_irr > 0.')],
 'Compare work output and then use ΔU = 0.','Reversible isothermal expansion gives maximum work output between fixed states.')
Fpv=dict(fig='graph',params=dict(x=dict(label='V',min=0,max=5),y=dict(label='p',min=0,max=4),items=[
 dict(type='line',id='ab',**{'from':[1,3],'to':[4,3]},color='a'),dict(type='line',id='bc',**{'from':[4,3],'to':[4,1]},color='a'),dict(type='line',id='ad',**{'from':[1,3],'to':[1,1]},color='v'),dict(type='line',id='dc',**{'from':[1,1],'to':[4,1]},color='v'),
 dict(type='point',id='A',at=[1,3],label='A'),dict(type='point',id='B',at=[4,3],label='B'),dict(type='point',id='C',at=[4,1],label='C'),dict(type='point',id='D',at=[1,1],label='D')]),caption='Two quasistatic paths from A to C; axes use arbitrary common units.')
add('A3.3','An ideal gas follows either quasistatic path ABC or ADC shown in the p–V diagram. Comparing the two paths from A to C, which relation holds?',
 'w_ABC < w_ADC and q_ABC > q_ADC', [('w_ABC > w_ADC and q_ABC < q_ADC','Larger expansion area means more negative work on the gas, not more positive work.'),('w_ABC = w_ADC and q_ABC = q_ADC','Equal endpoints do not make the work areas equal.'),('w_ABC < w_ADC and q_ABC < q_ADC','For equal ΔU, more negative work requires more heat absorbed.')],
 [('Compare the work areas','Vertical legs do no volume work; AB has greater pressure than DC, so w_ABC < w_ADC.'),('Use identical endpoints','Both paths have the same ΔU. Since q = ΔU − w, q_ABC > q_ADC.')],
 'Compare signed areas, then hold the state-function change fixed.','More work delivered along one path requires more heat input for the same endpoints.',figure=Fpv)
add('A4.1','For ideal gases at the same temperature, which reaction has ΔrH − ΔrU = −2RT? Neglect condensed-phase volume changes.',
 'N₂(g) + 3H₂(g) → 2NH₃(g)', [('H₂(g) + I₂(g) → 2HI(g)','There is no change in the total gaseous stoichiometric coefficient.'),('N₂O₄(g) → 2NO₂(g)','The gaseous coefficient increases, giving a positive correction.'),('2CO(g) + O₂(g) → 2CO₂(g)','The gaseous coefficient decreases by one, rather than by two.')],
 [('Count gaseous species','ΔrH − ΔrU = Δn_gRT; only gaseous stoichiometric coefficients enter Δn_g.'),('Apply the count','For N₂(g) + 3H₂(g) → 2NH₃(g), Δn_g = 2 − 4 = −2, giving ΔrH − ΔrU = −2RT.')],
 'Count gaseous coefficients without including condensed species.','Physical states determine the enthalpy–internal-energy correction.')
num('A4.2','Burning 0.0200 mol of a substance in a bomb calorimeter of total heat capacity 8.00 kJ K⁻¹ raises its temperature by 1.50 K. Its molar combustion internal energy is',
 [quantity('n','mol','given','0.0200 mol','0.0200'),quantity('C','kJ K^-1','given','8.00 kJ K⁻¹','8.00'),quantity('dT','K','given','1.50 K','1.50'),quantity('qr','kJ','intermediate'),quantity('Um','kJ mol^-1','find','molar combustion internal energy')],
 [('qr','qr = -C*dT','calorimetry'),('Um','qr = n*Um','molar energy')],'Um','kJ mol^-1','kJ mol⁻¹',[-1,0.02,2],
 ['This is the calorimeter heat gain per mole, with the reaction sign reversed.','This is the heat for the sample, without division by its amount.','An extra factor of two has been introduced when converting to molar energy.'],
 [('Balance heat','The reaction loses heat equal to the calorimeter gain: q_rxn = −C_cal ΔT.'),('Convert to a molar change','At constant volume, ΔUₘ = q_rxn/n = {answer}.')],
 'Find the reaction heat with the opposite sign to the calorimeter heat, then divide by moles.','Bomb calorimetry measures constant-volume reaction energy.')
add('A4.3','Equal amounts of the same ideal gas, initially at the same temperature, receive equal heat at constant volume or constant pressure. Which sample has the greater temperature rise?',
 'The constant-volume sample, because its molar heat capacity is smaller', [('The constant-pressure sample, because expansion adds internal energy','Expansion delivers work to the surroundings; it does not add energy to the gas.'),('Both equally, because internal energy is a state function','Equal heat inputs along different constraints need not give equal final states.'),('The constant-pressure sample, because Cₚ,ₘ is smaller than Cᵥ,ₘ','For an ideal gas, Cₚ,ₘ = Cᵥ,ₘ + R, so the stated inequality is reversed.')],
 [('Compare capacities',['With only volume work, q_v = ΔU and q_p = ΔH.', 'For equal amounts, Cₚ,ₘ = Cᵥ,ₘ + R > Cᵥ,ₘ.']),('Use equal heat input','ΔT = q/(nCₘ), so the constant-volume sample has the larger temperature rise.')],
 'Use the heat-capacity relation to compare q/(nCₘ).','Constant-pressure heating spends some heat on expansion work.')
add('A4.4','An ideal gas with constant γ expands reversibly and adiabatically from volume V to rV, where r > 1. Its temperature changes from T to',
 'T r^(1−γ)', [('T r^(γ−1)','This predicts heating during a reversible adiabatic expansion.'),('T/r','This imposes the isobaric volume–temperature ratio rather than the adiabatic relation.'),('T','Constant temperature describes an isothermal change, not this adiabatic expansion.')],
 [('Use the adiabatic invariant','For a reversible adiabatic change of an ideal gas, TV^(γ−1) is constant.'),('Compare the states','T_f(rV)^(γ−1) = TV^(γ−1), hence T_f = T r^(1−γ).')],
 'Apply the reversible adiabatic temperature–volume invariant.','For γ > 1 and r > 1, reversible adiabatic expansion cools the gas.')

# Further models are authored below.
add('B1.1','At 298 K and 1 bar, which equation represents the standard molar enthalpy of formation of a compound?',
 'Na(s) + ½Cl₂(g) → NaCl(s)', [('2Na(s) + Cl₂(g) → 2NaCl(s)','The equation produces two moles of compound rather than one.'),('Na(g) + ½Cl₂(g) → NaCl(s)','Gaseous sodium is not the elemental reference state at 298 K.'),('Na⁺(aq) + Cl⁻(aq) → NaCl(s)','The reactants are aqueous ions, not elements in their reference states.')],
 [('Inspect the reactants','At 298 K the reference states are Na(s) and Cl₂(g).'),('Normalise the product','Formation enthalpy refers to one mole of compound: Na(s) + ½Cl₂(g) → NaCl(s).')],
 'Require reference-state elements and exactly one mole of product.','Standard pressure is 1 bar; a standard state can be specified at different temperatures.')
add('B1.2','For 2SO₃(g) → 2SO₂(g) + O₂(g), the reaction enthalpy is h at a specified temperature. The enthalpy for SO₂(g) + ½O₂(g) → SO₃(g) is',
 '−h/2', [('h/2','Halving the equation also requires reversing its direction and hence its sign.'),('−2h','The direction is reversed, but the equation is halved rather than doubled.'),('h','Neither the direction reversal nor the factor of one-half has been included.')],
 [('Reverse the equation','2SO₂(g) + O₂(g) → 2SO₃(g) has enthalpy −h.'),('Scale the coefficients','Divide every coefficient and the enthalpy by two to obtain −h/2.')],
 'Reverse the equation, then scale it to one mole of product.','Thermochemical enthalpy scales with the reaction as written.')
add('B1.3','For CO(g)+2H₂(g)→CH₃OH(l), let standard formation enthalpies of CO(g) and CH₃OH(l) be a and b respectively. The standard reaction enthalpy is',
 'b − a', [('a − b','This subtracts product formation enthalpy from reactant formation enthalpy.'),('b − 2a','The coefficient of CO is one, not two.'),('b + a','Reactant formation enthalpies must be subtracted, including their existing signs.')],
 [('Use formation enthalpies','ΔrH° = ΣνΔfH°(products) − ΣνΔfH°(reactants).'),('Use the elemental convention','ΔfH°[H₂(g)] = 0, giving ΔrH° = b − a.')],
 'Write the formation-enthalpy balance with the coefficients of the equation.','Reference-state elemental formation enthalpies vanish by convention.')
Fh=dict(fig='graph',params=dict(x=dict(label='route',min=0,max=5),y=dict(label='H',min=0,max=5),items=[
 dict(type='line',id='Xlevel',**{'from':[0.7,4],'to':[4.4,4]},color='ink',label='X'),dict(type='line',id='Ylevel',**{'from':[0.7,2.7],'to':[4.4,2.7]},color='ink',label='Y'),dict(type='line',id='Zlevel',**{'from':[0.7,0.8],'to':[4.4,0.8]},color='ink',label='Z'),
 dict(type='line',id='direct',**{'from':[1.1,4],'to':[1.1,0.8]},color='a',label='a'),dict(type='line',id='first',**{'from':[2.6,4],'to':[2.6,2.7]},color='v',label='b'),dict(type='line',id='missing',**{'from':[3.8,2.7],'to':[3.8,0.8]},color='v',label='c')]),caption='Signed enthalpy changes: a for X→Z, b for X→Y, c for Y→Z. No numerical scale.')
add('B2.1','The enthalpy levels X, Y and Z are shown. Signed enthalpy changes for X→Z and X→Y are a and b respectively. For Y→Z, c equals',
 'a − b', [('a + b','The first step must be subtracted from the total rather than added again.'),('b − a','This is the enthalpy for the reverse step Z→Y.'),('−a − b','This reverses the total route without making the corresponding route balance.')],
 [('Compare the two routes','Hess’s law gives ΔH(X→Z) = ΔH(X→Y) + ΔH(Y→Z).'),('Isolate the missing step','Thus a = b + c and c = a − b.')],
 'Equate the direct enthalpy change to the sum along the indirect route.','Use signed changes, even when all arrows describe downward changes.',figure=Fh)
num('B2.2','Given CuO(s)+CO(g)→Cu(s)+CO₂(g), ΔH₁=−120 kJ; Cu₂O(s)+CO(g)→2Cu(s)+CO₂(g), ΔH₂=−100 kJ. The enthalpy change for 2CuO(s)+CO(g)→Cu₂O(s)+CO₂(g) is',
 [quantity('h1','kJ','given','−120 kJ','-120'),quantity('h2','kJ','given','−100 kJ','-100'),quantity('h','kJ','find','enthalpy change')],
 [('h','h = 2*h1-h2','Hess law')],'h','kJ','kJ',[-1,340/140,20/140],
 ['The required net reaction has been reversed.','The second enthalpy has been added instead of subtracting the reversed reaction.','The first equation has not been multiplied by two.'],
 [('Combine balanced equations','Twice the first equation plus the reverse of the second cancels copper metal.'),('Combine enthalpies','The target change is ΔH = 2ΔH₁ − ΔH₂ = {answer}.')],
 'Cancel species algebraically before combining signed enthalpies.','An equation multiplied by two contributes twice its reaction enthalpy.')
add('B2.3','Isomers P and Q have identical complete-combustion products. Their molar combustion enthalpies are −a and −b, where a > b > 0. Which statement follows?',
 'P→Q is exothermic and P has higher molar enthalpy', [('P→Q is endothermic and P has lower molar enthalpy','A larger heat release to identical products means P starts at higher enthalpy.'),('P→Q is exothermic and P has lower molar enthalpy','An exothermic conversion starts from the higher-enthalpy isomer.'),('P→Q has zero enthalpy change because the formulae match','Matching molecular formulae do not imply equal enthalpies of isomers.')],
 [('Compare a common final state','H_products − H_P = −a and H_products − H_Q = −b, so H_P − H_Q = a − b > 0.'),('Find the transition direction','ΔH(P→Q) = b − a < 0: P→Q is exothermic and P has higher molar enthalpy.')],
 'Use the common combustion products to eliminate their enthalpy.','Combustion differences compare enthalpies; Gibbs energy is needed for stability at fixed T,p.')
add('B3.1','The molar gas-phase atomisation enthalpy of methane is A. What can be concluded about its mean C−H bond enthalpy and successive C−H dissociation enthalpies?',
 'The mean is A/4; successive values need not be equal', [('The mean is A; successive values are all A','Total atomisation breaks four bonds, so it is not the mean for one bond.'),('The mean is A/4; successive values must all be A/4','Equivalent bonds in intact methane do not imply identical energies after successive removals.'),('The mean is 4A; successive values need not be equal','The total must be divided by the number of bonds rather than multiplied by it.')],
 [('Count the bonds','Complete atomisation of CH₄ breaks four C−H bonds.'),('Distinguish a mean from individual steps','Their mean enthalpy is A/4; successive fragments differ, so successive dissociation enthalpies need not be equal.')],
 'Average the total atomisation enthalpy over the four bonds.','Mean bond enthalpy summarises a total; it need not equal each sequential value.')
add('B3.2','For C₂H₂(g)+2H₂(g)→C₂H₆(g), write p=D(C≡C), q=D(C−C), r=D(H−H), s=D(C−H). The bond-enthalpy estimate of ΔrH is',
 'p + 2r − q − 4s', [('p + 2r − q − 6s','Two C−H bonds already exist in the reactant, so only four additional ones are formed.'),('q + 4s − p − 2r','This uses bonds formed minus bonds broken, reversing the enthalpy sign.'),('p + r − q − 4s','Two H−H bonds are broken, one from each H₂ molecule.')],
 [('Cancel unchanged bonds','Both sides contain two corresponding C−H bonds; the net change breaks C≡C and two H−H bonds.'),('Count newly formed bonds','Formation of one C−C and four additional C−H bonds releases energy, giving p + 2r − q − 4s.')],
 'Count net bond changes and subtract formation energies from breaking energies.','Bond-enthalpy estimates apply to gas-phase species.')
num('B3.3','For H₂(g)+Br₂(g)→2HBr(g), ΔrH=−90 kJ mol⁻¹. Given D(H−H)=440 kJ mol⁻¹ and D(Br−Br)=190 kJ mol⁻¹, the H−Br bond enthalpy is',
 [quantity('h','kJ mol^-1','given','−90 kJ mol⁻¹','-90'),quantity('dh','kJ mol^-1','given','440 kJ mol⁻¹','440'),quantity('db','kJ mol^-1','given','190 kJ mol⁻¹','190'),quantity('dx','kJ mol^-1','find','H−Br bond enthalpy')],
 [('dx','h = dh+db-2*dx','bond enthalpy')],'dx','kJ mol^-1','kJ mol⁻¹',[2,0.75,-1],
 ['Two H−Br bonds form in the reaction; division by two has been missed.','The exothermic reaction enthalpy has been inserted with its sign reversed.','Bond dissociation requires energy and has positive enthalpy.'],
 [('Write a bond balance','ΔrH = D(H−H) + D(Br−Br) − 2D(H−Br).'),('Solve for one bond','Substitution of the given data gives D(H−Br) = {answer}.')],
 'Balance the energy to break reactant bonds against the energy from forming two product bonds.','The reaction enthalpy and a bond dissociation enthalpy have different sign meanings.')
add('B4.1','Which process represents lattice dissociation enthalpy of magnesium chloride, using the positive dissociation convention?',
 'MgCl₂(s) → Mg²⁺(g) + 2Cl⁻(g)', [('Mg²⁺(g) + 2Cl⁻(g) → MgCl₂(s)','This is lattice formation, the reverse of lattice dissociation.'),('MgCl₂(s) → Mg²⁺(aq) + 2Cl⁻(aq)','This includes hydration and represents dissolution into water.'),('MgCl₂(s) → Mg(g) + 2Cl(g)','These products are neutral gaseous atoms rather than gaseous ions.')],
 [('Apply the convention','Lattice dissociation separates one mole of ionic solid into its constituent gaseous ions.'),('Preserve charge and stoichiometry','Each formula unit gives one Mg²⁺ and two Cl⁻ ions: MgCl₂(s) → Mg²⁺(g) + 2Cl⁻(g).')],
 'Check the phase, charge and stoichiometric coefficient of each product.','Specify lattice formation or dissociation before assigning its sign.')
num('B4.2','For KCl(s), ΔfH°=−440 kJ mol⁻¹. Given K sublimation 90 kJ mol⁻¹, ionisation 420 kJ mol⁻¹, Cl₂ dissociation 240 kJ mol⁻¹ and Cl electron-gain enthalpy −350 kJ mol⁻¹, the lattice dissociation enthalpy is',
 [quantity('hf','kJ mol^-1','given','−440 kJ mol⁻¹','-440'),quantity('sub','kJ mol^-1','given','90 kJ mol⁻¹','90'),quantity('ion','kJ mol^-1','given','420 kJ mol⁻¹','420'),quantity('dis','kJ mol^-1','given','240 kJ mol⁻¹','240'),quantity('eg','kJ mol^-1','given','−350 kJ mol⁻¹','-350'),quantity('lat','kJ mol^-1','find','lattice dissociation enthalpy')],
 [('lat','hf = sub+ion+dis/2+eg-lat','Born Haber cycle')],'lat','kJ mol^-1','kJ mol⁻¹',[-1,840/720,1420/720],
 ['This has the sign of lattice formation rather than dissociation.','A whole mole of Cl₂ has been dissociated instead of half a mole.','The negative electron-gain enthalpy has been treated as positive.'],
 [('Build the gaseous-ion route','The route costs ΔsubH + IE + ½D(Cl₂) + ΔegH.'),('Close the Hess cycle','ΔfH° = ΔsubH + IE + ½D + ΔegH − L, giving L = {answer}.')],
 'Compare formation from elements with formation through gaseous ions.','Lattice dissociation is positive; electron-gain enthalpy must retain its supplied sign.')
add('B4.3','An ionic solid has lattice dissociation enthalpy L and combined ionic hydration enthalpy −h, where L > h > 0. Its dissolution is',
 'endothermic, but can be spontaneous if the entropy contribution is sufficient', [('exothermic, because hydration releases heat','The lattice cost exceeds the heat released on hydration.'),('endothermic, and therefore impossible at every temperature','Positive enthalpy alone does not rule out a negative Gibbs-energy change.'),('thermoneutral, because hydration exactly reverses lattice dissociation','Hydration forms aqueous ions, not the original crystal, and L is greater than h.')],
 [('Combine the enthalpies','ΔsolH = L − h > 0, so dissolution is endothermic.'),('Check the missing criterion','ΔG = ΔH − TΔS can still be negative: dissolution can be spontaneous with sufficient entropy gain.')],
 'Determine the heat sign first, then distinguish it from the Gibbs-energy criterion.','Solubility cannot be decided from the sign of solution enthalpy alone.')
add('B5.1','Equal volumes of dilute HCl and NaOH solutions of concentration c are mixed adiabatically. If both concentrations are doubled with volumes unchanged, the temperature rise approximately',
 'doubles', [('remains unchanged','The amount neutralised doubles while the solution heat capacity is approximately unchanged.'),('becomes four times as large','Neutralisation depends on the limiting reacting amount, not the product of the concentrations.'),('halves','The solution heat capacity is approximately fixed, whereas heat release increases.')],
 [('Compare reaction extents','Doubling both concentrations doubles the moles of water formed and hence doubles the heat released.'),('Compare heat capacities','For dilute solutions of the same total volume, heat capacity is approximately unchanged; the temperature rise doubles.')],
 'Compare heat released and total solution heat capacity separately.','In dilute solutions, reaction heat scales with moles neutralised.')
add('B5.2','At the same temperature, a weak monoprotic acid has endothermic ionisation enthalpy i. Strong-acid–strong-base neutralisation has enthalpy −h, with h > i > 0. Weak-acid neutralisation has enthalpy',
 'i − h', [('−i − h','Endothermic ionisation consumes energy; it does not add to the released heat.'),('h − i','This reverses the sign of the overall neutralisation reaction.'),('−h','This neglects the energy consumed in ionising the weak acid.')],
 [('Resolve the route','HA(aq) → H⁺(aq) + A⁻(aq) requires enthalpy i.'),('Add neutralisation','H⁺(aq) + OH⁻(aq) → H₂O(l) contributes −h, giving i − h.')],
 'Add weak-acid ionisation to the common hydrogen-ion neutralisation step.','Endothermic ionisation makes weak-acid neutralisation less exothermic.')
add('B5.3','At T₁, molar solution enthalpies at two dilutions are a and b, with constant reaction heat-capacity changes u and v, respectively. Enthalpy per mole for dilution from the first to the second at T₂ is',
 '(b − a) + (v − u)(T₂ − T₁)', [('(a − b) + (u − v)(T₂ − T₁)','This gives the enthalpy for reversing the dilution.'),('(b − a) + (v + u)(T₂ − T₁)','The two solution routes are subtracted, so their heat-capacity changes must also be subtracted.'),('(b − a) + (v − u)(T₁ − T₂)','The temperature correction uses final temperature minus initial temperature.')],
 [('Subtract solution routes','At T₁, dilution enthalpy is b − a and its reaction heat-capacity change is v − u.'),('Apply the temperature correction','Kirchhoff’s relation gives ΔdilH(T₂) = (b − a) + (v − u)(T₂ − T₁).')],
 'Form the difference of solution routes, then apply the constant-heat-capacity correction.','Subtract both enthalpy and heat-capacity changes when subtracting reaction routes.')
add('C1.1','Which process does NOT increase the entropy of the substance undergoing the change?',
 'Deposition of a vapour as a crystalline solid', [('Sublimation of a molecular solid','Sublimation disperses the molecules into the gas phase.'),('Melting of a crystalline solid at its melting point','Melting reduces crystalline order and has positive entropy of fusion.'),('Reversible heating of a solid with positive heat capacity','Reversible heating adds positive entropy through dS = C dT/T.')],
 [('Compare ordering','A crystalline solid has more positional order than its vapour.'),('Identify the decrease','Deposition converts vapour into an ordered crystal, decreasing the substance’s entropy.')],
 'Compare the initial and final degrees of molecular dispersion.','A system can lose entropy while its surroundings gain more entropy.')
add('C1.2','Which transformation is expected to have a positive standard reaction entropy change?',
 'NH₄Cl(s) → NH₃(g) + HCl(g)', [('2NO₂(g) → N₂O₄(g)','Association lowers the number of independently moving gaseous molecules.'),('H₂O(g) → H₂O(l)','Condensation restricts molecular dispersion.'),('CO(g) + Cl₂(g) → COCl₂(g)','Combining two gaseous molecules into one generally lowers entropy for this reaction.')],
 [('Compare molecular dispersion','Producing gases from an ionic crystal greatly increases the accessible molecular arrangements.'),('Identify the gas-forming change','NH₄Cl(s) → NH₃(g) + HCl(g) has the expected positive reaction entropy change.')],
 'Compare phases and the production or consumption of gaseous particles.','Gas-mole counting gives a trend; quantitative reaction entropy uses tabulated molar entropies.')
add('C1.3','Diamond converts to graphite extremely slowly at room temperature despite being thermodynamically less stable. This observation shows that a spontaneous process',
 'can be very slow because thermodynamics does not determine its activation barrier', [('must have a positive Gibbs-energy change when it is slow','The sign of Gibbs energy determines direction, not the speed of conversion.'),('must release heat at a measurable rate','An extremely slow process can have an immeasurably small heat-release rate.'),('requires a continuous supply of external work','Thermodynamic favourability does not imply a continuous external-work requirement.')],
 [('Separate direction and rate','Thermodynamics describes whether a change is favourable under specified conditions.'),('Interpret the slow conversion','A large activation barrier can make a favourable conversion very slow; spontaneity does not determine its rate.')],
 'Distinguish thermodynamic favourability from the kinetic barrier.','A spontaneous reaction may require initiation and may then proceed slowly.')
num('C2.1','A pure solid melts reversibly at 320 K with molar enthalpy of fusion 9.60 kJ mol⁻¹. Its molar entropy change on melting is',
 [quantity('Tm','K','given','320 K','320'),quantity('Hf','kJ mol^-1','given','9.60 kJ mol⁻¹','9.60'),quantity('Sm','J mol^-1 K^-1','find','molar entropy change')],
 [('Sm','Sm = Hf/Tm','entropy of phase transition')],'Sm','J mol^-1 K^-1','J mol⁻¹ K⁻¹',[-1,0.001,2],
 ['This is the entropy sign for freezing, the reverse transition.','The fusion enthalpy in kilojoules has not been converted to joules.','The entropy for two moles has been used instead of the molar value.'],
 [('Use reversible phase equilibrium','At the melting point, ΔS_fus,ₘ = ΔH_fus,ₘ/Tₘ.'),('Evaluate with compatible units','Substitution gives ΔS_fus,ₘ = {answer}.')],
 'Divide the reversible molar fusion heat by the absolute melting temperature.','An equilibrium phase change can have nonzero system entropy change and zero total entropy production.')
add('C2.2','For 2NO(g)+O₂(g)→2NO₂(g), let standard molar entropies be a, b and c for NO, O₂ and NO₂ respectively. The standard reaction entropy is',
 '2c − 2a − b', [('2c − 2a','Elemental O₂ has nonzero absolute entropy at the specified nonzero temperature.'),('c − a − b','This omits the coefficients of NO and NO₂.'),('2a + b − 2c','This evaluates the entropy change for the reverse reaction.')],
 [('Apply a stoichiometric sum','Standard reaction entropy is the products’ sum minus the reactants’ sum.'),('Retain elemental entropy','Use every coefficient, including the O₂ term: ΔrS° = 2c − 2a − b.')],
 'Multiply each absolute molar entropy by its reaction coefficient.','An element’s standard molar entropy is not set to zero at room temperature.')
add('C2.3','An ideal gas with constant Cᵥ,ₘ changes from (T,V) to (rT,sV). Its entropy change per mole is',
 'Cᵥ,ₘ ln r + R ln s', [('Cᵥ,ₘ ln r − R ln s','Expansion at fixed temperature increases entropy; the volume term has a positive sign.'),('Cₚ,ₘ ln r + R ln s','The temperature term for a temperature–volume description uses Cᵥ,ₘ.'),('Cᵥ,ₘ(r − 1) + R(s − 1)','Entropy integrates dT/T and dV/V, producing logarithms rather than finite linear ratios.')],
 [('Choose a reversible route','Heat at constant V from T to rT, then expand isothermally from V to sV.'),('Add the entropy changes','The two contributions are Cᵥ,ₘ ln r and R ln s, giving Cᵥ,ₘ ln r + R ln s.')],
 'Use a reversible two-stage route between the same endpoints.','Entropy depends on endpoints even when the actual route is irreversible.')
add('C3.1','An irreversible process occurs inside an isolated composite system containing two interacting parts. What restriction applies to the entropy changes of the two parts?',
 'Their sum is positive, although either individual change may be negative', [('Each change must be positive','Heat loss from one part can reduce its entropy while the total increases.'),('Their sum is zero because no heat crosses the outer boundary','Internal entropy production can be positive without heat crossing the outer boundary.'),('Their sum is negative if the process releases heat internally','Heat release does not override the second-law requirement for the isolated whole.')],
 [('Identify the isolated whole','No entropy is carried through the outer boundary by heat or matter.'),('Apply the second law','Irreversibility produces entropy internally, so the sum is positive although either part may lose entropy.')],
 'Apply the entropy criterion to the complete isolated system.','Isolation prevents entropy transfer across the boundary, not entropy production within it.')
add('C3.2','Different ideal gases initially occupy separate equal compartments at the same temperature and pressure. The partition in their rigid insulated vessel is removed. For the combined gases,',
 'ΔU = 0, ΔT = 0 and ΔS > 0', [('ΔU = 0, ΔT = 0 and ΔS = 0','Entropy rises on mixing distinct gases even though energy and temperature remain unchanged.'),('ΔU < 0, ΔT < 0 and ΔS > 0','The insulated rigid vessel exchanges neither heat nor external work.'),('ΔU > 0, ΔT > 0 and ΔS > 0','Ideal-gas mixing at equal initial temperature supplies no energy to heat the gas mixture.')],
 [('Balance the total energy','The rigid insulated whole has q = w = 0, hence ΔU = 0 and the ideal-gas temperature stays fixed.'),('Compare the arrangements','Each distinct gas spreads through a greater volume, giving a positive mixing entropy: ΔU = 0, ΔT = 0 and ΔS > 0.')],
 'Apply the first law to the whole vessel, then assess molecular mixing.','Adiabatic mixing of distinct ideal gases can generate entropy without changing temperature.')
add('C3.3','A process at constant temperature T and pressure has ΔH = −a and ΔS_system = −b, with a,b > 0. With only pressure–volume work, spontaneity requires',
 'a > Tb', [('a < Tb','This makes the entropy decrease of the system exceed the surroundings’ entropy gain.'),('a = Tb','Equality gives zero total entropy change, the limiting equilibrium condition.'),('No condition on a and b, since heat is released','An exothermic process can still be unfavourable when its entropy loss is too large.')],
 [('Find the surroundings’ change','The reservoir receives heat a, so ΔS_surroundings = a/T.'),('Apply the universe criterion','ΔS_total = a/T − b > 0 requires a > Tb.')],
 'Add system entropy loss to the heat reservoir’s entropy gain.','At fixed T,p, ΔG < 0 and ΔS_universe > 0 express the same feasibility condition when only volume work occurs.')
add('D1.1','A reaction has temperature-independent ΔH < 0 and ΔS < 0. At constant pressure, its forward direction is thermodynamically favourable',
 'below the temperature ΔH/ΔS', [('above the temperature ΔH/ΔS','The entropy penalty grows with temperature and eventually defeats the exothermic contribution.'),('at every positive temperature','Both terms in ΔG are not negative for this sign combination.'),('at no positive temperature','At sufficiently low temperature the negative enthalpy contribution dominates.')],
 [('Inspect the signs','ΔG = ΔH − TΔS contains a negative enthalpy term and a positive entropy penalty.'),('Locate the crossing','ΔG < 0 when T < ΔH/ΔS, so the forward direction is favourable below that temperature.')],
 'Compare the negative enthalpy with the positive −TΔS term.','For negative ΔH and ΔS, increasing temperature reduces forward favourability.')
num('D1.2','A reaction has ΔH=+48.0 kJ mol⁻¹ and ΔS=+80.0 J mol⁻¹ K⁻¹, both temperature-independent. Above which temperature does ΔG become negative?',
 [quantity('H','kJ mol^-1','given','48.0 kJ mol⁻¹','48.0'),quantity('S','J mol^-1 K^-1','given','80.0 J mol⁻¹ K⁻¹','80.0'),quantity('Tc','K','find','which temperature')],
 [('Tc','H = Tc*S','Gibbs crossover')],'Tc','K','K',[0.001,2,0.5],
 ['The kilojoule-to-joule conversion has been missed.','An extra factor of two has been inserted into ΔH/ΔS.','The entropy contribution has incorrectly been doubled.'],
 [('Find the boundary','At the sign change, ΔG = ΔH − TΔS = 0.'),('Identify the favourable side','The boundary is T = ΔH/ΔS = {answer}; positive ΔS makes ΔG negative above it.')],
 'Solve ΔG = 0, then use the entropy sign to select the temperature side.','The crossover itself has ΔG = 0, not ΔG < 0.')
add('D1.3','For N₂O₄(g)→2NO₂(g) at temperature T, let ΔrU=u and ΔrS=s. Treating the gases as ideal, the reaction Gibbs energy is',
 'u + RT − Ts', [('u − RT − Ts','Dissociation increases gaseous moles, so the enthalpy correction is positive.'),('u − Ts','Internal energy cannot replace enthalpy when the gaseous stoichiometric coefficient changes.'),('u + RT + Ts','Gibbs energy subtracts TΔS rather than adding it.')],
 [('Convert internal energy to enthalpy','The gaseous coefficient increases by one, giving ΔrH = u + RT.'),('Include entropy','ΔrG = ΔrH − TΔrS = u + RT − Ts.')],
 'Apply the gas-mole correction before forming ΔH − TΔS.','The pressure–volume correction and the entropy term are separate contributions.')
num('D2.1','At 300 K, a reaction has equilibrium constant K=10. Given R=8.30 J mol⁻¹ K⁻¹ and ln 10=2.30, its standard reaction Gibbs energy is',
 [quantity('T','K','given','300 K','300'),quantity('R','J mol^-1 K^-1','given','8.30 J mol⁻¹ K⁻¹','8.30'),quantity('lnK','','given','ln 10=2.30','2.30'),quantity('G','kJ mol^-1','find','standard reaction Gibbs energy')],
 [('G','G = -R*T*lnK','standard Gibbs energy and equilibrium')],'G','kJ mol^-1','kJ mol⁻¹',[-1,0.5,2],
 ['K greater than one requires negative standard reaction Gibbs energy.','The logarithmic contribution has incorrectly been halved.','The logarithmic contribution has incorrectly been doubled.'],
 [('Use the dimensionless equilibrium constant','ΔrG° = −RT ln K.'),('Substitute the supplied logarithm','With the given rounded logarithm, ΔrG° = {answer}.')],
 'Multiply the supplied logarithm by −RT and convert the result to kilojoules.','Standard-state favourability and the actual mixture’s driving force are different questions.')
add('D2.2','At a fixed temperature, a reaction has K > 1 but its current reaction quotient satisfies Q > K. Which signs describe its standard and actual reaction Gibbs energies?',
 'ΔrG° < 0 and ΔrG > 0', [('ΔrG° < 0 and ΔrG < 0','A product-rich mixture with Q > K favours the reverse reaction.'),('ΔrG° > 0 and ΔrG < 0','Both the standard-state sign from K and the actual sign from Q/K have been reversed.'),('ΔrG° = 0 and ΔrG = 0','These equalities require K = 1 and Q = K respectively.')],
 [('Read the standard sign','K > 1 gives ΔrG° = −RT ln K < 0.'),('Read the actual sign','Q/K > 1 gives ΔrG = RT ln(Q/K) > 0, so the reverse direction is favoured.')],
 'Use K for the standard-state sign and Q/K for the actual sign.','Equilibrium requires Q = K and ΔrG = 0; it does not require ΔrG° = 0.')
add('D2.3','For a reaction with temperature-independent ΔrH° < 0, how does its equilibrium constant change on heating at fixed pressure?',
 'K decreases because d(ln K)/dT is negative', [('K increases because an exothermic reaction has negative ΔrG°','The temperature derivative of ln K is controlled by reaction enthalpy rather than the sign of ΔrG°.'),('K remains constant because it is independent of composition','Independence from the current composition does not imply independence from temperature.'),('K must become unity as soon as temperature rises','There is no universal temperature increment that sets K to unity.')],
 [('Use the temperature derivative','The van ’t Hoff relation gives d(ln K)/dT = ΔrH°/(RT²).'),('Apply the enthalpy sign','The denominator is positive, so the derivative is negative and K decreases on heating.')],
 'Inspect the sign of the van ’t Hoff temperature derivative.','Heating favours the endothermic direction of an equilibrium.')
add('D3.1','At fixed T,p, A→B has ΔG=+a and C→D has ΔG=−b, with a > b > 0. Coupling A→B to m occurrences of C→D is favourable when',
 'm > a/b', [('m < a/b','This does not provide enough negative Gibbs-energy change to offset the positive step.'),('m = a/b','Equality gives zero net driving force, not a favourable net change.'),('m > b/a','The reciprocal ratio can permit too few occurrences of the energy-supplying step.')],
 [('Add the coupled changes','For the specified coupling, ΔG_total = a − mb.'),('Require a favourable total','ΔG_total < 0 gives mb > a, hence m > a/b.')],
 'Scale each Gibbs-energy contribution with its coupling coefficient.','Coupling works through the sum of Gibbs energies for the actual net reaction.')
add('D3.2','A reaction’s standard Gibbs energy decreases linearly with temperature at constant pressure over a range. What does this imply about ΔrS° and ΔrCₚ° in that range?',
 'ΔrS° is positive and constant; ΔrCₚ° is zero', [('ΔrS° is negative and constant; ΔrCₚ° is zero','The Gibbs-energy temperature slope is the negative of reaction entropy.'),('ΔrS° is positive and increasing; ΔrCₚ° is positive','A straight line has a constant slope, so its entropy cannot increase across the range.'),('ΔrS° is zero; ΔrCₚ° is negative','Zero entropy would give a horizontal Gibbs-energy line, not a falling one.')],
 [('Interpret the slope','At fixed pressure, d(ΔrG°)/dT = −ΔrS°. A constant negative slope means constant positive ΔrS°.'),('Interpret the curvature','Since d(ΔrS°)/dT = ΔrCₚ°/T, constant reaction entropy gives ΔrCₚ° = 0.')],
 'Use the slope for entropy and the absence of curvature for heat-capacity change.','A strictly linear Gibbs-energy temperature dependence implies zero reaction heat-capacity change.')
add('E1.1','For a pure substance with a perfectly ordered crystalline ground state, which pair describes its molar entropy at 0 K and after reversible heating to 298 K?',
 'Zero at 0 K and positive at 298 K', [('Zero at both temperatures because the substance is pure','Purity does not eliminate the entropy gained on heating.'),('Positive at 0 K and zero at 298 K','This reverses both the perfect-crystal limit and the effect of heating.'),('Negative at 0 K and positive at 298 K','The third-law absolute entropy of a perfect crystal is zero, not negative, at 0 K.')],
 [('Apply the perfect-crystal limit','A unique perfectly ordered ground state has third-law entropy Sₘ(0) = 0.'),('Add the heating contribution','Reversible heating adds ∫Cₚ,ₘ/T dT and any transition contributions, giving positive entropy at 298 K.')],
 'Start from the third-law reference and consider the entropy added on heating.','Zero elemental formation enthalpy at 298 K does not imply zero absolute entropy there.')
add('E1.2','Two crystals differ only because one retains frozen molecular orientation disorder as T approaches 0 K. Compared with the perfectly ordered crystal, the disordered crystal has',
 'greater residual entropy because several molecular arrangements remain possible', [('zero residual entropy because thermal motion vanishes','Configurational disorder can remain even when thermal excitation becomes negligible.'),('negative residual entropy because the orientations are frozen','Frozen disorder leaves additional accessible arrangements; it does not make absolute entropy negative.'),('greater residual entropy because its temperature is higher','The crystals are compared in the same limiting temperature regime; the difference is configurational.')],
 [('Identify the remaining disorder','Different frozen orientations leave more than one possible molecular arrangement.'),('Compare the limiting entropies','The perfectly ordered crystal has a unique arrangement, while the disordered crystal retains greater residual entropy.')],
 'Distinguish configurational disorder from thermal excitation.','The zero-entropy third-law limit assumes a perfect ordered crystal.')
add('E1.3','A perfect crystal is heated reversibly at constant pressure from 0 to T, melting only at Tₘ<T with molar fusion enthalpy h. Its molar entropy is',
 '∫(0→Tₘ)(Cₚ,s/T′)dT′ + h/Tₘ + ∫(Tₘ→T)(Cₚ,l/T′)dT′', [
 ('∫(0→Tₘ)(Cₚ,s/T′)dT′ + ∫(Tₘ→T)(Cₚ,l/T′)dT′','This omits the finite entropy gain during melting.'),
 ('∫(0→Tₘ) Cₚ,s dT′ + h + ∫(Tₘ→T) Cₚ,l dT′','These terms have units of enthalpy rather than entropy.'),
 ('∫(0→Tₘ)(Cₚ,s/T′)dT′ + h/T + ∫(Tₘ→T)(Cₚ,l/T′)dT′','The fusion heat is exchanged at Tₘ, so its entropy contribution is h/Tₘ.')],
 [('Integrate within each phase','Starting from Sₘ(0) = 0, reversible heating contributes ∫Cₚ,ₘ(T′)/T′ dT′ separately in solid and liquid.'),('Include the phase transition','Melting adds h/Tₘ, giving ∫(0→Tₘ)(Cₚ,s/T′)dT′ + h/Tₘ + ∫(Tₘ→T)(Cₚ,l/T′)dT′.')],
 'Add reversible entropy changes for solid heating, melting and liquid heating.','A heat-capacity integral alone misses entropy jumps at first-order phase transitions.')
add('E2.1','A reversible galvanic cell at constant T,p transfers n moles of electrons per mole of reaction with positive EMF E. Its maximum electrical work delivered per mole is',
 'nFE = −ΔrG', [('−nFE = ΔrG','This is signed work on the cell; delivered work is positive for this galvanic cell.'),('nFE = −ΔrH','Some reaction energy is unavailable as useful work; the relevant potential at fixed T,p is Gibbs energy.'),('nFE = TΔrS','The entropy term alone is not the maximum non-expansion work.')],
 [('Identify the useful-work potential','At constant T,p, maximum non-expansion work delivered is −ΔrG.'),('Use the reversible cell relation','For the reaction as written, ΔrG = −nFE, so the maximum electrical work delivered is nFE = −ΔrG.')],
 'Connect reversible electrical work to the Gibbs-energy decrease.','Specify work delivered versus work on the cell before assigning a sign.')
add('E2.2','A reversible cell has E(T)=E₀+α(T−T₀), with constant α and electron number n. At constant pressure, its molar reaction entropy and enthalpy at T are, respectively',
 'nFα and nF(Tα − E)', [('−nFα and −nF(E + Tα)','Differentiating ΔrG = −nFE gives positive nF times the EMF slope for reaction entropy.'),('nFα and −nFE','The enthalpy also includes TΔrS; −nFE alone is Gibbs energy.'),('nFE/T and zero','Entropy depends on the temperature derivative of EMF, not generally on E/T.')],
 [('Differentiate the Gibbs relation','ΔrG = −nFE and (∂ΔrG/∂T)ₚ = −ΔrS give ΔrS = nFα.'),('Recover enthalpy','ΔrH = ΔrG + TΔrS = −nFE + TnFα = nF(Tα − E).')],
 'Differentiate the reversible cell relation, then reconstruct enthalpy from Gibbs energy.','EMF determines reaction Gibbs energy; its temperature slope determines reaction entropy.')
add('E3.1','A reversible engine operates between Tₕ and T𝚌, with Tₕ>T𝚌>0. Both reservoir temperatures are increased by the same positive amount δ. Its efficiency',
 'decreases because Tₕ−T𝚌 stays fixed while Tₕ increases', [('increases because the hot reservoir becomes hotter','The cold reservoir is also heated; the fixed temperature difference is a smaller fraction of Tₕ.'),('remains unchanged because Tₕ−T𝚌 stays fixed','Carnot efficiency depends on the temperature ratio, not the temperature difference alone.'),('becomes unity because both temperatures increase','Complete conversion of heat from finite-temperature reservoirs is not achieved by this change.')],
 [('Write the reversible efficiency','η = (Tₕ − T𝚌)/Tₕ using absolute temperatures.'),('Apply the common shift','η′ = (Tₕ − T𝚌)/(Tₕ + δ), which is smaller because only the denominator increases.')],
 'Express Carnot efficiency as temperature difference divided by hot temperature.','A common additive shift changes the absolute-temperature ratio.')
add('E3.2','A reversible refrigerator operates between T𝚌 and Tₕ, with Tₕ>T𝚌>0. If its work input per cycle is W, the heat rejected to the hot reservoir is',
 'WTₕ/(Tₕ − T𝚌)', [('WT𝚌/(Tₕ − T𝚌)','This is the heat extracted from the cold reservoir, not the heat rejected to the hot reservoir.'),('W(Tₕ − T𝚌)/Tₕ','This multiplies by the corresponding engine efficiency instead of finding refrigerator heat rejection.'),('WTₕ/T𝚌','This uses the reservoir ratio without the work balance involving their temperature difference.')],
 [('Use reversible entropy balance','Qₕ/Tₕ = Q𝚌/T𝚌 for positive heat magnitudes.'),('Include work input','Qₕ = Q𝚌 + W; combining the relations gives Qₕ = WTₕ/(Tₕ − T𝚌).')],
 'Combine the reversible heat ratio with energy conservation.','A refrigerator rejects both extracted heat and the supplied work to the hot reservoir.')
add('E3.3','Two reversible engines operate in series between Tₕ, Tₘ and T𝚌, with work-output ratio W₁/W₂=r. All heat rejected by the first enters the second. For general r>0, the intermediate temperature Tₘ equals',
 '(Tₕ + rT𝚌)/(1 + r)', [('(rTₕ + T𝚌)/(1 + r)','This reverses the stated work-output ratio; it corresponds to W₂/W₁ = r.'),('√(TₕT𝚌)','This enforces equal efficiencies rather than the stated work-output ratio.'),('(Tₕ + T𝚌)/2','Equal work outputs give this result, but the specified ratio is not generally unity.')],
 [('Track the shared heat','For input Q to the first engine, its rejection is QTₘ/Tₕ, which becomes the second engine’s input.'),('Write both work outputs','W₁ = Q(Tₕ − Tₘ)/Tₕ and W₂ = Q(Tₘ − T𝚌)/Tₕ.'),('Apply the output ratio','r = (Tₕ − Tₘ)/(Tₘ − T𝚌), giving Tₘ = (Tₕ + rT𝚌)/(1 + r).')],
 'Express both work outputs using the first heat input before applying their ratio.','Engines in series share rejected heat; their efficiencies cannot simply be added.')

add('A2.4','A non-ideal gas changes from (p₁,V₁) to (p₂,V₂), with internal-energy change u. Its enthalpy change is',
 'u + p₂V₂ − p₁V₁', [('u + (p₂ − p₁)(V₂ − V₁)','The change in a product is not the product of the changes.'),('u + p₁(V₂ − V₁)','This incorrectly assumes the pressure remains at p₁.'),('u','A nonzero change in pV must be included in enthalpy.')],
 [('Use the definition at each endpoint','H₁ = U₁ + p₁V₁ and H₂ = U₂ + p₂V₂ for any simple compressible system.'),('Subtract endpoint values','ΔH = ΔU + p₂V₂ − p₁V₁ = u + p₂V₂ − p₁V₁.')],
 'Apply H = U + pV separately at the two endpoints.','The enthalpy definition does not require an ideal gas.')
add('B1.4','Fuels P and Q have molar combustion enthalpies −a and −b, and molar masses M and 2M, respectively. The ratio of heat released per gram by Q to P is',
 'b/(2a)', [('2b/a','The larger molar mass of Q reduces its heat per gram; it does not multiply it.'),('2a/b','This is the reciprocal ratio, comparing P with Q.'),('a/(2b)','The molar heat-release ratio has been inverted without reversing the mass correction.')],
 [('Convert molar to mass-specific release','The positive heat releases per gram are a/M for P and b/(2M) for Q.'),('Form the requested ratio','Dividing the value for Q by that for P gives [b/(2M)]/[a/M] = b/(2a).')],
 'Divide each molar heat release by its molar mass, then compare Q with P.','Compare fuels on the requested amount basis: per mole and per gram differ.')
add('B2.4','A mixture of CH₄ and CO contains n mol and consumes z mol O₂ on complete combustion. Their molar combustion enthalpies are −a and −b, respectively. The total heat released is',
 '[a(2z − n) + b(4n − 2z)]/3', [('[b(2z − n) + a(4n − 2z)]/3','The methane and carbon monoxide amounts have been paired with the wrong molar heats.'),('a(2z − n) + b(4n − 2z)','The amounts from the simultaneous equations require division by three.'),('[a(2z + n) + b(4n + 2z)]/3','The component balances require differences; these sums do not satisfy the total amount or oxygen uptake.')],
 [('Set component balances','If x and y are the methane and CO amounts, x + y = n and 2x + y/2 = z.'),('Solve for component amounts','These give x = (2z − n)/3 and y = (4n − 2z)/3.'),('Combine positive heat releases','Q = ax + by = [a(2z − n) + b(4n − 2z)]/3.')],
 'Determine each fuel amount from two balances, then add their heat releases.','Complete combustion uses two moles O₂ per mole CH₄ and half a mole O₂ per mole CO.')
add('C2.4','Two non-associated liquids obey Trouton’s rule at their normal boiling points. If their molar enthalpies of vaporisation are a and b, their boiling-temperature ratio T₁/T₂ is approximately',
 'a/b', [('b/a','The ratio is inverted: equal vaporisation entropies make boiling temperature proportional to vaporisation enthalpy.'),('√(a/b)','The phase-change entropy relation is linear in enthalpy and temperature, not quadratic.'),('(a + b)/a','This adds the two vaporisation enthalpies rather than comparing the separate phase equilibria.')],
 [('Use the approximate common entropy','Trouton’s rule gives approximately equal molar vaporisation entropies for the stated liquids.'),('Compare phase equilibria','a/T₁ ≈ b/T₂, so T₁/T₂ ≈ a/b.')],
 'Use the approximate equality of vaporisation entropies and ΔvapS = ΔvapH/Tb.','Trouton’s rule is approximate; strongly associated liquids can depart substantially from it.')

add('A1.4','Consider the statements:\nI. Isothermal change of an ideal gas has ΔU=0.\nII. An adiabatic boundary prevents work transfer.\nIII. Thermodynamic measurements give ΔU rather than absolute U.\nIV. Every cyclic process is reversible.\nWhich are correct?',
 'I and III', [('II and III','An adiabatic boundary prevents heat transfer; it need not prevent work transfer.'),('I and IV','A cycle can include irreversible stages, so returning to the initial state does not guarantee reversibility.'),('I, II and IV','The work-transfer and reversibility claims are false, while the measurable-energy-change claim is true.')],
 [('Check the energy claims','For an ideal gas, U depends only on temperature, so isothermal change has ΔU = 0. Thermodynamic measurements determine changes in U rather than an absolute U.'),('Check the process restrictions','Adiabatic means no heat transfer; cyclic means a return to the initial state. Neither guarantees the extra restriction stated. Thus I and III are correct.')],
 'Assess each statement using its own process restriction.','Isothermal, adiabatic, cyclic and reversible are distinct descriptions.')

assert set(ITEMS)==set(V),(set(V)-set(ITEMS))
(P/'drafts').mkdir(exist_ok=True)
for m in T['models']:
 for lv in m['levels']:
  items=[ITEMS[v['code']] for v in lv['variants']]
  (P/'drafts'/f"{lv['code']}.json").write_text(json.dumps(dict(items=items),ensure_ascii=False,indent=2)+'\n')
print('Wrote',len(ITEMS),'items across',sum(len(m['levels']) for m in T['models']),'levels')
print('Numerical options:',sum(i['plan'] is not None for i in ITEMS.values()))
