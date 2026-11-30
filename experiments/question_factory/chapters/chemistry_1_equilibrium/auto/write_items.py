"""Explicit original question content and reproducible numerical-plan authoring."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FACTORY = ROOT.parents[1]
sys.path.insert(0, str(FACTORY/'tools'))
import generate
from wsp.cli import check as solve

tree = json.loads((ROOT/'pattern_tree.json').read_text())
vs = {v['code']:v for m in tree['models'] for l in m['levels'] for v in l['variants']}
items = {}
numeric_reports = {}

def item(code, question, correct, wrong, attack, steps, mistake, remember, ask=None):
    """Wrong is three (option text, misconception) pairs. Rotate whole pairs together."""
    v = vs[code]
    pairs = [(correct,None)] + wrong
    shift = len(items) % 4
    pairs = pairs[shift:] + pairs[:shift]
    answer = next(i+1 for i,p in enumerate(pairs) if p[1] is None)
    structured = [dict(title=t,lines=ls if isinstance(ls,list) else [ls]) for t,ls in steps]
    it = dict(variant=code,question=question,options=[p[0] for p in pairs],answer=answer,
              nature=v['nature'],difficulty=v['difficulty'],figure=None,
              explanation=[s for st in structured for s in st['lines']],
              distractors={str(i+1):p[1] for i,p in enumerate(pairs) if p[1] is not None},
              chunk_ids=v['chunk_ids'],plan=None,
              solution=dict(title=v['name'],ask=ask or 'Select the correct conclusion for the stated system.',
                            plan=attack,steps=structured,mistake=mistake,remember=remember))
    items[code]=it
    return it

def q(id, unit, role, value=None, quote=None, symbol=None):
    d=dict(id=id,symbol=symbol or id,unit=unit,role=role)
    if value is not None: d['value']=str(value)
    if quote is not None:d['quote']=quote
    return d

def st(find, equation, law=None):
    d=dict(find=find,equation=equation)
    if law:d['law']=law
    return d

def fmt(value):
    s=format(float(value),'.3g')
    if abs(float(value))>=1e5 or (float(value)!=0 and abs(float(value))<.001):
        mant,exp=format(float(value),'.2e').split('e')
        mant=mant.rstrip('0').rstrip('.')
        return mant+' × 10'+str(int(exp)).translate(str.maketrans('-0123456789','⁻⁰¹²³⁴⁵⁶⁷⁸⁹'))
    return s

def numerical(code, question, quantities, steps, find, unit_text, wrong, attack, worked, mistake, remember, ask):
    plan=dict(schema='wsp-1',id=code,subject='chemistry',question=question,unit_mode='as_given',
              quantities=quantities,steps=steps,figure=None)
    result=solve(plan)
    report=result.report()
    if not report['ok']:
        raise ValueError((code,report))
    result_value=report['answers'][find]['value']
    correct_number=format(float(result_value),'.3g')
    correct_text=fmt(result_value)+((' '+unit_text) if unit_text else '')
    it=item(code,question,correct_text,[(fmt(n)+((' '+unit_text) if unit_text else ''),why) for n,why in wrong],
            attack,worked,mistake,remember,ask)
    unit=next(x['unit'] for x in quantities if x['id']==find)
    vals=[correct_number]+[format(float(n),'.3g') for n,why in wrong]
    shift=(len(items)-1)%4
    vals=vals[shift:]+vals[:shift]
    plan.update(options=[dict(label='abcd'[i],value=val,unit=unit) for i,val in enumerate(vals)],answer_for_options=find)
    it['plan']=plan
    numeric_reports[code]=report
    print(code,'computed:',result_value,unit,'key',it['answer'])

item('A1.1',
 'A sealed vessel at a fixed temperature contains a reversible reacting mixture. Its composition remains constant with time. Which statement correctly describes the molecules in this equilibrium mixture?',
 'Forward and reverse reactions continue at equal rates',
 [('Reactant and product concentrations must be equal','Equal rates do not require equal concentrations.'),
  ('Only the reverse reaction continues','The forward process also continues at equilibrium.'),
  ('Molecular conversion has ceased','Macroscopic constancy does not mean molecular reactions have stopped.')],
 'Relate constant composition to the rates of the opposing processes.',
 [('Use the concentration balance','Constant composition requires zero net rate of conversion.'),
  ('Interpret the molecular picture','Both reactions continue; their forward and reverse rates are equal.')],
 'Equating equilibrium with the cessation of molecular change.',
 'Dynamic equilibrium has equal opposing rates, usually unequal concentrations.')

item('A1.2',
 'Separate sealed vessels contain liquid water or solid iodine, each with equilibrium vapour. Their headspaces are doubled isothermally; both condensed phases remain. After re-equilibration, their vapour pressures are respectively',
 'Unchanged and unchanged',
 [('Halved and halved','This describes immediate expansion before evaporation or sublimation restores each equilibrium.'),
  ('Doubled and doubled','Larger headspaces require more vapour molecules, not higher equilibrium vapour pressures.'),
  ('Unchanged and halved','Solid-vapour equilibrium also restores the temperature-dependent vapour pressure while solid remains.')],
 'Distinguish the immediate expansion from the final phase equilibrium.',
 [('Immediately after expansion','Each vapour pressure falls, so evaporation or sublimation exceeds the reverse process.'),
  ('Restore equilibrium','More water evaporates and more iodine sublimes until each temperature-dependent equilibrium pressure is restored. The pressures are unchanged and unchanged.')],
 'Using Boyle law for the final state while ignoring sublimation.',
 'With a condensed phase remaining, its equilibrium vapour pressure is fixed by temperature.')

item('A1.3',
 'At constant temperature, nitrogen above water is replaced by a nitrogen–helium mixture at the same total pressure. Helium is inert. At the new equilibrium, dissolved nitrogen concentration',
 'Decreases because nitrogen partial pressure decreases',
 [('Remains constant because total pressure is unchanged','Gas solubility depends on its own partial pressure.'),
  ('Increases because helium pushes nitrogen into water','Adding a different gas supplies no additional nitrogen partial pressure at fixed total pressure.'),
  ('Becomes zero because helium prevents dissolution','Nitrogen still has a nonzero partial pressure and remains partly dissolved.')],
 'Apply the pressure dependence of gas dissolution to nitrogen alone.',
 [('Identify the relevant pressure','Nitrogen partial pressure equals its mole fraction multiplied by total pressure.'),
  ('Compare the dissolved concentrations','Replacing some nitrogen with helium lowers nitrogen partial pressure, so dissolved nitrogen concentration decreases.')],
 'Substituting total gas pressure for the dissolving gas partial pressure.',
 'At fixed temperature, dilute gas solubility follows the gas partial pressure.')

item(
 'A1.4',
 'Isomers X and Y interconvert by first-order reactions X ⇌ Y. Their equilibrium masses in a common solution volume are mₓ and mᵧ. The forward-to-reverse rate-constant ratio kf/kb is',
 'mᵧ/mₓ',
 [('mₓ/mᵧ', 'This inverts the product-to-reactant concentration ratio.'), ('1', 'Equal opposing rates do not require equal rate constants or equal equilibrium concentrations.'), ('(mₓ + mᵧ)/mₓ', 'This uses the total mass rather than the equilibrium mass of product Y in the numerator.')],
 'Use the shared molar mass of isomers to convert masses to concentrations, then equate the opposing rates.',
 [('Use the shared molar mass', ['Isomers have the same molar mass M. In common volume V, [X] = mₓ/(MV) and [Y] = mᵧ/(MV).']), ('Equate the opposing rates', ['At equilibrium, kf[X] = kb[Y], so kf/kb = [Y]/[X] = mᵧ/mₓ.'])],
 'Assuming equal equilibrium rates imply equal rate constants.',
 'For first-order isomerization, the equilibrium mass ratio equals the concentration ratio and kf/kb.',
 'Find the forward-to-reverse rate-constant ratio in terms of the equilibrium masses.')

item('A2.4',
 'Solid ammonium carbonate dissociates as (NH₄)₂CO₃(s) ⇌ 2NH₃(g) + CO₂(g) + H₂O(g) in an initially evacuated vessel. Solid remains. If total equilibrium gas pressure is P, Kp is',
 'P⁴/64',
 [('P⁴/16','This omits the square on the ammonia partial-pressure mole-fraction factor.'),
  ('P⁴/256','This assigns one-quarter of the total pressure to ammonia despite its coefficient two.'),
  ('P³/27','This treats the three gaseous species as equal and ignores the ammonia coefficient in Kp.')],
 'Use the 2:1:1 gas mole ratio and omit the pure solid.',
 [('Find the partial pressures','pNH₃ = P/2, pCO₂ = P/4 and pH₂O = P/4.'),
  ('Write the pressure product','Kp = pNH₃² pCO₂ pH₂O = (P/2)²(P/4)(P/4) = P⁴/64.')],
 'Dividing total pressure equally among chemically distinct gases regardless of stoichiometry.',
 'For decomposition into an initially empty gas space, mole fractions follow the gas stoichiometric coefficients.')

item(
 'A3.4',
 'Initially, a mol H₂(g) and b mol Br₂(g) are mixed for H₂(g) + Br₂(g) ⇌ 2HBr(g). When x mol HBr has formed, the total gas amount is',
 '(a + b) mol',
 [('(a + b + x) mol', 'This adds the product without subtracting the consumed reactants.'), ('(a + b − x) mol', 'This subtracts the consumed reactants without adding the product.'), ('(a + b − x/2) mol', 'Both reactants each lose x/2 mol; together their loss equals the x mol of product formed.')],
 'Write each equilibrium mole amount and add them.',
 [('Use the product coefficient', ['Formation of x mol HBr consumes x/2 mol H₂ and x/2 mol Br₂.']), ('Add the amounts', ['The total is (a − x/2) + (b − x/2) + x = a + b mol.'])],
 'Counting product formation without the matching reactant consumption.',
 'When Δng = 0, a reaction changes composition but conserves the total gas-mole amount.',
 'Select the correct conclusion for the stated system.')

numerical('C4.4',
 'A 0.025 M solution of H₂A has K₁ = 4.0 × 10⁻⁵ mol L⁻¹ and K₂ = 3.0 × 10⁻¹⁰ mol L⁻¹. Neglecting water ionization, its approximate [A²⁻] is',
 [q('c','mol/L','given','.025','0.025 M'),q('kone','mol/L','given','4e-5','K₁ = 4.0 × 10⁻⁵ mol L⁻¹'),
  q('ktwo','mol/L','given','3e-10','K₂ = 3.0 × 10⁻¹⁰ mol L⁻¹'),q('h','mol/L','intermediate'),
  q('ha','mol/L','intermediate'),q('aa','mol/L','find',quote='[A²⁻]')],
 [st('h','h^2 = kone*c'),st('ha','ha = h'),st('aa','ktwo = h*aa/ha')], 'aa','mol L⁻¹',
 [(4e-5,'This confuses the first-step ionization constant with the minor-anion concentration.'),
  (.001,'This is the approximate hydrogen-ion or singly deprotonated-anion concentration.'),
  (3e-16,'This multiplies K₁K₂C but omits division by the square of the hydrogen-ion concentration.')],
 'Find the first-step acidity, then use it to suppress the second ionization.',
 [('Use the first ionization',['[H⁺] ≈ [HA⁻] ≈ √(K₁C) = 1.0 × 10⁻³ M.','The first-step ionized fraction is about 4%, and K₂ is much smaller than this [H⁺].']),
  ('Use the second constant','[A²⁻] = K₂[HA⁻]/[H⁺] ≈ K₂ = 3.0 × 10⁻¹⁰ mol L⁻¹.')],
 'Treating the second proton as another independently ionizing weak acid in neutral water.',
 'For well-separated dissociations in a pure diprotic-acid solution, [HA⁻] ≈ [H⁺] can make [A²⁻] ≈ K₂.', 'Find the approximate divalent-anion concentration.')

item('D5.1',
 'For a weak-acid indicator HIn ⇌ H⁺ + In⁻, let r = [In⁻]/[HIn]. Which relation correctly connects the ratio of its coloured forms to pH and pKIn?',
 'log r = pH − pKIn',
 [('log r = pKIn − pH','This is the relation for the inverse concentration ratio.'),
  ('log r = pH + pKIn','The logarithmic equilibrium expression contains a difference, not this sum.'),
  ('log r = −pH − pKIn','This uses the wrong sign for the hydrogen-ion concentration term.')],
 'Apply mass action to the two indicator forms and take logarithms.',
 [('Write the ionization quotient','KIn = [H⁺][In⁻]/[HIn] = [H⁺]r.'),
  ('Take negative logarithms','pKIn = pH − log r, so log r = pH − pKIn.')],
 'Switching the acid-to-base ratio while retaining the same logarithm sign.',
 'Increasing pH favours the deprotonated indicator form.')

item('A2.1',
 'For PbSO₄(s) + CO₃²⁻(aq) ⇌ PbCO₃(s) + SO₄²⁻(aq), both solids are pure. The concentration equilibrium constant is',
 '[SO₄²⁻]/[CO₃²⁻]',
 [('[CO₃²⁻]/[SO₄²⁻]','This is the expression for the reverse reaction.'),
  ('[PbCO₃][SO₄²⁻]/([PbSO₄][CO₃²⁻])','Pure solid phases have unit activity and are omitted.'),
  ('[SO₄²⁻][CO₃²⁻]','The aqueous reactant belongs in the denominator.')],
 'Omit unit-activity pure solids and put aqueous products over reactants.',
 [('Handle the solid phases','PbSO₄ and PbCO₃ are pure solids, so neither appears as a variable concentration.'),
  ('Write the remaining quotient','The aqueous stoichiometric coefficients are one, giving Kc = [SO₄²⁻]/[CO₃²⁻].')],
 'Putting the amounts of pure solid phases into Kc.',
 'Pure solid and pure liquid activities are unity in the equilibrium expression.')

item('A2.2',
 'For Fe₃O₄(s) + 4H₂(g) ⇌ 3Fe(s) + 4H₂O(g), how are the conventional pressure and concentration equilibrium constants related?',
 'Kp = Kc',
 [('Kp = Kc(RT)³','This incorrectly counts the three moles of solid iron as gas.'),
  ('Kp = Kc(RT)⁻¹','This incorrectly includes the solid oxide in the reacting gas count.'),
  ('Kp = Kc(RT)⁴','The gas-mole difference is not the product gas coefficient alone.')],
 'Count only gaseous stoichiometric coefficients on the two sides.',
 [('Find the gas-mole difference','Δng = 4 − 4 = 0; the solid coefficients are excluded.'),
  ('Convert the constants','Kp = Kc(RT)^Δng = Kc.')],
 'Counting condensed phases in Δng.',
 'In Kp = Kc(RT)^Δng, Δng counts gases only.')

item('A2.3',
 'At one temperature, X₂(g) ⇌ 2X(g) has constant K₁ and X(g) + Y(g) ⇌ XY(g) has constant K₂. For 2XY(g) ⇌ X₂(g) + 2Y(g), the constant is',
 '1/(K₁K₂²)',
 [('K₁K₂²','This gives the forward formation reaction, not its reverse.'),
  ('1/(K₁K₂)','The second reaction must be used twice.'),
  ('1/(K₁ + 2K₂)','Adding reactions multiplies their constants; it does not add them.')],
 'Construct the formation reaction and reverse it.',
 [('Combine the given equations','Add the first equation to twice the second: X₂ + 2Y ⇌ 2XY, with constant K₁K₂².'),
  ('Reverse the net equation','The requested reaction is the reverse, so its constant is 1/(K₁K₂²).')],
 'Multiplying a reaction equation without raising its equilibrium constant to the same power.',
 'Addition multiplies constants; reversal takes the reciprocal.')

numerical('A3.1',
 'For A(g) + B(g) ⇌ 2C(g), initial concentrations are [A] = 0.90 M, [B] = 0.60 M and [C] = 0. At equilibrium, [C] = 0.60 M. Kc is',
 [q('a0','mol/L','given','.90','[A] = 0.90 M'),q('b0','mol/L','given','.60','[B] = 0.60 M'),
  q('ce','mol/L','given','.60','At equilibrium, [C] = 0.60 M'),q('ae','mol/L','intermediate'),q('be','mol/L','intermediate'),q('K','','find',quote='Kc')],
 [st('ae','ae = a0-ce/2'),st('be','be = b0-ce/2'),st('K','K = ce^2/(ae*be)')], 'K','',
 [(2/3,'Using initial reactant concentrations ignores their consumption.'),(.5,'This is the reciprocal of the required equilibrium constant.'),(10/3,'This uses [C] rather than [C]² in the numerator.')],
 'Use the product coefficient to find each reactant consumed, then substitute equilibrium concentrations.',
 [('Use the stoichiometry',['Formation of 0.60 M C consumes 0.30 M each of A and B.','Equilibrium [A] = 0.60 M and [B] = 0.30 M.']),
  ('Evaluate the constant','Kc = [C]²/([A][B]) = (0.60)²/(0.60 × 0.30) = 2.00.')],
 'Subtracting the whole product concentration from each reactant despite the coefficient two.',
 'Equilibrium constants require equilibrium concentrations and stoichiometric powers.', 'Find Kc for the reaction as written.')

item(
 'A3.2',
 'Initially pure gas X₂Y₄ dissociates as X₂Y₄(g) ⇌ 2XY₂(g). If α is its degree of dissociation and P the total equilibrium pressure, Kp equals',
 '4α²P/(1 − α²)',
 [('α²P/(1 − α²)', 'The product has two moles per dissociated parent mole, giving a factor four.'), ('4α²P²/(1 − α²)', 'One power of pressure remains after dividing two product-pressure factors by one parent pressure.'), ('4α²P/(1 − α)', 'This omits the increased total mole number 1 + α.')],
 'Find equilibrium mole fractions before substituting partial pressures.',
 [('Count equilibrium moles', ['Starting with one mole, parent moles are 1 − α, product moles 2α and total moles 1 + α.']), ('Use partial pressures', ['Kp = [2αP/(1+α)]²/[(1−α)P/(1+α)] = 4α²P/(1 − α²).'])],
 'Using the initial mole total in the equilibrium mole fractions.',
 'Partial pressure equals equilibrium mole fraction times total equilibrium pressure.',
 'Select the correct conclusion for the stated system.')

numerical('A3.3',
 'Pure XY(g), initially at 300 torr, dissociates as XY(g) ⇌ X(g) + Y(g). At constant temperature and volume, total equilibrium pressure is 420 torr. Kp is',
 [q('p0','torr','given','300','300 torr'),q('pt','torr','given','420','420 torr'),
  q('x','torr','intermediate'),q('pa','torr','intermediate'),q('K','torr','find',quote='Kp')],
 [st('x','pt = p0+x'),st('pa','pa = p0-x'),st('K','K = x^2/pa')],'K','torr',
 [(120,'The total-pressure rise gives each product partial pressure, not Kp.'),(48,'Using the initial parent pressure in the denominator ignores dissociation.'),(240,'Adding the product pressures is not the equilibrium-constant expression.')],
 'Infer each product partial pressure from the total-pressure rise and then find the remaining parent pressure.',
 [('Recover the partial pressures',['Let each product partial pressure be x. Then 420 = 300 + x, so x = 120 torr.','The remaining XY partial pressure is 300 − 120 = 180 torr.']),
  ('Evaluate Kp','Kp = pX pY/pXY = 120²/180 = 80.0 torr.')],
 'Treating total equilibrium pressure as the partial pressure of undissociated gas.',
 'At fixed temperature and volume, stoichiometric mole changes give matching partial-pressure changes.', 'Find the conventional Kp in torr.')

item('A4.1',
 'For a reversible reaction at temperature T, its instantaneous reaction quotient Q is greater than K. Which statement correctly describes the spontaneous net change?',
 'The reverse reaction occurs and ΔG for the forward reaction is positive',
 [('The forward reaction occurs and ΔG is negative','Forward progress is favoured when Q is below K, not above it.'),
  ('The system is at equilibrium and ΔG is zero','Equilibrium requires Q = K.'),
  ('The reverse reaction occurs and ΔG° must be positive','Q determines the present direction; the sign of ΔG° depends on K itself.')],
 'Use the sign of ln(Q/K) in the Gibbs-energy relation.',
 [('Determine the sign','ΔG = RT ln(Q/K). Since Q/K > 1, ΔG for the forward reaction is positive.'),
  ('Choose the direction','The spontaneous net change is the reverse reaction, which lowers Q toward K.')],
 'Using the sign of ΔG° alone to infer direction for an arbitrary mixture.',
 'Q versus K sets the present direction; K sets ΔG° at the stated temperature.')

item('A4.2',
 'For the isomerization U ⇌ V, K = [V]/[U] is much smaller than unity. Which conclusion is NOT justified?',
 'The conversion of U to V must be very slow',
 [('The equilibrium mixture contains more U than V','For this 1:1 isomerization, K much below unity means [V] is much below [U].'),
  ('The standard Gibbs energy change for U to V is positive','K below unity gives ΔG° = −RT ln K greater than zero.'),
  ('Both forward and reverse conversions occur at equilibrium','Even a reactant-favoured equilibrium remains dynamic.')],
 'Separate information about equilibrium composition from information about reaction rates.',
 [('Interpret K','K much below unity means the equilibrium favours U and ΔG° for U to V is positive.'),
  ('Identify the unsupported claim','K gives no reaction-time information. The claim that conversion must be very slow is not justified.')],
 'Treating a small equilibrium constant as a small forward rate constant.',
 'The magnitude of K describes extent, not speed.')

numerical('A4.3',
 'At 350 K, the standard Gibbs energy change of an isomerization is ΔG° = RT ln 40. The dimensionless equilibrium constant for this isomerization is',
 [q('T','K','given','350','350 K'),q('R','J mol^-1 K^-1','constant','8.314'),
  q('N','','given','40','ln 40'),q('dG','J/mol','intermediate'),q('K','','find',quote='equilibrium constant')],
 [st('dG','dG = R*T*ln(N)'),st('K','dG = -R*T*ln(K)')],'K','',
 [(40,'Omitting the negative sign reverses the equilibrium preference.'),(.158,'Taking an unnecessary square root changes the reaction scaling.'),(0.000625,'Squaring the constant corresponds to doubling the reaction equation.')],
 'Equate the supplied standard Gibbs energy to −RT ln K and cancel RT.',
 [('Set up the thermodynamic equation','RT ln 40 = −RT ln K, hence ln K = −ln 40.'),
  ('Use the reciprocal','K = 1/40 = 0.0250.')],
 'Forgetting that positive ΔG° corresponds to K less than one.',
 'ΔG° = −RT ln K uses a dimensionless thermodynamic equilibrium constant.', 'Find the dimensionless equilibrium constant.')

item('B1.1',
 'For M²⁺ + L⁻ ⇌ ML⁺, only ML⁺ is coloured. A reagent selectively binds free L⁻ without dilution. At constant temperature, the equilibrium colour intensity',
 'Decreases while the equilibrium constant remains unchanged',
 [('Increases while the equilibrium constant remains unchanged','Removing a reactant drives dissociation of the coloured complex.'),
  ('Decreases because the equilibrium constant decreases','The composition changes because Q changes; K stays fixed at constant temperature.'),
  ('Remains unchanged because only free ligand is removed','The free ligand is coupled to ML⁺ through the reversible reaction.')],
 'Apply Le Chatelier principle to removal of a free reactant.',
 [('Identify the disturbance','Binding free L⁻ reduces its concentration and increases the quotient [ML⁺]/([M²⁺][L⁻]).'),
  ('Restore the equilibrium ratio','ML⁺ dissociates to replenish L⁻. The colour weakens, while K remains unchanged.')],
 'Treating a ligand-binding reagent as an inert additive.',
 'Removing a free reactant can pull a complex apart without changing its equilibrium constant.')

item('B1.2',
 'For MCO₃(s) ⇌ MO(s) + CO₂(g), a vessel at equilibrium is compressed isothermally. Both pure solids remain after re-equilibration. The final CO₂ pressure',
 'Equals its value before compression',
 [('Exceeds its original value permanently','CO₂ is consumed by the reverse reaction until its equilibrium pressure is restored.'),
  ('Falls below its original value','At the same temperature, coexistence of both solids fixes the original CO₂ pressure.'),
  ('Depends on the ratio of the two solid masses','Pure solid activities do not depend on the masses while the phases remain present.')],
 'Use the pressure constant for a heterogeneous equilibrium with two pure solids.',
 [('Write the expression','Kp = pCO₂ because both solid activities are unity.'),
  ('Account for reaction after compression','Compression initially raises pCO₂; the reverse reaction consumes CO₂ until the pressure equals its value before compression.')],
 'Applying Boyle law without allowing the heterogeneous reaction to restore equilibrium.',
 'The pressure is fixed by temperature only while both specified solid phases coexist.')

item('B2.1',
 'Which equilibrium shifts towards the products when its volume is reduced at constant temperature?',
 '2NO(g) + Cl₂(g) ⇌ 2NOCl(g)',
 [('CO₂(g) + C(s) ⇌ 2CO(g)','The product side has more gas moles, so compression favours the reactants.'),
  ('H₂(g) + Br₂(g) ⇌ 2HBr(g)','The number of gas moles is unchanged, so volume reduction produces no ideal-gas equilibrium shift.'),
  ('NH₄HS(s) ⇌ NH₃(g) + H₂S(g)','Compression favours the solid reactant rather than the gas products.')],
 'Compare the sums of gaseous coefficients on the two sides.',
 [('Count gas moles','For 2NO + Cl₂ ⇌ 2NOCl, three gaseous reactant moles become two product moles.'),
  ('Apply compression','Reducing volume favours fewer gas moles, so this equilibrium shifts towards 2NOCl.')],
 'Including solid coefficients in the gas-mole comparison.',
 'Isothermal compression favours the side with fewer moles of gas.')

item('B2.2',
 'Helium is added to an equilibrium mixture of H₂(g), Br₂(g) and HBr(g) in a rigid vessel at constant temperature. Which pair remains unchanged?',
 'Reacting-gas partial pressures and K',
 [('Total pressure and K','Helium increases total pressure in the rigid vessel.'),
  ('Total pressure and reacting-gas mole fractions','Total pressure rises and reacting-gas mole fractions fall when helium is added.'),
  ('Reacting-gas mole fractions and K','Mole fractions fall because helium adds to the total mole count, even though partial pressures stay fixed.')],
 'Use pi = niRT/V for each reacting gas.',
 [('Track each reacting species','At fixed T and V, unchanged reacting-gas mole numbers give unchanged reacting partial pressures.'),
  ('Separate total pressure from equilibrium','Helium raises total pressure but does not disturb Q. The reacting-gas partial pressures and K remain unchanged.')],
 'Confusing a gas mole fraction with its partial pressure.',
 'An inert gas at fixed volume changes total pressure without changing the reacting partial pressures.')

item('B2.3',
 'For an equilibrium mixture undergoing X₂Y₄(g) ⇌ 2XY₂(g), helium is added at constant temperature and total pressure. The degree of dissociation of X₂Y₄',
 'Increases because expansion favours the side with more gas moles',
 [('Decreases because total pressure increases','The total pressure is explicitly held constant.'),
  ('Remains unchanged because helium is inert','At fixed total pressure, helium addition expands the mixture and changes reacting partial pressures.'),
  ('Decreases because helium lowers Kp','An inert gas at unchanged temperature does not alter Kp.')],
 'Follow the volume change required to keep total pressure fixed.',
 [('Determine the expansion effect','Adding helium at fixed total pressure increases volume and lowers the reacting partial pressures.'),
  ('Apply the gas-mole criterion','The expansion favours the two-mole product side, so dissociation increases.')],
 'Applying the fixed-volume inert-gas conclusion to a fixed-pressure process.',
 'An inert-gas effect depends on what is held fixed: volume or total pressure.')

item('B3.1',
 'For CO(g) + 2H₂(g) ⇌ CH₃OH(g), ΔH° < 0. Which change favours a greater equilibrium fraction of methanol?',
 'Lower temperature and higher pressure',
 [('Higher temperature and lower pressure','Both changes favour the reactants for this exothermic reaction with fewer product gas moles.'),
  ('Higher temperature and higher pressure','Pressure favours methanol, but raising temperature opposes its equilibrium formation.'),
  ('Lower temperature and lower pressure','Cooling favours methanol, but reducing pressure favours the side with more gas moles.')],
 'Apply the heat and gas-mole criteria separately.',
 [('Use the enthalpy sign','Cooling favours the exothermic forward reaction.'),
  ('Count gaseous coefficients','Three gaseous moles become one. Higher pressure also favours methanol; lower temperature and higher pressure act together.')],
 'Choosing high temperature for its faster rate when the question asks equilibrium yield.',
 'Rate and equilibrium yield impose different temperature preferences.')

item('B3.2',
 'An equilibrium constant increases as temperature rises. If reaction enthalpy is approximately constant, which relation has the correct sign for the forward reaction?',
 'd(ln K)/dT = ΔH°/(RT²), with ΔH° > 0',
 [('d(ln K)/dT = ΔH°/(RT²), with ΔH° < 0','A negative reaction enthalpy makes K decrease on heating.'),
  ('d(ln K)/dT = −ΔH°/(RT²), with ΔH° > 0','The van t Hoff derivative has no leading negative sign.'),
  ('d(ln K)/dT = 0, with ΔH° = 0','This predicts no temperature dependence, contrary to the given increase.')],
 'Use the sign of the van t Hoff temperature derivative.',
 [('Identify the derivative sign','Since K increases with temperature, d(ln K)/dT is positive.'),
  ('Infer the heat effect','RT² is positive, so d(ln K)/dT = ΔH°/(RT²) requires ΔH° > 0; the forward reaction is endothermic.')],
 'Confusing the negative sign in ΔG° = −RT ln K with the sign of the van t Hoff derivative.',
 'Heating increases K for an endothermic reaction and decreases K for an exothermic reaction.')

item('B3.3',
 'Ice and water coexist at their melting point. Ice is less dense than water. A small pressure increase at constant temperature initially favours which change, and how does the melting point change?',
 'Melting; the melting point decreases',
 [('Freezing; the melting point increases','This would apply to a solid denser than its liquid, unlike ice.'),
  ('Melting; the melting point increases','Pressure favours water, so the coexistence temperature shifts downward, not upward.'),
  ('Freezing; the melting point decreases','The pressure favours the smaller-volume liquid phase, so the immediate tendency is melting.')],
 'Compare molar volumes of the two condensed phases.',
 [('Use the density information','Equal masses occupy less volume as liquid water than as ice; pressure therefore favours melting.'),
  ('Infer the coexistence temperature','To oppose this melting tendency, the temperature must be lowered. The melting point decreases.')],
 'Using only the number of particles to decide a condensed-phase pressure response.',
 'Pressure favours the smaller-volume phase; liquid water occupies less volume than the same mass of ice.')

item('B4.1',
 'A catalyst is added before a reversible reaction reaches equilibrium at fixed temperature. Which outcome is expected?',
 'Equilibrium is reached sooner with the same equilibrium composition',
 [('Equilibrium contains a larger product fraction','A catalyst does not change the equilibrium distribution.'),
  ('The equilibrium constant increases','K is fixed by reaction thermodynamics at the given temperature.'),
  ('Only the forward reaction becomes faster','The catalysed pathway accelerates both forward and reverse reactions.')],
 'Separate the pathway of reaction from the free-energy difference between states.',
 [('Identify the kinetic change','A catalyst provides a pathway with lower activation barriers for both directions.'),
  ('Identify what fixes equilibrium','The reaction free-energy difference is unchanged, so equilibrium is reached sooner with the same composition.')],
 'Assuming a catalyst favours products merely because it accelerates their formation.',
 'Catalysts change the approach to equilibrium, not its constant or final composition.')

item('C1.1',
 'Which species can donate or accept a proton and has HPO₄²⁻ as its conjugate base?',
 'H₂PO₄⁻',
 [('H₃PO₄','Loss of one proton from H₃PO₄ gives H₂PO₄⁻, not HPO₄²⁻.'),
  ('PO₄³⁻','PO₄³⁻ contains no proton to donate and is the conjugate base of HPO₄²⁻.'),
  ('HPO₄²⁻','Its conjugate base after one-proton loss is PO₄³⁻.')],
 'Obtain the acid by adding one proton to the stated conjugate base.',
 [('Reverse one-proton loss','Adding H⁺ to HPO₄²⁻ gives H₂PO₄⁻.'),
  ('Check both proton-transfer roles','H₂PO₄⁻ can lose H⁺ to form HPO₄²⁻ or gain H⁺ to form H₃PO₄; it is amphiprotic.')],
 'Changing charge without adding or removing the matching proton.',
 'A conjugate acid-base pair differs by exactly one H⁺.')

item('C1.2',
 'In AlCl₃ + Cl⁻ ⇌ AlCl₄⁻, the Lewis acid and Lewis base are respectively',
 'AlCl₃ and Cl⁻',
 [('Cl⁻ and AlCl₃','Chloride donates the electron pair, whereas AlCl₃ accepts it.'),
  ('AlCl₃ and AlCl₄⁻','AlCl₄⁻ is the adduct formed, not the donating reactant in this reaction.'),
  ('Cl⁻ and AlCl₄⁻','This misidentifies both the acceptor and the electron-pair donor among the reactants.')],
 'Identify the acceptor and donor of the electron pair forming the adduct.',
 [('Identify electron-pair donation','Cl⁻ supplies a lone pair to the aluminium centre.'),
  ('Apply the Lewis definitions','AlCl₃ accepts the pair and is the Lewis acid; Cl⁻ donates it and is the Lewis base.')],
 'Looking for proton transfer when the reaction is classified by electron-pair transfer.',
 'Lewis acids accept an electron pair; Lewis bases donate one.')

item('C1.3',
 'An aqueous acid HX is only partly ionized. On dilution at constant temperature, while water ionization remains negligible, which description is correct?',
 'HX remains a weak acid, but a greater fraction forms H₃O⁺',
 [('HX becomes a strong acid because its ionization fraction increases','Weak or strong describes the intrinsic extent of ionization, not a change of name on dilution.'),
  ('HX remains weak and its ionization fraction decreases','Dilution promotes the ionization of a weak electrolyte.'),
  ('HX becomes weaker because its Ka decreases','Ka is unchanged at the same temperature even though the concentration changes.')],
 'Distinguish acid strength from concentration and fractional ionization.',
 [('Use the ionization equilibrium','HX + H₂O ⇌ H₃O⁺ + X⁻ has the same Ka at fixed temperature.'),
  ('Apply dilution','Lower analytical concentration gives greater fractional ionization. HX remains a weak acid, but a greater fraction forms H₃O⁺.')],
 'Calling a diluted weak acid strong merely because its fractional ionization rises.',
 'Dilution changes ionization fraction; it does not change Ka at fixed temperature.')

numerical('C2.1',
 'At 25°C, 25 mL of 0.12 M HNO₃ is mixed with 25 mL of 0.080 M Ba(OH)₂. The final pH is approximately (log 2 = 0.30)',
 [q('va','mL','given','25','25 mL of 0.12 M HNO₃'),q('ca','mol/L','given','.12','0.12 M HNO₃'),
  q('vb','mL','given','25','25 mL of 0.080 M Ba(OH)₂'),q('cb','mol/L','given','.080','0.080 M Ba(OH)₂'),
  q('v','mL','intermediate'),q('oh','mol/L','intermediate'),q('cs','mol/L','constant','1'),
  q('pkw','','constant','14'),q('ph','','find',quote='final pH')],
 [st('v','v = va+vb'),st('oh','oh*v = 2*cb*vb-ca*va'),st('ph','ph = pkw+log(oh/cs)')], 'ph','',
 [(11.3,'This loses a factor ten in the excess hydroxide concentration.'),(1.70,'This reports pOH instead of pH.'),(12.6,'This divides the excess hydroxide by only one initial solution volume, instead of the combined volume.')],
 'Count two hydroxides per barium hydroxide, neutralize, and divide the excess by the combined volume.',
 [('Count reacting amounts',['Acid supplies 3.00 mmol H⁺; base supplies 4.00 mmol OH⁻.','The excess is 1.00 mmol OH⁻ in 50.0 mL, giving [OH⁻] = 0.0200 M.']),
  ('Convert to pH','pOH = −log(0.0200) = 1.70, so pH = 14.0 − 1.70 = 12.3.')],
 'Counting one hydroxide per Ba(OH)₂ instead of two.',
 'Neutralize in moles before calculating the concentration in the total volume.', 'Find the pH of the final mixture.')

item('C2.2',
 'At temperature T, Kw = 1.0 × 10⁻¹². An aqueous solution has pH 6.4. Relative to pure water at T, this solution is',
 'Basic, with a lower hydronium concentration',
 [('Acidic, because its pH is below 7','At this temperature neutral pH is 6.0, not 7.0.'),
  ('Neutral, because Kw fixes the pH of every solution','Kw fixes the product [H₃O⁺][OH⁻], not each factor in an arbitrary solution.'),
  ('Basic, with a higher hydronium concentration','Its larger pH than neutral water means lower, not higher, hydronium concentration.')],
 'Find the neutral reference at the given temperature before classifying the solution.',
 [('Locate neutrality','For pure water, [H₃O⁺] = [OH⁻] = √Kw = 10⁻⁶ M, so neutral pH is 6.0.'),
  ('Compare the given solution','Its pH 6.4 exceeds neutral pH, so it is basic, with a lower hydronium concentration.')],
 'Using pH 7 as the neutral reference at every temperature.',
 'Neutrality means [H₃O⁺] = [OH⁻]; neutral pH is pKw/2.')

item('C2.3',
 'A 2.0 × 10⁻⁹ M HNO₃ solution is prepared in pure water at 25°C. Including water ionization, its pH is',
 'Slightly below 7',
 [('About 8.7','This takes −log of the analytical acid concentration and ignores water, incorrectly predicting a basic acid solution.'),
  ('Exactly 7','The added strong acid makes hydronium slightly greater than hydroxide.'),
  ('Slightly above 7','An acid increases hydronium and lowers pH relative to pure water.')],
 'Combine electroneutrality with the ionic product of water.',
 [('Keep the water contribution','Let h = [H₃O⁺] and c be the acid concentration. Then h = c + [OH⁻] and h[OH⁻] = Kw.'),
  ('Choose the physical result','h = (c + √(c²+4Kw))/2 is slightly above 10⁻⁷ M. The pH is slightly below 7.')],
 'Ignoring water ionization when the added acid is much less concentrated than 10⁻⁷ M.',
 'An extremely dilute strong acid approaches neutrality from the acidic side.')

numerical('C3.1',
 'A 0.040 M solution of weak monoprotic acid HA has Ka = 9.0 × 10⁻⁶ mol L⁻¹. Its approximate equilibrium hydrogen-ion concentration is',
 [q('c','mol/L','given','.040','0.040 M'),q('ka','mol/L','given','9e-6','Ka = 9.0 × 10⁻⁶ mol L⁻¹'),
  q('h','mol/L','find',quote='hydrogen-ion concentration')],
 [st('h','h^2 = ka*c')],'h','mol L⁻¹',
 [(3.6e-7,'This uses KaC rather than taking the square root.'),(9e-6,'Ka is a ratio of equilibrium concentrations, not directly the hydrogen-ion concentration.'),(.040,'This assumes complete ionization of the weak acid.')],
 'Use the small-ionization approximation and check its fraction afterwards.',
 [('Write the acid equilibrium','Ka = h²/(C − h). If h ≪ C, h² ≈ KaC.'),
  ('Evaluate and check',['h ≈ √(9.0 × 10⁻⁶ × 0.040) = 6.0 × 10⁻⁴ mol L⁻¹.','The ionized fraction is about 0.015, so the small-ionization approximation is consistent.'])],
 'Using Ka itself as [H⁺], or assuming full dissociation.',
 'For a weak monoprotic acid with small ionization, [H⁺] ≈ √(KaC).', 'Find the approximate equilibrium hydrogen-ion concentration.')

item('C3.2',
 'A weak monobasic base B has analytical concentration c and ionization fraction α in water. Neglect water autoionization. Which relation correctly includes the un-ionized base?',
 'Kb = cα²/(1 − α)',
 [('Kb = cα/(1 − α)','The product has two ion concentrations, each proportional to α.'),
  ('Kb = c²α²/(1 − α)','The un-ionized concentration in the denominator also contains c.'),
  ('Kb = cα²/(1 + α)','Ionization consumes the un-ionized base, leaving c(1 − α).')],
 'Write the concentrations from B + H₂O ⇌ BH⁺ + OH⁻.',
 [('List the equilibrium concentrations','[BH⁺] = [OH⁻] = cα, and [B] = c(1 − α).'),
  ('Substitute in Kb','Kb = [BH⁺][OH⁻]/[B] = cα²/(1 − α).')],
 'Replacing the remaining molecular concentration by c without first identifying the exact expression.',
 'Ostwald dilution law contains the remaining un-ionized fraction in its denominator.')

item('C3.3',
 'A weak monoprotic acid is diluted to nine times its original volume at constant temperature. In the small-ionization limit, how do its ionization fraction α and [H⁺] change?',
 'α becomes 3α; [H⁺] becomes [H⁺]/3',
 [('α becomes α/3; [H⁺] becomes [H⁺]/3','Ion concentration falls, but fractional ionization rises on dilution.'),
  ('α becomes 3α; [H⁺] becomes 3[H⁺]','The increase in ionization fraction does not outweigh the ninefold decrease in analytical concentration.'),
  ('α becomes 9α; [H⁺] is unchanged','Fractional ionization scales as the square root of the dilution factor, not the factor itself.')],
 'Use the separate concentration dependences of ionization fraction and hydrogen-ion concentration.',
 [('Apply dilution to α','α ≈ √(Ka/C). Replacing C by C/9 multiplies α by three.'),
  ('Apply dilution to [H⁺]','[H⁺] ≈ √(KaC), so it falls by three: α becomes 3α and [H⁺] becomes [H⁺]/3.')],
 'Confusing a fraction ionized with the number of ions per unit volume.',
 'Dilution raises fractional ionization while lowering ion concentration in the weak-ionization regime.')

item('C4.1',
 'For 0.10 M H₃Z, K₁ = 2 × 10⁻³, K₂ = 4 × 10⁻⁸ and K₃ = 6 × 10⁻¹³. Which acid-derived species has the lowest equilibrium concentration?',
 'Z³⁻',
 [('H₃Z','A substantial un-ionized acid concentration remains because the first ionization is incomplete.'),
  ('H₂Z⁻','The first ionization is much more extensive than the later steps.'),
  ('HZ²⁻','The third ionization is still more strongly suppressed than the second.')],
 'Compare successive concentration ratios, using the acidic medium formed by the first ionization.',
 [('Use the successive equilibria','[HZ²⁻]/[H₂Z⁻] = K₂/[H⁺] and [Z³⁻]/[HZ²⁻] = K₃/[H⁺].'),
  ('Order the minor species','The first ionization supplies [H⁺] much greater than K₂ and K₃, so successive deprotonation strongly reduces abundance. Z³⁻ is least abundant.')],
 'Treating all three ionizable protons as equally dissociated.',
 'In an acidic polyprotic-acid solution, later deprotonated species are suppressed by the earlier H⁺.')

item('C4.2',
 'An amino acid has forms H₂G⁺, HG and G⁻, with successive constants K₁ and K₂. For its chloride salt of concentration c, which equation determines h = [H⁺]? Include water ionization.',
 'h = Kw/h + c(K₁h + 2K₁K₂)/(h² + K₁h + K₁K₂)',
 [('h = Kw/h + cK₁h/(h² + K₁h + K₁K₂)','Each G⁻ represents two lost protons relative to H₂G⁺, so its contribution cannot be omitted.'),
  ('h = Kw/h + c(h² − K₁K₂)/(h² + K₁h + K₁K₂)','This replaces the proton-release balance by the net amino-acid charge and ignores the chloride counterion.'),
  ('h² = K₁K₂','The mean-pKa approximation describes the amphiprotic form HG under restrictions, not the fully protonated chloride salt.')],
 'Combine amino-acid mass balance, the two dissociation ratios and electroneutrality.',
 [('Express the species',['Let D = h² + K₁h + K₁K₂. Then [H₂G⁺] = ch²/D and [G⁻] = cK₁K₂/D.','The chloride concentration is c, and [OH⁻] = Kw/h.']),
  ('Use electroneutrality',['h + [H₂G⁺] = c + [G⁻] + Kw/h.','Substitution gives h = Kw/h + c(K₁h + 2K₁K₂)/(h² + K₁h + K₁K₂).'])],
 'Using the mean of two pKa values for the fully protonated chloride salt.',
 'For coupled proton equilibria, account for the preparation form and every counterion before making approximations.')

item('C4.3',
 'Acids HA and HB have constants K₁ and K₂, with K₁ > K₂. For HA + B⁻ ⇌ A⁻ + HB, which pair gives the stronger base and the equilibrium constant?',
 'B⁻; K₁/K₂',
 [('A⁻; K₁/K₂','A⁻ is the conjugate of the stronger acid and is therefore the weaker base.'),
  ('B⁻; K₂/K₁','The forward reaction uses HA dissociation and the reverse of HB dissociation.'),
  ('A⁻; K₁K₂','This gets both the strength order and the reaction algebra wrong.')],
 'Reverse the HB dissociation equation and use the conjugate-strength relation.',
 [('Compare conjugate bases','Kb(A⁻) = Kw/K₁ and Kb(B⁻) = Kw/K₂. Since K₁ > K₂, B⁻ is the stronger base.'),
  ('Combine the proton equilibria','Add HA ⇌ H⁺ + A⁻ to H⁺ + B⁻ ⇌ HB. The resulting constant is K₁/K₂.')],
 'Assigning a stronger conjugate base to the stronger acid.',
 'A proton-transfer equilibrium favours formation of the weaker acid and weaker base.')

item('D1.1',
 'Solid sodium nitrite is added to aqueous nitrous acid without appreciable volume change at constant temperature. The ionization of HNO₂ and its Ka respectively',
 'Decrease and remain unchanged',
 [('Increase and remain unchanged','The added nitrite is a common ion and suppresses, rather than promotes, HNO₂ ionization.'),
  ('Decrease and decrease','The equilibrium composition changes, but Ka is fixed at the same temperature.'),
  ('Remain unchanged and increase','Adding a common-ion salt affects fractional ionization, not the temperature-fixed Ka.')],
 'Identify the common ion in HNO₂ ⇌ H⁺ + NO₂⁻.',
 [('Identify the added species','Sodium nitrite supplies NO₂⁻, a product of acid ionization.'),
  ('Restore the equilibrium ratio','The equilibrium shifts toward HNO₂, decreasing its ionization fraction while Ka remains unchanged.')],
 'Interpreting suppression of ionization as a decrease in the acid equilibrium constant.',
 'Common ions change ionization at fixed temperature, not the ionization constant.')

item('D1.2',
 'H₂S is passed through an acidic solution containing two divalent metals whose sulfides have widely different Ksp values. Selective precipitation is possible mainly because added acid',
 'Suppresses H₂S ionization, allowing only the lower-threshold sulfide to precipitate',
 [('Increases [S²⁻], so only the more soluble sulfide precipitates','Acid suppresses both dissociation steps and lowers free sulfide concentration.'),
  ('Changes each sulfide Ksp until their solubilities become equal','At fixed temperature the solubility products do not adjust to become equal.'),
  ('Supplies S²⁻ directly through complete H₂S ionization','H₂S is weakly ionized, especially in an acidic medium.')],
 'Connect proton common-ion suppression to the ionic-product thresholds.',
 [('Control free sulfide','Added H⁺ suppresses successive H₂S ionization, keeping [S²⁻] low.'),
  ('Compare precipitation thresholds','For each MS, precipitation requires [M²⁺][S²⁻] > Ksp. A low sulfide level can exceed only the lower threshold.')],
 'Comparing salt constants without accounting for the acid-controlled free sulfide concentration.',
 'Controlling a common ion can select which solubility-product threshold is crossed.')

item('D2.1',
 'Which mixture forms an acidic buffer after reaction? HNO₂ is a weak acid.',
 'HNO₂ (40 mL, 0.30 M) + KOH (20 mL, 0.20 M)',
 [('HNO₂ (40 mL, 0.30 M) + KOH (60 mL, 0.20 M)','The acid and hydroxide amounts are equal, leaving its salt rather than an acid-conjugate-base buffer.'),
  ('HNO₃ (40 mL, 0.30 M) + KOH (20 mL, 0.20 M)','This leaves excess strong acid, not a weak acid with its conjugate base.'),
  ('KNO₂ (40 mL, 0.30 M) + KOH (20 mL, 0.20 M)','This contains the weak-acid anion and strong base, without its conjugate acid.')],
 'Compare acid and hydroxide mole amounts and identify what remains.',
 [('Neutralize the weak acid','The specified HNO₂ mixture contains 12 mmol acid and 4 mmol hydroxide, leaving 8 mmol HNO₂ and producing 4 mmol NO₂⁻.'),
  ('Identify the pair','Appreciable HNO₂ and its conjugate base coexist, giving an acidic buffer.')],
 'Assuming any acid-base mixture is a buffer, even at complete neutralization.',
 'Partial neutralization of a weak acid can prepare its acid-conjugate-base buffer.')

numerical('D2.2',
 'A buffer contains 0.060 mol HA and 0.020 mol NaA. After adding 0.010 mol NaOH, its approximate pH is (pKa = 4.70; log 0.6 = −0.22; volume change negligible)',
 [q('na','mol','given','.060','0.060 mol HA'),q('ns','mol','given','.020','0.020 mol NaA'),
  q('nb','mol','given','.010','0.010 mol NaOH'),q('pka','','given','4.70','pKa = 4.70'),
  q('naf','mol','intermediate'),q('nsf','mol','intermediate'),q('ph','','find',quote='pH')],
 [st('naf','naf = na-nb'),st('nsf','nsf = ns+nb'),st('ph','ph = pka+log(nsf/naf)')], 'ph','',
 [(4.22,'This uses the original salt-to-acid ratio and ignores the added hydroxide.'),(4.92,'This inverts the final salt-to-acid ratio.'),(9.52,'This reports the complementary pOH instead of pH.')],
 'Consume HA with hydroxide before applying the Henderson equation to the new mole ratio.',
 [('Neutralize first',['HA + OH⁻ → A⁻ + H₂O.','The final amounts are 0.050 mol HA and 0.030 mol A⁻.']),
  ('Calculate the new pH','pH ≈ pKa + log(nA⁻/nHA) = 4.70 + log(0.6) = 4.48.')],
 'Putting the original buffer amounts into the Henderson equation after a strong-base addition.',
 'For a buffer dose problem, do stoichiometry first and equilibrium second.', 'Find the approximate buffer pH after adding NaOH.')

item('D2.3',
 'A buffer contains weak base B and its salt BHCl. At 25°C, write r = [B]/[BH⁺]. Its approximate pH is',
 '14 − pKb + log r',
 [('pKb − log r','This gives pOH, not pH.'),
  ('14 − pKb − log r','This reverses the base-to-conjugate-acid ratio.'),
  ('pKb + log r','This uses both the wrong ratio sign and the wrong pH versus pOH relation.')],
 'Start with Kb = [BH⁺][OH⁻]/[B], then convert pOH to pH.',
 [('Write the hydroxide concentration','[OH⁻] = Kb[B]/[BH⁺] = Kb r, giving pOH = pKb − log r.'),
  ('Convert the logarithmic scale','At 25°C, pH = 14 − pOH = 14 − pKb + log r.')],
 'Copying an inverted basic-buffer ratio without checking the mass-action expression.',
 'More free base relative to its conjugate acid increases a basic buffer pH.')

item('D2.4',
 'Buffers made from the same weak acid have equal volumes and equal total concentration [HA] + [A⁻]. Which composition gives the greatest buffer capacity near its own pH?',
 '[HA] : [A⁻] = 1 : 1',
 [('[HA] : [A⁻] = 1 : 9','This has less acid available to consume added base than the balanced mixture.'),
  ('[HA] : [A⁻] = 9 : 1','This has less conjugate base available to consume added acid than the balanced mixture.'),
  ('[HA] : [A⁻] = 1 : 99','Extreme imbalance reduces capacity despite the large amount of one component.')],
 'At fixed total concentration, compare the availability of both conjugate components.',
 [('Identify the two buffers against disturbance','A⁻ consumes added H⁺, while HA consumes added OH⁻.'),
  ('Balance the components','For the same total concentration, the buffer contribution to capacity is proportional to [HA][A⁻]/([HA]+[A⁻]). It is greatest at [HA] : [A⁻] = 1 : 1.')],
 'Equating a high concentration of only one component with high capacity against either disturbance.',
 'For a fixed conjugate-pair total, capacity is greatest near pH = pKa.')

item('D3.1',
 'Which salt gives an acidic aqueous solution at 25°C because its cation hydrolyses? Methylamine is a weak base.',
 'CH₃NH₃Cl',
 [('KNO₃','Its ions derive from a strong base and strong acid and do not appreciably hydrolyse.'),
  ('HCOONa','Formate is the conjugate base of a weak acid and produces an alkaline solution by anion hydrolysis.'),
  ('KBr','Neither K⁺ nor Br⁻ appreciably hydrolyses in water.')],
 'Identify the conjugate acid of the stated weak base.',
 [('Identify the hydrolysing cation','CH₃NH₃⁺ is the conjugate acid of weak base CH₃NH₂.'),
  ('Write the water reaction','CH₃NH₃⁺ + H₂O ⇌ CH₃NH₂ + H₃O⁺ produces an acidic solution; the salt is CH₃NH₃Cl.')],
 'Assuming complete salt dissociation implies a neutral solution.',
 'The conjugate acid of a weak base can hydrolyse even when its salt dissociates completely.')

numerical('D3.2',
 'At 25°C, a 0.040 M solution of BHCl is prepared. For the weak base B, Kb = 4.0 × 10⁻⁶ mol L⁻¹. The approximate solution pH is',
 [q('c','mol/L','given','.040','0.040 M'),q('kb','mol/L','given','4e-6','Kb = 4.0 × 10⁻⁶ mol L⁻¹'),
  q('kw','mol^2/L^2','constant','1e-14'),q('ka','mol/L','intermediate'),q('h','mol/L','intermediate'),
  q('cs','mol/L','constant','1'),q('ph','','find',quote='pH')],
 [st('ka','ka*kb = kw'),st('h','h^2 = ka*c'),st('ph','ph = -log(h/cs)')], 'ph','',
 [(9.00,'This treats the conjugate-acid salt as basic.'),(3.40,'This incorrectly uses Kb as the ionization constant of BH⁺.'),(7.00,'This ignores hydrolysis of the conjugate acid BH⁺.')],
 'Find the cation acid constant from Kw/Kb, then apply the weak-acid approximation.',
 [('Find the reacting ion constant','Ka(BH⁺) = Kw/Kb = 10⁻¹⁴/(4.0 × 10⁻⁶) = 2.5 × 10⁻⁹ mol L⁻¹.'),
  ('Calculate the acidity',['[H⁺] ≈ √(KaC) = √(2.5 × 10⁻⁹ × 0.040) = 1.0 × 10⁻⁵ M.','pH ≈ 5.00. The hydrolysed fraction is small.'])],
 'Using the parent base Kb directly for its protonated cation.',
 'A weak-base salt behaves as a weak acid with Ka = Kw/Kb.', 'Find the approximate pH of the salt solution.')

item(
 'D3.3',
 'For a sodium salt NaA of a weak acid with pKa, let c be its concentration in mol L⁻¹. In the weak-hydrolysis approximation at 25°C, its pH is',
 '(14 + pKa + log c)/2',
 [('(14 + pKa − log c)/2', 'This gives the wrong concentration dependence for an anion that produces hydroxide.'), ('(14 − pKa − log c)/2', 'This is pOH for the basic salt; subtracting it from 14 gives the required pH.'), ('(pKa − log c)/2', 'This is the approximate pH of the parent weak acid, not its sodium salt.')],
 'Treat A⁻ as a weak base with Kb = Kw/Ka.',
 [('Find hydroxide concentration', ['[OH⁻] ≈ √(Kw c/Ka), with concentrations expressed in mol L⁻¹.']), ('Take logarithms', ['pOH = (14 − pKa − log c)/2, so pH = (14 + pKa + log c)/2.'])],
 'Using the parent acid pH expression for its basic salt.',
 'Hydrolysis of a weak-acid anion raises pH, and higher salt concentration raises it further.',
 'Select the correct conclusion for the stated system.')

item('D4.1',
 'For a salt BH⁺A⁻, Ka(HA) > Kb(B). In the usual salt-hydrolysis approximation at 25°C, which description of its aqueous solution is correct?',
 'Acidic; pH is approximately independent of salt concentration',
 [('Basic; pH is approximately independent of salt concentration','The stronger parent acid gives the acidic, not basic, case.'),
  ('Neutral; both ions hydrolyse equally','Both ions can hydrolyse without their acid and base effects being equal.'),
  ('Acidic; pH always falls by one unit on tenfold dilution','The concentration cancels in the usual weak-acid weak-base salt approximation.')],
 'Compare the parent pKa and pKb in the weak-weak salt expression.',
 [('Use the strength inequality','Ka > Kb implies pKa < pKb.'),
  ('Apply the salt approximation','pH ≈ 7 + (pKa − pKb)/2 is below 7 and contains no salt-concentration term. The solution is acidic, with approximately concentration-independent pH.')],
 'Assuming that hydrolysis by both ions automatically gives neutrality.',
 'For a weak-acid weak-base salt, compare the two parent strengths and check the approximation before using concentration independence.')

item('D4.2',
 'A solution of NaHA has concentration c. For diprotic H₂A, K₁ ≫ K₂, c ≫ K₁ and cK₂ ≫ Kw. Its approximate pH is',
 '(pK₁ + pK₂)/2',
 [('(pK₂ − log c)/2','This treats HA⁻ solely as an acid and ignores its proton-accepting role.'),
  ('(pKw + pK₁ + log c)/2','This treats HA⁻ solely as a base and ignores its proton-donating role.'),
  ('(pK₁ − log c)/2','This is the parent acid approximation rather than the amphiprotic salt result.')],
 'Use both proton-transfer roles of HA⁻ and the salt charge balance.',
 [('Use the dominant species','Under the stated inequalities, [HA⁻] ≈ c and the small H⁺ and OH⁻ terms leave [H₂A] ≈ [A²⁻].'),
  ('Multiply the two constants','K₁K₂ = [H⁺]²[A²⁻]/[H₂A] ≈ [H⁺]², giving pH ≈ (pK₁ + pK₂)/2.')],
 'Using just one ionization constant for a species that can both lose and gain a proton.',
 'The mean-pKa rule for an amphiprotic salt requires dominance and water-ionization conditions.')

item('E1.1',
 'A salt M₃X dissolves into M⁺ and X³⁻ without hydrolysis. If its molar solubility in pure water is s, its concentration solubility product is',
 'Ksp = 27s⁴',
 [('Ksp = 3s²','This multiplies the ion concentrations without raising [M⁺] to its coefficient three.'),
  ('Ksp = s⁴','This uses the correct total exponent but omits the ion-concentration multiplier three.'),
  ('Ksp = 9s⁴','The multiplier three is cubed, not squared.')],
 'Convert one dissolved formula unit into the corresponding ion amounts.',
 [('Write the ion concentrations','M₃X(s) ⇌ 3M⁺ + X³⁻, so [M⁺] = 3s and [X³⁻] = s.'),
  ('Apply mass action','Ksp = [M⁺]³[X³⁻] = (3s)³s = 27s⁴.')],
 'Using each ion concentration as s regardless of the dissolution coefficient.',
 'The stoichiometry determines both the concentration multiplier and its power in Ksp.')

numerical('E1.2',
 'The mass solubility of a non-hydrolysing 1:1 salt MX is 9.0 × 10⁻⁴ g L⁻¹. Its molar mass is 180 g mol⁻¹. Its concentration solubility product is',
 [q('w','g/L','given','9e-4','9.0 × 10⁻⁴ g L⁻¹'),q('mm','g/mol','given','180','180 g mol⁻¹'),
  q('s','mol/L','intermediate'),q('k','mol^2/L^2','find',quote='solubility product')],
 [st('s','w = s*mm'),st('k','k = s^2')], 'k','mol² L⁻²',
 [(8.1e-7,'This squares the mass concentration without converting it to molar concentration.'),(5e-6,'This is the molar solubility, not its square.'),(2.5e-9,'This loses two powers of ten when squaring the molar solubility.')],
 'Convert grams per litre to moles per litre, then square for the 1:1 salt.',
 [('Convert the solubility','s = (9.0 × 10⁻⁴)/180 = 5.0 × 10⁻⁶ mol L⁻¹.'),
  ('Use the two equal ion concentrations','Ksp = s² = (5.0 × 10⁻⁶)² = 2.5 × 10⁻¹¹ mol² L⁻².')],
 'Putting a mass concentration directly into an equilibrium concentration product.',
 'Ksp uses molar ion concentrations; mass solubility must first be divided by molar mass.', 'Find the concentration solubility product of MX.')

numerical('E1.3',
 'For non-hydrolysing MX₂(s) ⇌ M²⁺(aq) + 2X⁻(aq), Ksp = 1.08 × 10⁻¹⁰ mol³ L⁻³. Its molar solubility in pure water is',
 [q('k','mol^3/L^3','given','1.08e-10','Ksp = 1.08 × 10⁻¹⁰ mol³ L⁻³'),q('s','mol/L','find',quote='molar solubility')],
 [st('s','k = s*(2*s)^2')], 's','mol L⁻¹',
 [(6e-4,'This gives the anion concentration 2s rather than the salt molar solubility.'),
  ((1.08e-10)**(1/3),'This takes a cube root but omits the factor four from (2s)².'),
  (1.5e-4,'This divides the metal-ion molar solubility by two unnecessarily.')],
 'Write both ion concentrations in terms of dissolved formula units per litre.',
 [('Use dissolution stoichiometry','If the molar solubility is s, then [M²⁺] = s and [X⁻] = 2s.'),
  ('Find the positive solubility','Ksp = s(2s)² = 4s³. Thus s³ = 2.70 × 10⁻¹¹ and s = 3.0 × 10⁻⁴ mol L⁻¹.')],
 'Treating the anion concentration as s instead of 2s.',
 'For MX₂ in pure water, Ksp = 4s³ when no other equilibria affect the ions.', 'Find the molar solubility of MX₂.')

item('E2.1',
 'A sparingly soluble salt MX₂ dissolves into M²⁺ and X⁻. In a solution containing an excess common-ion concentration [X⁻] = c, its approximate molar solubility is',
 'Ksp/c²',
 [('Ksp/c','There are two X⁻ factors in the solubility-product expression.'),
  ('√(Ksp/c)','The metal concentration enters to the first power, not the second.'),
  ('(Ksp/4)¹ᐟ³','This is the pure-water expression and ignores the excess common ion.')],
 'Use the externally maintained common-ion concentration instead of the pure-water stoichiometric value.',
 [('Identify the concentrations','Let dissolved MX₂ supply [M²⁺] = s. The excess common ion gives [X⁻] ≈ c.'),
  ('Apply the product','Ksp ≈ sc², so the molar solubility is Ksp/c².')],
 'Using [X⁻] = 2s when an excess external common-ion source controls it.',
 'An excess common ion fixes its own concentration approximately; the other ion follows from Ksp.')

item('E2.2',
 'Non-hydrolysing salts MX and QY₂ have numerically equal Ksp = 4.0 × 10⁻¹² in the molar concentration convention. Which comparison of pure-water molar solubilities is correct?',
 'QY₂ is more soluble than MX',
 [('MX is more soluble than QY₂','For these data, √Ksp for MX is smaller than (Ksp/4)¹ᐟ³ for QY₂.'),
  ('Their molar solubilities are equal','Equal numerical solubility products imply equal solubility only when the relevant stoichiometric relations match.'),
  ('Their dissolved cation concentrations must be equal','Each cation concentration equals its own salt solubility, which differs for these stoichiometries.')],
 'Use a separate solubility-product relation for each dissolution stoichiometry.',
 [('Evaluate MX','For MX, Ksp = s₁², so s₁ = 2.0 × 10⁻⁶ mol L⁻¹.'),
  ('Evaluate QY₂','For QY₂, Ksp = 4s₂³, so s₂ = 1.0 × 10⁻⁴ mol L⁻¹. QY₂ is more soluble than MX.')],
 'Comparing numerical Ksp values as if all salts produced the same numbers of ions.',
 'Compare molar solubilities after applying each salt stoichiometry, not Ksp alone.')

item('E2.3',
 'When AgCl(s) dissolves more readily in aqueous NH₃ than in water at the same temperature, which explanation is NOT correct?',
 'Complex formation increases the thermodynamic Ksp of AgCl',
 [('Formation of [Ag(NH₃)₂]⁺ lowers free Ag⁺ concentration','Complex formation removes free Ag⁺ from the dissolution equilibrium.'),
  ('Removal of free Ag⁺ promotes further AgCl dissolution','Lowering a dissolved product activity drives dissolution forward.'),
  ('Total dissolved silver can exceed free Ag⁺ concentration','Total silver includes silver present in complexes as well as free Ag⁺.')],
 'Distinguish the thermodynamic dissolution constant from the total solubility in a complexing medium.',
 [('Follow the side equilibrium','Ammonia binds Ag⁺ in a soluble complex, allowing more AgCl to dissolve while the free-ion product stays at equilibrium.'),
  ('Identify the incorrect explanation','The thermodynamic Ksp at the same temperature is unchanged. Claiming that complex formation increases it is incorrect.')],
 'Treating increased total solubility as proof that the intrinsic dissolution constant has increased.',
 'A side reaction can increase total solubility without changing the thermodynamic Ksp.')

item('E3.1',
 'Equal volumes of 2.0 × 10⁻⁴ M MNO₃ and 2.0 × 10⁻⁴ M NaX are mixed. For MX, Ksp = 2.0 × 10⁻⁸ mol² L⁻². The result is',
 'No precipitation, because dilution makes Qsp less than Ksp',
 [('Precipitation, because the original concentration product exceeds Ksp','The concentrations must be halved before the product is compared with Ksp.'),
  ('A saturated solution, because Qsp equals Ksp','The mixed product is 1.0 × 10⁻⁸, which is below the given Ksp.'),
  ('Precipitation, because equal ion amounts always form a solid','Equal stoichiometric amounts do not ensure that the precipitation threshold is exceeded.')],
 'Dilute each ion into the combined volume before comparing its product with Ksp.',
 [('Account for mixing','Each ion concentration becomes 1.0 × 10⁻⁴ M because the volume doubles.'),
  ('Compare the product','Qsp = (10⁻⁴)² = 1.0 × 10⁻⁸ < 2.0 × 10⁻⁸. The mixture is unsaturated and no precipitate forms.')],
 'Using the unmixed stock-solution concentrations in Qsp.',
 'Calculate ion concentrations after mixing before checking for precipitation.')

item('E3.2',
 'A solution contains 0.010 M M⁺ and 0.010 M N²⁺. For MX and NX₂, Ksp values are 1.0 × 10⁻⁹ and 4.0 × 10⁻¹² respectively. On adding X⁻ slowly, which precipitates first?',
 'MX, because its threshold [X⁻] is lower',
 [('NX₂, because its numerical Ksp is smaller','Different anion exponents require comparison of threshold concentrations, not raw Ksp values.'),
  ('Both together, because the initial metal concentrations are equal','Equal metal concentrations do not make their different solubility-product thresholds equal.'),
  ('NX₂, because it requires twice as many anions per formula unit','The required ion count enters the equilibrium concentration power, not a rule that makes NX₂ precipitate first.')],
 'Solve each saturation condition for the common added anion concentration.',
 [('Find the MX threshold','[X⁻] = Ksp/[M⁺] = 10⁻⁹/10⁻² = 1.0 × 10⁻⁷ M.'),
  ('Find the NX₂ threshold','[X⁻] = √(Ksp/[N²⁺]) = √(4.0 × 10⁻¹⁰) = 2.0 × 10⁻⁵ M. The lower threshold belongs to MX, which precipitates first.')],
 'Choosing the smaller Ksp without respecting different stoichiometric powers.',
 'Fractional precipitation is decided by the free-ion concentration needed to reach each saturation threshold.')

numerical('E3.3',
 'PbI₂(s) is in equilibrium with a solution whose final free [I⁻] = 0.030 M. Given Ksp = 7.2 × 10⁻⁹ mol³ L⁻³, the free [Pb²⁺] is',
 [q('ci','mol/L','given','.030','[I⁻] = 0.030 M'),q('k','mol^3/L^3','given','7.2e-9','Ksp = 7.2 × 10⁻⁹ mol³ L⁻³'),
  q('cp','mol/L','find',quote='free [Pb²⁺]')],
 [st('cp','k = cp*ci^2')], 'cp','mol L⁻¹',
 [(2.4e-7,'This divides by [I⁻] rather than its square.'),(1.6e-5,'This inserts an extra factor two even though the final iodide concentration is already supplied.'),
  ((7.2e-9/4)**(1/3),'This uses the pure-water molar-solubility formula instead of the specified final common-ion concentration.')],
 'Substitute the given final free iodide concentration directly into the solubility product.',
 [('Write the equilibrium expression','Ksp = [Pb²⁺][I⁻]².'),
  ('Find the residual free metal','[Pb²⁺] = (7.2 × 10⁻⁹)/(0.030)² = 8.0 × 10⁻⁶ mol L⁻¹.')],
 'Using the pure-water relation [I⁻] = 2s despite the independently specified final iodide concentration.',
 'Use free equilibrium ion concentrations in Ksp, including each stoichiometric power.', 'Find the final free lead(II) concentration.')

item('E4.1',
 'AB(s) and A₂C(s), with solubility products K₁ and K₂, coexist in excess neutral ligand L. Only AL⁺ forms, with β = [AL⁺]/([A⁺][L]). For fixed free [L] = l, which equation determines x = [A⁺]? Neglect hydrolysis.',
 '(1 + βl)x³ = K₁x + 2K₂',
 [('x³ = K₁x + 2K₂','This omits the extra dissolved cation bound in AL⁺.'),
  ('(1 + βl)x³ = K₁x + K₂','The divalent C²⁻ contributes twice its concentration to the negative charge.'),
  ('x³ = (1 + βl)(K₁x + 2K₂)','The factor 1 + βl multiplies the total cation contribution on the left; this expression puts that factor on the wrong side.')],
 'Combine both solubility products, the complex-formation relation and charge balance.',
 [('Express free and bound ions',['[B⁻] = K₁/x, [C²⁻] = K₂/x² and [AL⁺] = βlx.','The ligand is neutral, and AB and A₂C supply no other counterions.']),
  ('Impose electroneutrality',['x + βlx = K₁/x + 2K₂/x².','Multiply by x² to obtain (1 + βl)x³ = K₁x + 2K₂.'])],
 'Adding the separate pure-water salt solubilities, or forgetting the charge carried by the complex.',
 'Coexisting salts and complex formation require free-ion products plus a shared charge balance.')

item('E4.2',
 'For dilute solutions of a sparingly soluble salt, which statements are correct?\nI. Thermodynamic Ksp is fixed at a specified temperature.\nII. A common ion can lower molar solubility without changing Ksp.\nIII. A saturated solution in equilibrium with solid has Qsp = Ksp.\nIV. Qsp < Ksp causes precipitation.',
 'I, II and III',
 [('I, II and IV','Precipitation requires Qsp greater than Ksp; the saturated-equilibrium statement is true.'),
  ('I, III and IV','The common-ion statement is true, while the stated precipitation inequality is reversed.'),
  ('II, III and IV','The temperature-fixed constant statement is true, and the final precipitation criterion is false.')],
 'Check constant, medium, saturation and precipitation as four separate ideas.',
 [('Check the first three statements','Ksp is fixed for the specified reaction at fixed temperature; common ions can lower solubility; a saturated solution at equilibrium with solid has Qsp = Ksp.'),
  ('Check the precipitation inequality','Qsp < Ksp permits further dissolution if solid is available. Precipitation requires Qsp > Ksp, so I, II and III are correct.')],
 'Calling an unsaturated solution supersaturated by reversing the ionic-product inequality.',
 'Qsp < Ksp: unsaturated; Qsp = Ksp: saturated equilibrium; Qsp > Ksp: precipitation is favoured.')

assert set(items)==set(vs), (set(vs)-set(items),set(items)-set(vs))
(ROOT/'drafts').mkdir(exist_ok=True)
for m in tree['models']:
    for lv in m['levels']:
        data={'items':[items[v['code']] for v in lv['variants']]}
        (ROOT/'drafts'/f"{lv['code']}.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
(ROOT/'auto/numerical_authoring_report.json').write_text(json.dumps(numeric_reports,ensure_ascii=False,indent=2)+'\n')
print('Wrote',len(items),'items in',sum(len(m['levels']) for m in tree['models']),'levels.')
