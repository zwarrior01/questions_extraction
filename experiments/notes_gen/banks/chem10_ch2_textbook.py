"""Textbook figures of NCERT Science Class 10, Chapter 2 (Acids, Bases and Salts).

All 10 figures of the chapter, each drawn by a figure tool (figures-chem.js: lab_experiment, ph_scale, hazard_sign). The whole-page
"Source plate" scans in textbook_figures are not figures and are left out. Pages, sections and topics come from
backend/data/textbook_figures/<chapter>.json (saved from the textbook_figures table); where a row has no section, it is
set here from the book. Writes frontend/notes/data/figures/<chapter>.json, keeping figures collected from notes; then
run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/chem10_ch2_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "cd323839-6c60-4489-81ef-da9a850fc375"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")
SECTION_FIX = {}


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ('Figure 2.1', 'fig-2-1', 'Zinc and acid: testing hydrogen', 'lab_experiment', {'scene': 'h2_test'}, 'Reaction of zinc granules with dilute sulphuric acid and testing hydrogen gas by burning'),
    ('Figure 2.2', 'fig-2-2', 'Carbon dioxide and lime water', 'lab_experiment', {'scene': 'co2_test'}, 'Passing carbon dioxide gas through calcium hydroxide solution'),
    ('Figure 2.3', 'fig-2-3', 'Acid solution conducts electricity', 'lab_experiment', {'scene': 'conduct'}, 'Acid solution in water conducts electricity'),
    ('Figure 2.4', 'fig-2-4', 'Dry HCl gas and litmus', 'lab_experiment', {'scene': 'hcl_dry'}, 'Preparation of HCl gas'),
    ('Figure 2.5', 'fig-2-5', 'Corrosive warning sign', 'hazard_sign', {}, 'Warning sign displayed on containers containing concentrated acids and bases'),
    ('Figure 2.6', 'fig-2-6', 'pH and H⁺ / OH⁻ concentration', 'ph_scale', {'view': 'ions'}, 'Variation of pH with the change in concentration of H⁺(aq) and OH⁻(aq) ions'),
    ('Figure 2.7', 'fig-2-7', 'pH of common substances', 'ph_scale', {'view': 'indicator'}, 'pH of some common substances shown on a pH paper (colours are only a rough guide)'),
    ('Figure 2.8', 'fig-2-8', 'The chlor-alkali process', 'lab_experiment', {'scene': 'chlor_alkali'}, 'Important products from the chlor-alkali process'),
    ('Figure 2.9', 'fig-2-9', 'Removing water of crystallisation', 'lab_experiment', {'scene': 'cuso4_water'}, 'Removing water of crystallisation'),
    ('Figure 2.10', 'fig-2-10', 'Soda-acid fire extinguisher', 'lab_experiment', {'scene': 'extinguisher'}, '(a) Ignition tube containing dilute sulphuric acid suspended in a wash-bottle containing sodium hydrogencarbonate, (b) Discharge coming out of the nozzle'),
]

# book label → the understanding version (Play, chips, taps) and why it looks as it does, written from the chapter's text
EXPLORE = {
    'Figure 2.1': ({'scene': 'h2_test', 'at': 0},
        'Press Play. Zinc reacts with dilute sulphuric acid; the gas goes through the delivery tube into soap solution and fills soap bubbles that float up. A burning candle near a bubble makes it burn with a pop: the gas is hydrogen. Acid + metal → salt + hydrogen.'),
    'Figure 2.2': ({'scene': 'co2_test', 'at': 0},
        'Press Play. Hydrochloric acid on sodium carbonate fizzes, giving carbon dioxide. Bubbled through lime water it turns it milky, because insoluble calcium carbonate forms. Keep going: excess CO₂ makes soluble calcium hydrogencarbonate and the milkiness clears. Acid + carbonate → salt + water + CO₂.'),
    'Figure 2.3': ({'scene': 'conduct', 'at': 0, 'chips': True},
        'Press Play. With dilute HCl or H₂SO₄ the bulb glows: in water acids give H⁺ ions (and the anions), and moving ions carry the current. Tap glucose or alcohol: they contain hydrogen but give no H⁺ ions in water, so the bulb stays dark. That is why they are not acids.'),
    'Figure 2.4': ({'scene': 'hcl_dry', 'at': 0, 'chips': True},
        "Press Play. Concentrated sulphuric acid on sodium chloride makes hydrogen chloride gas, dried by the calcium chloride guard tube. Dry blue litmus does not change: dry HCl gives no H⁺ ions. Tap 'moist': on wet litmus HCl forms H₃O⁺ and the paper turns red. Acids show their acidic properties only in water."),
    'Figure 2.5': ({},
        'The corrosive sign warns that concentrated acids and bases destroy materials and burn skin (tap the bar and the hand). Mixing a concentrated acid with water gives out a lot of heat, so the acid must be added slowly to water with stirring, never water to the acid.'),
    'Figure 2.6': ({'view': 'ions', 'pH': 3},
        'Slide the pH. The more H⁺ ions, the lower the pH and the more acidic the solution; at 7 H⁺ and OH⁻ balance (neutral); above 7 OH⁻ wins (basic). Each step of 1 on the scale is ten times more or less H⁺, so pH 3 has ten thousand times the H⁺ of pure water.'),
    'Figure 2.7': ({'view': 'indicator', 'pH': 2.2},
        'Universal indicator shows a different colour at each pH. Tap a substance from the book: gastric juice about 1.2, lemon juice 2.2, pure water 7, blood 7.4, milk of magnesia 10, sodium hydroxide about 14. Or slide the pH yourself.'),
    'Figure 2.8': ({'scene': 'chlor_alkali', 'at': 0},
        'Press Play. Electricity passed through brine gives chlorine at the anode, hydrogen at the cathode, and sodium hydroxide solution near the cathode, because Na⁺ moves through the membrane to join the OH⁻ there: 2NaCl + 2H₂O → 2NaOH + Cl₂ + H₂. All three products are useful (listed under the cell): that is why it is called the chlor-alkali process.'),
    'Figure 2.9': ({'scene': 'cuso4_water', 'at': 0},
        'Press Play. On heating, blue copper sulphate crystals give off water (droplets on the tube) and turn white: the colour came from the water of crystallisation, CuSO₄·5H₂O. Add a few drops of water to the cooled white solid and it turns blue again.'),
    'Figure 2.10': ({'scene': 'extinguisher', 'at': 0},
        'Press Play. Tilting the bottle mixes the dilute sulphuric acid with sodium hydrogencarbonate solution. Carbon dioxide forms fast, its pressure drives the liquid out of the nozzle, and the spray with CO₂ cuts off air from the fire.'),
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
        fig = {"id": f"chem10-02-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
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
    bank.setdefault("chapter", "Acids, Bases and Salts")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
