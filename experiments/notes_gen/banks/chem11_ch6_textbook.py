"""Textbook figures of NCERT Chemistry Class 11, Chapter 6 (Equilibrium).

All 16 figures of the book, numbered and unnumbered, each drawn by a figure tool (figures-chem.js: vapour_pressure, eq_kinetics, water_transfer, kc_extent, no2_temperature, hydration, proton_transfer, ph_paper;
portraits from figures.js). Pages, sections and topics come from backend/data/textbook_figures/<chapter>.json (saved
from the textbook_figures table); the book's captions are written here. Writes frontend/notes/data/figures/<chapter>.json,
keeping figures collected from notes; then run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/chem11_ch6_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "6eaad21a-376c-4b2e-a1ff-a59829d25aa2"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ('Fig. 6.1', 'fig-6-1', 'Measuring the equilibrium vapour pressure of water', 'vapour_pressure', {}, 'Measuring equilibrium vapour pressure of water at a constant temperature.'),
    ('Fig. 6.2', 'fig-6-2', 'Attainment of chemical equilibrium', 'eq_kinetics', {'reaction': 'generic'}, 'Attainment of chemical equilibrium.'),
    ('Fig. 6.3', 'fig-6-3', 'Dynamic equilibrium with two cylinders', 'water_transfer', {}, 'Demonstrating dynamic nature of equilibrium. (a) Initial stage (b) final stage after the equilibrium is attained.'),
    ('Fig. 6.4', 'fig-6-4', 'Equilibrium for N₂ + 3H₂ ⇌ 2NH₃', 'eq_kinetics', {'reaction': 'haber'}, 'Depiction of equilibrium for the reaction N₂(g) + 3H₂(g) ⇌ 2NH₃(g).'),
    ('Fig. 6.5', 'fig-6-5', 'H₂ + I₂ ⇌ 2HI from either direction', 'eq_kinetics', {'reaction': 'hi', 'from': 'both'}, 'Chemical equilibrium in the reaction H₂(g) + I₂(g) ⇌ 2HI(g) can be attained from either direction.'),
    ('Fig. 6.6', 'fig-6-6', 'Extent of reaction and Kc', 'kc_extent', {'view': 'scale'}, 'Dependence of extent of reaction on Kc.'),
    ('Fig. 6.7', 'fig-6-7', 'Predicting the direction of a reaction', 'kc_extent', {'view': 'direction'}, 'Predicting the direction of the reaction.'),
    ('Fig. 6.8', 'fig-6-8', 'Adding H₂ to the H₂ + I₂ ⇌ 2HI equilibrium', 'eq_kinetics', {'reaction': 'hi_add'}, 'Effect of addition of H₂ on change of concentration for the reactants and products in the reaction, H₂(g) + I₂(g) ⇌ 2HI(g).'),
    ('Fig. 6.9', 'fig-6-9', 'Temperature and 2NO₂ ⇌ N₂O₄', 'no2_temperature', {}, 'Effect of temperature on equilibrium for the reaction, 2NO₂(g) ⇌ N₂O₄(g).'),
    ('Fig. 6.10', 'fig-6-10', 'NaCl dissolving in water', 'hydration', {}, 'Dissolution of sodium chloride in water. Na⁺ and Cl⁻ ions are stabilised by their hydration with polar water molecules.'),
    ('Unnumbered portrait p22: Faraday', 'portrait-faraday', 'Michael Faraday', 'portrait', {'person': 'faraday'}, 'Michael Faraday (1791–1867)'),
    ('Unnumbered diagram p23: ammonia proton transfer', 'nh3-proton', 'Ammonia accepts a proton from water', 'proton_transfer', {'reaction': 'nh3'}, 'NH₃(aq) + H₂O(l) ⇌ NH₄⁺(aq) + OH⁻(aq): water gives a proton to ammonia.'),
    ('Unnumbered diagram p23: hydrated proton', 'h9o4', 'The hydrated proton H₉O₄⁺', 'proton_transfer', {'reaction': 'h9o4'}, 'In water the hydronium ion is further hydrated, giving species such as H₉O₄⁺.'),
    ('Unnumbered diagram p24: HCl proton transfer', 'hcl-proton', 'HCl gives a proton to water', 'proton_transfer', {'reaction': 'hcl'}, 'HCl(aq) + H₂O(l) ⇌ H₃O⁺(aq) + Cl⁻(aq): HCl acts as an acid by donating a proton to water.'),
    ('Unnumbered portrait p24: Arrhenius', 'portrait-arrhenius', 'Svante Arrhenius', 'portrait', {'person': 'arrhenius'}, 'Svante Arrhenius (1859–1927)'),
    ('Fig. 6.11', 'fig-6-11', 'pH paper with four strips', 'ph_paper', {}, 'pH-paper with four strips that may have different colours at the same pH.'),
]

# book label → the understanding version (Play, sliders, taps) and why it looks as it does, written from the chapter's text
EXPLORE = {
    'Fig. 6.1': ({'T': 298, 'at': 0},
        'Press Play. First the CaCl₂ dries the air, so the manometer reads nothing. Then a dish of water goes in: molecules leave the water at a steady rate (red arrow) and the vapour pressure rises. The more vapour there is, the more molecules hit the water and return (blue arrow), until the two rates are equal. The reading then stays at 3.17 kPa at 298 K, although molecules keep moving both ways. Slide the temperature: warmer water has a higher equilibrium vapour pressure.'),
    'Fig. 6.2': ({'reaction': 'generic', 'at': 0},
        'Press Play. At the start only A and B are present, so the forward reaction is fast and the reverse one cannot happen. As C and D build up the reverse reaction speeds up and the forward one slows, until the two rates are equal. From then on the concentrations stay constant, but both reactions keep going: dynamic equilibrium.'),
    'Fig. 6.3': ({'at': 0},
        'Press Play. Tube 1 (5 mm) carries water from cylinder 1 to cylinder 2, and tube 2 (4 mm) carries it back. Each tube carries more the deeper the water it dips into, so the transfers become equal and the levels stop changing, at different heights, while water keeps moving both ways. The levels stand for concentrations, the transfers for the two rates.'),
    'Fig. 6.4': ({'reaction': 'haber', 'at': 0},
        'Press Play. N₂ and H₂ are used up and NH₃ forms, fast at first and then more slowly, until the forward and reverse rates are equal. The concentrations then stay constant, with all three gases present. Mixing this equilibrium with one made from D₂ gives NH₂D, NHD₂ and HD, which shows that both reactions are still going on.'),
    'Fig. 6.5': ({'reaction': 'hi', 'at': 0},
        "Press Play: starting from H₂ and I₂ (1.52 × 10⁻² M each) the mixture ends at 0.345, 0.345 and 2.35 × 10⁻² M, the book's Table 6.2. Tap 'from HI' and play again: 3.04 × 10⁻² M of HI breaks down to the same mixture. Either way Qc rises or falls to Kc = 46.4 at 731 K."),
    'Fig. 6.6': ({'log_k': 2},
        "Slide log Kc. For A ⇌ B the fraction of B at equilibrium is K/(1 + K). Below 10⁻³ hardly any product forms; above 10³ the reaction is almost complete; in between both sides are present in amounts you can measure. Tap the book's examples: NO from N₂ and O₂ (4.8 × 10⁻³¹) is off the left end."),
    'Fig. 6.7': ({'view': 'direction', 'case': 'less', 'at': 0},
        "The book's problem: [H₂] 0.10, [I₂] 0.20, [HI] 0.40 M gives Qc = 8.0, below Kc = 57.0, so the reaction goes forward. Press Play: H₂ and I₂ are used up and HI forms until Qc reaches 57.0. Tap 'Qc > Kc': with too much HI the reaction runs backwards to the same Kc."),
    'Fig. 6.8': ({'reaction': 'hi_add', 'at': 0},
        'Press Play. The mixture starts at equilibrium. At t₁ hydrogen is added: [H₂] jumps and Qc drops below Kc, so the forward reaction runs faster than the reverse. H₂ and I₂ are used up and HI rises until the rates are equal again at t₂. The new [H₂] is lower than just after the addition but higher than before (Le Chatelier); Kc is still 46.4.'),
    'Fig. 6.9': ({'T': 298},
        'Slide the temperature or tap a bath. 2NO₂ → N₂O₄ gives out heat (ΔH = −57.2 kJ mol⁻¹), so Kp is large in the cold (74 bar⁻¹ at 270 K: mostly colourless N₂O₄) and small in the heat (0.11 bar⁻¹ at 363 K: mostly brown NO₂). Unlike adding a substance, changing the temperature changes K itself.'),
    'Fig. 6.10': ({'at': 0},
        "Press Play. Ions on the corners of the crystal are held least, so water molecules pull them off first. Each ion ends up wrapped in water: the δ− oxygen faces Na⁺ and a δ+ hydrogen faces Cl⁻. Water's dielectric constant of about 80 weakens the attraction between the ions about 80 times, so they move freely in solution. Tap an ion."),
    'Unnumbered diagram p23: ammonia proton transfer': ({'reaction': 'nh3', 'at': 0},
        'Press Play. Water gives a proton (H⁺) to ammonia, so here water is the acid and NH₃ the base. The products are a new acid and base: NH₄⁺ (the conjugate acid of NH₃) and OH⁻ (the conjugate base of water). The OH⁻ makes the solution basic.'),
    'Unnumbered diagram p24: HCl proton transfer': ({'reaction': 'hcl', 'at': 0},
        'Press Play. HCl gives its proton to a water molecule: HCl is the acid, water the base. H₃O⁺ is the conjugate acid of water and Cl⁻ the conjugate base of HCl; each conjugate pair differs by one H⁺. Compare the NH₃ example, where water is the acid instead.'),
    'Fig. 6.11': ({'pH': 7},
        "Slide the pH or tap a substance from the book's table. Each of the four strips changes colour over a different pH range, so together they give one pattern for each pH. Matching all four pads to a column reads the pH to about 0.5. [H⁺] = 10^−pH: lemon juice (pH 2.2) has 6.3 × 10⁻³ mol L⁻¹."),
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
        fig = {"id": f"chem11-06-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
               "section": s.get("section_number"), "topic_id": s.get("topic_id"), "subtopic_id": None, "page": s.get("page"),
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
    bank.setdefault("book", "NCERT Chemistry, Class 11 (Part I)")
    bank.setdefault("chapter", "Equilibrium")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
