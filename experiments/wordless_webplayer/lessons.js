// Lessons as DATA. Each narration line (LINES[id][i], from build.py) gets a list of beats: [cue words, action, action...].
// A beat fires when the voice reaches its cue word. Actions:
//   {fig: {...state}, dur}  move the figure (every linked part follows)     {drop: dur}  stone falls (Torricelli)
//   {q: 1} question card    {stage: k} Read/Given/Idea/Work/Check strip      {given: 1} Given table    {gnote: "..."}
//   {idea: tex | text}      {work: tex, note: [...], color, box}             {text: "...", color} a sentence row
//   {card: "...", color}    {terms: 1} meaning of each Bernoulli term        {bars: 1} energy bars
//   {answer: "..."}         {full: 1} light the whole working
"use strict";

const LESSONS = [
  {
    id: "bernoulli", title: "Bernoulli's equation", chip: "Derivation", kind: "derive", figure: "BernoulliPipe",
    blurb: "Work done by pressure + energy of a moving slab of fluid",
    beats: [
      [["Take an incompressible", { fig: { flow: 1 }, dur: 0.6 }], ["region one", { fig: { labels1: 1 }, dur: 0.5 }],
       ["at height h one", { fig: { heights: 1 }, dur: 0.5 }], ["On the right", { fig: { labels2: 1 }, dur: 0.5 }]],
      [["Follow the fluid", { fig: { flow: 0, element: 1 }, dur: 0.6 }], ["its back end moves", { fig: { t: 1 }, dur: 2.4 }],
       ["By continuity", { fig: { slabs: 1 }, dur: 0.5 },
        { work: "A_1 v_1\\,\\Delta t = \\Delta V = A_2 v_2\\,\\Delta t", note: ["continuity: the same volume passes every section"] }]],
      [["The fluid between C and D", { fig: { mid: 1 }, dur: 0.6 }],
       ["as if the slab B C", { card: "Net effect: the slab BC has moved to DE, changing its speed (v₁ → v₂) and its height (h₁ → h₂).", color: "yellow" }]],
      [["The fluid behind pushes", { fig: { forces: 1, mid: 0 }, dur: 0.5 }],
       ["That work is P one delta V", { work: "W_1 = (P_1A_1)(v_1\\Delta t) = P_1\\,\\Delta V", note: ["work = force × distance, along the motion"] }],
       ["The fluid ahead pushes back", { work: "W_2 = (P_2A_2)(v_2\\Delta t) = P_2\\,\\Delta V", note: ["this push is against the motion: it takes work away"] }],
       ["So the net work", { work: "W_{\\text{net}} = W_1 - W_2 = (P_1 - P_2)\\,\\Delta V", color: "yellow" }]],
      [["whose mass is rho delta V", { work: "\\Delta m = \\rho\\,\\Delta V", note: ["mass of the moving slab"] }],
       ["kinetic energy changes", { work: "\\Delta K = \\tfrac12(\\rho\\,\\Delta V)(v_2^2 - v_1^2)", note: ["kinetic energy change of the slab"] }],
       ["potential energy changes", { work: "\\Delta U = (\\rho\\,\\Delta V)\\,g\\,(h_2 - h_1)", note: ["potential energy change"] }]],
      [["net work equals", { work: "\\begin{aligned}(P_1-P_2)\\Delta V &= \\tfrac12\\rho\\,\\Delta V(v_2^2-v_1^2)\\\\ &\\quad + \\rho\\,\\Delta V\\,g(h_2-h_1)\\end{aligned}", note: ["work–energy theorem: W_net = ΔK + ΔU"] }],
       ["divide every term", { work: "P_1-P_2 = \\tfrac12\\rho(v_2^2-v_1^2) + \\rho g(h_2-h_1)", note: ["divide every term by ΔV"] }]],
      [["Collect everything", { work: "P_1 + \\tfrac12\\rho v_1^2 + \\rho g h_1 = P_2 + \\tfrac12\\rho v_2^2 + \\rho g h_2", note: ["all the 1 terms on the left, all the 2 terms on the right"] }],
       ["stays the same", { work: "P + \\tfrac12\\rho v^2 + \\rho g h = \\text{constant}", color: "yellow", box: 1, note: ["along a streamline"] }],
       ["This is Bernoulli's equation", { fig: { element: 0, slabs: 0, forces: 0, flow: 1 }, dur: 0.6 }]],
      [["In words", { terms: 1 }], ["Where the fluid speeds up", { bars: 1 }]],
    ],
    explore: {
      intro: "Change the pipe and watch Bernoulli balance the books. Water, P₁ = 30 kPa above atmospheric at section 1.",
      sliders: [
        { key: "ratio", label: "width of the narrow part (× wide part)", min: 0.45, max: 1.0, step: 0.01, fmt: (v) => v.toFixed(2) },
        { key: "rise", label: "rise of the narrow part", min: 0, max: 200, step: 5, fmt: (v) => (v / 100).toFixed(2) + " m" },
        { key: "v1", label: "speed in the wide part v₁", min: 0.5, max: 4, step: 0.1, fmt: (v) => v.toFixed(1) + " m/s" },
      ],
    },
  },
  {
    id: "torricelli", title: "Speed of efflux: Torricelli's law", chip: "Derivation", kind: "derive", figure: "TorricelliTank",
    blurb: "Bernoulli between the hole and the top surface",
    beats: [
      [["A big tank", { fig: { tank: 1 }, dur: 0.3 }], ["a small hole in its side", { fig: { jet: 1 }, dur: 1.2 }],
       ["a depth h", { fig: { hmark: 1 }, dur: 0.5 }], ["at pressure P", { fig: { press: 1 }, dur: 0.5 }]],
      [["the top surface hardly moves", { fig: { points: 1 }, dur: 0.5 },
        { work: "v_2 = \\dfrac{A_1}{A_2}\\,v_1 \\approx 0", note: ["continuity; the tank is much wider than the hole (A₂ ≫ A₁)"] }],
       ["apply Bernoulli's equation", { work: "P_a + \\tfrac12\\rho v_1^2 + \\rho g y_1 = P + \\rho g y_2", note: ["Bernoulli between the hole (1) and the top surface (2)"] }]],
      [["Move the atmospheric pressure", { work: "\\tfrac12\\rho v_1^2 = (P-P_a) + \\rho g(y_2-y_1) = (P-P_a) + \\rho g h", note: ["subtract Pₐ and ρgy₁ from both sides; y₂ − y₁ = h"] }],
       ["take the square root", { work: "v_1 = \\sqrt{2gh + \\dfrac{2(P-P_a)}{\\rho}}", color: "yellow", note: ["multiply by 2/ρ, then take the square root"] }]],
      [["open to the air", { fig: { press: 0 }, dur: 0.4 }, { work: "P = P_a\\;\\Rightarrow\\; v_1 = \\sqrt{2gh}", color: "yellow", box: 1, note: ["Torricelli's law"] }],
       ["fallen freely", { fig: { ball: 1 }, dur: 0.3 }, { drop: 1.3 }],
       ["very high pressure", { fig: { press: 1, dP: 150 }, dur: 1.5 }, { work: "P \\gg P_a:\\quad v_1 \\approx \\sqrt{2(P-P_a)/\\rho}", note: ["the pressure term wins: rocket propulsion"] }]],
    ],
    explore: {
      intro: "Drag the depth and the gas pressure above the water. The jet follows v = √(2gh + 2(P − Pₐ)/ρ).",
      sliders: [
        { key: "depth", label: "depth of the hole h", min: 40, max: 300, step: 5, fmt: (v) => (v / 100).toFixed(2) + " m" },
        { key: "dP", label: "extra gas pressure P − Pₐ (as metres of water)", min: 0, max: 250, step: 5, fmt: (v) => (v / 100).toFixed(2) + " m" },
      ],
    },
  },
  {
    id: "syringes", title: "Example 9.5: two syringes", chip: "Example 9.5", kind: "problem", figure: "Syringes",
    blurb: "Pascal's law: force multiplied, distance divided",
    question: "Two syringes of different cross-sections (without needles) filled with water are connected with a tightly fitted rubber tube filled with water. Diameters of the smaller piston and larger piston are 1.0 cm and 3.0 cm respectively. (a) Find the force exerted on the larger piston when a force of 10 N is applied to the smaller piston. (b) If the smaller piston is pushed in through 6.0 cm, how much does the larger piston move out?",
    given: [["d_1 = 1.0\\ \\mathrm{cm}", "r_1 = 0.5\\times10^{-2}\\ \\mathrm{m}"], ["d_2 = 3.0\\ \\mathrm{cm}", "r_2 = 1.5\\times10^{-2}\\ \\mathrm{m}"],
            ["F_1 = 10\\ \\mathrm{N}", null], ["L_1 = 6.0\\ \\mathrm{cm}", null]],
    find: "F_2,\\ L_2",
    beats: [
      [["Example nine point five", { stage: 0 }, { q: 1 }], ["rubber tube", { fig: { show: 1 }, dur: 0.3 }], ["diameters", { fig: { dlabels: 1 }, dur: 0.4 }],
       ["ten newtons", { fig: { force: 1 }, dur: 0.4 }], ["six centimetres", { fig: { x1: 60, shade: 1, travel: 1 }, dur: 2.2 }]],
      [["Write down the data", { stage: 1 }, { given: 1 }], ["half the diameter", { gnote: "radius = diameter ÷ 2" }]],
      [["Both parts", { stage: 2 }], ["Part a", { idea: "(a)\\ \\text{same pressure: } F_2 = F_1\\,\\dfrac{A_2}{A_1}" }],
       ["Part b", { idea: "(b)\\ \\text{same volume: } L_2 = L_1\\,\\dfrac{A_1}{A_2}" }]],
      [["First the ratio", { stage: 3 }, { work: "\\dfrac{A_2}{A_1} = \\dfrac{\\pi r_2^2}{\\pi r_1^2} = \\Big(\\dfrac{r_2}{r_1}\\Big)^2", note: ["π cancels"] }],
       ["three squared is nine", { work: "= \\Big(\\dfrac{1.5}{0.5}\\Big)^2 = 3^2 = 9", note: ["1.5 ÷ 0.5 = 3; the 10⁻² cancels too", "(or straight from the diameters: (3 / 1)² = 9)"] }]],
      [["nine times the force", { work: "(a)\\ F_2 = F_1\\times\\dfrac{A_2}{A_1} = 10\\times 9 = 90\\ \\mathrm{N}", color: "yellow", note: ["force multiplied by 9"] }],
       ["one ninth of the distance", { work: "(b)\\ L_2 = L_1\\times\\dfrac{A_1}{A_2} = \\dfrac{6.0}{9}\\ \\mathrm{cm}", note: ["distance divided by 9"] }],
       ["point six seven", { work: "= 0.67\\ \\mathrm{cm}", color: "yellow", note: ["6 ÷ 9 = 0.667"] }]],
      [["Check with work", { stage: 4 }, { answer: "(a) F₂ = 90 N    (b) L₂ ≈ 0.67 cm" },
        { text: "check: 10 N × 6 cm = 60 N cm;  90 N × 0.67 cm ≈ 60 N cm ✓", color: "green" }],
       ["The energy matches", { full: 1 }]],
    ],
    explore: {
      intro: "Change the big syringe and the push. F₁ = 10 N and L₁ = 6.0 cm stay fixed.",
      sliders: [
        { key: "d2", label: "big diameter d₂ (small one is 1.0 cm)", min: 40, max: 140, step: 1, fmt: (v) => (v / 34).toFixed(2) + " cm" },
        { key: "x1", label: "push on the small piston", min: 0, max: 160, step: 1, fmt: (v) => (v / 10).toFixed(1) + " cm" },
      ],
    },
  },
  {
    id: "boeing", title: "Example 9.7: lifting a Boeing", chip: "Example 9.7", kind: "problem", figure: "Wing",
    blurb: "Lift from a pressure difference; Bernoulli across a wing",
    question: "A fully loaded Boeing aircraft has a mass of 3.3 × 10⁵ kg. Its total wing area is 500 m². It is in level flight with a speed of 960 km/h. (a) Estimate the pressure difference between the lower and upper surfaces of the wings. (b) Estimate the fractional increase in the speed of the air on the upper surface of the wing relative to the lower surface. [The density of air is ρ = 1.2 kg m⁻³]",
    given: [["m = 3.3\\times10^5\\ \\mathrm{kg}", null], ["A = 500\\ \\mathrm{m^2}", null], ["v = 960\\ \\mathrm{km/h}", "266.7\\ \\mathrm{m\\,s^{-1}} \\approx 267\\ \\mathrm{m\\,s^{-1}}"],
            ["\\rho = 1.2\\ \\mathrm{kg\\,m^{-3}}", null], ["g = 9.8\\ \\mathrm{m\\,s^{-2}}", null]],
    find: "\\Delta P,\\ \\dfrac{v_2 - v_1}{v_{av}}",
    beats: [
      [["Example nine point seven", { stage: 0 }, { q: 1 }], ["fully loaded Boeing", { fig: { flow: 1 }, dur: 0.6 }],
       ["pressure difference", { fig: { press: 1 }, dur: 0.5 }], ["how much faster", { fig: { speeds: 1 }, dur: 0.5 }]],
      [["Convert the speed", { stage: 1 }, { given: 1 }], ["divide by three point six", { gnote: "÷ 3.6, because 1 km/h = 1000 m ÷ 3600 s" }]],
      [["Part a", { stage: 2 }, { fig: { forces: 1 }, dur: 0.5 }, { idea: "(a)\\ \\text{level flight: lift = weight} \\Rightarrow \\Delta P\\,A = mg" }],
       ["Part b", { idea: "(b)\\ \\text{Bernoulli across the wing: } \\Delta P = \\tfrac12\\rho(v_2^2 - v_1^2)" }]],
      [["First the weight", { stage: 3 }, { work: "mg = 3.3\\times10^5\\times 9.8 = 32.34\\times10^5\\ \\mathrm{N}", note: ["3.3 × 9.8 = 32.34"] }],
       ["divide by the wing area", { work: "\\Delta P = \\dfrac{mg}{A} = \\dfrac{32.34\\times10^5}{500}\\ \\mathrm{Pa}" }],
       ["six and a half thousand", { work: "= 0.06468\\times10^5 = 6468\\ \\mathrm{Pa} \\approx 6.5\\times10^3\\ \\mathrm{Pa}", color: "yellow", note: ["32.34 ÷ 500 = 0.06468", "× 10⁵: move the point five places right"] }]],
      [["difference of two squares", { work: "\\Delta P = \\tfrac12\\rho(v_2^2-v_1^2) = \\tfrac12\\rho\\,(v_2-v_1)(v_2+v_1)", note: ["a² − b² = (a − b)(a + b)"] }],
       ["twice the average speed", { work: "v_2+v_1 = 2v_{av}\\;\\Rightarrow\\;\\Delta P = \\rho\\,(v_2-v_1)\\,v_{av}", note: ["v_av = (v₁ + v₂)/2; the ½ and the 2 cancel"] }],
       ["Dividing by rho", { work: "\\dfrac{v_2-v_1}{v_{av}} = \\dfrac{\\Delta P}{\\rho\\,v_{av}^2}", note: ["divide both sides by ρ v_av²"] }]],
      [["Square the average speed", { work: "v_{av}^2 = 267^2 = 71289", note: ["267 × 267 = 71289"] }],
       ["multiply by the density", { work: "\\rho\\,v_{av}^2 = 1.2\\times 71289 = 85547" }],
       ["divide the pressure difference", { work: "\\dfrac{v_2-v_1}{v_{av}} = \\dfrac{6468}{85547} \\approx 0.076 \\approx 0.08", color: "yellow", note: ["6468 ÷ 85547 = 0.0756"] }]],
      [["only about eight percent", { stage: 4 }, { answer: "(a) ΔP ≈ 6.5 × 10³ Pa    (b) about 8 % faster on top" }],
       ["a few percent of atmospheric", { text: "check: 6.5 × 10³ Pa is only about 6 % of atmospheric pressure (1.01 × 10⁵ Pa), yet over 500 m² it holds up 330 tonnes", color: "green" }],
       ["three hundred and thirty tonnes", { full: 1 }]],
    ],
    explore: {
      intro: "Load the plane and change its speed. Lift must equal weight: ΔP = mg / A, and the air on top must be faster by ΔP / (ρ v²).",
      sliders: [
        { key: "mass", label: "mass", min: 1.0e5, max: 4.0e5, step: 0.1e5, fmt: (v) => (v / 1e5).toFixed(1) + " × 10⁵ kg" },
        { key: "speed", label: "flight speed", min: 500, max: 1000, step: 10, fmt: (v) => v.toFixed(0) + " km/h" },
      ],
    },
  },
];
