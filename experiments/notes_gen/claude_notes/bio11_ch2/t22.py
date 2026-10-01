from build import *

general = [
    D("pg-d1", "Kingdom Protista", "The kingdom of **all single-celled eukaryotes**.",
      quick="Protista = all single-celled eukaryotes.", c=["protista-def"]),
    L("pg-l1", [
        "**Boundaries are not well defined**: what one biologist calls 'a photosynthetic protistan' another may call 'a plant'.",
        "Members are **primarily aquatic**.",
        "The kingdom forms a **link** with plants, animals and fungi.",
        "Cells are eukaryotic: a **well-defined nucleus** and other **membrane-bound organelles**.",
        "Some bear **flagella** or **cilia**.",
        "Reproduction is **asexual** and **sexual**; sexual reproduction involves **cell fusion and zygote formation**.",
    ], title="General features", c=["protista-features"]),
    T("pg-t1", ["Group", "Nutrition", "Outer covering", "Movement", "Example"], [
        ["**Chrysophytes**", "Mostly photosynthetic", "Silica-embedded shells (diatoms)", "Float passively (plankton)", "Diatoms, desmids"],
        ["**Dinoflagellates**", "Mostly photosynthetic", "Stiff cellulose plates", "Two flagella", "*Gonyaulax*"],
        ["**Euglenoids**", "Photosynthetic in light; heterotrophic without it", "Pellicle (no wall)", "Two flagella, short and long", "*Euglena*"],
        ["**Slime moulds**", "Saprophytic", "None on the body; spores have true walls", "Body creeps over decaying matter", "—"],
        ["**Protozoans**", "Heterotrophic (predators or parasites)", "Varies", "Pseudopodia, flagella, cilia or none", "*Amoeba*, *Paramoecium*"],
    ], title="The five protist groups at a glance",
       caption="Use this table as a map; each row is expanded in its own section below.", c=["protista-groups"]),
    HOOK("pg-hook", "NCERT's five groups in order: **C**an **D**octors **E**ver **S**ee **P**rotists? Chrysophytes, "
                    "Dinoflagellates, Euglenoids, Slime moulds, Protozoans."),
    CHK("pg-chk", [
        ("Members of Kingdom Protista are best described as:",
         ["unicellular prokaryotes", "multicellular eukaryotes", "single-celled eukaryotes", "acellular organisms"], 2,
         "All single-celled eukaryotes are placed under Protista."),
        ("Sexual reproduction in protists involves:", ["DNA transfer only", "cell fusion and zygote formation",
                                                       "plasmogamy followed by a dikaryon", "fragmentation"], 1,
         "Protists reproduce sexually by a process involving cell fusion and zygote formation."),
    ]),
]

chryso = [
    L("cr-l1", [
        "Includes **diatoms** and **golden algae (desmids)**.",
        "Found in **fresh water** and in **marine** environments.",
        "**Microscopic**; float passively in water currents (**plankton**).",
        "**Most are photosynthetic.**",
    ], title="Features", c=["chryso-features"]),
    L("cr-l2", [
        "The diatom cell wall forms **two thin overlapping shells** that fit together like a **soap box**.",
        "The walls are **embedded with silica**, so they are **indestructible**.",
        "Over billions of years the wall deposits accumulate in the habitat as **diatomaceous earth**.",
        "Being **gritty**, this soil is used in **polishing** and in **filtration of oils and syrups**.",
    ], style="number", title="From diatom wall to diatomaceous earth", c=["diatom-earth"]),
    D("cr-d1", "Diatomaceous earth", "The accumulation, over billions of years, of the indestructible silica-embedded "
      "cell walls of diatoms in their habitat.", quick="Diatomaceous earth: silica walls of diatoms; used in polishing and filtration.",
      c=["diatom-earth"]),
    P("cr-p1", "Diatoms are the ==chief 'producers' in the oceans==.", quick="Diatoms are the chief producers in the oceans.",
      c=["chryso-features"]),
    TRAP("cr-tr1", "Silica belongs to **diatoms** (chrysophytes). Cellulose plates belong to **dinoflagellates**. A "
                   "pellicle belongs to **euglenoids**.", quick="Silica: diatoms; cellulose plates: dinoflagellates; pellicle: euglenoids."),
    CHK("cr-chk", [
        ("Diatomaceous earth is used for:", ["biogas production", "polishing and filtration of oils and syrups",
                                             "making curd", "antibiotic production"], 1,
         "Being gritty, it is used in polishing and in filtration of oils and syrups."),
        ("The chief producers in the oceans are:", ["Dinoflagellates", "Euglenoids", "Diatoms", "Slime moulds"], 2,
         "NCERT names diatoms as the chief 'producers' in the oceans."),
    ]),
]

dino = [
    L("dn-l1", [
        "Mostly **marine** and **photosynthetic**.",
        "Appear **yellow, green, brown, blue or red**, depending on the main pigments in their cells.",
        "The cell wall has **stiff cellulose plates** on the outer surface.",
        "Most have **two flagella**: one lies **longitudinally**, the other **transversely** in a furrow between the wall plates.",
    ], title="Features", c=["dino-features"]),
    P("dn-p1", "In the figure, the {{fig-dinoflagellate.plates|cellulose plates}} form the armour. The "
               "{{fig-dinoflagellate.transverse_flagellum|transverse flagellum}} runs in the "
               "{{fig-dinoflagellate.furrow|furrow}} between the plates, and the "
               "{{fig-dinoflagellate.longitudinal_flagellum|longitudinal flagellum}} trails behind.", c=["dino-features"]),
    F("fig-dinoflagellate", "anatomy", {"base": "dinoflagellate"}, "Figure 2.4 (a) A dinoflagellate.", c=["dino-features"]),
    D("dn-d1", "Red tide", "The sea appears red when red dinoflagellates such as *Gonyaulax* multiply very rapidly. "
      "Toxins released by such large numbers may even kill other marine animals such as fishes.",
      quick="Red tides: rapid multiplication of *Gonyaulax*; toxins can kill fish.", c=["red-tide"]),
    CHK("dn-chk", [
        ("Red tides are caused by:", ["*Euglena*", "*Nostoc*", "*Gonyaulax*", "*Paramoecium*"], 2,
         "Red dinoflagellates such as Gonyaulax multiply rapidly and make the sea appear red."),
        ("The two flagella of a dinoflagellate are arranged:",
         ["one longitudinally, one transversely in a furrow between wall plates", "both at the front of the cell",
          "one short and one long, both at the front", "inside a gullet"], 0,
         "One lies longitudinally and the other transversely in a furrow between the wall plates."),
    ]),
]

eugl = [
    L("eg-l1", [
        "Mostly **freshwater**, found in **stagnant water**.",
        "**No cell wall**: a protein-rich **pellicle** makes the body **flexible**.",
        "**Two flagella**, one **short** and one **long**.",
        "**Photosynthetic in sunlight**; without sunlight they behave as **heterotrophs**, predating on smaller organisms.",
        "Their pigments are **identical to those of higher plants**.",
    ], title="Features", c=["eugl-features"]),
    D("eg-d1", "Pellicle", "A protein-rich layer, present in euglenoids instead of a cell wall, that makes the body flexible.",
      quick="Pellicle: protein-rich, flexible; replaces the cell wall in euglenoids.", c=["pellicle"]),
    P("eg-p1", "In *Euglena*, the {{fig-euglena.pellicle|pellicle}} bounds the cell, and the "
               "{{fig-euglena.long_flagellum|long}} and {{fig-euglena.short_flagellum|short flagellum}} arise at the front. "
               "The {{fig-euglena.chloroplast|chloroplasts}} carry plant-like pigments.", c=["eugl-features"]),
    F("fig-euglena", "anatomy", {"base": "euglena"}, "Figure 2.4 (b) *Euglena*.", c=["eugl-features"]),
    TIP("eg-tip", "*Euglena* is the standard example of an organism that is autotrophic in light and heterotrophic in "
                  "darkness. Such organisms are why 'plant or animal?' had no good answer, and why Protista exists."),
    TRAP("eg-tr1", "Two-flagella protists differ in arrangement. Euglenoids: **short + long**. Dinoflagellates: "
                   "**longitudinal + transverse**.", quick="Euglenoids: short + long flagella; dinoflagellates: longitudinal + transverse."),
    CHK("eg-chk", [
        ("Instead of a cell wall, *Euglena* has a:", ["silica shell", "pellicle", "cellulose plate", "chitin wall"], 1,
         "Euglenoids have a protein-rich pellicle that makes the body flexible."),
        ("When deprived of sunlight, *Euglena*:", ["forms a plasmodium", "forms spores and stops feeding",
                                                    "behaves as a heterotroph by predating on smaller organisms", "dies"], 2,
         "Euglenoids are photosynthetic in light and heterotrophic without it."),
    ]),
]

slime = [
    D("sm-d1", "Slime moulds", "**Saprophytic protists** whose body moves along decaying twigs and leaves, engulfing organic material.",
      quick="Slime moulds: saprophytic protists on decaying twigs and leaves.", c=["slime-def"]),
    L("sm-l1", [
        "**Feeding**: the body moves along decaying twigs and leaves, engulfing organic material.",
        "**Suitable conditions**: cells form an aggregation called a **plasmodium**, which may spread over **several feet**.",
        "**Unfavourable conditions**: the plasmodium differentiates into **fruiting bodies** that bear **spores** at their tips.",
        "**Spores** have **true walls**, are extremely resistant, survive for many years, and are dispersed by **air currents**.",
    ], style="number", title="Life of a slime mould", c=["slime-cycle"]),
    P("sm-p1", "The figure shows the {{fig-slime-mould.plasmodium|plasmodium}} with its many "
               "{{fig-slime-mould.nuclei|nuclei}}, and a {{fig-slime-mould.fruiting_body|fruiting body}} carrying "
               "{{fig-slime-mould.spores|spores}}.", c=["slime-cycle"]),
    F("fig-slime-mould", "anatomy", {"base": "slime_mould", "extras": ["fruiting_bodies"]}, "Figure 2.4 (c) A slime mould.", c=["slime-cycle"]),
    TRAP("sm-tr1", "**plasmodium** (lower case) is the slime mould aggregation. *Plasmodium* (italic) is the malarial "
                   "parasite, a sporozoan protozoan. Same word, different meanings.",
         quick="plasmodium = slime mould aggregation; *Plasmodium* = malarial parasite.", c=["slime-cycle"]),
    CHK("sm-chk", [
        ("Under unfavourable conditions, the plasmodium of a slime mould:", ["forms a pellicle", "forms heterocysts",
          "differentiates into fruiting bodies bearing spores", "undergoes karyogamy"], 2,
         "During unfavourable conditions the plasmodium forms fruiting bodies with spores at their tips."),
        ("The spores of slime moulds are:", ["walled, highly resistant and dispersed by air currents", "naked and short-lived",
                                             "motile zoospores", "produced inside asci"], 0,
         "The spores possess true walls, survive for many years and are dispersed by air currents."),
    ]),
]

proto = [
    P("pz-p1", "All protozoans are **heterotrophs**, living as **predators** or **parasites**. They are believed to be "
               "==primitive relatives of animals==. They fall into **four major groups**.", c=["proto-def"]),
    T("pz-t1", ["Group", "Defining feature", "Habitat and lifestyle", "Examples"], [
        ["**Amoeboid**", "Pseudopodia (false feet) to move and capture prey", "Fresh water, sea water, moist soil; marine forms "
         "have silica shells; some are parasites", "*Amoeba*; *Entamoeba* (parasite)"],
        ["**Flagellated**", "Flagella", "Free-living or parasitic; parasitic forms cause **sleeping sickness**", "*Trypanosoma*"],
        ["**Ciliated**", "Thousands of cilia; a gullet", "Aquatic, actively moving", "*Paramoecium*"],
        ["**Sporozoans**", "An infectious spore-like stage in the life cycle", "Diverse organisms", "*Plasmodium* (malaria)"],
    ], title="The four groups of protozoans", quick="Amoeboid: pseudopodia; flagellated: Trypanosoma; ciliated: Paramoecium; sporozoans: Plasmodium.",
       c=["proto-groups"]),
    L("pz-l1", [
        "Rows of {{fig-paramoecium.cilia|cilia}} beat in a coordinated way.",
        "This steers water laden with food into the {{fig-paramoecium.gullet|gullet}}.",
        "The gullet is a cavity that opens to the outside of the cell surface.",
    ], style="number", title="How *Paramoecium* feeds", c=["paramoecium"]),
    F("fig-paramoecium", "anatomy", {"base": "paramoecium"}, "Figure 2.4 (d) *Paramoecium*.", c=["paramoecium"]),
    P("pz-p2", "The most notorious sporozoan is *Plasmodium*, which causes **malaria**, a disease with a staggering "
               "effect on the human population."),
    TRAP("pz-tr1", "Match parasite to group carefully: *Trypanosoma* is **flagellated** (sleeping sickness); "
                   "*Plasmodium* is a **sporozoan** (malaria); *Entamoeba* is **amoeboid**.",
         quick="Trypanosoma flagellated; Plasmodium sporozoan; Entamoeba amoeboid.", c=["proto-groups"]),
    TOP("pz-top", "Name the four groups of protozoans with one example each.",
        "Amoeba, Paramecium, Plasmodium and Trypanosoma are protozoans. They are heterotrophs and some cause diseases.",
        "Protozoans are heterotrophs (predators or parasites) in four groups: (i) **amoeboid**, moving and catching prey with "
        "pseudopodia, e.g. *Amoeba*; (ii) **flagellated**, bearing flagella, e.g. *Trypanosoma* (sleeping sickness); (iii) "
        "**ciliated**, with thousands of cilia and a gullet, e.g. *Paramoecium*; (iv) **sporozoans**, with an infectious "
        "spore-like stage, e.g. *Plasmodium* (malaria).",
        "Each example is attached to a named group and that group's defining feature; the average answer lists organisms only.",
        c=["proto-groups"]),
    CHK("pz-chk", [
        ("Sleeping sickness is caused by:", ["*Plasmodium*", "*Entamoeba*", "*Paramoecium*", "*Trypanosoma*"], 3,
         "Trypanosoma, a parasitic flagellated protozoan, causes sleeping sickness."),
        ("Which group of protozoans has an infectious spore-like stage in its life cycle?",
         ["Ciliated", "Sporozoans", "Amoeboid", "Flagellated"], 1,
         "Sporozoans have an infectious spore-like stage; Plasmodium is the best-known example."),
    ], explain=("Explain how *Paramoecium* obtains its food.", [
        "Paramoecium is a ciliated protozoan with thousands of cilia",
        "It has a gullet, a cavity opening to the outside of the cell surface",
        "Coordinated beating of rows of cilia steers food-laden water into the gullet"])),
]

concepts = {
    "protista-def": con("pg-d1", "Protista = single-celled eukaryotes", "Unicellular and eukaryotic, whatever the nutrition."),
    "protista-features": con("pg-l1", "General features of protists", "Aquatic, nucleus and organelles, flagella or cilia, sexual reproduction by cell fusion."),
    "protista-groups": con("pg-t1", "The five protist groups", "Chrysophytes, dinoflagellates, euglenoids, slime moulds, protozoans."),
    "chryso-features": con("cr-l1", "Chrysophytes", "Diatoms and desmids; plankton; chief producers of the ocean."),
    "diatom-earth": con("cr-d1", "Diatom walls and diatomaceous earth", "Silica walls are indestructible; deposits are used for polishing and filtration."),
    "dino-features": con("dn-l1", "Dinoflagellates", "Marine, cellulose plates, two flagella (longitudinal + transverse)."),
    "red-tide": con("dn-d1", "Red tides", "Rapid multiplication of Gonyaulax; toxins kill fish."),
    "eugl-features": con("eg-l1", "Euglenoids", "Freshwater, pellicle, two unequal flagella, autotroph in light, heterotroph in dark."),
    "pellicle": con("eg-d1", "Pellicle", "Protein-rich flexible layer instead of a wall."),
    "slime-def": con("sm-d1", "Slime moulds", "Saprophytic protists feeding on decaying twigs and leaves."),
    "slime-cycle": con("sm-l1", "Plasmodium and spores of slime moulds", "Plasmodium in good conditions; fruiting bodies with walled spores in bad."),
    "proto-def": con("pz-p1", "Protozoans", "All heterotrophs, predators or parasites, primitive relatives of animals."),
    "proto-groups": con("pz-t1", "Four groups of protozoans", "Amoeboid, flagellated, ciliated, sporozoans with one example each."),
    "paramoecium": con("pz-l1", "Feeding in Paramoecium", "Cilia steer food-laden water into the gullet."),
}

recap = [
    "Protista: all single-celled eukaryotes; primarily aquatic; boundaries not well defined.",
    "Chrysophytes (diatoms, desmids): silica shells like a soap box → diatomaceous earth; chief producers of the oceans.",
    "Dinoflagellates: marine, cellulose plates, two flagella; *Gonyaulax* causes red tides.",
    "Euglenoids: pellicle, short and long flagella; photosynthetic in light, heterotrophic in darkness.",
    "Slime moulds: saprophytic; plasmodium in good conditions, walled spores in fruiting bodies in bad.",
    "Protozoans: amoeboid (*Amoeba*), flagellated (*Trypanosoma*), ciliated (*Paramoecium*), sporozoans (*Plasmodium*).",
]

NOTE = note("2.2", "c1b8480b-9b4a-4a04-a877-c233aff16bce", "Kingdom Protista", [
    sub("protista-general", "86cd68f7-80a7-446c-a675-e2e8a2add882", "General Characteristics of Protista", general),
    sub("chrysophytes", "0f17d074-ad27-4691-a3a6-9cb5eb80bc88", "Chrysophytes", chryso),
    sub("dinoflagellates", "25933790-e5fb-4f3c-834a-ee93473d19bf", "Dinoflagellates", dino),
    sub("euglenoids", "ffecb9cd-45e8-448a-a515-5b6caa2f1bec", "Euglenoids", eugl),
    sub("slime-moulds", "5198964b-4640-4a0b-ac93-f26569fe5f94", "Slime Moulds", slime),
    sub("protozoans", "dc138973-c193-4fa8-ac7a-51287d568f5c", "Protozoans", proto),
], concepts, recap)
