// Problems as DATA for the wordless player. Numbers verified in Python (see build.py check).
// A step = an icon + actions. Actions: {marks}, {chips:[ids]}, {fig:{..}, dur}, {line, from, chips, figsrc, op, scratch,
// result, slow}, {derive|answer: id, value, unit, fromKey, fig}, {convert: id, value, unit, badge, fig}, {pulse:[ids]}, {wait}.
"use strict";

const PROBLEMS = [
  {
    id: "cylinder", subject: "Maths", tabTex: "V = \\pi r^2 h",
    question: "The volume of a cylinder is 1540 cm³ and the radius of its base is 7 cm. Find its height. (Take π = 22/7)",
    marks: [["1540 cm³", "V"], ["7 cm", "r"], ["height", "h"]],
    vars: {
      V: { tex: "V", color: "#b388ff", unit: "cm^3" },
      r: { tex: "r", color: "#58c4dd", unit: "cm" },
      h: { tex: "h", color: "#f4a261", unit: "cm" },
    },
    given: { V: ["1540", "cm^3"], r: ["7", "cm"] },
    figure: { type: "Cylinder" },
    steps: [
      { icon: "read", hold: 900, acts: [{ marks: 1 }] },
      { icon: "given", acts: [{ chips: ["V", "r", "h"] }, { fig: { show: 1, labels: 1, val_r: "7", val_V: "1540", ask_h: 1 }, dur: 700 }] },
      { icon: "figure", hold: 1600, acts: [{ fig: { base: 1 }, dur: 600 }, { wait: 500 }, { fig: { stack: 1 }, dur: 1500 }] },
      { icon: "formula", acts: [{ line: "[[V]] = {{pi:\\pi}}\\,[[r]]^{2}\\,[[h]]", from: "none" }] },
      { icon: "rearrange", hold: 1800, acts: [{ op: "\\div\\ \\pi[[r]]^{2}", line: "[[h]] = \\dfrac{ [[V]] }{ {{pi:\\pi}}\\,[[r]]^{2} }", slow: 1 }] },
      { icon: "substitute", hold: 1800, acts: [{ line: "[[h]] = \\dfrac{ [[V:1540]] }{ <<den: {{pi:\\tfrac{22}{7}}}\\times[[r:7]]^{2} >> }", chips: ["V", "r"], slow: 1 }] },
      { icon: "compute", hold: 1800, acts: [
        { line: "\\tfrac{22}{\\cancel{7}}\\times\\cancel{7}\\times 7 = 22\\times 7 = 154", scratch: 1 },
        { line: "[[h]] = <<ans: \\dfrac{ [[V:1540]] }{ {{den:154}} } >>" }] },
      { icon: "answer", hold: 1600, acts: [
        { line: "[[h]] = {{ans:((h:10))}}\\ \\mathrm{cm}", result: 1 },
        { answer: "h", value: "10", fromKey: "ans", fig: { val_h: "10", ask_h: 0, H: 164 } }] },
      { icon: "check", hold: 1800, acts: [
        { line: "{{pi:\\tfrac{22}{7}}}\\times[[r:7]]^{2}\\times[[h:10]] = [[V:1540]]\\ \\ \\checkmark", from: "none", chips: ["r", "h", "V"], result: 1 }] },
    ],
  },
  {
    id: "carlift", subject: "Physics", tabTex: "F_1 = F_2\\big(\\tfrac{r_1}{r_2}\\big)^2",
    question: "In a car lift compressed air exerts a force F₁ on a small piston having a radius of 5.0 cm. This pressure is transmitted to a second piston of radius 15 cm. If the mass of the car to be lifted is 1350 kg, calculate F₁. What is the pressure necessary to accomplish this task? (g = 9.8 m s⁻²)",
    marks: [["F₁", "F1"], ["5.0 cm", "r1"], ["15 cm", "r2"], ["1350 kg", "m"], ["pressure necessary", "P"], ["g = 9.8 m s⁻²", "g"]],
    vars: {
      F1: { tex: "F_1", color: "#ff8c42", unit: "N" },
      r1: { tex: "r_1", color: "#58c4dd", unit: "cm" },
      r2: { tex: "r_2", color: "#4dd0a1", unit: "cm" },
      m: { tex: "m", color: "#f06595", unit: "kg" },
      g: { tex: "g", color: "#aab4c3", unit: "m\\,s^{-2}" },
      F2: { tex: "F_2", color: "#83c167", unit: "N" },
      A1: { tex: "A_1", color: "#b388ff", unit: "m^2" },
      P: { tex: "P", color: "#ffd166", unit: "Pa" },
    },
    given: { r1: ["5.0", "cm"], r2: ["15", "cm"], m: ["1350", "kg"], g: ["9.8", "m\\,s^{-2}"] },
    figure: { type: "CarLift" },
    steps: [
      { icon: "read", hold: 900, acts: [{ marks: 1 }] },
      { icon: "given", acts: [{ chips: ["r1", "r2", "m", "g", "F1", "P"] },
        { fig: { show: 1, labels: 1, F1: 1, val_r1: "5.0", val_r2: "15", val_m: "1350", ask_F1: 1, ask_P: 1 }, dur: 600 }] },
      { icon: "convert", acts: [
        { convert: "r1", value: "0.05", unit: "m", badge: "\\times10^{-2}", fig: { val_r1: "0.05", unit_r1: "m" } },
        { convert: "r2", value: "0.15", unit: "m", badge: "\\times10^{-2}", fig: { val_r2: "0.15", unit_r2: "m" } }] },
      { icon: "formula", acts: [{ fig: { weight: 1 }, dur: 700 }, { line: "[[F2]] = [[m]]\\,[[g]]", from: "none" }] },
      { icon: "substitute", hold: 1500, acts: [
        { line: "[[F2]] = <<w: [[m:1350]]\\times[[g:9.8]] >>", chips: ["m", "g"] },
        { line: "[[F2]] = {{w:13230}}\\ \\mathrm{N}" },
        { derive: "F2", value: "13230", unit: "N", fromKey: "w", fig: { val_F2: "13230" } }] },
      { icon: "formula", hold: 1800, acts: [{ fig: { press: 1 }, dur: 700 },
        { line: "[[P]] = \\dfrac{ [[F1]] }{ \\pi[[r1]]^{2} } = \\dfrac{ [[F2]] }{ \\pi[[r2]]^{2} }", from: "none" }] },
      { icon: "rearrange", hold: 1800, acts: [{ op: "\\times\\ \\pi[[r1]]^{2}", line: "[[F1]] = [[F2]]\\left( \\dfrac{ [[r1]] }{ [[r2]] } \\right)^{2}", slow: 1 }] },
      { icon: "substitute", hold: 1800, acts: [{ line: "[[F1]] = [[F2:13230]]\\left( <<q: \\dfrac{ [[r1:0.05]] }{ [[r2:0.15]] } >> \\right)^{2}", chips: ["F2", "r1", "r2"], slow: 1 }] },
      { icon: "compute", hold: 1800, acts: [
        { line: "[[F1]] = [[F2:13230]]\\times <<n9: \\left( {{q:\\tfrac{1}{3}}} \\right)^{2} >>" },
        { line: "[[F1]] = <<f1: \\dfrac{ [[F2:13230]] }{ {{n9:9}} } >>" }] },
      { icon: "answer", hold: 1600, acts: [
        { line: "[[F1]] = {{f1:((F1:1470))}}\\ \\mathrm{N}", result: 1 },
        { answer: "F1", value: "1470", unit: "N", fromKey: "f1", fig: { val_F1: "1470", ask_F1: 0 } }] },
      { icon: "formula", hold: 1500, acts: [{ fig: { area: 1 }, dur: 600 },
        { line: "[[A1]] = <<a: \\pi\\times[[r1:0.05]]^{2} >>", from: "none", chips: ["r1"] },
        { line: "[[A1]] = {{a:7.854\\times10^{-3}}}\\ \\mathrm{m^2}" },
        { derive: "A1", value: "7.854\\times10^{-3}", unit: "m^2", fromKey: "a", fig: { val_A1: "7.854\\times10^{-3}" } }] },
      { icon: "substitute", hold: 1800, acts: [
        { line: "[[P]] = <<p: \\dfrac{ [[F1:1470]] }{ [[A1:7.854\\times10^{-3}]] } >>", from: "none", chips: ["F1", "A1"] },
        { line: "[[P]] = {{p:((P:1.87\\times10^{5}))}}\\ \\mathrm{Pa}", result: 1 },
        { answer: "P", value: "1.87\\times10^{5}", unit: "Pa", fromKey: "p", fig: { val_P: "1.87\\times10^{5}", ask_P: 0 } }] },
      { icon: "check", hold: 1800, acts: [
        { line: "[[P:1.87\\times10^{5}]]\\times\\pi\\times[[r2:0.15]]^{2} \\approx [[F2:13230]]\\ \\ \\checkmark", from: "none", chips: ["P", "r2", "F2"], result: 1 }] },
    ],
  },
  {
    id: "water", subject: "Chemistry", tabTex: "N = \\tfrac{m}{M}\\,N_A",
    question: "Calculate the number of molecules present in 36 g of water. (Atomic masses: H = 1 u, O = 16 u; Avogadro constant 6.022 × 10²³ mol⁻¹)",
    marks: [["number of molecules", "N"], ["36 g", "m"], ["H = 1 u", "M"], ["O = 16 u", "M"], ["6.022 × 10²³ mol⁻¹", "NA"]],
    vars: {
      m: { tex: "m", color: "#f06595", unit: "g" },
      M: { tex: "M", color: "#b388ff", unit: "g\\,mol^{-1}" },
      n: { tex: "n", color: "#4dd0a1", unit: "mol" },
      N: { tex: "N", color: "#ffd166", unit: "" },
      NA: { tex: "N_A", color: "#58c4dd", unit: "mol^{-1}" },
    },
    given: { m: ["36", "g"], NA: ["6.022\\times10^{23}", "mol^{-1}"] },
    figure: { type: "WaterMoles" },
    steps: [
      { icon: "read", hold: 900, acts: [{ marks: 1 }] },
      { icon: "given", acts: [{ chips: ["m", "NA", "N"] }, { fig: { mol: 1 }, dur: 600 }] },
      { icon: "formula", hold: 1600, acts: [{ fig: { masses: 1 }, dur: 600 },
        { line: "[[M]] = <<mm: 2\\times{{h1:((M:1))}} + {{o:((M:16))}} >>", from: "none", figsrc: { h1: "mH1", o: "mO" }, slow: 1 },
        { line: "[[M]] = {{mm:18}}\\ \\mathrm{g\\,mol^{-1}}" },
        { derive: "M", value: "18", unit: "g\\,mol^{-1}", fromKey: "mm", fig: { val_M: "18" } }] },
      { icon: "formula", hold: 1600, acts: [{ fig: { heap: 1, val_m: "36" }, dur: 600 },
        { line: "[[n]] = \\dfrac{ [[m]] }{ [[M]] }", from: "none" },
        { line: "[[n]] = <<nn: \\dfrac{ [[m:36]] }{ [[M:18]] } >>", chips: ["m", "M"] },
        { fig: { split: 1 }, dur: 1200 },
        { line: "[[n]] = {{nn:2}}\\ \\mathrm{mol}" },
        { derive: "n", value: "2", unit: "mol", fromKey: "nn", fig: { val_n: "2" } }] },
      { icon: "substitute", hold: 1800, acts: [{ fig: { bags: 1 }, dur: 600 },
        { line: "[[N]] = [[n]]\\times[[NA]]", from: "none" },
        { line: "[[N]] = <<nN: [[n:2]]\\times[[NA:6.022\\times10^{23}]] >>", chips: ["n", "NA"] },
        { line: "[[N]] = {{nN:((N:1.2044\\times10^{24}))}}", result: 1 },
        { answer: "N", value: "1.2044\\times10^{24}", unit: "", fromKey: "nN", fig: { total: 1, val_N: "1.2044\\times10^{24}" } }] },
      { icon: "check", hold: 1800, acts: [
        { line: "\\dfrac{ [[N:1.2044\\times10^{24}]] }{ [[NA:6.022\\times10^{23}]] }\\times[[M:18]] = [[m:36]]\\ \\ \\checkmark", from: "none", chips: ["N", "NA", "M", "m"], result: 1 }] },
    ],
  },
];
