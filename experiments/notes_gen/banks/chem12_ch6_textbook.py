"""Textbook figures of NCERT Chemistry Class 12, Chapter 6 (Haloalkanes and Haloarenes).

All 7 figures of the chapter (the whole-page "Source plate" scans in textbook_figures are left out). Tools: graph (bars), haloalkane, chirality.
Graphs use the shared graph tool wherever they can, so no figure-specific code is needed for them. Pages, sections and
topics come from backend/data/textbook_figures/<chapter>.json. Writes frontend/notes/data/figures/<chapter>.json,
keeping figures collected from notes; then run figure_bank.py <chapter>.

    python experiments/notes_gen/banks/chem12_ch6_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "341dff38-a4d1-40d3-a1cd-d9ef33ec8fa0"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ('Figure 6.1', 'fig-6-1', 'Boiling points of alkyl halides', 'graph', {'x': {'label': 'alkyl halide', 'min': 0, 'max': 3, 'ticks': None}, 'y': {'label': 'B.P. (K)', 'min': 0, 'max': 480, 'ticks': 100}, 'items': [{'id': 'bars', 'type': 'bars', 'groups': [{'label': 'CH₃X', 'values': [249, 276, 316]}, {'label': 'CH₃CH₂X', 'values': [285, 311, 345]}, {'label': 'CH₃CH₂CH₂X', 'values': [320, 344, 376]}], 'series': [{'label': 'chlorides', 'color': 'red'}, {'label': 'bromides', 'color': '#1D4ED8'}, {'label': 'iodides', 'color': '#FACC15'}]}, {'id': 'rt', 'type': 'line', 'from': [0, 298], 'to': [3, 298], 'color': 'green', 'dashed': True, 'label': 'room temperature'}]}, 'Comparison of boiling points of some alkyl halides.'),
    ('Figure 6.2', 'fig-6-2', 'SN2: the incoming and outgoing groups', 'haloalkane', {'view': 'sn2'}, 'Red ball represents the incoming hydroxide ion and green ball represents the outgoing halide ion.'),
    ('Figure 6.3', 'fig-6-3', 'Steric effects in SN2', 'haloalkane', {'view': 'steric'}, 'Steric effects in SN2 reaction. The relative rate of SN2 reaction is given in parenthesis.'),
    ('Figure 6.4', 'fig-6-4', 'Chiral and achiral objects', 'chirality', {'view': 'objects'}, 'Some common examples of chiral and achiral objects.'),
    ('Figure 6.5', 'fig-6-5', 'Propan-2-ol and its mirror image', 'chirality', {'view': 'propan2ol'}, 'B is mirror image of A; B is rotated by 180° and C is obtained; C is superimposable on A.'),
    ('Figure 6.6', 'fig-6-6', 'Butan-2-ol and its mirror image', 'chirality', {'view': 'butan2ol'}, 'E is mirror image of D; E is rotated by 180° to get F and F is non superimposable on its mirror image D.'),
    ('Figure 6.7', 'fig-6-7', 'A chiral molecule and its mirror image', 'chirality', {'view': 'model'}, 'A chiral molecule and its mirror image.'),
]

# book label → the understanding version and why it looks as it does, written from the chapter's text
EXPLORE = {
    'Figure 6.1': ({'x': {'label': 'alkyl halide', 'min': 0, 'max': 3, 'ticks': None}, 'y': {'label': 'B.P. (K)', 'min': 0, 'max': 480, 'ticks': 100}, 'items': [{'id': 'bars', 'type': 'bars', 'groups': [{'label': 'CH₃X', 'values': [249, 276, 316]}, {'label': 'CH₃CH₂X', 'values': [285, 311, 345]}, {'label': 'CH₃CH₂CH₂X', 'values': [320, 344, 376]}], 'series': [{'label': 'chlorides', 'color': 'red'}, {'label': 'bromides', 'color': '#1D4ED8'}, {'label': 'iodides', 'color': '#FACC15'}]}, {'id': 'rt', 'type': 'line', 'from': [0, 'room'], 'to': [3, 'room'], 'color': 'green', 'dashed': True, 'label': 'this temperature'}], 'vars': {'room': 298}, 'sliders': [{'var': 'room', 'label': 'temperature', 'min': 200, 'max': 400, 'step': 1, 'unit': 'K'}]},
        'For the same alkyl group the boiling point rises Cl < Br < I: bigger halogens mean heavier, more polarisable molecules with stronger van der Waals forces; a longer chain raises it too. Slide the temperature: the bars below the line are gases at that temperature (CH₃Cl, CH₃Br and C₂H₅Cl at room temperature).'),
    'Figure 6.2': ({'view': 'sn2', 'at': 0},
        'Press Play. The hydroxide ion approaches the carbon from the side opposite the halogen. In one step the C–OH bond forms while the C–X bond breaks; halfway, the three H lie in a plane. Then they flip over like an umbrella in a strong wind: the configuration is inverted.'),
    'Figure 6.3': ({'view': 'steric', 'substrate': 0},
        'Tap each halide. The nucleophile must reach the back of the carbon; every methyl group in place of H crowds that side. So SN2 rates fall from methyl (30) to primary (1), secondary (0.02) and tertiary (practically 0).'),
    'Figure 6.4': ({'view': 'objects', 'at': 0},
        'Press Play: each mirror image slides onto the original. Your left and right hands are mirror images, but you cannot lay one exactly on the other: they are chiral, and so are feet. A glass or a ball looks the same as its mirror image: achiral. Molecules can be either, which is the subject of the next three figures.'),
    'Figure 6.5': ({'view': 'propan2ol', 'at': 0},
        'Press Play: the mirror image B of propan-2-ol turns 180° and becomes C, which lies exactly on A. The central carbon has two identical CH₃ groups, so the molecule is achiral. Use the slider to turn it yourself.'),
    'Figure 6.6': ({'view': 'butan2ol', 'at': 0},
        'Press Play: turn the mirror image E of butan-2-ol by 180°; the result F still does not match D. The carbon carries four different groups (CH₃, C₂H₅, OH, H): the molecule is chiral, and D and E are a pair of enantiomers.'),
    'Figure 6.7': ({'view': 'model', 'turn': 180},
        'A carbon with four different groups (four colours) and its mirror image. Slide the turn: no rotation makes the mirror image match the original, which is what chiral means.'),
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
        fig = {"id": f"chem12-06-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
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
    bank.setdefault("book", "NCERT Chemistry, Class 12 (Part II)")
    bank.setdefault("chapter", "Haloalkanes and Haloarenes")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
