"""Author's scientific/coverage review, separate from factory schema checks.

This is not a blind solve. The runner will arrange that independent session.
"""
import collections
import json
import math
import re
import statistics
from pathlib import Path

import sympy as S

ROOT = Path(__file__).resolve().parents[1]
tree = json.loads((ROOT/'pattern_tree.json').read_text())
items = {i['variant']: i for f in (ROOT/'drafts').glob('*.json') for i in json.loads(f.read_text())['items']}
variants = {v['code']:v for m in tree['models'] for l in m['levels'] for v in l['variants']}
assert set(items) == set(variants)
expected_refs = []
for src in json.loads((ROOT/'refs/sources.json').read_text()):
    expected_refs.extend(re.findall(r'^\[([^\]]+)\]', (ROOT/'refs'/src['file']).read_text(), re.M))
actual_refs = [r['ref'] for r in tree['reference_map']]
assert collections.Counter(expected_refs) == collections.Counter(actual_refs)
assert len(actual_refs) == len(set(actual_refs)) == 548
for code, it in items.items():
    assert it['nature'] == variants[code]['nature']
    assert it['difficulty'] == variants[code]['difficulty']
    assert it['figure'] is None
    assert len(it['solution']['steps']) >= 2
    assert set(it['distractors']) == {str(i) for i in range(1,5) if i != it['answer']}

evidence = {}
def record(code, description, values):
    evidence[code] = dict(description=description, values=values, verified=True)

# Equilibrium rates and active masses.
mx,my,MW,V=S.symbols('mx my MW V', positive=True)
assert S.simplify((my/(MW*V))/(mx/(MW*V))-my/mx) == 0
record('A1.4','Isomers share molar mass; first-order rate equality gives the mass ratio', {'ratio':'mY/mX'})

# Ideal partial pressures for a 2:1:1 heterogeneous decomposition.
P=S.symbols('P', positive=True)
assert S.simplify((P/2)**2*(P/4)*(P/4)-P**4/64) == 0
record('A2.4','Stoichiometric gas fractions give the pressure product', {'Kp':'P^4/64'})

alpha=S.symbols('alpha',positive=True)
total=1+alpha
kp=(2*alpha*P/total)**2/((1-alpha)*P/total)
assert S.simplify(kp-4*alpha**2*P/(1-alpha**2)) == 0
record('A3.2','Exact pressure quotient for X2Y4 to 2XY2', {'Kp':'4 alpha^2 P/(1-alpha^2)'})
a,b,x=S.symbols('a b x', positive=True)
assert S.simplify((a-x/2)+(b-x/2)+x-(a+b)) == 0
record('A3.4','Equal gas coefficients conserve total moles for H2 plus Br2 to 2HBr', {'total':'a+b'})

neutral=-math.log10(math.sqrt(1e-12))
assert neutral < 6.4
record('C2.2','Neutral reference is derived from the specified Kw', {'neutral_pH':neutral,'solution_pH':6.4,'classification':'basic'})
c=2e-9; kw=1e-14
h=(c+math.sqrt(c*c+4*kw))/2
pH=-math.log10(h)
assert 6.9 < pH < 7
record('C2.3','Strong-acid charge balance includes water ionization', {'H':h,'pH':pH})
assert math.isclose(math.sqrt(9),3)
assert math.isclose(math.sqrt(1/9),1/3)
record('C3.3','Dilution scales fractional ionization and ion concentration oppositely', {'alpha_factor':3,'H_factor':1/3})

# Exact charge balance for the triprotic acid checks the qualitative abundance key.
c=.10; k1=2e-3; k2=4e-8; k3=6e-13
def species(h):
    den=h**3+k1*h*h+k1*k2*h+k1*k2*k3
    return [c*h**3/den,c*k1*h*h/den,c*k1*k2*h/den,c*k1*k2*k3/den]
lo,hi=1e-12,1
for _ in range(200):
    mid=(lo+hi)/2
    n,mono,di,tri=species(mid)
    charge=mid-(mono+2*di+3*tri+1e-14/mid)
    if charge>0:hi=mid
    else:lo=mid
conc=species((lo+hi)/2)
assert min(range(4),key=lambda i:conc[i]) == 3
record('C4.1','Full triprotic speciation and charge balance identify the minor species',dict(zip(['H3Z','H2Z-','HZ2-','Z3-'],conc)))

h,c,k1,k2,kw=S.symbols('h c k1 k2 kw',positive=True)
den=h*h+k1*h+k1*k2
charge=h+c*h*h/den-c-c*k1*k2/den-kw/h
proton=h-kw/h-c*(k1*h+2*k1*k2)/den
assert S.simplify(charge-proton) == 0
record('C4.2','Eliminating all amino-acid species gives the keyed exact proton balance', {'symbolic_residual':'0'})

# Verify actual buffer-preparation option amounts rather than relying on labels.
weak_acid=.040*.30
added_base=.020*.20
complete_base=.060*.20
assert 0 < added_base < weak_acid
assert math.isclose(weak_acid,complete_base)
record('D2.1','Only partial weak-acid neutralization leaves appreciable conjugate partners', {'acid_remaining_mol':weak_acid-added_base,'salt_formed_mol':added_base,'complete_neutralization_remaining':weak_acid-complete_base})
ratios=[1,1/9,9,1/99]
capacity=[r/(1+r)**2 for r in ratios]
assert max(range(4),key=lambda i:capacity[i]) == 0
record('D2.4','Fixed-total conjugate-pair capacity has a unique maximum at equal components', {'ratios':ratios,'proportional_capacities':capacity})

k=4e-12
sone=math.sqrt(k); stwo=(k/4)**(1/3)
assert stwo > sone
record('E2.2','Unlike dissolution stoichiometries require different solubility relations', {'MX_solubility':sone,'QY2_solubility':stwo})
product=(2e-4/2)**2
assert product < 2e-8
record('E3.1','Mixed-solution concentrations give an unsaturated product', {'Qsp':product,'Ksp':2e-8})
threshold_M=1e-9/.010
threshold_N=math.sqrt(4e-12/.010)
assert threshold_M < threshold_N
record('E3.2','The unlike-stoichiometry precipitation thresholds, not Ksp alone, set the order', {'MX_threshold':threshold_M,'NX2_threshold':threshold_N})
x,k1,k2,beta,lig=S.symbols('x k1 k2 beta lig',positive=True)
charge=x+beta*lig*x-k1/x-2*k2/x**2
polynomial=(1+beta*lig)*x**3-k1*x-2*k2
assert S.simplify(charge*x*x-polynomial) == 0
record('E4.1','Simultaneous salt products, complex formation and charge balance give the cubic', {'symbolic_residual':'0'})

numeric=[i for i in items.values() if i['nature']=='numerical']
assert len(numeric)==11
assert all(i['plan'] for i in numeric)
report=dict(items=len(items),levels=sum(len(m['levels']) for m in tree['models']),references=len(actual_refs),
            numerical_items=len(numeric),numerical_percent=100*len(numeric)/len(items),
            median_stem_words=statistics.median(len(i['question'].split()) for i in items.values()),
            max_unlisted_stem_words=max(len(i['question'].split()) for i in items.values() if i['nature']!='statements'),
            difficulties=dict(collections.Counter(i['difficulty'] for i in items.values())),
            author_key_positions=dict(collections.Counter(i['answer'] for i in items.values())),
            author_scientific_checks=evidence,
            limitation='Author review with visible keys; independent blind solve remains for the runner.')
(ROOT/'scientific_review.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='author_scientific_checks'},ensure_ascii=False,indent=2))
print(len(evidence),'additional scientific checks passed.')
