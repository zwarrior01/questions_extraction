"""Authoring data for the chapter map; no model/API calls."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
dg = json.loads((ROOT / 'digest.json').read_text())
subs = {s['section']: s for t in dg['syllabus'] for s in t['subtopics']}
teaching_ids = set()
for chunk in json.loads((ROOT/'chapter.json').read_text())['chunks']:
    if chunk['chunk_text'].lstrip().startswith('SUMMARY'):
        break
    teaching_ids.add(chunk['id'])
models = []
variants = {}

def model(code, name, description):
    models.append(dict(code=code, name=name, description=description, levels=[]))

def level(code, name, description):
    models[-1]['levels'].append(dict(code=code, name=name, description=description,
                                    owner_code='Model ' + code[0], variants=[]))

def v(name, form, sections, difficulty=2, nature='concept', formulas=(), mistakes=()):
    lv = models[-1]['levels'][-1]
    code = lv['code'] + '.' + str(len(lv['variants']) + 1)
    ss = [subs[s] for s in sections.split(',')]
    chunks = [c['chunk_id'] for s in ss for c in s['chunks'] if c['chunk_id'] in teaching_ids]
    # Include relevant actual passages, not merely the first introductory chunk.
    item = dict(code=code, name=name, form=form, nature=nature, difficulty=difficulty,
                role='anchor' if not lv['variants'] else ('challenge' if difficulty >= 4 else 'practice'),
                subtopic_ids=[s['subtopic_id'] for s in ss], chunk_ids=chunks,
                formulas=list(formulas), common_mistakes=list(mistakes), figure=False,
                figure_idea=None, owner_code=None, refs=[])
    lv['variants'].append(item)
    variants[code] = item

model('A', 'Physical and chemical equilibrium; equilibrium constants',
      'Owner Model A, extended to cover all physical equilibria and composition calculations.')
level('A1', 'Dynamic balance and active mass', 'Interpret macroscopic constancy and microscopic exchange.')
v('Dynamic balance', 'Choose the correct interpretation of unchanging composition in a reversible system.', '6.1.1,6.1.5,6.2', 1, mistakes=['Equilibrium means reactions stop', 'Equal rates imply equal concentrations'])
v('Vapour and sublimation equilibria', 'Predict equilibrium vapour pressure after changing headspace while a condensed phase remains.', '6.1.2,6.1.3', 2, mistakes=['Pressure is inversely proportional to headspace even after re-equilibration'])
v('Saturation and gas dissolution', 'Predict dissolved gas concentration after changing gas partial pressure at fixed temperature.', '6.1.4', 2, formulas=['c proportional to p'], mistakes=['Use total rather than partial pressure'])
v('Active mass and reversible rates', 'Convert equilibrium masses of isomers in a common volume into a concentration ratio and use first-order reversible rate equality.', '6.3,6.9', 3, formulas=['kf[X] = kb[Y]', '[Y]/[X] = mY/mX for isomers in a common volume'], mistakes=['Equate rate constants instead of rates', 'Invert the equilibrium product-to-reactant mass ratio'])
level('A2', 'Constructing and transforming constants', 'Write expressions, count gases and combine reactions.')
v('Pure phases in equilibrium expressions', 'Select the equilibrium expression for a reaction with pure solids and aqueous ions.', '6.3,6.5', 2, mistakes=['Include pure solids', 'Use stoichiometric factors inside concentrations'])
v('Pressure versus concentration constants', 'Select the Kp/Kc relation from gaseous stoichiometry, excluding condensed phases.', '6.4.1', 2, formulas=['Kp = Kc(RT)^Δng'], mistakes=['Count solid coefficients in Δng', 'Reverse Δng'])
v('Reaction algebra', 'Combine two reactions and reverse or scale the net equation to express its constant.', '6.3,6.7', 3, formulas=['Knet = product of constituent constants', 'Kreverse = 1/K', 'Kn = K^n'], mistakes=['Add constants when adding reactions', 'Forget a square root'])
v('Heterogeneous gas-pressure ratios', 'Express Kp in terms of total pressure after a pure solid decomposes into gases in fixed stoichiometric proportions.', '6.4.1,6.5', 3, formulas=['pi = ni P/ntotal'], mistakes=['Omit gas coefficient powers', 'Include pure solid concentration'])
level('A3', 'Equilibrium composition and dissociation', 'Use stoichiometry, mole fractions and pressure data.')
v('Extent and equilibrium concentrations', 'Find Kc from initial reactant amounts and an equilibrium product concentration.', '6.6.3', 3, 'numerical', ['Kc = product/reactant concentration powers'], ['Use initial concentrations in Kc'])
v('Dissociation and total moles', 'Derive Kp in terms of dissociation fraction and total pressure for an initially pure gas.', '6.4.1,6.6.3', 3, formulas=['pi = yi P'], mistakes=['Use initial total moles at equilibrium', 'Miss product coefficient'])
v('Pressure change and dissociation', 'Use initial and final total pressures at fixed volume and temperature to find a dissociation Kp.', '6.4.1,6.6.3', 3, 'numerical', ['Ptotal = Pinitial(1+α) for AB dissociation'], ['Treat total pressure as parent partial pressure'])
v('Total-mole bookkeeping', 'Express total equilibrium gas moles in terms of initial amounts, a product amount and gaseous stoichiometric coefficients; includes Δng = 0 as the conserved-total case.', '6.6.3,6.4.1', 2, formulas=['ntotal = ninitial + Δng ξ'], mistakes=['Add product moles without subtracting consumed reactants'])
level('A4', 'Direction, extent and Gibbs energy', 'Distinguish K, Q, ΔG and ΔG°.')
v('Reaction quotient', 'Identify direction from Q versus K without confusing rate with extent.', '6.6.2,6.7', 2, formulas=['ΔG = RT ln(Q/K)'], mistakes=['Reverse the Q versus K criterion'])
v('Magnitude of K', 'Interpret reactant or product predominance for a specified equilibrium constant.', '6.6.1', 1, mistakes=['Large K means rapid reaction', 'Large K means zero reactant'])
v('Standard Gibbs energy', 'Calculate dimensionless K from a supplied ΔG° involving RT and a simple logarithm, without calculator work.', '6.7', 3, 'numerical', ['ΔG° = -RT ln K'], ['Use ΔG instead of ΔG°', 'Lose the negative sign'])

model('B', 'Le Chatelier principle and temperature response', 'Preserves all disturbances in owner Model B.')
level('B1', 'Concentration and heterogeneous equilibria', 'Distinguish species removal from changing inert pure-phase quantities.')
v('Removing a dissolved participant', 'Predict a coloured complex equilibrium shift when a free reactant is removed by another equilibrium.', '6.8.1', 3, mistakes=['Treat complexing agent as a catalyst'])
v('Buffering a gas pressure by solids', 'Predict final gas pressure after isothermal compression with both solid phases still present.', '6.5,6.8.2', 3, mistakes=['Apply Boyle law to final equilibrium without reaction'])
level('B2', 'Pressure, volume and inert gases', 'Keep total pressure and reacting partial pressures separate.')
v('Gas mole count', 'Select which gas equilibrium is shifted by isothermal compression.', '6.8.2', 2, mistakes=['Count solid moles', 'Compression always favours products'])
v('Inert gas at fixed volume', 'Predict equilibrium composition and K after inert gas addition at fixed volume and temperature.', '6.8.3', 2, mistakes=['Total pressure increase changes reacting partial pressures'])
v('Inert gas at fixed pressure', 'Predict dissociation after inert gas addition with a movable boundary at fixed temperature and pressure.', '6.8.3', 3, mistakes=['Apply fixed-volume conclusion at fixed pressure'])
level('B3', 'Temperature and combined disturbances', 'Use heat and volume changes to predict equilibrium response.')
v('Equilibrium yield', 'Select the pressure-temperature combination favouring a stated exothermic gas reaction.', '6.8.2,6.8.4', 2, mistakes=['Choose high temperature because the rate is faster'])
v('Temperature dependence of K', 'Infer reaction enthalpy sign or a van t Hoff relation from temperature dependence of K.', '6.8.4,6.7', 3, formulas=['d ln K/dT = ΔH°/(RT²)'], mistakes=['Endothermic K falls on heating'])
v('Ice-water pressure response', 'Infer melting and melting-point change from the relative densities of ice and water.', '6.1.1,6.8.2,6.8.4', 3, mistakes=['Apply gas-mole rules to condensed phases'])
level('B4', 'Catalyst and equilibrium', 'Separate kinetics from the equilibrium distribution.')
v('Catalysed approach', 'Choose what a catalyst changes for a reversible reaction before equilibrium.', '6.8.5', 1, mistakes=['Catalyst changes K', 'Catalyst accelerates only the forward direction'])

model('C', 'Acids, bases, water and ionization', 'Owner Model C including acid-strength and conjugate relations.')
level('C1', 'Acid-base descriptions', 'Apply the three definitions and identify conjugate species.')
v('Conjugates and amphiprotic ions', 'Identify a conjugate pair or amphiprotic species by one-proton transfer.', '6.10.2', 2, mistakes=['Change oxygen count instead of transferring one proton'])
v('Lewis pairs', 'Identify electron-pair donation and acceptance in an acid-base adduct.', '6.10.3', 2, mistakes=['Require a proton for every acid', 'Interchange donor and acceptor'])
v('Electrolyte and Arrhenius strength', 'Distinguish weak ionization from low concentration and relate it to conduction in water.', '6.9,6.10.1', 2, mistakes=['Dilution changes a weak acid into a strong acid'])
level('C2', 'pH, neutralization and water', 'Use equivalent amounts, water ionization and temperature.')
v('Strong acid-base mixing', 'Find pH after mixing unequal amounts of a monoprotic acid and a dihydroxide base.', '6.11.1,6.11.2', 3, 'numerical', ['n = cV', 'pH+pOH = pKw'], ['Miss two hydroxides per formula unit', 'Use initial rather than mixed volume'])
v('Neutrality at another temperature', 'Classify a solution using the neutral pH implied by a supplied Kw.', '6.11.1,6.11.2', 2, formulas=['neutral pH = pKw/2'], mistakes=['Neutral always means pH 7'])
v('Very dilute strong acid', 'Identify the pH range when water ionization cannot be neglected.', '6.11.1,6.11.2', 3, mistakes=['Take pH=-log analytical acid concentration at extreme dilution'])
level('C3', 'Weak electrolytes and dilution', 'Relate analytical concentration, fractional ionization and Ka or Kb.')
v('Weak acid ionization', 'Find the approximate hydrogen-ion concentration for a weak monoprotic acid, verifying small ionization.', '6.11.3', 3, 'numerical', ['Ka = Cα²/(1-α)'], ['Use Ka C instead of its square root'])
v('Weak base concentration dependence', 'Select the concentration relation for weak-base ionization, including the undissociated fraction.', '6.11.4', 2, formulas=['Kb = Cα²/(1-α)'], mistakes=['Use H+ in a base ionization expression'])
v('Dilution scaling', 'Predict the change in fractional ionization and ion concentration on dilution in the weak-ionization limit.', '6.11.3,6.11.4', 3, formulas=['α proportional to 1/sqrt(C)', '[H+] proportional to sqrt(C)'], mistakes=['Increased fractional ionization means increased ion concentration'])
level('C4', 'Successive ionization and acid strength', 'Combine proton equilibria and distinguish amphiprotic states.')
v('Successive dissociation', 'Identify the least abundant species or relative ionization constants of a polyprotic acid.', '6.11.6', 3, mistakes=['All protons ionize equally', 'Later ionization is easier'])
v('Amphiprotic mass balances', 'Select the exact charge balance for a protonated amino acid with supplied charge states, without a false ampholyte approximation.', '6.11.6,6.10.2', 4, mistakes=['Use the mean pKa for the fully protonated salt'])
v('Conjugate strength and proton transfer', 'Use relative Ka values to order conjugate bases and obtain a proton-transfer equilibrium constant.', '6.11.5,6.11.7', 3, formulas=['Ka Kb = Kw', 'Ktransfer = Ka(donor)/Ka(product acid)'], mistakes=['Stronger acid has stronger conjugate base'])
v('Minor ion of a diprotic acid', 'Find approximate divalent-anion concentration using first-step acidity and suppression of the second dissociation.', '6.11.3,6.11.6', 4, 'numerical', ['[A²⁻] = K2[HA⁻]/[H⁺]'], ['Use the first ionization constant for the minor anion', 'Multiply constants without dividing by [H⁺]²'])

model('D', 'Common ions, buffers and salt hydrolysis', 'Preserves owner Model D including buffer design and hydrolysis cases.')
level('D1', 'Common-ion suppression', 'Apply a shared ion to weak acid or base equilibria.')
v('Suppressing weak ionization', 'Choose the change in fractional ionization on adding a common-ion salt.', '6.11.8', 2, mistakes=['Common ion increases ionization'])
v('Sulfide control', 'Explain selective sulfide precipitation in acidic solution using common-ion suppression.', '6.11.8,6.13.2', 3, mistakes=['Acid increases free sulfide concentration'])
level('D2', 'Buffer formation, design and response', 'Neutralize first and apply conjugate-pair ratios second.')
v('Buffer preparation', 'Identify a buffer formed by partial neutralization of a weak acid.', '6.12.1', 2, mistakes=['A weak acid alone is always a useful buffer', 'Complete neutralization produces an acid buffer'])
v('Acid buffer after a strong-base dose', 'Calculate approximate pH after a stated small base addition to a conjugate acid-base mixture.', '6.12.1', 4, 'numerical', ['pH = pKa + log(nsalt/nacid)'], ['Ignore stoichiometric consumption before Henderson equation'])
v('Basic buffer relation', 'Select pH in terms of pKb and the base-to-conjugate-acid ratio.', '6.12.1', 3, formulas=['pH = pKw-pKb+log([B]/[BH+])'], mistakes=['Report pOH as pH', 'Invert buffer ratio'])
v('Buffer action and capacity', 'Choose which equal-total-concentration conjugate buffer best resists a small acid or base addition.', '6.12.1', 3, mistakes=['Buffer pH is exactly invariant', 'Capacity is greatest when one component is absent'])
level('D3', 'Hydrolysis of one ion', 'Relate parent acid/base strength to hydrolysis.')
v('Salt classification', 'Identify an acidic, basic or neutral salt using its hydrolysing ion.', '6.11.9', 2, mistakes=['All salts are neutral'])
v('Weak-base salt pH', 'Calculate approximate pH of a salt of a weak base and strong acid.', '6.11.9,6.11.5', 3, 'numerical', ['Ka(BH+) = Kw/Kb(B)', '[H+] = sqrt(Ka C)'], ['Use Kb directly as the cation Ka'])
v('Weak-acid salt expression', 'Select pH and degree-of-hydrolysis scaling for an anion of a weak acid.', '6.11.9', 3, formulas=['pH = (pKw+pKa+log C)/2'], mistakes=['Give the acidic-salt sign to a basic salt'])
level('D4', 'Two-sided and amphiprotic hydrolysis', 'Choose the appropriate equilibrium treatment for both reactive ions or proton states.')
v('Weak acid-weak base salt', 'Predict acidity and dilution response from unequal Ka and Kb values for the parent species.', '6.11.9', 3, formulas=['pH = (pKw+pKa-pKb)/2'], mistakes=['Always assign pH 7 to a weak-weak salt'])
v('Amphiprotic salt', 'Select the leading pH expression for a hydrogen salt of a diprotic acid with well-separated constants.', '6.11.6,6.11.9', 4, formulas=['pH approximately (pKa1+pKa2)/2 under stated dominant-species conditions'], mistakes=['Treat the ion only as an acid or only as a base'])
level('D5', 'Indicator protonation ratios', 'Apply the weak-acid equilibrium to conjugate indicator forms.')
v('Indicator colour-form ratio', 'Relate the ratio of an indicator conjugate base to its acid form to pH and pKIn.', '6.12.1,6.11.3', 3, formulas=['log([In⁻]/[HIn]) = pH-pKIn'], mistakes=['Invert the ratio without reversing the logarithm sign'])

model('E', 'Solubility product and precipitation', 'Owner Model E including common ions and coupled equilibria.')
level('E1', 'Stoichiometry and molar solubility', 'Convert dissolution stoichiometry into concentration powers.')
v('General solubility expression', 'Express Ksp in terms of solubility for a salt with unequal ion coefficients.', '6.13.1', 2, formulas=['Ksp = x^x y^y s^(x+y)'], mistakes=['Confuse stoichiometric coefficients and exponents'])
v('Mass solubility to Ksp', 'Convert mass solubility of a 1:1 salt to molar solubility and obtain Ksp.', '6.13.1', 2, 'numerical', ['s = mass concentration/molar mass', 'Ksp = s²'], ['Square mass rather than molar concentration'])
v('Molar solubility of AB2', 'Find molar solubility from Ksp for a salt producing three ions per formula unit.', '6.13.1', 3, 'numerical', ['Ksp = 4s³'], ['Use sqrt(Ksp)', 'Forget the factor of four'])
level('E2', 'Changing solubility', 'Separate constant Ksp from medium-dependent solubility.')
v('Common-ion solubility', 'Select the leading solubility expression for a salt in a known excess common ion.', '6.13.2', 3, mistakes=['Use a square root despite excess common ion'])
v('Compare unlike salts', 'Compare molar solubilities of salts of different stoichiometry at equal Ksp.', '6.13.1', 3, mistakes=['Equal Ksp means equal solubility'])
v('Dissolving by a side reaction', 'Predict the effect of complex formation or anion protonation on solubility at fixed temperature.', '6.13.2,6.8.1', 3, mistakes=['Complexation changes Ksp', 'Ignore removal of a free ion'])
level('E3', 'Onset and extent of precipitation', 'Compare mixed-solution ion products and threshold concentrations.')
v('Mixing and ionic product', 'Decide whether a precipitate forms after mixing diluted ion solutions.', '6.13.1', 3, mistakes=['Use concentrations before mixing'])
v('Fractional precipitation', 'Identify which of two salts of different stoichiometry precipitates first using threshold ion concentrations.', '6.13.1,6.13.2', 4, mistakes=['Compare Ksp directly without concentration powers'])
v('Residual ion after precipitation', 'Calculate remaining free metal concentration at a specified equilibrium common-ion concentration.', '6.13.2', 3, 'numerical', ['Ksp = [M][X]² for MX2'], ['Confuse salt solubility with free-ion concentration'])
level('E4', 'Coupled saturated solutions and assumptions', 'Use charge balance as well as solubility products.')
v('Two salts sharing an ion', 'Choose the equation for a common free cation with two differently stoichiometric saturated salts, neutral-ligand complexation and charge balance.', '6.13.1,6.13.2', 5, mistakes=['Add independent pure-water solubilities', 'Omit counterion charge', 'Ignore complexed cation'])
v('Solubility versus Ksp statements', 'Select true statements distinguishing temperature dependence, common-ion effects and saturated-solution criteria.', '6.13.1,6.13.2', 3, 'statements', mistakes=['Solubility is independent of medium', 'No precipitation when Qsp exceeds Ksp'])

# Each valid reference is mapped by its actual skill, including repeated extractions.
ak = {
'A1.1':[193], 'A1.2':[100], 'A1.4':[4,6],
'A2.1':[1,51,138,170], 'A2.2':[5,17,65,121], 'A2.3':[7,93,101,115,118,128,134,142,146,149,152,161,166], 'A2.4':[57,60],
'A3.1':[11,12,13,14,15,16,54,55,58,61,63,64,116,124], 'A3.2':[2,52,59,62,130,132], 'A3.3':[8,9], 'A3.4':[10,163],
'A4.1':[56,178], 'A4.2':[3,106], 'A4.3':[104,109],
'B1.1':[112,150,160], 'B1.2':[53,67,92], 'B2.1':[18,197], 'B2.3':[66],
'B3.1':[20,89,110,120], 'B3.2':[68,69,108,186], 'B3.3':[19,192], 'B4.1':[195],
'C1.1':[71,80,145,148,154,172], 'C1.2':[97,98,164,177,183,199], 'C1.3':[185,194],
'C2.1':[26,27,28,29,30,31,32,33,70,72,75,76,77,91,103,127,129,135],
'C2.2':[23,73,155,157,162,184,187], 'C2.3':[74,140,141,159,190,191],
'C3.1':[22,24,136,167,175], 'C3.2':[25,95], 'C3.3':[79], 'C4.1':[171,200], 'C4.3':[125,137,174],
'D1.1':[21,78], 'D1.2':[143], 'D2.1':[35,82,102,139,151,201], 'D2.2':[144,147],
'D2.3':[117,122,123,176], 'D2.4':[34,81,113,158,196], 'D5.1':[181],
'D3.1':[36,37,38,39,50,107,133,173,198], 'D3.2':[43,126], 'D3.3':[41,42,182], 'D4.1':[188], 'D4.2':[40],
'E1.1':[46,88], 'E1.2':[85,90,94], 'E1.3':[47,114,169,180], 'E2.1':[45,86,87,96,131,179],
'E2.2':[99,111,156,165], 'E2.3':[83,202], 'E3.1':[48,49,203], 'E3.2':[84,105,153], 'E3.3':[119],
'E4.1':[168], 'E4.2':[44,189]}
anchor = {
'A1.1':[9], 'A2.2':[1,2,3], 'A2.3':[4], 'A2.4':[5], 'A3.1':[7], 'A4.1':[6], 'A4.3':[8],
'B1.1':[18], 'B1.2':[14], 'B2.2':[11], 'B2.3':[12], 'B3.1':[10,16], 'B3.2':[13], 'B3.3':[17], 'B4.1':[15],
'C1.1':[19], 'C1.2':[24], 'C1.3':[27], 'C2.1':[25], 'C2.2':[22], 'C2.3':[20], 'C3.1':[21], 'C4.4':[23], 'C4.2':[26],
'D2.1':[33], 'D2.2':[28,34], 'D2.4':[35,36], 'D3.1':[29], 'D3.2':[30], 'D3.3':[31], 'D4.1':[32],
'E1.1':[42,45], 'E1.2':[37], 'E1.3':[39], 'E2.1':[38], 'E2.3':[44], 'E3.1':[40], 'E3.2':[41], 'D1.2':[43]}
lookup = {}
for label, mapping in [('aakash',ak),('pyq_curated_anchors',anchor)]:
    for code, nums in mapping.items():
        for n in nums:
            assert f'{label}:{n}' not in lookup
            lookup[f'{label}:{n}'] = code
lookup.update({f'pyq_jee_main_pyq:{i}':c for i,c in enumerate(['A3.2','D3.3','D2.3'],1)})
lookup.update({f'pyq_neet_pyq:{i}':c for i,c in enumerate(['C3.1','E1.3','D2.1','E2.1','A2.2'],1)})
lookup.update({f'pyq_jee_advanced_pyq:{i}':c for i,c in enumerate(['E4.1','C4.1','B3.2'],1)})
reference_map = []
audit = []
for source in json.loads((ROOT/'refs/sources.json').read_text()):
    text = (ROOT/'refs'/source['file']).read_text()
    for match in re.finditer(r'^\[([^\]]+)\](.*?)(?=^\[|\Z)', text, re.M|re.S):
        ref, body = match.groups()
        if ref in lookup:
            code = lookup[ref]
            note = 'Skill placement: ' + variants[code]['name'] + '; use as coverage, not copied content.'
        else:
            assert 'Benchmark' in body, (ref, body)
            code = 'E4.1' if 'advanced analytical' in body else 'A3.1'
            note = 'UNUSABLE PLACEHOLDER: no specified system or solvable data; administrative placement only, not evidence for this variant or difficulty.'
        reference_map.append(dict(ref=ref,variant=code,note=note))
        variants[code]['refs'].append(ref)
        defects = {
            'aakash:91':'Missing mixture table; the options are only letters.',
            'pyq_curated_anchors:9':'Potentially overlapping true thermodynamic options.',
            'pyq_curated_anchors:14':'Carbonate formation is incorrectly described as condensation of CO2.',
            'pyq_curated_anchors:26':'Reported glycine-hydrochloride pH uses a questionable weak-ionization approximation.'}
        audit.append(dict(ref=ref,variant=code,specified=ref in lookup,
                          usable=ref in lookup and ref not in defects,
                          quality_note=defects.get(ref, 'Unverified supplied attribution; check independently before reuse.' if ref in lookup else 'Unsolvable repeated placeholder.')))
assert len(reference_map)==548
assert len(set(r['ref'] for r in reference_map))==548
tree=dict(models=models,reference_map=reference_map,uncovered_subtopics=[])
(ROOT/'pattern_tree.json').write_text(json.dumps(tree,ensure_ascii=False,indent=2)+'\n')
(ROOT/'reference_audit.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
print(len(variants),'variants;', len(lookup),'specified references;',len(reference_map)-len(lookup),'placeholders')
