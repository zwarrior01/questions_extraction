"""Figures of NCERT Physics Class 11, Chapter 1 (Units and Measurement) for the figure bank.

The book draws one figure (Fig 1.1, plane and solid angle) and two tables. Measurement needs more than that, so the bank
also holds figures beyond the book (origin "extra"): vernier callipers and a screw gauge (named in the exercises), with
least count and zero error, and three sources of error (parallax, the thread-on-a-rod method, accuracy vs precision).
Every figure is a figure tool with values, so questions can reuse it with hints: false (no highlighted division).

    python experiments/notes_gen/banks/phy11_ch1_textbook.py
"""
import json
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CHAPTER = "22a92853-a286-4b55-bbe4-5af14603ecc7"
PATH = os.path.join(ROOT, "frontend", "notes", "data", "figures", f"{CHAPTER}.json")


def fig(num, section, title, caption, tool, params, **extra):
    ref = num if num.startswith("Table") else f"Fig. {num}"
    slug = num.lower().replace("table ", "table-").replace(".", "-")
    fid = f"phy11-01-{slug}" if slug.startswith("table") else f"phy11-01-fig-{slug}"
    return {"id": fid, "book_ref": ref, "origin": "textbook", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **extra}


def extra(slug, section, title, caption, tool, params, **more):
    return {"id": f"phy11-01-extra-{slug}", "book_ref": None, "origin": "extra", "title": title, "caption": caption, "section": section,
            "topic_id": None, "subtopic_id": None, "tool": tool, "params": params, **more}


DEFS = {
    "metre": "The metre is the SI unit of length. It is defined by taking the fixed\nnumerical value of the speed of light in vacuum c to be 299792458\nwhen expressed in the unit m s⁻¹, where the second is defined in terms\nof the caesium frequency Δν_cs.",
    "kilogram": "The kilogram is the SI unit of mass. It is defined by taking the fixed\nnumerical value of the Planck constant h to be 6.62607015×10⁻³⁴ when\nexpressed in the unit J s, which is equal to kg m² s⁻¹, where the metre\nand the second are defined in terms of c and Δν_cs.",
    "second": "The second is the SI unit of time. It is defined by taking the fixed\nnumerical value of the caesium frequency Δν_cs, the unperturbed ground-state\nhyperfine transition frequency of the caesium-133 atom, to be 9192631770\nwhen expressed in the unit Hz, which is equal to s⁻¹.",
    "ampere": "The ampere is the SI unit of electric current. It is defined by taking the\nfixed numerical value of the elementary charge e to be 1.602176634×10⁻¹⁹\nwhen expressed in the unit C, which is equal to A s, where the second is\ndefined in terms of Δν_cs.",
    "kelvin": "The kelvin, symbol K, is the SI unit of thermodynamic temperature. It is\ndefined by taking the fixed numerical value of the Boltzmann constant k to be\n1.380649×10⁻²³ when expressed in the unit J K⁻¹, which is equal to\nkg m² s⁻² K⁻¹, where the kilogram, metre and second are defined in terms\nof h, c and Δν_cs.",
    "mole": "The mole is the SI unit of amount of substance. One mole contains exactly\n6.02214076×10²³ elementary entities. This number is the fixed numerical value\nof the Avogadro constant, N_A, when expressed in the unit mol⁻¹ and is called\nthe Avogadro number. The amount of substance, symbol n, of a system is a\nmeasure of the number of specified elementary entities. An elementary entity\nmay be an atom, a molecule, an ion, an electron, any other particle or\nspecified group of particles.",
    "candela": "The candela is the SI unit of luminous intensity in given direction. It is\ndefined by taking the fixed numerical value of the luminous efficacy of\nmonochromatic radiation of frequency 540×10¹² Hz, K_cd, to be 683 when\nexpressed in the unit lm W⁻¹, which is equal to cd sr W⁻¹, or cd sr kg⁻¹ m⁻² s³,\nwhere the kilogram, metre and second are defined in terms of h, c and Δν_cs.",
}

FIGURES = [
    fig("1.1", "1.2", "Plane angle dθ and solid angle dΩ",
        "Description of (a) plane angle dθ = ds/r radian and (b) solid angle dΩ = dA/r² steradian. Both are dimensionless.",
        "panels", {"columns": 2, "panels": [{"tool": "angle_measure", "params": {"mode": "plane"}, "caption": "plane angle"},
                                            {"tool": "angle_measure", "params": {"mode": "solid"}, "caption": "solid angle"}]}),
    fig("Table 1.1", "1.2", "SI base quantities and units",
        "The seven SI base quantities, their units, symbols and definitions. The numbers in the definitions need not be remembered.",
        "table", {"columns": ["Base quantity", "Name", "Symbol", "Definition"], "first_column_bold": True,
                  "rows": [["Length", "metre", "m", DEFS["metre"]], ["Mass", "kilogram", "kg", DEFS["kilogram"]], ["Time", "second", "s", DEFS["second"]],
                           ["Electric current", "ampere", "A", DEFS["ampere"]], ["Thermodynamic\ntemperature", "kelvin", "K", DEFS["kelvin"]],
                           ["Amount of\nsubstance", "mole", "mol", DEFS["mole"]], ["Luminous\nintensity", "candela", "cd", DEFS["candela"]]]}),
    fig("Table 1.2", "1.2", "Some units retained for general use (though outside SI)",
        "Units outside SI that are still in common use, with their values in SI units.",
        "table", {"columns": ["Name", "Symbol", "Value in SI unit"], "first_column_bold": True,
                  "rows": [["minute", "min", "60 s"], ["hour", "h", "60 min = 3600 s"], ["day", "d", "24 h = 86400 s"], ["year", "y", "365.25 d = 3.156 × 10⁷ s"],
                           ["degree", "°", "1° = (π/180) rad"], ["litre", "L", "1 dm³ = 10⁻³ m³"], ["tonne", "t", "10³ kg"], ["carat", "c", "200 mg"],
                           ["bar", "bar", "0.1 MPa = 10⁵ Pa"], ["curie", "Ci", "3.7 × 10¹⁰ s⁻¹"], ["roentgen", "R", "2.58 × 10⁻⁴ C/kg"], ["quintal", "q", "100 kg"],
                           ["barn", "b", "100 fm² = 10⁻²⁸ m²"], ["are", "a", "1 dam² = 10² m²"], ["hectare", "ha", "1 hm² = 10⁴ m²"],
                           ["standard atmospheric pressure", "atm", "101325 Pa = 1.013 × 10⁵ Pa"]]}),

    # ---- beyond the book: instruments
    extra("vernier", "1.3", "Vernier callipers measuring a cylinder",
          "Vernier callipers with 10 vernier divisions (least count 0.1 mm) holding a cylinder. Reading = main scale reading + (vernier division that lines up) × least count. "
          "The magnified strip shows the two scales; press Play to watch the jaw open, or change the length.",
          "vernier_caliper", {"reading": 2.34, "n": 10}),
    extra("vernier-20", "1.3", "Vernier callipers with 20 vernier divisions (Exercise 1.6 a)",
          "Twenty vernier divisions equal 19 main-scale millimetres, so the least count is 0.05 mm — finer than the 10-division callipers.",
          "vernier_caliper", {"reading": 1.57, "n": 20}),
    extra("vernier-zero-pos", "1.3", "Vernier callipers: positive zero error",
          "Jaws closed, yet the vernier 0 is to the right of the main-scale 0: every reading is too large by 3 × 0.1 mm = +0.3 mm, so subtract it. "
          "A zero error is a systematic error.",
          "vernier_caliper", {"reading": 0, "n": 10, "zero_error": 3}),
    extra("vernier-zero-neg", "1.3", "Vernier callipers: negative zero error",
          "Jaws closed, the vernier 0 is to the left of the main-scale 0; the 6th division lines up, so the zero error is −(10 − 6) × 0.1 mm = −0.4 mm and must be added back.",
          "vernier_caliper", {"reading": 0, "n": 10, "zero_error": -4}),
    extra("screw-gauge", "1.3", "Screw gauge measuring the diameter of a wire (Exercise 1.6 b)",
          "Pitch 1 mm and 100 circular divisions, so the least count is 0.01 mm. Reading = linear scale reading + (circular division on the reference line) × least count. "
          "Press Play to watch the thimble turn: one full turn moves the spindle by one pitch. Always turn by the ratchet so the wire is not squeezed.",
          "screw_gauge", {"reading": 2.37, "pitch": 1, "n": 100}),
    extra("screw-gauge-half", "1.3", "Screw gauge with pitch 0.5 mm",
          "Pitch 0.5 mm, 50 circular divisions: the half-millimetre marks below the reference line matter — one full turn moves only 0.5 mm.",
          "screw_gauge", {"reading": 4.73, "pitch": 0.5, "n": 50}),
    extra("screw-zero-neg", "1.3", "Screw gauge: negative zero error",
          "Anvil and spindle touching, yet the circular scale's 0 has not reached the reference line: the 97th division is on it, so the zero error is −3 × 0.01 mm = −0.03 mm.",
          "screw_gauge", {"reading": 0, "pitch": 1, "n": 100, "zero_error": -3}),

    # ---- beyond the book: how errors arise
    extra("parallax", "1.3", "Parallax error in reading a scale",
          "Only eye B, straight above the edge, reads the true value. Looking from A or C, the line of sight meets the scale at a different mark: a personal error. "
          "Keep the eye directly in line, and the object in contact with the scale.",
          "parallax_reading", {"value": 4.3}),
    extra("thread", "1.3", "Diameter of a thread by winding it on a rod (Exercise 1.8 a)",
          "A thread is far thinner than the 1 mm least count of a metre scale. Wind n close turns on a rod, measure their length L, and the diameter is L/n.",
          "wound_thread", {"n": 20, "L": 2.4}),
    extra("accuracy-precision", "1.3", "Accuracy and precision",
          "The centre is the true value. Precise readings sit close together (small random error); accurate readings are close to the true value. "
          "(b) is what a zero error does: every reading shifted the same way — a systematic error.",
          "panels", {"columns": 4, "panels": [{"tool": "target_shots", "params": {"kind": "accurate_precise", "name": False}, "caption": "accurate and precise"},
                                              {"tool": "target_shots", "params": {"kind": "precise", "seed": 2, "name": False}, "caption": "precise, not accurate"},
                                              {"tool": "target_shots", "params": {"kind": "accurate", "seed": 3, "name": False}, "caption": "accurate, not precise"},
                                              {"tool": "target_shots", "params": {"kind": "neither", "seed": 4, "name": False}, "caption": "neither"}]}),
]


def main():
    bank = json.load(open(PATH, encoding="utf-8")) if os.path.exists(PATH) else {"schema": "qx-figure-bank/1", "chapter_id": CHAPTER, "figures": []}
    bank.setdefault("book", "NCERT Physics, Class 11 (Part I)")
    bank["figures"] = FIGURES + [f for f in bank.get("figures") or [] if f.get("origin") not in ("textbook", "extra")]
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    json.dump(bank, open(PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"{len(FIGURES)} figures written to {os.path.relpath(PATH, ROOT)}")


if __name__ == "__main__":
    main()
