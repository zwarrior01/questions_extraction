"""Chapter-local authoring source; emits the hand-written set-one drafts."""
import json
from pathlib import Path

P = Path(__file__).resolve().parent
tree = json.loads((P/'pattern_tree.json').read_text())
meta = {v['code']:v for m in tree['models'] for lv in m['levels'] for v in lv['variants']}
items = {}
AR = ['Both A and R are true and R is the correct explanation of A',
      'Both A and R are true but R is not the correct explanation of A',
      'A is true but R is false', 'A is false but R is true']

def q(code, stem, options, answer, principle, conclusion, wrong, remember, approach=None):
    v = meta[code]
    assert len(wrong)==3 and len(options)==4 and code not in items
    pos = [str(n) for n in range(1,5) if n!=answer]
    # Explanations are specific to the item. The final conclusion names the answer, never its position.
    items[code] = dict(variant=code, question=stem, options=options, answer=answer,
        nature=v['nature'], difficulty=v['difficulty'], figure=None,
        explanation=[principle,conclusion], distractors=dict(zip(pos,wrong)),
        chunk_ids=v['chunk_ids'], plan=None,
        solution=dict(title=v['name'], ask=(stem if len(stem)<=200 else 'Evaluate the given biological statements and their relationship.'), plan=approach or 'Use the defining characters to distinguish the alternatives.',
            steps=[dict(title='Identify the relevant character',lines=[principle]),dict(title='Apply the distinction',lines=[conclusion])],
            mistake=wrong[0],remember=remember))

q('A1.1','Which sequence shows increasing complexity of organisation?',
  ['Hydra → Sycon → Pheretima','Sycon → Hydra → Pheretima','Pheretima → Hydra → Sycon','Hydra → Pheretima → Sycon'],2,
  'Sycon has cellular organisation, Hydra has tissue organisation and Pheretima has organ-system organisation.',
  'Cellular organisation precedes tissue organisation, which precedes organ-system organisation: Sycon → Hydra → Pheretima.',
  ['This puts the tissue-grade Hydra before the cellular-grade sponge.','This reverses the order of organisational complexity.','This places the cellular-grade sponge after an organ-system-grade animal.'],
  'Classify organisational grades by cooperation between cells, tissues and organs.')
q('A1.2','A gut has a mouth but no separate anus. It is classified as',
  ['complete','absent','incomplete','intracellular'],3,
  'A complete digestive tract has separate mouth and anus; a shared opening gives an incomplete tract.',
  'A gut lacking a separate anus is incomplete.',
  ['Complete describes a tract with separate mouth and anus.','The gut is present even though it has a single opening.','Intracellular describes where digestion occurs, not the number of gut openings.'],
  'A complete gut has separate entry and exit openings.')
q('A1.3','Blood directly bathes tissues in which pair?',
  ['Nereis and Pheretima','Pheretima and Balanoglossus','Nereis and Periplaneta','Balanoglossus and Periplaneta'],4,
  'In open circulation blood leaves vessels to bathe tissues; hemichordates and arthropods have this pattern.',
  'Balanoglossus is a hemichordate and Periplaneta is an arthropod: Balanoglossus and Periplaneta.',
  ['Both are annelids with closed circulation.','Pheretima has closed circulation, although Balanoglossus has open circulation.','Nereis has closed circulation, although Periplaneta has open circulation.'],
  'Open circulation directly bathes tissues; closed circulation confines blood to vessels.')

q('A2.1','Which animal permits identical halves in only one plane?',
  ['Pheretima','Adamsia','Pleurobrachia','adult Echinus'],1,
  'Bilateral symmetry permits identical left and right halves in one plane; radial symmetry permits several axial planes.',
  'The annelid with bilateral symmetry is Pheretima.',
  ['Adamsia is a radially symmetrical cnidarian.','Pleurobrachia has the radial body plan described for ctenophores in NCERT.','Adult Echinus has radial symmetry; its larva is bilateral.'],
  'The life stage matters when identifying echinoderm symmetry.')
q('A2.2','Which change distinguishes a triploblastic embryo from a diploblastic embryo?',
  ['Formation of endoderm outside ectoderm','Replacement of endoderm by mesoglea','Development of mesoderm between ectoderm and endoderm','Conversion of mesoglea into a gut cavity'],3,
  'Diploblastic embryos have ectoderm and endoderm; mesoglea between them is not a third germ layer.',
  'Triploblasty requires development of mesoderm between ectoderm and endoderm.',
  ['Endoderm is the inner germ layer, not an outer layer.','Endoderm remains a true germ layer and is not replaced by mesoglea.','A gut cavity does not constitute a third germ layer.'],
  'Mesoderm is a germ layer; mesoglea is not.')
q('A2.3','Which symmetry sequence applies from larva to adult in Ophiura?',
  ['Radial → bilateral','Bilateral → radial','Bilateral → bilateral','Radial → radial'],2,
  'Ophiura is an echinoderm; echinoderm larvae are bilateral and adults are radial.',
  'The larval-to-adult sequence is Bilateral → radial.',
  ['This reverses the echinoderm transition.','This retains the larval pattern in the adult.','This incorrectly assigns the adult pattern to the larva.'],
  'Echinoderms combine bilateral larvae with radial adults.')

q('A3.1','Which animal has a body cavity but lacks a true coelom?',
  ['Fasciola','Nereis','Pila','Wuchereria'],4,
  'A pseudocoelom is present in roundworms and is not completely lined by mesoderm.',
  'Wuchereria is a roundworm with a pseudocoelom: Wuchereria.',
  ['Fasciola is a flatworm with no body cavity between body wall and gut.','Nereis is an annelid with a true coelom.','Pila is a mollusc and is coelomate.'],
  'A pseudocoelom is a body cavity, but it is not a true coelom.')
q('A3.2','In the transverse body section shown, the space marked X represents a',
  ['true coelom','pseudocoelom','gut lumen','spongocoel'],1,
  'A true coelom is a cavity between the body wall and gut that is lined by mesoderm.',
  'X has the defining mesodermal lining of a true coelom.',
  ['A pseudocoelom lacks the complete mesodermal lining shown around X.','The gut lumen lies inside the gut wall, not outside it.','A spongocoel is the central cavity in a sponge canal system.'],
  'Locate the gut wall before deciding what a labelled cavity represents.')
items['A3.2']['figure']={'fig':'body_cavity_section','params':{'lining':'both','gut_radius':28},'caption':'Schematic transverse body section; X is outside the gut.'}
q('A3.3','Assertion (A): Every triploblastic animal is coelomate.\nReason (R): Planaria has three germ layers but no body cavity between body wall and gut.',AR,4,
  'Planaria is triploblastic and acoelomate; a third germ layer does not guarantee a mesoderm-lined cavity.',
  'Planaria disproves the universal assertion while the reason correctly describes it: A is false but R is true.',
  ['The assertion is false because a triploblastic animal can be acoelomate.','The assertion is false, so both propositions cannot be true.','This reverses the truth values: the assertion is false and the reason is true.'],
  'Triploblasty describes layers; coelom describes a cavity and its lining.',
  'Test the universal assertion against the named counterexample.')

q('A4.1','Which feature establishes metamerism in an earthworm?',
  ['An elongated body with bilateral symmetry','A gut extending along the body','Serial organ repetition with external and internal segmentation','A body cavity lined by mesoderm'],3,
  'Metamerism involves serial repetition of at least some organs with external and internal body segmentation.',
  'The diagnostic feature is serial organ repetition with external and internal segmentation.',
  ['Elongation and bilateral symmetry also occur in unsegmented worms.','A longitudinal gut occurs in many animals without metamerism.','A true coelom occurs in unsegmented groups such as molluscs.'],
  'Metamerism requires more than a ring-like external appearance.')
q('A4.2','The embryonic notochord is derived from and situated on the',
  ['ectoderm; dorsal side','mesoderm; dorsal side','mesoderm; ventral side','endoderm; ventral side'],2,
  'The notochord is a rod-like support derived from mesoderm and formed dorsally during embryonic development.',
  'Its origin and position are mesoderm; dorsal side.',
  ['Ectoderm gives rise to the nervous system, not the mesodermal notochord.','The germ layer is correct but the notochord is dorsal.','Both the endodermal origin and the ventral position are incorrect.'],
  'Distinguish the mesodermal notochord from the ectodermal nerve cord.')

q('A5.1','Which pair belongs to the same phylum despite different common names?',
  ['Sepia and Aplysia','Aurelia and Pleurobrachia','Pila and Echinus','Spongilla and Adamsia'],1,
  'Sepia is cuttlefish and Aplysia is sea hare; both are molluscs.',
  'Common names do not change their phylum: Sepia and Aplysia.',
  ['Aurelia is a cnidarian whereas Pleurobrachia is a ctenophore.','Pila is a mollusc whereas Echinus is an echinoderm.','Spongilla is a sponge whereas Adamsia is a cnidarian.'],
  'Use diagnostic characters and scientific examples rather than the words in common names.')
q('A5.2','A young animal resembles its adult without a distinct larval stage. Its development is',
  ['indirect','regenerative','metagenetic','direct'],4,
  'Direct development produces young resembling the adult; indirect development includes a distinct larval form.',
  'The described development is direct.',
  ['Indirect development includes a morphologically distinct larva.','Regeneration replaces lost parts and is not this developmental pattern.','Metagenesis alternates sexual and asexual phases.'],
  'Developmental resemblance distinguishes direct from indirect development.')

q('B1.1','Water leaving a sponge through its osculum has most recently occupied the',
  ['hypostome','spongocoel','mantle cavity','coelom'],2,
  'The NCERT canal route is ostia → spongocoel → osculum.',
  'The central cavity immediately before the osculum is the spongocoel.',
  ['The hypostome bears the mouth in cnidarians.','The mantle cavity is part of the molluscan body plan.','A sponge does not have a true coelom.'],
  'Ostia admit water; the osculum releases it.')
q('B1.2','Which association correctly separates a sponge cell from its skeletal support?',
  ['Cnidocyte — spongin fibres','Choanocyte — calcareous ossicles','Choanocyte — spicules','Flame cell — spicules'],3,
  'Choanocytes are characteristic sponge collar cells; sponge support consists of spicules or spongin fibres.',
  'The correct cell-support association is Choanocyte — spicules.',
  ['Cnidocytes are characteristic of cnidarians, not sponges.','Calcareous ossicles form the echinoderm endoskeleton.','Flame cells are excretory and osmoregulatory cells in flatworms.'],
  'Keep the sponge cell type separate from its supporting material.')
q('B1.3','Which statements about sponges are correct?\nI. Spongilla inhabits freshwater.\nII. Digestion is exclusively extracellular.\nIII. Fragmentation can produce new individuals.',
  ['I and III only','I and II only','II and III only','I, II and III'],1,
  'Spongilla is a freshwater sponge; sponge digestion is intracellular and fragmentation is an asexual reproductive mode.',
  'The freshwater and fragmentation statements are correct, whereas extracellular digestion is not: I and III only.',
  ['This accepts extracellular digestion and omits the true fragmentation statement.','This rejects the freshwater example and accepts extracellular digestion.','The digestion statement is false, so the complete set is not correct.'],
  'Sponges combine intracellular digestion with sexual and asexual reproduction.',
  'Check habitat, digestion and reproduction independently.')

q('B2.1','Which cell–capsule pair enables prey capture in Adamsia?',
  ['Choanocyte — nematocyst','Flame cell — cnidoblast','Cnidocyte — spicule','Cnidocyte — nematocyst'],4,
  'Adamsia is a cnidarian whose cnidocytes contain stinging capsules called nematocysts.',
  'The prey-capture cell and its capsule are Cnidocyte — nematocyst.',
  ['Choanocytes are sponge collar cells and do not house nematocysts.','A flame cell is excretory; cnidoblast is another name for the stinging cell, not its capsule.','Spicules are skeletal elements, not stinging capsules.'],
  'Cnidocyte names the cell; nematocyst names its stinging capsule.')
q('B2.2','In Obelia, the medusa-forming phase and its reproductive mode are',
  ['polyp; sexual','medusa; asexual','polyp; asexual','medusa; sexual'],3,
  'In metagenesis, polyps produce medusae asexually, while the medusae contribute the sexual phase.',
  'Medusae are produced by the polyp; asexual.',
  ['The polyp produces medusae asexually, not sexually.','This wrongly makes the medusa the phase that produces medusae asexually.','The medusa is sexual but is not the medusa-forming phase asked for.'],
  'Follow which phase produces which offspring when analysing metagenesis.')
q('B2.3','Which association combines a cnidarian body form with its correct example?',
  ['Free-swimming medusa — Hydra','Sessile polyp — Adamsia','Sessile polyp — Aurelia','Free-swimming medusa — Spongilla'],2,
  'Hydra and Adamsia are polyp examples; Aurelia is the free-swimming medusa example.',
  'The correct association is Sessile polyp — Adamsia.',
  ['Hydra has the sessile polyp body form.','Aurelia has the umbrella-shaped medusa body form.','Spongilla belongs to Porifera rather than Cnidaria.'],
  'Polyp is cylindrical and sessile; medusa is umbrella-shaped and free-swimming.')

q('B3.1','A luminous marine animal moves by eight ciliated rows. Its phylum is',
  ['Cnidaria','Echinodermata','Porifera','Ctenophora'],4,
  'Eight external rows of ciliated comb plates provide locomotion in ctenophores, in which bioluminescence is well marked.',
  'The combined locomotory and light-emission characters identify Ctenophora.',
  ['Cnidarians have cnidocytes rather than the characteristic ciliated comb rows.','Echinoderms use a water vascular system rather than comb plates.','Sponges have a canal system and do not move by eight comb rows.'],
  'Comb plates are locomotory structures, not stinging structures.')
q('B3.2','Which description of reproduction in Ctenoplana is incorrect?',
  ['Sexes are separate','Fertilisation is external','Development is indirect','Reproduction is sexual'],1,
  'Ctenoplana is a ctenophore; NCERT describes ctenophores as hermaphrodites reproducing sexually with external fertilisation and indirect development.',
  'The incorrect description is Sexes are separate.',
  ['External fertilisation is a correct ctenophore feature.','Indirect development is correctly associated with ctenophores.','Sexual reproduction is the mode described for ctenophores.'],
  'Hermaphroditism does not mean asexual reproduction.')

q('B4.1','Flame cells and annelid nephridia share a role in',
  ['prey capture and defence','excretion and osmoregulation','digestion and absorption','locomotion and attachment'],2,
  'Flame cells serve excretion and osmoregulation in flatworms; nephridia serve these functions in annelids.',
  'Their shared functional role is excretion and osmoregulation.',
  ['Prey capture and defence are characteristic cnidocyte functions.','Neither structure is a digestive or absorptive organ.','Nephridia and flame cells are not locomotory or attachment structures.'],
  'Structures in different phyla can perform the same physiological function.')
q('B4.2','Which association correctly distinguishes attachment from regeneration in flatworms?',
  ['Taenia — parapodia; Planaria — regeneration','Taenia — hooks; Planaria — bioluminescence','Taenia — hooks and suckers; Planaria — regeneration','Taenia — comb plates; Planaria — metagenesis'],3,
  'Parasitic flatworms use hooks and suckers for attachment, while Planaria is known for high regeneration capacity.',
  'The correct association is Taenia — hooks and suckers; Planaria — regeneration.',
  ['Parapodia are swimming appendages of annelids such as Nereis.','Planaria is associated with regeneration, not the characteristic ctenophore light emission.','Comb plates belong to ctenophores and metagenesis is exemplified by Obelia.'],
  'Attachment structures and regenerative capacity solve different biological problems.')
q('B4.3','A parasitic flatworm absorbs host nutrients through its body surface. Its suckers primarily provide',
  ['extracellular digestion','osmoregulation','gas exchange','attachment to the host'],4,
  'Surface absorption supplies nutrients in some parasitic flatworms; hooks and suckers keep the parasite attached.',
  'The primary role of the suckers is attachment to the host.',
  ['Suckers attach the worm; they do not carry out extracellular digestion.','Flame cells carry out osmoregulation in flatworms.','Suckers are not respiratory structures.'],
  'Do not confuse attachment to a feeding site with the mechanism of nutrient uptake.')

q('B5.1','Which combination identifies Ascaris rather than Fasciola?',
  ['Pseudocoelom, complete gut, separate sexes','Acoelom, complete gut, separate sexes','Pseudocoelom, incomplete gut, hermaphroditism','True coelom, complete gut, hermaphroditism'],1,
  'Ascaris is a pseudocoelomate roundworm with a complete alimentary canal and separate male and female individuals.',
  'Its diagnostic combination is Pseudocoelom, complete gut, separate sexes.',
  ['Ascaris has a pseudocoelom, not an absent body cavity.','Ascaris has a complete gut and is dioecious.','Ascaris has neither a true coelom nor hermaphroditic individuals.'],
  'Roundworms combine a pseudocoelom with a complete digestive tract.')
q('B5.2','Which genus–common name association belongs to Aschelminthes?',
  ['Taenia — hookworm','Fasciola — filarial worm','Ancylostoma — hookworm','Hirudinaria — roundworm'],3,
  'Ancylostoma is the hookworm example under Aschelminthes; Taenia and Fasciola are flatworms and Hirudinaria is an annelid.',
  'The correct aschelminth association is Ancylostoma — hookworm.',
  ['Taenia is a tapeworm belonging to Platyhelminthes.','Fasciola is a liver fluke; Wuchereria is the filarial worm.','Hirudinaria is a blood-sucking leech belonging to Annelida.'],
  'Wuchereria is filarial worm; Ancylostoma is hookworm.')

q('C1.1','Which pair correctly links Nereis with swimming and earthworm with excretion?',
  ['Setae; flame cells','Parapodia; nephridia','Jointed legs; Malpighian tubules','Comb plates; nephridia'],2,
  'Nereis swims using lateral parapodia; annelid nephridia carry out excretion and osmoregulation.',
  'The swimming-excretion pair is Parapodia; nephridia.',
  ['Flame cells are flatworm structures; Nereis uses parapodia for swimming.','Jointed legs and Malpighian tubules are arthropod structures.','Comb plates are characteristic of ctenophores rather than Nereis.'],
  'Annelid parapodia move the animal; nephridia regulate its internal fluid and wastes.')
q('C1.2','Which annelid–character association is incorrect?',
  ['Nereis — separate sexes','Pheretima — closed circulation','Hirudinaria — hermaphroditism','Pheretima — pseudocoelom'],4,
  'Annelids are true coelomates with closed circulation; Nereis is dioecious whereas earthworms and leeches are monoecious.',
  'The incorrect association is Pheretima — pseudocoelom.',
  ['Separate sexes is correctly associated with Nereis.','Earthworms do have closed circulation.','Leeches such as Hirudinaria are hermaphrodites.'],
  'Do not transfer the roundworm body cavity to segmented annelids.')

q('C2.1','Which combination correctly identifies an insect body plan?',
  ['Chitinous exoskeleton, jointed legs, tracheal respiration','Calcareous shell, jointed legs, tracheal respiration','Chitinous exoskeleton, parapodia, closed circulation','Calcareous ossicles, tube feet, open circulation'],1,
  'Insects are arthropods with chitinous exoskeletons and jointed appendages; their tracheal system serves respiration.',
  'The insect combination is Chitinous exoskeleton, jointed legs, tracheal respiration.',
  ['A calcareous shell is associated with molluscs rather than the insect exoskeleton.','Parapodia and closed circulation belong to the annelid comparison.','Calcareous ossicles and tube feet identify echinoderms rather than insects.'],
  'Jointed appendages and chitin are a reliable arthropod combination.')
q('C2.2','Which pair includes a gregarious pest and a living fossil, respectively?',
  ['Bombyx and Locusta','Limulus and Laccifer','Locusta and Limulus','Apis and Bombyx'],3,
  'NCERT identifies Locusta as the gregarious pest and Limulus as the living fossil.',
  'In the requested order, the pair is Locusta and Limulus.',
  ['Bombyx is the silkworm; Locusta is the pest rather than the living fossil.','This puts the living fossil first and a lac-producing insect second.','Apis produces honey and Bombyx produces silk; neither fills the requested roles.'],
  'Associate useful insects, vectors, pests and living fossils with their own examples.')
q('C2.3','A phylum includes animals with jointed legs, statocysts or Malpighian tubules. Its circulation and coelomic status are',
  ['closed; coelomate','open; coelomate','open; pseudocoelomate','closed; acoelomate'],2,
  'The combined appendage, sensory and excretory clues identify Arthropoda, not Annelida or Aschelminthes.',
  'Arthropods have open circulation but remain true coelomates: open; coelomate.',
  ['Closed circulation confuses arthropods with annelids.','Open blood spaces do not make an arthropod a pseudocoelomate.','Arthropods are neither closed-circulatory animals nor acoelomates.'],
  'An open circulatory system does not imply absence of a true coelom.',
  'Identify the phylum from the combined clues, then independently infer circulation and coelomic status.')

q('C3.1','The layer covering a mollusc’s visceral hump and bounding its gill-containing cavity is the',
  ['muscular foot','radula','hypostome','mantle'],4,
  'The mantle is a soft fold over the visceral hump; the space between them is the mantle cavity containing feather-like gills.',
  'The covering layer is the mantle.',
  ['The muscular foot is used in locomotion and does not form this covering.','The radula is the rasping feeding organ in the mouth.','A hypostome is a cnidarian structure, not the molluscan covering.'],
  'Mantle, mantle cavity and visceral hump are different parts of one body plan.')
q('C3.2','Rasping food in a mollusc is chiefly associated with its',
  ['radula','mantle','feather-like gills','muscular foot'],1,
  'The radula is the file-like feeding organ in the molluscan mouth.',
  'The organ associated with rasping food is the radula.',
  ['The mantle covers the visceral hump rather than rasping food.','Feather-like gills have respiratory and excretory functions in the NCERT account.','The muscular foot is associated chiefly with locomotion.'],
  'Radula is a feeding organ, not a respiratory organ.')
q('C3.3','Which animal–character–phylum combination is fully correct?',
  ['Pila — segmented body — Mollusca','Aplysia — jointed legs — Arthropoda','Dentalium — muscular foot — Mollusca','Antedon — mantle cavity — Mollusca'],3,
  'Dentalium is a mollusc; the molluscan body plan has a muscular foot, visceral hump and mantle.',
  'The fully correct combination is Dentalium — muscular foot — Mollusca.',
  ['Pila is a mollusc, but its body is not metamerically segmented.','Aplysia is a mollusc rather than a joint-legged arthropod.','Antedon is an echinoderm, not a mollusc with a mantle cavity.'],
  'Check the representative, the character and the phylum independently.')

q('C4.1','Which function is not attributed to the echinoderm water vascular system?',
  ['Locomotion','Removal of nitrogenous waste by specialised excretory organs','Capture and transport of food','Respiration'],2,
  'The water vascular system serves locomotion, food capture and transport, and respiration; a specialised excretory system is absent.',
  'The excluded function is Removal of nitrogenous waste by specialised excretory organs.',
  ['Locomotion is one of the water vascular system’s functions.','Food capture and transport are included in its functions.','Respiration is included in the NCERT list of functions.'],
  'Echinoderms lack a specialised excretory system; this does not mean wastes are never eliminated.')
q('C4.2','Which statements about echinoderms are correct?\nI. All are marine.\nII. Their ossicles form an exoskeleton.\nIII. Development includes a free-swimming larva.',
  ['I and II only','II and III only','I, II and III','I and III only'],4,
  'Echinoderms are marine and develop indirectly through a free-swimming larva; calcareous ossicles form an endoskeleton.',
  'Marine habitat and larval development are correct, while the exoskeleton claim is false: I and III only.',
  ['Ossicles form an endoskeleton, and the larval-development statement is also true.','This accepts the false exoskeleton claim and omits the true marine-habitat claim.','The ossicle statement is false, so all three cannot be accepted.'],
  'Spiny skin does not make the echinoderm skeleton an exoskeleton.',
  'Check habitat, skeletal position and developmental stage separately.')

q('C5.1','In Saccoglossus, the anterior-to-posterior body divisions are',
  ['proboscis, collar, trunk','head, thorax, abdomen','head, foot, visceral hump','collar, proboscis, trunk'],1,
  'Saccoglossus is a hemichordate whose cylindrical body has an anterior proboscis followed by a collar and a long trunk.',
  'The ordered divisions are proboscis, collar, trunk.',
  ['Head, thorax and abdomen is the familiar insect division.','Head, foot and visceral hump refers to the molluscan body plan.','The proboscis lies anterior to the collar, not behind it.'],
  'A hemichordate proboscis precedes the collar.')
q('C5.2','Which combination supports placing Balanoglossus among non-chordates despite its gill slits?',
  ['True notochord; closed circulation','Dorsal hollow nerve cord; vertebral column','Stomochord; open circulation','Post-anal tail; mammary glands'],3,
  'Balanoglossus has a stomochord rather than a true notochord, and its circulation is open.',
  'Its hemichordate character combination is Stomochord; open circulation.',
  ['This substitutes a true notochord and closed circulation for the hemichordate features.','A vertebral column and a chordate-type dorsal hollow cord are not its diagnostic combination.','These are chordate and mammalian features, not the hemichordate diagnosis.'],
  'Gill slits alone cannot establish chordate identity.')

q('D1.1','Which combination identifies the chordate arrangement of nerve cord and heart?',
  ['Ventral solid nerve cord; dorsal heart','Dorsal hollow nerve cord; ventral heart','Dorsal solid nerve cord; ventral heart','Ventral hollow nerve cord; dorsal heart'],2,
  'The standard chordate plan has a single dorsal hollow nerve cord and a ventrally located heart.',
  'The chordate arrangement is Dorsal hollow nerve cord; ventral heart.',
  ['This is the non-chordate contrast in the NCERT comparison.','The heart position is correct, but the chordate nerve cord is hollow.','Both the nerve-cord position and the heart position are reversed.'],
  'In the chordate comparison, the nerve cord is dorsal and the heart is ventral.')
q('D1.2','Assertion (A): Branchiostoma is a chordate without a vertebral column.\nReason (R): Every animal with a notochord must possess a vertebral column.',AR,3,
  'Branchiostoma has a persistent notochord but lacks a vertebral column; chordates include non-vertebrate subphyla.',
  'The assertion is true and the supposed universal requirement is false: A is true but R is false.',
  ['The reason falsely equates notochord possession with vertebral-column possession.','The reason is false, so this is not a case of two true but unrelated propositions.','The assertion is true and the reason is false, reversing these proposed truth values.'],
  'Vertebrata is a subset of Chordata.',
  'Check the example first, then test whether the reason wrongly generalises a vertebrate feature.')

q('D2.1','In an ascidian, notochord occurrence is restricted to the',
  ['adult trunk','adult tail','larval head and trunk','larval tail'],4,
  'Ascidians belong to Urochordata, in which the notochord occurs only in the larval tail.',
  'The stage and region are the larval tail.',
  ['The ascidian adult trunk does not retain the notochord.','Notochord occurrence is restricted to the larval rather than adult stage.','This incorrectly extends the urochordate notochord into the head and trunk.'],
  'Urochordata restricts notochord occurrence by both stage and body region.')
q('D2.2','Which statements about protochordates are correct?\nI. Branchiostoma retains a head-to-tail notochord throughout life.\nII. Salpa has a notochord only in its larval tail.\nIII. Both develop an adult vertebral column.',
  ['I and II only','I and III only','II and III only','I, II and III'],1,
  'Branchiostoma is a cephalochordate and Salpa a urochordate; neither belongs to Vertebrata.',
  'The two notochord descriptions are correct, while the vertebral-column claim is false: I and II only.',
  ['The vertebral-column claim is false and the Salpa statement is true in the NCERT account.','The Branchiostoma statement is true and the vertebral-column claim is false.','Protochordates do not develop the adult vertebral column asserted here.'],
  'Cephalochordates and urochordates differ in notochord persistence and extent.',
  'Assign each genus to its subphylum and then check the three claims.')

q('D3.1','Which feature separates Petromyzon from jawed fishes?',
  ['A closed circulatory system','Gill respiration','A circular sucking mouth without jaws','A cartilaginous skeleton'],3,
  'Petromyzon is a cyclostome, a jawless vertebrate with a circular sucking mouth.',
  'Its distinguishing feature is A circular sucking mouth without jaws.',
  ['Closed circulation also occurs in jawed fishes.','Jawed fishes also respire using gills.','Cartilage also forms the skeleton of jawed Chondrichthyes.'],
  'Agnatha is diagnosed by absence of jaws, not simply by cartilage.')
q('D3.2','Which sequence agrees with the NCERT life history of marine cyclostomes?',
  ['Sea spawning → adult freshwater migration → larval ocean return','Freshwater spawning → adult death → larval metamorphosis and ocean return','Freshwater spawning → adult ocean return → larval freshwater residence','Sea spawning → adult death → larval freshwater migration'],2,
  'NCERT describes marine cyclostomes migrating to freshwater to spawn, adults dying shortly afterwards, and larvae returning to the ocean after metamorphosis.',
  'The matching sequence is Freshwater spawning → adult death → larval metamorphosis and ocean return.',
  ['Spawning occurs in freshwater, not in the sea.','NCERT describes post-spawning adult death rather than adult ocean return.','This reverses the spawning habitat and the direction of larval return.'],
  'Separate the adult spawning migration from the post-metamorphic larval return.')

q('E1.1','Which pair of features supports identifying a fish as Labeo rather than Scoliodon?',
  ['Placoid scales and covered gills','Cartilage and separate gill slits','Placoid scales and ventral mouth','Bony skeleton and operculum'],4,
  'Labeo is a bony fish with an operculum, whereas Scoliodon has cartilage, placoid scales and separate uncovered gill slits.',
  'The Labeo combination is Bony skeleton and operculum.',
  ['Placoid scales are a cartilaginous-fish feature, although covered gills fit Labeo.','Both features describe Scoliodon rather than Labeo.','Both placoid scales and a ventral mouth point to Scoliodon.'],
  'Use skeleton, scales and gill covering together when comparing fish classes.')
q('E1.2','Assertion (A): The air bladder in Labeo helps regulate buoyancy.\nReason (R): Labeo has a bony endoskeleton.',AR,2,
  'Labeo is an osteichthyan with a bony skeleton and an air bladder serving buoyancy regulation.',
  'Both facts are true, but skeletal composition does not explain the air bladder’s hydrostatic role: Both A and R are true but R is not the correct explanation of A.',
  ['The bony skeleton does not explain how the air bladder regulates buoyancy.','The reason is true: Labeo has a bony endoskeleton.','The assertion is true: the air bladder does help regulate buoyancy.'],
  'Two correct features of the same class need not explain each other.',
  'Evaluate both facts, then test whether the reason explains the stated function.')
q('E1.3','Which structure and fertilisation pattern are correctly paired for a male shark?',
  ['Pelvic claspers; internal fertilisation','Pelvic claspers; external fertilisation','Operculum; internal fertilisation','Air bladder; external fertilisation'],1,
  'Male cartilaginous fishes bear claspers on pelvic fins; fertilisation is internal.',
  'The correct pair is Pelvic claspers; internal fertilisation.',
  ['Claspers are associated with internal rather than external fertilisation.','The NCERT shark has separate gill slits without an operculum.','An air bladder is absent in sharks, and their fertilisation is internal.'],
  'Do not transfer the usual bony-fish reproductive pattern to sharks.')
q('E1.4','Match the fish genera with their common names.\nP. Pristis\nQ. Exocoetus\nR. Hippocampus\nS. Scoliodon\n1. Sea horse\n2. Dog fish\n3. Saw fish\n4. Flying fish',
  ['P-3, Q-1, R-4, S-2','P-2, Q-4, R-1, S-3','P-3, Q-4, R-1, S-2','P-4, Q-3, R-2, S-1'],3,
  'Pristis is saw fish, Exocoetus flying fish, Hippocampus sea horse and Scoliodon dog fish.',
  'The complete matching is P-3, Q-4, R-1, S-2.',
  ['This interchanges the common names of Exocoetus and Hippocampus.','This interchanges the common names of Pristis and Scoliodon.','This mismatches all four genera with their listed common names.'],
  'Fish common names can refer to members of different skeletal classes.',
  'Match each genus independently before checking the complete code.')

q('E2.1','Which limbless animal has lungs and moist, scaleless skin?',
  ['Naja','Ichthyophis','Anguilla','Pheretima'],2,
  'Ichthyophis is a limbless amphibian with lungs and moist, scaleless skin.',
  'The combined characters identify Ichthyophis.',
  ['Naja has lungs but dry, cornified, scaly skin.','Anguilla breathes through gills rather than lungs.','Pheretima has moist skin but lacks lungs; it exchanges gases through its body surface.'],
  'Absence of limbs alone cannot distinguish a snake from a limbless amphibian.')
q('E2.2','Which reptile differs from Calotes in having a fully four-chambered heart?',
  ['Testudo','Vipera','Hemidactylus','Alligator'],4,
  'Most reptiles have a three-chambered heart; crocodilians are the four-chambered exception.',
  'The listed crocodilian is Alligator.',
  ['Testudo is a tortoise and has the usual reptilian heart pattern.','Vipera is a snake and has the usual reptilian heart pattern.','Hemidactylus is a lizard and has the usual reptilian heart pattern.'],
  'The crocodilian exception includes crocodiles and alligators.')
q('E2.3','Dry cornified skin with epidermal scales best distinguishes Calotes from',
  ['Salamandra','Naja','Testudo','Crocodilus'],1,
  'Calotes is a reptile with dry cornified skin; Salamandra is an amphibian with moist scaleless skin.',
  'The contrasting animal is Salamandra.',
  ['Naja is also a reptile with dry cornified skin and epidermal scales.','Testudo is also a reptile with cornified skin and epidermal scales or scutes.','Crocodilus is also a reptile with dry skin and scutes.'],
  'Body covering helps distinguish amphibians from reptiles despite shared ectothermy.')
q('E2.4','Which reproductive contrast between Rana and Calotes is correct?',
  ['Internal fertilisation in Rana; external in Calotes','Direct development in Rana; indirect in Calotes','External fertilisation in Rana; internal in Calotes','Viviparity in Rana; oviparity in Calotes'],3,
  'The NCERT account pairs amphibians with external fertilisation and indirect development, and reptiles with internal fertilisation and direct development.',
  'The correct contrast is External fertilisation in Rana; internal in Calotes.',
  ['This reverses the usual amphibian and reptilian fertilisation patterns.','This reverses the NCERT developmental patterns.','Rana is oviparous rather than viviparous.'],
  'Egg-laying alone does not distinguish amphibians from reptiles.')

q('E3.1','Which feature of Columba is directly associated with reducing skeletal weight for flight?',
  ['Crop and gizzard','Pneumatic long bones','Scales on hindlimbs','Four-chambered heart'],2,
  'Pneumatic bones are hollow bones containing air cavities and are part of the avian flight adaptations.',
  'The skeletal feature is Pneumatic long bones.',
  ['Crop and gizzard are digestive chambers rather than skeletal weight adaptations.','Hindlimb scales are a body-covering character rather than a lightening of the skeleton.','A four-chambered heart is a circulatory feature, not a reduction in skeletal weight.'],
  'Relate each flight adaptation to the particular function asked for.')
q('E3.2','Which combination correctly describes a typical bird’s gland and digestive chambers?',
  ['Sweat glands; crop and gizzard','Oil gland near tail; rumen and reticulum','Mammary glands; crop and gizzard','Oil gland near tail; crop and gizzard'],4,
  'Bird skin is generally glandless except for an oil gland at the tail base; the digestive tract includes crop and gizzard.',
  'The correct combination is Oil gland near tail; crop and gizzard.',
  ['Sweat glands are not the characteristic avian skin gland.','Rumen and reticulum are not the bird’s additional digestive chambers.','Mammary glands identify mammals rather than birds.'],
  'The tail-base oil gland and the crop–gizzard pair are distinct avian characters.')
q('E3.3','Which claim about Struthio is incorrect?',
  ['Its flightlessness excludes it from Aves','Its body bears feathers','Its development is direct','It lays eggs'],1,
  'Struthio is the ostrich, a flightless bird; feathers, oviparity and direct development remain avian characters.',
  'The incorrect claim is Its flightlessness excludes it from Aves.',
  ['Feathers are a characteristic feature of Struthio as a bird.','Birds, including Struthio, have direct development.','Struthio is oviparous, as are other birds.'],
  'Flight is not universal in Aves.')

q('E4.1','Which trait identifies a mammal even when flight or aquatic life obscures its body form?',
  ['Warm-blooded nature','A four-chambered heart','Milk-producing mammary glands','Respiration through lungs'],3,
  'Birds share homeothermy, four-chambered hearts and lungs with mammals, but mammary glands are diagnostic of mammals.',
  'The identifying trait is Milk-producing mammary glands.',
  ['Birds are also warm-blooded, so this is not uniquely mammalian.','Birds and crocodilians also have four-chambered hearts.','Lungs occur in several vertebrate classes, including birds and reptiles.'],
  'A diagnostic character must distinguish the group from plausible alternatives.')
q('E4.2','Assertion (A): Ornithorhynchus belongs to Mammalia despite laying eggs.\nReason (R): It has hair and milk-producing mammary glands.',AR,1,
  'Ornithorhynchus is an oviparous mammal; hair and mammary glands establish mammalian identity despite the reproductive exception.',
  'Both statements are true and the diagnostic traits explain the classification: Both A and R are true and R is the correct explanation of A.',
  ['The reason supplies the mammalian diagnostic traits and does explain the assertion.','The reason is true: the platypus has hair and mammary glands.','The assertion is true; egg-laying does not exclude an animal from Mammalia.'],
  'Viviparity is usual in mammals but is not universal.',
  'Check whether the reason gives diagnostic characters that outweigh the reproductive exception.')
q('E4.3','Which pair contains an aerial mammal followed by an aquatic mammal?',
  ['Exocoetus and Delphinus','Pteropus and Balaenoptera','Pteropus and Hippocampus','Psittacula and Balaenoptera'],2,
  'Pteropus is the flying fox, a mammal; Balaenoptera is the blue whale, also a mammal.',
  'The correctly ordered mammalian pair is Pteropus and Balaenoptera.',
  ['Exocoetus is a bony fish, although Delphinus is a mammal.','Hippocampus is a bony fish rather than an aquatic mammal.','Psittacula is a bird rather than an aerial mammal.'],
  'Flying fox is a mammal; flying fish and sea horse are fishes.')

q('E5.1','Which trait is shared by Psittacula and Ornithorhynchus but absent in Calotes?',
  ['Internal fertilisation','Oviparity','Respiration by lungs','Homeothermy'],4,
  'The parrot is a bird and the platypus is a mammal; both regulate body temperature, whereas the lizard Calotes is poikilothermous.',
  'The shared trait that separates them from Calotes is Homeothermy.',
  ['Internal fertilisation occurs in all three listed animals.','The platypus, parrot and lizard are all oviparous in this comparison.','All three respire through lungs, so this does not separate Calotes.'],
  'A shared trait must also satisfy any exclusion required by the stem.')
q('E5.2','Which animal–character combination remains correct when reproductive and skeletal exceptions are considered?',
  ['Ornithorhynchus — oviparity, hair, mammary glands','Alligator — poikilothermy, dry scales, three-chambered heart','Scoliodon — cartilage, placoid scales, external fertilisation','Spongilla — choanocytes, marine habitat, intracellular digestion'],1,
  'Platypus is an egg-laying mammal; alligator has a four-chambered heart, shark fertilisation is internal and Spongilla is freshwater.',
  'Only the complete platypus bundle survives all checks: Ornithorhynchus — oviparity, hair, mammary glands.',
  ['Alligator has a four-chambered heart despite being a poikilothermic reptile.','Scoliodon has internal fertilisation despite its cartilaginous skeleton and placoid scales.','Spongilla is a freshwater sponge, not a marine example.'],
  'One false character invalidates an otherwise plausible diagnostic bundle.',
  'Check every character in each bundle, paying particular attention to named exceptions.')

assert set(items)==set(meta), (set(meta)-set(items),set(items)-set(meta))
(P/'drafts').mkdir(exist_ok=True)
for m in tree['models']:
    for lv in m['levels']:
        data={'items':[items[v['code']] for v in lv['variants']]}
        (P/'drafts'/f"{lv['code']}.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
print('Wrote',len(items),'questions in',sum(len(m['levels']) for m in tree['models']),'levels')
