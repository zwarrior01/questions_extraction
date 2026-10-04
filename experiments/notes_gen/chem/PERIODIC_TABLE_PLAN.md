# Living Periodic Table: plan

Start here in a new session working on the periodic table.

**Goal:** an international-standard periodic table that anyone can understand: a student, a parent, or a teacher
anywhere. Every element gets:
- a **real photo** (the hybrid part);
- a **live atom drawn by code from that element's own data**, so its size, its grip on electrons, its pull in a
  bond, its magnetism and its colour all show its real properties;
- **labs** where students change things and watch what happens. Labs may be simplified, but never wrong.

Everything in Class 10–12 NCERT chemistry that concerns atoms and elements is covered, explained in layers from
"anyone" up to Class 12 (and "beyond" for the curious).

Written 2026-10-04 after reading the NCERT books the user uploaded (Downloads/kech1dd, kech2dd, lech1dd, lech2dd).

## Status (2026-10-04)

- **Phase 0 built.** `build_elements.py` → `frontend/notes/data/elements.json` and `data_report.md`.
  - 294 of 309 checks pass, 15 fail for an explained real reason, 0 unexplained.
  - NCERT values were read from page images into `ncert_data.py`, each with a book and page reference.
  - Sources are cached in `sources/`.
  - 21 decisions where sources disagree are stored in `meta.flags`, for example the misprinted Table 2.6 rows for Z 104–107.
- **Photos.** `fetch_photos.py` → `frontend/notes/data/elements/photos/` (99 WebP files, 1.7 MB).
  - 82 are the site's own photos, 9 are public domain or CC BY, and 8 are imitations.
  - 5 have a copyright holder named in the caption (Ac, Th, Pa, Cm, Rf). They are not used, and no copy is kept.
- **Phase 1 draft, waiting for approval.** `frontend/notes/element.html?el=Na` (+ `element.js`, `element.css`).
  - The text is `data/elements/text/Na.json`, the reference for Muse.
  - Tools are in `figures-chem.js`: `atom`, `ionization`, `size_compare`, `ion_pair`, each with `compute()`. They are registered in `figtools.js`.
  - Text rule: no digits in prose. Numbers come from `{{fact}}` placeholders, and equations are listed separately.
    `check_text.js Na` checks placeholders, stray digits, subshells, oxidation states and equation balance.
- **One atom engine (user's request, same day).** `QXFigures.chem.atom` in `figures-chem.js` is used by every tool.
  - **State:** an atom is a nucleus plus a list of individual electrons {n, l, m, spin}, built from the data
    configuration with Hund and Pauli.
  - **Removing an electron:** it comes from outside the noble-gas core first, highest n then highest l, so 4s goes
    before 3d and 6s, 5d, 4f go in that order. Where NCERT prints an ion differently (Th³⁺, Ce²⁺), the electrons settle
    to the book's arrangement.
  - **Derived, never set by hand:** charge, symbol, configuration, size, and the cost of the next electron.
  - **`electron_transfer`** replaces `ion_pair`. It moves real electrons one at a time, for any ionic pair, and ends in
    a bond phase: Coulomb pull arrows, field lines from + to −, and the bond length r₊ + r₋. A rock-salt crystal is
    drawn only where the data records the structure (NaCl).
  - **Tests:** `check_atoms.js` runs 1,428 checks covering all 118 elements, their ions, NCERT Tables 4.2, 4.7, 4.9
    and 4.10, and the transfers.
  - **Playground:** `atom-lab.html`.
  - **Data added:** Shannon effective ionic radii as the fallback after NCERT (93 elements now), and NCERT ion
    configurations.
- **Colour system (user-approved).** Electrons are coloured by subshell (s teal, p orange, d purple, f olive), and
  the table's s/p/d/f blocks will use the same colours. Shells are labelled K/L/M (n), with no colours. Cations are
  red, anions bright blue, neutral atoms ink; ions are bold with a ± badge.
- **Labelled transfers.** Every transfer says which shell and subshell each step involves, and why each size changes.
- **New tool `bond_energy`.** It plots energy against distance (Coulomb + Born, minimum at r₊ + r₋).
- **New tool `electron_sharing` (covalent).** It works for any two non-metals with ΔEN below 1.7.
  - Each atom's own unpaired electrons pair up between the nuclei until every atom has an octet (H: a duet).
  - C and Si are promoted first (2s → 2p).
  - Polar bonds show δ+ and δ−.
  - Double and triple bonds are supported (O₂, N₂). For O₂ it notes that the Lewis picture fails, because O₂ is
    magnetic.
  - Not done yet: CO₂-type molecules (multiple partners), octet exceptions (BF₃, PCl₅) and real 3-D shapes (VSEPR lab).
- **Agreed order:** sharing → table page and atom labs → Class 11 Ch 3 rows in the DB (no URL, no chunking yet) →
  Ch 3 notes built on the tools.
- **User rule:** no notes or Muse element text until the tools fully support the explanations.
- **Next:** the user approves or changes the Sodium card, then Phase 2 (Muse prompt v1 from Na.json, a small batch,
  review log). Known data gaps are listed in `data_report.md`. The main one is ionic radii: only 40 elements have
  them, and Phase 4 needs a full Shannon set.

## 0. Working rules (user, 2026-10-04)

1. **Tools first, not notes.**
   - Build the interactive tools, SVGs and labs that make the theory easy to understand.
   - Notes come later and use these tools, as in physics and biology.
2. **Every topic of Class 11 and 12 chemistry gets an interactive treatment:** fun, easy and efficient.
   - The periodic table and the atom come first.
   - The other chapters (solutions, kinetics, equilibrium, thermodynamics, organic, biomolecules) follow as chapter
     tool banks, the way physics has one bank per chapter.
3. **Class 9–10 rules come from the internet** (freely available), not from uploads. Use them for shells, valency,
   the reactivity series and so on, and check them against NCERT's wording.
4. **Muse writes the bulk text. Claude sets the standard and checks it.**
   - Claude writes **one element completely** (the reference). Muse writes the other elements following it.
   - Muse model: `muse-spark-1.3-contributor`, via `backend.services.llm_providers` and `model_registry`. Keep
     test calls tiny, and ask before batches.
   - Claude inspects every Muse batch: facts against the data file, tone, depth per layer, no fluff. Tighten the
     prompt until the output reaches the reference's professionalism. Keep the prompt versions and a short review
     log in `experiments/notes_gen/chem/`.
   - Muse only writes text. All numbers come from `elements.json`. Muse never invents values; code checks every
     number in its text against the data.
5. **Draft before full work.** Show the user a draft of each new kind of thing (first the reference element card)
   and get approval before scaling it to all elements or chapters.

---

## 1. Principles

1. **One engine, 118 elements, no hand-drawing.**
   - All atoms, orbitals, bonds and shapes are drawn by code from `elements.json`.
   - Adding or fixing an element is a data change, not drawing work.
2. **Every number has a source.**
   - Where NCERT gives a value, we use NCERT's value, so exam answers match the book.
   - Otherwise we use IUPAC, NIST or PubChem.
   - The card shows the source on hover.
3. **Honest models.**
   - Every view says which model it is ("Bohr model", "orbital picture").
   - A "true scale" toggle shows that the nucleus is about 1/100 000 of the atom.
   - Metaphors (meters, tug-of-war) are labelled as metaphors, never shown as physics.
4. **Layers for every concept:**
   - *In one line*: plain words, for anyone;
   - *See it*: an animation;
   - *Class 10 / 11 / 12*: NCERT terms and values;
   - *Why*: shielding, effective nuclear charge;
   - *Beyond*: university or IUPAC detail.
   The class switch only changes the depth. The data underneath stays the same.
5. **NCERT terms first, with the international names alongside.** For example: ionization **enthalpy**
   (= ionization energy), electron gain enthalpy (≈ −electron affinity).
6. **Labs:** simplified is OK, wrong is not.
   - Labs run on real rules and real data: E° series, ΔEN, valency, VSEPR, aufbau.
   - Reactions come only from a hand-checked list, with balanced equations checked by code.
   - No AI-invented chemistry at runtime.
7. **Reusable.** Every piece is a figure tool with `compute()` (see `figure-tools-for-llms`), so notes, questions,
   Muse and Luna can use the same atom.

---

## 2. What the books cover, and how each concept shows

Books read:
- Class 11 Part I: Ch 1–6.
- Class 11 Part II: Ch 7–9.
- Class 12 Part I: Ch 1–5.
- Class 12 Part II: Ch 6–10.
- Class 10 Ch 1–4 are already in the database.
- Not uploaded: Class 9 Ch 3–4 (Atoms and Molecules; Structure of the Atom). Class 10 builds on these (shells,
  valency). The user said to take Class 9–10 rules from the internet instead.

### A. Inside the atom (Class 11 Ch 2, Class 9)

| Concept | NCERT ref | How it shows |
|---|---|---|
| Electron, proton, neutron; Thomson, Millikan, Rutherford | 2.1–2.2, Figs 2.1–2.5 | "How we found out" story: gold-foil animation, oil drop |
| Atomic number, mass number, isotopes, isobars | 2.2.3–2.2.4 | nucleus built from the real counts; isotope switcher with abundance |
| Average atomic mass, mole | Ch 1 | weighted average built from the isotope bars |
| Light, photons, photoelectric effect, work function | 2.3, Table 2.2 | the metal card shows its work function; photon "kick" lab |
| Line spectra, Bohr model, H series (Lyman, Balmer…) | 2.3.3–2.4 | electron jumps → coloured line; each element's spectral fingerprint (NIST lines) |
| de Broglie, Heisenberg | 2.5 | short "why orbits fail" animation |
| Quantum numbers, subshells | 2.6.1 | click an electron → its n, l, mₗ, mₛ |
| Orbital shapes, nodes, probability | 2.6.2, Figs 2.12–2.15 | s/p/d (and f) clouds computed from real wavefunctions |
| Orbital energies, (n + l) rule | 2.6.3, Fig 2.16, Table 2.5 | energy ladder that changes with Z |
| Aufbau, Pauli, Hund | 2.6.4, Fig 2.17 | animated filling; "fill it yourself" game that checks the rules |
| Configurations and exceptions (Cr, Cu…) | 2.6.5–2.6.6, Table 2.6, Fig 2.18 | exception badge plus the exchange-energy explanation |

### B. Periodic table and trends (Class 11 Ch 3)

| Concept | NCERT ref | How it shows |
|---|---|---|
| History: triads, octaves, Mendeleev, Moseley | 3.2–3.3, Tables 3.1–3.3, Fig 3.1 | history mode: rebuild Mendeleev's table, predict eka-silicon |
| Modern periodic law, long form | 3.3, Fig 3.2 | the main table |
| IUPAC names for Z > 100 | 3.4, Tables 3.4–3.5 | name generator (120 → Unbinilium, Ubn) |
| Periods, groups and configuration | 3.5 | hover a row → the shell being filled |
| s, p, d, f blocks; metals, non-metals, metalloids | 3.6, Fig 3.3 | block and type colouring; zig-zag line |
| Atomic radius (covalent / metallic / van der Waals) | 3.7.1(a), Table 3.6, Fig 3.4 | **atom drawn to scale**; size lens over the table |
| Ionic radius, isoelectronic species | 3.7.1(b) | cation shrinks, anion grows; N³⁻…Al³⁺ line-up |
| Ionization enthalpy, 1st and successive; Be/B and N/O dips | 3.7.1(c), Figs 3.5–3.6 | **pull-off lab** with real values; big jump at the noble-gas core |
| Shielding, penetration, effective nuclear charge | 3.7.1(c) | "Why" view: Z_eff glow on each shell (Slater estimate, labelled) |
| Electron gain enthalpy (F vs Cl anomaly) | 3.7.1(d), Table 3.7 | **offer-an-electron lab**: energy out or in |
| Electronegativity | 3.7.1(e), Table 3.8 | **tug-of-war** over a shared pair |
| Valence and oxidation states; hydride and oxide formulas | 3.7.2, Table 3.9 | valence hands; formula builder |
| Anomalous second period, diagonal relationship | 3.7.2 | Li–Mg, Be–Al, B–Si linked arrows |
| Reactivity, oxides basic → amphoteric → acidic | 3.7.3, Fig 3.7 | reactivity lens; oxide-nature colouring |

### C. Atoms meet: bonding (Class 11 Ch 4, Class 10 Ch 3–4, Class 11 Ch 5)

| Concept | NCERT ref | How it shows |
|---|---|---|
| Octet, Lewis dots, formal charge, octet exceptions | 4.1, Table 4.1 | Lewis view of any atom; bond builder |
| Ionic bond, lattice enthalpy, Born–Haber | 4.2, Ch 5 Fig 5.9 | Na → Cl transfer animation; energy cycle drawn from data |
| Bond length, angle, enthalpy, order; covalent vs van der Waals radii | 4.3, Tables 4.2–4.4, Fig 4.2 | two atoms overlap to the real bond length |
| Resonance | 4.3.5, Figs 4.3–4.5 | O₃, CO₃²⁻ flip between forms |
| Polarity, dipole moment | 4.3.6, Table 4.5 | δ+ δ− and a dipole arrow from ΔEN |
| VSEPR shapes | 4.4, Tables 4.6–4.8, Fig 4.6 | **shape lab**: 3D, rotatable, real angles |
| Overlap, σ and π bonds | 4.5, Figs 4.9, 4.15–4.16 | orbitals merging |
| Hybridisation sp … sp³d² | 4.6, Figs 4.10–4.18 | mixing animation; PCl₅, SF₆ |
| Molecular orbital theory, bond order, O₂ magnetism | 4.7–4.8, Figs 4.19–4.21 | **MO lab** for any second-period diatomic |
| Hydrogen bonding | 4.9 | H₂O / HF chains |
| Metallic bonding, carbon catenation, allotropes | Class 10 Ch 3–4 | sea of electrons; diamond, graphite, fullerene |

### D. Electron transfer: redox and electrochemistry (Class 10 Ch 1, 3; Class 11 Ch 7; Class 12 Ch 2)

| Concept | NCERT ref | How it shows |
|---|---|---|
| Reactivity series, displacement | Class 10 Ch 3; Figs 7.1–7.2 | **displacement lab** (Zn in Cu²⁺, Cu in Ag⁺), decided by E° |
| Oxidation number | 7.3 | numbers shown on every atom in a reaction |
| Standard electrode potentials, SHE, Daniell cell | Table 7.1, Ch 2 Table 2.1, Figs 2.1, 2.3 | E° ladder; cell builder from any two metals |
| Corrosion | Ch 2 Fig 2.13 | iron rusting animation |

### E. d and f block (Class 12 Ch 4)

| Concept | NCERT ref | How it shows |
|---|---|---|
| Configurations, melting points, radii | Tables 4.1–4.2, Figs 4.1, 4.3 | trend lenses |
| Ionization, oxidation states, E° | Tables 4.3–4.4, Fig 4.4 | oxidation-state ladder per metal |
| Magnetic moment (spin-only) | 4.3.9, Table 4.7 | unpaired arrows; μ = √(n(n+2)) worked out live; magnet lab |
| Coloured ions | Table 4.8, Fig 4.5 | ion colour swatch from data |
| Complexes, catalysis, interstitial compounds, alloys | 4.3.10–4.3.14 | short visual cards |
| Lanthanoid and actinoid contraction | 4.5–4.6, Fig 4.6, Tables 4.9–4.11 | shrinking atoms along the series |

### F. The metal as a centre: coordination (Class 12 Ch 5)

| Concept | NCERT ref | How it shows |
|---|---|---|
| Ligands, coordination number, geometries | 5.2, Fig 5.1 | 3D shapes around the metal atom |
| Isomers | 5.4, Figs 5.2–5.6 | rotate and compare cis/trans, d/l |
| VBT hybridisation | Table 5.2 | orbital boxes of the metal |
| Crystal field splitting, high/low spin, colour | 5.5.4–5.5.5, Figs 5.8–5.12, Table 5.3 | **crystal-field lab**: ligand strength → splitting → colour seen |

### G. The real substance (photos and data)

Appearance photo, state at room temperature, mp/bp, density, structure/allotropes, conductivity, occurrence, uses,
discovery year, name origin, radioactivity and safety, enthalpy of atomisation (Table 4.4), standard state
(ΔfH = 0, Ch 5).

**Zoom (the hybrid idea):** photo → how its atoms are packed → one atom → electrons.

### Not about elements (skip or link only)

Solutions, kinetics, most of equilibrium, organic chemistry beyond carbon's bonding (Class 11 Ch 8–9 and Class 12
Ch 6–10 link to the carbon card), biomolecules.

---

## 3. How the atom "behaves" from its own data

One `atom` engine. Each behaviour reads a field, so all 118 elements behave correctly with no per-element code.

| Behaviour | Data field | What the student sees |
|---|---|---|
| Size | atomic / ionic radius | drawn to one common scale; compare any two side by side |
| Grip on electrons | IE₁, IE₂, … | pull-off energy meter; how hard the next electron is to remove |
| Appetite for electrons | electron gain enthalpy | an offered electron is taken (energy out) or refused (energy needed) |
| Pull in a bond | Pauling EN | where the shared pair sits; δ charges |
| Hands | valence electrons, oxidation states | Lewis dots; how many bonds or which ions |
| Magnetism | unpaired electrons | spin arrows; drawn into a magnet field if paramagnetic |
| Colour | ion colours, spectral lines | swatch; emission fingerprint |
| Reactivity | E°, group trends | how strongly it reacts in the labs |
| Why | Z_eff, shielding | glow strength per shell |

---

## 4. Labs (simplified, never wrong)

1. **Atom builder:** add or remove protons, neutrons and electrons → element, ion charge, isotope, stable or not.
2. **Ionization / electron-gain lab:** real successive IEs; the jump explains valency.
3. **Size lab:** atoms and ions to scale; isoelectronic line-up.
4. **Tug-of-war / bond lab:** any two elements → ionic, polar or covalent (ΔEN), formula (valency), Lewis structure.
5. **Shape lab (VSEPR):** central atom + bonded atoms + lone pairs → 3D shape and angle.
6. **Orbital lab:** fill electrons yourself; Pauli, Hund and aufbau are checked.
7. **MO lab:** second-period diatomics → diagram, bond order, magnetism.
8. **Displacement / cell lab:** metal + salt solution or two electrodes → yes/no from E°, E°cell.
9. **Crystal-field lab:** metal ion + ligand → splitting, spin, colour.
10. **Trend explorer:** any property as table heatmap, "skyline" bars, and graph against Z.
11. **History lab:** Mendeleev's gaps and predictions; the name generator.

---

## 5. Data: `elements.json`

Every field carries `{value, source}`.

| Field group | Source (first choice → fallback) |
|---|---|
| Z, symbol, name, IUPAC temporary names | NCERT Tables 3.4–3.5, IUPAC |
| Molar mass | NCERT appendix (kech1a1 / lech1a1 Appendix I) → IUPAC standard atomic weights |
| Isotopes, abundances | NIST "Atomic Weights and Isotopic Compositions" (US government, free) |
| Group, period, block, metal / non-metal / metalloid | NCERT Figs 3.2–3.3 (NCERT puts La/Ac in group 3; show the IUPAC Lu/Lr debate under "Beyond") |
| Electron configuration | NCERT Table 2.6 → PubChem (normalise its odd order) |
| Radii (covalent, metallic, van der Waals, ionic) | NCERT Tables 3.6, 4.4, 4.9, Fig 4.3 → one published consistent set for full coverage |
| IE₁…IEₙ | NCERT Figs 3.5–3.6, Table 4.2 → NIST ASD |
| Electron gain enthalpy | NCERT Table 3.7 → published values |
| Electronegativity (Pauling) | NCERT Table 3.8 → PubChem |
| Oxidation states | NCERT Tables 3.9, 4.3, 4.11 → PubChem |
| E° | NCERT Table 7.1 / Ch 2 Table 2.1 / appendix E° list |
| Magnetic moments, ion colours | NCERT Tables 4.7–4.8 |
| Enthalpy of atomisation, ΔfH | NCERT Table 4.4, kech1a1 Appendix V |
| mp, bp, density, state, discovery year | PubChem `rest/pug/periodictable/JSON` |
| Spectral lines | NIST ASD (strong visible lines) |
| Work function | NCERT Table 2.2 |
| Photos + credits | see §6 |
| Text (one-liner, uses, occurrence, safety) | written by Claude/Muse, checked against the book |

**Reading NCERT tables:** PDF text extraction drops columns and letters (e.g. kech103 headings). Render the pages
as images and read the tables from the images. kech202 text is letter-shifted on 37 of 39 pages (shift −3 to
decode).

**Code checks:**
- aufbau + exception list reproduces every NCERT configuration;
- the count of unpaired electrons gives NCERT's magnetic moments;
- the IE jump sits at the group's valence;
- trend exceptions match the book's (Be/B, N/O, Cl > F);
- every reaction balances.

---

## 6. Photos

- **84 elements:** images-of-elements.com, CC BY 3.0, credit = link to the element page.
  ~800 px copies are on Wikimedia Commons, "Category:Works from images-of-elements.com". Store as WebP at about
  480 px, ~40 KB each, lazy-loaded.
- **13 external** (Tc, Rf, Ac, Th, Pa, Np, Pu, Am, Cm, Bk, Cf, Es, Fm): check each licence; many are US DOE public
  domain.
- **8 imitations** (Po, At, Rn, Fr, Pm, Md, No, Lr) and **14 with none** (105–118): never shown as real. Use a
  drawn card saying why (too radioactive, or only a few atoms ever made) with the live atom.
- Extra "where it's used" photos (gold coin, connector) where the licence allows.
- Reaction photos for the curated reactions (Na in water etc.) from openly licensed sources only.

---

## 7. Build: files and tools

- `frontend/notes/data/elements.json`: the data.
- `frontend/notes/figures-chem.js`: figure tools with `compute()`.
  - Tools: `atom`, `orbital`, `orbital_fill`, `ionization`, `ion_sizes`, `bond_pair`, `lewis`, `vsepr`,
    `hybrid`, `mo_diagram`, `trend_map`, `trend_plot` (reuses `plotSpec`), `e_series`, `cell`,
    `cf_splitting`, `spectrum`.
- `frontend/notes/periodic-table.html`: the page, phone-first.
- `experiments/notes_gen/chem/`: build scripts (`build_elements.py`, `fetch_photos.py`, checks) and this plan.
- Chemistry figure banks, as for physics: every NCERT figure listed in §2 rebuilt with these tools, so notes and
  questions use them.

---

## 8. Quality bar ("international")

- Side by side with every NCERT figure in §2 (render the PDF page; compare as for physics).
- Accessibility:
  - colour-blind-safe palettes for every lens;
  - keyboard navigation;
  - text descriptions for screen readers;
  - "reduce motion" respected.
- Speed: works on a cheap Android phone; SVG for atoms, small WebP photos, cache for offline use.
- Language: all text in string files (English first; Hindi later via the existing pipeline).
- A credits page listing every photo and data source.

---

## 9. Phases

| Phase | What | You see |
|---|---|---|
| 0 | Read the NCERT tables from page images; build `elements.json` with sources and code checks; fetch and credit photos | data report: 118 elements, every check passing or explained |
| 1 | **Reference element (draft)**: Claude writes and builds Sodium completely (with Chlorine as its partner in the ionic-bond view). This sets the look, the depth and the writing standard, as Golgi 8.6 did for biology. | one finished card to approve |
| 2 | Muse writes the other 117 elements' text from the Sodium reference; Claude reviews each batch and tightens the prompt; table page, atom engine views (Bohr, shells, subshells, orbital boxes), property lenses and graphs | working table |
| 3 | Inside the atom: orbitals, quantum numbers, filling game, spectra, history models | |
| 4 | Property labs: ionization, electron gain, sizes and ions, Z_eff "why", tug-of-war | |
| 5 | Bonding: Lewis, ionic/covalent, VSEPR, hybridisation, MO, H-bond, Born–Haber | |
| 6 | Redox and electrochemistry: E° ladder, displacement and cell labs, corrosion | |
| 7 | d/f block and coordination: magnetism, colours, contraction, crystal field | |
| 8 | International polish: layers text, accessibility, translation hooks, credits, performance | |
| 9+ | Tool banks for every other Class 11–12 chemistry chapter (one draft topic first per chapter), then notes that use them | |

Each phase also adds figure tools that the notes and questions can use straight away. Do each phase in a fresh
session (long sessions re-read a lot of cached context).
