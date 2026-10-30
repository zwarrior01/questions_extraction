"""Textbook figures of NCERT Chemistry Class 12, Chapter 8 (Aldehydes, Ketones and Carboxylic Acids).

All 2 figures of the chapter (the whole-page "Source plate" scans in textbook_figures are left out). Tools: carbonyl (orbitals and addition views).
Graphs use the shared graph tool wherever they can, so no figure-specific code is needed for them. Pages, sections and
topics come from backend/data/textbook_figures/<chapter>.json. Writes frontend/notes/data/figures/<chapter>.json,
keeping figures collected from notes; then run figure_bank.py <chapter>.

    python experiments/notes_gen/banks/chem12_ch8_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "226a38d1-21e8-41b8-bf1a-ff73be06e358"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ('Figure 8.1', 'fig-8-1', 'Orbitals of the carbonyl group', 'carbonyl', {'view': 'orbitals'}, 'Orbital diagram for the formation of carbonyl group.'),
    ('Figure 8.2', 'fig-8-2', 'Nucleophilic addition to a carbonyl', 'carbonyl', {'view': 'addition'}, 'Nucleophilic attack on carbonyl carbon.'),
]

# book label → the understanding version and why it looks as it does, written from the chapter's text
EXPLORE = {
    'Figure 8.1': ({'view': 'orbitals', 'at': 0},
        'Press Play. The carbonyl carbon is sp²: its three σ bonds lie in one plane at 120°. The p orbitals left on carbon and oxygen overlap side by side to make the π bond above and below that plane. Oxygen pulls the electrons, so the bond is polar, C^δ+ = O^δ−.'),
    'Figure 8.2': ({'view': 'addition', 'at': 0},
        'Press Play. A nucleophile attacks the δ+ carbon from above the plane; the π electrons move onto oxygen, giving a tetrahedral alkoxide (carbon now sp³). In the fast second step the O⁻ picks up H⁺, giving the addition product.'),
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
        fig = {"id": f"chem12-08-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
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
    bank.setdefault("chapter", "Aldehydes, Ketones and Carboxylic Acids")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
