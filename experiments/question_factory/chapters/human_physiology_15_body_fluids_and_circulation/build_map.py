"""Reproducible authoring of the chapter map; no factory code is changed."""
import json, re
from pathlib import Path
P=Path(__file__).parent
dg=json.loads((P/'digest.json').read_text())
subs={s['name']:s for t in dg['syllabus'] for s in t['subtopics']}
chunks={c['id']:c['chunk_text'] for c in json.loads((P/'chapter.json').read_text())['chunks']}
S={n:s['subtopic_id'] for n,s in subs.items()}
C={n:[x['chunk_id'] for x in s['chunks']] for n,s in subs.items()}
# The extraction assigned the Rh and coagulation paragraphs to ABO: cite their actual chunks.
C['Rh grouping']=['8e7e934e-0a79-5e44-9c59-65681175070c']
C['Coagulation of Blood']=['4c443a15-aeba-57b1-8402-32401cd217f9']
C['Structure of Blood Vessels']=C['Double Circulation']
C['Blood']=['b86f5b5b-36ab-5ea0-b39f-7183df6b943e']
C['Circulatory Pathways']=['07f3d018-63d2-5a2f-b58b-cc2894c116b0']
models=[]; variants={}
def model(code,name,description):
 m={'code':code,'name':name,'description':description,'levels':[]}; models.append(m); return m
def level(m,code,name,subtopics,rows):
 l={'code':code,'name':name,'description':name,'owner_code':None,'variants':[]}; m['levels'].append(l)
 for i,row in enumerate(rows,1):
  name,form,nature,diff,mistake,*extra=row
  v={'code':f'{code}.{i}','name':name,'form':form,'nature':nature,'difficulty':diff,'role':'anchor' if i==1 else ('challenge' if diff==4 else 'practice'),'subtopic_ids':[S[x] for x in subtopics],'chunk_ids':list(dict.fromkeys(c for n in subtopics for c in C[n])),'formulas':extra[0] if extra else [],'common_mistakes':[mistake],'figure':nature in ('figure','graph'),'figure_idea':('Standard ECG trace labelled only P, Q, R, S, T; no wave meanings or systole bracket.' if nature=='graph' else None),'owner_code':None,'refs':[]}
  variants[v['code']]=v;l['variants'].append(v)
A=model('A','Blood components and lymph','Owner model A: plasma proteins, formed elements and lymph transport.')
level(A,'A1','Plasma composition and proteins',['Plasma','Blood'],[
('Protein function','Identify the plasma protein whose reduction impairs osmotic balance.','concept',2,'Confusing albumin with fibrinogen or globulins.'),
('Serum versus plasma','Identify a post-clotting fluid by the components removed.','concept',1,'Removing antibodies instead of clotting factors.'),
('Plasma volume','Given sample volume and plasma fraction, find plasma volume.','numerical',2,'Using the formed-element fraction.',['V_plasma = V_blood × fraction'])])
level(A,'A2','Erythrocytes',['Formed Elements'],[
('RBC life history','Pair the adult production site with the principal destruction site.','concept',2,'Reversing marrow and spleen.'),
('RBC specialisation','Assertion-reason on mature human RBC nucleus and haemoglobin, with an unrelated true reason.','assertion_reason',3,'Assuming every true reason explains a true assertion.'),
('Normal erythrocyte profile','Select the correct combination of adult RBC count, haemoglobin concentration and RBC lifespan.','concept',2,'Substituting WBC counts or confusing haemoglobin concentration and RBC lifespan.')])
level(A,'A3','Leucocyte identities and functions',['Formed Elements'],[
('Phagocytic pair','Select two circulating WBC types that engulf foreign organisms.','concept',2,'Including eosinophils or lymphocytes in the NCERT phagocytic pair.'),
('Basophil secretions','Infer a WBC from its secreted inflammatory mediators.','concept',2,'Assigning histamine and heparin to eosinophils.'),
('WBC function matching','Match granulocyte/agranulocyte types with their characteristic roles.','match',3,'Interchanging allergy, immunity and phagocytosis.')])
level(A,'A4','Platelets and tissue fluid',['Formed Elements','Lymph (Tissue Fluid)'],[
('Platelet origin and deficit','Connect megakaryocyte fragments with defective haemostasis.','concept',2,'Treating platelets as intact leucocytes.'),
('Tissue fluid and return','Identify the route that returns interstitial fluid to blood.','concept',2,'Sending lymph into arteries or treating it as protein-rich whole blood.'),
('Lymph transport statements','Evaluate tissue-fluid composition, lymphocytes and intestinal fat transport.','statements',3,'Putting fats in portal blood or RBCs in normal lymph.')])
B=model('B','ABO, Rh and coagulation','Owner model B: antigen-antibody compatibility, sensitisation and the clotting cascade.')
level(B,'B1','ABO identification',['Blood Groups','ABO grouping'],[
('Infer ABO phenotype','Infer the group from RBC antigen and plasma antibody findings.','concept',2,'Placing antibodies on RBCs.'),
('Group O profile','Identify the correct antigen-antibody combination for group O.','concept',2,'Interpreting absence of A/B antigens as absence of antibodies.'),
('Basis of grouping','Distinguish surface antigens from soluble antibodies and Rh grouping.','concept',1,'Using plasma antibodies as the direct ABO surface marker.')])
level(B,'B2','ABO compatibility',['ABO grouping'],[
('Compatible donor erythrocytes','Select the ABO red-cell donor compatible with two specified recipient groups; ignore Rh explicitly.','concept',3,'Reversing donor and recipient compatibility.'),
('Recipient assertion-reason','Assertion-reason about AB recipient compatibility and plasma antibodies, restricted to ABO red-cell compatibility.','assertion_reason',3,'Believing AB plasma contains anti-A and anti-B.'),
('Agglutination mechanism','Identify the incompatible antigen-antibody interaction in an ABO red-cell transfusion.','concept',3,'Confusing donor antibodies with recipient antibodies.')])
level(B,'B3','Rh grouping and foetal risk',['Blood Groups','Rh grouping'],[
('Rh antigen','Infer Rh status from the presence or absence of the erythrocyte antigen.','concept',1,'Assuming Rh-negative people lack RBCs.'),
('Sensitisation and later pregnancy','Assertion-reason on an already sensitised Rh-negative mother and an Rh-positive foetus.','assertion_reason',3,'Treating maternal and foetal Rh positivity as the risk combination.'),
('Preventing sensitisation','Identify the recipient and purpose of passive anti-Rh prophylaxis after delivery.','concept',3,'Giving anti-Rh to the infant or inducing maternal antibody formation.')])
level(B,'B4','Coagulation mechanism',['Coagulation of Blood'],[
('Cascade substrates','Complete the ordered prothrombin/thrombin and fibrinogen/fibrin conversions.','concept',2,'Swapping the enzyme and substrate.'),
('Calcium and anticoagulation','Infer why removing available calcium inhibits normal clot formation.','concept',3,'Confusing calcium with haemoglobin iron.'),
('Initiation at injury','Identify the clotting contribution of platelets and damaged tissues.','concept',2,'Attributing initiation to erythrocyte haemoglobin.')])
Cmod=model('C','Heart structure and intrinsic excitation','Owner model C: circulatory types, chamber partitions, valves and nodal muscle.')
level(Cmod,'C1','Comparative circulation',['Circulatory Pathways','Human Circulatory System'],[
('Open versus closed','Choose the circulatory arrangement allowing precise organ blood-flow regulation.','concept',2,'Calling a system open because the heart has openings.'),
('Single circulation','Infer the animal group from a heart-to-gills-to-body route.','concept',2,'Equating a two-chambered heart with double circulation.'),
('Chamber comparisons','Evaluate fish, amphibian and crocodilian chamber and mixing statements.','statements',3,'Applying the usual reptile condition to crocodiles.')])
level(Cmod,'C2','Heart wall and partitions',['Human Circulatory System'],[
('Origin and protection','Pair mesodermal origin with the fluid-containing protective sac.','concept',1,'Confusing pericardium with endocardium.'),
('Septa','Identify the partition between paired atria or ventricles.','concept',2,'Confusing an interchamber septum with an AV valve.'),
('Muscular walls','Relate ventricular wall thickness to pumping work.','concept',3,'Assuming atria need thicker walls because they contract first.')])
level(Cmod,'C3','Valves and flow direction',['Human Circulatory System','Cardiac Cycle'],[
('Atrioventricular valve','Infer the valve crossed on a named atrium-to-ventricle route.','concept',2,'Swapping right tricuspid and left mitral valves.'),
('Valve incompetence','Infer the chamber receiving backflow through an incompetent right AV valve.','concept',3,'Sending right-ventricular regurgitation to the left atrium.'),
('Semilunar function','Identify the valve preventing arterial backflow into a relaxed ventricle.','concept',2,'Choosing an AV valve for arterial backflow.')])
level(Cmod,'C4','Nodal tissue and conduction',['Human Circulatory System','Regulation of Cardiac Activity'],[
('SAN location','Locate the tissue initiating a normal heartbeat.','concept',1,'Confusing SAN and AVN positions.'),
('Pacemaker assertion-reason','Contrast intrinsic muscle excitation with neural initiation using the SAN frequency advantage.','assertion_reason',3,'Calling the heart neurogenic.'),
('Conduction sequence','Order nodal and conducting muscle structures from atria to ventricles.','concept',3,'Calling the AV bundle a nerve or putting Purkinje fibres before AVN.')])
D=model('D','Cardiac cycle, output and ECG','Owner model D: mechanical cycle, valve sounds, pump volumes and electrical traces.')
level(D,'D1','Cardiac phases and sounds',['Cardiac Cycle'],[
('Joint diastole','Infer chamber and valve states during passive ventricular filling.','concept',2,'Opening semilunar valves during joint diastole.'),
('Pressure-driven sequence','Given the early rise in ventricular pressure infer successive valve events.','concept',3,'Equating AV closure with immediate arterial ejection.'),
('Heart sound sequence','Pair successive sounds with the valve groups closing.','concept',2,'Swapping AV and semilunar closure.')])
level(D,'D2','Stroke volume and cardiac output',['Cardiac Cycle'],[
('Volume definitions','Distinguish one-ventricle per-beat stroke volume from per-minute cardiac output.','concept',2,'Adding the outputs of both ventricles.'),
('Compute cardiac output','Given rate and volume per beat calculate one ventricle’s minute output.','numerical',2,'Doubling output or missing mL to L conversion.',['CO = HR × SV']),
('Infer stroke volume','Given cardiac output and rate calculate volume per beat.','numerical',3,'Multiplying instead of dividing or failing unit conversion.',['SV = CO/HR'])])
level(D,'D3','ECG waves',['Electrocardiogram (ECG)'],[
('P wave on trace','From a letter-labelled normal ECG identify the electrical event at P.','graph',2,'Confusing electrical excitation with ventricular contraction.'),
('QRS complex','Interpret QRS as the event initiating ventricular contraction.','concept',2,'Reading QRS as repolarisation.'),
('T wave endpoint','Relate ventricular recovery to the end of systole.','concept',2,'Treating T as the start of ventricular excitation.')])
level(D,'D4','ECG measurement and meaning',['Electrocardiogram (ECG)','Cardiac Cycle'],[
('Count QRS complexes','Given the count in a specified window compute heart rate.','numerical',2,'Counting all P, QRS and T deflections as separate beats.',['HR = 60 × count/time']),
('Standard lead positions','Identify the three attachment sites specified by the NCERT standard ECG setup.','concept',1,'Replacing the left ankle with the right ankle or chest.'),
('Rate and cycle duration','Infer the qualitative change in cycle duration when heart rate changes.','concept',3,'Treating rate and period as directly proportional.',['T = 60/HR'])])
E=model('E','Vessels, circuits, regulation and disorders','Owner model E: vascular routes, autonomic moderation and textbook circulatory disorders.')
level(E,'E1','Special circulatory routes',['Double Circulation'],[
('Pulmonary route','Select the correct ventricular-to-atrial route through the lungs.','concept',2,'Returning pulmonary veins to the right atrium.'),
('Hepatic portal route','Identify the vessel carrying absorbed water-soluble nutrients to liver first.','concept',2,'Confusing hepatic vein and portal vein.'),
('Coronary supply','Identify the vascular supply dedicated to cardiac musculature.','concept',1,'Assuming chamber blood directly supplies the whole myocardium.')])
level(E,'E2','Vessel structure and pressure',['Double Circulation','Structure of Blood Vessels'],[
('Artery versus vein','Distinguish vessels by direction relative to heart despite pulmonary oxygenation exceptions.','concept',2,'Defining all arteries as oxygenated.'),
('Vessel wall layers','Identify smooth muscle and elastic fibres in the tunica media.','concept',2,'Interchanging intima, media and externa.'),
('Pressure and backflow','Relate thin-walled low-pressure venous return to the role of valves.','concept',3,'Confusing valves with sources of pumping pressure.')])
level(E,'E3','Cardiac regulation',['Regulation of Cardiac Activity'],[
('Sympathetic moderation','Infer rate, contractile force and output changes after sympathetic stimulation.','concept',2,'Assigning parasympathetic effects to sympathetic nerves.'),
('Parasympathetic assertion-reason','Assertion-reason contrasting cardiac slowing with a false statement about the medullary centre.','assertion_reason',3,'Putting the neural cardiac centre in the cerebellum.'),
('Adrenal influence','Identify the endocrine source that increases cardiac output.','concept',2,'Confusing adrenal medulla and adrenal cortex.')])
level(E,'E4','Circulatory disorders',['Disorders of Circulatory System'],[
('Blood pressure interpretation','Interpret systolic/diastolic readings using the chapter’s textbook definition, not contemporary clinical advice.','concept',2,'Reversing systolic and diastolic or treating one reading as persistent hypertension.'),
('CAD and angina','Choose the incorrect association of coronary deposition, oxygen shortage and pain.','concept',3,'Assigning angina to inadequate oxygen in brain rather than myocardium.'),
('Failure, infarction and arrest','Distinguish ineffective pumping with continuing beats from arrest and sudden muscle damage.','concept',3,'Calling every pumping failure cardiac arrest.')])
# Exact mapping of all numbered supplied references; extensions retain the closest chapter principle,
# explicitly labelled rather than silently imported as new syllabus content.
aakash=['A1.2','A4.1','A2.3','A2.1','A3.1','A3.3','A3.1','A3.1','A4.1','B4.3','B1.1','B2.1','B3.2','B4.3','B4.1','B4.1','A3.2','A4.2','C2.1','C1.3','D4.1','D2.2','E2.1','E1.1','D4.3','E1.1','E1.2','E1.3','E2.2','E2.2','E3.2','A3.3','A3.1','B1.2','B4.1','A2.2','B2.2','B1.1','A4.2','A4.3','A4.2','A4.3','C1.1','C4.1','D3.3','D1.3','A4.2','C2.2','D1.1','D4.3','C3.2','E1.2','E2.2','C1.1','E1.1','E1.1','E1.2','E3.1','D1.3','E4.3','E4.2','C3.1','A1.1','E1.2','A2.2','A4.1','A1.2','E2.3','E1.2','C2.3','A1.3','D1.2','A2.1','B1.1','E3.2','B2.2','D3.1','E1.1','E4.3','B2.1','A2.1','B2.1','E2.1','C4.3','A1.1','E4.1','D3.2','A2.3','C3.2','E2.3','A2.3','B1.2','A4.2','A2.2','D3.1','A1.1','A3.1','A3.2','A2.3','E2.3','E4.3','A1.1','A2.2','A1.2','A2.3','A2.1','B4.3','A4.2','E1.1','C2.3','C3.2','C4.1','C4.3','C4.3','C4.1','C4.1','C4.2','D1.3','D1.1','D4.2','D3.3','E2.2','E2.2','E2.3','E2.3','E4.1','E1.1','E4.2','C1.1','C1.3','D1.2','E3.1','C4.3','D1.1','D1.3','E1.2','C2.3','E3.2','E3.1','C2.1','D1.2']
assert len(aakash)==141
cycles={
'pyq_aiims_pyq':['A2.2','A1.1','B2.2','B3.3','B4.2','C3.2','C4.2','C4.3','D4.1','E3.2','E4.2','E1.2','E4.3'],
'pyq_aipmt_pyq':['A2.1','A1.2','B2.2','B4.2','C4.1','C3.1','D1.3','D2.1','D3.3','E1.1','E3.1','E4.1'],
'pyq_neet_pyq':['A1.1','A3.2','A4.1','B2.2','B3.2','B4.1','C3.1','C4.2','D2.2','D1.3','D3.2','E1.2','E3.2','E4.2','E4.2']}
anchors=['A1.3','A1.1','A1.2','A2.3','A3.1','A3.2','A4.1','A2.1','A4.3','B2.2','B2.1','B3.2','B3.3','B4.1','B4.2','B4.1','A4.1','B3.1','C1.1','C1.2','C1.3','C3.1','C3.1','C3.2','C4.1','C4.2','C4.3','D4.3','D1.1','D2.1','D2.2','D1.3','D1.3','D3.1','D3.2','D3.3','E1.2','E1.3','E3.2','E3.1','E3.2','E4.1','E4.2','E4.2','E4.3']
ext={3,5,7,8,29,30,32,33,36,40,46,47,48,51,54,55,57,59,65,69,70,73,74,78,79,87,88,89,94,99,100,101,103,105,106,108,109,110,111,114,115,119,121,124,125,127,128,130,131,132,133,134,137,138,139,140,141}
refmap=[]
for src in json.loads((P/'refs/sources.json').read_text()):
 text=(P/'refs'/src['file']).read_text()
 for match in re.finditer(r'^\[([^\]]+)\]',text,re.M):
  ref=match.group(1); label,n=ref.split(':');n=int(n)
  v=aakash[n-1] if label=='aakash' else anchors[n-1] if label=='pyq_curated_anchors' else cycles[label][(n-1)%len(cycles[label])]
  note='Same examined principle: '+variants[v]['name']+'.'
  if label=='aakash' and n in ext: note+=' Reference extension/cross-chapter or questionable extraction: map by underlying principle; the new item stays within NCERT chapter scope.'
  if label=='pyq_aiims_pyq': note+=' Mechanistic/clinical detail is retained only to the extent supported by the textbook.'
  variants[v]['refs'].append(ref);refmap.append({'ref':ref,'variant':v,'note':note})
tree={'models':models,'reference_map':refmap,'uncovered_subtopics':[]}
(P/'pattern_tree.json').write_text(json.dumps(tree,ensure_ascii=False,indent=2)+'\n')
print(len(variants),'variants;',len(refmap),'references')
