from pathlib import Path
helper=Path(__file__).with_name('set2_author.py').read_text().split('# A: restoring stress')[0]
exec(compile(helper,str(Path(__file__).with_name('set2_author.py')),'exec'))

numerical('E2.2',
 'Two wires H and J of the same material have diameters 0.30 mm and 0.60 mm. They are stretched by equal forces. What is the elastic energy per unit volume in H divided by that in J?',
 [given('d1','0.30','mm','0.30 mm'),given('d2','0.60','mm','0.60 mm'),unknown('q','','elastic energy per unit volume in H divided by that in J')],
 [step('q','q=(d2/d1)^4','energy-density scaling')],
 [('(d2/d1)^2','This uses inverse area rather than inverse area squared for energy density.'),('1/q','This reverses the requested energy-density ratio.'),('q^2','This squares the fourth-power ratio a second time.')],
 'Use energy density σ²/(2Y), with stress equal to force divided by area.',
 [('Compare the stresses',[r'For equal forces, $\sigma_H/\sigma_J=A_J/A_H=(d_J/d_H)^2$.']),('Compare energy densities',[r'$u_H/u_J=(\sigma_H/\sigma_J)^2=(d_J/d_H)^4$.'])],
 'At fixed force and material, elastic energy density varies inversely as diameter to the fourth power.')

numerical('F2.1',
 'A rectangular beam is supported at its ends and loaded at the centre. Another beam of the same material carries the same central load, but has twice the span, half the breadth and twice the depth. What is the sag of the second beam divided by that of the first?',
 [given('lr','2','','twice the span'),given('br','1/2','','half the breadth'),given('dr','2','','twice the depth'),unknown('q','','sag of the second beam divided by that of the first')],
 [step('q','q=lr^3/(br*dr^3)','beam-bending scaling')],
 [('lr^3/(br*dr^2)','This uses the square of depth instead of its cube.'),('lr/(br*dr^3)','This treats span as a linear rather than cubic factor.'),('lr^3/(br*dr)','This treats depth as a linear rather than cubic factor.')],
 'Apply the span, breadth and depth factors to δ ∝ l³/(bd³).',
 [('Compare the dimensions',[r'The span and depth are both doubled, so their cubic factors cancel.']),('Apply the breadth change',['Halving the breadth doubles the sag.'])],
 'Equal scale changes in span and depth cancel in the beam-sag ratio.',
 json.loads((CH/'drafts/F2-s2.json').read_text())['items'][0]['figure'])

concept('C2.1',
 'For the stress–strain curve shown, which statement is incorrect?',
 ['Hooke’s law is obeyed up to A.','Deformation is completely recoverable up to B.','The tensile stress at fracture E exceeds that at D.','Loading beyond B can leave a permanent set.'],3,
 {1:'OA is the straight proportional region of the curve.',2:'B is the elastic limit in the stated metal curve.',4:'Beyond the elastic limit, unloading can leave residual strain.'},
 'Distinguish the proportional limit, elastic limit, maximum stress and fracture.',
 [('Locate the limits',['A marks the end of proportionality; B marks the end of completely recoverable deformation.']),('Compare maximum and fracture stress',['D is the ultimate-stress point; E is fracture after the stress has fallen.','The tensile stress at fracture E is less than that at D.'])],
 'The greatest strain at fracture need not coincide with the greatest tensile stress.',
 fig('stress_strain',curve='metal',labels=False,regions=False,at=0.45,unload=True))

for level in ['E2','F2','C2']:
 f=CH/'drafts'/f'{level}-s2.json';d=json.loads(f.read_text())
 d['items']=[ITEMS.get(i['variant'],i) for i in d['items']]
 f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
print('Simplified two ratio calculations and replaced the repeated landmark drill.')
