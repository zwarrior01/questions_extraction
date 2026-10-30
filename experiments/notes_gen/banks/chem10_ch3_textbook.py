"""Textbook figures of NCERT Science Class 10, Chapter 3 (Metals and Non-metals).

All 13 figures of the chapter, each drawn by a figure tool (figures-chem.js: lab_experiment, metallurgy; electron_transfer). The whole-page
"Source plate" scans in textbook_figures are not figures and are left out. Pages, sections and topics come from
backend/data/textbook_figures/<chapter>.json (saved from the textbook_figures table); where a row has no section, it is
set here from the book. Writes frontend/notes/data/figures/<chapter>.json, keeping figures collected from notes; then
run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/chem10_ch3_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "b4731dc6-8d18-4b73-ae58-8c4b83d1cf58"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")
SECTION_FIX = {}


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ('Figure 3.1', 'fig-3-1', 'Metals conduct heat', 'lab_experiment', {'scene': 'heat_conduct'}, 'Metals are good conductors of heat.'),
    ('Figure 3.2', 'fig-3-2', 'Metals conduct electricity', 'lab_experiment', {'scene': 'circuit'}, 'Metals are good conductors of electricity.'),
    ('Figure 3.3', 'fig-3-3', 'Action of steam on a metal', 'lab_experiment', {'scene': 'steam'}, 'Action of steam on a metal'),
    ('Figure 3.4', 'fig-3-4', 'Metals in salt solutions', 'lab_experiment', {'scene': 'displace'}, 'Reaction of metals with salt solutions'),
    ('Figure 3.5', 'fig-3-5', 'Formation of sodium chloride', 'electron_transfer', {'metal': 'Na', 'nonmetal': 'Cl', 'stage': 'ions'}, 'Formation of sodium chloride'),
    ('Figure 3.6', 'fig-3-6', 'Formation of magnesium chloride', 'electron_transfer', {'metal': 'Mg', 'nonmetal': 'Cl', 'stage': 'ions'}, 'Formation of magnesium chloride'),
    ('Figure 3.7', 'fig-3-7', 'Heating a salt', 'lab_experiment', {'scene': 'salt_heat'}, 'Heating a salt sample on a spatula'),
    ('Figure 3.8', 'fig-3-8', 'Conductivity of a salt solution', 'lab_experiment', {'scene': 'salt_conduct'}, 'Testing the conductivity of a salt solution'),
    ('Figure 3.9', 'fig-3-9', 'Activity series and metallurgy', 'metallurgy', {'view': 'series'}, 'Activity series and related metallurgy'),
    ('Figure 3.10', 'fig-3-10', 'Steps in extracting metals', 'metallurgy', {'view': 'flow'}, 'Steps involved in the extraction of metals from ores'),
    ('Figure 3.11', 'fig-3-11', 'Thermit welding', 'lab_experiment', {'scene': 'thermit'}, 'Thermit welding of railway tracks: iron(III) oxide and aluminium'),
    ('Figure 3.12', 'fig-3-12', 'Electrolytic refining of copper', 'lab_experiment', {'scene': 'refining'}, 'Electrolytic refining of copper. The electrolyte is a solution of acidified copper sulphate. The anode is impure copper, whereas, the cathode is a strip of pure copper. On passing electric current, pure copper is deposited on the cathode.'),
    ('Figure 3.13', 'fig-3-13', 'Conditions for rusting', 'lab_experiment', {'scene': 'rusting'}, 'Investigating the conditions under which iron rusts. In tube A, both air and water are present. In tube B, there is no air dissolved in the water. In tube C, the air is dry.'),
]

# book label → the understanding version (Play, chips, taps) and why it looks as it does, written from the chapter's text
EXPLORE = {
    'Figure 3.1': ({'scene': 'heat_conduct', 'at': 0, 'chips': True},
        'Press Play. The wire is heated near the clamp and the heat travels along the metal (red shows hot) until the wax at the free end melts and the pin drops. Metals are good conductors of heat. Tap copper: it conducts better than aluminium, so the pin falls sooner.'),
    'Figure 3.2': ({'scene': 'circuit', 'at': 0, 'chips': True},
        'Press Play to close the switch. With a metal between the clips electrons flow round the circuit and the bulb glows: metals conduct electricity. Tap sulphur or wood: no glow, they are non-conductors. Graphite, a form of the non-metal carbon, is the exception: it conducts.'),
    'Figure 3.3': ({'scene': 'steam', 'at': 0},
        'Press Play. Heating the wet glass wool makes steam, which passes over the hot iron. Hydrogen forms and collects in the inverted tube, pushing the water down, and the iron becomes black Fe₃O₄: 3Fe + 4H₂O → Fe₃O₄ + 4H₂. Iron reacts with steam though not with cold water.'),
    'Figure 3.4': ({'scene': 'displace', 'at': 0},
        'Press Play. In tube A the iron nail turns brown and the blue fades: iron displaces copper from copper sulphate. In tube B nothing happens: copper cannot displace iron. A more reactive metal displaces a less reactive one, which is how the reactivity series is built.'),
    'Figure 3.5': ({'metal': 'Na', 'nonmetal': 'Cl', 'at': 0},
        'Press Play. Sodium (2,8,1) gives its one outer electron to chlorine (2,8,7). Both reach a full outer shell like a noble gas: Na⁺ (2,8) and Cl⁻ (2,8,8). The opposite charges attract strongly: an ionic (electrovalent) bond.'),
    'Figure 3.6': ({'metal': 'Mg', 'nonmetal': 'Cl', 'at': 0},
        'Press Play. Magnesium (2,8,2) has two outer electrons and gives one to each of two chlorine atoms, becoming Mg²⁺ (2,8); each chlorine becomes Cl⁻ (2,8,8). So the formula is MgCl₂: the charges balance.'),
    'Figure 3.7': ({'scene': 'salt_heat', 'at': 0, 'chips': True},
        'Press Play. The salt is heated on a spatula and its temperature rises, but it needs a very high temperature to melt: NaCl melts at 1074 K (Table 3.4). Strong attraction between the oppositely charged ions makes ionic compounds hard solids with high melting points. Tap CaO: 2850 K, the flame cannot melt it.'),
    'Figure 3.8': ({'scene': 'salt_conduct', 'at': 0, 'chips': True},
        "Press Play to close the switch. In salt solution the bulb glows: dissolved Na⁺ and Cl⁻ can move, Na⁺ to one rod and Cl⁻ to the other. Tap 'solid salt': no glow, the ions are fixed in the crystal. Ionic compounds conduct only when molten or dissolved."),
    'Figure 3.9': ({'view': 'series', 'metal': 'Fe'},
        'The method of extraction depends on reactivity. Tap a metal. The most reactive (K to Al) hold oxygen too strongly for carbon, so they are extracted by electrolysis; the middle ones (Zn to Cu) are reduced with carbon; the least reactive (Ag, Au) are found free in nature.'),
    'Figure 3.10': ({'view': 'flow', 'path': 'medium_sulphide'},
        'Tap a branch to light its route from ore to metal. Every ore is first concentrated; then highly reactive metals go to electrolysis, medium ones are roasted (sulphides) or calcined (carbonates) to the oxide and reduced, and the least reactive need only roasting and refining.'),
    'Figure 3.11': ({'scene': 'thermit', 'at': 0},
        'Press Play. Aluminium is more reactive than iron, so it takes the oxygen from iron(III) oxide: Fe₂O₃ + 2Al → 2Fe + Al₂O₃. So much heat is given out that the iron forms molten; it runs into the gap between the rails and joins them as it cools (thermit welding).'),
    'Figure 3.12': ({'scene': 'refining', 'at': 0},
        'Press Play. Copper atoms at the impure anode lose electrons and go into solution as Cu²⁺; the ions move to the pure copper cathode, gain electrons and are deposited as copper. The anode thins, the cathode grows, and insoluble impurities fall as anode mud.'),
    'Figure 3.13': ({'scene': 'rusting', 'at': 0},
        'Press Play to let the days pass. Only the nails in tube A rust: they have both air and water. In B boiled water and an oil layer keep air out; in C calcium chloride keeps the air dry. Iron rusts only when air and water are both present.'),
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
        fig = {"id": f"chem10-03-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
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
    bank.setdefault("chapter", "Metals and Non-metals")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
