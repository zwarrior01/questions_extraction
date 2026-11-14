from pathlib import Path
helper=Path(__file__).with_name('set2_author.py').read_text().split('# A: restoring stress')[0]
exec(compile(helper,str(Path(__file__).with_name('set2_author.py')),'exec'))
files={f:json.loads(f.read_text()) for f in (CH/'drafts').glob('*-s2.json')}
items={i['variant']:i for d in files.values() for i in d['items']}

def stem(c,q):
 i=items[c];i['question']=q
 if i.get('plan'):i['plan']['question']=q

i=items['C1.1'];p=i['figure']['params']
p['points']=[[0,0],[0.1,80]]
p['x']={'label':'ε (%)','max':0.12,'ticks':0.02,'scale':0.01}
i['plan']['quantities'][0].update(value='0.10',unit='%')
i['solution']['steps'][0]['lines']=[r'The line passes through strain $0.10\%=10^{-3}$ and stress $80\,\mathrm{MPa}$.']

stem('D6.2','For an isotropic alloy, Young’s modulus and modulus of rigidity are in the ratio 13 : 5. Poisson’s ratio of the alloy is')
i=items['D6.2'];p=i['plan']
p['quantities']=[given('q','13/5','','13 : 5'),unknown('nu','','Poisson’s ratio')]
p['steps']=[step('nu','q=2*(1+nu)','elastic constants')]
i['solution']['plan']='Use the ratio Y/G in Y/G = 2(1 + ν).'
i['solution']['steps'][0]['lines']=[r'$\nu=\tfrac12(Y/G)-1=\tfrac12(13/5)-1$.']
i['explanation'][0]=i['solution']['steps'][0]['lines'][0]

stem('D8.3','A straight line is marked along a wire of length 60 cm and diameter 1.2 mm. One end is clamped and the other turned through 0.30 rad. The small angle made by the surface line with the axis is')
i=items['D8.3'];p=i['plan']
p['quantities'][0].update(value='60',unit='cm',quote='60 cm')
p['quantities'][-1].update(unit='rad',quote='small angle made by the surface line with the axis')
for op in p['options']:op['unit']='rad'
i['options']=[x+' rad' for x in i['options']]
i['explanation'][-1]+=' The angle is in radians.'
i['solution'].update(ask='Find the surface shear angle in radians.')
i['solution']['steps'][-1]['lines'][-1]+=' The angle is in radians.'

stem('D8.4','A solid rod of radius b is replaced by a hollow rod of outer radius R and inner radius a, with the same mass, length and material. Both have the same limiting shear stress. The maximum safe twisting couple of the hollow rod divided by that of the solid rod is')
i=items['D8.4'];i['options']=['b/R','R/b','(R² + a²)/(Rb)','(R² − a²)/(Rb)']
i['explanation']=['Equal mass and length give b² = R² − a².','The maximum safe couple is proportional to the polar second moment divided by the outer radius.','The ratio is (R⁴ − a⁴)/(Rb³) = (R² + a²)/(Rb).']
i['solution']['steps']=[{'title':'Use equal mass','lines':[i['explanation'][0]]},{'title':'Compare the torque limits','lines':i['explanation'][1:]}]
i['distractors']['1']='Equal mass fixes area, but it does not make torque proportional to the reciprocal outer radius.'
i['distractors']['2']='The inner-radius contribution a² is missing from the numerator.'

numerical('A2.2','Two marks on a filament are initially 75 cm apart. After stretching, their separation is 750.9 mm. What is the longitudinal strain?',
 [given('Lf','750.9','mm','750.9 mm'),given('L','75','cm','75 cm'),unknown('e','','the longitudinal strain')],
 [step('e','e=(Lf-L)/L','longitudinal strain')],
 [('e*10','This leaves a factor ten from mixing centimetres and millimetres.'),('e/10','This applies the centimetre-to-millimetre conversion twice.'),('Lf/L','This divides the final length, rather than the extension, by the original length.')],
 'Convert the initial separation to millimetres before finding the extension.',
 [('Find the change',[r'$\Delta L=L_f-L$ after expressing both lengths in the same unit.']),('Use the initial separation',[r'$\epsilon=(L_f-L)/L$.'])],
 'Use the measured increase, with consistent length units.')

numerical('B1.1',items['B1.1']['question'],
 [given('F','11','N','11 N'),given('L','85','cm','85 cm'),given('A','0.25','mm^2','0.25 mm²'),given('Y','1.1e11','Pa','1.1 × 10¹¹ Pa'),unknown('x','mm','its extension')],
 [step('x','x=F*L/(A*Y)','Young modulus')],
 [('x*10','This overstates the centimetre-to-metre conversion by a factor ten.'),('x/10','This understates the centimetre-to-metre conversion by a factor ten.'),('x/L','This omits the length factor and treats strain numerically as extension in metres.')],
 'Use the wire’s original length in the stress–strain relation.',
 [('Relate strain to stress',[r'$\Delta L=FL/(AY)$.']),('Convert the given units',['Convert area from mm² to m² and length from cm to m before substitution.'])],
 'Stress divided by modulus gives strain; multiply by length to obtain extension.')

items.update(ITEMS)
# Restore the stated location of the constant-g cord's upper attachment.
stem('E3.2','A 0.080 kg mass attached to a cord fixed at its upper end falls 0.12 m before the cord becomes taut. The cord has stiffness 160 N m⁻¹. Take g = 10 m s⁻². What is its maximum extension beyond the natural length?')
# Short supporting legs: no unstated buckling calculation is involved.
stem('F1.3',items['F1.3']['question'].replace('four hollow steel legs','four short hollow steel legs'))
for f,d in files.items():
 d['items']=[items[i['variant']] for i in d['items']]
 f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('Fixed graph calibration, repetition, case-colliding formula choices and two unit drills.')
