"""Textbook figures of NCERT Biology Class 11, Chapter 16 (Excretory Products and their Elimination), for the figure bank.

One entry per figure the book prints, drawn on its own anatomy base (frontend/notes/figures-bio-physiology.js).
Where openly licensed art fits, the base carries it (credited in the figure); the other bases are schematic drawings made
for this book. Every label of the book's figure is a part that lights on hover.

    python experiments/notes_gen/banks/bio11_ch16_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "933b6873-3410-43fc-ba55-9c38ec918fd9"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")

FIGURES = [
    {
        "id": "bio11-16-fig-16-1",
        "book_ref": "Figure 16.1",
        "origin": "textbook",
        "title": "Human urinary system",
        "caption": "Human urinary system: the kidneys, ureters, urinary bladder and urethra, with the adrenal glands, the dorsal aorta and the inferior vena cava. The left kidney is cut open to show cortex, medulla and pelvis. Hover a label to see the part.",
        "section": "16.1",
        "topic_id": "0583faf1-9cbb-4921-89b9-2a025fe6c147",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "urinary_system"},
    },
    {
        "id": "bio11-16-fig-16-2",
        "book_ref": "Figure 16.2",
        "origin": "textbook",
        "title": "Longitudinal section (diagrammatic) of the kidney",
        "caption": "Longitudinal section of the kidney: the outer cortex, the inner medulla in the form of medullary pyramids, the renal columns of cortex between the pyramids, the calyces and the renal pelvis leading to the ureter.",
        "section": "16.1",
        "topic_id": "0583faf1-9cbb-4921-89b9-2a025fe6c147",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "kidney_section"},
    },
    {
        "id": "bio11-16-fig-16-3",
        "book_ref": "Figure 16.3",
        "origin": "textbook",
        "title": "A nephron with its blood vessels and collecting duct",
        "caption": "A nephron: the glomerulus and Bowman’s capsule in the cortex, the proximal convoluted tubule, the loop of Henle (descending and ascending limbs), the distal convoluted tubule and the collecting duct, with the afferent and efferent arterioles and the vasa recta.",
        "section": "16.1",
        "topic_id": "0583faf1-9cbb-4921-89b9-2a025fe6c147",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "nephron"},
    },
    {
        "id": "bio11-16-fig-16-4",
        "book_ref": "Figure 16.4",
        "origin": "textbook",
        "title": "Malpighian body (renal corpuscle)",
        "caption": "Malpighian body: the glomerulus, supplied by the afferent arteriole and drained by the efferent arteriole, inside Bowman’s capsule, which continues as the proximal convoluted tubule.",
        "section": "16.1",
        "topic_id": "0583faf1-9cbb-4921-89b9-2a025fe6c147",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "malpighian_body"},
    },
    {
        "id": "bio11-16-fig-16-5",
        "book_ref": "Figure 16.5",
        "origin": "textbook",
        "title": "Reabsorption and secretion of major substances at different parts of the nephron",
        "caption": "Reabsorption and secretion along the nephron. Arrows show the direction of movement of materials: nutrients, NaCl, HCO₃⁻ and water are reabsorbed in the proximal tubule; H⁺, NH₃ and K⁺ are secreted; the descending limb is permeable to water, the ascending limb to NaCl; the collecting duct reabsorbs water and passes urea.",
        "section": "16.2",
        "topic_id": "3d7b52d2-db80-4cf9-9e83-c7998a3d7648",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "nephron_transport"},
    },
    {
        "id": "bio11-16-fig-16-6",
        "book_ref": "Figure 16.6",
        "origin": "textbook",
        "title": "Nephron and vasa recta showing the counter current mechanism",
        "caption": "Counter current mechanism: the osmolarity of the interstitium rises from 300 mOsmol L⁻¹ in the cortex to about 1200 in the inner medulla. The loop of Henle (nephron) and the vasa recta run in opposite directions and exchange NaCl, water and urea, which keeps the gradient.",
        "section": "16.4",
        "topic_id": "b44560a8-25ea-4255-a16b-0cafb0536dd3",
        "subtopic_id": None,
        "tool": "anatomy",
        "params": {"base": "countercurrent"},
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
