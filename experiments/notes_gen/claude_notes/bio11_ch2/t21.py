from build import *

intro = [
    P("in-p1", "Every classification system groups organisms by shared characters. The goal has stayed the same; what has "
               "changed is **which characters count**. Each time biologists understood cells, nutrition and evolution "
               "better, the groups were redrawn. This chapter is the story of that redrawing, ending in "
               "==Whittaker's five kingdoms==."),
    L("in-l1", [
        "**Practical grouping.** The earliest classifications were instinctive, based on use for food, shelter and "
        "clothing, not on scientific criteria.",
        {"text": "**Aristotle**: the first attempt on a scientific basis, using simple morphological characters.",
         "sub": ["Plants → **trees**, **shrubs** and **herbs**",
                 "Animals → those **with red blood** and those **without**"]},
        "**Linnaeus**: the **Two Kingdom system**, Plantae and Animalia, covering all plants and all animals.",
        "**R.H. Whittaker (1969)**: the **Five Kingdom Classification**.",
    ], style="number", title="How classification developed", c=["history"]),
    T("in-t1", ["The two-kingdom system did not separate…", "Example of the resulting problem"], [
        ["Prokaryotes from eukaryotes", "Bacteria and blue-green algae (prokaryotes) sat inside 'Plants' with eukaryotic groups"],
        ["Unicellular from multicellular organisms", "*Chlamydomonas* (unicellular) and *Spirogyra* (multicellular) were both 'algae'"],
        ["Photosynthetic from non-photosynthetic organisms", "Green algae and fungi were both 'plants'"],
    ], title="Why two kingdoms were not enough", c=["two-kingdom-limits"],
       quick="Two kingdoms failed to separate prokaryote/eukaryote, unicellular/multicellular, photosynthetic/non-photosynthetic."),
    P("in-p2", "Beyond these three failures, a large number of organisms fitted __neither kingdom__, and gross morphology "
               "alone proved insufficient. Biologists needed more characters: **cell structure**, **nature of the cell "
               "wall**, **mode of nutrition**, **habitat**, **methods of reproduction** and **evolutionary relationships**."),
    D("in-d1", "Five Kingdom Classification",
      "Proposed by R.H. Whittaker (1969). Organisms are placed in five kingdoms: Monera, Protista, Fungi, Plantae and "
      "Animalia.", quick="Whittaker (1969): Monera, Protista, Fungi, Plantae, Animalia.", c=["whittaker"]),
    L("in-l2", ["Cell structure", "Body organisation", "Mode of nutrition", "Reproduction", "Phylogenetic relationships"],
      style="check", title="Whittaker's criteria", quick="Whittaker's criteria: cell structure, body organisation, nutrition, reproduction, phylogeny.",
      c=["whittaker"]),
    F("bio11-02-table-2-1", "table", {
        "columns": ["Characters", "Monera", "Protista", "Fungi", "Plantae", "Animalia"],
        "rows": [["Cell type", "Prokaryotic", "Eukaryotic", "Eukaryotic", "Eukaryotic", "Eukaryotic"],
                 ["Cell wall", "Noncellulosic\n(polysaccharide\n+ amino acid)", "Present in\nsome", "Present\nwith chitin", "Present\n(cellulose)", "Absent"],
                 ["Nuclear\nmembrane", "Absent", "Present", "Present", "Present", "Present"],
                 ["Body\norganisation", "Cellular", "Cellular", "Multicellular/\nloose tissue", "Tissue/\norgan", "Tissue/organ/\norgan system"],
                 ["Mode of\nnutrition", "Autotrophic\n(chemosynthetic and\nphotosynthetic) and\nheterotrophic\n(saprophytic/parasitic)", "Autotrophic\n(photosynthetic)\nand heterotrophic", "Heterotrophic\n(saprophytic/\nparasitic)", "Autotrophic\n(photosynthetic)", "Heterotrophic\n(holozoic/\nsaprophytic etc.)"]],
        "first_column_bold": True},
      "Table 2.1 Characteristics of the five kingdoms. Read it column by column for a kingdom, and row by row for a character."),
    T("in-t2", ["Group earlier placed in 'Plants'", "Character that set it apart", "Kingdom now"], [
        ["Bacteria, blue-green algae (cyanobacteria)", "Prokaryotic cells", "**Monera**"],
        ["Fungi", "Heterotrophic; **chitin** in the wall (green plants have **cellulose**)", "**Fungi**"],
        ["*Chlamydomonas*, *Chlorella*", "Unicellular eukaryotes", "**Protista**"],
        ["Mosses, ferns, gymnosperms, angiosperms", "Eukaryotic, chlorophyll-bearing", "**Plantae**"],
    ], title="How the old 'Plants' kingdom was broken up",
       caption="The old 'Plants' kingdom was held together by one character only: a cell wall.", c=["regrouping"]),
    P("in-p3", "Protista also received *Paramoecium* and *Amoeba*, which lack a cell wall and were earlier in the animal "
               "kingdom. So Protista now unites organisms that once sat in **different kingdoms**. Nothing about these "
               "organisms changed: ==the criteria changed==, and such changes will continue as our understanding of characters and "
               "evolutionary relationships improves. The long-term aim is a classification that is "
               "**phylogenetic**, i.e. based on evolutionary relationships, and not only on morphological, physiological "
               "and reproductive similarities.", c=["regrouping"]),
    P("in-p4", "**Three-domain system.** It divides Kingdom Monera into two domains and places all eukaryotic kingdoms in "
               "the third, giving a **six kingdom** classification (studied in higher classes). This chapter covers Monera, "
               "Protista and Fungi in detail; Plantae and Animalia are dealt with in Chapters 3 and 4.", quick="Three-domain system: Monera split into two domains → six kingdoms."),
    TRAP("in-tr1", "Plant and animal kingdoms appear in every system, but their **membership** has changed. Fungi, "
                   "bacteria and many unicellular algae have all left 'Plants'.",
         quick="Plantae and Animalia persist across systems; their members have changed."),
    TOP("in-top", "Why was the two-kingdom system of classification found inadequate?",
        "Because many organisms were neither plants nor animals. Fungi and bacteria were kept in plants, so a five "
        "kingdom system was made.",
        "The two-kingdom system (Plantae, Animalia) did not distinguish (i) prokaryotes from eukaryotes, (ii) "
        "unicellular from multicellular organisms and (iii) photosynthetic (green algae) from non-photosynthetic "
        "(fungi) organisms. Many organisms fitted neither kingdom. It relied on gross morphology, ignoring cell "
        "structure, nature of the wall, mode of nutrition, habitat, reproduction and evolutionary relationships.",
        "It names the three distinctions the system failed to make, gives an example of each, and lists the criteria "
        "that were missing."),
    CHK("in-chk", [
        ("Which of these was NOT one of Whittaker's criteria for the five kingdoms?",
         ["Cell structure", "Mode of nutrition", "Habitat", "Phylogenetic relationships"], 2,
         "Whittaker used cell structure, body organisation, mode of nutrition, reproduction and phylogenetic relationships."),
        ("*Chlamydomonas* and *Paramoecium*, once in different kingdoms, are both in Protista because they are:",
         ["photosynthetic", "unicellular eukaryotes", "without a cell wall", "prokaryotes"], 1,
         "Protista is the kingdom of single-celled eukaryotes, whatever their nutrition or wall."),
    ], explain=("Explain how the five kingdom system changed the position of fungi.", [
        "Earlier systems kept fungi in 'Plants' because they have a cell wall",
        "Fungi are heterotrophic; green plants are autotrophic",
        "Fungal walls contain chitin, plant walls cellulose",
        "Whittaker therefore placed fungi in a separate Kingdom Fungi"])),
]

general = [
    D("mg-d1", "Kingdom Monera", "The kingdom of prokaryotic organisms. **Bacteria are its sole members.**",
      quick="Monera = prokaryotes; bacteria are the sole members.", c=["monera-def"]),
    L("mg-l1", [
        "The **most abundant** micro-organisms; hundreds live in a handful of soil.",
        "Found almost everywhere, including **extreme habitats**: hot springs, deserts, snow and deep oceans.",
        "Many live in or on other organisms as **parasites**.",
    ], title="Distribution"),
    P("mg-p1", "Bacteria are classified into four groups by **shape**: {{fig-bacteria-shapes.cocci|cocci}}, "
               "{{fig-bacteria-shapes.bacilli|bacilli}}, {{fig-bacteria-shapes.vibrio|vibrio}} and "
               "{{fig-bacteria-shapes.spirilla|spirilla}}.", c=["shapes"]),
    T("mg-t1", ["Shape", "Name (singular)", "Plural"], [
        ["Spherical", "*Coccus*", "cocci"], ["Rod-shaped", "*Bacillus*", "bacilli"],
        ["Comma-shaped", "*Vibrium*", "vibrio"], ["Spiral", "*Spirillum*", "spirilla"]],
      title="The four bacterial shapes", quick="Cocci spherical, bacilli rods, vibrio commas, spirilla spirals.", c=["shapes"]),
    F("fig-bacteria-shapes", "anatomy", {"base": "bacteria_shapes"}, "Figure 2.1 Bacteria of different shapes."),
    P("mg-p2", "Bacterial structure is very simple, but their behaviour is complex: as a group they show "
               "==the most extensive metabolic diversity== of all organisms.", c=["nutrition"]),
    L("mg-l2", [
        {"text": "**Autotrophic**: synthesise their own food from inorganic substrates.",
         "sub": ["**photosynthetic** autotrophs", "**chemosynthetic** autotrophs"]},
        {"text": "**Heterotrophic**: depend on other organisms or on dead organic matter for food.",
         "sub": ["__the vast majority of bacteria__"]},
    ], title="Modes of nutrition", quick="Most bacteria are heterotrophs; autotrophs are photosynthetic or chemosynthetic.",
       c=["nutrition"]),
    TRAP("mg-tr1", "Simple structure does not mean simple metabolism. Bacteria have the **simplest structure** and the "
                   "**most diverse metabolism**; questions often pair these two facts.",
         quick="Simplest structure, most diverse metabolism.", c=["nutrition"]),
    CHK("mg-chk", [
        ("Comma-shaped bacteria are called:", ["cocci", "bacilli", "spirilla", "vibrio"], 3,
         "Coccus is spherical, bacillus rod-shaped, spirillum spiral and vibrio comma-shaped."),
        ("Which statement about bacteria is correct?",
         ["Most bacteria are photosynthetic", "Bacteria cannot survive in hot springs",
          "The vast majority of bacteria are heterotrophs", "Bacteria have little metabolic diversity"], 2,
         "Most bacteria are heterotrophic; as a group they show the most extensive metabolic diversity."),
    ]),
]

archae = [
    P("ar-p1", "Archaebacteria are special because they live in **some of the harshest habitats** on Earth. What lets "
               "them survive there is a ==different cell wall structure== from other bacteria.", c=["archae-wall"]),
    T("ar-t1", ["Group", "Habitat"], [
        ["**Halophiles**", "Extremely salty areas"],
        ["**Thermoacidophiles**", "Hot springs"],
        ["**Methanogens**", "Marshy areas; gut of ruminants such as cows and buffaloes"],
    ], title="Three kinds of archaebacteria", quick="Halophiles: salt; thermoacidophiles: hot springs; methanogens: marshes and ruminant gut.",
       c=["archae-types"]),
    D("ar-d1", "Methanogens",
      "Archaebacteria present in marshy areas and in the gut of ruminant animals such as cows and buffaloes. They "
      "produce **methane (biogas)** from the dung of these animals.", quick="Methanogens make methane (biogas) from cattle dung.",
      c=["methanogens"]),
    HOOK("ar-hook", "The name gives the habitat: *halo-* salt, *thermo-acido-* hot and acidic, *methano-* the methane they "
                    "make."),
    TRAP("ar-tr1", "Archaebacteria are still **prokaryotes** in Kingdom Monera. Their survival feature is the **cell "
                   "wall structure**, not a nucleus or any special organelle.",
         quick="Archaebacteria survive extremes because of their cell wall structure.", c=["archae-wall"]),
    CHK("ar-chk", [
        ("Biogas production from cattle dung depends on:", ["Halophiles", "Methanogens", "Thermoacidophiles", "Cyanobacteria"], 1,
         "Methanogens in the gut of ruminants produce methane from their dung."),
        ("Archaebacteria survive in extreme conditions mainly because of their:",
         ["nuclear membrane", "heterocysts", "different cell wall structure", "chlorophyll a"], 2,
         "Their cell wall structure differs from that of other bacteria; it is responsible for survival in extreme conditions."),
    ]),
]

eubac = [
    D("eu-d1", "Eubacteria ('true bacteria')", "Bacteria characterised by a **rigid cell wall** and, if motile, a "
      "**flagellum**. There are thousands of different kinds.", quick="Eubacteria: rigid cell wall; flagellum if motile.",
      c=["eubac-def"]),
    T("eu-t1", ["Group", "How it gets energy or food", "Key facts", "Examples"], [
        ["**Cyanobacteria** (blue-green algae)", "Photosynthetic autotrophs; chlorophyll *a* like green plants",
         "Unicellular, colonial or filamentous; freshwater, marine or terrestrial; colonies in a gelatinous sheath; "
         "blooms in polluted water; some fix atmospheric nitrogen in **heterocysts**", "*Nostoc*, *Anabaena*"],
        ["**Chemosynthetic autotrophs**", "Oxidise inorganic substances (nitrates, nitrites, ammonia) and use the "
         "energy released to make ATP", "Recycle nutrients: nitrogen, phosphorus, iron, sulphur", "None named in NCERT"],
        ["**Heterotrophic bacteria**", "Depend on organic matter", "Most abundant in nature; the majority are "
         "decomposers; many affect human affairs", "Curd, antibiotics, nitrogen fixation in legume roots"],
    ], title="Eubacteria by mode of nutrition", c=["eubac-groups"]),
    P("eu-p1", "In *Nostoc*, the filament is a chain of {{fig-nostoc.cell|ordinary cells}} inside a "
               "{{fig-nostoc.sheath|mucilaginous sheath}}. The larger, thick-walled {{fig-nostoc.heterocyst|heterocysts}} "
               "are where ==atmospheric nitrogen is fixed==.", c=["heterocyst"]),
    F("fig-nostoc", "anatomy", {"base": "nostoc"}, "Figure 2.2 A filamentous blue-green alga, *Nostoc*.", c=["heterocyst"]),
    T("eu-t2", ["Useful to humans", "Harmful (pathogens)"], [
        ["Making **curd** from milk", "**Cholera** (humans)"],
        ["Production of **antibiotics**", "**Typhoid** (humans)"],
        ["**Fixing nitrogen** in legume roots", "**Tetanus** (humans)"],
        ["Decomposition (most heterotrophs)", "**Citrus canker** (plants)"],
    ], title="Heterotrophic bacteria and human affairs",
       caption="Pathogens also damage crops, farm animals and pets.", quick="Bacterial diseases: cholera, typhoid, tetanus, citrus canker.",
       c=["eubac-uses"]),
    L("eu-l1", [
        "**Fission**: the main method. The cell divides into two, each with a copy of the {{fig-dividing-bacterium.dna|DNA}}.",
        "**Spores**: formed under unfavourable conditions.",
        "**A primitive sexual process**: DNA is transferred from one bacterium to another.",
    ], style="number", title="Reproduction in bacteria", quick="Bacteria: fission (mainly), spores, primitive DNA transfer.",
       c=["bac-repro"]),
    F("fig-dividing-bacterium", "anatomy", {"base": "dividing_bacterium"}, "Figure 2.3 A dividing bacterium.", c=["bac-repro"]),
    TRAP("eu-tr1", "Despite the name **blue-green algae** and their chlorophyll *a*, cyanobacteria are **prokaryotes** and belong "
                   "to **Kingdom Monera**, not to Plantae, where the eukaryotic algae are placed.", quick="Cyanobacteria (blue-green algae) are Monera, not Plantae.",
         c=["eubac-groups"]),
    TRAP("eu-tr2", "Two kinds of 'bloom' appear in this chapter: **cyanobacteria** form blooms in polluted water; red "
                   "**dinoflagellates** cause red tides in the sea.", quick="Blooms in polluted water: cyanobacteria. Red tides: dinoflagellates."),
    TIP("eu-tip", "Odd-one-out questions often list diseases. Cholera, typhoid, tetanus and citrus canker are bacterial; "
                  "mumps, herpes, influenza and AIDS are viral (Section 2.6)."),
    CHK("eu-chk", [
        ("Nitrogen fixation in *Nostoc* takes place in:", ["heterocysts", "the mucilaginous sheath", "pellicle", "basidia"], 0,
         "Some cyanobacteria fix atmospheric nitrogen in specialised cells called heterocysts."),
        ("Chemosynthetic autotrophic bacteria obtain energy by:",
         ["photosynthesis with chlorophyll a", "absorbing dead organic matter",
          "oxidising inorganic substances such as nitrites and ammonia", "engulfing smaller organisms"], 2,
         "They oxidise nitrates, nitrites, ammonia and similar substances and use the released energy for ATP production."),
    ], explain=("Describe the importance of heterotrophic bacteria to humans.", [
        "Most abundant bacteria in nature; the majority are decomposers",
        "Useful: curd from milk, antibiotics, nitrogen fixation in legume roots",
        "Harmful: pathogens of humans, crops, farm animals and pets",
        "Examples of diseases: cholera, typhoid, tetanus, citrus canker"])),
]

myco = [
    D("my-d1", "Mycoplasma", "Organisms that **completely lack a cell wall**. They are the **smallest living cells "
      "known** and can **survive without oxygen**. Many are pathogenic in animals and plants.",
      quick="Mycoplasma: no cell wall, smallest living cells, survive without oxygen.", c=["mycoplasma"]),
    L("my-l1", ["No cell wall at all", "Smallest living cells known", "Can survive without oxygen",
                "Many are pathogens of animals and plants"], style="check", title="Four facts to remember",
      c=["mycoplasma"]),
    TRAP("my-tr1", "\"All Monera have a rigid cell wall\" is **false**. Eubacteria do, but ==Mycoplasma has none==.",
         quick="Mycoplasma is the Monera member without a cell wall.", c=["mycoplasma"]),
    TRAP("my-tr2", "\"Smallest living **cells**\" is Mycoplasma. Viruses and viroids are smaller, but they are **not cells**.",
         quick="Smallest cell: Mycoplasma; viruses and viroids are acellular."),
    CHK("my-chk", [
        ("The smallest living cells known are:", ["Viroids", "Bacteriophages", "Mycoplasma", "*Nostoc*"], 2,
         "Viroids and bacteriophages are not cells; Mycoplasma are the smallest living cells known."),
        ("Which feature is correct for Mycoplasma?", ["Rigid cell wall", "Cell wall of chitin", "Cell wall of cellulose", "No cell wall"], 3,
         "Mycoplasma completely lack a cell wall."),
    ]),
]

concepts = {
    "history": con("in-l1", "History of classification", "Aristotle (morphology) → Linnaeus (two kingdoms) → Whittaker (five kingdoms)."),
    "two-kingdom-limits": con("in-t1", "Limits of the two-kingdom system", "It mixed prokaryotes/eukaryotes, unicellular/multicellular and photosynthetic/non-photosynthetic organisms."),
    "whittaker": con("in-d1", "Whittaker's five kingdoms and criteria", "Cell structure, body organisation, nutrition, reproduction, phylogeny."),
    "regrouping": con("in-t2", "Why groups moved between kingdoms", "The criteria changed: prokaryotes → Monera, fungi → Fungi, unicellular eukaryotes → Protista."),
    "monera-def": con("mg-d1", "Monera = prokaryotes", "Bacteria are the sole members of Monera."),
    "shapes": con("mg-t1", "Bacterial shapes", "Coccus spherical, bacillus rod, vibrio comma, spirillum spiral."),
    "nutrition": con("mg-l2", "Bacterial nutrition", "Most are heterotrophs; autotrophs are photosynthetic or chemosynthetic."),
    "archae-types": con("ar-t1", "Types of archaebacteria", "Halophiles (salt), thermoacidophiles (hot springs), methanogens (marshes, ruminant gut)."),
    "archae-wall": con("ar-p1", "Why archaebacteria survive extremes", "A different cell wall structure."),
    "methanogens": con("ar-d1", "Methanogens and biogas", "They produce methane from the dung of ruminants."),
    "eubac-def": con("eu-d1", "Eubacteria", "Rigid cell wall; flagellum if motile."),
    "eubac-groups": con("eu-t1", "Cyanobacteria, chemosynthetic and heterotrophic bacteria", "Cyanobacteria photosynthesise with chlorophyll a; chemosynthetic bacteria oxidise inorganic substances."),
    "heterocyst": con("eu-p1", "Heterocysts", "Specialised cells of Nostoc and Anabaena that fix atmospheric nitrogen."),
    "eubac-uses": con("eu-t2", "Uses and diseases of bacteria", "Curd, antibiotics, N-fixation; cholera, typhoid, tetanus, citrus canker."),
    "bac-repro": con("eu-l1", "Reproduction in bacteria", "Mainly fission; spores in bad conditions; primitive DNA transfer."),
    "mycoplasma": con("my-d1", "Mycoplasma", "No cell wall, smallest living cells, survive without oxygen."),
}

recap = [
    "Aristotle → Linnaeus (two kingdoms) → Whittaker 1969 (five kingdoms: Monera, Protista, Fungi, Plantae, Animalia).",
    "Whittaker's criteria: cell structure, body organisation, mode of nutrition, reproduction, phylogenetic relationships.",
    "Monera = all prokaryotes; bacteria are the sole members and show the most extensive metabolic diversity.",
    "Shapes: coccus (spherical), bacillus (rod), vibrio (comma), spirillum (spiral).",
    "Archaebacteria: halophiles, thermoacidophiles, methanogens (biogas); survive because of their cell wall structure.",
    "Cyanobacteria: chlorophyll *a*, blooms in polluted water; *Nostoc*, *Anabaena* fix N₂ in heterocysts.",
    "Bacteria reproduce mainly by fission; spores in unfavourable conditions; primitive DNA transfer.",
    "Mycoplasma: no cell wall, smallest living cells, survive without oxygen.",
]

NOTE = note("2.1", "db34a918-53c9-446f-9ce6-df11bfe0fa28", "Kingdom Monera", [
    sub("monera-general", "482a6dfa-c540-4f70-9365-1eeddac07617", "General Characters of Kingdom Monera", general),
    sub("archaebacteria", "746c0723-a00a-4b2d-be5c-7c7ae3ebfea7", "Archaebacteria", archae),
    sub("eubacteria", "3e33c678-5877-464c-97d3-96fbc28df63f", "Eubacteria", eubac),
    sub("mycoplasma", "7b8139a2-45f3-449f-8df6-2690b929bf8e", "Mycoplasma", myco),
], concepts, recap, intro=intro, intro_title="From two kingdoms to five")
