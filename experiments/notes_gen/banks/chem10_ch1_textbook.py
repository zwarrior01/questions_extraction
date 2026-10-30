"""Textbook figures of NCERT Science Class 10, Chapter 1 (Chemical Reactions and Equations).

All 11 figures of the chapter, each drawn by a figure tool (figures-chem.js: lab_experiment). The whole-page
"Source plate" scans in textbook_figures are not figures and are left out. Pages, sections and topics come from
backend/data/textbook_figures/<chapter>.json (saved from the textbook_figures table); where a row has no section, it is
set here from the book. Writes frontend/notes/data/figures/<chapter>.json, keeping figures collected from notes; then
run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/chem10_ch1_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "a577f55d-af2d-4765-b7cc-366ee56302b9"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")
SECTION_FIX = {}


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ('Figure 1.1', 'fig-1-1', 'Burning magnesium ribbon', 'lab_experiment', {'scene': 'mg_burn'}, 'Burning of a magnesium ribbon in air and collection of magnesium oxide in a watch-glass'),
    ('Figure 1.2', 'fig-1-2', 'Hydrogen from zinc and dilute acid', 'lab_experiment', {'scene': 'zn_acid'}, 'Formation of hydrogen gas by the action of dilute sulphuric acid on zinc'),
    ('Figure 1.3', 'fig-1-3', 'Slaked lime from calcium oxide', 'lab_experiment', {'scene': 'cao_water'}, 'Formation of slaked lime by the reaction of calcium oxide with water'),
    ('Figure 1.4', 'fig-1-4', 'Heating ferrous sulphate', 'lab_experiment', {'scene': 'feso4_heat'}, 'Correct way of heating the boiling tube containing crystals of ferrous sulphate and of smelling the odour'),
    ('Figure 1.5', 'fig-1-5', 'Heating lead nitrate', 'lab_experiment', {'scene': 'pbno3_heat'}, 'Heating of lead nitrate and emission of nitrogen dioxide'),
    ('Figure 1.6', 'fig-1-6', 'Electrolysis of water', 'lab_experiment', {'scene': 'electrolysis'}, 'Electrolysis of water'),
    ('Figure 1.7', 'fig-1-7', 'Silver chloride in sunlight', 'lab_experiment', {'scene': 'agcl_sun'}, 'Silver chloride turns grey in sunlight to form silver metal'),
    ('Figure 1.8(a)', 'fig-1-8a', 'Iron nails in copper sulphate', 'lab_experiment', {'scene': 'fe_cuso4'}, '(a) Iron nails dipped in copper sulphate solution'),
    ('Figure 1.8(b)', 'fig-1-8b', 'Before and after: nails and solutions', 'lab_experiment', {'scene': 'fe_cuso4', 'compare': True}, '(b) Iron nails and copper sulphate solutions compared before and after the experiment'),
    ('Figure 1.9', 'fig-1-9', 'Barium sulphate precipitate', 'lab_experiment', {'scene': 'bacl2'}, 'Formation of barium sulphate and sodium chloride'),
    ('Figure 1.10', 'fig-1-10', 'Oxidation of copper', 'lab_experiment', {'scene': 'cu_heat'}, 'Oxidation of copper to copper oxide'),
]

# book label → the understanding version (Play, chips, taps) and why it looks as it does, written from the chapter's text
EXPLORE = {
    'Figure 1.1': ({'scene': 'mg_burn', 'at': 0},
        'Press Play. The magnesium ribbon catches fire and burns with a dazzling white light, and white powder (magnesium oxide) collects in the watch-glass. Magnesium has combined with oxygen of the air: a combination reaction, 2Mg + O₂ → 2MgO. A new substance with new properties tells us a chemical reaction happened.'),
    'Figure 1.2': ({'scene': 'zn_acid', 'at': 0},
        'Press Play. Bubbles of hydrogen form on the zinc and escape through the glass tube, and the flask becomes warm. Zinc displaces hydrogen from the acid: Zn + H₂SO₄ → ZnSO₄ + H₂. Gas given off and a change in temperature are both signs of a chemical reaction.'),
    'Figure 1.3': ({'scene': 'cao_water', 'at': 0},
        'Press Play. Calcium oxide (quicklime) reacts vigorously with water and the beaker becomes hot (watch the thermometer). Two substances combine into one, calcium hydroxide (slaked lime), and heat is given out: a combination reaction that is also exothermic.'),
    'Figure 1.4': ({'scene': 'feso4_heat', 'at': 0},
        'Press Play. Green ferrous sulphate crystals first lose their water (droplets on the tube), then turn reddish-brown as Fe₂O₃ forms, and SO₂ and SO₃ escape with the smell of burning sulphur. One substance splits into several on heating: thermal decomposition. Point the tube away from people and waft the gas towards the nose.'),
    'Figure 1.5': ({'scene': 'pbno3_heat', 'at': 0},
        'Press Play. Lead nitrate crackles on heating and gives off brown fumes of nitrogen dioxide, with oxygen; lead oxide remains. 2Pb(NO₃)₂ → 2PbO + 4NO₂ + O₂: another thermal decomposition.'),
    'Figure 1.6': ({'scene': 'electrolysis', 'at': 0},
        'Press Play. Electric current splits water into hydrogen at the cathode (−) and oxygen at the anode (+). The hydrogen tube fills twice as fast, because 2H₂O → 2H₂ + O₂ gives two molecules of hydrogen for every one of oxygen. Decomposition by electricity.'),
    'Figure 1.7': ({'scene': 'agcl_sun', 'at': 0},
        'Press Play. In sunlight white silver chloride slowly turns grey as silver metal forms: 2AgCl → 2Ag + Cl₂. Light supplies the energy, so this is a photolytic decomposition; black-and-white photography uses it.'),
    'Figure 1.8(a)': ({'scene': 'fe_cuso4', 'at': 0},
        "Press Play. A brown layer of copper forms on the iron nails and the blue copper sulphate solution fades towards pale green. Iron is more reactive than copper, so it takes copper's place: Fe + CuSO₄ → FeSO₄ + Cu, a displacement reaction."),
    'Figure 1.8(b)': ({'scene': 'fe_cuso4', 'at': 0, 'compare': True},
        'Compare before and after: the nail taken out of the solution is coated brown with copper, and the solution (B) is paler than the starting blue (A) because Cu²⁺ ions have been replaced by Fe²⁺. Press Play to watch it happen.'),
    'Figure 1.9': ({'scene': 'bacl2', 'at': 0},
        'Press Play. As soon as sodium sulphate meets barium chloride a white precipitate of barium sulphate forms. The ions exchange partners (watch the close-up): Ba²⁺ and SO₄²⁻ form insoluble BaSO₄ while Na⁺ and Cl⁻ stay in solution. A double displacement (precipitation) reaction.'),
    'Figure 1.10': ({'scene': 'cu_heat', 'at': 0},
        'Press Play. Heated in air, brown copper becomes coated with black copper oxide: it gains oxygen (oxidation). Then hydrogen is passed over the hot black solid and the brown copper returns: copper oxide loses oxygen (reduction) while hydrogen is oxidised to water. One substance oxidised and another reduced together: a redox reaction.'),
}


def build():
    src = {f["label"]: f for f in json.load(open(SOURCE, encoding="utf-8"))["figures"]}
    missing = [lab for lab, *_ in FIGS if lab not in src]
    if missing:
        raise SystemExit(f"labels not in {os.path.relpath(SOURCE, ROOT)}: {missing}")
    if len(FIGS) != len(src):
        raise SystemExit(f"{len(src)} figures in the source, {len(FIGS)} here")
    out = []
    for label, suffix, title, tool, params, caption in FIGS:
        s = src[label]
        fig = {"id": f"chem10-01-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
               "section": s.get("section_number") or SECTION_FIX.get(label), "topic_id": s.get("topic_id"), "subtopic_id": None, "page": s.get("page"),
               "tool": tool, "params": params, "status": "checked"}
        if label in EXPLORE:
            fig["explore"] = {"params": EXPLORE[label][0], "why": EXPLORE[label][1]}
            if tool == "panels":
                fig["explore"]["tool"] = params["panels"][0]["tool"]
        out.append(fig)
    return out


def main():
    figures = build()
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Science, Class 10")
    bank.setdefault("chapter", "Chemical Reactions and Equations")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
