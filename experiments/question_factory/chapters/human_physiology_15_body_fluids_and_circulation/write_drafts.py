"""Authored original set 1. Numerical keys are selected by the wordless solver."""
import json,sys
from pathlib import Path
P=Path(__file__).parent
# Resolve the shared solver from the experiments directory.
sys.path.insert(0,str(P.parents[2]/'wordless'))
from wsp.cli import check
T=json.loads((P/'pattern_tree.json').read_text())
V={v['code']:v for m in T['models'] for l in m['levels'] for v in l['variants']}
items={}
AR=['Both A and R are true and R is the correct explanation of A','Both A and R are true but R is not the correct explanation of A','A is true but R is false','A is false but R is true']
def add(code,q,opts,facts,wrong,remember,method=None,figure=None):
 v=V[code]; assert len(opts)==4 and len(wrong)==3
 # Rotate ordinary options to vary the authored keys. Assertion-reason stays in standard order.
 n=sum(ord(c) for c in code)%4
 order=list(range(4));order=order[n:]+order[:n]
 answer=order.index(0)+1
 dist0=dict(zip((1,2,3),wrong))
 final=[opts[i] for i in order]
 result=facts[-1]
 it={'variant':code,'question':q,'options':final,'answer':answer,'nature':v['nature'],'difficulty':v['difficulty'],'figure':figure,'explanation':facts+[opts[0]],'distractors':{str(j+1):dist0[i] for j,i in enumerate(order) if i!=0},'chunk_ids':v['chunk_ids'],'plan':None,
 'solution':{'title':v['name'],'ask':'Determine '+v['name'].lower()+'.','plan':method or 'Use the relevant textbook distinction, then apply it to the given case.','steps':[{'title':'Recall the principle','lines':[facts[0]]},{'title':'Apply it','lines':facts[1:]+([opts[0]] if not result.endswith(opts[0]) else [])}],'mistake':v['common_mistakes'][0],'remember':remember}}
 items[code]=it
 return it
def ar(code,A,R,key,facts,remember):
 v=V[code]
 common={1:'The explanatory link is required as well as two true statements.',2:'Two true statements need not have an explanatory relationship.',3:'The assertion is true; assess the reason separately.',4:'The assertion is false; the reason is true.'}
 it=add(code,'Assertion (A): '+A+'\nReason (R): '+R,[AR[key-1]]+[x for i,x in enumerate(AR,1) if i!=key],facts,['placeholder']*3,remember,'Judge each statement independently, then test whether the reason explains the assertion.')
 it['options']=AR.copy();it['answer']=key
 it['distractors']={str(i):common[i]+' '+(' '.join(facts)) for i in range(1,5) if i!=key}
 # Keep each distractor concise and specific to the truth pattern.
 if key==1:
  ds={2:'The reason supplies the causal explanation, rather than merely an associated fact.',3:'The reason is true and supplies the stated mechanism.',4:'The assertion is true in the stated conditions.'}
 elif key==2:
  ds={1:'The reason is true but does not explain the structural feature in the assertion.',3:'The reason is also true.',4:'The assertion is also true.'}
 elif key==3:
  ds={1:'The reason is false, so the two statements cannot both be true.',2:'The reason is false rather than an unrelated true fact.',4:'The assertion is true and the reason is false, reversing this truth pattern.'}
 else:
  ds={1:'The assertion is false, although the reason is true.',2:'The assertion is false, so both statements cannot be true.',3:'The assertion is false and the reason is true, reversing this truth pattern.'}
 it['distractors']={str(i):s for i,s in ds.items()}
 it['explanation']=facts+[AR[key-1]]
 it['solution']['steps'][1]['lines']=facts[1:]+[AR[key-1]]
 return it

def quantity(id,unit,role,value=None,quote=None,symbol=None):
 d={'id':id,'symbol':symbol or id,'unit':unit,'role':role}
 if value is not None:d['value']=str(value)
 if quote is not None:d['quote']=quote
 return d

def numerical(code,q,quantities,equation,find,values,unit,display_unit,wrong,remember):
 v=V[code]
 plan={'schema':'wsp-1','id':code,'subject':'biology','question':q,'unit_mode':'si','quantities':quantities,'steps':[{'find':find,'equation':equation}],'figure':None,'options':[{'label':a,'value':str(x),'unit':unit} for a,x in zip('abcd',values)],'answer_for_options':find}
 r=check(plan);rep=r.report()
 if not rep['ok']:raise ValueError((code,rep))
 chosen='abcd'.index(r.model['chosen'])
 opts=[str(x)+' '+display_unit for x in values]
 correct=opts[chosen];wrongopts=[o for i,o in enumerate(opts) if i!=chosen]
 answer=rep['answers'][find]
 print('Solver:',code,answer,r.model['chosen'])
 it=add(code,q,[correct]+wrongopts,[v['formulas'][0]+'.',f"Substitution gives {answer['value']:g} {display_unit}."],wrong,remember,'Identify the given quantities and solve the defining relation in consistent units.')
 # Use the wordless program's checked quantities and options in the authored order.
 bytext={o:p for o,p in zip(opts,plan['options'])}
 plan['options']=[dict(bytext[o],label=a) for a,o in zip('abcd',it['options'])]
 it['plan']=plan
 return it

add('A1.1','Reduced plasma protein concentration disturbs osmotic balance chiefly through loss of which protein?',
 ['Albumin','Fibrinogen','Globulin','Prothrombin'],
 ['Albumins help maintain the osmotic balance of blood.','Loss of albumin therefore most directly disturbs this function.'],
 ['Fibrinogen is the soluble precursor of fibrin in clotting.','Globulins are primarily involved in defence.','Prothrombin is an inactive precursor of the clotting enzyme thrombin.'],
 'Albumin supports osmotic balance; globulins support defence; fibrinogen supports clotting.',method='Match the affected function to the principal plasma protein responsible for it.')
add('A1.2','After blood clots, the remaining fluid retains antibodies but lacks clotting factors. It is called',
 ['Serum','Plasma','Lymph','Interstitial fluid'],
 ['Plasma contains inactive clotting factors as well as other dissolved components.','The fluid obtained after clotting is plasma depleted of clotting factors.'],
 ['Plasma still contains the factors required for clotting.','Lymph is tissue fluid collected by lymphatic vessels.','Interstitial fluid occupies spaces between tissue cells rather than forming by blood clotting.'],
 'Serum is plasma without clotting factors.')
numerical('A1.3','A 40 mL blood sample contains 55% plasma by volume. What is its plasma volume?',
 [quantity('V','mL','given','40','40 mL'),quantity('f','%','given','55','55%'),quantity('Vp','mL','find',quote='plasma volume')],
 'Vp = V*f','Vp',['18','22','40','55'],'mL','mL',
 ['This uses the complementary formed-element percentage.','This treats the entire blood sample as plasma.','This mistakes a percentage for a volume.'],
 'A component volume equals the total volume multiplied by its volume fraction.')
add('A2.1','Which pair correctly gives the adult RBC production site followed by its principal destruction site?',
 ['Red bone marrow; spleen','Spleen; red bone marrow','Yellow bone marrow; liver','Liver; yellow bone marrow'],
 ['Adult erythrocytes are formed in red bone marrow.','After an average lifespan of 120 days, worn-out erythrocytes are destroyed mainly in the spleen, commonly called their graveyard.'],
 ['This reverses the adult production and destruction sites.','Adult erythropoiesis occurs in red, rather than yellow, marrow.','The liver is not the normal principal adult production site, and yellow marrow is not the RBC graveyard.'],
 'Adult RBCs are formed in red marrow and removed chiefly by the spleen.')
ar('A2.2','Mature human erythrocytes lack a nucleus.','Erythrocytes contain haemoglobin that transports respiratory gases.',2,
 ['Mature human erythrocytes are enucleated, and their haemoglobin transports respiratory gases.','The presence of haemoglobin describes a function but does not by itself explain loss of the nucleus.'],
 'A true functional fact need not explain a true structural fact.')
add('A2.3','Which profile correctly combines erythrocyte count, haemoglobin concentration and erythrocyte lifespan in a healthy adult man?',
 ['RBCs: 5–5.5 million mm⁻³; haemoglobin: 12–16 g per 100 mL; lifespan: 120 days','RBCs: 6000–8000 mm⁻³; haemoglobin: 12–16 g per 100 mL; lifespan: 120 days','RBCs: 5–5.5 million mm⁻³; haemoglobin: 5–6 g per 100 mL; lifespan: 120 days','RBCs: 5–5.5 million mm⁻³; haemoglobin: 12–16 g per 100 mL; lifespan: 30 days'],
 ['NCERT gives about 5–5.5 million RBCs mm⁻³ and 12–16 g haemoglobin per 100 mL in a healthy adult man.','Erythrocytes have an average lifespan of 120 days; their iron-containing haemoglobin transports respiratory gases.'],
 ['The quoted cell count belongs to leucocytes rather than erythrocytes.','This haemoglobin concentration is below the textbook normal range.','The textbook average erythrocyte lifespan is 120 days rather than 30 days.'],
 'Keep cell counts per mm³ separate from haemoglobin mass per 100 mL.',method='Check cell count, haemoglobin concentration and lifespan independently against the textbook ranges.')
add('A3.1','Which pair contains one granulocyte and one agranulocyte that actively engulf foreign organisms in blood?',
 ['Neutrophil and monocyte','Eosinophil and lymphocyte','Basophil and monocyte','Neutrophil and lymphocyte'],
 ['Neutrophils are phagocytic granulocytes; monocytes are phagocytic agranulocytes.','Both engulf and destroy foreign organisms entering the body.'],
 ['Lymphocytes mediate immune responses, and eosinophils are associated especially with allergy and resistance to infection.','Basophils release inflammatory mediators rather than forming the textbook phagocytic pair.','Lymphocytes are agranulocytes but are not the phagocytic partner specified here.'],
 'The NCERT phagocytic blood-cell pair is neutrophils and monocytes.')
add('A3.2','A rare granulocyte releases serotonin along with histamine and heparin. Which cell is it?',
 ['Basophil','Eosinophil','Neutrophil','Monocyte'],
 ['Basophils are the least abundant leucocytes in normal human blood.','Their secretions include histamine, serotonin and heparin, linking them to inflammatory reactions.'],
 ['Eosinophils are associated with allergic reactions but do not have this characteristic secretion profile.','Neutrophils are abundant phagocytes, not the least abundant secretory granulocytes.','Monocytes are agranulocytes and are phagocytic.'],
 'Basophils release histamine, serotonin and heparin.')
add('A3.3','Match the leucocytes with their characteristic roles.\nP. Eosinophils\nQ. B and T lymphocytes\nR. Neutrophils\nS. Basophils\n1. Phagocytosis\n2. Histamine release\n3. Allergic reactions\n4. Immune responses',
 ['P-3, Q-4, R-1, S-2','P-2, Q-4, R-1, S-3','P-3, Q-1, R-4, S-2','P-1, Q-3, R-2, S-4'],
 ['Eosinophils are associated with allergy, and B and T lymphocytes mediate immune responses.','Neutrophils carry out phagocytosis, whereas basophils release histamine.'],
 ['This swaps eosinophil allergy associations with basophil histamine secretion.','This swaps lymphocyte immunity with neutrophil phagocytosis.','This assigns phagocytosis, allergy, histamine and immunity to the wrong cells.'],
 'Distinguish a cell’s hallmark role from the broader fact that leucocytes participate in defence.',method='Match the distinctive function of each cell before comparing the complete combinations.')
add('A4.1','Loss of megakaryocyte-derived fragments most directly impairs which blood function?',
 ['Coagulation','Oxygen transport','Antibody-mediated defence','Osmotic balance'],
 ['Megakaryocytes produce platelets, which are cell fragments in blood.','Platelets release factors involved in clotting, so their loss can cause excessive bleeding.'],
 ['Erythrocyte haemoglobin is chiefly responsible for oxygen transport.','Lymphocytes and antibodies mediate this defence rather than platelet fragments.','Albumins, rather than platelets, chiefly maintain plasma osmotic balance.'],
 'A low platelet count can cause clotting disorders and excessive blood loss.')
add('A4.2','Excess interstitial fluid returns to the bloodstream mainly through which pathway?',
 ['Lymphatic vessels → major veins','Lymphatic vessels → major arteries','Tissue spaces → aorta','Tissue spaces → hepatic portal vein'],
 ['Lymphatic vessels collect interstitial fluid from tissue spaces.','The lymphatic system drains the collected fluid back into major veins.'],
 ['Lymph rejoins the venous rather than arterial side of the circulation.','The aorta carries blood away from the heart and does not directly collect tissue fluid.','The hepatic portal vein carries blood from the digestive tract to the liver, not general tissue-fluid drainage.'],
 'Lymphatic drainage returns tissue fluid to major veins.')
add('A4.3','Which statements about lymph are correct?\nI. It contains specialised lymphocytes.\nII. Lacteals carry absorbed intestinal fats.\nIII. Large plasma proteins freely leave capillaries in the same proportion as water.',
 ['I and II only','II and III only','I and III only','I, II and III'],
 ['Lymph contains specialised lymphocytes and transports fats absorbed into intestinal lacteals.','Large plasma proteins largely remain in blood capillaries, so the third statement is false.'],
 ['This includes free filtration of large proteins and excludes the true lymphocyte statement.','This accepts unrestricted loss of large proteins and rejects the true lacteal function.','The claim about large proteins freely following water is false.'],
 'Lymph transports intestinal fats and contains lymphocytes; tissue fluid has fewer large proteins than plasma.',method='Check each statement against lymph composition and capillary filtration.')

add('B1.1','Erythrocytes bear only B antigen, while plasma contains anti-A antibodies. Identify the ABO group.',
 ['B','A','AB','O'],
 ['ABO grouping uses A and B surface antigens on erythrocytes.','B antigen with anti-A in plasma is the characteristic profile of group B.'],
 ['Group A has A antigen and anti-B antibodies.','Group AB has both antigens and neither anti-A nor anti-B in plasma.','Group O has neither antigen and has both anti-A and anti-B antibodies.'],
 'The naturally occurring ABO antibody targets the A or B antigen absent from one’s own RBCs.')
add('B1.2','Which ABO profile belongs to an individual whose erythrocytes are group O?',
 ['Neither A nor B antigen; anti-A and anti-B in plasma','A antigen; anti-B in plasma','B antigen; anti-A in plasma','A and B antigens; neither antibody in plasma'],
 ['Group O erythrocytes lack both A and B surface antigens.','Their plasma normally contains both anti-A and anti-B antibodies.'],
 ['This is the profile of group A.','This is the profile of group B.','This is the profile of group AB.'],
 'Group O lacks A/B antigens, not A/B antibodies.')
add('B1.3','ABO classification directly identifies the presence or absence of which components on erythrocytes?',
 ['A and B antigens','Anti-A and anti-B antibodies','Albumin and globulin','Rh antigen and fibrinogen'],
 ['ABO typing is based on two erythrocyte surface antigens, A and B.','Anti-A and anti-B are plasma antibodies, while Rh is a separate grouping antigen.'],
 ['These are antibodies in plasma rather than the A/B surface antigens.','These are plasma proteins rather than the ABO erythrocyte markers.','Rh belongs to another grouping system, and fibrinogen is a clotting protein in plasma.'],
 'ABO antigens are on RBCs; ABO antibodies are in plasma.')
add('B2.1','Ignoring Rh, which ABO group can donate red cells to both group A and group B recipients?',
 ['O','B','AB','A'],
 ['Group A plasma has anti-B and group B plasma has anti-A; a shared red-cell donor must lack both antigens.','Group O red cells lack both antigens, so they are compatible with both recipients in this ABO-only comparison.'],
 ['Group B donor red cells carry B antigen, which is attacked by anti-B in the group A recipient.','Group AB red cells carry both antigens and are incompatible with these recipients.','Group A donor red cells carry A antigen, which is attacked by anti-A in the group B recipient.'],
 'For red-cell compatibility compare donor RBC antigens with recipient plasma antibodies.',method='Test donor RBC surface antigens against the recipient’s plasma antibodies.')
ar('B2.2','Within ABO red-cell compatibility, group AB can receive red cells from every ABO group.','Group AB plasma normally contains neither anti-A nor anti-B.',1,
 ['Recipient plasma antibodies can attack matching antigens on donor erythrocytes.','Group AB lacks both relevant antibodies, explaining its ABO red-cell recipient compatibility.'],
 'The ABO universal-recipient rule concerns recipient antibodies and donor red cells.')
add('B2.3','Group A red cells enter a group B recipient. Which interaction causes ABO agglutination?',
 ['Donor A antigen with recipient anti-A','Donor A antigen with recipient anti-B','Donor B antigen with recipient anti-A','Donor anti-A with recipient A antigen'],
 ['Group A donor erythrocytes have A antigen, while group B recipient plasma has anti-A.','Anti-A recognises the donor A antigen and causes red-cell clumping.'],
 ['Anti-B does not recognise A antigen, and is not the normal group B recipient antibody.','The group A donor cells do not carry B antigen.','This reverses the compartments and ABO profiles: group A donor cells carry A antigen, not anti-A.'],
 'Agglutination requires an antibody to meet its matching antigen.',method='Identify donor erythrocyte antigen and recipient plasma antibody separately.')
add('B3.1','Human erythrocytes lack Rh antigen. Which description of the individual is correct?',
 ['Rh-negative; anti-Rh may develop after Rh-positive blood exposure','Rh-positive; anti-Rh is always present naturally','Rh-negative; both ABO antigens must also be absent','Rh-positive; ABO group must be AB'],
 ['Rh status depends on the presence or absence of Rh antigen on erythrocytes.','Absence makes the individual Rh-negative; exposure to Rh-positive blood can induce anti-Rh antibodies.'],
 ['Rh-positive individuals have the antigen, and anti-Rh is not a naturally universal plasma antibody.','Rh and ABO are separate systems, so absence of Rh does not require absence of A/B antigens.','Neither Rh positivity nor group AB follows from absence of Rh antigen.'],
 'Rh-negative refers to absence of the Rh antigen, not absence of all RBC antigens.')
ar('B3.2','An already sensitised Rh-negative mother can endanger an Rh-positive foetus.','Maternal anti-Rh antibodies can cross to the foetus and destroy its erythrocytes.',1,
 ['Prior sensitisation allows an Rh-negative mother to form antibodies against Rh antigen.','Those antibodies can reach an Rh-positive foetus and cause haemolysis, explaining the foetal risk.'],
 'Rh incompatibility risk depends on maternal sensitisation and an Rh-positive foetus.')
add('B3.3','After a first Rh-positive delivery, anti-Rh prophylaxis is given to an unsensitised Rh-negative mother to',
 ['Prevent her active sensitisation to Rh antigen','Induce her active production of anti-Rh','Remove Rh antigen from the infant’s erythrocytes permanently','Change the infant’s ABO group'],
 ['Small amounts of foetal Rh-positive blood may enter maternal circulation at delivery.','Passive anti-Rh prophylaxis prevents maternal sensitisation, reducing risk in later Rh-positive pregnancies.'],
 ['Inducing maternal anti-Rh formation would create the risk prophylaxis seeks to prevent.','Prophylaxis does not permanently change the infant’s genetically determined Rh type.','ABO type is unrelated to the preventive purpose of anti-Rh antibodies.'],
 'Anti-Rh prophylaxis is directed to the unsensitised Rh-negative mother, not to changing the infant’s blood group.')
add('B4.1','Which sequence correctly links activation of a plasma precursor with formation of the clot mesh?',
 ['Prothrombin → thrombin; fibrinogen → fibrin','Thrombin → prothrombin; fibrinogen → fibrin','Prothrombin → thrombin; fibrin → fibrinogen','Fibrinogen → thrombin; prothrombin → fibrin'],
 ['The clotting cascade converts inactive prothrombin into thrombin.','Thrombin converts soluble fibrinogen into insoluble fibrin threads that form the clot mesh.'],
 ['This reverses prothrombin activation.','This reverses formation of fibrin from fibrinogen.','This mixes the enzyme precursor with the structural clot precursor.'],
 'Prothrombin supplies thrombin; fibrinogen supplies fibrin.')
add('B4.2','Citrate binds available calcium in a blood sample. Which process is directly inhibited?',
 ['Normal coagulation cascade','Haemoglobin synthesis in mature erythrocytes','ABO antigen recognition','Transport of nutrients by plasma'],
 ['Calcium ions are essential for important steps in normal blood coagulation.','Binding available calcium interferes with clotting rather than directly removing antigens or plasma nutrients.'],
 ['Mature erythrocytes do not synthesise new haemoglobin; calcium removal targets coagulation here.','ABO antigen-antibody recognition does not depend on the calcium-dependent clotting cascade.','Plasma can still carry dissolved nutrients without undergoing coagulation.'],
 'Calcium removal is a means of preventing normal clotting.')
add('B4.3','At a damaged vessel, platelets and injured tissues chiefly initiate coagulation by releasing',
 ['Factors that activate the clotting cascade','Haemoglobin that forms fibrin threads','Albumin that converts directly into fibrin','Antibodies that convert fibrin into fibrinogen'],
 ['Injury stimulates platelets and local tissues to release factors that initiate linked enzymatic reactions.','The cascade generates thrombin, which converts fibrinogen to the fibrin mesh.'],
 ['Haemoglobin carries respiratory gases and is not the source of fibrin.','Albumin maintains osmotic balance and is not the structural precursor of fibrin.','Antibodies do not reverse fibrin formation to initiate clotting.'],
 'Clotting starts through activating factors; its mesh is formed from fibrinogen-derived fibrin.')

add('C1.1','Which arrangement permits more precise regulation of blood flow to individual organs?',
 ['Blood confined to a closed vessel network','Blood discharged into open body sinuses','Blood bathing organs directly in the haemocoel','Blood leaving vessels to fill body cavities'],
 ['In a closed circulatory system blood remains within a branching vessel network.','This arrangement permits more precise control of flow to different organs than an open system.'],
 ['Open sinuses characterise open circulation, where organ-specific flow is less precisely regulated.','Direct bathing of organs in haemocoel fluid describes open circulation.','Normal discharge into body cavities is a feature of an open rather than closed system.'],
 'Closed circulation keeps blood inside vessels and permits more precise flow regulation.')
add('C1.2','Blood flows heart → gills → body tissues → heart without an intervening heart passage. This pattern occurs in',
 ['Fishes','Amphibians','Birds','Mammals'],
 ['In single circulation blood passes through the heart once during a complete circuit.','Fishes pump deoxygenated blood to gills, then oxygenated blood goes directly to body tissues.'],
 ['Amphibians have incomplete double circulation rather than the fish pattern.','Birds have separate pulmonary and systemic circuits through a four-chambered heart.','Mammals have complete double circulation, returning oxygenated pulmonary blood to the heart first.'],
 'Fish circulation links heart, gills and tissues in a single circuit.')
add('C1.3','Which statements follow the NCERT comparison of vertebrate hearts?\nI. A fish has one atrium and one ventricle.\nII. A frog has two atria and one ventricle.\nIII. A crocodile has a three-chambered heart with a single ventricle.',
 ['I and II only','I and III only','II and III only','I, II and III'],
 ['Fishes have two chambers, while amphibians such as frogs have three.','Crocodiles are the reptilian exception with four chambers, so the third statement is false.'],
 ['This accepts the false crocodile statement and excludes the true frog statement.','This accepts the false crocodile statement and excludes the true fish statement.','Crocodiles have two atria and two ventricles rather than a single ventricle.'],
 'Crocodiles, birds and mammals have four-chambered hearts.',method='Count atria and ventricles separately and remember the crocodilian exception.')
add('C2.1','Which combination correctly describes the embryonic origin and fluid-containing protective covering of the human heart?',
 ['Mesoderm; pericardium','Ectoderm; pericardium','Mesoderm; endocardium','Endoderm; pleura'],
 ['The heart is derived from mesoderm and lies between the lungs.','A double-walled pericardial sac encloses protective pericardial fluid around it.'],
 ['The covering is correct, but the heart is mesodermal rather than ectodermal.','Endocardium is an inner lining, not the outer fluid-containing protective sac.','The heart is mesodermal, and pleura is associated with the lungs.'],
 'The mesodermal heart is protected by the fluid-containing pericardium.')
add('C2.2','Which partition separates the two ventricles rather than the two atria in the human heart?',
 ['Thick muscular interventricular septum','Thin muscular interatrial septum','Fibrous atrioventricular septum','Bicuspid valve'],
 ['The interatrial septum separates the right and left atria.','The thicker interventricular septum separates the right and left ventricles.'],
 ['The interatrial septum separates atria, as its name indicates.','The atrioventricular septum separates atrial and ventricular regions on the same side.','The bicuspid valve guards the opening from left atrium to left ventricle.'],
 'Interatrial means between atria; interventricular means between ventricles.')
add('C2.3','Compared with atria, ventricular walls are thicker chiefly because ventricles must',
 ['Generate pressure to drive blood into arterial circuits','Receive blood returning through veins','Initiate each normal heartbeat','Collect oxygenated blood directly from the pulmonary veins'],
 ['Atria transfer blood into adjacent ventricles, whereas ventricles propel blood into the pulmonary or systemic circuit.','More powerful ventricular pumping requires thicker muscular walls.'],
 ['Venous blood returns to atria; receiving it does not explain thicker ventricular muscle.','The SAN in the right atrium normally initiates the heartbeat.','Pulmonary veins deliver blood to the left atrium; this is not the function that requires thick ventricular muscle.'],
 'Wall thickness reflects the pressure-generating work of a cardiac chamber.')
add('C3.1','Blood returning from the lungs crosses which valve when passing into the left ventricle?',
 ['Bicuspid valve','Tricuspid valve','Pulmonary semilunar valve','Aortic semilunar valve'],
 ['Pulmonary veins return blood from lungs to the left atrium.','The left atrioventricular opening is guarded by the bicuspid, or mitral, valve.'],
 ['The tricuspid valve lies between the right atrium and right ventricle.','The pulmonary semilunar valve guards outflow from the right ventricle.','The aortic semilunar valve guards outflow from the left ventricle, not its filling from the atrium.'],
 'Pulmonary veins → left atrium → mitral valve → left ventricle.')
add('C3.2','Tricuspid regurgitation during systole returns blood to which chamber and reduces forward flow into which vessel?',
 ['Right atrium; pulmonary artery','Right atrium; aorta','Left atrium; pulmonary artery','Left atrium; aorta'],
 ['The tricuspid valve normally prevents right-ventricular blood from returning to the right atrium.','Leakage diverts some right-ventricular ejection backward, reducing its forward flow into the pulmonary artery.'],
 ['The backflow chamber is correct, but the right ventricle ejects into the pulmonary artery rather than the aorta.','The tricuspid valve does not connect the right ventricle to the left atrium.','Both the left atrium and aortic outlet belong to the opposite side of this defect.'],
 'A faulty AV valve sends ventricular blood backward into the atrium on the same side.',method='Locate the faulty valve, then trace backward and forward routes from that ventricle.')
add('C3.3','Falling left-ventricular pressure after ejection would permit aortic backflow without closure of which valve?',
 ['Aortic semilunar valve','Bicuspid valve','Tricuspid valve','Pulmonary semilunar valve'],
 ['After left-ventricular ejection, aortic pressure can exceed pressure in the relaxing ventricle.','The aortic semilunar valve closes and prevents blood returning from the aorta into that ventricle.'],
 ['The bicuspid valve separates left atrium and ventricle rather than aorta and ventricle.','The tricuspid valve is the right atrioventricular valve.','The pulmonary semilunar valve protects the right-ventricular outlet, not the aortic outlet.'],
 'Each semilunar valve prevents arterial blood returning to its ventricle.')
add('C4.1','The normal cardiac impulse begins in nodal tissue situated at which location?',
 ['Upper right region of the right atrium','Lower left region of the right atrium','Upper region of the left atrium','Lower region of the left ventricle'],
 ['The sinoatrial node is the normal site initiating rhythmic cardiac activity.','It lies in the upper right region of the right atrium.'],
 ['This corresponds to the approximate location of the AVN rather than the SAN.','The normal pacemaker is in the right rather than left atrium.','The normal initiating node is atrial rather than in the left ventricle.'],
 'Locate SAN high in the right atrium and AVN lower near the AV septum.')
ar('C4.2','The normal heartbeat requires a fresh neural impulse to initiate every cycle.','SAN muscle generates spontaneous action potentials faster than other nodal regions.',4,
 ['Nodal cardiac muscle is autoexcitable, so the normal heartbeat originates intrinsically.','The SAN has the greatest spontaneous action-potential frequency and sets the pace; the neural-initiation assertion is false.'],
 'The human heart is myogenic; autonomic nerves moderate its intrinsic activity.')
add('C4.3','Which sequence carries a normal impulse from the pacemaker towards ventricular muscle?',
 ['SAN → AVN → AV bundle → Purkinje fibres','SAN → AV bundle → AVN → Purkinje fibres','AVN → SAN → Purkinje fibres → AV bundle','SAN → Purkinje fibres → AVN → AV bundle'],
 ['The SAN initiates the impulse, which reaches the AVN before entering the AV bundle.','Bundle branches lead into Purkinje fibres distributed through ventricular musculature.'],
 ['The AVN precedes the AV bundle, not the reverse.','Normal initiation is in SAN, and Purkinje fibres follow the AV bundle.','Purkinje fibres conduct distally in ventricles rather than before the AVN.'],
 'The cardiac conducting system is specialised muscle: SAN → AVN → AV bundle → Purkinje fibres.')

add('D1.1','During joint diastole, blood entering the relaxed ventricles passes through which valve configuration?',
 ['AV valves open; semilunar valves closed','AV valves closed; semilunar valves open','AV valves open; semilunar valves open','AV valves closed; semilunar valves closed'],
 ['In joint diastole both atria and ventricles are relaxed.','Open atrioventricular valves allow filling, while closed semilunar valves prevent arterial backflow.'],
 ['This resembles ventricular ejection rather than filling during joint diastole.','Semilunar valves remain closed during this filling phase.','Closed AV valves would prevent free atrium-to-ventricle flow.'],
 'Joint diastole allows passive ventricular filling through open AV valves.')
add('D1.2','As ventricular pressure rises at systole onset, which valve event precedes opening of the semilunar valves?',
 ['Closure of atrioventricular valves','Opening of atrioventricular valves','Closure of pulmonary veins','Opening of semilunar valves into atria'],
 ['Early ventricular contraction raises ventricular pressure above atrial pressure, shutting the AV valves.','Further pressure rise above arterial pressure then opens the semilunar valves for ejection.'],
 ['Rising ventricular pressure closes rather than opens the AV valves.','Pulmonary veins are not the valve group whose closure initiates ventricular systole.','Semilunar valves connect ventricles to arteries rather than to atria.'],
 'Ventricular pressure first closes AV valves and then opens semilunar valves.',method='Compare ventricular pressure successively with atrial and arterial pressure.')
add('D1.3','Which closure sequence corresponds to the first and second prominent sounds of one normal cardiac cycle?',
 ['AV valves, then semilunar valves','Semilunar valves, then AV valves','Bicuspid valve, then tricuspid valve','Aortic valve, then pulmonary valve'],
 ['The first sound accompanies closure of tricuspid and bicuspid valves at ventricular systole onset.','The second accompanies closure of the aortic and pulmonary semilunar valves as ventricles relax.'],
 ['This reverses the first and second sound associations.','Both AV valves contribute to the first sound rather than producing the two sounds separately.','Both semilunar valves contribute to the second sound rather than one producing the first.'],
 'Lub: AV closure. Dub: semilunar closure.')
add('D2.1','Blood ejected by one ventricle in one beat, rather than in one minute, defines which quantity?',
 ['Stroke volume','Cardiac output','Heart rate','Cardiac cycle duration'],
 ['Stroke volume is the volume pumped by each ventricle per beat.','Cardiac output instead refers to one ventricle’s volume per minute.'],
 ['Cardiac output is volume per minute rather than per beat.','Heart rate counts beats per minute rather than measuring ejected blood volume.','Cycle duration measures time per beat rather than volume per beat.'],
 'Cardiac output equals stroke volume multiplied by heart rate.')
numerical('D2.2','At 80 beats min⁻¹, each ventricle ejects 75 mL per beat. What is the cardiac output?',
 [quantity('h','min^-1','given','80','80 beats min⁻¹'),quantity('v','mL','given','75','75 mL'),quantity('c','L min^-1','find',quote='cardiac output')],
 'c = h*v','c',['3','6','12','60'],'L min^-1','L min⁻¹',
 ['This halves the output without any physiological basis.','This adds the outputs of the two ventricles instead of reporting output per ventricle.','This introduces a tenfold volume-conversion error.'],
 'Cardiac output is stated for each ventricle; do not add the two serial pumps.')
numerical('D2.3','Cardiac output is 4.8 L min⁻¹ at 60 beats min⁻¹. What is the stroke volume?',
 [quantity('c','L min^-1','given','4.8','4.8 L min⁻¹'),quantity('h','min^-1','given','60','60 beats min⁻¹'),quantity('v','mL','find',quote='stroke volume')],
 'c = h*v','v',['40','80','8','160'],'mL','mL',
 ['This incorrectly divides the one-ventricle stroke volume between two ventricles.','This misses a factor of ten when expressing litres as millilitres.','This doubles the per-ventricle volume as though parallel outputs should be added.'],
 'Recover stroke volume by dividing cardiac output by the number of beats per minute.')
add('D3.1','In the normal ECG shown, what electrical event produces the labelled P wave?',
 ['Depolarisation of both atria','Depolarisation of both ventricles','Repolarisation of both ventricles','Repolarisation of both atria'],
 ['An ECG records electrical changes, rather than blood pressure or muscle force.','The P wave represents atrial depolarisation, which precedes atrial contraction.'],
 ['Ventricular depolarisation is represented by the QRS complex.','Ventricular repolarisation is represented by the T wave.','P represents atrial excitation rather than recovery.'],
 'P represents atrial depolarisation, QRS ventricular depolarisation, and T ventricular repolarisation.',
 figure={'fig':'ecg','params':{'span':0.8,'labels':'letters','systole':False,'grid':False},'caption':'Normal ECG with wave letters only.'})
add('D3.2','Which electrical change recorded in a normal ECG initiates ventricular contraction?',
 ['Depolarisation represented by QRS','Repolarisation represented by QRS','Depolarisation represented by T','Repolarisation represented by P'],
 ['Ventricular contraction follows electrical depolarisation of the ventricular myocardium.','That depolarisation appears as the QRS complex, with contraction beginning shortly after Q.'],
 ['QRS represents depolarisation rather than repolarisation.','T represents ventricular repolarisation rather than depolarisation.','P represents atrial depolarisation, not ventricular repolarisation.'],
 'The QRS complex records the excitation initiating ventricular contraction.')
add('D3.3','According to NCERT, completion of the T wave marks which event in the ventricles?',
 ['End of systole after repolarisation','Start of systole after depolarisation','Start of atrial depolarisation','Opening of both AV valves by atrial contraction'],
 ['The T wave represents ventricular repolarisation, or recovery from excitation.','Its completion marks the end of ventricular systole in the textbook ECG description.'],
 ['Ventricular systole begins after QRS-related depolarisation rather than at the end of T.','Atrial depolarisation is associated with P, not T.','The end of T is an electrical recovery marker, not a signal that atrial contraction opens AV valves.'],
 'T represents ventricular recovery; its endpoint marks the end of systole.')
numerical('D4.1','A regular ECG records 18 QRS complexes in 15 s. What is the heart rate?',
 [quantity('n','','given','18','18 QRS complexes'),quantity('t','s','given','15','15 s'),quantity('h','min^-1','find',quote='heart rate')],
 'h = n/t','h',['18','36','72','108'],'min^-1','beats min⁻¹',
 ['This reports the window count without converting it to a per-minute rate.','This treats a 15-second window as though it were half a minute.','This counts extra waveform features as additional ventricular beats.'],
 'Count QRS complexes per unit time; each complex corresponds to ventricular excitation for one beat.')
add('D4.2','In the NCERT three-lead ECG setup, the two wrist electrodes are accompanied by one at the',
 ['Left ankle','Right ankle','Left side of the chest','Right side of the chest'],
 ['The simplified standard ECG described in NCERT uses three leads.','The attachment sites are both wrists and the left ankle; more detailed recordings use additional chest leads.'],
 ['The textbook specifies the left rather than right ankle.','Chest leads are used in more detailed evaluation, not the stated simplified three-lead arrangement.','A chest site does not replace the specified left ankle in this textbook arrangement.'],
 'For the NCERT setup remember both wrists and the left ankle.')
add('D4.3','If heart rate increases while rhythm remains regular, the duration of one complete cardiac cycle',
 ['Decreases because cycles per minute increase','Increases because ventricular contractions strengthen','Remains unchanged because stroke volume is constant','Increases because more cycles fit into a minute'],
 ['For a regular rhythm, cycle duration equals one minute divided by the number of cycles in that minute.','A higher rate therefore means a shorter time for each cycle, irrespective of an assumed stroke volume.'],
 ['Contractile strength does not reverse the inverse relationship between rate and cycle duration.','Stroke volume describes volume, not the inverse relationship between heart rate and cycle time.','More cycles in a fixed minute require less rather than more time for each cycle.'],
 'Heart rate and complete cycle duration vary inversely.')

add('E1.1','Which route correctly follows deoxygenated blood from the right ventricle until its return from the lungs?',
 ['Pulmonary artery → lungs → pulmonary veins → left atrium','Pulmonary veins → lungs → pulmonary artery → left atrium','Pulmonary artery → lungs → pulmonary veins → right atrium','Aorta → lungs → vena cava → right atrium'],
 ['The right ventricle ejects blood through the pulmonary artery to the lungs.','After oxygenation, pulmonary veins return it to the left atrium; the left ventricle then drives the systemic route through aorta, tissues and vena cava to the right atrium.'],
 ['This reverses the directions of pulmonary arteries and veins.','Pulmonary veins enter the left rather than right atrium.','The aorta supplies systemic tissues; it is not the right-ventricular pulmonary outlet.'],
 'Pulmonary circulation links right ventricle to left atrium through lungs; systemic circulation links left ventricle to right atrium.')
add('E1.2','After intestinal absorption, glucose reaches the liver before general circulation through which vessel?',
 ['Hepatic portal vein','Hepatic vein','Hepatic artery','Pulmonary vein'],
 ['The hepatic portal system connects the intestinal circulation with the liver.','Its portal vein carries absorbed water-soluble nutrients to the liver before general circulation.'],
 ['The hepatic vein drains blood out of the liver, rather than bringing intestinal blood into it.','The hepatic artery brings arterial blood rather than the direct nutrient-rich intestinal venous stream.','Pulmonary veins return blood from lungs to the left atrium.'],
 'Intestinal blood reaches liver through the hepatic portal vein.')
add('E1.3','Which vascular system supplies and drains the cardiac musculature itself?',
 ['Coronary system','Hepatic portal system','Pulmonary system alone','Systemic venae cavae alone'],
 ['Cardiac muscle needs its own supply of nutrients and oxygen and removal of wastes.','The coronary system is the special vascular network serving this muscle.'],
 ['The hepatic portal system links digestive tract and liver.','Pulmonary vessels connect heart and lungs rather than exclusively supplying cardiac muscle.','The venae cavae return systemic blood to the right atrium but are not the dedicated myocardial circulation.'],
 'Coronary vessels serve the heart muscle rather than merely carrying blood through its chambers.')
add('E2.1','The pulmonary artery carries deoxygenated blood yet remains an artery because it',
 ['Carries blood away from the heart','Carries blood towards the heart','Always contains more oxygen than veins','Connects two systemic capillary beds'],
 ['Artery and vein are defined by direction relative to the heart, not by oxygen content.','The pulmonary artery carries blood away from the right ventricle towards lungs.'],
 ['Movement towards the heart defines venous rather than arterial flow.','Pulmonary arteries carry less oxygenated blood than pulmonary veins.','A vein connecting capillary beds describes a portal arrangement, not pulmonary arterial outflow.'],
 'Arteries lead away from the heart; veins lead towards it.')
add('E2.2','The arterial layer comparatively thicker than its venous counterpart mainly contains which tissues?',
 ['Smooth muscle and elastic fibres','Squamous endothelium only','Fibrous connective tissue with collagen only','Cardiac muscle and nodal fibres'],
 ['The tunica media contains smooth muscle and elastic fibres.','It is comparatively thicker in arteries than in veins, fitting the greater arterial pressure load.'],
 ['Squamous endothelium forms the inner lining or tunica intima.','Fibrous connective tissue with collagen chiefly describes tunica externa.','Cardiac muscle and nodal fibres belong to heart tissue, not normal vessel tunica media.'],
 'Intima: endothelium. Media: smooth muscle and elastic fibres. Externa: collagenous connective tissue.')
add('E2.3','What is the main advantage of valves in many systemic veins carrying blood at relatively low pressure?',
 ['They prevent backward flow towards the tissues','They generate each ventricular pressure pulse','They oxygenate blood before it reaches the heart','They replace the need for a pressure gradient'],
 ['Venous return occurs at relatively low pressure compared with arterial outflow.','Valves restrict backflow and help maintain one-way movement towards the heart; they do not supply pumping energy.'],
 ['Ventricular contraction generates arterial pressure pulses; venous valves do not.','Oxygenation occurs across respiratory exchange surfaces, not through venous valve action.','Blood still requires a pressure gradient and pumping assistance; valves only restrict direction.'],
 'Venous valves prevent reverse flow; they do not create the force driving flow.')
add('E3.1','Sympathetic stimulation of the heart normally produces which combination of effects?',
 ['Faster rate; stronger ventricular contraction; increased cardiac output','Slower rate; weaker ventricular contraction; reduced cardiac output','Faster rate; weaker ventricular contraction; necessarily reduced cardiac output','Unchanged rate; unchanged ventricular contraction; reduced cardiac output'],
 ['Sympathetic neural signals increase the rate of heartbeat and strength of ventricular contraction.','These changes increase cardiac output in the textbook description.'],
 ['These are opposite to the stated sympathetic effects.','Sympathetic stimulation strengthens rather than weakens ventricular contraction.','Sympathetic stimulation changes rate and strength rather than leaving both unchanged.'],
 'Sympathetic signals increase rate, ventricular force and cardiac output.')
ar('E3.2','Parasympathetic signals reduce heart rate and slow cardiac impulse conduction.','The neural centre moderating cardiac activity is located in the cerebellum.',3,
 ['Parasympathetic signals decrease heart rate and conduction speed, thereby decreasing cardiac output.','The moderating neural centre is in the medulla oblongata, making the cerebellar claim false.'],
 'The medulla moderates a myogenic heart through autonomic pathways.')
add('E3.3','NCERT identifies hormones from which endocrine tissue as increasing cardiac output?',
 ['Adrenal medulla','Adrenal cortex','Parathyroid gland','Thyroid parafollicular cells'],
 ['Cardiac activity is intrinsically generated but can be modified by hormones.','NCERT identifies adrenal medullary hormones as increasing cardiac output.'],
 ['The cortical and medullary regions of the adrenal gland have different hormonal roles; the chapter specifies medullary hormones.','Parathyroid hormone regulates calcium balance and is not the adrenal cardiac stimulant identified here.','Parafollicular cells produce calcitonin rather than adrenal medullary cardiac stimulants.'],
 'Adrenal medullary hormones can increase cardiac output.')
add('E4.1','According to NCERT, repeated blood-pressure readings of 150/95 mm Hg indicate which condition and pressure order?',
 ['Hypertension; systolic then diastolic','Hypertension; diastolic then systolic','Normal pressure; systolic then diastolic','Normal pressure; diastolic then systolic'],
 ['NCERT describes repeated readings of 140/90 mm Hg or higher as hypertension.','The first value is systolic pressure and the second is diastolic; the stated readings exceed both textbook values.'],
 ['The condition is correctly named but the systolic and diastolic order is reversed.','These repeated readings are above the textbook reference for hypertension, not normal pressure.','The readings exceed the textbook reference, and the pressure order is also reversed.'],
 'In blood-pressure notation systolic pressure comes first and diastolic pressure second.',method='Use the textbook threshold and interpret the order of the two pressure values.')
add('E4.2','Which association between a circulatory disorder and its underlying change is INCORRECT?',
 ['Angina — inadequate oxygen supply to brain tissue','Coronary atherosclerosis — narrowed myocardial supply vessels','Hypertension — persistently elevated arterial pressure','Angina — inadequate oxygen supply to cardiac muscle'],
 ['Angina is acute chest pain associated with inadequate oxygen reaching cardiac muscle.','The brain-tissue association is incorrect; coronary deposits narrow supply vessels, and hypertension means persistently high pressure.'],
 ['This association is correct: deposits of calcium, fat, cholesterol and fibrous tissue narrow coronary arteries.','This association correctly defines hypertension.','This is the correct tissue and mechanism for angina.'],
 'Angina concerns inadequate myocardial oxygen, while CAD narrows the coronary supply.',method='Locate the tissue affected by each disorder; select the mismatched association.')
add('E4.3','A heart continues beating but pumps insufficient blood to meet body needs. Which term best describes this state?',
 ['Heart failure','Cardiac arrest','Heart attack','Angina pectoris'],
 ['Heart failure is ineffective pumping relative to the body’s needs and may cause pulmonary congestion.','Continuing beats distinguish this description from cardiac arrest; sudden myocardial damage defines a heart attack.'],
 ['Cardiac arrest means the heartbeat has stopped.','Heart attack refers to sudden damage to cardiac muscle from inadequate blood supply, not simply the stated pumping inadequacy.','Angina is chest pain from inadequate myocardial oxygen rather than the definition of inadequate pumping.'],
 'Distinguish pump failure, stopped heartbeat, myocardial damage and ischaemic chest pain.')

assert set(items)==set(V),(set(V)-set(items),set(items)-set(V))
(P/'drafts').mkdir(exist_ok=True)
for m in T['models']:
 for l in m['levels']:
  data={'items':[items[v['code']] for v in l['variants']]}
  (P/'drafts'/f"{l['code']}.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('Wrote',len(items),'items across',sum(len(m['levels']) for m in T['models']),'levels.')
