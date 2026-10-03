"""Figures of NCERT Biology Class 11, Chapter 15 (Body Fluids and Circulation) for the figure bank.

The book draws four figures (15.1 formed elements, 15.2 section of the heart, 15.3 a standard ECG, 15.4 the plan of
circulation) and one table (15.1 blood groups and donor compatibility). Figures beyond the book (origin "extra") draw
what the text explains in words, using only the book's own facts and numbers.

    python experiments/notes_gen/banks/bio11_ch15_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "177fa4b4-5fa5-4f4b-8780-8a5edbf06ac9"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


def fig(num, section, title, caption, tool, params, **extra):
    ref = num if num.startswith("Table") else f"Figure {num}"
    slug = num.lower().replace("table ", "table-").replace(".", "-")
    fid = f"bio11-15-{slug}" if slug.startswith("table") else f"bio11-15-fig-{slug}"
    return {"id": fid, "book_ref": ref, "origin": "textbook", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


def extra(slug, section, title, caption, tool, params, **more):
    return {"id": f"bio11-15-extra-{slug}", "book_ref": None, "origin": "extra", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **more}


FIGURES = [
    fig("15.1", "15.1", "Formed elements in blood",
        "Diagrammatic representation of the formed elements in blood: erythrocytes (RBC), platelets, and the five kinds of leucocytes. "
        "Granulocytes (eosinophil, basophil, neutrophil) have granules in the cytoplasm; agranulocytes (monocyte, lymphocytes) do not.",
        "anatomy", {"base": "formed_elements"}),
    fig("Table 15.1", "15.1", "Blood groups and donor compatibility",
        "ABO groups by the antigens on the RBCs and the antibodies in the plasma. A donor's RBCs must not carry an antigen that the "
        "recipient's plasma has antibodies against: so O can give to all (universal donor) and AB can receive from all (universal recipient).",
        "table", {"columns": ["Blood Group", "Antigens on\nRBCs", "Antibodies\nin Plasma", "Donor's Group"],
                  "rows": [["A", "A", "anti-B", "A, O"], ["B", "B", "anti-A", "B, O"], ["AB", "A, B", "nil", "AB, A, B, O"], ["O", "nil", "anti-A, B", "O"]]}),
    fig("15.2", "15.3", "Section of a human heart",
        "Four chambers: two thin-walled atria above, two thick-walled ventricles below. The tricuspid valve guards the right atrium–ventricle "
        "opening and the bicuspid (mitral) valve the left one, held by chordae tendineae. Yellow: the nodal tissue, SA node (pacemaker), "
        "AV node and the bundle of His running down the interventricular septum.",
        "anatomy", {"base": "heart_section"}),
    fig("15.3", "15.3", "Diagrammatic presentation of a standard ECG",
        "Each peak is named by a letter, P to T. P: the atria depolarise (and contract); QRS: the ventricles depolarise (contraction starts just "
        "after Q); T: the ventricles return to normal (repolarise), and its end marks the end of systole. Press Play to watch the trace drawn.",
        "ecg", {}),
    fig("15.4", "15.4", "Schematic plan of blood circulation in human",
        "Double circulation. Pulmonary: the right ventricle pumps deoxygenated blood through the pulmonary artery to the lungs; oxygenated blood "
        "returns by the pulmonary vein to the left atrium. Systemic: the left ventricle pumps oxygenated blood into the aorta, to the body parts; "
        "deoxygenated blood returns by the vena cava to the right atrium. Insets: a vein and an artery cut across (the vein's smooth muscle layer "
        "is thinner) and a capillary. Press Play to watch the blood flow.",
        "circulation_plan", {}),

    # ---- beyond the book: the chapter's facts, drawn
    extra("blood-composition", "15.1", "What blood is made of",
          "Spin a blood sample and it separates: straw-coloured plasma on top (about 55%), a thin pale layer of white cells and platelets, "
          "and the red cells at the bottom (formed elements, about 45%). The boxes list what each part contains; plasma without its clotting "
          "factors is serum.", "blood_composition", {}),
    extra("wbc-percent", "15.1", "Kinds of white blood cells and their share",
          "Neutrophils are the most abundant WBCs and basophils the fewest. Neutrophils and monocytes are phagocytic; lymphocytes (B and T) "
          "give the immune responses.", "range_bars",
          {"title": "Share of each kind of WBC (% of all WBCs)", "unit": "%", "max_value": 70,
           "items": [{"label": "Neutrophils", "min": 60, "max": 65, "note": "phagocytic: destroy foreign organisms"},
                     {"label": "Lymphocytes", "min": 20, "max": 25, "note": "B and T: immune responses"},
                     {"label": "Monocytes", "min": 6, "max": 8, "note": "phagocytic"},
                     {"label": "Eosinophils", "min": 2, "max": 3, "note": "resist infections; allergic reactions"},
                     {"label": "Basophils", "min": 0.5, "max": 1, "note": "histamine, serotonin, heparin; inflammation"}]}),
    extra("transfusion-abo", "15.1", "Who can give blood to whom (ABO)",
          "A donor's RBCs must not carry an antigen the recipient's plasma has antibodies against. Read across a row for whom a donor can "
          "give to: O gives to all (universal donor); read down a column for whom a recipient can accept: AB accepts all (universal recipient).",
          "transfusion_grid", {"highlight": ["donor-o", "recipient-ab"]}),
    extra("transfusion-rh", "15.1", "Matching Rh as well as ABO",
          "An Rh−ve person exposed to Rh+ve blood forms antibodies against the Rh antigen, so Rh is matched too: an Rh−ve recipient may "
          "receive only Rh−ve blood. O−ve can give to every group.", "transfusion_grid", {"rh": True}),
    extra("rh-pregnancy", "15.1", "Rh incompatibility in pregnancy (erythroblastosis foetalis)",
          "An Rh−ve mother carrying an Rh+ve foetus. The first pregnancy is safe; sensitisation at the first delivery makes the mother produce "
          "anti-Rh antibodies, which can destroy the RBCs of a later Rh+ve foetus (severe anaemia and jaundice, can be fatal). Giving anti-Rh "
          "antibodies to the mother immediately after the first delivery avoids it.", "rh_incompatibility", {}),
    extra("coagulation", "15.1", "How blood clots",
          "Injury makes platelets and the damaged tissue release factors; a cascade of plasma factors forms thrombokinase. With calcium ions it "
          "turns inactive prothrombin into thrombin; thrombin turns inactive fibrinogen into fibrin threads, whose mesh traps dead and damaged "
          "formed elements: the clot. Press Play to run the cascade.", "cascade",
          {"steps": [{"id": "trigger", "from": "Injury or trauma", "from_note": "at the site of a cut", "to": "Thrombokinase", "to_note": "an enzyme complex",
                      "by": "factors from platelets and tissues"},
                     {"id": "thrombin", "from": "Prothrombin", "from_note": "inactive, in plasma", "to": "Thrombin", "by": "thrombokinase + Ca²⁺"},
                     {"id": "fibrin", "from": "Fibrinogen", "from_note": "inactive, in plasma", "to": "Fibrin", "to_note": "a network of threads", "by": "thrombin"}],
           "clot": True}),
    extra("lymph", "15.2", "Tissue fluid and lymph",
          "As blood passes through capillaries, water and small water-soluble substances move out into the spaces between cells: the "
          "interstitial (tissue) fluid, with the same minerals as plasma. All exchange between blood and cells goes through it. Lymph vessels "
          "collect it and drain it back into major veins; this lymph carries lymphocytes, nutrients and hormones (fats are absorbed into lymph "
          "in the lacteals of the intestinal villi).", "tissue_fluid", {}),
    extra("open-closed", "15.3", "Open and closed circulatory systems",
          "In an open system blood leaves the vessels and fills open spaces (sinuses) around the organs; in a closed system it never leaves the "
          "vessels, so its flow can be regulated more precisely.", "circulation_types", {}),
    extra("vertebrate-hearts", "15.3", "Hearts of vertebrates (Exercise 8)",
          "Fishes: 2 chambers; the heart pumps deoxygenated blood to the gills and on to the body (single circulation). Amphibians and reptiles "
          "(except crocodiles): 3 chambers; oxygenated and deoxygenated blood mix in the single ventricle (incomplete double circulation). "
          "Crocodiles, birds and mammals: 4 chambers, no mixing (double circulation).", "heart_evolution", {}),
    extra("conduction", "15.3", "The heart's own conducting system",
          "Nodal tissue makes the heart beat by itself (myogenic). The SA node, the pacemaker, generates 70–75 action potentials a minute; the "
          "AV node passes them to the AV bundle (bundle of His), which divides into right and left bundles down the interventricular septum "
          "and ends in Purkinje fibres in the ventricle walls.", "anatomy",
          {"base": "heart_section", "extras": ["purkinje_fibres"], "labels": ["sa_node", "av_node", "bundle_of_his", "purkinje_fibres", "interventricular_septum", "right_atrium"],
           "highlight": ["sa_node", "av_node", "bundle_of_his", "purkinje_fibres"]}),
    extra("valves", "15.3", "Valves of the heart",
          "Valves let blood flow one way only: tricuspid (right atrium → right ventricle), bicuspid or mitral (left atrium → left ventricle), "
          "held by chordae tendineae; semilunar valves at the openings of the pulmonary artery and the aorta.", "anatomy",
          {"base": "heart_section", "labels": ["tricuspid_valve", "bicuspid_valve", "semilunar_valves", "chordae_tendineae", "right_ventricle", "left_ventricle", "aorta", "pulmonary_artery"],
           "highlight": ["tricuspid_valve", "bicuspid_valve", "semilunar_valves"]}),
    extra("cardiac-cycle", "15.3", "The cardiac cycle, step by step",
          "One cycle lasts 0.8 s at 72 beats per minute. Atrial systole tops up the ventricles (about 30% more blood); in ventricular systole "
          "the AV valves shut (first sound, lub) and the semilunar valves open; as the ventricles relax the semilunar valves shut (second "
          "sound, dub) and the AV valves open again. The bars and ECG below run in step (phase lengths approximate). Press Play.",
          "cardiac_cycle", {}),
    extra("ecg-meaning", "15.3", "What each wave of the ECG shows (Exercise 14)",
          "P: atria depolarise and then contract. QRS: ventricles depolarise; their contraction (systole) starts just after Q. T: ventricles "
          "repolarise; the end of T marks the end of systole.", "ecg", {"labels": "meanings", "systole": True}),
    extra("ecg-rate", "15.3", "Heart rate from an ECG; cardiac output",
          "Count the QRS complexes in a known time: 4 in 3.33 s at 72 beats/min. Move the slider: one cardiac cycle = 60 ÷ rate seconds, and "
          "cardiac output = stroke volume (70 mL) × heart rate ≈ 5 L/min.", "ecg",
          {"span": 3.4, "rate": 72, "stroke_volume": 70, "labels": "none", "count": {"from": 0, "to": 3.33}, "grid": True}),
    extra("vessel-walls", "15.4", "Walls of an artery, a vein and a capillary",
          "Arteries and veins both have three layers: tunica intima (squamous endothelium), tunica media (smooth muscle and elastic fibres) and "
          "tunica externa (fibrous connective tissue with collagen). The tunica media is comparatively thin in veins.", "vessel_walls",
          {"highlight": ["artery-media", "vein-media"]}),
    extra("pulmonary-circuit", "15.4", "Pulmonary circulation",
          "Right ventricle → pulmonary artery (deoxygenated blood) → lungs → pulmonary veins (oxygenated blood) → left atrium.",
          "circulation_plan", {"circuit": "pulmonary", "insets": False}),
    extra("systemic-circuit", "15.4", "Systemic circulation",
          "Left ventricle → aorta (oxygenated blood) → arteries, arterioles, capillaries of the body tissues → venules, veins, vena cava "
          "(deoxygenated blood) → right atrium. It supplies nutrients and O₂ and takes away CO₂ and other harmful substances.",
          "circulation_plan", {"circuit": "systemic", "insets": False}),
]


def main():
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Biology, Class 11")
    bank.setdefault("unit", "Human Physiology")
    bank["figures"] = FIGURES + [f for f in bank.get("figures") or [] if f.get("origin") not in ("textbook", "extra")]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(FIGURES)} figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
