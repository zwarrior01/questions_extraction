"""Figures of NCERT Biology Class 11, Chapter 8 (Cell: The Unit of Life) for the figure bank.

The book draws thirteen figures (8.1 cell shapes, 8.2 eukaryotic cell vs bacteria, PPLO and viruses, 8.3 plant and
animal cell, 8.4 fluid mosaic membrane, 8.5 ER, 8.6 Golgi, 8.7 mitochondrion, 8.8 chloroplast, 8.9 ribosome,
8.10 cilium/flagellum section, 8.11 nucleus, 8.12 chromosome with kinetochore, 8.13 types of chromosomes). All are
drawn with the shared cell components (figures-bio-cell.js), so an organelle looks the same in the whole cell and in
its close-up. Fig 8.10 (a) and 8.11 are electron micrographs in the book; 8.10 is drawn as its diagram (b), 8.11 as
a labelled diagram. Figures beyond the book (origin "extra") draw what the text explains in words.

    python experiments/notes_gen/banks/bio11_ch8_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "2c4b4cb8-0317-4bed-81ab-4623701b549e"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


def fig(num, section, title, caption, tool, params, **extra):
    ref = num if num.startswith("Table") else f"Figure {num}"
    slug = num.lower().replace("table ", "table-").replace(".", "-").replace(" ", "")
    fid = f"bio11-08-{slug}" if slug.startswith("table") else f"bio11-08-fig-{slug}"
    return {"id": fid, "book_ref": ref, "origin": "textbook", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


def extra(slug, section, title, caption, tool, params, **more):
    return {"id": f"bio11-08-extra-{slug}", "book_ref": None, "origin": "extra", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **more}


FIGURES = [
    fig("8.1", "8.3", "Different shapes of cells",
        "Shape follows function: red blood cells are round and biconcave, white blood cells amoeboid, columnar epithelial cells long and "
        "narrow, nerve cells branched and long, a tracheid elongated, mesophyll cells round and oval.",
        "anatomy", {"base": "cell_shapes"}),
    fig("8.2", "8.4", "A typical eukaryotic cell compared with other organisms",
        "Sizes compared: a typical eukaryotic cell is 10–20 µm across, typical bacteria 1–2 µm, PPLO (the smallest cells) about 0.1 µm, "
        "and viruses 0.02–0.2 µm.", "anatomy", {"base": "cell_size_comparison"}),
    fig("8.3 a", "8.5", "Plant cell",
        "A plant cell: cell wall (with the middle lamella between neighbouring cells and plasmodesmata through it), plasma membrane, a large "
        "central vacuole, chloroplasts, and the organelles it shares with animal cells.", "anatomy", {"base": "plant_cell"}),
    fig("8.3 b", "8.5", "Animal cell",
        "An animal cell: no cell wall, no chloroplasts and no large central vacuole; it has centrioles. Microvilli on the free surface increase "
        "its area.", "anatomy", {"base": "animal_cell"}),
    fig("8.4", "8.5.1", "Fluid mosaic model of plasma membrane",
        "A phospholipid bilayer (polar heads outwards, hydrophobic tails inwards) with cholesterol; integral proteins are partly or totally "
        "buried in it, peripheral proteins lie on its surface; sugar chains sit on the outer face. The quasi-fluid lipid lets proteins move "
        "sideways within the bilayer.", "anatomy", {"base": "plasma_membrane"}),
    fig("8.5", "8.5.3.1", "Endoplasmic reticulum",
        "Rough ER: flattened sacs bearing ribosomes, continuous with the outer nuclear membrane. Smooth ER: tubules without ribosomes, the "
        "site of lipid synthesis.", "anatomy", {"base": "endoplasmic_reticulum"}),
    fig("8.6", "8.5.3.2", "Golgi apparatus",
        "Flat, disc-shaped sacs (cisternae, 0.5–1.0 µm across) stacked parallel, with a convex cis (forming) face towards the nucleus and a "
        "concave trans (maturing) face from which vesicles leave.", "anatomy", {"base": "golgi_apparatus"}),
    fig("8.7", "8.5.4", "Structure of mitochondrion (longitudinal section)",
        "Two membranes: the outer membrane bounds the organelle; the inner membrane folds into cristae towards the matrix, increasing the "
        "surface area. Between them lies the inter-membrane space (outer compartment); the matrix fills the inner compartment.",
        "anatomy", {"base": "mitochondrion"}),
    fig("8.8", "8.5.5", "Sectional view of chloroplast",
        "Double membrane; inside, the stroma holds thylakoids stacked into grana, joined by stroma lamellae.", "anatomy", {"base": "chloroplast"}),
    fig("8.9", "8.5.6", "Ribosome", "Each ribosome has a larger and a smaller subunit (80S: 60S + 40S in eukaryotes; 70S: 50S + 30S in "
        "prokaryotes). Ribosomes have no membrane.", "anatomy", {"base": "ribosome"}),
    fig("8.10", "8.5.8", "Section of cilium / flagellum",
        "The axoneme: nine doublets of peripheral microtubules round a central pair (the 9 + 2 array). The central tubules are joined by a "
        "bridge and enclosed by the central sheath, linked to each doublet by a radial spoke; the doublets are linked to each other.",
        "anatomy", {"base": "axoneme"}),
    fig("8.11", "8.5.10", "Structure of nucleus",
        "The nuclear envelope (two membranes with the perinuclear space between them) is interrupted by nuclear pores; the nucleoplasm holds "
        "the nucleolus and chromatin.", "anatomy", {"base": "nucleus"}),
    fig("8.12", "8.5.10", "Chromosome with kinetochore",
        "Two chromatids held at the centromere (primary constriction); disc-shaped kinetochores sit on its sides.", "anatomy", {"base": "chromosome"}),
    fig("8.13", "8.5.10", "Types of chromosomes based on the position of centromere",
        "Metacentric (centromere in the middle, two equal arms), sub-metacentric (slightly away from the middle: one shorter, one longer arm), "
        "acrocentric (close to one end: one extremely short and one very long arm), telocentric (terminal centromere). Some chromosomes carry a "
        "satellite beyond a secondary constriction.", "anatomy", {"base": "chromosome_types"}),

    # ---- beyond the book: the chapter's text, drawn
    extra("prokaryotic-cell", "8.4", "A prokaryotic (bacterial) cell",
          "The cell envelope has three layers: glycocalyx (slime layer or capsule), cell wall and plasma membrane. The mesosome is an infolding "
          "of the plasma membrane. Genetic material is naked (no nuclear membrane): the genomic DNA, plus small circular plasmids. 70S ribosomes "
          "and inclusion bodies lie free in the cytoplasm. Flagellum: filament, hook and basal body; pili and fimbriae do not help in motility.",
          "anatomy", {"base": "prokaryotic_cell"}),
    extra("centriole", "8.5.9", "Centriole: the cartwheel",
          "Nine evenly spaced peripheral fibrils of tubulin, each a triplet, linked to their neighbours; the central hub is joined to them by "
          "radial spokes. Two centrioles at right angles form the centrosome; they give rise to basal bodies and to the spindle fibres.",
          "anatomy", {"base": "centriole_cartwheel"}),
    extra("plant-vs-animal", "8.5", "Plant cell and animal cell compared",
          "The differences the chapter lists, side by side.", "table",
          {"columns": ["Feature", "Plant cell", "Animal cell"],
           "rows": [["Cell wall", "Present", "Absent"], ["Plastids", "Present", "Absent"], ["Large central vacuole", "Present", "Absent"],
                    ["Centrioles", "Absent in almost all", "Present"]]}),
    extra("ribosome-types", "8.5.6", "70S and 80S ribosomes",
          "S (Svedberg's unit) is the sedimentation coefficient, an indirect measure of density and size.", "table",
          {"columns": ["Ribosome", "Found in", "Large subunit", "Small subunit"],
           "rows": [["80S", "Eukaryotic cytoplasm", "60S", "40S"], ["70S", "Prokaryotes; mitochondria and chloroplasts", "50S", "30S"]]}),
    extra("cell-components", "8.5", "Organelles in the animal cell: a close look",
          "The same animal cell with the endomembrane system (ER, Golgi apparatus, lysosomes) highlighted: its members work together, while "
          "mitochondria, chloroplasts and peroxisomes are not part of it.", "anatomy",
          {"base": "animal_cell", "highlight": ["rough_er", "smooth_er", "golgi", "lysosome"]}),
]


def main():
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Biology, Class 11")
    bank.setdefault("unit", "Cell: Structure and Functions")
    bank["figures"] = FIGURES + [f for f in bank.get("figures") or [] if f.get("origin") not in ("textbook", "extra")]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(FIGURES)} figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
