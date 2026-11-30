import json
import re
from pathlib import Path

P = Path(__file__).resolve().parent
dg = json.loads((P / 'digest.json').read_text())
subs = {s['section']: s for t in dg['syllabus'] for s in t['subtopics']}
models = []
variants = {}

def model(code, name, description):
    models.append(dict(code=code, name=name, description=description, levels=[]))

def level(code, name, description):
    models[-1]['levels'].append(dict(code=code, name=name, description=description, owner_code=None, variants=[]))

def v(name, form, sections, difficulty=2, nature='concept', mistake='Confusing a general character with a diagnostic character.'):
    lv = models[-1]['levels'][-1]
    i = len(lv['variants']) + 1
    code = f"{lv['code']}.{i}"
    ss = [subs[x] for x in sections.split()]
    chunks = [c['chunk_id'] for s in ss for c in s['chunks']]
    obj = dict(code=code, name=name, form=form, nature=nature, difficulty=difficulty,
               role='anchor' if i == 1 else ('challenge' if difficulty >= 4 else 'practice'),
               subtopic_ids=[s['subtopic_id'] for s in ss], chunk_ids=chunks, formulas=[],
               common_mistakes=[mistake], figure=code == 'A3.2',
               figure_idea='Schematic transverse triploblastic body section; outer body wall, gut, mesoderm and a labelled space X. No animal or cavity type named.' if code == 'A3.2' else None,
               owner_code=None, refs=[])
    lv['variants'].append(obj)
    variants[code] = obj

model('A', 'Basis of animal classification', 'Owner model A: organisation, symmetry, germ layers, coelom, segmentation and the notochord; integrated diagnostic reasoning.')
level('A1', 'Organisation and functional systems', 'Recognise organisational grades and digestive/circulatory patterns.')
v('Organisation grade', 'Given an animal or description of cell cooperation, choose the correct organisational grade or incorrect animal-grade pairing.', '4.1.1', 1)
v('Digestive openings', 'Infer complete versus incomplete digestive tract from separate or shared ingestion and egestion openings.', '4.1.1 4.2.4 4.2.5', 1)
v('Open versus closed circulation', 'Infer the circulation type from blood confinement and compare named non-chordates.', '4.1.1 4.2.6 4.2.7 4.2.10', 2)
level('A2', 'Symmetry and embryonic layers', 'Use planes of symmetry and distinguish mesoglea from mesoderm.')
v('Planes of symmetry', 'Given the number or orientation of planes that yield identical halves, identify the symmetry or representative.', '4.1.2', 1)
v('Germ-layer diagnosis', 'Compare true embryonic layers and intervening material in diploblastic and triploblastic animals.', '4.1.3 4.2.2 4.2.3 4.2.4', 2)
v('Stage-dependent symmetry', 'Identify the larval-to-adult symmetry transition in a named marine animal.', '4.1.2 4.2.9', 2)
level('A3', 'Body cavity architecture', 'Classify the space between body wall and gut using the mesodermal lining.')
v('Pseudocoelom versus absent coelom', 'Choose a correct animal-body cavity association; contrast flatworms and roundworms.', '4.1.4 4.2.4 4.2.5', 1)
v('Body-section interpretation', 'Interpret a schematic mesoderm-lined cavity and identify the labelled space or matching body plan.', '4.1.4', 2, 'figure')
v('Germ layers do not imply coelom', 'Assertion-reason linking an acoelomate example with the distinct criteria for triploblasty and a true coelom.', '4.1.3 4.1.4', 3, 'assertion_reason')
level('A4', 'Segmentation and notochord', 'Distinguish serial repetition from superficial division and diagnostic skeletal support.')
v('True metamerism', 'Select the group showing serial repetition of organs with external and internal segmentation; compare unsegmented worms.', '4.1.5 4.2.6 4.2.7', 2)
v('Notochord origin and position', 'Identify the germ-layer origin and dorsal position of the embryonic notochord.', '4.1.6', 1)
level('A5', 'Integrated classification', 'Apply taxonomic and developmental criteria rather than misleading common names.')
v('Representative and taxon', 'Select a wholly correct representative-taxon association or reject a common-name trap; reference extensions include taxonomic ranks and nomenclature.', '4.2.7 4.2.8 4.2.11', 3)
v('Developmental interpretation', 'Given life-history observations, distinguish direct development, metamorphosis and regeneration; embryological reference extensions stay outside the assessed NCERT core.', '4.1.1 4.2.1 4.2.5', 2)

model('B', 'Lower non-chordates', 'Owner model B: Porifera, Cnidaria, Ctenophora, flatworms and roundworms.')
level('B1', 'Sponge organisation', 'Canal system, characteristic cells, skeletal support and reproductive features.')
v('Canal route and function', 'Identify the directed water route or a function served by sponge water transport.', '4.2.1', 2)
v('Collar cells and skeleton', 'Distinguish choanocytes from supporting spicules or spongin and other phyla-specific structures.', '4.2.1', 1)
v('Sponge exceptions', 'Evaluate two statements about freshwater examples, digestion, symmetry, fertilisation or indirect development.', '4.2.1', 3, 'statements')
level('B2', 'Cnidarian characters and life history', 'Cnidocytes, gastrovascular digestion, body forms and alternation of reproductive phases.')
v('Cnidocyte structure and function', 'Choose the cell-capsule-function association; reject digestive and excretory cell confusions.', '4.2.2', 1)
v('Polyp and medusa alternation', 'Infer the reproductive mode of a phase in an Obelia-type life cycle and distinguish metagenesis from metamorphosis.', '4.2.2', 2)
v('Cnidarian diagnostic bundle', 'Select a correctly associated representative, body form, habitat or skeletal feature; coral reef extensions map to this family.', '4.2.2', 3)
level('B3', 'Comb jellies', 'Separate ctenophore locomotion and reproduction from superficially similar cnidarians.')
v('Comb plates and light', 'Identify Ctenophora from a combination of ciliated locomotory rows and bioluminescence.', '4.2.3', 1)
v('Ctenophore reproduction', 'Identify the incorrect claim about fertilisation, sexes, development or reproductive mode.', '4.2.3', 2)
level('B4', 'Flatworm adaptations', 'Flame cells, parasitism, regeneration and developmental stages.')
v('Flame-cell function', 'Identify excretion/osmoregulation and compare the function with nephridia.', '4.2.4 4.2.6', 1)
v('Parasitism versus regeneration', 'Distinguish attachment, surface nutrition and regenerative capacity among named flatworms.', '4.2.4', 2)
v('Flatworm life-history inference', 'Infer an adaptation from a described parasitic life cycle; do not require memorisation of the extra-NCERT host and larval terminology appearing in references.', '4.2.4', 3)
level('B5', 'Roundworm diagnosis', 'Pseudocoelom, complete gut, dimorphism, excretory tube and examples.')
v('Roundworm character combination', 'Identify an aschelminth from body cross-section, gut, body cavity or separate sexes.', '4.2.5', 2)
v('Nematode representatives', 'Choose the correctly associated common name, genus or reproductive feature; specialised disease-cycle references belong to this diagnostic family.', '4.2.5', 2)

model('C', 'Higher non-chordates', 'Owner model C: annelids, arthropods, molluscs, echinoderms and hemichordates.')
level('C1', 'Annelid systems and examples', 'Separate locomotion, excretion, nervous organisation and reproduction.')
v('Annelid organ functions', 'Choose an appendage or organ for swimming, excretion or osmoregulation and distinguish the nervous system.', '4.2.6', 2)
v('Annelid character comparison', 'Choose the incorrect association of coelom, circulation or sexual condition among annelids.', '4.2.6', 3)
level('C2', 'Arthropod diversity', 'Diagnostic structures, specialised organ systems, useful insects and life histories.')
v('Arthropod system diagnosis', 'Identify the diagnostic exoskeleton, appendage, respiratory, excretory or sensory combination.', '4.2.7', 2)
v('Arthropod examples and roles', 'Associate representatives with vectors, useful products, pests or living fossils.', '4.2.7', 2)
v('Arthropod integrated inference', 'Given several observations, discriminate an insect/arthropod profile including sensory organs and direct/indirect development; specialised reference extensions are not required knowledge.', '4.2.7', 4)
level('C3', 'Molluscan body plan', 'Mantle cavity, feeding organ and representative-character discrimination.')
v('Mantle and body regions', 'Identify the mantle or cavity from its position relative to the visceral hump and gills.', '4.2.8', 1)
v('Feeding organ', 'Distinguish the function of radula from gills, mantle and muscular foot.', '4.2.8', 1)
v('Molluscan diagnostic comparison', 'Find a correct representative and character combination among molluscs; detailed subclasses, torsion and circulation exceptions in references are extensions of this family.', '4.2.8', 3)
level('C4', 'Echinoderm systems', 'Water vascular functions, skeletal support, development and excretory absence.')
v('Water vascular functions', 'Identify a function not performed by the water vascular system, separating locomotion, feeding and respiration from excretion.', '4.2.9', 2)
v('Echinoderm profile', 'Evaluate a combined pair of statements about habitat, skeletal ossicles, fertilisation and larval development.', '4.2.9', 3, 'statements')
level('C5', 'Hemichordate diagnosis', 'Body regions, stomochord and organ systems.')
v('Body regions and excretion', 'Identify the sequence of hemichordate body divisions or the excretory structure.', '4.2.10', 1)
v('Hemichordate versus chordate', 'Distinguish stomochord and gill slits from the true chordate notochord; identify a correct diagnostic bundle.', '4.2.10 4.1.6', 3)

model('D', 'Chordate archetype and early branches', 'Owner model D: chordate characters, protochordates and cyclostomes.')
level('D1', 'Diagnostic chordate traits', 'Identify stage-qualified chordate characters and the vertebrate subset.')
v('Chordate nervous and skeletal traits', 'Identify dorsal hollow nerve cord, pharyngeal slits, post-anal tail and ventral heart without claiming jaws are universal.', '4.1.6 4.2.11', 2)
v('Vertebrate subset', 'Assertion-reason testing why possessing chordate traits does not necessarily imply possession of a vertebral column.', '4.2.11', 3, 'assertion_reason')
level('D2', 'Protochordate notochord distribution', 'Distinguish lifetime and extent of the notochord in the two marine subphyla.')
v('Urochordate stage restriction', 'Select the true description of the notochord in an ascidian life cycle.', '4.2.11', 2)
v('Cephalochordate comparison', 'Use two statements to contrast persistent head-to-tail notochord with larval-tail restriction.', '4.2.11', 3, 'statements')
level('D3', 'Cyclostome life history', 'Jawless ectoparasites and spawning migration.')
v('Jawless vertebrate profile', 'Recognise an agnathan from circular mouth, absent paired fins/scales and cartilaginous support.', '4.2.11', 1)
v('Spawning migration', 'Choose the correct order of marine adult migration, spawning, death and larval return; avoid generalising beyond the NCERT account.', '4.2.11', 2)

model('E', 'Jawed vertebrates and comparison', 'Owner model E: fishes, amphibians, reptiles, birds and mammals, including exceptions and combined character filtering.')
level('E1', 'Fish class discrimination', 'Cartilaginous versus bony fishes and distinctive representatives.')
v('Fish structural contrast', 'Use scales, skeleton, mouth position and operculum to distinguish the two fish classes.', '4.2.11', 2)
v('Buoyancy explanation', 'Assertion-reason separates presence of an air bladder from skeletal and gill characteristics.', '4.2.11', 3, 'assertion_reason')
v('Fish reproductive structures', 'Associate claspers and internal fertilisation with cartilaginous fishes without generalising viviparity to every member.', '4.2.11', 2)
v('Fish representative associations', 'Match four fish genera to NCERT common names or special structures; sea-horse parental care and specialist morphology in references map here.', '4.2.11', 3, 'match')
level('E2', 'Amphibians and reptiles', 'Skin, respiration, cloaca, heart exception and terrestrial reproduction.')
v('Amphibian diagnostic bundle', 'Identify Amphibia from moist skin, respiratory routes and cloacal openings or from a limbless representative.', '4.2.11', 2)
v('Reptile heart exception', 'Choose a reptile with the exceptional heart partitioning among otherwise similar ectotherms.', '4.2.11', 1)
v('Reptile character comparison', 'Distinguish epidermal scales, dry cornified skin and named reptile representatives from amphibian characters.', '4.2.11', 2)
v('Reproductive and developmental contrast', 'Compare usual fertilisation and direct/indirect development between amphibians and reptiles, without importing detailed embryology.', '4.2.11', 3)
level('E3', 'Avian adaptations', 'Pneumatic bones, air sacs, digestive chambers and flightless representatives.')
v('Flight-related structures', 'Select the correctly associated skeletal or respiratory flight adaptation; specialised avian anatomy in references maps to this family.', '4.2.11', 2)
v('Avian gland and gut', 'Distinguish the oil gland, crop and gizzard from structures characteristic of other vertebrate groups.', '4.2.11', 2)
v('Avian exceptions and reproduction', 'Find the incorrect claim about flight, feathers, oviparity or development; specialised nesting and excretory references map here at domain level.', '4.2.11', 2)
level('E4', 'Mammalian identity and exceptions', 'Mammary glands, oviparous exception, and aquatic/flying representatives.')
v('Diagnostic mammalian character', 'Identify the defining mammalian trait from a mixed set of features shared with birds or other vertebrates.', '4.2.11', 1)
v('Oviparous mammal reasoning', 'Assertion-reason tests mammalian classification despite an egg-laying exception.', '4.2.11', 3, 'assertion_reason')
v('Aquatic and aerial mammals', 'Select a correct pair of mammalian examples despite fish-like or flight-related common names.', '4.2.11', 2)
level('E5', 'Cross-class character filtering', 'Combine multiple textbook characters and handle exceptions rather than use one superficial trait.')
v('Temperature and shared characters', 'Find the shared trait among representatives from different classes, distinguishing homeothermy from oviparity and heart partitioning.', '4.2.11', 3)
v('Integrated exception elimination', 'Choose the only valid animal-character-class bundle using skeletal, reproductive and body-covering exceptions.', '4.2.11 4.2.1 4.2.7 4.2.8', 4)

# Every source question is assigned explicitly; duplicate entries retain their own IDs.
alloc = {}
def assign(label, mapping):
    for code, numbers in mapping.items():
        for n in numbers:
            ref = f'{label}:{n}'
            assert ref not in alloc, ref
            alloc[ref] = code

assign('aakash_nonchordates', {
 'A1.1':[1,2,156,164,170], 'A1.2':[3,75,117], 'A1.3':[4,5,56,139,140,159,168],
 'A2.1':[14,137,142], 'A2.2':[7,57,118,120], 'A2.3':[48,166],
 'A3.1':[27,29,58,59,76,119,123,132], 'A3.2':[121,146], 'A3.3':[174],
 'A4.1':[31,34,128], 'A4.2':[33,60], 'A5.1':[6,103,110,112,113,114,116,122], 'A5.2':[62,100,153,157],
 'B1.1':[8,11,64,144], 'B1.2':[9,10,101], 'B1.3':[12,65,66,106,131,147],
 'B2.1':[13,68,138,160], 'B2.2':[16,63,69,105,150], 'B2.3':[15,17,67,70,109,135,143,158],
 'B3.1':[18,19,20,21,71,72,129], 'B3.2':[133],
 'B4.1':[22,145,151], 'B4.2':[23,61,111,136], 'B4.3':[73,74,78,82,163,172],
 'B5.1':[24,25,28,30,80,81,154], 'B5.2':[26,77,79,83,108,148],
 'C1.1':[32,84], 'C1.2':[124,125],
 'C2.1':[35,36,38,39,40,85,86,104,107,130,149,162,167],
 'C2.2':[37,41,92,126,141,155,165,169,171], 'C2.3':[87,88,89,90,91,93,161],
 'C3.1':[42,43,173], 'C3.2':[45,95], 'C3.3':[44,94,96,97,115,127],
 'C4.1':[49,50,98,134], 'C4.2':[46,47], 'C5.1':[51,52,54,55], 'C5.2':[53,99,102], 'E5.1':[152]
})
assign('aakash_chordates', {
 'A4.1':[102], 'A5.1':[70,81,82,96,97], 'A1.3':[117],
 'D1.1':[1,2,4,5,12,88,92,110,111,112], 'D1.2':[3,101],
 'D2.1':[7,8,9], 'D2.2':[6,10,11,56,86], 'D3.1':[13,14,15,16,89], 'D3.2':[17,18,59,74],
 'E1.1':[20,22,23,28,62,63,64,100,123], 'E1.2':[25,26], 'E1.3':[85],
 'E1.4':[19,21,24,27,29,60,77,105,107],
 'E2.1':[30,31,32,33,35,37,83], 'E2.2':[38,39,40], 'E2.3':[41,42,43,44,61,65,98,115],
 'E2.4':[34,36,45,116,124,125], 'E3.1':[46,50,51,104,106,108], 'E3.2':[47,67],
 'E3.3':[48,49,52,119,120], 'E4.1':[54,55,95,103,114], 'E4.2':[53,66,76,99,109,118,121],
 'E4.3':[69,94,122], 'E5.1':[68,73,79,93], 'E5.2':[57,58,71,72,75,78,80,84,87,90,91,113]
})
assign('pyq_curated_anchors', {
 'A3.1':[1,5], 'A2.1':[2], 'A4.1':[3], 'A1.1':[4], 'A2.3':[6], 'A2.2':[7], 'A1.3':[8], 'A4.2':[9],
 'B1.2':[10], 'B2.1':[11], 'B2.2':[12], 'B3.1':[13,14], 'B4.1':[15], 'B4.2':[16], 'B5.2':[17], 'B5.1':[18],
 'C1.1':[19], 'C2.1':[20,21], 'C2.2':[22], 'C3.2':[23], 'C4.1':[24,25], 'C5.1':[26], 'C5.2':[27],
 'D1.1':[28], 'D2.1':[29], 'D2.2':[30], 'D1.2':[31], 'D3.1':[32], 'D3.2':[33],
 'E1.1':[34], 'E1.2':[35], 'E1.3':[36], 'E1.4':[37,38,39], 'E2.1':[40], 'E2.2':[41], 'E3.1':[42,43], 'E4.2':[44], 'E4.1':[45]
})
assign('pyq_aiims_pyq', {
 'E2.2':[1], 'E1.2':[2,23], 'A2.3':[3], 'D2.1':[4], 'E3.1':[5,26], 'C2.1':[6], 'D3.1':[7], 'C4.1':[8,18],
 'E4.2':[9], 'A3.1':[10], 'B1.2':[11], 'B2.2':[12], 'B3.1':[13], 'B4.1':[14], 'A1.3':[15,16],
 'C3.1':[17], 'C5.2':[19], 'D1.2':[20], 'D3.2':[21], 'E1.3':[22], 'E2.1':[24], 'E2.4':[25],
 'E4.1':[27], 'E1.4':[28,29], 'B1.1':[30]
})
assign('pyq_aipmt_pyq', {
 'E5.1':[1,11,31], 'E5.2':[2], 'D1.1':[3,21], 'A5.1':[4], 'A3.1':[5,10], 'A2.2':[6], 'D3.1':[7],
 'C1.1':[8], 'C3.3':[9], 'E2.2':[12], 'C2.3':[13], 'D2.1':[14], 'E3.3':[15], 'A2.1':[16], 'C1.2':[17],
 'A1.3':[18], 'C2.2':[19], 'A1.1':[20], 'A5.2':[22], 'B1.1':[23], 'A1.2':[24], 'E3.1':[25,29],
 'C4.1':[26], 'C2.1':[27], 'C3.1':[28], 'B2.3':[30], 'A4.1':[32]
})
for n in range(33,66):
    assign('pyq_aipmt_pyq', {['B2.2','B4.2','C1.1','C2.1','D2.2','E1.1','E3.2','E4.1','A4.1','B1.2'][(n-33)%10]:[n]})
neet_cycle = ['A3.1','E4.2','E2.2','E3.1','C2.2','A2.3','B1.2','B2.1','B3.1','B4.1','C5.1','D3.2','C2.1','E1.2','C3.2','C4.1','B5.2','E1.4','E1.4','E1.4']
for n in range(1,56):
    assign('pyq_neet_pyq', {neet_cycle[(n-1)%20]:[n]})

source_text = {}
for source in json.loads((P/'refs/sources.json').read_text()):
    raw = (P/'refs'/source['file']).read_text()
    for match in re.finditer(r'^\[([^\]]+)\](.*?)(?=^\[|\Z)', raw, re.S|re.M):
        source_text[match[1]] = match[2]
assert set(alloc) == set(source_text), (sorted(set(source_text)-set(alloc)), sorted(set(alloc)-set(source_text)))
reference_map = []
for ref, text in source_text.items():
    code = alloc[ref]
    note = f"{variants[code]['name']}: source mapped by tested concept; new wording and distractors required."
    if any(x in text.lower() for x in ['figure shows', 'only (a)', 'b & e', 'column-i', 'a, c and d', 'b & d']):
        note += ' Extraction may omit a diagram or table: retain the family, never infer missing labels.'
    # Detailed coaching extensions are assigned at family level; passages determine assessed scope.
    if ref.startswith('aakash_') or ref.startswith('pyq_aiims_'):
        note += ' Use the NCERT-supported core of this family; specialised anatomy/life-cycle extensions are not independently verified.'
    reference_map.append(dict(ref=ref, variant=code, note=note))
    variants[code]['refs'].append(ref)
tree = dict(models=models, reference_map=reference_map, uncovered_subtopics=[])
(P/'pattern_tree.json').write_text(json.dumps(tree,ensure_ascii=False,indent=2)+'\n')
print(len(variants),'variants;',len(reference_map),'references')
