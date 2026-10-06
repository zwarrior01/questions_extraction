# Chemistry 11, Chapter 1 "Some Basic Concepts of Chemistry": figure tools plan

Start a new session with:

> Read `experiments/notes_gen/CH1_FIGURE_PLAN.md` and do it. Work on branch `claude/friendly-pascal-pc8m9o`
> (or the branch the session gives you, started from it). Build the tools in the order listed, in sequence; commit
> and push each tool after its checks pass, then go on to the next. Ask me before anything that costs money.
> Option A for Fig 1.11.

## Context

- Chapter: Class 11 Chemistry, subject "Chemistry 1", chapter 1, chapter_id `63b0bfb0-3056-4f6a-99e3-8899694055ee`.
- Figures (16): `backend/data/textbook_figures/63b0bfb0-3056-4f6a-99e3-8899694055ee.json` (label, caption,
  inner_labels, page, section_number, topic_id, image_url). Sections and topics are already fixed there: use them,
  do not work them out again. Open every `image_url` (public bucket) and look at the crop before drawing.
- The book's text around each figure: `public.textbook_chunks` (columns `chunk_text`, `figures`, `section_number`,
  `subtopic_id`), read-only, e.g.
  `select page_start, figures, chunk_text from textbook_chunks where chapter_id = '63b0bfb0-…' and page_start between 4 and 6`.
- Chapter 2 ("Structure of Atom") was done the same way. Read its result first: the bank builder
  `experiments/notes_gen/banks/chem11_ch2_textbook.py`, the tools in `frontend/notes/figures-chem.js` (header lists
  them) and `frontend/notes/figures-phys.js` (header, "Class 11 Chemistry, Structure of Atom"), and the checks.

## What exists (reuse, do not rebuild)

- `frontend/notes/figures.js`: core (register, renderLive / wireLive with sliders, Play (`animate`), and taps
  (`act(params, action)` on parts drawn with `data-act`), named slider values), `panels`, `table`, `graph`,
  `portrait` (public-domain photos with credit), and `QXFigures.sci` (CODATA constants, wavelength colours, Planck,
  hydrogen wave functions).
- `frontend/notes/figures-chem.js`: the atom engine (`QXFigures.chem.atom`, real configurations from
  `data/elements.json`, radii, molar masses), tools `atom` (incl. Thomson view), `orbital_boxes`, `filling_order`,
  `energy_levels`, `line_spectrum`, `radial_plot`, `orbital_3d`, `electron_transfer` (has an NaCl crystal view:
  `renderCrystal`), `electron_sharing`, `size_compare`, `ionization`, `bond_energy`.
- `frontend/notes/figures-phys.js`: physics tools incl. shared apparatus parts `APP` (shaded glass, metal, cells,
  ammeter), `parallax_reading`, `vernier_caliper`, `screw_gauge`, `em_spectrum`, `blackbody`, …
- Checks: `node experiments/notes_gen/chem/check_atoms.js`, `node experiments/notes_gen/chem/check_sci.js`,
  `node experiments/notes_gen/check_phys_ch2.js` (add a `check_phys_ch1.js` or extend), and every bank:
  `node experiments/notes_gen/figtools.js checkbank frontend/notes/data/figures/<file>.json` (all must be `errors: []`).
- Visual check (needs `npm i -D playwright`; on Windows set `QX_BROWSER=msedge` to use the installed Edge):
  `node experiments/notes_gen/fig_compare.js spec.json outDir` draws a tool beside the book crop,
  Play frames (`frames`), or a live figure with slider/tap steps (`live`) and prints the readout. Look at every PNG.

## The tools to build, in order

| # | Figure | Tool | New / reuse | Understanding mode ("why") | Reused later |
|---|---|---|---|---|---|
| 1 | 1.2 Classification of matter | `concept_tree` (figures.js, generic) | NEW | tap a box for examples; a "sort this substance" tap quiz | any classification chart |
| 2 | 1.1 Solid, liquid, gas | `particles` (chem) | NEW | temperature slider: vibrate → slide → fly apart; spacing and motion | Ch 5 States of Matter |
| 3 | 1.3 Atoms and molecules; 1.4 H₂O and CO₂ | `molecule` (chem) | NEW: space-filling balls sized by real radii, CPK-like colours by element | Play: atoms join into molecules; real bond angles 104.5° and 180° | Ch 4 bonding, organic |
| 4 | 1.9 Gay-Lussac's volumes | `gas_volumes` (chem) | NEW (uses `molecule`) | molecules in boxes: 2 H₂ + O₂ → 2 H₂O, so 2 + 1 volumes → 2 (Avogadro: equal volumes, equal numbers) | Ch 5 |
| 5 | 1.8 Thermometers | `thermometers` (phys) | NEW | one temperature slider moves K, °C, °F together (K = °C + 273.15, °F = 9/5 °C + 32) | Physics thermal properties |
| 6 | 1.6 Volume units | `volume_units` (phys) | NEW: 10 × 10 × 10 cube | slider: 1 cm³ = 1 mL; 1000 cm³ = 1 dm³ = 1 L | Physics Ch 1 |
| 7 | 1.7 Volume measuring devices | `glassware` (phys) | NEW: burette, pipette, graduated cylinder, volumetric flask (shaded glass) | read the meniscus at eye level (link to `parallax_reading`) | titration |
| 8 | 1.5 Analytical balance | `balance` (phys) | NEW, shaded apparatus with the book's labels | add mass; pointer and rider; reads to 0.0001 g | practicals |
| 9 | 1.11 One mole of substances | `mole_samples` (chem) | NEW (Option A) | pick substances: mass = molar mass from `elements.json`, volume from density, 6.022 × 10²³ particles each | Ch 1 problems, Ch 6 |
| 10 | 1.10 NaCl packing | `electron_transfer` crystal view (or a thin `crystal` wrapper) | REUSE | turn it; each ion has 6 nearest neighbours | Ch 4, Class 12 Solid State |
| 11 | Portraits: Lavoisier (p 14), Proust, Gay-Lussac, Avogadro (p 15), Dalton (p 16) | `portrait` | REUSE: add entries | — | — |
| 12 | Bank | `experiments/notes_gen/banks/chem11_ch1_textbook.py` | NEW, copy chem11_ch2 | — | — |

Portraits: Wikimedia Commons, public domain only. Check each licence through the API (`prop=imageinfo&iiprop=extmetadata`),
record it in `experiments/notes_gen/chem/sources/portraits_ch1.json` (as `portraits_ch2.json`), save 500 px thumbnails
from `https://upload.wikimedia.org/wikipedia/commons/thumb/<a>/<ab>/<File>/500px-<File>` (full-size originals answer
429; pause between downloads) to `frontend/notes/data/portraits/<key>.jpg`, add the keys to `PORTRAITS` in figures.js.
The book prints Dalton as (1776–1884): he died in 1844; the portrait shows 1766–1844 (Commons/standard dates) and a
note in the bank caption.

Bank: same as chem11_ch2: captions, sections, topic ids and pages from the textbook_figures JSON; ids
`chem11-01-<…>`; then refresh `frontend/notes/data/figures/index.json`. `figure_bank.py <chapter>` needs the
`supabase` Python package; if it is missing, read the chapter's name/class/subject read-only (Supabase connector) and
call `figure_bank.build` / `write_index` with `chapter_meta` replaced, as done for Ch 2.

## Rules (the user's)

- Real physics and chemistry: numbers come from the equations and the data, not from the book's schematic drawing;
  keep the book's layout and labels. Where the book's printed value differs, say so in the figure or readout.
- Each tool: the plain book figure (for the bank) plus an understanding mode built from the chapter's text (sliders,
  Play, taps, a "why"), not a copy of the book.
- Biology-style art: shaded and professional; labels in the figure font (Kalam/Caveat; Google Fonts may be blocked in
  the sandbox, so previews use a fallback).
- Write JS with the Edit tool or Python string replacement, never with bash heredocs containing apostrophes or `\n`
  inside JS strings (see FIGURE_TOOLS.md gotchas).
- After each tool: its checks in a check file (exact values where known), all existing checks and banks still pass,
  a look at the PNG beside the book crop, then commit (end the message with the attribution lines) and push.
- Muse 1.3 for the notes' "how" figures, Gemini only for figure coordinates, no GPT batch unless selected: none of
  these is needed for the tools. Ask before anything that costs money. Never delete database rows. One chapter at a
  time.
- At the end: report to the user with the comparison images (SendUserFile) and the checks.

## Estimate

About 350–450k Claude tokens over the 12 steps; $0.
