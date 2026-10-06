"""
Claude's review edits to the GPT-5.6 Terra notes for Chemistry 11 Ch 2, Structure of Atom (Oct 6-7 2026).

    python experiments/notes_gen/claude_notes/chem11_ch2/review_terra.py

Same helpers as chem11_ch1/review_terra.py; safe to run again. Two blocks move between sections: the book's side
boxes on Millikan's method (printed in 2.2's text, belongs to 2.1.3) and on Schrödinger (printed in 2.5, belongs to 2.6).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "chem11_ch1"))
import review_terra as rt  # noqa: E402  (find, edit, swap, delete, move_after, item, LOG)

ROOT = rt.ROOT
D = os.path.join(ROOT, "frontend", "notes", "data", "chapters", "3a660f57-ab88-4917-b776-29da4183b39c")
LOG = rt.LOG


def move_between(src: dict, bid: str, dst: dict, after: str, why: str, new_id: str = None):
    """Move block bid from note src to note dst, after block `after` there (a new id if dst already uses bid)."""
    lst, i, b = rt.find(src, bid)
    if b is None:
        return
    del lst[i]
    if new_id:
        b["id"] = new_id
    for c in (src.get("concepts") or {}).values():   # a concept may not point at a block that left the note
        if c.get("block") == bid:
            c["block"] = None
    src["concepts"] = {k: c for k, c in (src.get("concepts") or {}).items() if c.get("block")}
    lst2, j, _ = rt.find(dst, after)
    lst2.insert(j + 1, b)
    LOG.append(f"  {bid}: moved to {dst['topic']['number']} after {after} ({why})")


def s2_1(n, n22):
    rt.delete(n, "faraday-laws-note", "signpost: 'which you will study in Class XII'")
    rt.edit(n, "electron-charge-summary", "list style was missing", style="bullet")
    move_between(n22, "millikan-oil-drop", n, "millikan-forces", "the book's box on Millikan's method belongs to 2.1.3",
                 new_id="millikan-method")
    move_between(n22, "charge-quantisation", n, "electron-charge-values", "Millikan's conclusion q = ne belongs with his experiment")


def s2_2(n):
    rt.edit(n, "x-rays", "restored: X-rays form best at a dense metal target; several kinds of rays were found then",
            text="In the later half of the nineteenth century, different kinds of rays were discovered besides those "
                 "described earlier. Wilhelm Röentgen showed in 1895 that electrons striking a material in cathode ray tubes "
                 "produce rays that cause fluorescence in certain materials. X-rays are produced most effectively when "
                 "electrons strike a dense metal anode, called the **target**. These rays, called **X-rays**, are not "
                 "deflected by electric and magnetic fields and have a very high penetrating power through matter, which "
                 "is why they are used to study the interior of objects.")
    rt.edit(n, "rutherford-experiment", "two paragraphs described the same experiment; merged",
            text="Rutherford and his students, Hans Geiger and Ernest Marsden, performed the **$\\alpha$-particle scattering "
                 "experiment**. A stream of high-energy $\\alpha$-particles from a radioactive source was directed at a thin "
                 "foil (thickness $\\sim 100\\ \\mathrm{nm}$) of gold metal. A circular fluorescent zinc sulphide screen "
                 "surrounded the foil, and whenever an $\\alpha$-particle struck the screen, a tiny flash of light was produced "
                 "at that point.")
    rt.delete(n, "alpha-particle-scattering-details", "merged into rutherford-experiment")
    rt.edit(n, "thomson-names", "list style was missing", style="bullet")


def s2_3(n):
    rt.delete(n, "modern-concepts-background", "an empty line ('based on a number of modern concepts')")
    rt.edit(n, "thermal-radiation", "the 1850s start of the study merged in from a paragraph that repeated Maxwell and Hertz",
            text="Absorption and emission of radiation by heated objects are called **thermal radiations**. Thermal "
                 "radiations consist of electromagnetic waves of different frequencies or wavelengths. The first active study "
                 "of the laws of thermal radiation took place in the 1850s. James Clerk Maxwell developed the theory of "
                 "electromagnetic waves and their emission by accelerating charged particles in the early 1870s; Heinrich "
                 "Hertz later confirmed it experimentally.")
    rt.delete(n, "thermal-radiation-history", "repeated thermal-radiation")
    rt.swap(n, "dual-explanation", "a broken leftover sentence removed", (" These are the questions need to be answered.", ""))


def s2_4(n):
    rt.edit(n, "stationary-state-energies-note", "pointed at 'Fig. 2.11', which is in Section 2.3; signpost removed",
            text="Bohr's derivation of these energies is beyond this level. Drawing the energies of the stationary states as "
                 "horizontal levels gives an **energy level diagram**, the diagram used for the hydrogen series in Section 2.3.")


def s2_6(n, n25):
    move_between(n25, "schrodinger-note", n, "schrodinger-portrait", "the book's Schrödinger box belongs next to his portrait")
    rt.edit(n, "schrodinger-equation-complexity", "repeated the de Broglie sentence; 1933 Nobel Prize added",
            text="The equation is quite complex, and solving it needs higher mathematics, so its solutions are not derived at "
                 "this level. It is the fundamental equation of quantum mechanics and won Schrödinger the Nobel Prize in "
                 "Physics in 1933.")
    F = "chem11-02-fig-2-16"
    rt.swap(n, "multi-electron-energy", "a figure link sat inside $...$ and would show as raw text",
            (f"{{{{{F}.4s|$4s$}}}}$<{{{{{F}.3d|3d}}}}$", f"{{{{{F}.4s|$4s$}}}} $<$ {{{{{F}.3d|$3d$}}}}"))
    rt.edit(n, "spectroscopic-configurations", "pointed students to 'Table 2.6', which the notes do not show",
            text="Spectroscopic methods determine the actual electronic configurations of the elements. The order of filling "
                 "predicts them correctly for most atoms; the exceptions, such as chromium and copper, are explained at the end "
                 "of this section.")
    rt.item(n, "configuration-patterns", 3, "added the 6s step: caesium and barium",
            text="Rb to Xe follow the analogous sequence $5s$, $4d$, $5p$. Then $6s$ fills: caesium (Cs) has one and barium "
                 "(Ba) two electrons in it. After this come $4f$ and $5d$, then $6p$, $7s$, $5f$ and $6d$.")
    recap = n["recap"]
    old = "An orbital is a one-electron wave function, not a Bohr orbit."
    if old in recap:
        recap[recap.index(old)] = ("Filling: aufbau (lowest energy first), Pauli (two electrons, opposite spins), Hund "
                                   "(singly before pairing); Cr is $3d^5 4s^1$, Cu is $3d^{10} 4s^1$.")
        LOG.append("  recap: the filling rules and Cr/Cu exceptions, the most-tested part, replace a repeated line")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    notes = {k: json.load(open(os.path.join(D, f"{k}.note.json"), encoding="utf-8")) for k in ("2.1", "2.2", "2.3", "2.4", "2.5", "2.6")}
    LOG.clear()
    for label, fn, args in [("2.2", s2_2, (notes["2.2"],)), ("2.1", s2_1, (notes["2.1"], notes["2.2"])), ("2.3", s2_3, (notes["2.3"],)),
                            ("2.4", s2_4, (notes["2.4"],)), ("2.6", s2_6, (notes["2.6"], notes["2.5"]))]:
        start = len(LOG)
        fn(*args)
        print(f"§{label}: {len(LOG) - start} changes", *LOG[start:], sep="\n")
    for k, n in notes.items():
        with open(os.path.join(D, f"{k}.note.json"), "w", encoding="utf-8") as fh:
            json.dump(n, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
