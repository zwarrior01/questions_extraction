"""Chapter-local authoring source; run only when intentionally regenerating this chapter."""
from pathlib import Path
import json,re
P=Path(__file__).resolve().parent
D=json.loads((P/'digest.json').read_text())
S={s['section']:s for t in D['syllabus'] for s in t['subtopics']}
models=[]; V={}
def model(code,name,desc):
 m=dict(code=code,name=name,description=desc,levels=[]); models.append(m); return m
def level(m,code,name,desc,rows):
 lv=dict(code=code,name=name,description=desc,owner_code=None,variants=[]);m['levels'].append(lv)
 for j,(name,form,nature,diff,sections,formula,mistake,fig) in enumerate(rows,1):
  secs=sections.split(); chunks=list(dict.fromkeys(c['chunk_id'] for sec in secs for c in S[sec]['chunks']))
  if not chunks:
   # Synthetic syllabus subdivisions use the actual parent passage, rather than fictitious chunk ids.
   chunks=list(dict.fromkeys(c['chunk_id'] for sec in secs for c in S.get(sec.split('-')[0]+'.0',{}).get('chunks',[])))
  v=dict(code=f'{code}.{j}',name=name,form=form,nature=nature,difficulty=diff,role='anchor' if j==1 else ('challenge' if diff>=4 else 'practice'),subtopic_ids=[S[x]['subtopic_id'] for x in secs],chunk_ids=chunks,formulas=[formula],common_mistakes=[mistake],figure=bool(fig),figure_idea=fig or None,owner_code=None,refs=[])
  lv['variants'].append(v); V[v['code']]=v
m=model('A','First law, work and enthalpy','Preserves owner taxonomy Model A: thermodynamic variables, energy conservation, gas work and heat capacities.')
level(m,'A1','Systems and thermodynamic properties','Classify exchange, path dependence and scaling.',[
 ('Boundaries and exchange','Identify a closed, open or isolated system from a stated boundary.','concept',1,'5.1.1 5.1.2','universe = system + surroundings','Insulation alone is not isolation.',False),
 ('State and path functions','Distinguish internal-energy change from heat or work, including an isothermal state.','concept',2,'5.1.3 5.1.4','ΔU = q + w','A path-dependent quantity is not stored energy.',False),
 ('Intensive and extensive','Compare properties of a homogeneous sample before and after division.','concept',2,'5.2.2','C = n Cₘ','Specific and molar quantities differ from total quantities.',False)])
level(m,'A2','First-law accounting','Use chemistry signs, adiabatic work and closed cycles.',[
 ('Heat and work signs','Given heat lost and work supplied, find the signed internal-energy change.','numerical',2,'5.1.4','ΔU = q + w','Heat evolved has negative q.',False),
 ('Adiabatic work','Distinguish heat transfer from work transfer through an insulating boundary.','concept',2,'5.1.4 5.2.1','q = 0; ΔU = w','Adiabatic does not mean no energy exchange.',False),
 ('Cyclic energy balance','Infer net heat versus net work and distinguish a cycle from each individual path.','concept',3,'5.1.4 5.2.1','ΔU_cycle = 0; q_cycle = −w_cycle','A cyclic process need not have zero heat and work separately.',False)])
level(m,'A3','Pressure-volume work','Finite-pressure work, reversible work and graph areas.',[
 ('Constant external pressure','Calculate expansion work with bar-litre conversion.','numerical',2,'5.2.0 5.2.1','w = −p_ext(Vf−Vi)','Use external pressure and the sign of the volume change.',False),
 ('Reversible and free expansion','Compare reversible isothermal work, finite-step work and vacuum expansion.','concept',3,'5.2.1','w_rev = −nRT ln(Vf/Vi)','Logarithm argument and work convention must agree.',False),
 ('Alternative paths on p–V plot','Two quasistatic paths join the same endpoints: compare q and w through areas and state independence.','graph',4,'5.2.1 5.1.4','w = −∫p dV; ΔU = q+w','Equal endpoints fix ΔU, not q or w.', 'p–V graph with paths A→B→C and A→D→C, endpoint labels only')])
level(m,'A4','Enthalpy, calorimetry and heat capacities','Link ΔH and ΔU, measurement constraints and adiabatic changes.',[
 ('Gas stoichiometry correction','Identify a reaction with the specified ΔH−ΔU by counting gaseous coefficients only.','concept',3,'5.2.2','ΔH−ΔU = Δn_g RT','Do not count condensed species in Δn_g.',False),
 ('Bomb calorimeter','Find molar combustion internal energy from calorimeter capacity, temperature rise and sample amount.','numerical',3,'5.3-S1 5.2.2','q_rxn = −C_cal ΔT; ΔUₘ = q_rxn/n','The calorimeter gains the heat the reaction loses.',False),
 ('Heat capacities and heating','Compare constant-pressure and constant-volume heat, mass scaling and the general H=U+pV identity.','concept',3,'5.3-S2 5.2.2','Cₚ,ₘ−Cᵥ,ₘ = R; ΔH = ΔU+Δ(pV)','The molar Mayer relation differs from the relation for n moles.',False),
 ('Reversible adiabatic path','Relate final temperature and work to volume ratio and γ for an ideal gas.','concept',4,'5.2.1 5.2.2','TV^(γ−1) = constant; w = n Cᵥ,ₘ ΔT','A reversible adiabatic expansion cools an ideal gas.',False)])
m=model('B','Thermochemistry and Hess’s law','Preserves owner taxonomy Model B: standard states, reaction enthalpy, bond and lattice cycles, solution and neutralisation.')
level(m,'B1','Thermochemical definitions','Read standard enthalpies and scale equations correctly.',[
 ('Formation standard states','Choose a formation equation producing one mole from elements in reference states.','concept',2,'5.4-S1 5.4-S3 5.4.0','ΔfH°(element,reference state) = 0','Zero formation enthalpy is a convention, not zero absolute enthalpy.',False),
 ('Reaction scaling','Reverse and rescale a thermochemical equation with physical states specified.','concept',2,'5.4-S4','ΔH_reverse = −ΔH_forward','Scale enthalpy with the whole balanced equation.',False),
 ('Formation enthalpy sum','Use stoichiometric formation-enthalpy sums and distinguish formation from combustion.','concept',3,'5.4.0 5.5-S1','ΔrH° = ΣνΔfH°(products)−ΣνΔfH°(reactants)','Multiply each formation enthalpy by its coefficient.',False)])
level(m,'B2','Hess cycles','Combine routes and combustion data without losing signs.',[
 ('Route diagram','Use two alternative enthalpy routes with given step symbols to determine a missing step.','graph',3,'5.4-S5','ΔH_direct = ΣΔH_steps','Subtract the already known steps from the total.', 'Enthalpy-route graph: X→Y→Z versus X→Z, labels a, b and c; unknown c'),
 ('Reaction combination','Combine two balanced oxide-reduction reactions to find an intermediate reduction enthalpy.','numerical',3,'5.4-S5','ΔH_target = 2ΔH₁−ΔH₂','Reverse the subtracted reaction and its enthalpy.',False),
 ('Combustion and stability','Infer hydrogenation or allotrope transition enthalpy from common combustion products.','concept',4,'5.4-S5 5.5-S1','ΔH_transition = ΔcH_initial−ΔcH_final','Compare reactions that reach identical final states.',False)])
level(m,'B3','Bond and atomisation enthalpies','Separate atom production, bond breaking and bond formation.',[
 ('Dissociation versus atomisation','Distinguish molar atomisation from diatomic bond dissociation and mean polyatomic bond enthalpy.','concept',2,'5.5-S2 5.5-S3','ΔaH° = ½D(X₂)','Atomisation is per mole of atoms formed.',False),
 ('Bond counting','Construct a symbolic bond balance for hydrogenation with only changed bonds.','concept',3,'5.5-S3','ΔrH ≈ ΣD(broken)−ΣD(formed)','New C−H bonds must also be counted.',False),
 ('Unknown bond enthalpy','Use a gas-phase reaction enthalpy and two bond enthalpies to find the third.','numerical',3,'5.5-S3','ΔrH = D(X₂)+D(Y₂)−2D(XY)','One reaction can produce two moles of diatomic product.',False)])
level(m,'B4','Lattice and solution cycles','Use explicit dissociation convention for lattice enthalpy.',[
 ('Lattice convention','Identify the positive dissociation process rather than lattice formation or aqueous hydration.','concept',2,'5.5-S4','MX(s) → M⁺(g)+X⁻(g)','Gaseous ions are essential to lattice enthalpy.',False),
 ('Born–Haber balance','Determine lattice dissociation enthalpy from formation, atomisation, ionisation and electron-gain data.','numerical',4,'5.5-S4','ΔfH = ΔsubH+½D+IE+EA−L','Electron-gain enthalpy already carries its sign.',False),
 ('Solution energetics','Infer solution endothermicity from competition between lattice dissociation and hydration.','concept',3,'5.5-S5','ΔsolH = L+ΔhydH','Hydration enthalpy is negative.',False)])
level(m,'B5','Neutralisation, dilution and temperature','Heat per reaction extent; paths in solution and temperature correction.',[
 ('Neutralisation extent','Infer how heat release changes with the limiting equivalents of dilute strong acid and base.','concept',3,'5.5.0 5.5-S1','q = n(H₂O) ΔneutH','Count water formed rather than total moles mixed.',False),
 ('Weak electrolyte cycle','Relate weak-acid neutralisation to its ionisation enthalpy through Hess’s law.','concept',3,'5.4-S5 5.5.0','ΔneutH_weak = ΔionH+ΔneutH_strong','Weak-acid ionisation is an additional step.',False),
 ('Dilution and Kirchhoff correction','Use successive solution enthalpies and temperature-dependent reaction enthalpy as state-function differences.','concept',4,'5.5-S6 5.2.2','ΔdilH = ΔsolH_final−ΔsolH_initial; dΔrH/dT = ΔrCₚ','Keep concentration change separate from temperature change.',False)])
m=model('C','Entropy and the second law','Preserves owner taxonomy Model C: qualitative entropy, reversible routes and universe criterion.')
level(m,'C1','Qualitative entropy','Compare ordering, phase and particle dispersion.',[
 ('Phase and ordering','Identify a process that lowers entropy using comparable phase changes.','concept',2,'5.6-S2','S(gas)>S(liquid)>S(solid)','Compare the same substance and compatible conditions.',False),
 ('Reaction entropy trend','Predict the entropy increase when gaseous products form from condensed reactants.','concept',2,'5.6-S2','ΔS° = ΣνS°_p−ΣνS°_r','Gas-mole trends are qualitative rather than a universal quantitative rule.',False),
 ('Entropy is not reaction rate','Distinguish thermodynamic direction from rate, and conformational order from heat release.','concept',3,'5.6-S1 5.6.0','ΔS_universe>0 for a spontaneous change','Spontaneity does not specify speed.',False)])
level(m,'C2','Entropy from reversible routes','Calculate entropy of phase change, reaction and ideal gases.',[
 ('Reversible phase change','Find molar entropy of fusion at the equilibrium melting temperature.','numerical',2,'5.4-S2 5.6-S2','ΔSₘ = ΔH_fus,ₘ/Tₘ','Use kelvin and consistent energy units.',False),
 ('Standard reaction entropy','Construct the stoichiometric standard-entropy balance; elemental entropies are not zero at room temperature.','concept',3,'5.6-S2','ΔrS° = ΣνS°_p−ΣνS°_r','Do not confuse elemental entropy with formation enthalpy.',False),
 ('Gas entropy and heating','Combine isothermal gas expansion or mixing with reversible heating; identify logarithmic state ratios.','concept',4,'5.6-S2 5.2.2','ΔS = nCᵥ,ₘ ln(Tf/Ti)+nR ln(Vf/Vi)','Entropy can change during an irreversible adiabatic process.',False)])
level(m,'C3','System, surroundings and universe','Apply the second law to irreversible and reversible processes.',[
 ('Entropy generation','Distinguish positive entropy production from the entropy change of either subsystem.','concept',3,'5.6-S4','ΔS_universe = ΔS_system+ΔS_surroundings','The system alone can lose entropy spontaneously.',False),
 ('Free expansion and mixing','Combine q=w=0 with increasing entropy for insulated ideal-gas free expansion or mixing.','concept',4,'5.6-S2 5.2.1','ΔU = 0; ΔS_gas = nR ln(Vf/Vi)','q_actual/T is not a general formula for ΔS.',False),
 ('Heat reservoir balance','Combine reaction entropy and reservoir entropy at fixed temperature and pressure to decide feasibility.','concept',4,'5.6-S4 5.6-S3','ΔS_surroundings = −ΔH_system/T','A decrease in system entropy can be outweighed by surroundings.',False)])
m=model('D','Gibbs energy and equilibrium','Preserves owner taxonomy Model D: temperature windows, standard versus actual free energy, K and coupling.')
level(m,'D1','Gibbs energy and temperature','Judge signs, crossover temperatures and combined energy data.',[
 ('Signs and spontaneity','Compare the four sign combinations of enthalpy and entropy for temperature dependence.','concept',2,'5.6-S3 5.7.0','ΔG = ΔH−TΔS','Exothermic is not sufficient for spontaneity at every temperature.',False),
 ('Crossover temperature','Calculate the temperature above which an endothermic entropy-increasing reaction is favourable under the stated conditions.','numerical',3,'5.7.0','ΔG = 0 at T = ΔH/ΔS','Convert entropy and enthalpy to compatible units.',False),
 ('Internal energy to Gibbs energy','Combine ideal-gas stoichiometry, ΔU and entropy in a symbolic expression for ΔG.','concept',4,'5.6-S3 5.2.2','ΔG = ΔU+Δn_gRT−TΔS','ΔU cannot replace ΔH when gaseous mole number changes.',False)])
level(m,'D2','Free energy and equilibrium constants','Connect standard and actual driving forces, and temperature shifts.',[
 ('Standard Gibbs energy','Determine ΔG° from an equilibrium constant and a supplied logarithm.','numerical',3,'5.7-S1','ΔG° = −RT ln K','K>1 corresponds to negative standard reaction Gibbs energy.',False),
 ('Actual versus standard state','Use Q versus K to distinguish equilibrium composition from standard-state favourability.','concept',3,'5.7-S1','ΔrG = RT ln(Q/K)','At equilibrium ΔrG is zero, not necessarily ΔrG°.',False),
 ('Temperature dependence of K','Infer how an exothermic reaction’s K changes on heating and identify the controlling reaction enthalpy.','concept',4,'5.7-S1','d ln K/dT = ΔrH°/(RT²)','Do not use ΔG° in place of ΔH° for temperature dependence.',False)])
level(m,'D3','Coupled reactions and slopes','Combine state functions and interpret temperature derivatives.',[
 ('Coupled reaction feasibility','Choose a coupling stoichiometry sufficient to make a positive-ΔG step favourable overall.','concept',4,'5.6-S3 5.4-S5','ΔG_total = ΣΔG_steps','Scale ΔG with stoichiometric coupling.',False),
 ('Temperature slope','Connect the slope of ΔG° versus temperature with reaction entropy and gaseous disorder.','concept',4,'5.7.0 5.6-S3','(∂ΔG°/∂T)ₚ = −ΔS°','A falling Gibbs-energy curve implies positive entropy change.',False)])
m=model('E','Third law, useful work and cycles','Preserves owner taxonomy Model E. Third law is core NCERT; residual entropy, electrochemistry and Carnot are explicitly labelled Class 11–12 owner-reference extensions.')
level(m,'E1','Third law and absolute entropy','Perfect crystals, residual disorder and heat-capacity integration.',[
 ('Perfect crystal limit','Distinguish absolute-zero perfect-crystal entropy from elemental conventions at room temperature.','concept',2,'5.6-S5','S(perfect crystal,0 K)=0','The third law is restricted to perfect crystals.',False),
 ('Residual entropy','Infer the origin of residual entropy from frozen molecular orientation disorder.','concept',3,'5.6-S5','S = k_B ln Ω','Residual configurational disorder differs from thermal motion.',False),
 ('Absolute entropy route','Choose the reversible heating integral including separate phase-transition contributions.','concept',4,'5.6-S5 5.4-S2','S(T)=∫Cₚ/T dT+ΣΔH_tr/T_tr','Phase transitions add entropy jumps.',False)])
level(m,'E2','Maximum electrical work','Connect Gibbs energy with reversible useful work and its temperature dependence.',[
 ('Electrical work sign','Relate maximum electrical work delivered by a reversible cell at constant T,p to ΔG and nFE.','concept',3,'5.6-S3','W_out,max = −ΔG = nFE','Delivered work has the opposite sign to work on the system.',False),
 ('Cell entropy relation','Combine ΔG=−nFE and ΔG=ΔH−TΔS to identify entropy from the temperature coefficient of EMF.','concept',4,'5.6-S3 5.6-S2','ΔS = nF(∂E/∂T)ₚ','The entropy sign follows the EMF slope for a fixed reaction.',False)])
level(m,'E3','Thermodynamic cycles','Ideal cycles as an owner-reference extension of first and second laws.',[
 ('Reversible engine limit','Compare Carnot engine efficiencies under identical shifts of the reservoir temperatures.','concept',3,'5.1.4 5.6-S4','η = 1−Tc/Th','Use absolute temperature ratios rather than temperature differences alone.',False),
 ('Refrigerator energy balance','Distinguish refrigerator COP from engine efficiency and relate rejected heat to input work.','concept',3,'5.1.4 5.6-S4','COP = Tc/(Th−Tc); Qh = Qc+W','A refrigerator COP may exceed unity.',False),
 ('Coupled reversible engines','Find the intermediate reservoir temperature for successive reversible engines with a specified work-output ratio.','concept',4,'5.1.4 5.6-S4','1−η_total = (1−η₁)(1−η₂)','The second engine receives only the heat rejected by the first.',False)])
# Extra distinct source patterns found during the content-coverage audit.
def extra(code,name,form,diff,sections,formula,mistake):
 lc=code.split('.')[0]
 lv=next(l for m in models for l in m['levels'] if l['code']==lc)
 secs=sections.split()
 v=dict(code=code,name=name,form=form,nature='concept',difficulty=diff,role='challenge' if diff>=4 else 'practice',subtopic_ids=[S[x]['subtopic_id'] for x in secs],chunk_ids=[],formulas=[formula],common_mistakes=[mistake],figure=False,figure_idea=None,owner_code=None,refs=[])
 lv['variants'].append(v);V[code]=v
extra('A1.4','Process constraints and measurable changes','Evaluate four statements on isothermal changes, adiabatic energy exchange, measurable internal energy and cycles.',3,'5.1.3 5.1.4 5.2.1','ΔU = q+w; ΔU_ideal gas = f(Tf)−f(Ti)','Adiabatic, cyclic and reversible describe different restrictions.')
V['A1.4']['nature']='statements'
extra('A2.4','Non-ideal endpoint enthalpy','Use endpoint pV products and an internal-energy change for a non-ideal gas; avoid ideal-gas substitutions.',3,'5.2.2','ΔH = ΔU+p₂V₂−p₁V₁','For a general gas use the endpoint pV products, not ΔnRT.')
extra('B1.4','Calorific value and sample amount','Compare heat released per gram from molar combustion enthalpies and molar masses.',3,'5.5-S1','heat per mass = |ΔcHₘ|/M','A large molar heat release need not mean a large heat release per gram.')
extra('B2.4','Fuel-mixture combustion','Infer two fuel amounts from total moles and oxygen consumption, then combine their heats of combustion.',4,'5.5-S1 5.4-S5','x+y=n; 2x+y/2=z; Q=ax+by','Oxygen uptake alone is not the amount of fuel burnt.')
extra('C2.4','Vaporisation entropy scaling','Use the approximate common vaporisation entropy of non-associated liquids to relate boiling temperatures and vaporisation enthalpies.',3,'5.4-S2 5.6-S2','ΔvapSₘ = ΔvapHₘ/Tb','Trouton’s rule is approximate and excludes strongly associated liquids.')
# Place every owner question exactly once. Bad extraction entries retain an explicit uncertainty note.
assign={}
def put(code,nums):
 for n in nums:
  assert n not in assign,n
  assign[n]=code
put('A1.1',[1,25,68]);put('A1.2',[2,4,7,58,120,161]);put('A1.3',[8,69,158]);put('A2.1',[5,6]);put('A2.2',[3,63,112,143,146]);put('A2.3',[67]);put('A3.1',[39,60,92,97,154]);put('A3.2',[59,66,70,113,138,171]);put('A4.1',[27,28,29,36,45,47,85,86,104,124,141,149,157]);put('A4.3',[50,61,62,71,72,73,106]);put('A4.4',[57]);
put('B1.1',[94,121,151]);put('B1.2',[84,167]);put('B1.3',[83,90,134,142]);put('B2.1',[31,93,110,131,165]);put('B2.2',[38,115]);put('B2.3',[30,32,33,37,126,136,139,144,148,155]);put('B3.1',[51,52,64,109,166]);put('B3.2',[35,48,53,54,55,88,117]);put('B3.3',[87,96,118,122]);put('B4.3',[42]);put('B5.1',[34,40,44,46,49,65,82,89,91,95,101,129,133,160,164]);put('B5.2',[41,43]);
put('C1.1',[10,11,162]);put('C1.2',[9,12,74,78,119]);put('C2.1',[16,19,105,108,140,150]);put('C2.2',[13,15,17,145]);put('C2.3',[14,99,147]);put('C3.1',[75,79,153,168]);put('C3.2',[107]);put('C3.3',[23,163]);put('D1.1',[18,20,21,24,26,98,100,116,127,128,130,132,135,159]);put('D1.2',[77,81,111,114,125]);put('D1.3',[76,80,102,152]);put('D2.1',[22]);put('D2.2',[123]);put('D2.3',[56]);put('D3.1',[156,169]);put('D3.2',[103]);put('E1.1',[137]);put('E1.2',[170])
for n in [2,7,67]:assign[n]='A1.4'
assign[61]='A2.4'
for n in [40,44,91,95,101]:assign[n]='B1.4'
assign[133]='B2.4'
assert set(assign)==set(range(1,172)),set(range(1,172))-set(assign)
cur=['A3.1','A4.1','A3.2','A4.4','A1.3','A2.1','A2.2','A4.4','A4.3','B5.1','B1.1','B3.3','B2.3','B4.2','B2.1','B5.2','B5.3','B1.2','C1.1','C2.1','C2.3','C3.1','C3.2','C1.2','C2.1','C2.3','C2.4','D1.2','D1.1','D2.1','D1.1','D2.3','C3.3','D1.2','D2.2','D1.3','E1.1','E1.2','E2.1','E3.1','E1.3','E2.1','E3.2','E1.2','E2.2']
heads={'pyq_jee_main_pyq':['A3.2','D2.1','B2.3','A4.4','C2.3'],'pyq_jee_advanced_pyq':['B4.2','C3.2','E2.1'],'pyq_neet_pyq':['A3.1','A4.1','D1.1','B3.3','B5.1','C2.1','B1.1','A2.1','C1.1','D1.2']}
refmap=[]
for src in json.loads((P/'refs/sources.json').read_text()):
 label=src['label'];txt=(P/'refs'/src['file']).read_text()
 for hit in re.finditer(r'^\['+re.escape(label)+r':(\d+)\] (.*?)(?=^\[|\Z)',txt,re.M|re.S):
  num=int(hit[1]);text=hit[2]; note='Substantive owner reference: pattern only; wording and data are not reused.'
  if label=='aakash': code=assign[num]
  elif label=='pyq_curated_anchors': code=cur[num-1]
  elif num<=len(heads[label]): code=heads[label][num-1]
  else:
   code={'pyq_jee_main_pyq':'A3.2','pyq_jee_advanced_pyq':'E3.3','pyq_neet_pyq':'A2.1'}[label]
   note='Underspecified repeated benchmark placeholder, not a solvable/authenticated PYQ. Provisional placement in one explicitly named branch only; other named branches are covered independently.'
  if label=='aakash' and num in [25,68,93,110,112]: note='Incomplete/unreadable extraction or missing diagram/list/data: provisional topic placement; not used to infer an answer or difficulty.'
  if label=='aakash' and num in [49,65]: note='Off-chapter stoichiometry prerequisite: retained under reaction-extent applications, not evidence for a thermodynamics question.'
  rid=f'{label}:{num}';V[code]['refs'].append(rid);refmap.append(dict(ref=rid,variant=code,note=note))
assert len(refmap)==496 and len({r['ref'] for r in refmap})==496
covered={sid for v in V.values() for sid in v['subtopic_ids']}
uncovered=[dict(subtopic_id=s['subtopic_id'],reason='Section heading/introduction only; examinable content covered by the corresponding named subdivisions.') for s in S.values() if s['subtopic_id'] not in covered]
# Prioritise actual supporting passages; the factory includes only the first eight per level.
chunk_selection={
 'A1.4':['f0f259d3','6760a7d0','5a031fa6'],'A2.4':['73be61fd'],'B1.4':['addbf0e6'],'B2.4':['addbf0e6','94abb19f'],'C2.4':['fa23e140','ee7aee90'],
 'A1.1':['176790e0','1ef5e175'], 'A1.2':['ee5740e8','f0f259d3'], 'A1.3':['d6c35f6a'],
 'A2.1':['f0f259d3'], 'A2.2':['64eaf9c3','9180c040'], 'A2.3':['22e4a695','f0f259d3'],
 'A3.1':['ef733d4c'], 'A3.2':['ce51c445','5a031fa6'], 'A3.3':['503e4dc6','f0f259d3'],
 'A4.1':['10c3efee'], 'A4.2':['c20656a4','7b4ef0f9'], 'A4.3':['4547e457','73be61fd'], 'A4.4':['5a031fa6','4547e457'],
 'B1.1':['bbedf88e','df849d82','7f27d0a3'], 'B1.2':['a4e5b348'], 'B1.3':['df4890c2','81317f37'],
 'B2.1':['94abb19f'], 'B2.2':['8b85c10c'], 'B2.3':['94abb19f','addbf0e6'],
 'B3.1':['1b18d7be','07bdbf91'], 'B3.2':['d79a5a23','5c534355'], 'B3.3':['d79a5a23'],
 'B4.1':['4bc8b3f2'], 'B4.2':['4bc8b3f2','e8b0ef67'], 'B4.3':['09e76340'],
 'B5.1':['addbf0e6','7b4ef0f9'], 'B5.2':['94abb19f'], 'B5.3':['56fddacd','8af4437a','e8b0ef67'],
 'C1.1':['a6a6987f'], 'C1.2':['d58ace1a','0175ba6c'], 'C1.3':['38ff01eb','33c49dcd'],
 'C2.1':['fa23e140','ee7aee90'], 'C2.2':['a6a6987f','fa23e140'], 'C2.3':['fa23e140','de6e19c3'],
 'C3.1':['1e7f96dc','fa23e140'], 'C3.2':['814e6d23','5a031fa6'], 'C3.3':['b20a282c','6f0aa245'],
 'D1.1':['ea3a4d96','5a40cce6'], 'D1.2':['1addc65c'], 'D1.3':['10c3efee','ca3c3582'],
 'D2.1':['cbf3ca0a','8b62c00c'], 'D2.2':['cbf3ca0a'], 'D2.3':['5a40cce6','cbf3ca0a'],
 'D3.1':['ca3c3582','94abb19f'], 'D3.2':['ea3a4d96','308bd106'],
 'E1.1':['42177faf'], 'E1.2':['42177faf'], 'E1.3':['42177faf','fa23e140','ee7aee90'],
 'E2.1':['cbf3ca0a','ca3c3582'], 'E2.2':['ca3c3582','ea3a4d96'],
 'E3.1':['1e7f96dc','f0f259d3'], 'E3.2':['f0f259d3','1e7f96dc'], 'E3.3':['f0f259d3','1e7f96dc']}
all_chunks=[c['chunk_id'] for t in D['syllabus'] for s in t['subtopics'] for c in s['chunks']]
for code,prefixes in chunk_selection.items():
 V[code]['chunk_ids']=[next(c for c in all_chunks if c.startswith(pre)) for pre in prefixes]
V['B3.1'].update(name='Mean bond enthalpy and atomisation',form='Infer mean bond enthalpy from total gas-phase atomisation; distinguish it from each sequential dissociation.',formulas=['D_mean(C−H) = ΔaH(CH₄)/4'],common_mistakes=['A mean bond enthalpy need not equal each sequential dissociation enthalpy.'])
tree=dict(models=models,reference_map=refmap,uncovered_subtopics=uncovered,owner_taxonomy_map=[dict(ref=f'pyq_model_guide_taxonomy:Model {m["code"]}',model=m['code']) for m in models])
(P/'pattern_tree.json').write_text(json.dumps(tree,ensure_ascii=False,indent=2)+'\n')
print('Wrote map:',len(V),'variants;',len(refmap),'reference records')
