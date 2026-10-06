"""NCERT Chemistry 11, Ch 1, §1.9 Percentage Composition: Claude's reference note for the chemistry notes (Muse and
Terra follow it as the style example). Numbers are the book's; every one recomputed here. The book prints the mass per
cent of hydrogen in water as 11.18; 2.016 / 18.02 × 100 = 11.19 (the note gives 11.19 and says why)."""

BODY = {
    "concepts": {
        "empirical-formula-for-molecular-formula-mass-percent": {
            "label": "Mass per cent of an element", "block": "mass-percent-def",
            "tip": "Divide the mass of the element in ONE mole of the compound by the molar mass, then × 100."},
        "empirical-formula-for-molecular-formula-atom-count": {
            "label": "Counting atoms of an element in the formula", "block": "ethanol-percent",
            "tip": "Count every atom of the element, wherever it sits in the formula: C₂H₅OH has 6 H, not 5."},
        "empirical-formula-for-molecular-formula-empirical-vs-molecular": {
            "label": "Empirical vs molecular formula", "block": "formula-compare",
            "tip": "Empirical = simplest whole-number ratio; molecular = exact atoms in one molecule = n × empirical."},
        "empirical-formula-for-molecular-formula-moles-first": {
            "label": "Convert to moles before taking the ratio", "block": "problem-1-2",
            "tip": "Percentages compare masses; atoms are compared by moles, so divide each mass by its atomic mass first."},
        "empirical-formula-for-molecular-formula-n": {
            "label": "Finding n from the molar mass", "block": "problem-1-2",
            "tip": "n = molar mass ÷ empirical formula mass; multiply EVERY subscript of the empirical formula by n."}
    },
    "intro_title": "Percentage composition",
    "intro": [
        {"id": "why-percent", "type": "para", "level": "core",
         "text": "So far, compounds were described by the number of entities in a sample. Often the question is different: "
                 "**what percentage of a compound is each element?** For a new compound, the first things to find are its "
                 "constituents and the ratio in which they are present, that is, its formula. For a known compound, the "
                 "percentage of each element is a check: a sample whose percentages differ from those of the pure compound "
                 "is impure, so ==percentage composition tests the purity of a sample==."},
        {"id": "mass-percent-def", "type": "definition", "level": "core", "term": "Mass per cent of an element",
         "text": "Mass % of an element = (mass of that element in the compound × 100) ÷ molar mass of the compound.",
         "latex": r"\text{Mass \% of an element}=\dfrac{\text{mass of that element in the compound}\times 100}{\text{molar mass of the compound}}",
         "quick": "Mass % = (mass of element in 1 mol of compound ÷ molar mass) × 100.",
         "concepts": ["empirical-formula-for-molecular-formula-mass-percent"]},
        {"id": "percent-steps", "type": "list", "level": "core", "style": "number", "title": "Mass per cent from a formula",
         "items": ["Find the molar mass of the compound from the atomic masses.",
                   "Multiply each element's atomic mass by the number of its atoms in the formula: this is its mass in one mole.",
                   "Divide by the molar mass and multiply by 100.",
                   "Check: the mass per cents of all the elements add up to 100 (within rounding)."]},
        {"id": "water-percent", "type": "derivation", "level": "core", "title": "Water, $H_2O$",
         "given": r"Molar mass of $H_2O$ = $18.02\ \text{g}$; atomic masses H = 1.008, O = 16.00",
         "steps": [
             {"latex": r"\text{Mass \% of H}=\dfrac{2\times 1.008}{18.02}\times 100=11.19",
              "why": "Two H atoms per molecule, so the hydrogen in one mole weighs $2 \\times 1.008 = 2.016\\ \\text{g}$ (often printed as 11.18 after rounding)."},
             {"latex": r"\text{Mass \% of O}=\dfrac{16.00}{18.02}\times 100=88.79",
              "why": "One O atom per molecule."}],
         "result": r"H\ 11.19\%,\ O\ 88.79\%\ (\text{total } 99.98 \approx 100)",
         "quick": "Water: H ≈ 11.19 %, O = 88.79 %.",
         "concepts": ["empirical-formula-for-molecular-formula-mass-percent"]},
        {"id": "ethanol-percent", "type": "derivation", "level": "core", "title": "Ethanol, $C_2H_5OH$",
         "given": r"Atomic masses C = 12.01, H = 1.008, O = 16.00",
         "steps": [
             {"latex": r"M=(2\times 12.01+6\times 1.008+16.00)\ \text{g}=46.068\ \text{g}",
              "why": "Ethanol has 2 C, 6 H (5 in $C_2H_5$ and 1 in OH) and 1 O."},
             {"latex": r"\%\,C=\dfrac{24.02\ \text{g}}{46.068\ \text{g}}\times 100=52.14\%",
              "why": "Mass of carbon in one mole: $2 \\times 12.01 = 24.02\\ \\text{g}$."},
             {"latex": r"\%\,H=\dfrac{6.048\ \text{g}}{46.068\ \text{g}}\times 100=13.13\%",
              "why": "Mass of hydrogen in one mole: $6 \\times 1.008 = 6.048\\ \\text{g}$."},
             {"latex": r"\%\,O=\dfrac{16.00\ \text{g}}{46.068\ \text{g}}\times 100=34.73\%",
              "why": "One O atom per molecule."}],
         "result": r"C\ 52.14\%,\ H\ 13.13\%,\ O\ 34.73\%\ (\text{total } 100.00)",
         "quick": "Ethanol: C 52.14 %, H 13.13 %, O 34.73 %; count all 6 H.",
         "concepts": ["empirical-formula-for-molecular-formula-atom-count"]},
        {"id": "atom-count-trap", "type": "trap", "level": "more",
         "text": "Taking 5 H atoms for ethanol (reading only $C_2H_5$) gives a molar mass of 45.06 g and a wrong mass per cent "
                 "for every element. Count each element wherever it appears in the formula: the H of OH counts too.",
         "quick": "$C_2H_5OH$ has 6 H atoms, not 5.",
         "concepts": ["empirical-formula-for-molecular-formula-atom-count"]}
    ],
    "subtopics": [
        {"key": "empirical-formula-for-molecular-formula", "id": "ee78fb91-b3b4-4b57-b2fb-ee78bfabfa7a",
         "name": "Empirical formula for molecular formula",
         "blocks": [
             {"id": "empirical-def", "type": "definition", "level": "core", "term": "Empirical formula",
              "text": "An empirical formula represents the simplest whole number ratio of various atoms present in a compound.",
              "quick": "Empirical formula: simplest whole-number ratio of atoms.",
              "concepts": ["empirical-formula-for-molecular-formula-empirical-vs-molecular"]},
             {"id": "molecular-def", "type": "definition", "level": "core", "term": "Molecular formula",
              "text": "The molecular formula shows the exact number of different types of atoms present in a molecule of a compound.",
              "quick": "Molecular formula: exact number of each kind of atom in one molecule.",
              "concepts": ["empirical-formula-for-molecular-formula-empirical-vs-molecular"]},
             {"id": "formula-compare", "type": "table", "level": "core", "title": "Empirical and molecular formula",
              "columns": ["", "Empirical formula", "Molecular formula"],
              "rows": [["Shows", "simplest whole-number ratio of the atoms", "exact number of each kind of atom in one molecule"],
                       ["Found from", "mass per cent of each element", "empirical formula + molar mass"],
                       ["Example (Problem 1.2)", "$CH_2Cl$ (mass 49.48 g)", "$C_2H_4Cl_2$ (molar mass 98.96 g)"],
                       ["Relation", "the repeating unit", "$n \\times$ empirical formula, $n$ a whole number"]],
              "quick": "Molecular formula = n × empirical formula; n = molar mass ÷ empirical formula mass.",
              "concepts": ["empirical-formula-for-molecular-formula-empirical-vs-molecular"]},
             {"id": "sequence-para", "type": "para", "level": "core",
              "text": "The two formulas are found in sequence. The mass per cent of each element gives the **empirical formula**, "
                      "because percentages fix only the ratio of the atoms. The ratio alone cannot tell $CH_2Cl$ from "
                      "$C_2H_4Cl_2$, since both have H : C : Cl = 2 : 1 : 1. The **molar mass** decides between them: it "
                      "says how many empirical units make one molecule, and so gives the **molecular formula**."},
             {"id": "method", "type": "list", "level": "core", "style": "number", "title": "From mass per cent to molecular formula",
              "items": [{"text": "**Mass per cent → grams.** Take 100 g of the compound, so each mass per cent becomes a mass in grams."},
                        {"text": "**Grams → moles.** Divide each mass by the atomic mass of that element.",
                         "sub": ["Atoms combine in ratios of numbers, and moles count atoms; masses do not."]},
                        {"text": "**Simplest ratio.** Divide every mole value by the smallest of them.",
                         "sub": ["If the ratios are not whole numbers, multiply them all by a suitable coefficient until they are."]},
                        {"text": "**Empirical formula.** Write the symbols with these whole numbers as subscripts."},
                        {"text": "**Molecular formula.**",
                         "sub": ["(a) empirical formula mass = sum of the atomic masses in the empirical formula;",
                                 "(b) $n$ = molar mass ÷ empirical formula mass;",
                                 "(c) multiply every subscript of the empirical formula by $n$."]}],
              "quick": "% → g (100 g) → mol → ÷ smallest → empirical → n = M ÷ EF mass → molecular."},
             {"id": "problem-1-2", "type": "derivation", "level": "core",
              "title": "Problem 1.2: 4.07% H, 24.27% C, 71.65% Cl; molar mass 98.96 g",
              "given": r"In 100 g: H 4.07 g, C 24.27 g, Cl 71.65 g; atomic masses H 1.008, C 12.01, Cl 35.453",
              "steps": [
                  {"latex": r"n_H=\dfrac{4.07}{1.008}=4.04,\quad n_C=\dfrac{24.27}{12.01}=2.021,\quad n_{Cl}=\dfrac{71.65}{35.453}=2.021",
                   "why": "Step 2: grams → moles, dividing each mass by its atomic mass."},
                  {"latex": r"H:C:Cl=\dfrac{4.04}{2.021}:\dfrac{2.021}{2.021}:\dfrac{2.021}{2.021}=2:1:1",
                   "why": "Step 3: divide by the smallest value, 2.021; the ratios are already whole numbers."},
                  {"latex": r"\text{Empirical formula}=CH_2Cl",
                   "why": "Step 4: the whole numbers become the subscripts."},
                  {"latex": r"\text{EF mass}=12.01+(2\times 1.008)+35.453=49.48\ \text{g}",
                   "why": "Step 5(a): add the atomic masses in $CH_2Cl$."},
                  {"latex": r"n=\dfrac{\text{Molar mass}}{\text{EF mass}}=\dfrac{98.96\ \text{g}}{49.48\ \text{g}}=2",
                   "why": "Step 5(b): two empirical units make one molecule."},
                  {"latex": r"(CH_2Cl)_2=C_2H_4Cl_2",
                   "why": "Step 5(c): multiply every subscript by $n = 2$."}],
              "result": r"\text{Empirical formula } CH_2Cl;\ \text{molecular formula } C_2H_4Cl_2",
              "quick": "Problem 1.2: moles 4.04 : 2.021 : 2.021 → CH₂Cl; n = 98.96/49.48 = 2 → C₂H₄Cl₂.",
              "concepts": ["empirical-formula-for-molecular-formula-moles-first", "empirical-formula-for-molecular-formula-n"]},
             {"id": "moles-trap", "type": "trap", "level": "more",
              "text": "Dividing the **percentages** by the smallest percentage gives a ratio of masses, not of atoms. In Problem 1.2 "
                      "that would give H : C : Cl ≈ 1 : 6 : 18, which is wrong; convert to moles first (2 : 1 : 1).",
              "quick": "Take the ratio of MOLES, never of mass per cents.",
              "concepts": ["empirical-formula-for-molecular-formula-moles-first"]},
             {"id": "n-tip", "type": "tip", "level": "more",
              "text": "Exam questions often give the empirical formula and the molar mass and ask for the molecular formula: find "
                      "$n$ = molar mass ÷ empirical formula mass and multiply every subscript, including those equal to 1."},
             {"id": "topper-formulas", "type": "topper", "level": "more",
              "prompt": "Differentiate between empirical formula and molecular formula. How is the molecular formula obtained from the empirical formula?",
              "average": "Empirical formula is the simple formula and molecular formula is the real formula. We multiply to get molecular formula.",
              "topper": "The empirical formula represents the simplest whole number ratio of the atoms in a compound; the molecular "
                        "formula shows the exact number of each type of atom in one molecule. The empirical formula is found "
                        "from the mass per cent of the elements. To get the molecular formula, find the empirical formula "
                        "mass, divide the molar mass by it to get $n$, and multiply the empirical formula by $n$. Example: "
                        "$CH_2Cl$ (49.48 g), molar mass 98.96 g, $n = 2$, molecular formula $C_2H_4Cl_2$.",
              "why": "Both definitions in exact wording, the two inputs (mass per cent, molar mass), the three steps for n, and a worked example."},
             {"id": "check-19", "type": "check", "level": "more",
              "questions": [
                  {"id": "q-19-1", "q": "Which quantity must be divided by the smallest value to get the simplest atom ratio?",
                   "options": ["The mass per cent of each element", "The number of moles of each element",
                               "The atomic mass of each element", "The molar mass of the compound"],
                   "answer": 1,
                   "why": "Atoms combine in number ratios, and moles count atoms; mass per cents compare masses, so they are converted to moles first."},
                  {"id": "q-19-2", "q": "A compound has the empirical formula $CH_2Cl$ (49.48 g) and molar mass 98.96 g. Its molecular formula is",
                   "options": ["$CH_2Cl$", "$CHCl$", "$C_3H_6Cl_3$", "$C_2H_4Cl_2$"],
                   "answer": 3,
                   "why": "$n = 98.96 \\div 49.48 = 2$, and every subscript of $CH_2Cl$ is doubled: $C_2H_4Cl_2$."}],
              "explain": {"prompt": "Explain why the mass per cent of a compound gives only its empirical formula, and what extra information gives the molecular formula.",
                          "key_points": ["Mass per cents (via moles) fix only the ratio of the atoms",
                                         "Different molecules with the same ratio share one empirical formula ($CH_2Cl$, $C_2H_4Cl_2$)",
                                         "The molar mass gives n = molar mass ÷ empirical formula mass",
                                         "Molecular formula = n × empirical formula"]}}
         ]}
    ],
    "recap": [
        "Mass % of an element = (mass of the element in 1 mol of compound ÷ molar mass) × 100.",
        "Percentage composition identifies a new compound's constituents and checks the purity of a known one.",
        "Water: H 11.19 %, O 88.79 %; ethanol: C 52.14 %, H 13.13 %, O 34.73 %.",
        "Empirical formula: simplest whole-number ratio of atoms; molecular formula: exact atoms in one molecule.",
        "Method: % → grams in 100 g → moles → divide by the smallest → whole numbers → empirical formula.",
        "n = molar mass ÷ empirical formula mass; molecular formula = n × empirical formula.",
        "Problem 1.2: $CH_2Cl$ (49.48 g), molar mass 98.96 g, n = 2, so $C_2H_4Cl_2$."
    ]
}
