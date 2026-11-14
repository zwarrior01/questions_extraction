"""Exam-style editing of set 2 only, preserving variant assignments."""
from pathlib import Path
helper=Path(__file__).with_name('set2_author.py').read_text().split('# A: restoring stress')[0]
exec(compile(helper,str(Path(__file__).with_name('set2_author.py')),'exec'))
from fractions import Fraction
files={f:json.loads(f.read_text()) for f in (CH/'drafts').glob('*-s2.json')}
items={i['variant']:i for d in files.values() for i in d['items']}

def stem(c,q):
 i=items[c]; i['question']=q
 if i.get('plan'):
  p=i['plan'];p['question']=q
  for x in p['quantities']:
   if x.get('quote') and x['quote'] not in q:
    if x['role']=='find':x['quote']=q[q.rfind('. ')+2:] if '. ' in q else q
    else:raise ValueError((c,x['id'],x['quote']))

stem('A1.1','A metal strip of cross-sectional area 0.80 mm² is pulled at its ends by equal and opposite forces of 48 N each. What tensile stress acts inside the strip?')
stem('A3.1','Which statements are correct?\nI. Doubling strain doubles stress for a material obeying Hooke’s law.\nII. Young’s modulus has dimensions [ML⁻¹T⁻²].\nIII. Cutting a rod to half its length halves its Young’s modulus.\nIV. Complete recovery after unloading requires a straight stress–strain graph.')
stem('B1.1','A copper wire of length 85 cm and cross-sectional area 0.25 mm² is stretched by a force of 11 N. If Y = 1.1 × 10¹¹ Pa, what is its extension?')
stem('B2.1','Two wires A and B are made of the same alloy. B has 0.80 times the length and 1.5 times the diameter of A. If the force on B is 3.0 times that on A, what is the extension of B divided by that of A?')
stem('B2.2','Wires U and V are made from equal volumes of the same metal. V is 1.5 times as long as U. For equal extensions, what is the tensile force in V divided by that in U?')
stem('B2.3','Wires M and N stretch equally under equal loads. Their lengths are 60 cm and 100 cm, and diameters 0.80 mm and 1.20 mm, respectively. What is Y_M/Y_N?')
stem('B3.1','A brass wire (length 0.60 m, diameter 0.80 mm) is joined end to end to an aluminium wire (length 1.20 m, diameter 1.00 mm). The top is fixed and a force of 18 N acts at the bottom. Given Y = 9.0 × 10¹⁰ Pa for brass and 7.0 × 10¹⁰ Pa for aluminium, what is their total extension?')
stem('B3.2','Two steel wires are joined vertically end to end. The upper wire has length 1.10 m and area 0.50 mm²; the lower has length 0.70 m and area 0.80 mm². Their top is fixed. A 1.5 kg tray hangs at the junction and a 2.5 kg mass at the bottom. For Y = 2.0 × 10¹¹ Pa and g = 10 m s⁻², what is the total downward displacement of the bottom end?')
stem('B3.3','A rigid horizontal bar is suspended symmetrically by three wires of equal length. The outer wires are aluminium (Y_a = 7.0 × 10¹⁰ Pa), and the middle wire is brass (Y_b = 9.0 × 10¹⁰ Pa). For equal tension in all three wires under a central load, what must d_a/d_b be?')
stem('B4.1','A brass rod fits without stress between rigid supports. Its area is 0.75 cm², Young’s modulus 9.0 × 10¹⁰ Pa and expansion coefficient 1.9 × 10⁻⁵ K⁻¹. What compressive force develops when its temperature rises by 40 K?')
stem('B4.2','Rods R and S fit without stress end to end between fixed walls. R has L = 0.40 m, A = 1.0 cm², Y = 2.0 × 10¹¹ Pa and α = 1.2 × 10⁻⁵ K⁻¹; S has L = 0.80 m, A = 2.0 cm², Y = 7.0 × 10¹⁰ Pa and α = 2.4 × 10⁻⁵ K⁻¹. When both are heated by 25 K, what is the common compressive force?')
stem('B5.1','A 0.12 kg mass on a metal wire moves in a vertical circle with speed 8.0 m s⁻¹ at the lowest point. The wire has natural length 1.25 m, area 0.15 mm² and Young’s modulus 1.1 × 10¹¹ Pa. Take g = 10 m s⁻². What is the wire’s extension at the lowest point?')
stem('C1.2','The stress–strain curves of materials K and M are shown. Which statement about their Young’s moduli and ultimate tensile stresses is correct?')
stem('C2.2','An alloy wire is 65 cm long. Its elastic limit is 1.8 × 10⁸ Pa and Young’s modulus 9.0 × 10¹⁰ Pa. What is the greatest extension without permanent deformation?')
stem('C3.1','Metal X breaks with negligible plastic elongation; metal Z has a large plastic elongation before breaking. Which metal is suitable for drawing into a wire?')
stem('C3.2','A rubber band recovers its original length after stretching, although its stress–strain graph is curved. Which statements are correct?\nI. One constant Young’s modulus describes the whole graph.\nII. The deformation is elastic.\nIII. Nonlinearity rules out an elastomer.\nIV. Elastic recovery does not require Hooke’s law.')
stem('C4.1','The force–extension graphs shown are for four wires A, B, C and D of the same material and length. Which wire has the smallest diameter?')
stem('D1.1','A lead slab 25 cm high, 25 cm wide and 4.0 cm thick is fixed to the floor. A horizontal force of 6.0 kN acts along its top face. For a shear modulus of 5.6 GPa, what is the horizontal displacement of the top?')
stem('D1.2','Which statements are correct?\nI. Rubber is easier to stretch because its Young’s modulus is greater than steel’s.\nII. A liquid cannot sustain shearing stress in equilibrium.\nIII. Stretching a close-coiled spring mainly shears the material of its wire.\nIV. A finite bulk modulus implies a finite static shear modulus.')
stem('D2.1','An aluminium block of volume 1.5 L has bulk modulus 7.0 × 10¹⁰ Pa. The surrounding pressure increases by 28 MPa. What volume is lost by the block?')
stem('D3.2','A solid sphere of bulk modulus 4.0 × 10⁸ Pa is lowered into oil of density 8.0 × 10² kg m⁻³. At what depth below the surface does its volume decrease by 0.12%? Take g = 10 m s⁻².')
stem('D4.1','A wire of diameter 3.0 mm has Poisson’s ratio 0.33. Its longitudinal strain is 6.0 × 10⁻⁴. What decrease in diameter does it undergo?')
stem('D4.2','An aluminium rod of Poisson’s ratio 0.33 undergoes a longitudinal compressive strain of magnitude 9.0 × 10⁻⁴. What is the magnitude of its fractional decrease in volume?')
stem('D5.1','A solid of volume 80 cm³ loses 0.016 cm³ when the surrounding pressure increases by 12 MPa. What is its bulk modulus?')
stem('D5.2','A liquid has bulk modulus 1.8 × 10⁹ Pa. What pressure increment reduces its volume by one part in 1500?')
stem('E1.1','A wire is slowly stretched from its natural length. The force reaches 75 N when the extension is 0.12 cm. What elastic energy is stored in the wire?')
stem('E1.2','A copper wire has length 0.80 m, area 0.18 mm² and Young’s modulus 1.1 × 10¹¹ Pa. What work is required to increase its extension from 0.20 mm to 0.50 mm?')
stem('E2.1','An aluminium wire of Young’s modulus 7.0 × 10¹⁰ Pa has a longitudinal strain of 3.0 × 10⁻⁴. What is its stored elastic energy per unit volume?')
stem('E2.2','Two wires H and J of the same material have diameters 0.40 mm and 0.70 mm. Equal forces stretch them. What is the stored elastic energy per unit volume in H divided by that in J?')
stem('E3.1','A 15 g slider on a smooth horizontal surface is attached to a brass wire fixed at its other end. The wire has length 0.90 m, area 0.12 mm² and Young’s modulus 9.0 × 10¹⁰ Pa. The slider is released with the wire under tension 6.0 N. What speed does it reach when the wire regains its natural length?')
stem('E3.2','A 0.080 kg mass falls 0.12 m before its attached elastic cord becomes taut. The cord has stiffness 160 N m⁻¹. Take g = 10 m s⁻². What is its maximum extension beyond the natural length?')
stem('F1.1','A cable supports a 650 kg gondola. Its material has yield strength 3.2 × 10⁸ Pa. With a factor of safety of 4.0 on yield strength, what is the minimum metal area? Take g = 9.8 m s⁻².')
stem('F1.2','A uniform wire is cut into pieces of lengths L/5 and 4L/5. How do the forces required to break the two pieces compare?')
stem('F1.3','A machine of mass 9.0 × 10³ kg is supported equally by four hollow steel legs, each of outer diameter 8.0 cm and inner diameter 6.0 cm. For Y = 2.0 × 10¹¹ Pa and g = 10 m s⁻², what is the longitudinal compressive strain in a leg?')
stem('F2.1','A rectangular beam is supported at its ends and loaded at the centre. Another beam of the same material carries the same central load, but has 1.2 times the span, 0.80 times the breadth and 1.5 times the depth. What is the revised central sag divided by the original sag?')
stem('F2.2','Which statements about beams and pillars are correct?\nI. An I-section can save material while retaining depth and broad flanges.\nII. Increasing beam depth always improves stability.\nIII. Distributed pillar ends can support more load than rounded ends.\nIV. The bending formula alone determines resistance to buckling.')
stem('F3.1','Rock on a moon has density 3.2 × 10³ kg m⁻³ and critical shearing stress 1.6 × 10⁸ Pa. Taking g = 4.0 m s⁻², what is the approximate maximum height of a mountain made of this rock?')

# Standard NTA matching labels, with two distinct lists.
i=items['A2.1']
i['question']='Match List-I with List-II.\nList-I\n(a) Shortening of a pillar under a load\n(b) Sideways displacement of the top of a block with its base fixed\n(c) Shrinkage of a bead under pressure from all sides\n(d) Narrowing of a wire on stretching\nList-II\n(i) Lateral strain\n(ii) Volume strain\n(iii) Shearing strain\n(iv) Longitudinal strain'
i['options']=['(a)-(iv), (b)-(iii), (c)-(ii), (d)-(i)','(a)-(iv), (b)-(i), (c)-(ii), (d)-(iii)','(a)-(ii), (b)-(iii), (c)-(iv), (d)-(i)','(a)-(i), (b)-(iii), (c)-(ii), (d)-(iv)']
for k in ('explanation',):i[k]=[s.replace('P-4, Q-3, R-2, S-1.','(a)-(iv), (b)-(iii), (c)-(ii), (d)-(i).') for s in i[k]]
for s in i['solution']['steps']:s['lines']=[t.replace('P-4, Q-3, R-2, S-1.','(a)-(iv), (b)-(iii), (c)-(ii), (d)-(i).') for t in s['lines']]

# Require a measured length difference rather than supply the extension.
numerical('A2.2','Two marks on a stretched filament are 75.09 cm apart. Their separation before stretching was 75 cm. What is the longitudinal strain?',
 [given('Lf','75.09','cm','75.09 cm'),given('L','75','cm','75 cm'),unknown('e','','the longitudinal strain')],
 [step('e','e=(Lf-L)/L','longitudinal strain')],
 [('e*100','This uses the change in centimetres with the original length in metres.'),('e/10','This introduces an extra factor ten in converting lengths.'),('Lf/L','This uses the final length instead of the increase in length in the numerator.')],
 'Subtract the initial separation from the final separation, then divide by the initial separation.',
 [('Find the extension',[r'$\Delta L=L_f-L$; both readings are in centimetres.']),('Form the strain',[r'$\epsilon=(L_f-L)/L$.'])],
 'Strain uses the change in length divided by the original length.')
items.update(ITEMS)

# Read numerical values from the graph, without duplicating graph coordinates in the stem.
# The plan quotes refer to the graph, which is where these givens are supplied.
i=items['C1.1'];i['question']='Young’s modulus of the material whose stress–strain graph is shown is'
p=i['plan'];p['question']=i['question']
p['quantities']=[given('e','1.0e-3','','stress–strain graph'),given('s','80','MPa','stress–strain graph'),unknown('Y','Pa','Young’s modulus')]
p['steps']=[step('Y','Y=s/e','slope of stress-strain graph')]
i['explanation']=[r'Young’s modulus is the slope of the stress–strain graph.',r'$Y=(80\times10^6)/(10\times10^{-4})$.','Young’s modulus is 8 × 10¹⁰ Pa.']
i['solution'].update(plan='Read the straight-line slope using the axis scales.',steps=[{'title':'Read the graph','lines':[r'The line passes through strain $10\times10^{-4}$ and stress $80\,\mathrm{MPa}$.']},{'title':'Use the slope','lines':[r'$Y=\sigma/\epsilon=8\times10^{10}\,\mathrm{Pa}$.']}])

# Use exact fractions for ratios; obtain them from solver working values and error expressions.
evidence=json.loads((CH/'auto/set2_calculations.json').read_text())
evidence.update(json.loads((CH/'auto/set2_completion_calculations.json').read_text()))
for c in ['B2.1','B2.2','B2.3','E2.2','F2.1','D7.3','D8.2']:
 i=items[c];p=i['plan']; pp=copy.deepcopy(p); pp.pop('options',None);pp.pop('answer_for_options',None)
 r=check(pp); assert r.ok,(c,r.report())
 env={sp.Symbol(k):q['work_value'] for k,q in r.model['Q'].items()}
 ansid=p['answer_for_options'];exact=[sp.simplify(r.model['Q'][ansid]['work_value'])]
 for expr in evidence[c]['distractor_expressions']:
  exact.append(sp.simplify(sp.sympify(expr.replace('^','**'),locals={k:sp.Symbol(k) for k in r.model['Q']}).subs(env)))
 pos=i['answer']-1;order=[1,2,3];order.insert(pos,0)
 old=i['options'][:]
 for j,k in enumerate(order):
  s=str(exact[k]);i['options'][j]=s;p['options'][j]['value']=s
 replacements=dict(zip(old,i['options']))
 for field in ['explanation']:
  i[field]=[next((s.replace(a,b) for a,b in replacements.items() if s.endswith(a+'.')),s) for s in i[field]]
 for st in i['solution']['steps']:
  st['lines']=[next((s.replace(a,b) for a,b in replacements.items() if s.endswith(a+'.')),s) for s in st['lines']]

# Keep the modulus ratio in an exact radical form.
i=items['B3.3'];i['options']=['1','6/√7','3/√7','9/7']
for op,v in zip(i['plan']['options'],['1','6/sqrt(7)','3/sqrt(7)','9/7']):op['value']=v
for k in ['explanation']:
 i[k]=[s.replace('1.13','3/√7') for s in i[k]]
for st in i['solution']['steps']:st['lines']=[s.replace('1.13','3/√7') for s in st['lines']]

# Express the percentage as a dimensionless coefficient, as in the existing set-1 plan.
stem('D7.4','An ideal gas is compressed at constant temperature until its pressure becomes four times its initial value. Its volume decreases by x%. The value of x is')
items['D7.4']['solution']['ask']='Find x, the percentage decrease in volume.'

# End with the actual answer rather than an approximate representation of an exact ratio.
for c in ['B2.1','B2.2','B2.3','B3.3','E2.2','F2.1','D7.3','D8.2']:
 i=items[c];value=i['options'][i['answer']-1]
 i['solution']['steps'][-1]['lines'][-1]='The required ratio is '+value+'.'
 i['explanation'][-1]='The required ratio is '+value+'.'

for f,d in files.items():
 d['items']=[items[i['variant']] for i in d['items']]
 f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('Edited',len(items),'set-2 questions; set 1 untouched.')
