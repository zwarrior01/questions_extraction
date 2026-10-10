"""Version the numerical worked steps: relation, substitution, result. Offline only."""
import copy, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
FOLDER = ROOT / 'frontend/notes/data/qb/case-pilot/redesign'
bank = copy.deepcopy(json.loads((FOLDER / 'phase1-bank.v2.json').read_text()))
relations = {
    'components': {'Fx': r'F_x=F \cos(\theta)', 'Fy': r'F_y=F \sin(\theta)'},
    'projectile': {'uy': r'u_y=u \sin\theta', 'ux': r'u_x=u \cos\theta',
                   'T': r'T=\dfrac{2u_y}{g}', 'R': r'R=u_x T'},
    'core_obstacle': {'t': r't=\dfrac{d}{u_x}',
                      'y': r'y=u_y t-\dfrac{1}{2}g t^2',
                      'margin': r'\Delta h=y-h'},
}
for family in bank['families']:
    if family['id'] not in relations:
        continue
    previous = family['version']
    family['version'] += 1
    family['provenance'].update(previous_version=previous, worked_formula_revision=True,
        redesign='Phase 1 follow-up: show the symbolic relation before substituted values')
    for variant in family['variants']:
        for step in variant['presentation']['steps']:
            for worked in step['worked']:
                relation = relations[family['id']][worked['target']]
                # Components previously had only a substitution; other lines had a symbol on the left.
                calculation = worked['tex']
                if family['id'] != 'components':
                    calculation = calculation.split('=', 1)[1]
                worked.update(formula=relation, tex=relation + '=' + calculation)
                if family['id'] == 'components':
                    worked['degrees'] = True
(FOLDER / 'phase1-bank.v3.json').write_text(json.dumps(bank, indent=2, ensure_ascii=False) + '\n')
print('New numerical versions: components v4, projectile v4, core_obstacle v4. Old bank unchanged.')
