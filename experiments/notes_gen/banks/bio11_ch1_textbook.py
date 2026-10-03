"""Figures of NCERT Biology Class 11, Chapter 1 (The Living World) for the figure bank.

The book draws one figure (Fig 1.1, the taxonomic categories in ascending order) and one table (Table 1.1, four
organisms placed in their categories); the unit opener's photo of Ernst Mayr is not a teaching figure. The chapter's
ideas need more pictures than that, so the bank also holds figures beyond the book (origin "extra"), each built
only from the book's own examples:
  * the hierarchy with a lion and a mango placed at every rank (Exercise 10 asks for exactly this), and wedges for
    "lower the taxon, more characters shared" (Fig 1.1's text);
  * taxa nested inside taxa: lion, tiger, leopard in Panthera … up to Kingdom Animalia (1.2.1–1.2.7), and the plant
    family Solanaceae in the order Polymoniales;
  * a binomial name taken apart (Mangifera indica Linn.): genus, specific epithet, author, the printed and
    handwritten forms, wrong forms (Exercise 5), and many local names converging on one scientific name.

    python experiments/notes_gen/banks/bio11_ch1_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "79ac8229-f70a-4ff7-bc37-c6587bea0cb0"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


def fig(num, section, title, caption, tool, params, **extra):
    ref = num if num.startswith("Table") else f"Figure {num}"
    slug = num.lower().replace("table ", "table-").replace(".", "-")
    fid = f"bio11-01-{slug}" if slug.startswith("table") else f"bio11-01-fig-{slug}"
    return {"id": fid, "book_ref": ref, "origin": "textbook", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


def extra(slug, section, title, caption, tool, params, **more):
    return {"id": f"bio11-01-extra-{slug}", "book_ref": None, "origin": "extra", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **more}


def leaf(name, sub=None):
    return {"name": name, **({"sub": sub} if sub else {})}


def taxon(rank, name, *children):
    return {"rank": rank, "name": name, "children": list(children)}


ANIMALS = taxon("Kingdom", "Animalia",
                taxon("Phylum", "Chordata",
                      taxon("Class", "Mammalia",
                            taxon("Order", "Carnivora",
                                  taxon("Family", "Felidae",
                                        taxon("Genus", "*Panthera*", leaf("Lion", "*P. leo*"), leaf("Tiger", "*P. tigris*"), leaf("Leopard", "*P. pardus*")),
                                        taxon("Genus", "*Felis*", leaf("Cat"))),
                                  taxon("Family", "Canidae", leaf("Dog"))),
                            taxon("Order", "Primata", leaf("Monkey"), leaf("Gorilla"), leaf("Gibbon"))),
                      leaf("Fishes", "class"), leaf("Amphibians", "class"), leaf("Reptiles", "class"), leaf("Birds", "class")),
                taxon("Phylum", "Arthropoda", leaf("Insects", "class Insecta, e.g. housefly")))

PLANTS = taxon("Order", "Polymoniales",
               taxon("Family", "Solanaceae",
                     taxon("Genus", "*Solanum*", leaf("Potato", "*S. tuberosum*"), leaf("Brinjal", "*S. melongena*"), leaf("*S. nigrum*")),
                     leaf("*Petunia*", "genus"), leaf("*Datura*", "genus")),
               leaf("Convolvulaceae", "family"))

FIGURES = [
    fig("1.1", "1.2", "Taxonomic categories in ascending order",
        "Taxonomic categories showing hierarchical arrangement in ascending order, from species (the lowest) to kingdom. "
        "Press Play to climb it: going up, the members of a taxon share fewer and fewer characters.",
        "taxonomic_hierarchy", {}),
    fig("Table 1.1", "1.2", "Organisms with their taxonomic categories",
        "Housefly, man, mango and wheat placed in each category. Read a row left to right to climb the hierarchy; "
        "mango and wheat part ways only at class (Dicotyledonae and Monocotyledonae), man and housefly already at phylum.",
        "table", {"columns": ["Common\nName", "Biological\nName", "Genus", "Family", "Order", "Class", "Phylum/\nDivision"],
                  "rows": [["Man", "*Homo sapiens*", "*Homo*", "Hominidae", "Primata", "Mammalia", "Chordata"],
                           ["Housefly", "*Musca*\n*domestica*", "*Musca*", "Muscidae", "Diptera", "Insecta", "Arthropoda"],
                           ["Mango", "*Mangifera*\n*indica*", "*Mangifera*", "Anacardiaceae", "Sapindales", "Dicotyledonae", "Angiospermae"],
                           ["Wheat", "*Triticum*\n*aestivum*", "*Triticum*", "Poaceae", "Poales", "Monocotyledonae", "Angiospermae"]],
                  "first_column_bold": True}),

    # ---- beyond the book, from the book's own examples
    extra("hierarchy-lion-mango", "1.2", "The hierarchy with an animal and a plant at every rank (Exercise 10)",
          "A lion and a mango, placed rank by rank. Lower the taxon, the more characters its members share (green); "
          "higher the taxon, the more organisms it holds (amber) and the harder it is to relate it to other taxa at its level. "
          "Press Play to climb from species to kingdom.",
          "taxonomic_hierarchy", {"examples": [{"name": "Lion", "taxa": ["*Panthera leo*", "*Panthera*", "Felidae", "Carnivora", "Mammalia", "Chordata", "Animalia"]},
                                               {"name": "Mango", "taxa": ["*Mangifera indica*", "*Mangifera*", "Anacardiaceae", "Sapindales", "Dicotyledonae", "Angiospermae", "Plantae"]}],
                                  "trend": True}),
    extra("nesting-animals", "1.2", "Taxa inside taxa: from lion to Kingdom Animalia",
          "Each box is a taxon holding the taxa below it. Lion, tiger and leopard share the genus *Panthera*; with *Felis* (cats) it "
          "makes the family Felidae; Felidae and Canidae (dogs) make the order Carnivora; Carnivora and Primata (monkey, gorilla, gibbon) "
          "sit in the class Mammalia; mammals with fishes, amphibians, reptiles and birds form the phylum Chordata (notochord, dorsal hollow "
          "neural system). Press Play to watch the boxes close around their members, genus first and kingdom last.",
          "taxa_nesting", {"tree": ANIMALS}),
    extra("nesting-plants", "1.2", "Taxa inside taxa: potato and brinjal up to the order Polymoniales",
          "Potato, brinjal and *S. nigrum* are species of one genus, *Solanum*. *Solanum*, *Petunia* and *Datura* are placed in the family "
          "Solanaceae; Solanaceae and Convolvulaceae are put in the order Polymoniales, mainly on floral characters.",
          "taxa_nesting", {"tree": PLANTS}),
    extra("binomial-mango", "1.1", "A scientific name taken apart: Mangifera indica Linn.",
          "Many local names, one scientific name used all over the world. The first word is the genus (capital first letter), the second the "
          "specific epithet (small first letter); printed in italics, and when handwritten each word is underlined separately. The author's name "
          "comes last, abbreviated: Linn. means Linnaeus first described this species. Below, three wrong ways of writing it.",
          "binomial_name", {"genus": "Mangifera", "epithet": "indica", "author": "Linn.", "author_note": "first described by Linnaeus",
                            "common": "Mango",
                            "local_names": [{"name": "Aam", "lang": "Hindi, Bengali"}, {"name": "Amba", "lang": "Marathi"},
                                            {"name": "Maanga", "lang": "Malayalam"}, {"name": "Maambazham", "lang": "Tamil"}],
                            "handwritten": True,
                            "wrong": [{"text": "*Mangifera Indica*", "why": "the specific epithet must start with a small letter (Exercise 5)"},
                                      {"text": "*mangifera indica*", "why": "the genus must start with a capital letter"},
                                      {"text": "Mangifera indica", "why": "in print a biological name is in italics"}]}),
]


def main():
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Biology, Class 11")
    bank.setdefault("unit", "Diversity in the Living World")
    bank["figures"] = FIGURES + [f for f in bank.get("figures") or [] if f.get("origin") not in ("textbook", "extra")]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(FIGURES)} figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
