"""Authoring source. Numerical values are solved by wsp, never by a handwritten key."""
import json,pathlib,sys,math,collections
P=pathlib.Path(__file__).parent
sys.path.insert(0,str(P.parents[2]/'wordless'))
from wsp.cli import check
T=json.loads((P/'pattern_tree.json').read_text())
V={v['code']:v for m in T['models'] for l in m['levels'] for v in l['variants']}
I={};reports={}
ASK={'A1.1': 'Find the radiation’s wavenumber in cm⁻¹.', 'A1.2': 'Choose the correct energy comparison and wave phenomenon.', 'A1.3': 'Find the number of photons emitted per second.', 'A2.1': 'Find the threshold wavelength.', 'A2.2': 'Predict whether increased intensity causes emission below threshold.', 'A2.3': 'Find the threshold frequency.', 'A2.4': 'Express the threshold wavelength using the marked intercept.', 'A3.1': 'Find the work function per mole.', 'A3.2': 'Express the work function in terms of wavelength and magnetic curvature.', 'B1.1': 'Compare the radii of the specified Bohr orbits.', 'B1.2': 'Find the ionisation energy from the second excited state.', 'B1.3': 'Compare the two orbital periods.', 'B1.4': 'Find the angular momentum in the next Bohr orbit.', 'B2.1': 'Identify the transition for the third Paschen line.', 'B2.2': 'Find the emitted wavelength.', 'B2.3': 'Identify a transition with equal emitted photon energy.', 'B2.4': 'Count the distinct lines ending at n = 3.', 'B3.1': 'Express the emitting principal quantum number in terms of λ and R.', 'B3.2': 'Compare the Lyman and Paschen series limits.', 'B3.3': 'Find the kinetic and potential energies in terms of ε.', 'B4.1': 'Identify the quantity constant within a stationary Bohr orbit.', 'B4.2': 'Identify the phenomenon not explained by the original Bohr model.', 'C1.1': 'Find the moving particle’s matter wavelength.', 'C1.2': 'Compare the two particles’ wavelengths.', 'C1.3': 'Compare wavelengths after acceleration through the stated potentials.', 'C2.1': 'Find the momentum from the standing-wave condition.', 'C2.2': 'Compare temperatures for equal wavelengths at rms speeds.', 'D1.1': 'Find the minimum position uncertainty.', 'D1.2': 'Find the position bound from the percentage velocity uncertainty.', 'D1.3': 'Compare the minimum momentum uncertainties.', 'D2.1': 'Find the velocity uncertainty.', 'D2.2': 'Compare position uncertainties at saturation of the uncertainty bound.', 'E1.1': 'Identify a permissible set of four quantum numbers.', 'E1.2': 'Find the maximum same-spin electron capacity of a subshell.', 'E1.3': 'Count the electrons with the specified n and mₗ.', 'E1.4': 'Find the orbital angular momentum of a 5f electron.', 'E2.1': 'Identify the orbital from its nodal plane and axis behaviour.', 'E2.2': 'Identify the orbital from the probability-density plots.', 'E2.3': 'Identify the subshell from its node counts.', 'E2.4': 'Identify the incorrect probability interpretation.', 'E3.1': 'Choose the increasing orbital-energy sequence.', 'E3.2': 'Choose the energy ordering for a one-electron ion.', 'E3.3': 'Explain the relative binding of 3s and 3p electrons.', 'E4.1': 'Identify the rules violated by the displayed arrangement.', 'E4.2': 'Identify which quantum number must differ.', 'E4.3': 'Choose the observed Cr and Cu ground configurations.', 'E4.4': 'Infer the atomic number from the ionic configuration.', 'E5.1': 'Identify the ion with the most unpaired electrons.', 'E5.2': 'Find the capacity under the hypothetical occupancy rule.', 'E5.3': 'Explain the chromium configuration exception.', 'F1.1': 'Compare gas dependence of cathode and canal ray specific charges.', 'F1.2': 'Find the electron mass from charge and specific charge.', 'F1.3': 'Identify the neutral particles in the beryllium experiment.', 'F2.1': 'Classify the relationship between the nuclides.', 'F2.2': 'Identify the ion with the same electron count as krypton.', 'F2.3': 'Infer atomic structure from the scattering observations.', 'F2.4': 'Identify the classical cause of atomic instability.'}
def add(code,q,opts,ans,steps,wrong,approach,remember,fig=None):
 v=V[code];assert len(opts)==4 and len(wrong)==3
 dist={str(j):w for j,w in zip([j for j in range(1,5) if j!=ans],wrong)}
 sol={'title':v['name'],'ask':ASK[code],'plan':approach,'steps':[{'title':title,'lines':lines if isinstance(lines,list) else [lines]} for title,lines in steps],'mistake':v['common_mistakes'][0]+'.','remember':remember}
 I[code]={'variant':code,'question':q,'options':opts,'answer':ans,'nature':v['nature'],'difficulty':v['difficulty'],'figure':fig,'explanation':[line for s in sol['steps'] for line in s['lines']],'distractors':dist,'chunk_ids':v['chunk_ids'],'plan':None,'solution':sol}
def Q(id,val,unit,quote=None,role='given',symbol=None):
 d={'id':id,'symbol':symbol or id,'unit':unit,'role':role}
 if val is not None:d['value']=str(val)
 if quote:d['quote']=quote
 return d
def F(id,unit,quote):return Q(id,None,unit,quote,'find')
def M(id,unit):return Q(id,None,unit,role='intermediate')
SUP=str.maketrans('-0123456789','⁻⁰¹²³⁴⁵⁶⁷⁸⁹')
def fmt(x):
 x=float(f'{x:.3g}')
 if x and (abs(x)<.001 or abs(x)>=1e5):
  e=math.floor(math.log10(abs(x)));return f'{x/10**e:.3g} × 10'+str(e).translate(SUP)
 return f'{x:.{max(0,2-math.floor(math.log10(abs(x)))) if x else 0}f}'
NUM_SUB = {
 'A1.1':'λ = 250 nm = 2.50 × 10⁻⁵ cm; wavenumber = 1/(2.50 × 10⁻⁵ cm).',
 'A1.3':'Rate = (1.99 × 10⁻³)(600 × 10⁻⁹)/[(6.63 × 10⁻³⁴)(3.00 × 10⁸)] s⁻¹.',
 'A2.1':'λ₀ = (1240 eV nm)/(3.10 eV).',
 'A2.3':'Rearranging gives ν₀ = [3(9.0 × 10¹⁴) − 1.5 × 10¹⁵]/(3 − 1) Hz.',
 'A3.1':'Φₘ = [(1.20 × 10⁵)/500 − 48.0] kJ mol⁻¹.',
 'B1.2':'Second excited means n = 3, so I = 13.6 × 6²/3² eV.',
 'B2.2':'λ = 1/{(1.10 × 10⁷) × 3² × [1/3² − 1/6²]} m; convert the result to nm.',
 'B2.4':'N = 8 − 3, since the possible upper levels are 4, 5, 6, 7 and 8.',
 'C1.1':'λ = (6.60 × 10⁻³⁴)/[(50.0 × 10⁻³) × 4.00] m.',
 'D1.1':'Δx = (6.60 × 10⁻³⁴)/[4π × (9.10 × 10⁻³¹) × (2.00 × 10⁵)] m; express the result in nm.',
 'D1.2':'Δv = 20.0 × (0.50/100) m s⁻¹; insert this and m = 25.0 × 10⁻³ kg into h/(4πmΔv).',
 'D2.1':'Δv = (3.34 × 10⁻²⁵)/(1.67 × 10⁻²⁷) m s⁻¹.',
 'E1.3':'The allowed l values are 2, 3 and 4, so the electron count is 2 × (5 − 2).',
 'E4.4':'Z = 18 + 8 + 2; add the positive charge back to the ionic electron count.',
 'E5.2':'Capacity = (one s orbital + three p orbitals) × 3 = (1 + 3) × 3 electrons.',
 'F1.2':'mₑ = (6.40 × 10⁻¹⁹)/[4 × (1.76 × 10¹¹)] kg.'
}
def numeric(code,q,quants,eqns,unit,unittext,derivation,factors,why,ans=2):
 p={'schema':'wsp-1','id':'atom-'+code,'subject':'chemistry','question':q,'unit_mode':'si','quantities':quants,'steps':[{'find':a,'equation':b} for a,b in eqns],'figure':None}
 r=check(p);reports[code]=r.report()
 if not r.ok:raise RuntimeError(code+' '+json.dumps(r.report(),ensure_ascii=False))
 finds=[x for x in quants if x['role']=='find'];assert len(finds)==1
 aid=finds[0]['id'];value=r.report()['answers'][aid]['value']
 vals=[value*f for f in factors];vals.insert(ans-1,value)
 opts=[fmt(v)+(' '+unittext if unittext else '') for v in vals]
 p['answer_for_options']=aid;p['options']=[{'label':lab,'value':f'{val:.3g}','unit':unit} for lab,val in zip('abcd',vals)]
 r2=check(p);assert r2.ok,(code,r2.report());assert r2.model['chosen']=='abcd'[ans-1],(code,r2.report())
 add(code,q,opts,ans,[('Use the relation',derivation),('Substitute the data',NUM_SUB[code]),('Evaluate the result',f'The required value is {opts[ans-1]}.')],why,'Apply the relation shown in the first step, keeping quantities in consistent units.',V[code]['formulas'][0]+'.')
 I[code]['plan']=p;reports[code]=r2.report()
# A — photons and photoelectric effect
numeric('A1.1','Radiation has wavelength 250 nm. Its wavenumber in cm⁻¹ is closest to',
 [Q('lam',250,'nm','250 nm'),F('wn','cm^-1','wavenumber in cm⁻¹')],[('wn','wn = 1/lam')],'cm^-1','cm⁻¹',
 ['Wavenumber is the reciprocal of wavelength, not the reciprocal of frequency.','Express the reciprocal length in cm⁻¹.'],[100,.01,.1],['This is the numerical value in m⁻¹, left unconverted.','This treats 1 nm as 10⁻⁵ cm instead of 10⁻⁷ cm.','This introduces an extra factor of ten in converting nanometres.'],ans=3)
add('A1.2','Which pair correctly identifies radiation with greater photon energy and a phenomenon explained by the wave nature of light?',
 ['Infrared rather than ultraviolet; diffraction','Ultraviolet rather than infrared; diffraction','Ultraviolet rather than infrared; photoelectric threshold','Infrared rather than ultraviolet; photoelectric threshold'],2,
 [('Compare energies','Ultraviolet radiation has a higher frequency than infrared radiation; E = hν therefore gives it greater photon energy.'),('Identify the evidence','Diffraction is explained by wave behaviour. The correct pair is ultraviolet rather than infrared; diffraction.')],
 ['Infrared has lower frequency and hence lower photon energy.','The photoelectric threshold needs the photon energy picture.','Both the energy comparison and the wave evidence have been reversed.'],
 'Compare frequencies using E = hν, then distinguish wave evidence from photon evidence.','Diffraction tests wave behaviour; photoelectric thresholds test quantised energy.')
numeric('A1.3','A monochromatic source emits 1.99 mW at 600 nm. Find the photon emission rate. Take h = 6.63 × 10⁻³⁴ J s and c = 3.00 × 10⁸ m s⁻¹.',
 [Q('power','1.99','mW','1.99 mW'),Q('lam',600,'nm','600 nm'),Q('h','6.63e-34','J s','h = 6.63 × 10⁻³⁴ J s'),Q('c','3.00e8','m s^-1','c = 3.00 × 10⁸ m s⁻¹'),F('rate','s^-1','photon emission rate')],
 [('rate','rate = power*lam/(h*c)')],'s^-1','s⁻¹',['Each photon has energy hc/λ.','Power divided by this energy is Pλ/(hc), the photon emission rate.'],[1000,.001,2],['Mill watts have been treated as watts.','The power conversion has introduced an extra factor of 10⁻³.','The energy of a photon has incorrectly been halved.'],ans=1)
numeric('A2.1','A metal has work function 3.10 eV. Its threshold wavelength is closest to what value? Take hc = 1240 eV nm.',
 [Q('phi','3.10','eV','3.10 eV'),Q('hc',1240,'eV nm','hc = 1240 eV nm'),F('lam0','nm','threshold wavelength')],[('lam0','lam0 = hc/phi')],'nm','nm',
 ['At threshold the photon energy just equals the work function: hc/λ₀ = Φ.','Thus λ₀ = hc/Φ; longer wavelengths cannot eject an electron.'],[.5,2,4],['This corresponds to twice the threshold photon energy.','This uses only half the required work function.','This is a wavelength whose photon energy is one-quarter of the threshold energy.'],ans=4)
add('A2.2','A clean metal is illuminated at a frequency below its threshold frequency. If the intensity is increased fourfold at the same frequency, photoelectric emission will',
 ['begin with larger maximum kinetic energy','begin after sufficient illumination time','remain absent','begin with unchanged maximum kinetic energy'],3,
 [('Examine one photon','A photon below threshold supplies less energy than the metal work function.'),('Change the intensity','Increasing intensity increases photon number, not energy per photon. Photoelectric emission remains absent.')],
 ['Intensity does not raise the energy of each photon.','The standard photoelectric effect does not accumulate many subthreshold photons in one electron.','Unchanged photon energy below threshold still cannot cause emission.'],
 'Compare the energy of an individual photon with the work function.','Below threshold, increased intensity alone does not cause photoelectric emission.')
numeric('A2.3','Light of frequencies 9.0 × 10¹⁴ Hz and 1.5 × 10¹⁵ Hz produces maximum photoelectron energies in the ratio 1:3. Find the metal’s threshold frequency.',
 [Q('nu1','9.0e14','Hz','9.0 × 10¹⁴ Hz'),Q('nu2','1.5e15','Hz','1.5 × 10¹⁵ Hz'),Q('ratio',3,'','1:3'),F('nu0','Hz','threshold frequency')],[('nu0','ratio*(nu1-nu0) = nu2-nu0')],'Hz','Hz',
 ['Einstein’s equation gives K₁ = h(ν₁ − ν₀) and K₂ = h(ν₂ − ν₀).','With K₂/K₁ = 3, solve 3(ν₁ − ν₀) = ν₂ − ν₀.'],[.5,1.5,2],['The frequency difference has been halved without retaining the intercept.','The lower illuminating frequency has been mistaken for the threshold.','This omits the denominator (3 − 1) after rearranging the two energy equations.'],ans=2)
add('A2.4','The graph shows stopping potential Vₛ against incident frequency ν. If the marked horizontal intercept is νₓ, the metal’s threshold wavelength equals',
 ['hνₓ/c','hνₓ','c/νₓ','νₓ/c'],3,
 [('Read the intercept','At the horizontal intercept Vₛ = 0, so Einstein’s equation identifies νₓ as the threshold frequency.'),('Convert frequency to wavelength','Using c = ν₀λ₀ gives the threshold wavelength c/νₓ.')],
 ['This expression does not have dimensions of length.','hνₓ is the work function, an energy, rather than a wavelength.','νₓ/c is the threshold wavenumber, not wavelength.'],
 'Identify the zero-kinetic-energy intercept, then use the wave relation.','The frequency-axis intercept is ν₀, and λ₀ = c/ν₀.',
 {'fig':'graph','params':{'x':{'label':'ν','min':0,'max':8},'y':{'label':'Vₛ','min':0,'max':6},'items':[{'type':'line','id':'metal','from':[3,0],'to':[7,5],'color':'ink'},{'type':'text','id':'intercept','at':[3,-.5],'text':'νₓ'}]},'caption':'Stopping potential versus frequency; axes are schematic.'})
numeric('A3.1','Photons of wavelength 500 nm eject electrons with maximum kinetic energy 48.0 kJ mol⁻¹. Find the molar work function. Take Nₐhc = 1.20 × 10⁵ kJ nm mol⁻¹.',
 [Q('lam',500,'nm','500 nm'),Q('km',48,'kJ mol^-1','48.0 kJ mol⁻¹'),Q('nahc','1.20e5','kJ nm mol^-1','Nₐhc = 1.20 × 10⁵ kJ nm mol⁻¹'),M('em','kJ mol^-1'),F('phi','kJ mol^-1','molar work function')],
 [('em','em = nahc/lam'),('phi','phi = em - km')],'kJ mol^-1','kJ mol⁻¹',
 ['The energy of one mole of incident photons is Nₐhc/λ.','Subtract the molar maximum kinetic energy: Φₘ = Nₐhc/λ − Kₘ.'],[1.5,1.25,.25],['The kinetic energy has been added instead of subtracted.','The entire incident photon energy has been identified as the work function.','Only the electron kinetic energy has been retained.'],ans=3)
add('A3.2','Photons of wavelength λ eject electrons into a perpendicular field B. The largest orbit radius is r. Using p = eBr, the metal’s work function is (electron mass m)',
 ['hc/λ − eB²r²/(2m)','hc/λ − e²B²r²/(2m)','hc/λ − e²B²r²/m','hc/λ + e²B²r²/(2m)'],2,
 [('Infer the kinetic energy','For the fastest electron p = eBr, hence Kmax = p²/(2m) = e²B²r²/(2m).'),('Apply energy conservation','The photon supplies the work function plus kinetic energy, so Φ = hc/λ − e²B²r²/(2m).')],
 ['Squaring the momentum requires e² as well as B²r².','Kinetic energy is p²/(2m), so the factor of two is required.','The electron kinetic energy must be subtracted from the photon energy.'],
 'Infer momentum from curvature, then insert the corresponding kinetic energy into Einstein’s equation.','The largest curvature radius belongs to the fastest emitted electron.')
# B — Bohr states and spectra
add('B1.1','Let rH denote the radius of hydrogen’s second Bohr orbit and rLi that of the fourth orbit of Li²⁺. Which relation is correct?',
 ['rLi = 4rH','rLi = 2rH/3','rLi = 4rH/3','rLi = rH/3'],3,
 [('Use nuclear charge','A hydrogen-like orbit has r = a₀n²/Z. Here Z is 1 for H and 3 for Li²⁺.'),('Form the ratio','rLi/rH = (4²/3)/(2²/1) = 4/3. Thus rLi = 4rH/3.')],
 ['This ignores the lithium nuclear charge.','This treats radius as proportional to n instead of n².','This changes Z but ignores the different orbit numbers.'],
 'Form a ratio of n²/Z so that the Bohr radius cancels.','Use the nuclear charge Z, not the net ionic charge.')
numeric('B1.2','Find the ionisation energy of a C⁵⁺ ion in its second excited state. The ground-state ionisation energy of hydrogen is 13.6 eV; atomic number of C = 6.',
 [Q('z',6,'','atomic number of C = 6'),Q('n',3,'','second excited state'),Q('ih','13.6','eV','13.6 eV'),F('ion','eV','ionisation energy of a C⁵⁺ ion')],[('ion','ion = ih*z^2/n^2')],'eV','eV',
 ['The second excited state is n = 3. For a one-electron ion, removal to n = ∞ needs I = IH Z²/n².','Use the nuclear charge Z = 6, not the ionic charge.'],[9,25/36,9/4],['This uses the ground state rather than the specified excited state.','This substitutes net ionic charge 5 for nuclear charge 6.','This calls the second excited state n = 2.'],ans=2)
add('B1.3','Two hydrogen-like states have parameters (n, Z) and (2n, 2Z). How does the second orbital period compare with the first?',
 ['It is halved','It doubles','It remains unchanged','It becomes four times as large'],2,
 [('Combine the scalings','Bohr radii obey r ∝ n²/Z and speeds obey v ∝ Z/n. Thus T = 2πr/v ∝ n³/Z².'),('Apply both changes','Replacing n by 2n and Z by 2Z multiplies T by 2³/2² = 2. It doubles.')],
 ['This reverses the period ratio.','The speed is unchanged, but the radius is doubled.','This changes the orbit number without including both powers of Z.'],
 'Express the orbital period as circumference divided by speed and combine the scalings.','Bohr orbital periods scale as n³/Z².')
add('B1.4','An electron has angular momentum 5ℏ in a Bohr orbit of He⁺. What is the angular momentum in the next higher allowed orbit?',
 ['√30ℏ','10ℏ','6ℏ','5ℏ/2'],3,
 [('Use the Bohr condition','For a Bohr orbit L = nℏ. The given angular momentum identifies n = 5.'),('Move one state upward','The next allowed orbit is n = 6, so its angular momentum is 6ℏ.')],
 ['√l(l+1)ℏ is the quantum orbital formula, not the Bohr orbit condition.','A change of one orbit does not double angular momentum.','Nuclear charge does not divide nℏ.'],
 'Identify the Bohr orbit number from its angular momentum.','Bohr angular momentum is nℏ for every one-electron species.')
add('B2.1','The third emission line of the Paschen series in hydrogen arises from which transition? Transitions are written as initial n → final n.',
 ['n = 3 → 6','n = 5 → 3','n = 6 → 3','n = 6 → 2'],3,
 [('Fix the lower level','All Paschen emission lines end at n = 3.'),('Count the lines','The first, second and third lines start at n = 4, 5 and 6, respectively. The transition is n = 6 → 3.')],
 ['This is absorption rather than emission.','This is the second Paschen line.','Ending at n = 2 makes a Balmer line.'],
 'First identify the series lower level, then count upward from the next shell.','The kth line has initial n = final n + k.')
numeric('B2.2','A Li²⁺ ion emits light in the transition n = 6 → 3. Find its wavelength. Take R = 1.10 × 10⁷ m⁻¹ and atomic number of Li = 3.',
 [Q('ni',6,'','n = 6 → 3'),Q('nf',3,'','n = 6 → 3'),Q('z',3,'','atomic number of Li = 3'),Q('ryd','1.10e7','m^-1','R = 1.10 × 10⁷ m⁻¹'),F('lam','nm','wavelength')],[('lam','1/lam = ryd*z^2*(1/nf^2-1/ni^2)')],'nm','nm',
 ['Use the Rydberg relation 1/λ = RZ²(1/nf² − 1/ni²).','For Li²⁺ the nuclear charge is 3; use the square of that charge.'],[9,3,.75],['This omits Z² and uses the hydrogen wavelength.','This uses Z instead of Z².','This neglects the inverse-square upper-state term.'],ans=4)
add('B2.3','Which transition in Be³⁺ emits a photon with the same energy as n = 4 → 2 in He⁺? Atomic numbers: He = 2, Be = 4.',
 ['n = 4 → 2','n = 8 → 4','n = 6 → 3','n = 8 → 2'],2,
 [('Write the transition factor','Photon energy is proportional to Z²(1/nf² − 1/ni²).'),('Compare the charge scaling','Doubling Z and doubling both orbit numbers leaves this factor unchanged. The matching transition is n = 8 → 4.')],
 ['The same orbit numbers with doubled Z give four times the energy.','Multiplying n by 3/2 does not compensate for doubling Z.','Both orbit numbers must scale together to keep this energy unchanged.'],
 'Keep the charge-weighted inverse-square energy difference constant.','Equal Z/n ratios for both levels ensure equal transition energy.')
numeric('B2.4','A sample of hydrogen atoms is excited to n = 8. As the atoms undergo all possible radiative cascades, how many distinct lines can end at n = 3?',
 [Q('ni',8,'','n = 8'),Q('nf',3,'','n = 3'),F('count','','how many distinct lines')],[('count','count = ni-nf')],'','',
 ['A line ending at n = 3 can begin at any higher occupied level up to n = 8.','Count the distinct upper levels from n = 4 through n = 8, not every pair of levels.'],[28/5,4/5,7/5],['This counts all possible lines ending anywhere, not only those ending at n = 3.','This omits the transition directly from the initially populated shell.','This counts all Lyman endpoints rather than the specified series.'],ans=1)
add('B3.1','A hydrogen atom emits a photon of wavelength λ in falling from n to n = 2. If R is the Rydberg wavenumber constant, n equals',
 ['(1/4 + 1/(Rλ))⁻¹ᐟ²','(1 − 1/(Rλ))⁻¹ᐟ²','(1/4 − 1/(Rλ))⁻¹ᐟ²','(4 − Rλ)¹ᐟ²'],3,
 [('Use the lower state','The Rydberg equation is 1/λ = R(1/4 − 1/n²).'),('Isolate the upper state','Thus 1/n² = 1/4 − 1/(Rλ), giving n = (1/4 − 1/(Rλ))⁻¹ᐟ².')],
 ['The inverse-square photon term must be subtracted when isolating 1/n².','This treats the lower state as n = 1.','This rearrangement loses the reciprocal dependence and the correct lower-state term.'],
 'Rearrange the inverse-square Rydberg equation before taking the square root.','The expression inside the root must be positive for a finite emitting level.')
add('B3.2','Let λL and λP be the shortest wavelengths of the Lyman and Paschen series of hydrogen, respectively. Which relation is correct?',
 ['λP = 3λL','λP = λL/9','λP = 9λL','λP = λL/3'],3,
 [('Take the series limit','At the shortest wavelength, the upper level tends to infinity, so λlimit = nf²/R.'),('Compare the lower levels','Lyman has nf = 1 and Paschen nf = 3; hence λP/λL = 9. Therefore λP = 9λL.')],
 ['Series-limit wavelength scales as nf², not nf.','This reverses the two series limits.','This both reverses the ratio and uses a linear scaling.'],
 'Use infinite initial n for both series and compare their lower levels.','A series limit is the largest photon energy in that series.')
add('B3.3','For a bound electron in a Bohr orbit, total energy is −ε, with ε > 0 and zero energy at infinity. Its kinetic and potential energies are, respectively,',
 ['−ε and 0','ε and −2ε','2ε and −ε','ε and 2ε'],2,
 [('Use the Coulomb orbit relation','For a circular Coulomb orbit U = −2K, hence E = K + U = −K.'),('Apply the sign convention','E = −ε gives K = ε and U = −2ε. The energies are ε and −2ε.')],
 ['Kinetic energy cannot be negative, and the Coulomb potential is not zero in a bound orbit.','These values give a positive total energy.','A bound attractive Coulomb potential is negative.'],
 'Combine the Coulomb circular-orbit relation with total energy K + U.','Negative total energy signals binding, not negative kinetic energy.')
add('B4.1','In Bohr’s description, an electron in a stationary orbit continues to revolve around the nucleus. Which quantity remains constant until a transition occurs?',
 ['Its velocity vector','Its total energy','Its position vector','Its distance travelled since entering the orbit'],2,
 [('Interpret stationary','Stationary refers to the state energy being time independent, not to an electron at rest.'),('Distinguish vectors','Position and velocity directions change during revolution. The total energy remains constant.')],
 ['The direction of the velocity vector changes throughout a circular orbit.','The electron changes position as it revolves.','Distance travelled increases continuously with time.'],
 'Separate a stationary energy state from stationary position.','A Bohr stationary orbit does not radiate continuously.')
add('B4.2','Which phenomenon is NOT explained by Bohr’s original model, even for atomic hydrogen?',
 ['The existence of a minimum ionisation energy','The Balmer series frequencies','Spectral-line splitting in a magnetic field','The negative energy of a bound state'],3,
 [('Identify the model’s success','The original Bohr theory explains quantised bound-state energies and the main spectral series of one-electron species.'),('Identify its limit','It cannot explain field-induced splitting, including the magnetic Zeeman effect. Spectral-line splitting in a magnetic field is not explained.')],
 ['The energy difference between the ground state and infinity gives the ionisation energy.','Bohr’s transition rule gives the main Balmer frequencies.','Bohr energies are negative relative to the free electron at infinity.'],
 'Compare Bohr’s quantitative successes with the observed fine and field-split spectrum.','Zeeman splitting is magnetic; Stark splitting is electric.')
# C — matter waves
numeric('C1.1','A particle of mass 50.0 g moves at 4.00 m s⁻¹. Find its de Broglie wavelength. Take h = 6.60 × 10⁻³⁴ J s.',
 [Q('mass','50.0','g','50.0 g'),Q('speed','4.00','m s^-1','4.00 m s⁻¹'),Q('h','6.60e-34','J s','h = 6.60 × 10⁻³⁴ J s'),F('lam','m','de Broglie wavelength')],[('lam','lam = h/(mass*speed)')],'m','m',
 ['Use the momentum p = mv with mass expressed in kilograms.','The matter wavelength is λ = h/p = h/(mv).'],[.001,1000,4],['This treats the mass in grams as though it were in kilograms.','This applies the gram-to-kilogram conversion twice.','This neglects the speed factor in the momentum.'],ans=4)
add('C1.2','Particles P and Q have masses m and 4m, respectively. Their kinetic energies are 2K and K. Which relation between their de Broglie wavelengths is correct?',
 ['λP = √2λQ','λP = 2λQ','λP = λQ/√2','λP = λQ'],1,
 [('Express momentum','For nonrelativistic particles p = √(2mK), so λ ∝ 1/√(mK).'),('Compare the products','The mass-energy products are 2mK and 4mK. Hence λP/λQ = √2, giving λP = √2λQ.')],
 ['This compares masses but omits the different kinetic energies.','This reverses the wavelength ratio.','The products mK differ, so the momenta and wavelengths differ.'],
 'Compare mass times kinetic energy, then take the inverse square root.','Equal kinetic energies do not imply equal momenta for unequal masses.')
add('C1.3','A proton and an α-particle start from rest and cross potentials V and 2V, respectively. Taking mα = 4mp, which relation between their nonrelativistic de Broglie wavelengths holds?',
 ['λp = 2λα','λp = 4λα','λp = √2λα','λp = λα/4'],2,
 [('Include the charge','K = qV and λ = h/√(2mqV). An α-particle has charge 2e.'),('Compare momentum factors','The α-to-proton ratio of mqV is 4 × 2 × 2 = 16. Thus pα = 4pp and λp = 4λα.')],
 ['This includes the mass ratio but omits the combined charge and potential factors.','This takes a square root before including the mass and potential factors.','This reverses the inverse relationship between momentum and wavelength.'],
 'Include mass, charge and potential before taking the square root.','For particles accelerated from rest, λ ∝ (mqV)⁻¹ᐟ².')
add('C2.1','An electron forms a standing matter wave around a Bohr orbit of radius r. If the orbit contains n complete wavelengths, its linear momentum equals',
 ['nh/r','h/(2πnr)','nh/(2πr)','2πnh/r'],3,
 [('Fit the wave around the orbit','An integer number of wavelengths fits the circumference: nλ = 2πr.'),('Use de Broglie’s relation','With p = h/λ, this becomes p = nh/(2πr).')],
 ['This replaces circumference by radius.','This reverses the dependence on the number of wavelengths.','This places 2π in the numerator instead of the denominator.'],
 'Fit wavelengths around the circumference and use pλ = h.','The standing-wave condition gives pr = nℏ.')
add('C2.2','Gases P and Q contain particles of masses m and 3m. If their wavelengths at rms speeds are equal, their temperatures T₁ and T₂ obey which relation? Use Kᵣₘₛ = 3kT/2.',
 ['T₂ = 3T₁','T₂ = T₁','T₂ = T₁/3','T₂ = T₁/9'],3,
 [('Use thermal momentum','From p²/(2m) = 3kT/2, p = √(3mkT), and λrms = h/√(3mkT).'),('Impose equal wavelengths','Equal wavelengths require equal products mT. Hence mT₁ = 3mT₂, giving T₂ = T₁/3.')],
 ['This would make the heavier particle’s momentum still larger.','At the same temperature different masses have different rms momenta.','The equal-wavelength constraint fixes mT, not m²T.'],
 'Combine the supplied thermal kinetic energy with p²/(2m).','At equal rms matter wavelengths, mT is constant.')
# D — uncertainty
numeric('D1.1','An electron’s velocity uncertainty is 2.00 × 10⁵ m s⁻¹. Find its minimum position uncertainty. Take mₑ = 9.10 × 10⁻³¹ kg and h = 6.60 × 10⁻³⁴ J s.',
 [Q('dv','2.00e5','m s^-1','2.00 × 10⁵ m s⁻¹'),Q('mass','9.10e-31','kg','mₑ = 9.10 × 10⁻³¹ kg'),Q('h','6.60e-34','J s','h = 6.60 × 10⁻³⁴ J s'),F('dx','nm','minimum position uncertainty')],[('dx','dx*mass*dv = h/(4*pi)')],'nm','nm',
 ['Heisenberg’s inequality is Δx mΔv ≥ h/(4π).','The minimum Δx is the equality value h/(4πmΔv).'],[2,4*math.pi,.1],['This uses h/(2π) instead of h/(4π).','This omits the factor 4π in the denominator.','This introduces an incorrect power of ten in the length conversion.'],ans=2)
numeric('D1.2','A 25.0 g ball moves at 20.0 m s⁻¹ with velocity uncertainty 0.50%. Find its minimum position uncertainty. Take h = 6.60 × 10⁻³⁴ J s.',
 [Q('mass','25.0','g','25.0 g'),Q('v','20.0','m s^-1','20.0 m s⁻¹'),Q('acc','.50','%','0.50%'),Q('h','6.60e-34','J s','h = 6.60 × 10⁻³⁴ J s'),M('dv','m s^-1'),F('dx','m','minimum position uncertainty')],
 [('dv','dv = v*acc'),('dx','dx*mass*dv = h/(4*pi)')],'m','m',
 ['The absolute uncertainty is Δv = v × 0.50/100; convert the mass to kilograms.','The lower bound is Δx = h/(4πmΔv).'],[.01,.001,2],['This treats 0.50% as a fraction 0.50.','This treats the gram value as a kilogram value.','This uses h/(2π) in place of h/(4π).'],ans=3)
add('D1.3','An electron and a proton have equal position uncertainties along x. Which statement about their minimum momentum uncertainties along x is correct?',
 ['The proton has the smaller bound because it is heavier','Their lower bounds are equal','The electron’s lower bound is zero','Both lower bounds can vanish for improved instruments'],2,
 [('Apply the correct pair','The uncertainty relation is Δx Δpx ≥ h/(4π). Its momentum bound contains no particle mass.'),('Compare equal resolutions','The same Δx therefore gives equal lower bounds h/(4πΔx) for both particles.')],
 ['Mass enters a velocity bound, not the bound on momentum at fixed position uncertainty.','A finite position uncertainty imposes a nonzero momentum bound.','The bound is intrinsic and cannot be removed by better instruments.'],
 'Use momentum rather than velocity in the position-momentum uncertainty relation.','Equal Δx gives equal minimum Δp, regardless of mass.')
numeric('D2.1','A neutron has momentum uncertainty 3.34 × 10⁻²⁵ kg m s⁻¹. Find its velocity uncertainty. Take neutron mass = 1.67 × 10⁻²⁷ kg.',
 [Q('dp','3.34e-25','kg m s^-1','3.34 × 10⁻²⁵ kg m s⁻¹'),Q('mass','1.67e-27','kg','1.67 × 10⁻²⁷ kg'),F('dv','m s^-1','velocity uncertainty')],[('dv','dp = mass*dv')],'m s^-1','m s⁻¹',
 ['For a fixed nonrelativistic mass, p = mv gives Δp = mΔv.','Divide the momentum uncertainty by the neutron mass.'],[.1,10,2],['This introduces a power-of-ten error in dividing the given quantities.','This subtracts the exponents incorrectly.','This adds an unjustified factor of two to Δp/m.'],ans=1)
add('D2.2','Particles P and Q have masses m and 2m. Both saturate ΔxΔp ≥ ℏ/2, while ΔvQ = 3ΔvP. Which relation holds between their position uncertainties?',
 ['ΔxP = 3ΔxQ','ΔxP = 6ΔxQ','ΔxP = 2ΔxQ/3','ΔxP = ΔxQ/6'],2,
 [('Use the equality bounds','At saturation Δx = ℏ/(2mΔv), with Δp = mΔv for each particle.'),('Compare both changes','The product mass × velocity uncertainty is six times larger for Q. Hence ΔxP = 6ΔxQ.')],
 ['This includes the velocity uncertainty ratio but omits the mass ratio.','This multiplies by mass rather than dividing by it in the position bound.','This reverses the inverse scaling of the lower bound.'],
 'At saturation compare the products mΔv in the denominators.','A larger momentum uncertainty allows a smaller minimum position uncertainty.')
# E — quantum numbers, orbitals and filling rules
add('E1.1','Which set (n, l, mₗ, mₛ) can describe an electron in an atomic orbital?',
 ['(4, 4, 0, +½)','(4, 2, −3, −½)','(4, 3, −2, +½)','(4, 1, 0, 0)'],3,
 [('Apply the spatial restrictions','For n = 4, l may be 0, 1, 2 or 3; ml must lie between −l and +l.'),('Apply the spin restriction','Only ms = +½ or −½ is allowed. The set (4, 3, −2, +½) meets every restriction.')],
 ['l cannot equal n; its largest allowed value is n − 1.','For l = 2, ml cannot be −3.','An electron cannot have spin projection ms = 0.'],
 'Check n, then l, then ml, and finally ms.','Quantum-number constraints must all hold simultaneously.')
add('E1.2','For a subshell with azimuthal quantum number l, what is the maximum number of electrons with spin quantum number mₛ = +½?',
 ['l + 1','4l + 2','2l + 1','2l − 1'],3,
 [('Count the orbitals','The possible ml values from −l to +l give 2l + 1 orbitals.'),('Apply Pauli’s principle','Each orbital can hold only one electron with a specified spin projection. The maximum is 2l + 1.')],
 ['This omits some of the negative ml values.','This is the capacity including both spin projections.','This drops the two extreme ml values.'],
 'Count the allowed orbital orientations, then allow one electron of the specified spin in each.','A fixed spin projection halves the full subshell capacity.')
numeric('E1.3','In a completely filled shell with n = 5, how many electrons have mₗ = +2?',
 [Q('n',5,'','n = 5'),Q('ml',2,'','mₗ = +2'),F('count','','how many electrons')],[('count','count = 2*(n-ml)')],'','',
 ['For ml = +2 the allowed subshells have l = 2, 3 and 4.','Each supplies one orbital with this ml and two opposite-spin electrons.'],[.5,5/3,2],['This counts orbitals but allows only one spin projection.','This counts all five subshells although l = 0 and 1 cannot have ml = +2.','This doubles the two-spin occupancy a second time.'],ans=4)
add('E1.4','An electron occupies a 5f orbital. What is the magnitude of its orbital angular momentum in terms of ℏ?',
 ['√20ℏ','3ℏ','2√3ℏ','5ℏ'],3,
 [('Identify the subshell number','For any f orbital, l = 3, independently of n.'),('Use the orbital formula','L = √[l(l + 1)]ℏ = √12ℏ = 2√3ℏ.')],
 ['This uses l = 4 rather than the f-subshell value 3.','This uses lℏ, omitting the quantum factor √(l + 1).','This uses the Bohr nℏ condition instead of orbital angular momentum.'],
 'Read l from the subshell label, then apply √[l(l+1)]ℏ.','Orbital angular momentum depends on l, not on principal quantum number n.')
add('E2.1','Which orbital has a nodal plane coinciding with the xy-plane but has nonzero probability density along the z-axis away from the nucleus?',
 ['Orbital 2pₓ','Orbital 2pᵧ','Orbital 2p_z','Orbital 3d_z²'],3,
 [('Locate the nodal plane','A p orbital has a nodal plane perpendicular to its lobe axis.'),('Orient the lobes','An xy nodal plane places the two lobes on the z-axis. The orbital is 2pz.')],
 ['The 2px nodal plane is the yz-plane.','The 2py nodal plane is the xz-plane.','The dz² orbital has angular nodal cones and is not zero throughout the xy-plane.'],
 'Use the nodal plane to determine the direction of the p-orbital lobes.','The pz orbital is zero throughout the xy-plane.')
add('E2.2','The plots show the same probability density |ψ|² for a hydrogenic s orbital; the lower plot enlarges the vertical scale. Which orbital is represented?',
 ['The K-shell s orbital','The L-shell s orbital','The M-shell s orbital','The N-shell s orbital'],2,
 [('Count radial nodes','The curve reaches zero once at a finite nonzero radius and then has an outer maximum. There is one radial node.'),('Identify n','For an s orbital l = 0, and radial nodes = n − 1. Therefore n = 2: the L-shell s orbital.')],
 ['The 1s orbital has no radial node.','The 3s orbital has two finite-radius radial nodes.','The 4s orbital has three finite-radius radial nodes.'],
 'Count finite-radius zeros, excluding the asymptotic approach to zero.','An ns orbital has n − 1 radial nodes.',
 {'fig':'panels','params':{'columns':1,'letters':False,'panels':[
  {'tool':'graph','caption':'Full density curve','params':{'x':{'label':'r/a₀','min':0,'max':10,'ticks':2},'y':{'label':'|ψ|²','min':0,'max':.13},'items':[{'id':'density','type':'curve','fn':'(1-x/2)^2*exp(-x)/8','from':0,'to':10,'color':'ink'}]}},
  {'tool':'graph','caption':'Vertical scale × 30; upper part clipped','params':{'x':{'label':'r/a₀','min':0,'max':10,'ticks':2},'y':{'label':'|ψ|²','min':0,'max':.13/30},'items':[{'id':'density','type':'curve','fn':'(1-x/2)^2*exp(-x)/8','from':0,'to':10,'color':'ink'}]}}
 ]},'caption':'Same density curve with two vertical scales; density units are arbitrary.'})
add('E2.3','A hydrogenic orbital has three angular nodes and one radial node. Which subshell does it belong to?',
 ['Subshell 4f','Subshell 5d','Subshell 5f','Subshell 6f'],3,
 [('Infer l','The angular node count equals l, so three angular nodes mean l = 3, an f subshell.'),('Infer n','One radial node gives n − l − 1 = 1. With l = 3, n = 5, so the subshell is 5f.')],
 ['A 4f orbital has no radial nodes.','A d orbital has two angular nodes, not three.','A 6f orbital has two radial nodes.'],
 'Use angular nodes to identify l before applying the radial-node relation.','Total nodes = n − 1; radial and angular nodes add.')
add('E2.4','Which statement about a real atomic wavefunction ψ and its probability interpretation is incorrect?',
 ['ψ may change sign across a node','|ψ|² gives probability per unit volume','A negative ψ implies negative probability density','Probability in a small volume is approximately |ψ|²ΔV'],3,
 [('Separate amplitude and density','A real wavefunction can be positive or negative, whereas its squared magnitude is always nonnegative.'),('Interpret probability','|ψ|² is probability density, and |ψ|²ΔV is the probability in a sufficiently small volume. A negative ψ does not imply negative probability density.')],
 ['The wavefunction sign can change across a node; this statement is valid.','Probability per unit volume is precisely the meaning of probability density.','For a sufficiently small volume element the density is approximately constant, making this relation valid.'],
 'Test each statement using the distinction between a wavefunction and its squared magnitude.','The sign of ψ is not the sign of a probability.')
add('E3.1','According to the (n + l) rule for orbital filling, which sequence is in increasing energy?',
 ['E(4p) < E(5s) < E(4d) < E(5p)','E(5s) < E(4p) < E(4d) < E(5p)','E(4p) < E(4d) < E(5s) < E(5p)','E(4p) < E(5s) < E(5p) < E(4d)'],1,
 [('Compare n + l','The sums are 5 for 4p and 5s, and 6 for 4d and 5p.'),('Break equal-sum ties','At equal n + l, smaller n fills first. The increasing sequence is 4p < 5s < 4d < 5p.')],
 ['For equal n + l, 4p precedes 5s because its n is smaller.','5s has a smaller n + l than 4d.','For equal n + l, 4d precedes 5p.'],
 'Group orbitals by n + l and use n to break ties.','The (n + l) order is an approximate filling guide for multielectron atoms.')
add('E3.2','For an isolated He⁺ ion with no external field, which energy ordering is correct in the nonrelativistic model?',
 ['E(4s) < E(4p) < E(4d) < E(5s)','E(4s) = E(4p) = E(4d) < E(5s)','E(4s) < E(5s) < E(4p) = E(4d)','E(5s) < E(4s) = E(4p) = E(4d)'],2,
 [('Recognise a one-electron ion','He⁺ contains one electron, so its nonrelativistic orbital energy depends only on n.'),('Order the shells','The n = 4 orbitals are degenerate and lie below n = 5. Thus E(4s) = E(4p) = E(4d) < E(5s).')],
 ['The splitting by subshell within n = 4 is a multielectron feature.','All n = 4 orbitals are degenerate in this model.','A larger n corresponds to a higher, less negative bound energy.'],
 'Check electron count before choosing between the n-only rule and multielectron ordering.','A hydrogen-like ion has equal energies for all orbitals of the same n.')
add('E3.3','In a multielectron atom, a 3s electron is generally more tightly bound than a 3p electron. Which explanation is most appropriate?',
 ['The 3s electron has a smaller principal quantum number','The 3s orbital penetrates the inner shells more effectively','The 3p electron has no attraction to the nucleus','The 3s electron has greater intrinsic spin'],2,
 [('Compare penetration','Both orbitals have n = 3, but the s electron has a greater probability of penetrating close to the nucleus.'),('Connect penetration to binding','Greater penetration reduces shielding and increases effective nuclear attraction. The 3s orbital penetrates the inner shells more effectively.')],
 ['Both electrons have the same principal quantum number.','The 3p electron is attracted to the nucleus, although it is generally more shielded.','The intrinsic spin of an electron does not depend on the subshell.'],
 'Compare shielding and nuclear attraction for orbitals of the same shell.','Greater penetration generally makes an orbital lower in energy.')
add('E4.1','The figure shows a proposed 2p arrangement for three electrons. Which filling rules are violated?',
 ['Only Pauli’s exclusion principle','Only Hund’s rule','Pauli’s exclusion principle and Hund’s rule','Only the Aufbau principle'],3,
 [('Inspect the paired orbital','Two parallel-spin electrons occupy one orbital, violating Pauli’s exclusion principle.'),('Inspect the empty orbital','An electron has been paired before all three degenerate orbitals are singly occupied, violating Hund’s rule. Pauli’s exclusion principle and Hund’s rule are violated.')],
 ['An empty 2p orbital also makes the premature pairing violate Hund’s rule.','The parallel-spin pair in one orbital also violates Pauli’s principle.','No lower-versus-higher subshell comparison is supplied; the displayed violations are within the 2p subshell.'],
 'Inspect spin pairing inside each box and single occupation across the degenerate set.','Pauli restricts one orbital; Hund’s rule governs occupation across degenerate orbitals.',
 {'fig':'table','params':{'columns':['2pₓ','2pᵧ','2p_z'],'rows':[['↑↑','↑','']]},'caption':'Proposed filling of the three 2p orbitals; each column represents one orbital.'})
add('E4.2','Two electrons occupy the same 4d orbital. Which quantum number must have different values for these electrons?',
 ['Principal quantum number','Azimuthal quantum number','Magnetic orbital quantum number','Spin quantum number'],4,
 [('Identify the common orbital','Occupying the same orbital fixes identical n, l and ml for both electrons.'),('Apply exclusion','Pauli’s principle forbids identical four-number sets. Their spin projections must be opposite, so the spin quantum number must differ.')],
 ['Both electrons have n = 4 because they share the same 4d orbital.','Both electrons have l = 2 because they share a d orbital.','The same orbital fixes the same ml.'],
 'Fix the three orbital quantum numbers before applying Pauli’s principle.','Same orbital means opposite spins.')
add('E4.3','Which pair gives the observed ground-state configurations of neutral Cr (Z = 24) and Cu (Z = 29), respectively?',
 ['[Ar]3d⁴4s²; [Ar]3d⁹4s²','[Ar]3d⁵4s¹; [Ar]3d¹⁰4s¹','[Ar]3d⁶4s⁰; [Ar]3d¹⁰4s¹','[Ar]3d⁵4s¹; [Ar]3d⁸4s³'],2,
 [('Recognise the near-degenerate subshells','For Cr and Cu the 3d and 4s subshell energies are sufficiently close for the observed exceptions to simple filling order.'),('Use the observed stable arrangements','Cr has a half-filled 3d subshell and Cu a filled 3d subshell. The configurations are [Ar]3d⁵4s¹ and [Ar]3d¹⁰4s¹.')],
 ['This follows the simple filling sequence without the observed Cr and Cu exceptions.','Neutral chromium is not observed to have a 3d⁶4s⁰ ground configuration.','An s orbital cannot hold three electrons.'],
 'Check electron totals and the established half-filled and filled d-subshell exceptions.','The Cr and Cu exceptions minimise the total electronic energy.')
numeric('E4.4','A transition-metal ion X²⁺ has configuration [Ar]3d⁸. What is the atomic number of X? The argon core contains 18 electrons.',
 [Q('core',18,'','18 electrons'),Q('nd',8,'','[Ar]3d⁸'),Q('charge',2,'','X²⁺'),F('z','','atomic number of X')],[('z','z = core+nd+charge')],'','',
 ['Count the electrons in the ion as core electrons plus d electrons.','The neutral atom has two more electrons than X²⁺, so Z = 18 + 8 + 2.'],[26/28,24/28,30/28],['This gives the number of electrons in the ion rather than the neutral atom.','This subtracts the positive ionic charge instead of adding it back.','This adds the two removed electrons twice.'],ans=3)
add('E5.1','Which free ion has the largest number of unpaired electrons in its ground state? Atomic numbers: Ti = 22, Cr = 24, Co = 27, Cu = 29.',
 ['Ti²⁺','Cr²⁺','Co²⁺','Cu²⁺'],2,
 [('Write the ionic occupations','Removing 4s electrons first gives Ti²⁺: 3d², Cr²⁺: 3d⁴, Co²⁺: 3d⁷ and Cu²⁺: 3d⁹.'),('Apply Hund’s rule','The unpaired counts are 2, 4, 3 and 1, respectively. Cr²⁺ has the largest number of unpaired electrons.')],
 ['Ti²⁺ has two unpaired d electrons, fewer than Cr²⁺.','Co²⁺ has three unpaired d electrons because two of its d orbitals are paired.','Cu²⁺ has only one unpaired electron in 3d⁹.'],
 'Determine ionic d configurations before distributing electrons across the five d orbitals.','For free d ions, count unpaired electrons after filling singly and then pairing.')
numeric('E5.2','Suppose each orbital could hold three electrons instead of two, while orbital counts and filling order remained unchanged. What would the second-period capacity become?',
 [Q('occ',3,'','three electrons'),Q('shell',2,'','second-period'),F('count','','second-period capacity')],[('count','count = shell^2*occ')],'','electrons',
 ['The second period fills one 2s and three 2p orbitals: four orbitals altogether.','Multiply that orbital count by the hypothetical occupancy of three electrons per orbital.'],[.5,.75,2],['This treats the two subshells as two orbitals.','This includes only the three p orbitals.','This multiplies the real two-electron capacity by three instead of changing occupancy from two to three.'],ans=3)
add('E5.3','Why is the observed [Ar]3d⁵4s¹ ground configuration of chromium favoured over [Ar]3d⁴4s²?',
 ['The 4s orbital cannot accommodate two electrons','Half-filled 3d occupation gains symmetry and exchange stabilisation','The principal quantum number of every electron decreases','Pairing all d electrons minimises exchange energy'],2,
 [('Compare the d arrangements','The 3d⁵ arrangement singly occupies all five d orbitals with parallel spins.'),('Relate occupation to stability','The half-filled subshell has symmetric occupation and more same-spin exchange pairs than 3d⁴. These effects help lower the total energy: half-filled 3d occupation gains symmetry and exchange stabilisation.')],
 ['The 4s orbital can hold two opposite-spin electrons.','The configuration change does not reduce the principal quantum number of every electron.','The favoured half-filled configuration has parallel unpaired d electrons rather than paired d electrons.'],
 'Compare the symmetry and parallel-spin occupation of the competing d configurations.','Observed exceptions depend on total electronic energy, including exchange stabilisation.')
# F — experimental foundations
add('F1.1','The gas in a discharge tube is changed from hydrogen to neon. Which statement about the ray particles’ charge-to-mass ratios is correct?',
 ['Cathode-ray ratios change; canal-ray ratios remain fixed','Both ratios are independent of the gas','Cathode-ray ratios remain fixed; canal-ray ratios can change','Both ratios must be equal for either gas'],3,
 [('Identify the particles','Cathode rays contain electrons, the same particles irrespective of the gas.'),('Compare positive rays','Canal rays contain positive gaseous ions, whose masses and charges depend on the gas and ionisation. Cathode-ray ratios remain fixed; canal-ray ratios can change.')],
 ['This reverses the experimentally observed gas dependence.','The positive ions in canal rays depend on the gas.','An electron and a gaseous positive ion do not generally have equal specific charges.'],
 'Distinguish universal electrons from gas-dependent positive ions.','Canal rays are not necessarily proton beams.')
numeric('F1.2','An oil drop carries four excess electrons and charge magnitude 6.40 × 10⁻¹⁹ C. Using |e|/mₑ = 1.76 × 10¹¹ C kg⁻¹, find the electron mass.',
 [Q('drop','6.40e-19','C','6.40 × 10⁻¹⁹ C'),Q('ne',4,'','four excess electrons'),Q('specific','1.76e11','C kg^-1','|e|/mₑ = 1.76 × 10¹¹ C kg⁻¹'),M('e','C'),F('mass','kg','electron mass')],
 [('e','e = drop/ne'),('mass','mass = e/specific')],'kg','kg',
 ['The charge magnitude on one electron is one-fourth of the drop’s excess-charge magnitude.','Divide that elementary charge by the measured specific charge: me = |e|/(|e|/me).'],[4,.25,16],['This treats the entire drop charge as one electron’s charge.','This divides by the electron count twice.','This multiplies the drop charge by the electron count instead of dividing.'],ans=2)
add('F1.3','Bombardment of beryllium by α-particles produces radiation that is undeflected by electric fields and consists of particles slightly heavier than protons. These particles are',
 ['electrons','photons','neutrons','helium nuclei'],3,
 [('Use the field response','Absence of electric deflection points to neutral particles rather than electrons or positively charged helium nuclei.'),('Use the mass evidence','A neutral particle slightly heavier than a proton is a neutron. The particles are neutrons.')],
 ['Electrons are charged and much lighter than protons.','Photons have no rest mass, unlike the massive neutral particles described.','Helium nuclei carry positive charge and contain four nucleons.'],
 'Combine charge behaviour with particle mass rather than using neutrality alone.','Chadwick identified neutrons through α bombardment of beryllium.')
add('F2.1','Nuclides ⁴⁰₁₈Ar and ⁴²₂₀Ca are related as',
 ['isotopes','isobars','isotones','the same nuclide in different charge states'],3,
 [('Count neutrons','For each nuclide use N = A − Z. Argon has 40 − 18 neutrons and calcium has 42 − 20.'),('Classify the pair','The neutron counts are equal, but both atomic number and mass number differ. They are isotones.')],
 ['Isotopes must have the same atomic number.','Isobars must have the same mass number.','Ionisation changes electron count, not the nuclear atomic number or mass number.'],
 'Compare A, Z and A − Z separately.','Isotones have equal neutron counts; isotopes have equal proton counts.')
add('F2.2','Which ion is isoelectronic with neutral krypton? Atomic numbers: Kr = 36, Se = 34, Br = 35, Rb = 37, Sr = 38.',
 ['Se⁻','Br⁺','Rb⁺','Sr⁺'],3,
 [('Count the reference electrons','Neutral krypton has 36 electrons.'),('Account for the charge','Se⁻, Br⁺, Rb⁺ and Sr⁺ have 35, 34, 36 and 37 electrons, respectively. Rb⁺ is isoelectronic with krypton.')],
 ['Se⁻ has 34 + 1 = 35 electrons.','Br⁺ has 35 − 1 = 34 electrons.','Sr⁺ has 38 − 1 = 37 electrons.'],
 'Add electrons for anions and subtract them for cations.','Isoelectronic species have equal electron counts.')
add('F2.3','Most α-particles cross a thin gold foil with little deflection, but a very small fraction reverse direction. Which inference accounts for both observations?',
 ['The atom is a uniformly dense positive sphere','The atom is mostly empty with a tiny massive positive nucleus','The electrons contain nearly all the atomic mass','The positive charge is uniformly spread over the atom'],2,
 [('Interpret easy passage','Little deflection for most particles means that most of the atomic volume is empty.'),('Interpret rare reversals','Strong repulsion in a very small region implies concentrated positive charge and mass. The atom is mostly empty with a tiny massive positive nucleus.')],
 ['A uniformly dense sphere cannot account for the large empty volume and concentrated strong scattering.','Atomic mass is concentrated mainly in the nucleus, not the electrons.','Diffuse positive charge cannot produce the rare very large deflections.'],
 'Use the common trajectories to infer atomic volume and the rare reversals to infer the nucleus.','Rutherford scattering separates the scale of the atom from the scale of its nucleus.')
add('F2.4','Replacing Thomson’s diffuse positive sphere by Rutherford’s nucleus explained scattering, but left classical atomic stability unresolved because an orbiting electron',
 ['has no acceleration when its speed is constant','must continuously radiate energy as an accelerating charge','has zero electrostatic attraction to the nucleus','gains kinetic energy directly from the surrounding vacuum'],2,
 [('Separate the two models','Thomson spreads positive charge through the atom; Rutherford concentrates it in a small nucleus, explaining large-angle scattering.'),('Apply classical radiation','Circular motion changes the velocity direction and therefore accelerates the electron. A classical accelerating charge radiates energy and would spiral inward: it must continuously radiate energy as an accelerating charge.')],
 ['Constant speed still permits centripetal acceleration because the velocity direction changes.','An electron is attracted to the positive nucleus.','The classical stability problem is loss of energy by radiation, not an energy supply from vacuum.'],
 'Recognise centripetal acceleration and apply the classical radiation prediction.','Bohr’s nonradiating stationary states were a postulate, not a result of classical theory.')
assert set(I)==set(V),(set(V)-set(I),set(I)-set(V))
(P/'drafts').mkdir(exist_ok=True)
for m in T['models']:
 for l in m['levels']:
  (P/'drafts'/f"{l['code']}.json").write_text(json.dumps({'items':[I[v['code']] for v in l['variants']]},ensure_ascii=False,indent=2)+'\n')
(P/'numerical_authoring_checks.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n')
print('Wrote',len(I),'items;',len(reports),'numerical solver checks.')
print('Maximum stem words',max(len(i['question'].split()) for i in I.values()))
print('Nature mix',dict(collections.Counter(i['nature'] for i in I.values())))
