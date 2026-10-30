"""Textbook figures of NCERT Chemistry Class 12, Chapter 7 (Alcohols, Phenols and Ethers).

All 1 figures of the chapter (the whole-page "Source plate" scans in textbook_figures are left out). Tools: carbonyl (bond parameters view).
Graphs use the shared graph tool wherever they can, so no figure-specific code is needed for them. Pages, sections and
topics come from backend/data/textbook_figures/<chapter>.json. Writes frontend/notes/data/figures/<chapter>.json,
keeping figures collected from notes; then run figure_bank.py <chapter>.

    python experiments/notes_gen/banks/chem12_ch7_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "8e868925-d418-4410-94b1-a7eae8791a5d"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")
SOURCE = os.path.join(ROOT, "backend", "data", "textbook_figures", f"{CHAPTER}.json")


# book label → (bank id suffix, short title, tool, params, the book's caption)
FIGS = [
    ('Figure 7.1', 'fig-7-1', 'Methanol, phenol and methoxymethane', 'carbonyl', {'view': 'bond_params'}, 'Structures of methanol, phenol and methoxymethane.'),
]

# book label → the understanding version and why it looks as it does, written from the chapter's text
EXPLORE = {
    'Figure 7.1': ({'view': 'bond_params', 'selected': 'phenol'},
        "Tap each molecule. Methanol's C–O–H angle (108.9°) is a little under tetrahedral because oxygen's lone pairs push the bonds together. Phenol's C–O bond (136 pm) is shorter than methanol's (142 pm): the oxygen lone pair is partly shared with the ring and the carbon is sp². In methoxymethane the two bulky CH₃ groups open the C–O–C angle to 111.7°."),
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
        fig = {"id": f"chem12-07-{suffix}", "book_ref": label, "origin": "textbook", "title": title, "caption": caption,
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
    bank.setdefault("chapter", "Alcohols, Phenols and Ethers")
    bank["figures"] = figures + [f for f in bank.get("figures") or [] if f.get("origin") != "textbook"]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(figures)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
