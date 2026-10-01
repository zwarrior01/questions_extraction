from build import *

# ------------------------------------------------------------------ 2.4 Plantae
plantae = [
    D("pl-d1", "Kingdom Plantae", "All **eukaryotic, chlorophyll-containing** organisms, commonly called plants.",
      quick="Plantae: eukaryotic, chlorophyll-containing organisms.", c=["plantae-def"]),
    L("pl-l1", [
        "Eukaryotic cells with **prominent chloroplasts** (eukaryotic cell structure is studied in Chapter 8).",
        "Cell wall made mainly of **cellulose**.",
        "Groups included: **algae, bryophytes, pteridophytes, gymnosperms and angiosperms**.",
    ], title="Features", c=["plantae-def"]),
    T("pl-t1", ["Type", "Examples"], [["Insectivorous plants", "Bladderwort, Venus fly trap"], ["Parasite", "*Cuscuta*"]],
      title="Partially heterotrophic members", caption="They remain in Plantae: partial heterotrophy does not move a plant out of the kingdom.",
      quick="Partly heterotrophic plants: bladderwort, Venus fly trap (insectivorous), *Cuscuta* (parasite).", c=["plantae-exceptions"]),
    D("pl-d2", "Alternation of generations", "The plant life cycle has two distinct phases, the **diploid sporophytic** "
      "and the **haploid gametophytic**, which alternate with each other.",
      quick="Alternation of generations: diploid sporophyte alternates with haploid gametophyte.", c=["alternation"]),
    F("fig-alternation", "cycle", {
        "stages": [
            {"id": "sporophyte", "label": "Sporophyte", "sub": "diploid ($2n$)", "weight": 3, "color": "v"},
            {"id": "spores", "label": "Spores", "sub": "haploid ($n$)", "weight": 2, "color": "amber"},
            {"id": "gametophyte", "label": "Gametophyte", "sub": "haploid ($n$)", "weight": 3, "color": "amber"},
            {"id": "zygote", "label": "Zygote", "sub": "diploid ($2n$)", "weight": 2, "color": "v"}],
        "center": "Alternation of generations",
        "group": {"label": "Haploid phase", "stages": ["spores", "gametophyte"]}},
      "The two phases alternate. Their lengths, and whether each is free-living or dependent, vary among plant groups (Chapter 3).",
      c=["alternation"]),
    P("pl-p1", "The **lengths** of the haploid and diploid phases, and whether each is **free-living or dependent** on "
               "the other, ==vary among plant groups==. This variation is a major theme of Chapter 3.", c=["alternation"]),
    TRAP("pl-tr1", "Algae belong to Plantae, but **blue-green algae** do not: they are cyanobacteria in Monera. "
                   "Unicellular *Chlamydomonas* and *Chlorella* are placed in Protista.",
         quick="Algae are Plantae; blue-green algae are Monera.", c=["plantae-def"]),
    CHK("pl-chk", [
        ("Which plant is a parasite?", ["Venus fly trap", "Bladderwort", "*Cuscuta*", "*Spirogyra*"], 2,
         "Cuscuta is a parasite; bladderwort and Venus fly trap are insectivorous."),
        ("In alternation of generations, the two phases are:", ["haploid sporophyte and diploid gametophyte",
          "diploid sporophyte and haploid gametophyte", "both diploid", "both haploid"], 1,
         "The sporophytic phase is diploid and the gametophytic phase is haploid."),
    ]),
]

concepts_24 = {
    "plantae-def": con("pl-d1", "Kingdom Plantae", "Eukaryotic, chlorophyll-containing; cellulose walls; algae to angiosperms."),
    "plantae-exceptions": con("pl-t1", "Partially heterotrophic plants", "Insectivorous (bladderwort, Venus fly trap) and parasitic (Cuscuta)."),
    "alternation": con("pl-d2", "Alternation of generations", "Diploid sporophyte alternates with haploid gametophyte."),
}

NOTE_24 = note("2.4", "a6419a3f-eebc-496a-9d93-162dc89ec803", "Kingdom Plantae", [
    sub("plantae", "d6e845cd-32c3-41a1-88e9-15553d8712f7", "Kingdom Plantae", plantae)], concepts_24, [
    "Plantae: eukaryotic, chlorophyll-containing; prominent chloroplasts; cellulose cell walls.",
    "Includes algae, bryophytes, pteridophytes, gymnosperms and angiosperms.",
    "Partially heterotrophic: insectivorous bladderwort and Venus fly trap; parasitic *Cuscuta*.",
    "Alternation of generations: diploid sporophyte alternates with haploid gametophyte.",
    "Phase lengths and dependence vary among groups (Chapter 3).",
])

# ------------------------------------------------------------------ 2.5 Animalia
animalia = [
    D("an-d1", "Kingdom Animalia", "**Heterotrophic, eukaryotic, multicellular** organisms whose cells **lack cell walls**.",
      quick="Animalia: heterotrophic, eukaryotic, multicellular; no cell walls.", c=["animalia-def"]),
    L("an-l1", [
        "Depend **directly or indirectly on plants** for food.",
        "**Holozoic** nutrition: food is **ingested** and digested in an **internal cavity**.",
        "Food reserves stored as **glycogen** or **fat**.",
        "A **definite growth pattern**: adults have a definite shape and size.",
        "Higher forms have **elaborate sensory and neuromotor mechanisms**.",
        "Most are capable of **locomotion**.",
        "**Sexual reproduction** by copulation of male and female, followed by **embryological development**.",
    ], style="check", title="Defining features", c=["animalia-features"]),
    T("an-t1", ["Feature", "Plantae", "Animalia"], [
        ["Nutrition", "Autotrophic (photosynthetic); a few partially heterotrophic", "Heterotrophic, holozoic"],
        ["Cell wall", "Present, mainly cellulose", "Absent"],
        ["Food reserve", "—", "Glycogen or fat"],
        ["Life cycle / reproduction", "Alternation of generations", "Copulation, then embryological development"],
        ["Studied in detail", "Chapter 3", "Chapter 4"],
    ], title="Plantae and Animalia compared", c=["plant-vs-animal"]),
    TRAP("an-tr1", "**Holozoic** means **ingestion** of food followed by internal digestion. Absorbing soluble organic "
                   "matter is the **saprophytic** mode of most fungi.", quick="Holozoic = ingestion; saprophytic = absorption.",
         c=["animalia-features"]),
    CHK("an-chk", [
        ("Animals store food reserves as:", ["starch", "glycogen or fat", "cellulose", "chitin"], 1,
         "Animals store food reserves as glycogen or fat."),
        ("The mode of nutrition in animals is:", ["holozoic", "saprophytic", "chemosynthetic", "photosynthetic"], 0,
         "Holozoic: by ingestion of food."),
    ]),
]

concepts_25 = {
    "animalia-def": con("an-d1", "Kingdom Animalia", "Heterotrophic, eukaryotic, multicellular, without cell walls."),
    "animalia-features": con("an-l1", "Features of animals", "Holozoic, glycogen or fat reserves, definite growth, locomotion."),
    "plant-vs-animal": con("an-t1", "Plants versus animals", "Compare nutrition, cell wall, reserves and reproduction."),
}

NOTE_25 = note("2.5", "03cd6be6-9dbb-440d-afcf-4e8f7a80c4d6", "Kingdom Animalia", [
    sub("animalia", "276d7443-5fe6-4808-bfa4-0a3ac9708dd7", "Kingdom Animalia", animalia)], concepts_25, [
    "Animalia: heterotrophic, eukaryotic, multicellular; cells lack cell walls.",
    "Holozoic nutrition: ingestion and digestion in an internal cavity.",
    "Food reserves: glycogen or fat.",
    "Definite growth pattern; higher forms have elaborate sensory and neuromotor mechanisms; most move.",
    "Sexual reproduction by copulation, followed by embryological development.",
])

# ------------------------------------------------------------------ 2.6 Viruses, viroids, prions, lichens
intro_26 = [
    P("v-in1", "Whittaker's five kingdoms make **no mention** of **lichens** or of **acellular** agents: **viruses, viroids "
               "and prions**. They are introduced separately because none fits the kingdoms.",
      quick="Not in the five kingdoms: viruses, viroids, prions (acellular) and lichens."),
]

virus = [
    P("vi-p0", "Anyone who has suffered a **common cold** or **flu** has felt what viruses can do, even without linking "
               "the illness to them.", c=["virus-diseases"]),
    P("vi-p1", "Viruses have no place in the classification because they are ==not considered truly 'living'==, if living "
               "means having a cell structure. They are **non-cellular**, with an **inert crystalline structure outside "
               "the living cell**. Once they infect a cell, they take over its machinery to replicate themselves, killing "
               "the host.", c=["virus-status"]),
    T("vi-t1", ["Points to 'non-living'", "Points to 'living'"], [
        ["No cell structure (non-cellular)", "Replicate once inside a host cell"],
        ["Can be crystallised", "Contain genetic material (RNA or DNA)"],
        ["Inert outside the specific host cell", "The genetic material is infectious"],
    ], title="Living or non-living? The evidence", caption="NCERT leaves the question open; an answer should weigh both columns.",
       c=["virus-status"]),
    T("vi-t2", ["Year", "Scientist", "Contribution"], [
        ["1892", "Dmitri **Ivanowsky**", "Microbes cause **mosaic disease of tobacco**; smaller than bacteria, they pass through **bacteria-proof filters**"],
        ["1898", "M.W. **Beijerinck**", "Extract of infected tobacco infects healthy plants; named the pathogen **virus** and the fluid *Contagium vivum fluidum* (infectious living fluid)"],
        ["1935", "W.M. **Stanley**", "Viruses can be **crystallised**; the crystals consist largely of **proteins**"],
    ], title="Discovery of viruses", caption="*Virus* means venom or poisonous fluid.",
       quick="Ivanowsky 1892 (tobacco mosaic, filters); Beijerinck 1898 (named virus, Contagium vivum fluidum); Stanley 1935 (crystallised).",
       c=["virus-history"]),
    L("vi-l1", [
        "A virus is a **nucleoprotein**: protein plus genetic material. **The genetic material is infectious.**",
        "Genetic material is **RNA or DNA**: ==no virus contains both==.",
        "A protein coat, the **capsid**, made of subunits called **capsomeres**, protects the nucleic acid.",
        "Capsomeres are arranged in **helical** or **polyhedral** geometric forms.",
        "Viruses are **obligate parasites**.",
    ], title="Structure", quick="Virus: nucleoprotein; RNA or DNA, never both; capsid of capsomeres.", c=["virus-structure"]),
    T("vi-t3", ["Viruses that infect", "Usual genetic material"], [
        ["Plants", "Single-stranded RNA"],
        ["Animals", "Single- or double-stranded RNA, or double-stranded DNA"],
        ["Bacteria (bacteriophages)", "Usually double-stranded DNA"],
    ], title="Genetic material by host", quick="Plant viruses ss RNA; bacteriophages usually ds DNA.", c=["virus-genome"]),
    F("fig-viruses", "panels", {"columns": 2, "panels": [
        {"tool": "anatomy", "params": {"base": "tmv"}, "caption": "Tobacco Mosaic Virus (TMV)"},
        {"tool": "anatomy", "params": {"base": "bacteriophage"}, "caption": "Bacteriophage"}]},
      "Figure 2.6 (a) TMV: single-stranded RNA in a helical capsid of capsomeres. (b) A bacteriophage: head, collar, sheath and tail fibres.",
      c=["virus-structure"]),
    T("vi-t4", ["In humans", "Symptoms in plants"], [
        ["Mumps, small pox", "Mosaic formation"], ["Herpes, influenza", "Leaf rolling and curling"],
        ["AIDS", "Yellowing and vein clearing"], ["", "Dwarfing and stunted growth"],
    ], title="Viral diseases", quick="Viral: mumps, small pox, herpes, influenza, AIDS; plant symptoms mosaic, leaf curl, yellowing, dwarfing.",
       c=["virus-diseases"]),
    TRAP("vi-tr1", "TMV, a plant virus, carries **single-stranded RNA**. A bacteriophage usually carries **double-stranded "
                   "DNA**. Neither carries both.", quick="TMV: ss RNA; bacteriophage: usually ds DNA.", c=["virus-genome"]),
    TOP("vi-top", "Why are viruses not placed in any of the five kingdoms?",
        "Because viruses are not living. They are very small and cause diseases like flu, so they are not classified.",
        "Classification groups living organisms, and living is understood as having a cell structure. Viruses are "
        "non-cellular: outside a living cell they have an inert crystalline structure and can be crystallised. They show "
        "life-like activity only inside a specific host, where they take over the host's machinery to replicate. Being "
        "neither clearly living nor cellular, they find no place in Whittaker's five kingdoms.",
        "It ties the decision to the definition of 'living' (cell structure) and gives the evidence on both sides.",
        c=["virus-status"]),
    CHK("vi-chk", [
        ("*Contagium vivum fluidum* was the name given by:", ["Ivanowsky", "Stanley", "Beijerinck", "Diener"], 2,
         "Beijerinck (1898) called the infectious fluid Contagium vivum fluidum."),
        ("Which statement about viruses is correct?", ["They contain both DNA and RNA", "Plant viruses usually have double-stranded DNA",
                                                       "The capsid is made of capsomeres", "They are active outside the host cell"], 2,
         "The protein coat (capsid) is made of capsomeres; no virus has both nucleic acids."),
    ], explain=("Describe the structure of a virus.", [
        "A virus is a nucleoprotein: protein plus genetic material",
        "The genetic material is RNA or DNA, never both, and it is infectious",
        "A protein coat, the capsid, made of capsomeres protects the nucleic acid",
        "Capsomeres are arranged in helical or polyhedral forms"])),
]

viroid = [
    D("vd-d1", "Viroid", "An infectious agent **smaller than viruses**, consisting of **free RNA** of low molecular weight "
      "that **lacks the protein coat** found in viruses.", quick="Viroid: free low-molecular-weight RNA, no protein coat.",
      c=["viroid"]),
    L("vd-l1", ["Discovered by **T.O. Diener** in **1971**.", "Causes **potato spindle tuber disease**.",
                "The name reflects the missing protein coat: virus-like, but only RNA."], title="Key facts", c=["viroid"]),
    CHK("vd-chk", [
        ("Viroids differ from viruses in lacking:", ["RNA", "a protein coat", "infectivity", "nucleic acid"], 1,
         "A viroid is free RNA; it lacks the protein coat of viruses."),
        ("Potato spindle tuber disease is caused by a:", ["prion", "bacteriophage", "viroid", "mycoplasma"], 2,
         "T.O. Diener (1971) found a viroid causing potato spindle tuber disease."),
    ]),
]

prion = [
    D("pr-d1", "Prion", "An infectious agent consisting of **abnormally folded protein**, similar in size to viruses, that "
      "transmits certain **infectious neurological diseases**.", quick="Prion: abnormally folded protein; neurological diseases.",
      c=["prion"]),
    T("pr-t1", ["Disease", "Host"], [["Bovine spongiform encephalopathy (**BSE**), 'mad cow disease'", "Cattle"],
                                    ["Creutzfeldt–Jacob disease (**CJD**)", "Humans"]],
      title="Prion diseases", quick="Prions: BSE (mad cow) in cattle; CJD in humans.", c=["prion"]),
    T("pr-t2", ["Agent", "Made of", "Protein coat", "Example disease"], [
        ["**Virus**", "Nucleoprotein: RNA or DNA + protein", "Present (capsid)", "Influenza, AIDS, tobacco mosaic"],
        ["**Viroid**", "Free RNA of low molecular weight", "Absent", "Potato spindle tuber"],
        ["**Prion**", "Abnormally folded protein", "— (the agent is protein)", "BSE, CJD"],
    ], title="Three acellular agents compared", c=["acellular-compare"]),
    TRAP("pr-tr1", "Viroid = RNA **without** protein. Prion = protein **without** a stated nucleic acid. Questions often "
                   "swap the two.", quick="Viroid: RNA only; prion: protein only.", c=["acellular-compare"]),
    CHK("pr-chk", [
        ("Mad cow disease is caused by:", ["a viroid", "a prion", "a bacteriophage", "Mycoplasma"], 1,
         "BSE (mad cow disease) is caused by prions, abnormally folded proteins."),
        ("The human counterpart of BSE is:", ["CJD", "AIDS", "Influenza", "Herpes"], 0,
         "Creutzfeldt–Jacob disease (CJD) is the analogous prion disease in humans."),
    ]),
]

lichen = [
    D("lc-d1", "Lichens", "**Symbiotic**, i.e. mutually useful, associations between **algae** and **fungi**.",
      quick="Lichens: mutually useful association of an alga and a fungus.", c=["lichen-def"]),
    T("lc-t1", ["Partner", "Name", "Nutrition", "Contribution"], [
        ["Alga", "**Phycobiont**", "Autotrophic", "Prepares food for the fungus"],
        ["Fungus", "**Mycobiont**", "Heterotrophic", "Provides shelter; absorbs mineral nutrients and water"],
    ], title="The two partners", quick="Phycobiont = alga (autotroph); mycobiont = fungus (heterotroph).", c=["lichen-partners"]),
    HOOK("lc-hook", "*Phyco-* = alga, *myco-* = fungus (as in phycology and mycology)."),
    P("lc-p1", "The association is so close that, seeing a lichen in nature, one would never imagine two different "
               "organisms within it. Lichens are ==very good pollution indicators==: **they do not grow in polluted areas**.",
      quick="Lichens do not grow in polluted areas: pollution indicators.", c=["lichen-indicator"]),
    TRAP("lc-tr1", "A lichen's **absence** suggests polluted air; its **presence** suggests clean air.",
         quick="Lichens present = clean air.", c=["lichen-indicator"]),
    CHK("lc-chk", [
        ("In a lichen, the mycobiont is the:", ["algal partner, autotrophic", "fungal partner, heterotrophic",
                                                "algal partner, heterotrophic", "fungal partner, autotrophic"], 1,
         "The mycobiont is the fungus (heterotrophic); the phycobiont is the alga (autotrophic)."),
        ("Lichens are good indicators of:", ["soil fertility", "air pollution", "water hardness", "temperature"], 1,
         "They do not grow in polluted areas."),
    ], explain=("Explain why a lichen is called a symbiotic association.", [
        "A lichen is an association of an alga (phycobiont) and a fungus (mycobiont)",
        "The alga is autotrophic and prepares food for the fungus",
        "The fungus provides shelter and absorbs mineral nutrients and water",
        "Both partners benefit, so the association is mutually useful (symbiotic)"])),
]

concepts_26 = {
    "virus-status": con("vi-p1", "Why viruses are not classified", "Non-cellular, inert and crystalline outside a host; replicate only inside one."),
    "virus-history": con("vi-t2", "Discovery of viruses", "Ivanowsky 1892, Beijerinck 1898, Stanley 1935."),
    "virus-structure": con("vi-l1", "Structure of viruses", "Nucleoprotein; capsid of capsomeres; RNA or DNA, never both."),
    "virus-genome": con("vi-t3", "Genetic material of viruses", "Plant viruses ss RNA; animal viruses RNA or ds DNA; phages usually ds DNA."),
    "virus-diseases": con("vi-t4", "Viral diseases", "Mumps, small pox, herpes, influenza, AIDS; plant mosaic, leaf curl."),
    "viroid": con("vd-d1", "Viroids", "Free low-molecular-weight RNA without a protein coat; potato spindle tuber."),
    "prion": con("pr-d1", "Prions", "Abnormally folded protein; BSE in cattle, CJD in humans."),
    "acellular-compare": con("pr-t2", "Virus, viroid and prion compared", "Virus: nucleic acid + protein; viroid: RNA only; prion: protein only."),
    "lichen-def": con("lc-d1", "Lichens", "A symbiotic association of an alga and a fungus."),
    "lichen-partners": con("lc-t1", "Phycobiont and mycobiont", "Phycobiont = alga, autotrophic; mycobiont = fungus, heterotrophic."),
    "lichen-indicator": con("lc-p1", "Lichens as pollution indicators", "They do not grow in polluted areas."),
}

NOTE_26 = note("2.6", "3bd27936-63bb-45af-af40-7f24fd806d5a", "Viruses, Viroids, Prions and Lichens", [
    sub("viruses", "93d0c76a-0f30-4b47-a915-a4bdd508632f", "Viruses", virus),
    sub("viroids", "a6c83c3c-bcb8-4a7e-8ccf-04677abf64d0", "Viroids", viroid),
    sub("prions", "a72043bc-37ea-42ff-8f0f-69e5c0579d59", "Prions", prion),
    sub("lichens", "ea2e8015-4566-4b5e-9eb3-8b405009d8f3", "Lichens", lichen),
], concepts_26, [
    "Viruses, viroids, prions and lichens are not in Whittaker's five kingdoms.",
    "Viruses: non-cellular, inert and crystalline outside a host; obligate parasites; RNA or DNA, never both.",
    "Ivanowsky 1892 (tobacco mosaic), Beijerinck 1898 (*Contagium vivum fluidum*), Stanley 1935 (crystallised).",
    "Capsid of capsomeres, helical or polyhedral; TMV has ss RNA, bacteriophages usually ds DNA.",
    "Viroid (Diener 1971): free RNA without a protein coat; potato spindle tuber disease.",
    "Prion: abnormally folded protein; BSE (mad cow) in cattle, CJD in humans.",
    "Lichen: alga (phycobiont, autotroph) + fungus (mycobiont, heterotroph); absent from polluted areas.",
], intro=intro_26)
