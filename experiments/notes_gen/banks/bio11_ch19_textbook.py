"""Textbook figures of NCERT Biology Class 11, Chapter 19 (Chemical Coordination and Integration), for the figure bank.

One entry per figure the book prints, drawn on its own anatomy base (frontend/notes/figures-bio-physiology.js).
Where openly licensed art fits, the base carries it (credited in the figure); the other bases are schematic drawings made
for this book. Every label of the book's figure is a part that lights on hover.

    python experiments/notes_gen/banks/bio11_ch19_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "3fcddb8f-0ee2-4a37-a9ce-cf727460f330"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")

FIGURES = [
    {
        "id": "bio11-19-fig-19-1",
        "book_ref": "Figure 19.1",
        "origin": "textbook",
        "title": "Location of endocrine glands",
        "caption": "Location of the endocrine glands: hypothalamus, pituitary and pineal in the head; thyroid and parathyroid in the neck; thymus in the chest; pancreas and adrenals in the abdomen; ovary in the female and testis in the male.",
        "section": "19.2",
        "topic_id": "94ea562c-6359-4029-8f30-d1dffc516866",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "endocrine_glands"},
    },
    {
        "id": "bio11-19-fig-19-2",
        "book_ref": "Figure 19.2",
        "origin": "textbook",
        "title": "Pituitary and its relationship with the hypothalamus",
        "caption": "Pituitary and hypothalamus: hypothalamic neurons release hormones into the portal circulation, which carries them to the anterior pituitary; neurons whose axons run into the posterior pituitary release oxytocin and vasopressin there.",
        "section": "19.2",
        "topic_id": "94ea562c-6359-4029-8f30-d1dffc516866",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "pituitary_hypothalamus"},
    },
    {
        "id": "bio11-19-fig-19-3",
        "book_ref": "Figure 19.3",
        "origin": "textbook",
        "title": "Position of the thyroid and parathyroid glands",
        "caption": "Position of the thyroid and parathyroid: (a) ventral view, the thyroid gland on the trachea below the larynx with the vocal cord; (b) dorsal view, the four parathyroid glands on the back of the thyroid lobes.",
        "section": "19.2",
        "topic_id": "94ea562c-6359-4029-8f30-d1dffc516866",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "thyroid_view"},
    },
    {
        "id": "bio11-19-fig-19-4",
        "book_ref": "Figure 19.4",
        "origin": "textbook",
        "title": "Adrenal gland above the kidney and its section",
        "caption": "(a) The adrenal gland lies above the kidney; (b) in section it has an outer cortex and an inner medulla.",
        "section": "19.2",
        "topic_id": "94ea562c-6359-4029-8f30-d1dffc516866",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "adrenal_view"},
    },
    {
        "id": "bio11-19-fig-19-5",
        "book_ref": "Figure 19.5",
        "origin": "textbook",
        "title": "Mechanism of hormone action",
        "caption": "(a) A protein hormone (e.g., FSH) binds a receptor at the cell membrane, which generates a second messenger (cyclic AMP or Ca⁺⁺) and so biochemical and physiological responses. (b) A steroid hormone (e.g., estrogen) enters the cell, binds a receptor, and the hormone-receptor complex acts on the genome in the nucleus, giving mRNA and proteins and so physiological responses.",
        "section": "19.4",
        "topic_id": "8ff15dbc-7ef7-4192-9362-067578c5ac9f",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "hormone_action"},
    },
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
    print(f"{len(FIGURES)} textbook figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
