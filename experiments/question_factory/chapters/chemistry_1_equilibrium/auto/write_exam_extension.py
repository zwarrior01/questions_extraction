"""Append original set-1 items for the new exam variants; no API calls."""
import json
import math
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
tree = json.loads((BASE / 'pattern_tree.json').read_text())
variants = {v['code']: v for m in tree['models'] for l in m['levels'] for v in l['variants']}
new = []

def given(i, value, unit, quote):
    return dict(id=i, symbol=i, role='given', value=str(value), unit=unit, quote=quote)

def constant(i, value, unit=''):
    return dict(id=i, symbol=i, role='constant', value=str(value), unit=unit)

def intermediate(i, unit=''):
    return dict(id=i, symbol=i, role='intermediate', unit=unit)

def find(i, quote, unit=''):
    return dict(id=i, symbol=i, role='find', unit=unit, quote=quote)

def item(code, question, options, answer, reasons, ask, approach, steps, mistake, remember,
         quantities=None, equations=None, values=None, target=None, unit='', mode='as_given'):
    variant = variants[code]
    structured = [dict(title=title, lines=lines) for title, lines in steps]
    plan = None
    if quantities is not None:
        plan = dict(schema='wsp-1', id=code, subject='chemistry', question=question,
                    unit_mode=mode, quantities=quantities,
                    steps=[dict(find=i, equation=eq, law=law) for i, eq, law in equations],
                    figure=None,
                    options=[dict(label=label, value=str(value), unit=unit)
                             for label, value in zip('abcd', values)], answer_for_options=target)
    new.append(dict(variant=code, question=question, options=options, answer=answer,
                    nature=variant['nature'], difficulty=variant['difficulty'], figure=None,
                    explanation=[line for step in structured for line in step['lines']],
                    distractors={str(i): reason for i, reason in zip(
                        [i for i in range(1, 5) if i != answer], reasons)},
                    chunk_ids=variant['chunk_ids'], plan=plan,
                    solution=dict(title=variant['name'], ask=ask, plan=approach, steps=structured,
                                  mistake=mistake, remember=remember)))

# Every numerical result used in prose is evaluated here, then verified by qf's independent plans.
acid_ph = -math.log10(0.0050)
base_c = 0.080 / 40.0
base_ph = 14 + math.log10(base_c)
poh = 14 + math.log10(2.0e-9)
ions = 10**(-11.0) * (25.0e-3) * 6.02e23
ion_coefficient = (Decimal('1e-11') * Decimal('0.0250') * Decimal('6.02e23') /
                   Decimal('1e11')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
dilute_c = 0.030 * 20 / (20 + 280)
dilute_ph = -math.log10(dilute_c)
mix_c = (10**(-2.0) + 10**(-3.0) + 10**(-3.0)) / 3
ratio = 10**(6.0 - 3.0)
moles = {gas: mass / molar for gas, mass, molar in
         [('He', 2.4, 4), ('CH₄', 6.4, 16), ('N₂', 8.4, 28), ('CO₂', 17.6, 44)]}

item('A1.5',
     'A common vessel contains He (2.4 g), CH₄ (6.4 g), N₂ (8.4 g) and CO₂ (17.6 g). Which gas has the greatest active mass? (Respective molar masses: 4, 16, 28, 44 g mol⁻¹)',
     ['CO₂', 'He', 'CH₄', 'N₂'], 2,
     ['Comparing masses alone ignores the different molar masses.',
      'Methane has a greater molar mass than helium, so its larger mass need not mean more moles.',
      'Nitrogen molecules have molar mass 28 g mol⁻¹; comparing masses or using atomic nitrogen gives a wrong ranking.'],
     'Identify the gas with the greatest molar concentration.',
     'Compare moles because the volume is common to all gases.',
     [('Convert masses to moles', [f'Using molar masses 4, 16, 28 and 44 g mol⁻¹, the amounts of He, CH₄, N₂ and CO₂ are {moles["He"]:.2f}, {moles["CH₄"]:.2f}, {moles["N₂"]:.2f} and {moles["CO₂"]:.2f} mol.']),
      ('Compare concentrations', ['In a common volume, concentration is proportional to moles. He has the greatest molar concentration.'])],
     'Ranking gases by their masses instead of their amounts in moles.',
     'For gases in one vessel, compare m/M before comparing active masses.')

item('A2.5',
     'For CO(g) + H₂O(g) ⇌ CO₂(g) + H₂(g), extra water vapour is introduced at constant temperature and volume. The immediate reaction quotient Qc and the equilibrium constant Kc respectively',
     ['Decrease and decrease', 'Increase and remain unchanged', 'Remain unchanged and increase', 'Decrease and remain unchanged'], 4,
     ['A concentration disturbance changes Qc but cannot change Kc at fixed temperature.',
      'Water vapour appears in the denominator, so increasing its concentration decreases Qc.',
      'The quotient changes immediately; the equilibrium constant does not depend on the starting concentrations.'],
     'Determine how Qc and Kc respond immediately to the addition.',
     'Locate the added species in Qc and keep the temperature dependence of Kc separate.',
     [('Inspect the quotient', ['Qc = [CO₂][H₂]/([CO][H₂O]). Adding H₂O increases its denominator, so Qc decreases immediately.']),
      ('Apply the constant-temperature condition', ['Kc has one value for the balanced reaction at this temperature. Qc decreases and Kc remains unchanged.'])],
     'Substituting disturbed concentrations into Qc and calling that value the new Kc.',
     'Concentrations change the reaction quotient; temperature fixes the equilibrium constant.')

item('B1.3',
     'Extra NO₂ is introduced into the equilibrium 2NO(g) + O₂(g) ⇌ 2NO₂(g) at constant temperature and volume. During re-establishment of equilibrium, which change occurs?',
     ['NO is consumed and Kc is unchanged', 'NO is formed and Kc increases', 'NO is formed and Kc is unchanged', 'NO is consumed and Kc decreases'], 3,
     ['Adding product raises Qc above Kc, causing net product decomposition and NO formation.',
      'NO forms, but the unchanged temperature keeps Kc fixed.',
      'Both claims fail: the reverse reaction forms NO and Kc does not change.'],
     'Identify the net reaction after adding NO₂ and whether Kc changes.',
     'Compare the disturbed quotient with Kc and use the direction that restores equilibrium.',
     [('Identify the disturbance', ['Adding NO₂ increases the numerator of Qc = [NO₂]²/([NO]²[O₂]), making Qc greater than Kc.']),
      ('Restore equilibrium', ['The net reverse reaction consumes NO₂ and forms NO and O₂. NO is formed and Kc is unchanged.'])],
     'Assuming that adding a product drives still more product formation.',
     'Adding a product drives a net reverse reaction at fixed temperature.')

item('B1.4',
     'Rhombic and monoclinic sulphur coexist at equilibrium at their transition temperature and fixed pressure. More rhombic sulphur is added while both phases remain. What happens to the equilibrium?',
     ['There is no shift because pure-solid activities are unchanged',
      'It shifts toward monoclinic sulphur because rhombic sulphur is added',
      'It shifts toward rhombic sulphur because its surface area increases',
      'Its equilibrium constant increases because total solid mass increases'], 1,
     ['Adding an existing pure solid does not increase its activity or disturb the equilibrium quotient.',
      'Surface area may affect rates, but does not change the equilibrium activities of the pure solid phases.',
      'The equilibrium constant depends on temperature, not on the total mass of the solids.'],
     'Predict the effect of adding an existing pure solid phase.',
     'Use pure-solid activities while keeping temperature, pressure and phase presence fixed.',
     [('Write the phase equilibrium', ['Rhombic sulphur ⇌ monoclinic sulphur involves two pure solid phases; each has unit activity.']),
      ('Test for a disturbance', ['Adding more of an existing phase changes its amount but not its activity. There is no equilibrium shift.'])],
     'Treating the amount of a pure solid as its adjustable activity.',
     'Changing a pure-solid amount does not disturb equilibrium while all required phases remain.')

item('C1.4',
     'Dilute aqueous HBr and HClO₄ show similar strong-acid behaviour. Which explanation correctly accounts for this leveling effect of water?',
     ['Water prevents either acid from transferring a proton',
      'Their conjugate anions are equally strong proton donors',
      'Their intrinsic acid strengths must be identical in every solvent',
      'Both transfer protons almost completely to water, producing H₃O⁺'], 4,
     ['Strong acids transfer protons readily to water; their ionization is not prevented.',
      'Br⁻ and ClO₄⁻ are conjugate bases; H₃O⁺ is the acid species produced in water.',
      'Leveling is a solvent effect and does not establish identical intrinsic strengths in other solvents.'],
     'Explain the similar strong-acid behaviour in water.',
     'Identify the acid species left after proton transfer to the solvent.',
     [('Transfer protons to the solvent', ['HBr + H₂O → H₃O⁺ + Br⁻ and HClO₄ + H₂O → H₃O⁺ + ClO₄⁻ proceed almost completely in dilute water.']),
      ('Identify the common acid', ['Water converts these strong acids into the common acid species H₃O⁺. Both transfer protons almost completely to water, producing H₃O⁺.'])],
     'Taking similar aqueous behaviour as proof of equal intrinsic strength in every solvent.',
     'The solvent water levels sufficiently strong acids to H₃O⁺.')

cs = constant('cs', '1', 'mol/L')
pkw = constant('pkw', '14')

item('C2.4',
     'At 25°C, the pH of a 0.0050 M aqueous HBr solution is approximately (log 2 = 0.30)',
     ['3.00', '11.7', '2.30', '0.699'], 3,
     ['This rounds the concentration down to 10⁻³ M before taking its logarithm.',
      'This reports pOH instead of the acidic solution’s pH.',
      'This uses the logarithm of the concentration coefficient while dropping the power of ten.'],
     'Find the pH of the HBr solution.', 'Use complete ionization and take the negative logarithm of hydronium molarity.',
     [('Obtain hydronium concentration', ['HBr is a strong monoprotic acid, so [H₃O⁺] ≈ 0.0050 M; water contributes negligibly.']),
      ('Take the logarithm', [f'pH = −log(0.0050) = {acid_ph:.2f}.'])],
     'Calculating pOH and reporting it as pH.', 'For a strong monoprotic acid, hydronium molarity is approximately the acid molarity.',
     [given('c', '0.0050', 'mol/L', '0.0050 M'), cs, find('ph', 'pH')],
     [('ph', 'ph = -log(c/cs)', 'pH definition')], ['3.00', '11.7', '2.30', '0.699'], 'ph')

item('C2.5',
     'An aqueous solution at 25°C has pH zero. Which statement about its acid–base nature follows from this value?',
     ['It is neutral because zero pH means no acidity', 'It is acidic because hydronium activity is much greater than in neutral water',
      'It is basic because the logarithm is zero', 'Its nature cannot be determined without knowing the solute'], 2,
     ['Neutrality at 25°C corresponds to pH 7, not to pH zero.',
      'A zero logarithmic pH corresponds to unit hydronium activity, not to basicity.',
      'The pH at a stated temperature is sufficient to classify the solution relative to neutral water.'],
     'Classify the solution using its pH.', 'Interpret zero on a logarithmic scale and compare with neutrality at 25°C.',
     [('Interpret zero pH', ['pH = −log a(H₃O⁺), so pH zero means hydronium activity is unity, not zero.']),
      ('Compare with neutral water', ['Neutral water at 25°C has pH 7. The much lower pH shows that the solution is acidic.'])],
     'Confusing a zero logarithm with zero hydronium ions.', 'Zero pH is acidic; zero hydronium activity would not have a finite pH.')

item('C2.6',
     'An aqueous NaOH solution contains 0.080 g NaOH per litre at 25°C. Its pH is approximately (molar mass of NaOH = 40.0 g mol⁻¹; log 2 = 0.30)',
     ['2.70', '12.9', '12.3', '11.3'], 4,
     ['This is pOH, obtained before subtracting from pKw.',
      'This treats 0.080 g L⁻¹ as 0.080 mol L⁻¹ and omits division by molar mass.',
      'This places the hydroxide concentration one power of ten too high.'],
     'Find the pH from the mass concentration of NaOH.', 'Convert mass per litre to molarity, then convert pOH to pH.',
     [('Find hydroxide molarity', [f'NaOH dissociates completely, so [OH⁻] = (0.080/40.0) mol L⁻¹ = {base_c:.4f} M.']),
      ('Convert to pH', [f'pH = 14 + log[OH⁻] = {base_ph:.1f}.'])],
     'Using the mass concentration directly inside the logarithm.', 'Convert grams per litre to moles per litre before calculating pH.',
     [given('rho', '0.080', 'g/L', '0.080 g NaOH per litre'), given('mm', '40.0', 'g/mol', '40.0 g mol⁻¹'),
      intermediate('oh', 'mol/L'), cs, pkw, find('ph', 'pH')],
     [('oh', 'oh = rho/mm', 'mass concentration to molarity'),
      ('ph', 'ph = pkw+log(oh/cs)', 'water ionic product and pOH')], ['2.70', '12.9', '12.3', '11.3'], 'ph')

item('C2.7',
     'An aqueous solution at 25°C has hydronium ion concentration 2.0 × 10⁻⁹ M. Its pOH is approximately (log 2 = 0.30)',
     ['8.70', '5.30', '9.30', '4.70'], 2,
     ['This is pH rather than the requested pOH.',
      'This adds log 2 to 9 and also reports the wrong logarithmic quantity.',
      'This reverses the sign of log 2 while calculating pOH.'],
     'Find pOH from the hydronium concentration.', 'Calculate pH and use pH + pOH = 14 at 25°C.',
     [('Convert concentration to pH', [f'pH = −log(2.0 × 10⁻⁹) = {14-poh:.2f}.']),
      ('Use the ionic product of water', [f'pOH = 14 − pH = {poh:.2f}.'])],
     'Stopping at the negative logarithm of hydronium concentration.', 'Hydronium directly gives pH; pOH follows from pKw.',
     [given('h', '2.0e-9', 'mol/L', '2.0 × 10⁻⁹ M'), cs, pkw, find('poh', 'pOH')],
     [('poh', 'poh = pkw+log(h/cs)', 'water ionic product')], ['8.70', '5.30', '9.30', '4.70'], 'poh')

item('C2.8',
     'A 25.0 mL aqueous solution has pH 11.0. Approximately how many hydronium ions does it contain? (Avogadro constant = 6.02 × 10²³ mol⁻¹)',
     ['1.51 × 10¹¹', '1.51 × 10¹⁴', '1.51 × 10¹⁹', '1.51 × 10¹⁰'], 1,
     ['This uses the numerical volume in mL as if it were in litres.',
      'This counts hydroxide ions at 25°C instead of hydronium ions.',
      'This loses a power of ten in the volume or the hydronium concentration.'],
     'Find the number of hydronium ions in the sample.', 'Convert pH to hydronium molarity, then multiply by volume and Avogadro constant.',
     [('Obtain ion amount', ['[H₃O⁺] = 10⁻¹¹ mol L⁻¹ and 25.0 mL = 0.0250 L.']),
      ('Count the ions', [f'N = [H₃O⁺]VNA = {ion_coefficient} × 10¹¹ hydronium ions.'])],
     'Using hydroxide concentration because the solution is basic.', 'Basic solutions still contain hydronium ions; their number follows from pH.',
     [given('vol', '25.0', 'mL', '25.0 mL'), given('ph', '11.0', '', 'pH 11.0'),
      given('na', '6.02e23', 'mol^-1', '6.02 × 10²³ mol⁻¹'), cs,
      intermediate('h', 'mol/L'), find('count', 'how many hydronium ions')],
     [('h', 'h = cs*10^(-ph)', 'pH definition'), ('count', 'count = h*vol*na', 'Avogadro relation')],
     ['1.51e11', '1.51e14', '1.51e19', '1.51e10'], 'count', mode='si')

item('C2.9',
     'At 25°C, 20.0 mL of 0.030 M HNO₃ is added to 280 mL of aqueous KNO₃. The resulting pH is approximately (log 2 = 0.30)',
     ['2.70', '7.00', '1.52', '3.00'], 1,
     ['KNO₃ is a neutral salt and supplies no hydroxide to neutralize HNO₃.',
      'This retains the original acid concentration and ignores dilution by the salt solution.',
      'This drops the coefficient in the final hydronium concentration before taking the logarithm.'],
     'Find the pH after adding acid to the neutral salt solution.', 'Conserve acid moles and divide by the combined solution volume.',
     [('Check for neutralization', ['K⁺ and NO₃⁻ do not appreciably hydrolyse, so the acid is diluted without being neutralized.']),
      ('Calculate the diluted concentration', [f'[H₃O⁺] = 0.030 × 20.0/(20.0 + 280) = {dilute_c:.4f} M.',
                                                f'pH = −log[H₃O⁺] = {dilute_ph:.2f}.'])],
     'Treating a neutral salt solution as a strong-base solution.', 'A nonhydrolysing salt dilutes a strong acid without consuming it.',
     [given('va', '20.0', 'mL', '20.0 mL'), given('ca', '0.030', 'mol/L', '0.030 M HNO₃'),
      given('vs', '280', 'mL', '280 mL'), intermediate('vt', 'mL'), intermediate('h', 'mol/L'), cs, find('ph', 'resulting pH')],
     [('vt', 'vt = va+vs', 'additive solution volumes'), ('h', 'h*vt = ca*va', 'conservation of acid amount'),
      ('ph', 'ph = -log(h/cs)', 'pH definition')], ['2.70', '7.00', '1.52', '3.00'], 'ph')

item('C2.10',
     'Equal volumes of three strong monoprotic acid solutions with pH 2.0, 3.0 and 3.0 are mixed at 25°C. The hydronium concentration of the mixture is approximately',
     ['1.20 × 10⁻² M', '1.00 × 10⁻³ M', '4.00 × 10⁻³ M', '2.15 × 10⁻³ M'], 3,
     ['This adds concentrations but omits division by the threefold total volume.',
      'This ignores the hydronium supplied by the solution of lowest pH.',
      'This averages pH values before converting back to concentration.'],
     'Find the hydronium concentration after mixing.', 'Add hydronium amounts; equal volumes make the final concentration their arithmetic mean.',
     [('Convert each pH', ['The three hydronium concentrations are 10⁻², 10⁻³ and 10⁻³ M.']),
      ('Average concentrations for equal volumes', [f'[H₃O⁺]mix = (10⁻² + 10⁻³ + 10⁻³)/3 = {mix_c*1e3:.2f} × 10⁻³ M.'])],
     'Averaging the pH values rather than the ion concentrations.', 'pH is logarithmic; mix solutions by ion amounts before taking logarithms.',
     [given('pa', '2.0', '', 'pH 2.0'), given('pb', '3.0', '', '3.0 and'), given('pc', '3.0', '', 'and 3.0'),
      cs, find('h', 'hydronium concentration of the mixture', 'mol/L')],
     [('h', 'h = cs*(10^(-pa)+10^(-pb)+10^(-pc))/3', 'equal-volume ion balance')],
     ['1.20e-2', '1.00e-3', '4.00e-3', '2.15e-3'], 'h', unit='mol/L')

item('C2.11',
     'At 25°C, P, Q, R and S are 0.020 M solutions of HClO₄, NaOH, KBr and propanoic acid respectively. Their increasing order of pH is',
     ['P < R < S < Q', 'Q < R < S < P', 'S < P < R < Q', 'P < S < R < Q'], 4,
     ['Propanoic acid is acidic, so its pH lies below that of neutral KBr.',
      'This places the strong base at the lowest pH and the strong acid at the highest pH.',
      'At equal molarity, weak propanoic acid has less hydronium and higher pH than strong HClO₄.'],
     'Rank the four solutions in increasing pH.', 'Compare ionization of the acids, neutrality of the salt and hydroxide from the base.',
     [('Order the acids', ['HClO₄ is a strong monoprotic acid; propanoic acid is weak. Equal molarity gives pH(P) < pH(S).']),
      ('Place salt and base', ['KBr is neutral at 25°C and NaOH is basic. The increasing order is P < S < R < Q.'])],
     'Assuming equally concentrated strong and weak acids have equal pH.', 'At equal concentration, stronger acid ionization gives lower pH.')

item('C2.12',
     'Two aqueous solutions P and Q have pH 3.0 and 6.0 respectively. What is the ratio of hydronium ion concentrations, [H₃O⁺]P/[H₃O⁺]Q?',
     ['2.00', '1.00 × 10³', '1.00 × 10⁻³', '3.00'], 2,
     ['This divides the pH values instead of comparing the corresponding hydronium concentrations.',
      'This reverses the requested concentration ratio; P has the lower pH and greater hydronium concentration.',
      'This reports the pH difference instead of raising ten to that difference.'],
     'Find the hydronium concentration ratio.', 'Convert the pH difference to a power of ten in the correct direction.',
     [('Use the pH definition', ['[H₃O⁺]P/[H₃O⁺]Q = 10^(−pHP)/10^(−pHQ) = 10^(pHQ − pHP).']),
      ('Evaluate the ratio', [f'The pH difference is 6.0 − 3.0, so [H₃O⁺]P/[H₃O⁺]Q = {ratio/1e3:.2f} × 10³.'])],
     'Treating pH as a linear measure of concentration.', 'Lower pH means greater hydronium concentration; each pH unit gives a factor of ten.',
     [given('pp', '3.0', '', 'pH 3.0'), given('pq', '6.0', '', '6.0 respectively'), find('ratio', 'ratio of hydronium ion concentrations')],
     [('ratio', 'ratio = 10^(pq-pp)', 'pH definition')], ['2.00', '1.00e3', '1.00e-3', '3.00'], 'ratio')

item('C2.13',
     'Consider the statements:\nI. Pure water is acidic at a temperature where pKw = 13.\nII. Aqueous sodium propanoate is basic at 25°C.\nIII. Complete neutralization of CH₃COOH by NaOH gives pH 7 at 25°C.\nWhich are correct?',
     ['I and II only', 'II and III only', 'II only', 'I and III only'], 3,
     ['Pure water remains neutral because its hydronium and hydroxide concentrations are equal, even when pKw differs from 14.',
      'Complete neutralization leaves sodium acetate, whose anion hydrolysis makes the solution basic.',
      'Pure water remains neutral, and acetate hydrolysis makes the neutralized acetic-acid solution basic.'],
     'Select the correct statements about pH and hydrolysis.', 'Separate temperature-dependent neutrality from salt hydrolysis after neutralization.',
     [('Assess pure water and propanoate', ['For pure water, pH = pKw/2 but [H₃O⁺] = [OH⁻], so it remains neutral: I is false.',
                                                'Propanoate is the conjugate base of a weak acid and produces OH⁻ by hydrolysis: II is true.']),
      ('Assess the neutralization product', ['The stoichiometric product is sodium acetate; CH₃COO⁻ hydrolyses to produce OH⁻, so the pH exceeds 7: III is false. Only II is correct.'])],
     'Assuming complete neutralization always makes a solution neutral.', 'Neutralization fixes stoichiometry; hydrolysis determines the final acid–base nature.')

item('D2.5',
     'Which pair represents a major buffer in blood, with its first member consuming a small added dose of H⁺?',
     ['H₂CO₃ / HCO₃⁻', 'HCO₃⁻ / H₂CO₃', 'CH₃COO⁻ / CH₃COOH', 'NH₃ / NH₄⁺'], 2,
     ['The blood buffer pair is present, but bicarbonate, not carbonic acid, consumes the added H⁺.',
      'Acetate and acetic acid form a laboratory buffer; they are not the major carbonic acid buffer system of blood.',
      'Ammonia and ammonium can form a buffer, but do not constitute the principal bicarbonate buffer of blood.'],
     'Identify the physiological buffer pair and its proton-consuming member.', 'Choose the carbonic acid–bicarbonate pair with the base first.',
     [('Identify the conjugate pair', ['A major extracellular buffer system involves H₂CO₃ and its conjugate base HCO₃⁻.']),
      ('Consume added acid', ['HCO₃⁻ + H⁺ → H₂CO₃. With the proton-consuming member first, the pair is HCO₃⁻ / H₂CO₃.'])],
     'Recognizing the blood buffer but placing its proton-donating member first.', 'Bicarbonate consumes added H⁺; carbonic acid supplies the conjugate acid member.')

assert len(new) == 16
for code in sorted({i['variant'].split('.')[0] for i in new}):
    path = BASE / 'drafts' / f'{code}.json'
    data = json.loads(path.read_text())
    additions = [i for i in new if i['variant'].split('.')[0] == code]
    assert not ({i['variant'] for i in additions} & {i['variant'] for i in data['items']})
    data['items'].extend(additions)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
print('Appended 16 questions; numerical calculations:',
      dict(acid_ph=acid_ph, base_ph=base_ph, poh=poh, hydronium_count=ions,
           diluted_ph=dilute_ph, mixed_hydronium=mix_c, relative_hydronium=ratio))
