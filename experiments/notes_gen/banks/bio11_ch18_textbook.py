"""Textbook figures of NCERT Biology Class 11, Chapter 18 (Neural Control and Coordination), for the figure bank.

One entry per figure the book prints, drawn on its own anatomy base (frontend/notes/figures-bio-physiology.js).
Where openly licensed art fits, the base carries it (credited in the figure); the other bases are schematic drawings made
for this book. Every label of the book's figure is a part that lights on hover.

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
        "caption": "Structure of a neuron: dendrites and the cell body (with Nissl’s granules and the nucleus) receive; the axon, wrapped in myelin sheath made by Schwann cells and interrupted at nodes of Ranvier, ends in axon terminals with synaptic knobs.",
        "section": "18.3",
        "topic_id": "31b108a4-b584-422d-ada4-7add2d1ad1f9",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "neuron_structure"},
    },
    {
        "id": "bio11-18-fig-18-2",
        "book_ref": "Figure 18.2",
        "origin": "textbook",
        "title": "Impulse conduction through an axon (at points A and B)",
        "caption": "Conduction of an impulse along an axon. At rest the outer surface of the membrane is positive and the inner surface negative. At point A a stimulus makes Na⁺ rush in, so the polarity there is reversed; the neighbouring segment B is then depolarised in turn, and the impulse travels on.",
        "section": "18.3",
        "topic_id": "31b108a4-b584-422d-ada4-7add2d1ad1f9",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "impulse_conduction"},
    },
    {
        "id": "bio11-18-fig-18-3",
        "book_ref": "Figure 18.3",
        "origin": "textbook",
        "title": "Axon terminal and synapse",
        "caption": "Axon terminal and synapse: the impulse reaches the axon terminal, synaptic vesicles release neurotransmitters into the synaptic cleft, and the neurotransmitters bind receptors on the post-synaptic membrane.",
        "section": "18.3",
        "topic_id": "31b108a4-b584-422d-ada4-7add2d1ad1f9",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "synapse"},
    },
    {
        "id": "bio11-18-fig-18-4",
        "book_ref": "Figure 18.4",
        "origin": "textbook",
        "title": "Sagittal section of the human brain",
        "caption": "Sagittal section of the human brain: the forebrain (cerebrum, thalamus, hypothalamus), the midbrain with the cerebral aqueduct, and the hindbrain (pons, cerebellum and medulla) continuing as the spinal cord.",
        "section": "18.4",
        "topic_id": "301637df-f654-4be0-885c-7ec578e69e6c",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "brain_sagittal"},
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
