# Task: check and polish the 15 Human Physiology figures (chapters 16, 18, 19) to textbook / professional SVG quality

Paste this whole file as the task. Work in the git worktree `/home/san/projects/qd_figs` (branch `figs/bio-physiology`,
based on commit `ea733b3`). The work so far is **uncommitted** there. Do not commit or push without asking the owner.
Start in a fresh session (long cached contexts are the main token cost here).

## Why this task exists
A first pass built all 15 NCERT Class 11 Biology figures of chapters 16, 18 and 19 as labelled, hover-lit anatomy bases.
Every label lights its own part (verified with a real-pointer hover check), but the owner is **not satisfied with the
quality**: nine figures are plain schematics drawn from scratch, and the owner wants openly licensed, professional art
wherever it exists, "equal to or better than SVG textbook quality", **especially Fig 19.1**.

## What exists (read before changing anything)
| Fig | Base id (`frontend/notes/figures-bio-physiology.js`) | State |
|---|---|---|
| 16.1 urinary system | `urinary_system` | hand-drawn schematic, **weak** |
| 16.2 kidney section | `kidney_section` | hand-drawn schematic, **weak** |
| 16.3 nephron | `nephron` | Komorniczak CC BY 3.0 art, vasa recta added by hand; OK but plain |
| 16.4 renal corpuscle | `malpighian_body` | Haggstrom CC0 art; good |
| 16.5 reabsorption / secretion | `nephron_transport` | hand-drawn, **weak** |
| 16.6 counter current | `countercurrent` | hand-drawn, **weak** |
| 18.1 neuron | `neuron_structure` | DBCLS CC BY 4.0 (Codex's); layout needs a pass (small, leaders long) |
| 18.2 impulse conduction | `impulse_conduction` | hand-drawn, **weak** |
| 18.3 synapse | `synapse` | Loopy353 CC BY 4.0 art; good, 292 KB |
| 18.4 brain | `brain_sagittal` | DBCLS CC BY 4.0 art; thalamus, hypothalamus, midbrain, pons, medulla, spinal cord, corpus callosum, aqueduct, forebrain, hindbrain, cerebral hemisphere are **traced overlays** (`class="ov"`), not exact shapes; 389 KB |
| 19.1 endocrine glands | `endocrine_glands` | hand-drawn body, **weak, owner's top complaint** |
| 19.2 pituitary and hypothalamus | `pituitary_hypothalamus` | hand-drawn, **weak** |
| 19.3 thyroid / parathyroid | `thyroid_view` | hand-drawn, **weak** |
| 19.4 adrenal | `adrenal_view` | hand-drawn, **weak** |
| 19.5 hormone action (a)(b) | `hormone_action` | hand-drawn, **weak** |

Supporting files: art configs `experiments/notes_gen/art/figs/<key>.json`, sources `art/src/`, banks
`experiments/notes_gen/banks/bio11_ch{16,18,19}_textbook.py` (15 figures), bank JSON in
`frontend/notes/data/figures/<chapter id>.json`, book crops and printed labels in
`experiments/notes_gen/art/figs/bio11_ch{16,18,19}.inventory.json` (in the main checkout
`/home/san/projects/questions_extraction/experiments/notes_gen/art/figs/`; the crops are NCERT-watermarked,
**reference only, never embed or ship them**). Chapter ids: 16 `933b6873-3410-43fc-ba55-9c38ec918fd9`,
18 `35c46e1e-5663-4f0c-a56d-1c8ab1a141f3`, 19 `3fcddb8f-0ee2-4a37-a9ce-cf727460f330`.

## The efficient toolchain (use it; do not hand-write SVG from scratch unless nothing free exists)
Read `experiments/notes_gen/art/FIGURE_TOOLS.md` first.
- **Route 1, `make_figure.py`** (vector art in, tagged part-by-part art out): flattens a source SVG, groups shapes by
  colour, you name groups in `figs/<key>.json` (`groups`, `shapes`, `regions`, `extra`, `recolour`, `anchors`, `vb`),
  rerun, then `--embed`. ~30k tokens per figure. Run it with
  `LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu QX_PY_PLAYWRIGHT=1 /home/san/projects/questions_extraction/.venv/bin/python experiments/notes_gen/art/make_figure.py <key> --base <base> --src <file.svg>`
  (`QX_PY_PLAYWRIGHT=1` uses the Python Playwright fallback added in `artlib.py`; this VPS has no msedge).
- **Route 2, `raster_figure.py` + `segment.py` (MobileSAM)**: for good *raster* art (PD/CC pictures such as NCI "Illu_*"
  or Blausen). Exact cut-outs per part from a few clicks, one stored WebP, parts as clip paths. This is the cheap way to
  get photographic / illustrated quality with exact hover edges. **MobileSAM is installed on this VPS**: model files in `~/qx-models/mobile_sam` (set
  `QX_SAM_DIR=$HOME/qx-models/mobile_sam`), `onnxruntime` in `/home/san/projects/questions_extraction/.venv`; a test
  run encodes a picture in about 2 s on the CPU. Use route 2 wherever the best free art is a raster. Note that the NCI
  "Illu_*" pictures are tiny (about 200 x 240 px): fetch the largest available version (or a different source) and keep the
  stored WebP at a sensible width; upscaling a 200 px picture will look soft.
- `experiments/notes_gen/art/trace_mask.py`: traces part outlines from a rendered art by colour, in art units. Use it
  to make exact overlay polygons when a part is not a shape of its own (this is how the brain stem was done). Prefer
  real shapes or SAM cut-outs over overlays where possible.
- Overlay parts (`class="ov"`, CSS in `figures.css` / `notes.css`) are invisible until lit, then fill translucently;
  add `ovn` for bracket parts that must not catch the pointer.
- Figure rules of the app: every label is a part (`data-figpart="<fig id>:<part>"`); lighting a part dims all other
  tagged elements to .28 opacity; untagged art stays at full strength, so tag everything that belongs to a labelled part.

## Licence rules (hard)
Allowed: public domain, CC0, **CC BY (credit line shown in the figure, via the art's `credit`)**, and (owner's decision,
2026-10-11) **AI-generated pictures made by Codex from our prompts** in `image_prompts/physiology/` (no credit line). Forbidden:
CC BY-SA, any NC or ND, "all rights reserved", NCERT's own figures, anything whose licence you cannot verify on the file
page (check the Commons file page or repo licence folder; derivative works inherit their parent's licence, so check the
chain). Write `art/src/<key>.source.json` per file used: for licensed art `{url, title, author, licence, licence_url,
retrieved, modified}`; for an AI picture `{source: "AI-generated", tool: "Codex image generation", model: <manifest model>,
prompt: "image_prompts/physiology/<name>.md", checked_against: "NCERT Fig <n> labels", retrieved: <date>}`. Check every AI
picture against the book's labels before use. Pause between Commons requests (about 10 per burst); use a descriptive
User-Agent.

## Candidate sources already found (verify each before use)
- **19.1 endocrine glands (do this first, owner priority).** Search harder than the first pass did:
  Servier Medical Art (smart.servier.com image kits, CC BY 4.0; also in the Bioicons repo under cc-by-3.0 Servier,
  Human_physiology); Commons "Endocrine System.svg" (A.Spielhoff, CC BY 4.0, front-view bodies with glands, German
  labels, vector); DBCLS "202406 Endocrine Organ.svg" (CC BY 4.0; the browser render shows brain glands, thyroid,
  pancreas, adrenals, ovaries and testes, but `make_figure.py` flattened only 3 shapes, so its colours probably come
  from CSS classes or `use`, which needs a flatten fix); LadyofHats public-domain pieces "Endocrine central nervous en.svg",
  "Endocrine reproductive system en.svg", "Endocrine Alimentary system en.svg" (same style, can be composed on one
  body); NCI "Illu endocrine system New.png" (PD raster, route 2). The book needs: hypothalamus, pituitary, pineal,
  thyroid and parathyroid, thymus, pancreas, adrenal, ovary (female), testis (male). Compose the best whole-body figure
  from permitted art; if two sources are combined, credit both.
- 16.1/16.2: Servier kidney/bladder/urinary-system art; NIH Medical Arts "Bladder and nearby organs" (PD);
  Blausen "Blausen 0592 KidneyAnatomy 01.png" (CC BY 3.0, raster, route 2); NCI "Illu kidney2.jpg" and "Illu urinary
  system" (PD; coarse); DBCLS "Simplified structure of the mammalian kidney lobe.svg" (CC BY 4.0). Gray's Anatomy plates
  on Commons are public domain.
- 16.5/16.6: Madhero88 "Physiology of Nephron" family (CC BY 3.0; use the CC BY 3.0 variants, not the BY-SA translations);
  Komorniczak "Nephron-urine.svg" (CC BY 3.0, a rich transport chart); "Nephron transports.svg" (check its parent chain).
  16.6 needs the osmolarity gradient (300 to 1200 mOsmol/L) and arrows for NaCl, H2O, urea.
- 19.2 pituitary and hypothalamus, 19.3 thyroid and parathyroid, 19.4 adrenal: NCI "Illu thyroid parathyroid",
  "Illu adrenal gland" (PD rasters, route 2); Haggstrom's thyroid/adrenal files (PD/CC0); search Servier and Commons for
  a vector pituitary-hypothalamus portal system. No permitted pituitary art was found in the first pass.
- 18.2 impulse conduction and 19.5 hormone action: no permitted art found. Search Servier kits (receptor, G protein,
  cAMP, steroid receptor, action potential). If nothing fits, keep a schematic but raise it to the same visual standard
  (see below) and say so in the report.
- 18.1: Codex's DBCLS motor neuron; do a layout pass (crop the canvas to the art and enlarge, separate the Nissl
  and cell-body anchors, shorten the synaptic-knob leader, reuse the shared `licensedArt` helper).

## What "professional" means here (acceptance criteria, per figure)
1. Faithful to the book: every label the book prints is present with the book's wording and the biology is right
   (check against the chapter text in `textbook_chunks_terra` for that section; the inventory lists the printed labels).
2. Real art: vector or SAM-cut raster from a permitted source, not flat primitives. Consistent palette, line weight
   and label style with the heart (Fig 15.2) and the other bio figures; readable in light and dark theme.
3. Hover: each label lights its own part along its **real edge**. Avoid overlays unless a part truly has no shape of
   its own. No label that lights nothing, no part shared by two labels unless the book does so, anchors on visible
   pixels, leaders that do not cross.
4. Layout: the figure fills its canvas, nothing clipped at the edges (long labels were clipped in the first pass; set
   `W` and `cols` so left/right labels fit), top-row labels do not collide.
5. Size: keep each figure's art under about 150 KB (simplify paths, drop invisible detail, avoid duplicating shapes into
   regions; the brain is 389 KB and the synapse 292 KB now). `figures-bio-art.js` is 2.3 MB and must not grow without
   need.
6. Credit line shown for CC BY art; `source.json` written for every file.
7. Book-faithful but not a copy of NCERT's artwork.

## Checks to run and paste the output of
- `node experiments/notes_gen/figtools.js checkbank frontend/notes/data/figures/<chapter id>.json` has `"errors":[]`
  for chapters 16, 18, 19; rebuild banks with `python experiments/notes_gen/banks/bio11_ch{16,18,19}_textbook.py` and
  then `figure_bank.py <ids>` (set `SUPABASE_URL`/`SUPABASE_ANON_KEY` from the main checkout's `.env`; the worktree has
  no `.env`).
- A real-pointer hover check on every figure, on a served copy: serve `frontend` with
  `python3 -m http.server <port> --bind 127.0.0.1 --directory /home/san/projects/qd_figs/frontend`, then
  `LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu /home/san/projects/questions_extraction/.venv/bin/python experiments/notes_gen/art/hover_check.py "http://127.0.0.1:<port>/notes/gallery.html#<figure id>" <figure id>`
  (figure ids like `bio11-19-fig-19-1`). Exit code must be 0 for all 15. (Port 8017 is currently served by the unit
  `qd-figs-preview`; ports 8014, 8015, 8016 belong to other previews, leave them alone.)
- `node --test experiments/notes_gen/tests/*.test.js`: baseline is 127 of 129 pass; the 2 failures
  (`/workspace` path, missing `@electric-sql/pglite`) are environmental and pre-existing. Do not edit tests to pass.
- Look at each finished figure rendered in full and in each lit state (element-only screenshots, not whole pages) and
  say what you changed and why.
- Bump the `?v=` numbers of `figures-bio-physiology.js`, `figures-bio-art.js`, `notes.css` in `figures.html`,
  `gallery.html`, `index.html`, `notes-guided.html`, `notes-qb.html` when you change them.

## Do not
- Touch physics, chemistry, other biology chapters' figures, the database, or tests' expectations.
- Embed NCERT crops or BY-SA / NC / ND art (AI pictures from `image_prompts/physiology/` are allowed, see the licence rules).
- Commit, push or install system packages without asking the owner.

## Known facts and pitfalls from the first pass
- `make_figure.py` had a corrupted regex (control characters in the region-copy pattern); fixed in the worktree. Region
  copies are drawn **after** the base shapes, so they cover anything below them (vesicles disappeared once); and copying
  hundreds of shapes into regions bloats the art. Prefer per-shape overrides (`shapes`) or `extra` shapes.
- The gallery page has a sticky header that covers labels at the very top of a figure; `hover_check.py` now scrolls the
  figure to the centre.
- `L.compact` merges consecutive shapes of one part into a `<g data-figpart>` and so a `class` on a path inside it is
  not on the lit element; the overlay CSS handles `.lit > .ov`.
- Chromium needs `LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu`. `pkill -f` patterns can
  kill your own shell; use `pgrep` and `kill <pid>`.
- The tool for guided cheap work: one figure at a time, fresh context per figure group, element-only screenshots.

## Report format
One table per chapter: book ref, figure title, source file + URL, author, licence, route used (1, 2 or hand), parts
count, parts that needed overlays or manual anchors, art size, known defects. Then a short list of figures that still
have no permitted art and what you did instead. A reviewer will check each figure against the book, so do not claim a
figure is finished if any label is unverified.
