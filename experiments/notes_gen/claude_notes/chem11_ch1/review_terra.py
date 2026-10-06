"""
Claude's review edits to the GPT-5.6 Terra notes for Chemistry 11 Ch 1 (§1.1–1.8, §1.10), Oct 6 2026.

    python experiments/notes_gen/claude_notes/chem11_ch1/review_terra.py

Each edit names the block it changes and why. Safe to run again: an edit whose target is already changed is skipped.
Then run run.py's checks (or chapter_notes --manifest-only) and store the notes as drafts.
"""

import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
D = os.path.join(ROOT, "frontend", "notes", "data", "chapters", "63b0bfb0-3056-4f6a-99e3-8899694055ee")
LOG = []


def lists(n):
    yield n.setdefault("intro", [])
    for s in n["subtopics"]:
        yield s["blocks"]


def find(n, bid):
    for lst in lists(n):
        for i, b in enumerate(lst):
            if b.get("id") == bid:
                return lst, i, b
    return None, None, None


def edit(n, bid, why, **fields):
    _, _, b = find(n, bid)
    if b is None:
        return LOG.append(f"  skip {bid}: not found")
    if all(b.get(k) == v for k, v in fields.items()):
        return
    b.update(fields)
    LOG.append(f"  {bid}: {why}")


def swap(n, bid, why, *pairs):
    """Replace text inside a block (any field), pairs of (old, new)."""
    lst, i, b = find(n, bid)
    if b is None:
        return LOG.append(f"  skip {bid}: not found")
    s = json.dumps(b, ensure_ascii=False)
    new = s
    for old, rep in pairs:
        new = new.replace(json.dumps(old, ensure_ascii=False)[1:-1], json.dumps(rep, ensure_ascii=False)[1:-1])
    if new != s:
        lst[i] = json.loads(new)
        LOG.append(f"  {bid}: {why}")


def delete(n, bid, why):
    lst, i, b = find(n, bid)
    if b is not None:
        del lst[i]
        LOG.append(f"  {bid}: deleted ({why})")


def move_after(n, bid, after, why):
    lst, i, b = find(n, bid)
    if b is None:
        return
    lst2, j, _ = find(n, after)
    if lst2 is lst and j == i - 1:
        return
    del lst[i]
    lst2, j, _ = find(n, after)
    lst2.insert(j + 1, b)
    LOG.append(f"  {bid}: moved after {after} ({why})")


def item(n, bid, k, why, text=None, sub=None):
    _, _, b = find(n, bid)
    it = b["items"][k]
    if isinstance(it, dict):
        new = {**it, **({"text": text} if text else {}), **({"sub": sub} if sub is not None else {})}
    else:
        new = text
    if new != it:
        b["items"][k] = new
        LOG.append(f"  {bid} item {k + 1}: {why}")


def s1_1(n):
    _, _, b = find(n, "indian-chemists-and-techniques")
    ajanta = b["items"][3]
    if "test such materials" not in json.dumps(ajanta):
        item(n, "indian-chemists-and-techniques", 3, "the 'test such materials' line belongs to the Brihat Samhita wall material",
             sub=[ajanta["sub"][0] + " It will be interesting to test such materials scientifically and assess them for use."])
    delete(n, "scientific-testing-of-materials", "a lone highlighted line under Importance, out of its context")
    edit(n, "modern-chemistry-india", "the 100–150 years line put back in the book's order, with its consequence",
         text="After alchemy declined, Iatrochemistry reached a steady state, but it too declined with the introduction and "
              "practice of the western medicinal system in the twentieth century. During this period of stagnation, the "
              "Ayurveda-based pharmaceutical industry continued but declined gradually. It took about **100–150 years** for "
              "Indians to learn and adopt new techniques; meanwhile foreign products poured in, and indigenous traditional "
              "techniques gradually declined. Modern science appeared in India in the later part of the nineteenth century, "
              "and by the mid-nineteenth century European scientists had begun coming to India, so modern chemistry started growing.")
    delete(n, "adoption-of-new-techniques", "merged into modern-chemistry-india")
    item(n, "dyes-perfumes-paper-fermentation", 3, "book misprints corrected: I-tsing's account is 7th century; minium, not 'minimum'",
         text="Paper was known in India in the seventh century CE, as the account of the Chinese traveller I-tsing describes. "
              "Excavations at Taxila indicate that ink was used in India from the fourth century; ink colours were made from "
              "chalk, red lead and minium.")
    swap(n, "indian-chemists-and-techniques", "completeness check: the book calls the Brihat Samhita an encyclopaedia",
         ("Varāhmihir's sixth-century CE *Brihat Samhita* describes", "Varāhmihir's *Brihat Samhita*, a sort of encyclopaedia composed in the sixth century CE, describes"))
    edit(n, "environment-trap", "trap replaced: the real exam slip is matching the drugs to their use",
         text="Match the drugs correctly: **cisplatin** and **taxol** are used in cancer therapy, while **AZT** "
              "(azidothymidine) helps AIDS patients. Match-the-column questions swap these.",
         quick="Cisplatin, taxol → cancer; AZT → AIDS.")


def s1_2(n):
    edit(n, "matter-def", "a definition holds the definition only", text="Anything which has mass and occupies space is called **matter**.")
    F3, F4 = "chem11-01-fig-1-3", "chem11-01-fig-1-4"   # Fig 1.3: H2 molecule; Fig 1.4: water and CO2
    swap(n, "element-explanation", "sodium's atoms are not in the water figure", (f"{{{{{F4}.atoms|atoms}}}}", "atoms"))
    swap(n, "element-molecules-list", "links point at the figure that shows the thing (H2 is Fig 1.3)",
         (f"single {{{{{F3}.atoms|atoms}}}}", "single atoms"), (f"two {{{{{F4}.atoms|atoms}}}} combine", f"two {{{{{F3}.atoms|atoms}}}} combine"))
    swap(n, "compound-def", "a compound's atoms are in the water/CO2 figure, not H2", (f"{{{{{F3}.atoms|atoms}}}}", f"{{{{{F4}.atoms|atoms}}}}"))
    swap(n, "compound-water-co2", "water's bonds and CO2's oxygen atoms are in Fig 1.4",
         (f"two {{{{{F3}.bond|bonds}}}} meet", f"two {{{{{F4}.bond|bonds}}}} meet"),
         (f"two oxygen {{{{{F3}.atoms|atoms}}}}", f"two oxygen {{{{{F4}.atoms|atoms}}}}"))
    swap(n, "classification-trap", "H2 is not a compound: link removed", (f"{{{{{F3}.atoms|atoms}}}}", "atoms"))
    swap(n, "classification-hook", "H2 is not a compound: link removed", (f"{{{{{F3}.atoms|atoms}}}}", "atoms"))
    _, _, t = find(n, "element-compound-table")
    rows = [r for r in t["rows"] if r[0] != "Properties"]
    rows = [[r[0], "Not applicable: it has only one type of atom." if r[0] == "Separation" else r[1], r[2]] for r in rows]
    edit(n, "element-compound-table", "two empty rows: 'Properties belong to the element' removed, Separation row made true",
         rows=rows)


def s1_3(n):
    item(n, "temperature-fixed-points", 2, "states the readings instead of narrating the labels",
         text="Body temperature, {{chem11-01-fig-1-8.point-37|$37^\\circ\\mathrm{C}$}}, reads $98.6^\\circ\\mathrm{F}$ and "
              "$310.15\\ \\mathrm{K}$; room temperature, {{chem11-01-fig-1-8.point-25|$25^\\circ\\mathrm{C}$}}, reads "
              "$77^\\circ\\mathrm{F}$ and $298.15\\ \\mathrm{K}$.")
    _, _, t = find(n, "si-prefixes")
    if t and any(r[1] == "zeta" for r in t["rows"]):
        t["rows"] = [[r[0], "zetta" if r[1] == "zeta" else r[1], r[2]] for r in t["rows"]]
        LOG.append("  si-prefixes: SI prefix is zetta (book misprint 'zeta')")


def s1_4(n):
    edit(n, "new-mass-standard", "lone line merged; the 2019 redefinition stated so this agrees with the SI table of §1.3",
         text="Scientists have searched for a new mass standard through accurate determination of the Avogadro constant. "
              "One method uses X-rays to determine the atomic density of a crystal of ultrapure silicon; its accuracy is about "
              "one part in $10^6$. For a long time such methods were not adequate to replace the Pt-Ir cylinder. The change "
              "has since happened: in 2019 the kilogram was redefined through the fixed value of the Planck constant, as in "
              "the SI table of Section 1.3.")
    delete(n, "mass-standard-change-expected", "merged into new-mass-standard")
    edit(n, "metre-cumbersome-number", "repetitive sentence rewritten",
         text="The krypton value, $1\\,650\\,763.73$ wavelengths, was a cumbersome number, but it was chosen so that the "
              "metre kept its agreed length.")
    edit(n, "measurement-uncertainty", "balance comparison merged in from a lone paragraph",
         text="Every experimental measurement has some uncertainty because measuring instruments and the observer's skill "
              "are limited. A platform balance may give the mass of an object as $9.4\\ \\mathrm{g}$, whereas an analytical "
              "balance gives the slightly higher $9.4213\\ \\mathrm{g}$. The digit 4 after the decimal in the platform-balance "
              "reading is therefore uncertain.")
    delete(n, "balance-mass-difference", "merged into measurement-uncertainty")
    edit(n, "unit-factor-method-steps", "list style was missing", style="number")


def s1_5(n):
    F = "chem11-01-fig-1-9"
    edit(n, "avogadro-water-explanation", "narrated the figure and linked 'molecules' to the atoms part; rewritten to teach the reasoning",
         text=f"Two {{{{{F}.box-0|volumes of hydrogen}}}} combine with one {{{{{F}.box-2|volume of oxygen}}}} to give two "
              f"{{{{{F}.box-3|volumes of water vapour}}}}, with no oxygen left over. Because equal volumes hold equal numbers "
              f"of molecules, the volume ratio $2:1:2$ is also the ratio of molecules. This is possible only if hydrogen and "
              f"oxygen are diatomic, $H_2$ and $O_2$: each $O_2$ molecule splits, its two {{{{{F}.atoms|atoms}}}} go into two "
              f"water molecules, and no atom is made or lost.")
    swap(n, "avogadro-introduction", "bold link on 'atoms' removed", (f"**{{{{{F}.atoms|atoms}}}}**", "**atoms**"))
    edit(n, "avogadro-portrait", "book misprint in the name corrected",
         caption="Lorenzo Romano Amedeo Carlo Avogadro di Quaregna e di Cerreto (1776–1856).")
    swap(n, "avogadro-history", "spelling: Cannizzaro", ("Cannizaro", "Cannizzaro"))


def s1_6(n):
    edit(n, "dalton-portrait", "a note never mentions the book", caption="John Dalton (1766–1844).")


def s1_7(n):
    swap(n, "sodium-chloride-structure", "garbled 'vice-versa means that' sentence",
         ("and **vice-versa** means that each chloride ion is surrounded by six sodium ions.",
          "and **vice-versa**: each chloride ion is surrounded by six sodium ions."))
    edit(n, "formula-mass-key-points", "list style was missing", style="bullet")
    move_after(n, "glucose-problem", "water-molecular-mass", "Problem 1.1 is a molecular-mass problem")
    lst, i, b = find(n, "glucose-problem")
    if lst is not None and find(n, "subscript-trap")[0] is lst:   # keep the trap after both worked molecular masses
        move_after(n, "subscript-trap", "glucose-problem", "trap after the worked problems")


def s1_8(n):
    F = "chem11-01-fig-1-11"
    edit(n, "mole-samples-para", "58.4 g vs 58.5 g made consistent; figure narration replaced by the reason sizes differ",
         text=f"One mole of each substance contains the same number of particles, but its mass depends on the molar mass and "
              f"its volume on the density. {{{{{F}.sample-H2O|One mole of water}}}} has a mass of $18\\ \\mathrm{{g}}$, "
              f"{{{{{F}.sample-NaCl|one mole of sodium chloride}}}} $58.5\\ \\mathrm{{g}}$ and "
              f"{{{{{F}.sample-C12H22O11|one mole of sugar}}}} $342\\ \\mathrm{{g}}$. One mole each of "
              f"{{{{{F}.sample-CuSO4·5H2O|copper sulfate pentahydrate}}}}, {{{{{F}.sample-Fe|iron}}}} and "
              f"{{{{{F}.sample-S|sulfur}}}} also holds $6.022\\times10^{{23}}$ particles, yet each sample has its own mass "
              f"and size because the particles differ in mass and in how closely they pack.")
    _, _, b = find(n, "carbon-avogadro-derivation")
    if b and "mass spectrometer" in b["steps"][1]["why"] and b["steps"][1]["why"].startswith("The mass"):
        b["steps"][1]["why"] = ("Dividing 12 g by the mass of one atom counts the atoms in one mole; the atom's mass was "
                                "measured with a mass spectrometer.")
        LOG.append("  carbon-avogadro-derivation step 2: the 'why' gave no reason for the step")


def s1_10(n):
    swap(n, "moles-and-molecules-methane", "completeness check: the book defines stoichiometric coefficients",
         ("The coefficients show that",
          "The numbers placed before the formulas are the **stoichiometric coefficients**: 2 for $O_2$ and for $H_2O$, and 1 "
          "(not written) for $CH_4$ and $CO_2$. The coefficients show that"))
    edit(n, "molality-def", "unclosed LaTeX brace", latex="m=\\frac{\\text{No. of moles of solute}}{\\text{Mass of solvent in kg}}")
    edit(n, "stoichiometry-word-origin", "over-bolding from the patch removed",
         text="The word **stoichiometry** is derived from two Greek words: *stoicheion*, meaning element, and *metron*, "
              "meaning measure. Stoichiometry is thus the measurement of the quantities of substances involved in a chemical reaction.",
         quick="*stoicheion* = element, *metron* = measure.")
    delete(n, "conservation-in-balanced-equation", "duplicated balance-def and misused the book's 'it has remained the same' (that is about moles in dilution)")
    if "balancing-chemical-equations-conservation-of-mass" in n["concepts"]:
        n["concepts"]["balancing-chemical-equations-conservation-of-mass"]["block"] = "balance-def"
    edit(n, "dilution-naoh", "the book's 'it has remained the same' (moles in dilution) and stock solution placed here",
         text="A $1\\ \\text{M}$ NaOH solution contains $1\\ \\text{mol}$ NaOH in $1\\ \\text{L}$ solution. A solution of known "
              "higher concentration, used to prepare a desired lower concentration by dilution, is called a **stock solution**. "
              "To prepare $1\\ \\text{L}$ of $0.2\\ \\text{M}$ NaOH, take $200\\ \\text{mL}$ of $1\\ \\text{M}$ NaOH and add "
              "water until the final volume is $1\\ \\text{L}$. The number of moles of NaOH was $0.2$ in the $200\\ \\text{mL}$ "
              "and __it has remained the same__ after dilution, because only the amount of solvent changed.")
    edit(n, "stock-solution", "stock solution moved to the dilution paragraph",
         text="Molality does not change with temperature, because mass is unaffected by temperature.")
    _, _, t = find(n, "methane-meaning")
    if t and t["rows"][2][0] == "Gas volumes":
        t["rows"][2][0] = "Gas volumes at STP"
        LOG.append("  methane-meaning: 22.7 L is the molar volume at STP; said so")


EDITS = {"1.1": s1_1, "1.2": s1_2, "1.3": s1_3, "1.4": s1_4, "1.5": s1_5, "1.6": s1_6, "1.7": s1_7, "1.8": s1_8, "1.10": s1_10}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    for num, fn in EDITS.items():
        p = os.path.join(D, f"{num}.note.json")
        n = json.load(open(p, encoding="utf-8"))
        LOG.clear()
        fn(n)
        with open(p, "w", encoding="utf-8") as fh:
            json.dump(n, fh, ensure_ascii=False, indent=1)
        print(f"§{num}: {len(LOG)} changes")
        print("\n".join(LOG))


if __name__ == "__main__":
    main()
