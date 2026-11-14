"""Complete the expanded map's second set; use the unchanged wordless solver."""
from pathlib import Path
# Reuse only the earlier author's helper definitions, never its item-writing body.
helper = Path(__file__).with_name('set2_author.py').read_text().split('# A: restoring stress')[0]
exec(compile(helper, str(Path(__file__).with_name('set2_author.py')), 'exec'))

def C(code,q,options,key,reasons,method,lines,remember,figure=None,title=None):
    concept(code,q,options,key,reasons,method,
            [('Identify the relevant property',lines[:-1]),('Conclude',[lines[-1]])],remember,figure,title)

def N(code,q,qs,eqs,wrongs,method,lines,remember,figure=None,title=None):
    numerical(code,q,qs,[step(*s) for s in eqs],wrongs,method,
              [('Use the physical relation',lines)],remember,figure,title)

C('A4.1',
 'Two wires are cut from the same metal sheet. Which statements are correct?\nI. Different lengths can give different force constants without different Young’s moduli.\nII. Annealing can change their elastic behaviour.\nIII. Equal dimensions guarantee equal moduli even at different temperatures.\nIV. Alloying can change the modulus.',
 ['I and III only','II and IV only','I, II and IV only','I, III and IV only'],3,
 {1:'Geometry affects the force constant, but equal geometry does not remove temperature dependence.',2:'The statement about different force constants is also true.',4:'Annealing can change elastic behaviour, whereas equal dimensions do not guarantee equal moduli.'},
 'Separate the material property from the force constant of a wire.',
 ['The force constant is YA/L; geometry changes it without necessarily changing Y.','Heat treatment, temperature and composition concern the material state.','I, II and IV are correct.'],
 'Modulus depends on the material state; force constant also depends on dimensions.')

C('A4.2',
 'Which statement about alloying a metal is incorrect?',
 ['The resulting modulus depends on the composition.','An increase in hardness always implies an increase in Young’s modulus.','An addition may reduce Young’s modulus.','An addition may increase Young’s modulus.'],2,
 {1:'Composition changes bonding and structure and can affect the modulus.',3:'Some additions reduce the modulus; there is no universal increase.',4:'Some additions increase the modulus; there is no universal decrease.'},
 'Distinguish resistance to permanent deformation from elastic stiffness.',
 ['Hardness and Young’s modulus describe different responses to force.','A harder alloy need not have a larger Young’s modulus.'],
 'Impurity effects on modulus depend on the particular alloy.')

C('A4.3',
 'A heated metal wire develops more strain than a cold wire of the same metal under the same stress. This usual temperature dependence is associated with',
 ['a steeper effective interatomic potential near the mean separation','a smaller mean separation of neighbouring atoms','a shallower effective interatomic potential near the mean separation','a larger restoring force for the same atomic displacement'],3,
 {1:'A steeper potential gives greater stiffness and less strain.',2:'Ordinary thermal expansion increases the mean separation.',4:'A larger restoring force would increase the modulus and reduce the strain.'},
 'Infer the modulus from strain at fixed stress and connect it with bond stiffness.',
 ['Greater strain at the same stress means a smaller Young’s modulus.','Anharmonic atomic vibrations usually give a larger mean separation and reduced effective potential curvature.','The effective interatomic potential is shallower near the mean separation.'],
 'The usual decrease of metallic modulus on heating reflects reduced effective bond stiffness.')

C('C3.3',
 'A piece of putty keeps its new shape after squeezing. In a separate pressure test its volume decreases slightly. Which conclusion is correct?',
 ['Permanent shape change requires zero bulk modulus.','Plasticity and resistance to volume compression can coexist.','A finite bulk modulus rules out plastic deformation.','Any material that retains its shape change is incompressible.'],2,
 {1:'Plastic shape deformation does not imply absence of resistance to compression.',3:'Bulk compression and permanent shape deformation are different responses.',4:'The observed volume decrease itself rules out incompressibility.'},
 'Use each observation to identify a different mechanical response.',
 ['The retained shape shows plastic deformation.','The pressure-induced volume change concerns the bulk modulus.','Plasticity and resistance to volume compression can coexist.'],
 'A material can be plastic in shape while resisting volume compression.')

C('C5.1',
 'Vehicles passing over a bridge produce stresses below the elastic limit. Why is this condition alone insufficient to ensure a long service life?',
 ['The elastic limit becomes zero whenever the load is removed.','Young’s modulus increases with the number of vehicles.','The bridge carries no restoring force between successive vehicles.','Repeated loading can weaken the metal by elastic fatigue.'],4,
 {1:'Unloading does not make the elastic limit zero.',2:'Traffic count alone does not imply an increase in modulus or guarantee life.',3:'Unloading between cycles does not undo accumulated fatigue damage.'},
 'Distinguish survival of a single load from resistance to repeated loading.',
 ['The elastic limit describes the response to a single loading test.','Repeated stress cycles can initiate cracks even below that limit.','Repeated loading can weaken the metal by elastic fatigue.'],
 'A stress below the static elastic limit does not guarantee indefinite cyclic life.')

C('C5.2',
 'After prolonged use, a spring balance is zeroed and tested with a standard weight. It reads too high because its spring has weakened. To restore correct readings, the spacing between successive equal-load marks should be',
 ['increased','decreased','kept unchanged after another zero adjustment','reversed in direction'],1,
 {2:'A weaker spring needs more extension for a given increase in load.',3:'Zero adjustment cannot repair a changed scale factor.',4:'Weakening changes the amount of extension per load, not its direction.'},
 'Compare the extra extension produced by the same increment of load.',
 ['The extension increment is ΔW/k. A reduced spring constant increases it.','The scale divisions for equal load increments must therefore be farther apart.','The spacing should be increased.'],
 'Zero correction and scale calibration correct different errors.')

C('D1.3',
 'A metal block has shearing strain θ under a tangential stress S. Its modulus of rigidity is',
 ['θ/S','Sθ','S/θ','S/θ²'],3,
 {1:'This is the reciprocal of the rigidity modulus.',2:'The modulus is a stress-to-strain ratio, not their product.',4:'Shear modulus uses the strain itself, not its square.'},
 'Pair the tangential stress with its corresponding strain.',
 ['Modulus of rigidity relates tangential stress to shearing strain.','The modulus is S/θ.'],
 'Rigidity modulus is shearing stress divided by shearing strain.')

C('D4.3',
 'A rod is compressed. Let εₗ and εₜ denote its signed longitudinal and transverse strains. Poisson’s ratio is',
 ['εₗ/εₜ','εₜ/εₗ','−εₗ/εₜ','−εₜ/εₗ'],4,
 {1:'This both reverses the defining ratio and omits the minus sign.',2:'The definition includes a minus sign when strains are signed.',3:'The transverse strain belongs in the numerator.'},
 'Use signed strains rather than positive shortening and expansion magnitudes.',
 ['In ordinary compression the longitudinal strain is negative and the transverse strain positive.','Poisson’s ratio is −εₜ/εₗ.'],
 'For signed strains, include the minus sign in the definition.')

C('D4.4',
 'For an isotropic elastic solid with finite positive bulk and shear moduli, which interval contains all allowed values of Poisson’s ratio ν?',
 ['0 < ν < 1/2','−1 < ν < 1/2','−1/2 < ν < 1','−1 < ν < 1'],2,
 {1:'Negative Poisson ratios are also possible.',3:'This includes forbidden values above one-half and excludes allowed negative values.',4:'Positive bulk modulus excludes values at or above one-half.'},
 'Require both Y = 2G(1 + ν) and Y = 3K(1 − 2ν) to be positive.',
 ['Positive shear modulus requires ν > −1; positive bulk modulus requires ν < 1/2.','The complete range is −1 < ν < 1/2.'],
 'Negative Poisson ratio is allowed; the limiting endpoints are excluded here.')

C('D6.1',
 'The modulus of rigidity of an isotropic solid is G and Poisson’s ratio is σ. Its Young’s modulus equals',
 ['G/(2 + 2σ)','2G(1 − 2σ)','2G(1 + σ)','G(1 − σ)'],3,
 {1:'This inverts the factor relating Young and shear moduli.',2:'The factor 1 − 2σ belongs to the bulk-modulus relation.',4:'The shear-modulus relation requires 2(1 + σ).'},
 'Use the elastic-constant identity involving shear rather than bulk modulus.',
 ['For an isotropic solid, Y/G = 2(1 + σ).','Young’s modulus is 2G(1 + σ).'],
 'Young and shear moduli are connected by twice one plus Poisson’s ratio.')

N('D6.2',
 'An isotropic material has Young’s modulus 1.04 × 10¹¹ Pa and modulus of rigidity 4.0 × 10¹⁰ Pa. Its Poisson’s ratio is',
 [given('Y','1.04e11','Pa','1.04 × 10¹¹ Pa'),given('G','4.0e10','Pa','4.0 × 10¹⁰ Pa'),unknown('nu','','Poisson’s ratio')],
 [('nu','Y=2*G*(1+nu)','elastic constants')],
 [('nu/2','This introduces an extra factor of two after subtracting one.'),('2*nu','This subtracts two from Y/G but omits the remaining division by two.'),('1-nu','This uses the wrong sign in the relation between Y and G.')],
 'Rearrange Y = 2G(1 + ν).',[r'$\nu=Y/(2G)-1$.'],
 'Subtract one only after dividing Y by 2G.')

C('D6.3',
 'An isotropic material has Young’s modulus E and Poisson’s ratio μ. Its bulk modulus is',
 ['E/[3(1 − 2μ)]','E/[2(1 + μ)]','E/[3(1 + 2μ)]','3E(1 − 2μ)'],1,
 {2:'This gives the shear modulus.',3:'The sign before 2μ is negative in the bulk-modulus relation.',4:'Solving for bulk modulus requires division by 3(1 − 2μ).'},
 'Isolate bulk modulus in the Young–bulk relation.',
 ['The identity is E = 3K(1 − 2μ).','Thus K = E/[3(1 − 2μ)].'],
 'The bulk-modulus denominator approaches zero as Poisson’s ratio approaches one-half.')

C('D6.4',
 'If K and G are the bulk and rigidity moduli of an isotropic solid, which expression equals 1 − 2ν, where ν is Poisson’s ratio?',
 ['3K/(3K + G)','G/(3K + G)','3G/(3K + G)','(3K − 2G)/(3K + G)'],3,
 {1:'This swaps the roles of bulk and shear moduli in the numerator.',2:'This misses the factor three after simplifying 1 − 2ν.',4:'This expression is 2ν, rather than 1 − 2ν.'},
 'Substitute ν = (3K − 2G)/[2(3K + G)] and simplify.',
 ['Subtracting 2ν from one gives [(3K + G) − (3K − 2G)]/(3K + G).','Hence 1 − 2ν = 3G/(3K + G).'],
 'Keep the common denominator while simplifying the elastic identities.')

C('D6.5',
 'The Young, bulk and rigidity moduli of an isotropic material are Y, K and G. Which relation is correct?',
 ['1/Y = 1/(3K) + 1/G','1/Y = 1/(9K) − 1/(3G)','1/Y = 1/K + 1/(3G)','1/Y = 1/(9K) + 1/(3G)'],4,
 {1:'The reciprocal coefficients should be one-ninth and one-third.',2:'The two positive contributions add rather than subtract.',3:'The bulk term has coefficient one-ninth, not one.'},
 'Eliminate Poisson’s ratio between the Young–bulk and Young–shear relations.',
 ['Elimination gives Y = 9KG/(3K + G).','Taking reciprocals yields 1/Y = 1/(9K) + 1/(3G).'],
 'In the reciprocal form the bulk term carries a factor nine.')

C('D6.6',
 'A stable isotropic solid has a negative Poisson’s ratio. Which comparison between Young’s modulus Y and rigidity modulus G must hold?',
 ['2G < Y < 3G','0 < Y < 2G','Y > 3G','Y < 0'],2,
 {1:'A negative Poisson ratio places Y below 2G.',3:'Y/G cannot exceed three for a stable isotropic solid.',4:'Stability requires positive Young’s modulus.'},
 'Combine −1 < ν < 0 with Y/G = 2(1 + ν).',
 ['For the stated material, 1 + ν lies strictly between zero and one.','Therefore 0 < Y < 2G.'],
 'The usual comparison Y > G need not hold for a negative Poisson ratio.')

C('D7.1',
 'During a compression an ideal gas obeys p²V³ = constant. At pressure p, the bulk modulus for this process is',
 ['2p/3','3p','3p/2','p/2'],3,
 {1:'This uses the reciprocal of the exponent in pVⁿ = constant.',2:'This ignores the power of pressure.',4:'This differentiates p² but omits the volume exponent.'},
 'Differentiate the stated pressure–volume law and use K = −V dp/dV.',
 ['Logarithmic differentiation gives 2 dp/p + 3 dV/V = 0.','Thus K = −V dp/dV = 3p/2.'],
 'First reduce the process law to the effective power of volume.')

C('D7.2',
 'Two identical samples of an ideal gas initially have the same pressure and volume. They undergo the same small fractional compression, one isothermally and the other adiabatically. Which statements are correct?\nI. The adiabatic pressure increase is larger.\nII. The isothermal bulk modulus equals the initial pressure.\nIII. The ratio of pressure increases is Cᵥ/Cₚ, adiabatic to isothermal.\nIV. Heating during adiabatic compression contributes to its greater bulk modulus.',
 ['I and III only','II and III only','I, II and IV only','II, III and IV only'],3,
 {1:'The pressure-increase ratio is Cₚ/Cᵥ, and the isothermal-modulus statement is true.',2:'This includes the reversed heat-capacity ratio and omits the larger adiabatic pressure rise.',4:'The ratio is inverted; the adiabatic pressure increase is larger.'},
 'Compare the pressure increments for a common fractional volume decrease.',
 ['Kₜ = p and Kₛ = γp, with γ = Cₚ/Cᵥ > 1.','For equal fractional compression, Δpₛ/Δpₜ = γ.','I, II and IV are correct.'],
 'The gas heats in adiabatic compression and resists compression more strongly.')

N('D7.3',
 'For nitrogen at room temperature, the isothermal bulk modulus divided by the adiabatic bulk modulus at the same pressure is',
 [dict(id='f',symbol='f',value='5',unit='',role='constant'),unknown('r','','isothermal bulk modulus divided by the adiabatic bulk modulus')],
 [('r','r=f/(f+2)','diatomic heat capacities')],
 [('1/r','This reverses the requested ratio.'),('1','This treats the isothermal and adiabatic processes as identical.'),('3/(3+2)','This uses the monatomic degrees of freedom instead of those of nitrogen.')],
 'Use five active degrees of freedom for nitrogen and take the reciprocal of γ.',
 [r'$K_T/K_S=1/\gamma=f/(f+2)$, with $f=5$ for nitrogen at room temperature.'],
 'For a rigid diatomic gas, the isothermal-to-adiabatic ratio is 5/7.')

N('D7.4',
 'An ideal gas is compressed at constant temperature until its pressure becomes four times the initial pressure. The percentage decrease in volume is',
 [given('r','4','','four times'),unknown('x','','percentage decrease in volume')],
 [('x','x=100*(1-1/r)','Boyle law')],
 [('100/r','This is the percentage of volume remaining, not the percentage lost.'),('100*(r-1)','This incorrectly makes the volume decrease proportional to the pressure increase.'),('100*(r-1)/2','This applies the small-change bulk-modulus formula using the mean pressure for a finite compression.')],
 'Use the finite isothermal relation p₁V₁ = p₂V₂.',
 [r'$V_2/V_1=1/4$; the percentage decrease is $100(1-V_2/V_1)$.'],
 'A finite gas compression requires Boyle’s law rather than a differential approximation.')

C('D8.1',
 'A solid circular wire has diameter d and length l. Another wire of the same material has diameter 2d and length 4l. Compared with the first wire, the couple per unit twist of the second is',
 ['unchanged','twice as large','four times as large','sixteen times as large'],3,
 {1:'Equal d²/l does not mean equal torsional stiffness, which depends on d⁴/l.',2:'This does not account for the fourth power of diameter.',4:'This accounts for the diameter change but ignores the longer wire.'},
 'Use the fourth power of diameter and the inverse first power of length.',
 ['The ratio of couple per unit twist is 2⁴/4.','The second wire requires four times the couple per unit twist.'],
 'Torsional stiffness varies as d⁴/l for a fixed material.')

N('D8.2',
 'Solid wires A and B have lengths in the ratio 2 : 3, radii in the ratio 1 : 2 and rigidity moduli in the ratio 1 : 2. Equal couples twist them through θₐ and θᵦ. The ratio θₐ/θᵦ is',
 [given('La','2','','2 : 3'),given('Lb','3','','2 : 3'),given('ra','1','','1 : 2'),given('rb','2','','1 : 2'),given('Ga','1','','1 : 2'),given('Gb','2','','1 : 2'),unknown('r','','ratio θₐ/θᵦ')],
 [('r','r=(La/Lb)*(Gb/Ga)*(rb/ra)^4','torsional twist')],
 [('1/r','This reverses the requested twist ratio.'),('r/4','This uses radius squared rather than radius to the fourth power.'),('r*Ga/Gb','This ignores the different rigidity moduli.')],
 'For equal couples, compare L/(Gr⁴) for the two wires.',
 [r'$\theta_a/\theta_b=(L_a/L_b)(G_b/G_a)(r_b/r_a)^4$.'],
 'Include length, rigidity modulus and the fourth power of radius.')

N('D8.3',
 'A circular wire of length 0.60 m and diameter 1.2 mm is fixed at one end and twisted through 0.30 rad at the other. The shearing strain at its surface is',
 [given('L','0.60','m','0.60 m'),given('d','1.2','mm','1.2 mm'),given('phi','0.30','rad','0.30 rad'),unknown('s','','shearing strain at its surface')],
 [('s','s=d*phi/(2*L)','surface shear strain')],
 [('2*s','This uses the diameter as the radius.'),('phi','This confuses the end twist with the much smaller surface shear strain.'),('s/2','This halves the diameter twice.')],
 'Divide the surface displacement rφ by the wire length.',
 [r'The surface displacement is $r\varphi$ with $r=d/2$, so the shear strain is $d\varphi/(2L)$.'],
 'End rotation and surface shear strain are different angles.',
 fig('torsion_shaft',r_mm=0.6,L=0.6,phi=0.3))

C('D8.4',
 'A solid rod of radius r is replaced by a hollow rod of outer radius R and inner radius a, with the same mass, length and material. If both have the same limiting shear stress, the ratio of the maximum safe twisting couple of the hollow rod to that of the solid rod is',
 ['r/R','R/r','(R² + a²)/(Rr)','(R² − a²)/(Rr)'],3,
 {1:'Equal mass does not make the torque limit inversely proportional to outer radius alone.',2:'This omits the inner-radius contribution to the polar moment.',4:'This replaces the sum R² + a² by the area difference.'},
 'Use equal cross-sectional areas and compare J divided by outer radius.',
 ['Equal mass and length give r² = R² − a².','The torque limit is proportional to J/R for the hollow rod and J/r for the solid rod.','Their ratio is (R⁴ − a⁴)/(Rr³) = (R² + a²)/(Rr).'],
 'Equal mass fixes area, but torsional strength depends on how that area is distributed.')

# A fixed-ended pair with unequal radii, rather than unequal lengths.
junction_fig=json.loads((CH/'drafts/D8.json').read_text())['items'][-1]['figure']
junction_fig=copy.deepcopy(junction_fig)
p=junction_fig['params']; p['h']=300
for item in p['items']:
 if item.get('type')=='rect':
  if item['x']==50: item.update(w=165,h=20,y=103)
  else: item.update(x=215,w=165,h=40,y=93)
 if item.get('type') in ('line','arrow'):
  for k in ('x','x1','x2'):
   if k in item and 140<item[k]<180: item[k]+=55
 if item.get('type')=='circle': item['x']+=55
 if item.get('type')=='text':
  if 'P:' in item['text']:item.update(x=125,text='P: r = 1.0 mm')
  elif 'Q:' in item['text']:item.update(x=302,text='Q: r = 2.0 mm')
  elif 'Junction:' in item['text']:item.update(x=215,text='M = 0.068 N m')
  elif 'Both rods:' in item['text']:item.update(text='Both rods: L = 0.40 m')
  elif 'Schematic' in item['text']:item.update(text='G = 8.0 × 10¹⁰ Pa',y=258)
N('D8.5',
 'Two coaxial circular rods P and Q, each of length 0.40 m, have radii 1.0 mm and 2.0 mm respectively. Their remote ends are fixed. A couple of 0.068 N m applied at their junction rotates it through x/π rad. If G = 8.0 × 10¹⁰ Pa for both rods, x is',
 [given('L','0.40','m','0.40 m'),given('rp','1.0','mm','1.0 mm'),given('rq','2.0','mm','2.0 mm'),given('M','0.068','N m','0.068 N m'),given('G','8.0e10','Pa','8.0 × 10¹⁰ Pa'),unknown('x','','x is')],
 [('x','M=G*(rp^4+rq^4)*x/(2*L)','junction torque balance')],
 [('2*M*L/(G*rp^4)','This ignores the restoring couple supplied by the thicker rod.'),('2*M*L/(G*rq^4)','This ignores the restoring couple supplied by the thinner rod.'),('x/2','This omits the one-half in the polar second moment of a circular section.')],
 'Add the restoring couples because the two rods have the same junction rotation.',
 [r'$M=\dfrac{\pi G}{2L}(r_P^4+r_Q^4)\theta$ with $\theta=x/\pi$.'],
 'Two rods fixed at their remote ends act together against a junction couple.',junction_fig)

C('E1.3',
 'A circular wire of length L, radius r and rigidity modulus G is fixed at one end. Its other end is turned from φ/2 to φ. The additional elastic energy stored is',
 ['πGr⁴φ²/(16L)','πGr⁴φ²/(8L)','3πGr⁴φ²/(8L)','3πGr⁴φ²/(16L)'],4,
 {1:'This uses only the square of the additional angle, ignoring the initial twist.',2:'This uses the initial couple throughout the additional rotation.',3:'This omits the factor one-half in the energy at each twist.'},
 'Subtract the stored energies at the final and initial twists.',
 ['For an end twist θ, U = πGr⁴θ²/(4L).','The increase is πGr⁴[φ² − (φ/2)²]/(4L).','The additional energy is 3πGr⁴φ²/(16L).'],
 'Work between two twisted states is the difference of their quadratic energies.',
 fig('torsion_shaft',r_mm=1.5,L=0.75,phi=0.4,values=False))

N('E3.3',
 'A copper wire under a tensile stress of 2.2 × 10⁸ Pa snaps. All its elastic energy ultimately heats the wire. Given Y = 1.1 × 10¹¹ Pa, density 8.8 × 10³ kg m⁻³ and specific heat 400 J kg⁻¹ K⁻¹, its final temperature rise is',
 [given('s','2.2e8','Pa','2.2 × 10⁸ Pa'),given('Y','1.1e11','Pa','1.1 × 10¹¹ Pa'),given('rho','8.8e3','kg m^-3','8.8 × 10³ kg m⁻³'),given('c','400','J kg^-1 K^-1','400 J kg⁻¹ K⁻¹'),unknown('t','K','final temperature rise')],
 [('t','rho*c*t=s^2/(2*Y)','elastic energy converted to heat')],
 [('2*t','This uses final stress times strain without the average-force factor.'),('t/2','This divides the elastic energy by two a second time.'),('4*t','This doubles the stress before calculating its squared contribution.')],
 'Express elastic energy density in terms of stress, then equate it to heat gained per unit volume.',
 [r'$u=\sigma^2/(2Y)$ and $\rho c\Delta T=u$.'],
 'Use the final state after internal dissipation, not the transient motion during recoil.')

C('F2.3',
 'Assertion (A): Replacing steel by rubber in a bridge member of the same dimensions would reduce its extension under the same load.\nReason (R): Steel has a larger Young’s modulus than rubber.',
 ['Both A and R are true and R is the correct explanation of A','Both A and R are true but R is not the correct explanation of A','A is true but R is false','A is false but R is true'],4,
 {1:'Rubber has the smaller modulus and would extend more.',2:'The assertion is false even though the reason is true.',3:'The assertion is false and the stated modulus comparison is true.'},
 'Compare extension at the same force, length and cross-sectional area.',
 ['The extension FL/(AY) decreases as Young’s modulus increases.','Steel has the greater modulus, so replacement by rubber increases extension.','A is false but R is true.'],
 'A high Young’s modulus helps a bridge member resist extension.')

for model in TREE['models']:
 for level in model['levels']:
  f=CH/'drafts'/f"{level['code']}-s2.json"
  data=json.loads(f.read_text()) if f.exists() else {'items':[]}
  by={i['variant']:i for i in data['items']}
  by.update({c:i for c,i in ITEMS.items() if c.startswith(level['code']+'.')})
  data['items']=[by[v['code']] for v in level['variants'] if v['code'] in by]
  f.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
(CH/'auto/set2_completion_calculations.json').write_text(json.dumps(EVIDENCE,indent=2)+'\n')
print('Wrote',len(ITEMS),'new questions.')
