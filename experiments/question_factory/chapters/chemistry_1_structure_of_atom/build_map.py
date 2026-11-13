import json,re,pathlib,collections
P=pathlib.Path(__file__).parent
ch=json.loads((P/'chapter.json').read_text())
subs={s['name']:s for t in ch['topics'] for s in t['subtopics']}
models=[]; V={}
def model(code,name,description):
 m={'code':code,'name':name,'description':description,'levels':[]};models.append(m);return m
def level(m,num,name,entries):
 code=m['code']+str(num);lv={'code':code,'name':name,'description':name,'owner_code':('Model '+m['code']) if m['code']!='F' else None,'variants':[]};m['levels'].append(lv)
 for i,(name,form,nature,diff,subnames,formula,mistake,fig) in enumerate(entries,1):
  ids=[subs[s]['id'] for s in subnames.split('|')];chunks=[c['id'] for c in ch['chunks'] if c.get('subtopic_id') in ids]
  v={'code':f'{code}.{i}','name':name,'form':form,'nature':nature,'difficulty':diff,'role':'anchor' if i==1 else 'challenge' if diff>=4 else 'read' if nature in ('concept','graph') and diff==1 else 'practice','subtopic_ids':ids,'chunk_ids':chunks,'formulas':[formula] if formula else [],'common_mistakes':[mistake],'figure':bool(fig),'figure_idea':fig or None,'owner_code':None,'refs':[]};lv['variants'].append(v);V[v['code']]=v
# Each tuple records a deliberately distinct task, not copied reference data.
a=model('A','Radiation, photons and photoelectric effect','Owner Model A: wave conversions, quantised energy, photon flux and photoelectric energy balance.')
level(a,1,'Wave and photon quantities',[
('Wavenumber conversion','Given a UV wavelength, convert to inverse centimetres.','numerical',2,'Wave Nature of Electromagnetic Radiation','wavenumber = 1/lambda','Confusing inverse metres with inverse centimetres',False),
('Photon comparisons','Compare photon energies across spectrum regions, and identify the wave evidence for light.','concept',2,'Particle Nature of Electromagnetic Radiation: Planck\'s Quantum Theory|Dual Behaviour Of Electromagnetic Radiation','E = h nu','Confusing energy with wavelength',False),
('Photon flux','Given monochromatic power and wavelength, find photons emitted per second.','numerical',3,'Particle Nature of Electromagnetic Radiation: Planck\'s Quantum Theory','N/t = P lambda/(hc)','Using total energy as the energy of one photon',False)])
level(a,2,'Photoelectric thresholds and observations',[
('Threshold wavelength','Given work function in eV, find the longest emitting wavelength.','numerical',2,'Photoelectric Effect','lambda0 = hc/Phi','Confusing shortest and longest emitting wavelength',False),
('Frequency and intensity','Predict the effect of increased intensity below threshold.','concept',2,'Photoelectric Effect','Kmax = h(nu - nu0)','Thinking intensity can overcome a frequency threshold',False),
('Two frequency experiments','Infer threshold from two frequencies and a ratio of maximum electron energies.','numerical',4,'Photoelectric Effect','Kmax = h(nu - nu0)','Taking kinetic energy proportional to frequency without the intercept',False),
('Stopping potential graph','Interpret the intercept of a supplied stopping-potential versus frequency graph.','graph',3,'Photoelectric Effect','eVs = hnu - Phi','Confusing slope with threshold', 'A straight stopping-potential line with a marked frequency intercept; no work function or threshold wavelength displayed.')])
level(a,3,'Energy balance and combined applications',[
('Molar photon energy','Convert molar photoelectron kinetic energy to molar work function.','numerical',3,'Dual Behaviour Of Electromagnetic Radiation','Phi_m = NA hc/lambda - K_m','Mixing per particle and per mole energies',False),
('Photoelectron curvature','Derive work function from incident wavelength and electron circular radius in a magnetic field; the standard radius relation is stated.','concept',5,'Photoelectric Effect','Phi = hc/lambda - e^2 B^2 r^2/(2m)','Using momentum instead of kinetic energy in the balance',False)])
b=model('B','Bohr atoms and hydrogen spectra','Owner Model B: stationary states, one-electron ions, transitions and spectral series.')
level(b,1,'Scaling of Bohr orbits',[
('Radius comparison','Compare radii for hydrogen-like ions at different principal quantum numbers.','concept',2,"Bohr's Model For Hydrogen Atom",'r = a0 n^2/Z','Using n rather than n squared',False),
('Ionisation from an excited state','Use a one-electron ion\'s Z and excited state to find ionisation energy.','numerical',3,"Bohr's Model For Hydrogen Atom",'I = 13.6 Z^2/n^2 eV','Using ionic charge instead of nuclear charge for Z',False),
('Speed and period scaling','Infer orbital period scaling when n and Z both change.','concept',4,"Bohr's Model For Hydrogen Atom",'T proportional to n^3/Z^2','Applying the radius ratio to period',False),
('Angular momentum quantisation','Relate angular momentum to the principal quantum number and distinguish it from orbital angular momentum.','concept',2,"Bohr's Model For Hydrogen Atom",'L = n h/(2pi)','Omitting 2pi',False)])
level(b,2,'Emission lines and cascades',[
('Series and line index','Identify an emission transition from a named series and line index.','concept',2,'Line Spectrum Of Hydrogen|Evidence for the Quantized Electronic Energy Levels: Atomic Spectra','line k has upper n = lower n + k','Counting a series from the ground state regardless of its lower level',False),
('Rydberg wavelength','Find wavelength for a specified one-electron ionic transition.','numerical',3,'Explanation of Line Spectrum of Hydrogen','1/lambda = R Z^2 (1/nf^2 - 1/ni^2)','Omitting Z squared',False),
('Equal transition energies','Choose a transition of another ion with an equal photon energy.','concept',4,'Explanation of Line Spectrum of Hydrogen','Delta E proportional to Z^2 (1/nf^2 - 1/ni^2)','Matching n without matching Z',False),
('Cascade line count','Count distinct lines in a specified series from an ensemble initially in an excited shell.','numerical',3,'Line Spectrum Of Hydrogen','number in series = n_initial - n_final','Using the count of all pairs for a single series',False)])
level(b,3,'Inverse and limiting spectra',[
('Infer emitting level','Determine initial n symbolically from measured emission wavelength to a given lower level.','concept',4,'Explanation of Line Spectrum of Hydrogen','1/lambda = R(1/nf^2 - 1/ni^2)','Taking a positive instead of negative inverse-square term',False),
('Series limits and ordering','Compare limiting wavelengths of different spectral series.','concept',3,'Line Spectrum Of Hydrogen','lambda_limit = nf^2/R','Confusing first line with series limit',False),
('Bound energy and virial relation','Interpret negative total energy and compare kinetic and potential energies for a Bohr state.','concept',3,"Bohr's Model For Hydrogen Atom",'K = -E; U = 2E','Treating negative total energy as negative kinetic energy',False)])
level(b,4,'Scope of atomic models',[
('Stationary state meaning','Distinguish nonradiating stationary motion from an electron at rest.','concept',1,"Bohr's Model For Hydrogen Atom",'stationary orbit has constant energy','Interpreting stationary as zero speed',False),
('Limitations and field splitting','Identify failure of Bohr theory and distinguish Stark from Zeeman effects.','concept',2,"Limitations of Bohr's Model",'Bohr applies to one-electron species','Applying one-electron theory to neutral helium',False)])
c=model('C','Matter waves','Owner Model C: momentum, kinetic energy, accelerating potential and standing waves.')
level(c,1,'Matter wavelength comparisons',[
('Macroscopic wavelength','Calculate matter wavelength for a moving body after converting its mass.','numerical',2,'Dual Behaviour of Matter','lambda = h/(mv)','Neglecting mass conversion',False),
('Mass and kinetic energy','Compare matter wavelengths when both mass and kinetic energy change.','concept',3,'Dual Behaviour of Matter','lambda = h/sqrt(2mK)','Assuming same kinetic energy means same momentum',False),
('Accelerated charged particles','Compare proton and alpha wavelengths at different accelerating potentials.','concept',4,'Dual Behaviour of Matter','lambda = h/sqrt(2mqV)','Ignoring alpha charge or mass',False)])
level(c,2,'Standing and thermal matter waves',[
('Bohr standing wave','Connect integer standing wavelengths around an orbit to quantised angular momentum.','concept',3,'Dual Behaviour of Matter|Bohr\'s Model For Hydrogen Atom','2pi r = n lambda','Using radius in place of circumference',False),
('Thermal comparison','Find a symbolic temperature ratio for equal thermal wavelengths; use the stated rms kinetic-energy relation.','concept',4,'Dual Behaviour of Matter','p_rms = sqrt(3mkT)','Taking equal speed at equal temperature for unequal masses',False)])
d=model('D','Uncertainty principle','Owner Model D: bounds, measurement accuracy and the loss of classical trajectories.')
level(d,1,'Position and velocity bounds',[
('Minimum uncertainty','Find minimum position uncertainty from a specified speed uncertainty.','numerical',3,"Heisenberg's Uncertainty Principle",'Dx m Dv >= h/(4pi)','Using h rather than h/(4pi)',False),
('Percentage accuracy','Convert a percentage speed uncertainty before calculating the position bound.','numerical',4,"Heisenberg's Uncertainty Principle",'Dv = v accuracy/100','Treating percent as a fractional uncertainty without dividing by 100',False),
('Physical interpretation','Compare momentum bounds for equal position resolution and explain why an exact orbit is impossible.','concept',2,"Heisenberg's Uncertainty Principle",'Dx Dp >= h/(4pi)','Attributing the principle merely to poor instruments',False)])
level(d,2,'Momentum and simultaneous constraints',[
('Momentum to velocity','Use a momentum uncertainty and a particle mass to find speed uncertainty.','numerical',2,"Heisenberg's Uncertainty Principle",'Dp = m Dv','Dividing by an incorrect mass power',False),
('Combined resolution','Combine a specified velocity-uncertainty ratio with equal position-momentum lower bounds for two masses.','concept',4,"Heisenberg's Uncertainty Principle",'Dx Dv >= h/(4pi m)','Making position uncertainty independent of mass when velocity uncertainty is fixed',False)])
e=model('E','Orbitals, quantum numbers and configurations','Owner Model E: wavefunctions, nodes, quantum numbers, filling rules and configurations.')
level(e,1,'Quantum numbers and capacities',[
('Allowed quantum numbers','Choose the sole allowed set of n, l, ml and ms.','concept',2,'Orbitals and Quantum Numbers','0 <= l < n; -l <= ml <= l','Allowing l = n or spin zero',False),
('Capacity formula','Infer a subshell capacity or restricted same-spin count symbolically.','concept',2,'Orbitals and Quantum Numbers|Pauli Exclusion Principle','subshell capacity = 2(2l+1)','Confusing orbitals and electrons',False),
('Restricted shell count','Count electrons satisfying n and ml restrictions in a filled shell.','numerical',4,'Orbitals and Quantum Numbers|Pauli Exclusion Principle','one orbital per allowed l at fixed ml; 2 electrons per orbital','Counting unavailable l values',False),
('Orbital angular momentum','Choose angular momentum for an identified subshell.','concept',3,'Orbitals and Quantum Numbers','L = sqrt(l(l+1)) hbar','Using n hbar from Bohr theory',False)])
level(e,2,'Wavefunctions and orbital shapes',[
('Orbital orientation','Identify an orbital from its nodal plane and orientation.','concept',2,'Shapes of Atomic Orbitals','p_z has nodal xy plane','Confusing axes with planes',False),
('Probability density graph','Identify an unlabeled hydrogenic s orbital from its probability-density curve.','graph',3,'Shapes of Atomic Orbitals','radial nodes = n-l-1','Counting the origin as a radial node', 'A probability-density curve against r for one anonymous s orbital, without node markers or an orbital name.'),
('Inverse node count','Identify an orbital from radial and angular node counts.','concept',3,'Shapes of Atomic Orbitals','angular nodes = l; radial nodes = n-l-1','Equating total nodes with n',False),
('Wavefunction meaning','Distinguish the signs of psi, probability density and radial probability.','concept',3,'Hydrogen Atom And Schrodinger Equation|Shapes of Atomic Orbitals','probability density = |psi|^2','Treating a negative wavefunction as negative probability',False)])
level(e,3,'Orbital energies',[
('Aufbau order','Arrange subshells using n+l and the tie-breaking rule.','concept',3,'Energies of Orbitals|Aufbau Principle','smaller n+l first; smaller n breaks tie','Using n alone in a multielectron atom',False),
('Hydrogen degeneracy','Compare orbitals in a one-electron ion without external fields.','concept',2,'Energies of Orbitals','one-electron energy depends on n only','Applying the multielectron n+l rule',False),
('Shielding and penetration','Compare same-n subshell energies via penetration and effective attraction.','concept',3,'Energies of Orbitals','penetration s > p > d > f','Reversing shielding and penetration',False)])
level(e,4,'Filling and electronic configurations',[
('Rule violation diagram','Diagnose rules violated by a displayed orbital-box arrangement.','figure',3,"Filling of Orbitals in Atom|Hund's Rule Of Maximum Multiplicity|Pauli Exclusion Principle",'Hund singles before pairing; Pauli opposite spins per orbital','Ignoring one of two simultaneous violations','A deliberately incorrect 2p box filling with parallel paired electrons and an empty orbital; no correctness markers.'),
('Same-orbital electrons','Determine which quantum number must differ for two same-orbital electrons.','concept',1,'Pauli Exclusion Principle','same orbital has same n,l,ml','Assuming same orbital means identical four quantum numbers',False),
('Exceptional configuration','Identify the correct neutral atom configuration at a half-filled or filled subshell exception.','concept',3,'Electronic Configuration of Atoms|Stability of Completely Filled and Half Filled Subshells','Cr = [Ar]3d5 4s1; Cu = [Ar]3d10 4s1','Following Aufbau without the observed exceptions',False),
('Ion electron count','Infer atomic number from an ionic d configuration and charge.','numerical',3,'Electronic Configuration of Atoms','Z = electron count + positive charge','Subtracting the positive charge instead of adding it to the ionic electron count',False)])
level(e,5,'Consequences of filling rules',[
('Unpaired electrons','Compare paramagnetism or spin-only moment of ions through unpaired electron counts.','concept',4,"Hund's Rule Of Maximum Multiplicity|Electronic Configuration of Atoms",'fill degenerate orbitals singly before pairing','Counting occupied orbitals as unpaired electrons',False),
('Changed capacity assumption','Find period capacity if a stated hypothetical orbital occupancy is changed.','numerical',3,'Pauli Exclusion Principle|Orbitals and Quantum Numbers','capacity = number of orbitals times occupancy','Multiplying the real capacity instead of the orbital count',False),
('Half-filled stability','Explain the configuration exception using symmetry and same-spin exchange pairs.','concept',3,'Stability of Completely Filled and Half Filled Subshells','exchange pairs = u(u-1)/2','Attributing stability solely to a smaller n',False)])
f=model('F','Subatomic particles and early models','Foundations supplement: discharge experiments, particle accounting and scattering evidence.')
level(f,1,'Particle discovery and charge',[
('Discharge rays','Compare gas dependence of cathode and canal ray charge-to-mass ratios.','concept',2,'Discovery of Electron|Charge to Mass Ratio of Electron|Discovery of Protons and Neutrons','specific charge = |q|/m','Assuming canal rays are always protons',False),
('Charge quantisation','Use oil-drop charge and specific charge to find electron mass.','numerical',2,'Charge on the Electron|Charge to Mass Ratio of Electron','me = e/(e/me)','Multiplying charge by specific charge',False),
('Neutral radiation','Identify the neutron experiment and compare subatomic particle properties.','concept',1,'Discovery of Protons and Neutrons','neutron is neutral and slightly heavier than proton','Confusing gamma radiation with neutrons',False)])
level(f,2,'Particle accounting and atomic evidence',[
('Isotopes and isotones','Classify a nuclide pair using proton and neutron counts.','concept',2,'Isobars and Isotopes','N = A-Z','Equating equal mass number with equal neutron count',False),
('Isoelectronic ion','Choose an ion isoelectronic with a specified atomic species.','concept',2,'Atomic Number and Mass Number|Isobars and Isotopes','electrons = Z-charge','Adding electrons for a cation',False),
('Scattering inference','Infer concentrated positive charge from rare large deflections.','concept',2,"Rutherford's Nuclear Model of Atom",'large deflections imply concentrated positive charge','Inferring uniformly spread positive charge',False),
('Early model failure','Connect the continuous-charge Thomson model and the instability of classical Rutherford orbits.','concept',2,'Thomson Model of Atom|Drawbacks of Rutherford Model','accelerated classical charge radiates','Assuming a circularly moving electron is unaccelerated',False)])
# Explicit map for every substantive Aakash entry, preserving reference identifiers.
groups={
'F2.1':[1,145], 'F2.2':[3,71,91,119], 'F1.1':[2,140],
'A1.1':[4,93], 'A1.2':[90,99], 'A1.3':[5], 'A2.1':[7,107], 'A2.2':[6], 'A2.3':[8], 'A2.4':[51], 'A3.1':[103],
'B1.1':[10,116,120,142], 'B1.2':[14,15,56,114,131], 'B1.3':[61], 'B1.4':[9,141], 'B2.1':[37,58], 'B2.2':[13,52,55,57,62,117,127], 'B2.3':[16,38,63], 'B2.4':[17,54,130], 'B3.2':[59,60,101,137], 'B3.3':[11,53,94,133], 'B4.1':[12,134], 'B4.2':[18,124,129],
'C1.1':[22,23,24,102,125], 'C1.2':[19,21,65,135], 'C2.1':[50],
'D1.1':[25,64,112], 'D1.2':[115], 'D1.3':[20,121], 'D2.1':[109], 'D2.2':[108],
'E1.1':[26,27,30,33,44,47,72,75,77,95,106,110,113,139], 'E1.2':[28,34,35,41,66,67,73,74,83,85,89,92,96,98,105,126], 'E1.3':[39], 'E1.4':[36,78,88,97,132],
'E2.1':[43,81,82,86], 'E2.2':[40], 'E2.3':[42,79], 'E3.1':[29,31,68,80,100,144], 'E3.2':[32,136,143], 'E4.1':[48,49], 'E4.2':[46,87], 'E4.3':[118,122], 'E4.4':[69,76,128], 'E5.1':[45,70,104,111,123,138], 'E5.2':[84]}
assigned={n:v for v,ns in groups.items() for n in ns}
assert set(assigned)==set(range(1,146)),set(range(1,146))-set(assigned)
anchor=['A2.2','A1.3','A3.1','A2.4','A3.2','A1.2','A2.4','A2.1','A2.2','B1.1','B1.2','B3.2','B1.3','B3.1','B2.4','B1.2','B1.4','B2.1','C1.1','C1.3','C1.2','C1.1','C1.3','C1.2','C2.1','C2.2','C1.2','D1.1','D2.2','D1.2','D1.2','D2.2','D1.3','D1.3','D1.3','D2.1','E1.2','E2.3','E1.4','E1.1','E5.1','E2.3','E1.2','E4.1','E2.1']
# One missing experimental reference, located through NCERT Exemplar mirror search.
(P/'refs/exemplar_gap.txt').write_text('[exemplar_gap:4] NCERT Exemplar Q4: identify the incorrect statement about cathode rays, contrasting straight travel, direction, electrode independence and gas independence.\n')
sources=json.loads((P/'refs/sources.json').read_text())
if not any(s['label']=='exemplar_gap' for s in sources): sources.append({'file':'exemplar_gap.txt','label':'exemplar_gap','what':'NCERT Exemplar question-type note for missing discharge-tube experimental form; search snippet only, full pages unavailable','url':'https://sathee.iitk.ac.in/ncert-books/neet-ncert-exemplar/ncert_c11_exemplar/structure_of_atom/'})
(P/'refs/sources.json').write_text(json.dumps(sources,indent=1))
rmap=[];inventory=[]
for s in sources:
 text=(P/'refs'/s['file']).read_text();ms=list(re.finditer(r'^\[([^\]]+)\]',text,re.M))
 for j,m in enumerate(ms):
  ref=m.group(1);n=int(ref.split(':')[-1]);body=text[m.end():ms[j+1].start() if j+1<len(ms) else len(text)]
  note='Question form assigned from the supplied reference; wording and data are not reused.'
  status='usable form'
  if s['label']=='aakash':
   v=assigned[n]
   if n==108: note='Dimensionally inconsistent equality of position and momentum: replaced by dimensionally valid simultaneous uncertainty constraints.';status='invalid original constraint'
   if n in [104,111,124]:note='Adjacent-chapter/history extension: mapped to closest configuration or model limitation skill; no unsupported trend or elliptical-orbit calculation.'
  elif s['label']=='pyq_curated_anchors':
   v=anchor[n-1]
   if n in [29,32,34]:note='Uncertainty extension or ill-posed original; retain position-momentum bounds only, without asserting equal dimensional quantities, kinetic-energy uncertainty, or lifetime relation.';status='scope-limited'
  elif s['label']=='pyq_jee_main_pyq':
   v={1:'C1.3',2:'B2.3',3:'E2.3',4:'A2.1',5:'B2.2'}.get(n,'B2.2')
   if n>5:status='placeholder';note='UNUSABLE PLACEHOLDER: no particular transition, data or unique question. Administrative placement in transition-energy skill only; not evidence of an additional form or difficulty.'
  elif s['label']=='pyq_neet_pyq':
   v={1:'E1.1',2:'C1.2',3:'B2.1',4:'E2.3',5:'D1.1'}.get(n,'E1.1')
   if n>5:status='placeholder';note='UNUSABLE PLACEHOLDER: generic core-concepts description, no unique solvable question. Administrative placement only; no additional form inferred.'
  elif s['label']=='pyq_jee_advanced_pyq':
   v={1:'E2.4',2:'B1.2',3:'A3.2'}.get(n,'E2.4')
   if n==1:status='scope-limited';note='Radial-wavefunction form retained; mean radius calculation is outside these NCERT passages and not reproduced.'
   if n>3:status='placeholder';note='UNUSABLE PLACEHOLDER: eigenfunction/relativistic umbrella text without a defined problem. Administrative placement in wavefunction interpretation only; no relativistic or transition-probability content invented.'
  else:v='F1.1'
  rmap.append({'ref':ref,'variant':v,'note':note});V[v]['refs'].append(ref);inventory.append({'ref':ref,'status':status,'variant':v})
assert len(rmap)==451
(P/'pattern_tree.json').write_text(json.dumps({'models':models,'reference_map':rmap,'uncovered_subtopics':[]},ensure_ascii=False,indent=2)+'\n')
(P/'reference_audit.json').write_text(json.dumps({'counts':dict(collections.Counter(x['status'] for x in inventory)),'entries':inventory},indent=2)+'\n')
print('models',len(models),'levels',sum(len(m['levels']) for m in models),'variants',len(V),'refs',len(rmap))
