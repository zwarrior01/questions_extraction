from build import *

general = [
    P("fg-p1", "Fungi form a ==unique kingdom of heterotrophic organisms==, with great diversity in morphology and "
               "habitat. They are **cosmopolitan** (air, water, soil, on animals and plants) and prefer **warm and humid** "
               "places. Food is refrigerated precisely to slow bacterial and fungal spoilage.", c=["fungi-def"]),
    T("fg-t0", ["Where you meet fungi", "Fungus involved"], [
        ["Mould on moist bread and rotten fruit", "Moulds such as *Rhizopus*"],
        ["Edible mushrooms; toadstools", "Mushrooms (basidiomycetes)"],
        ["White spots on mustard leaves", "A parasitic fungus (*Albugo*)"],
        ["Bread and beer", "Yeast (unicellular)"],
        ["Wheat rust", "*Puccinia*"],
        ["Antibiotics", "*Penicillium*"],
    ], title="Fungi in everyday life", c=["fungi-examples"]),
    T("fg-t1", ["Term", "Meaning"], [
        ["**Hypha** (pl. hyphae)", "A long, slender, thread-like structure; the unit of the fungal body"],
        ["**Mycelium**", "The network of hyphae"],
        ["**Coenocytic hypha**", "A continuous tube filled with **multinucleated cytoplasm** (no cross walls)"],
        ["**Septate hypha**", "A hypha divided by **septae** (cross walls)"],
    ], title="The fungal body", caption="All fungi are filamentous except yeasts, which are unicellular. The cell wall is "
                                        "made of **chitin** and polysaccharides.",
       quick="Hyphae → mycelium; coenocytic = no septa, multinucleate; walls of chitin.", c=["fungal-body"]),
    T("fg-t2", ["Mode", "How the fungus feeds"], [
        ["**Saprophytes** (most fungi)", "Absorb soluble organic matter from dead substrates"],
        ["**Parasites**", "Depend on living plants and animals"],
        ["**Symbionts**", "With algae as **lichens**; with roots of higher plants as **mycorrhiza**"],
    ], title="Nutrition", quick="Fungi: saprophytes, parasites, or symbionts (lichens, mycorrhiza).", c=["fungal-nutrition"]),
    T("fg-t3", ["Type", "Means"], [
        ["**Vegetative**", "Fragmentation, fission, budding"],
        ["**Asexual**", "Spores: conidia, sporangiospores or zoospores"],
        ["**Sexual**", "Spores: oospores, ascospores, basidiospores"],
    ], title="Reproduction", caption="The various spores are produced in distinct structures called **fruiting bodies**.",
       quick="Asexual: conidia, sporangiospores, zoospores. Sexual: oospores, ascospores, basidiospores.", c=["fungal-repro"]),
    L("fg-l1", [
        "**Plasmogamy**: fusion of the protoplasms of two motile or non-motile gametes.",
        "**Karyogamy**: fusion of the two nuclei.",
        "**Meiosis** in the zygote, giving **haploid spores**.",
    ], style="number", title="The sexual cycle in three steps", quick="Plasmogamy → karyogamy → meiosis.", c=["sexual-cycle"]),
    DER("fg-der", "Ploidy through the sexual cycle", "two haploid hyphae of compatible mating types",
        [("n \\;\\text{and}\\; n", "two haploid hyphae of compatible mating types come together"),
         ("n + n", "plasmogamy without immediate karyogamy: the dikaryon (ascomycetes, basidiomycetes)"),
         ("2n", "karyogamy: the parental nuclei fuse and the cells become diploid"),
         ("n", "meiosis (reduction division) in the fruiting bodies")],
        "\\text{haploid spores } (n)", quick="$n + n \\to 2n \\to n$: dikaryon, then karyogamy, then meiosis to haploid spores.",
        c=["dikaryon"]),
    D("fg-d1", "Dikaryon", "In some fungi (ascomycetes and basidiomycetes) an intervening stage occurs between plasmogamy "
      "and karyogamy in which each cell has **two nuclei** ($n + n$). This condition is a **dikaryon**, and the phase is "
      "the **dikaryophase**.", quick="Dikaryon: $n + n$, two nuclei per cell; in ascomycetes and basidiomycetes.", c=["dikaryon"]),
    P("fg-p2", "In other fungi, the fusion of two haploid cells gives diploid ($2n$) cells immediately. The kingdom is "
               "divided into classes on three bases: ==morphology of the mycelium, mode of spore formation and fruiting "
               "bodies==.", quick="Fungal classes are based on mycelium, spore formation and fruiting bodies.", c=["fungal-classes-basis"]),
    TRAP("fg-tr1", "A dikaryon ($n + n$) is **not** diploid ($2n$): its two nuclei stay separate until karyogamy.",
         quick="Dikaryon $(n + n) \\neq$ diploid $(2n)$.", c=["dikaryon"]),
    CHK("fg-chk", [
        ("The correct order of events in the sexual cycle of fungi is:",
         ["karyogamy → plasmogamy → meiosis", "meiosis → plasmogamy → karyogamy",
          "plasmogamy → meiosis → karyogamy", "plasmogamy → karyogamy → meiosis"], 3,
         "Protoplasms fuse first (plasmogamy), then nuclei (karyogamy), then meiosis gives haploid spores."),
        ("Coenocytic hyphae are:", ["hyphae with cross walls", "continuous tubes with multinucleated cytoplasm",
                                    "hyphae with two nuclei per cell", "unicellular yeast cells"], 1,
         "Coenocytic hyphae have no septae; they are continuous tubes of multinucleated cytoplasm."),
    ], explain=("What is a dikaryon? In which fungi does it occur?", [
        "Two haploid hyphae of compatible mating types fuse (plasmogamy)",
        "In ascomycetes and basidiomycetes, the nuclei do not fuse at once",
        "Each cell then has two nuclei ($n + n$): a dikaryon, in the dikaryophase",
        "Later karyogamy makes the cells diploid, and meiosis gives haploid spores"])),
]

phyco = [
    L("ph-l1", [
        "**Habitat**: aquatic; decaying wood in moist, damp places; or **obligate parasites** on plants.",
        "**Mycelium**: **aseptate** and **coenocytic**.",
        "**Asexual spores**: **zoospores** (motile) or **aplanospores** (non-motile), produced **endogenously** in a **sporangium**.",
        "**Sexual reproduction**: a **zygospore** forms by fusion of two gametes.",
        {"text": "Gametes may be:", "sub": ["similar in morphology: **isogamous**",
                                             "dissimilar: **anisogamous** or **oogamous**"]},
    ], title="Features of phycomycetes", c=["phyco-features"]),
    T("ph-t1", ["Example", "Note"], [
        ["*Mucor*", "Figure 2.5 (a)"], ["*Rhizopus*", "The bread mould"], ["*Albugo*", "Parasitic fungus on mustard"]],
      title="Examples", quick="Phycomycetes: *Mucor*, *Rhizopus* (bread mould), *Albugo* (on mustard).", c=["phyco-examples"]),
    P("ph-p1", "*Mucor* shows the phycomycete plan: an {{fig-mucor.mycelium|aseptate mycelium}} gives rise to upright "
               "{{fig-mucor.sporangiophore|sporangiophores}}, each ending in a {{fig-mucor.sporangium|sporangium}} in which "
               "{{fig-mucor.spores|spores}} form **inside** (endogenously).", c=["phyco-features"]),
    F("fig-mucor", "anatomy", {"base": "mucor"}, "Figure 2.5 (a) *Mucor*.", c=["phyco-features"]),
    TRAP("ph-tr1", "*Rhizopus*, the bread **mould**, is a phycomycete. **Yeast**, used to make bread, is an ascomycete. "
                   "Both are linked to bread; they are in different classes.",
         quick="Rhizopus (bread mould): phycomycete; yeast: ascomycete.", c=["phyco-examples"]),
    CHK("ph-chk", [
        ("*Albugo*, the parasitic fungus on mustard, belongs to:", ["Ascomycetes", "Basidiomycetes", "Phycomycetes", "Deuteromycetes"], 2,
         "Mucor, Rhizopus and Albugo are the NCERT examples of phycomycetes."),
        ("The mycelium of phycomycetes is:", ["aseptate and coenocytic", "branched and septate", "dikaryotic", "absent"], 0,
         "Phycomycetes have an aseptate, coenocytic mycelium."),
    ]),
]

asco = [
    L("as-l1", [
        "Commonly called **sac-fungi**.",
        "Mostly **multicellular** (e.g. *Penicillium*), rarely **unicellular** (e.g. yeast, *Saccharomyces*).",
        "**Saprophytic**, decomposers, **parasitic** or **coprophilous** (growing on dung).",
        "**Mycelium**: branched and **septate**.",
        "**Asexual spores**: **conidia**, produced **exogenously** on special mycelium called **conidiophores**; conidia germinate into mycelium.",
        "**Sexual spores**: **ascospores**, produced **endogenously** in sac-like **asci** (sing. ascus).",
        "Asci are arranged in fruiting bodies called **ascocarps**.",
    ], title="Features of ascomycetes", c=["asco-features"]),
    P("as-p1", "In *Aspergillus*, a {{fig-aspergillus.conidiophore|conidiophore}} rises from the "
               "{{fig-aspergillus.mycelium|septate mycelium}} and bears chains of {{fig-aspergillus.conidia|conidia}} "
               "on the outside: these spores form **exogenously**.", c=["asco-features"]),
    F("fig-aspergillus", "anatomy", {"base": "aspergillus"}, "Figure 2.5 (b) *Aspergillus*.", c=["asco-features"]),
    T("as-t1", ["Example", "Significance"], [
        ["*Penicillium*", "Multicellular; source of antibiotics"], ["Yeast (*Saccharomyces*)", "Unicellular; bread and beer"],
        ["*Aspergillus*", "Figure 2.5 (b)"], ["*Claviceps*", "—"],
        ["*Neurospora*", "Used extensively in biochemical and genetic work"], ["Morels and truffles", "Edible; considered delicacies"],
    ], title="Examples", quick="Ascomycetes: *Penicillium*, yeast, *Aspergillus*, *Claviceps*, *Neurospora*, morels, truffles.",
       c=["asco-examples"]),
    TRAP("as-tr1", "In ascomycetes the **asexual** spores (conidia) are **exogenous**, while the **sexual** spores "
                   "(ascospores) are **endogenous** in asci. Questions swap these two words.",
         quick="Ascomycetes: conidia exogenous; ascospores endogenous in asci.", c=["asco-features"]),
    CHK("as-chk", [
        ("Ascospores are produced:", ["exogenously on conidiophores", "endogenously in asci",
                                      "exogenously on basidia", "endogenously in sporangia"], 1,
         "Ascospores form inside sac-like asci, which are arranged in ascocarps."),
        ("Which fungus is used extensively in biochemical and genetic work?", ["*Neurospora*", "*Albugo*", "*Ustilago*", "*Alternaria*"], 0,
         "NCERT names Neurospora, an ascomycete."),
    ]),
]

basidio = [
    L("bs-l1", [
        "Common forms: **mushrooms**, **bracket fungi**, **puffballs**.",
        "Grow in soil, on logs and tree stumps, and in living plants as **parasites** (e.g. **rusts** and **smuts**).",
        "**Mycelium**: branched and **septate**.",
        "**Asexual spores** are generally **not found**; **vegetative reproduction by fragmentation** is common.",
        "**Sex organs are absent.**",
    ], title="Features of basidiomycetes", c=["basidio-features"]),
    L("bs-l2", [
        "**Plasmogamy**: two vegetative (somatic) cells of **different strains or genotypes** fuse.",
        "The resulting structure is **dikaryotic**; it ultimately gives rise to a **basidium**.",
        "**Karyogamy and meiosis** take place in the basidium, producing **four basidiospores**.",
        "Basidiospores are produced **exogenously** on the basidium (pl. basidia).",
        "Basidia are arranged in fruiting bodies called **basidiocarps**.",
    ], style="number", title="Sexual reproduction, step by step", quick="Basidiomycetes: somatic fusion → dikaryon → basidium → 4 exogenous basidiospores.",
       c=["basidio-repro"]),
    P("bs-p1", "The mushroom you see is the fruiting body itself. In *Agaricus* it has a {{fig-agaricus.pileus|cap (pileus)}} "
               "with {{fig-agaricus.gills|gills}} beneath, carried on a {{fig-agaricus.stipe|stalk (stipe)}} with an "
               "{{fig-agaricus.annulus|annulus}}.", c=["basidio-features"]),
    F("fig-agaricus", "anatomy", {"base": "agaricus"}, "Figure 2.5 (c) *Agaricus*, a mushroom (basidiocarp).", c=["basidio-features"]),
    T("bs-t1", ["Example", "Common name"], [["*Agaricus*", "Mushroom"], ["*Ustilago*", "Smut"], ["*Puccinia*", "Rust fungus (wheat rust)"]],
      title="Examples", quick="Basidiomycetes: *Agaricus* (mushroom), *Ustilago* (smut), *Puccinia* (rust).", c=["basidio-examples"]),
    TRAP("bs-tr1", "No sex organs does **not** mean no sexual reproduction. Plasmogamy happens by fusion of ordinary "
                   "**somatic cells** of different strains.", quick="Basidiomycetes: no sex organs, but sexual reproduction by somatic fusion.",
         c=["basidio-repro"]),
    CHK("bs-chk", [
        ("In basidiomycetes, plasmogamy takes place by:", ["fusion of motile gametes", "fusion of two somatic cells of different strains",
                                                           "fusion of an antheridium and oogonium", "conidia"], 1,
         "Sex organs are absent; two vegetative or somatic cells of different strains or genotypes fuse."),
        ("How many basidiospores does one basidium produce?", ["Two", "Eight", "Four", "One"], 2,
         "Karyogamy and meiosis in the basidium produce four basidiospores, borne exogenously."),
    ]),
]

deutero = [
    D("dt-d1", "Deuteromycetes (imperfect fungi)", "Fungi in which only the **asexual or vegetative phases** are known.",
      quick="Deuteromycetes: imperfect fungi; only asexual stages known.", c=["deutero-def"]),
    L("dt-l1", [
        "Once the **perfect (sexual) stage** of a member is discovered, it is moved to its rightful class, often **ascomycetes** or **basidiomycetes**.",
        "Sometimes the asexual stage and the sexual stage of one fungus were given **two different names** in two "
        "classes; when the link was established, the fungus was correctly identified and moved out of deuteromycetes.",
    ], style="number", title="Why the class keeps shrinking", c=["deutero-def"]),
    L("dt-l2", [
        "Reproduce **only by asexual spores**, called **conidia**.",
        "**Mycelium**: septate and branched.",
        "Some are saprophytes or parasites; **a large number are decomposers of litter** and help in **mineral cycling**.",
        "Examples: *Alternaria*, *Colletotrichum*, *Trichoderma*.",
    ], title="Features", quick="Deuteromycetes: conidia only; decomposers; *Alternaria*, *Colletotrichum*, *Trichoderma*.",
       c=["deutero-features"]),
    HOOK("dt-hook", "*Alternaria*, *Colletotrichum*, *Trichoderma*: **ACT**. Imperfect fungi only 'act' asexually."),
    T("dt-t1", ["Feature", "Phycomycetes", "Ascomycetes", "Basidiomycetes", "Deuteromycetes"], [
        ["Common name", "—", "Sac-fungi", "Mushrooms, bracket fungi, puffballs", "Imperfect fungi"],
        ["Mycelium", "Aseptate, coenocytic", "Branched, septate", "Branched, septate", "Septate, branched"],
        ["Asexual spores", "Zoospores or aplanospores, endogenous in sporangium", "Conidia, exogenous on conidiophores",
         "Generally absent; fragmentation common", "Conidia only"],
        ["Sexual spores", "Zygospore", "Ascospores, endogenous in asci", "Basidiospores (four), exogenous on basidium", "Not known"],
        ["Fruiting body", "—", "Ascocarp", "Basidiocarp", "—"],
        ["Examples", "*Mucor*, *Rhizopus*, *Albugo*", "*Penicillium*, yeast, *Aspergillus*, *Claviceps*, *Neurospora*",
         "*Agaricus*, *Ustilago*, *Puccinia*", "*Alternaria*, *Colletotrichum*, *Trichoderma*"],
    ], title="The four classes side by side", caption="The single most useful revision table for this section.",
       c=["fungi-compare"]),
    TRAP("dt-tr1", "'Imperfect' refers to the **unknown sexual (perfect) stage**, not to any defect in structure or function.",
         quick="Imperfect = sexual stage unknown.", c=["deutero-def"]),
    CHK("dt-chk", [
        ("Deuteromycetes are called imperfect fungi because:", ["they lack a mycelium", "only their asexual or vegetative phases are known",
                                                                 "they are always parasitic", "they lack cell walls"], 1,
         "Only asexual or vegetative phases are known; the perfect (sexual) stage has not been found."),
        ("Which of the following is a deuteromycete?", ["*Trichoderma*", "*Agaricus*", "*Mucor*", "*Neurospora*"], 0,
         "Alternaria, Colletotrichum and Trichoderma are deuteromycetes."),
    ], explain=("Compare ascomycetes and basidiomycetes in their spores.", [
        "Ascomycetes: asexual conidia, exogenous on conidiophores",
        "Ascomycetes: sexual ascospores, endogenous in asci, in ascocarps",
        "Basidiomycetes: asexual spores generally absent; fragmentation common",
        "Basidiomycetes: four basidiospores, exogenous on a basidium, in basidiocarps"])),
]

concepts = {
    "fungi-def": con("fg-p1", "Fungi are heterotrophic", "A unique kingdom of heterotrophs; cosmopolitan; like warm, humid places."),
    "fungi-examples": con("fg-t0", "Everyday fungi", "Yeast (bread, beer), Puccinia (wheat rust), Penicillium (antibiotics), Albugo (mustard)."),
    "fungal-body": con("fg-t1", "Hyphae, mycelium, coenocytic and septate", "Coenocytic = no septae, multinucleate; walls of chitin."),
    "fungal-nutrition": con("fg-t2", "Fungal nutrition", "Saprophytes, parasites, symbionts (lichens, mycorrhiza)."),
    "fungal-repro": con("fg-t3", "Spores of fungi", "Asexual: conidia, sporangiospores, zoospores; sexual: oospores, ascospores, basidiospores."),
    "sexual-cycle": con("fg-l1", "Sexual cycle of fungi", "Plasmogamy → karyogamy → meiosis."),
    "dikaryon": con("fg-d1", "Dikaryon", "$n + n$, two nuclei per cell, in ascomycetes and basidiomycetes."),
    "fungal-classes-basis": con("fg-p2", "Basis of fungal classes", "Mycelium morphology, spore formation, fruiting bodies."),
    "phyco-features": con("ph-l1", "Phycomycetes", "Aseptate coenocytic mycelium; endogenous zoospores/aplanospores; zygospore."),
    "phyco-examples": con("ph-t1", "Examples of phycomycetes", "Mucor, Rhizopus, Albugo."),
    "asco-features": con("as-l1", "Ascomycetes", "Septate; conidia exogenous; ascospores endogenous in asci; ascocarps."),
    "asco-examples": con("as-t1", "Examples of ascomycetes", "Penicillium, yeast, Aspergillus, Claviceps, Neurospora."),
    "basidio-features": con("bs-l1", "Basidiomycetes", "Mushrooms, rusts, smuts; septate; no asexual spores; no sex organs."),
    "basidio-repro": con("bs-l2", "Sexual reproduction in basidiomycetes", "Somatic fusion → dikaryon → basidium → four exogenous basidiospores."),
    "basidio-examples": con("bs-t1", "Examples of basidiomycetes", "Agaricus, Ustilago, Puccinia."),
    "deutero-def": con("dt-d1", "Imperfect fungi", "Only asexual stages known; moved out when the sexual stage is found."),
    "deutero-features": con("dt-l2", "Deuteromycetes", "Conidia only; decomposers; Alternaria, Colletotrichum, Trichoderma."),
    "fungi-compare": con("dt-t1", "Comparing the four classes", "Compare mycelium, asexual spores, sexual spores, fruiting body."),
}

recap = [
    "Fungi: heterotrophic, filamentous (except yeast); hyphae → mycelium; walls of chitin and polysaccharides.",
    "Nutrition: saprophytes (most), parasites, symbionts (lichens with algae, mycorrhiza with roots).",
    "Sexual cycle: plasmogamy → karyogamy → meiosis; ascomycetes and basidiomycetes have a dikaryon ($n + n$).",
    "Phycomycetes: aseptate, coenocytic; endogenous zoospores or aplanospores; zygospore; *Mucor*, *Rhizopus*, *Albugo*.",
    "Ascomycetes (sac-fungi): septate; exogenous conidia; endogenous ascospores in asci; *Penicillium*, yeast, *Neurospora*.",
    "Basidiomycetes: no asexual spores, no sex organs; four exogenous basidiospores; *Agaricus*, *Ustilago*, *Puccinia*.",
    "Deuteromycetes (imperfect): conidia only; decomposers; *Alternaria*, *Colletotrichum*, *Trichoderma*.",
]

NOTE = note("2.3", "04b64cb4-3c12-482b-ad66-cbf3586e939d", "Kingdom Fungi", [
    sub("fungi-general", "25339561-2f71-48a5-8e73-754fbad29ca4", "General Features and Reproduction of Fungi", general),
    sub("phycomycetes", "347997be-16ef-4cac-8386-92da9c63f537", "Phycomycetes", phyco),
    sub("ascomycetes", "dedd1c8d-fd85-4fcd-b664-69e826717f07", "Ascomycetes", asco),
    sub("basidiomycetes", "4764939c-04c3-42d6-aeb3-9bb1a94c53f6", "Basidiomycetes", basidio),
    sub("deuteromycetes", "5505b2b1-66e3-481d-b318-ce25b55a44a8", "Deuteromycetes", deutero),
], concepts, recap)
