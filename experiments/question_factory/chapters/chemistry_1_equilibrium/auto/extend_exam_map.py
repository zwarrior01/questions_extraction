"""Add the requested missing exam forms; retain every pre-existing tree node."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
tree = json.loads((BASE / 'pattern_tree.json').read_text())
levels = {l['code']: l for m in tree['models'] for l in m['levels']}
variants = {v['code']: v for l in levels.values() for v in l['variants']}

def add(code, name, form, source, nature, difficulty, formulas, mistakes, refs, extra=None, beyond=False):
    original = variants[source]
    chunks = list(original['chunk_ids'])
    for chunk in extra or []:
        if chunk not in chunks:
            chunks.append(chunk)
    item = dict(code=code, name=name, form=form, nature=nature, difficulty=difficulty,
                role='practice', subtopic_ids=list(original['subtopic_ids']), chunk_ids=chunks,
                formulas=formulas, common_mistakes=mistakes, figure=False, figure_idea=None,
                owner_code=None, refs=refs, extension='exam',
                description=('Exam extension: ' + form +
                             (' Includes material beyond the textbook passages.' if beyond else '')))
    level = levels[code.split('.')[0]]
    assert code not in variants, code
    level['variants'].append(item)
    variants[code] = item
    for entry in tree['reference_map']:
        if entry['ref'] in refs:
            entry['variant'] = code
            entry['note'] = 'Exam extension placement: ' + name + '; reference form only, not copied content.'

add('A1.5', 'Comparing gaseous active masses',
    'Compare molar concentrations (active masses) of gases from their masses and molar masses in a common vessel.',
    'A1.4', 'concept', 2, ['c = m/(MV)'],
    ['Compare masses without dividing by molar mass', 'Use atomic instead of molecular molar mass'], ['aakash:6'])
add('A2.5', 'Concentration independence of K',
    'Determine whether a concentration disturbance changes Kc at fixed temperature, distinguishing the immediate quotient from the constant.',
    'A2.1', 'concept', 2, ['Kc(T) is independent of initial concentrations'],
    ['Treat a changed reaction quotient as a changed K', 'Assume equilibrium concentrations cannot change'], ['aakash:186'],
    extra=['a8b0710e-5d70-55b6-a74a-c0a854d942ac'])
add('B1.3', 'Adding a product',
    'Predict the net reaction and the change in K after adding a gaseous or dissolved product at fixed volume and temperature.',
    'B1.1', 'concept', 2, ['Q > K implies net reverse reaction'],
    ['Addition of product promotes its further formation', 'Composition changes imply that K changes'], ['aakash:160'])
add('B1.4', 'Pure-solid amount disturbances',
    'Recognize an all-solid equilibrium whose quotient is unaffected by adding an existing pure solid; all phases remain present at fixed temperature and pressure.',
    'B1.2', 'concept', 2, ['Activity of a pure solid = 1'],
    ['Treat solid amount as a variable concentration', 'Claim Le Chatelier principle never applies to solid reactions'], ['aakash:67'])
add('C1.4', 'Leveling of strong acids in water',
    'Identify the common acid species produced by strong monoprotic acids in water and explain why water levels their observed strengths.',
    'C1.1', 'concept', 2, ['HA + H2O → H3O+ + A−'],
    ['Equally strong in water means identical intrinsic acid strengths', 'The conjugate anion supplies the acidity'], ['aakash:185'],
    extra=['e0b4888e-6813-58e2-88b9-4ef556b1f2ca'], beyond=True)
add('C2.4', 'Direct strong-acid pH',
    'Calculate pH from the molarity of a fully dissociated monoprotic acid, including the ideal 1 M limiting case.',
    'C2.1', 'numerical', 1, ['[H3O+] = c', 'pH = −log([H3O+]/c°)'],
    ['Use pOH instead of pH', 'Interpret acid concentration as its pH'], ['aakash:32'])
add('C2.5', 'Nature of a zero-pH solution',
    'Classify an aqueous solution of pH zero as acidic, using the logarithmic meaning of zero and the neutral pH at the stated temperature.',
    'C2.2', 'concept', 1, ['pH = −log a(H+)'],
    ['Zero pH means absence of hydrogen ions', 'Confuse zero pH with neutrality'], ['aakash:29'])
add('C2.6', 'Strong-base pH from concentration',
    'Find pH of a strong hydroxide solution from molarity or mass per volume, converting mass concentration to molarity when required.',
    'C2.1', 'numerical', 2, ['c = mass concentration/molar mass', 'pH = pKw + log([OH−]/c°)'],
    ['Use mass concentration as molarity', 'Report pOH as pH'], ['aakash:26', 'aakash:31'])
add('C2.7', 'pOH from hydronium concentration',
    'Convert a given hydronium molarity to pOH using the ionic product of water at the stated temperature.',
    'C2.2', 'numerical', 1, ['pOH = pKw + log([H3O+]/c°)'],
    ['Report pH instead of pOH', 'Reverse the sign of the logarithm'], ['aakash:135'])
add('C2.8', 'Ion count from pH and volume',
    'Calculate the number of hydronium ions in a stated solution volume from a high pH using Avogadro constant.',
    'C2.1', 'numerical', 2, ['[H3O+] = c° 10^(−pH)', 'N = [H3O+] V NA'],
    ['Use hydroxide concentration instead of hydronium', 'Use mL as L in the ion count'], ['aakash:70'])
add('C2.9', 'Strong acid diluted by neutral salt',
    'Calculate pH after adding a strong monoprotic acid to a nonhydrolysing salt solution, with dilution but no neutralization.',
    'C2.1', 'numerical', 2, ['[H3O+] = ca Va/(Va + Vs)'],
    ['A neutral salt neutralizes an acid', 'Divide by acid volume instead of total volume'], ['aakash:27'],
    extra=['3a84ebe1-1446-52a3-9261-5818f979bfc1'])
add('C2.10', 'Mixing strong acids',
    'Find resultant hydronium concentration or pH on mixing two or three strong monoprotic acid solutions specified by pH or molarity; add ion amounts before dividing by total volume.',
    'C2.1', 'numerical', 2, ['[H3O+]mix = Σ(ci Vi)/ΣVi'],
    ['Average pH values', 'Add concentrations without accounting for total volume'],
    ['aakash:75', 'aakash:129', 'pyq_curated_anchors:25'])
add('C2.11', 'Ordering pH across solution types',
    'Rank or select pH among specified strong-acid, weak-acid, neutral-salt and strong-base solutions at equal analytical concentrations.',
    'C2.2', 'concept', 2, ['Greater [H3O+] corresponds to lower pH'],
    ['Equal concentration means equal pH', 'A neutral salt is basic because it contains a metal'], ['pyq_curated_anchors:27'])
add('C2.12', 'Relative acidity from pH difference',
    'Compare hydronium concentrations and hence relative acidity of two solutions with different pH values; do not infer intrinsic acid strength from pH alone.',
    'C2.2', 'numerical', 2, ['[H3O+]P/[H3O+]Q = 10^(pHQ − pHP)'],
    ['Use a ratio of pH values', 'Invert the hydronium concentration ratio'], ['aakash:33'])
add('C2.13', 'pH, hydrolysis and temperature statements',
    'Evaluate statements combining solution pH, salt hydrolysis after neutralization, and temperature-dependent neutrality.',
    'C2.2', 'statements', 3, ['Neutral pH = pKw/2', 'Acetate hydrolysis produces OH−'],
    ['Every neutralization yields pH 7', 'Pure water becomes acidic when its neutral pH falls below 7'], ['aakash:173'],
    extra=['3a84ebe1-1446-52a3-9261-5818f979bfc1', 'a67b7e5b-80db-5eea-87fa-883064b8530a'])
add('D2.5', 'Physiological bicarbonate buffer',
    'Identify the carbonic acid–bicarbonate conjugate pair in blood and its consumption of a small added strong-acid dose.',
    'D2.1', 'concept', 2, ['HCO3− + H+ → H2CO3'],
    ['Confuse carbonate and bicarbonate as the acid partner', 'Choose an unrelated laboratory buffer as the blood bicarbonate system'],
    ['pyq_curated_anchors:36'], beyond=True)

(BASE / 'pattern_tree.json').write_text(json.dumps(tree, ensure_ascii=False, indent=1) + '\n')
audit_path = BASE / 'reference_audit.json'
if audit_path.exists():
    audit = json.loads(audit_path.read_text())
    placement = {entry['ref']: entry['variant'] for entry in tree['reference_map']}
    for entry in audit:
        entry['variant'] = placement[entry['ref']]
    audit_path.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + '\n')
print('Appended 16 exam variants in six existing levels.')
