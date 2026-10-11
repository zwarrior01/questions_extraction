"""One-figure review bank for the Chapter 18 labelled-art pilot.

This intentionally contains only Figure 18.1.  It is a demo bank, not a claim
that the chapter's textbook figures are complete.

    python experiments/notes_gen/banks/bio11_ch18_textbook.py
"""
import json
import os


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "35c46e1e-5663-4f0c-a56d-1c8ab1a141f3"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


FIGURES = [
    {
        "id": "bio11-18-fig-18-1",
        "book_ref": "Figure 18.1",
        "origin": "textbook",
        "title": "Structure of a neuron",
        "caption": "Structure of a neuron",
        "section": "18.3",
        "topic_id": None,
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "neuron_structure"},
    }
]


def main():
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {
        "schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []
    }
    bank.setdefault("book", "NCERT Biology, Class 11")
    bank.setdefault("unit", "Human Physiology")
    ids = {figure["id"] for figure in FIGURES}
    bank["figures"] = FIGURES + [figure for figure in bank.get("figures") or [] if figure.get("id") not in ids]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with open(PATH, "w", encoding="utf-8") as handle:
        json.dump(bank, handle, ensure_ascii=False, indent=2)
    print(f"{len(FIGURES)} demo figure written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
