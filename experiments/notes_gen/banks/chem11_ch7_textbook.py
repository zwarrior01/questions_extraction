"""Textbook figures of NCERT Chemistry Class 11, Chapter 7 (Redox Reactions).

All 5 figures of the book, numbered and unnumbered, each drawn by a figure tool (figures-chem.js: redox_transfer, metal_displacement, oxidation_states, daniell_cell;
portraits from figures.js). Pages, sections and topics come from backend/data/textbook_figures/<chapter>.json (saved
from the textbook_figures table); the book's captions are written here. Writes frontend/notes/data/figures/<chapter>.json,
keeping figures collected from notes; then run figure_bank.py <chapter> to check every figure and refresh the index.

    python experiments/notes_gen/banks/chem11_ch7_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "8ccab7ab-5797-40a8-bd10-8f510c3ee743"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ('Unnumbered diagram p3: electron transfer', 'electron-transfer', 'Sodium gives electrons to Cl₂, O₂ and S', 'redox_transfer', {}, 'Loss and gain of electrons when sodium reacts with chlorine, oxygen and sulphur.'),
    ('Fig. 7.1', 'fig-7-1', 'Zinc in copper nitrate solution', 'metal_displacement', {'pair': 'zn_cu'}, 'Redox reaction between zinc and aqueous solution of copper nitrate occurring in a beaker.'),
    ('Fig. 7.2', 'fig-7-2', 'Copper in silver nitrate solution', 'metal_displacement', {'pair': 'cu_ag'}, 'Redox reaction between copper and aqueous solution of silver nitrate occurring in a beaker.'),
    ('Unnumbered diagram p11: fractional states', 'fractional-states', 'Fractional oxidation numbers are averages', 'oxidation_states', {'all': True}, 'Structures of C₃O₂, Br₃O₈ and S₄O₆²⁻: the starred atoms have different oxidation states from the rest.'),
    ('Fig. 7.3', 'fig-7-3', 'The Daniell cell', 'daniell_cell', {}, 'The set-up for Daniell cell. Electrons produced at the anode due to oxidation of Zn travel through the external circuit to the cathode where these reduce the copper ions. The circuit is completed inside the cell by the migration of ions through the salt bridge. The direction of current is opposite to the direction of electron flow.'),
]

# book label → the understanding version (Play, sliders, taps) and why it looks as it does, written from the chapter's text
EXPLORE = {
    'Unnumbered diagram p3: electron transfer': ({'reaction': 'cl2', 'at': 0},
        'Press Play. Each sodium atom has one outer (3s) electron and gives it away: it is oxidised to Na⁺ (loss of electrons). Chlorine takes one electron per atom (oxygen or sulphur takes two per atom): it is reduced (gain of electrons). Both happen together, so the reaction is a redox reaction. Tap with O₂ or with S.'),
    'Fig. 7.1': ({'pair': 'zn_cu', 'at': 0},
        "Press Play. Zinc atoms give two electrons each to Cu²⁺ ions at the rod's surface (see the close-up): zinc goes into solution as Zn²⁺ and copper deposits on the rod. The blue colour of Cu²⁺ fades. It goes because E°(Cu²⁺/Cu) − E°(Zn²⁺/Zn) = 0.34 − (−0.76) = 1.10 V is positive. Tap 'Cu in Zn²⁺': the reverse does not happen."),
    'Fig. 7.2': ({'pair': 'cu_ag', 'at': 0},
        'Press Play. Copper gives electrons to Ag⁺: silver crystals grow on the rod and the solution turns blue as Cu²⁺ forms. E°cell = 0.80 − 0.34 = 0.46 V, positive, so it goes. Copper can reduce Ag⁺ but not Zn²⁺: the metals line up by E°, Zn < Cu < Ag.'),
    'Unnumbered diagram p11: fractional states': ({'species': 'C3O2', 'chips': True},
        'From the formula, carbon in C₃O₂ is +4/3, but no atom really has a third of a charge. In O=C=C=C=O each end carbon has two bonds to the more electronegative oxygen (+2) and the middle carbon has none (0): the average is 4/3. Tap an atom to see its count; tap Br₃O₈ (+6, +4, +6) and S₄O₆²⁻ (+5, 0, 0, +5).'),
    'Fig. 7.3': ({'explain': True, 'at': 0},
        'Press Play. Zinc gives up electrons more easily than copper, so Zn atoms leave the zinc rod as Zn²⁺ and their electrons travel through the wire to the copper rod, where Cu²⁺ ions take them and deposit as copper (the blue fades). The zinc beaker gains positive ions and the copper beaker loses them, so ions from the salt bridge move in to keep both neutral: Cl⁻ to the zinc side, K⁺ to the copper side. Tap to remove the salt bridge: the charges build up and the current stops.'),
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
        fig = {"id": f"chem11-07-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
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
    bank.setdefault("book", "NCERT Chemistry, Class 11 (Part II)")
    bank.setdefault("chapter", "Redox Reactions")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
