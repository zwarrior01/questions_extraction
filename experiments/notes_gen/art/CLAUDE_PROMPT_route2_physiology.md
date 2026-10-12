# Task: build the Human Physiology figures from the new AI pictures (route 2), while Codex redoes the nephron

Fresh session. Work in the worktree `/home/san/projects/qd_figs` (branch `figs/bio-physiology`, uncommitted work in
it from the first pass; keep it). Do not commit or push without asking the owner.

## Read first, and only these
1. `experiments/notes_gen/art/CLAUDE_PROMPT_polish_physiology_figs.md`: the base task (figures, base ids, checks to
   run, report format, "Do not" list). Two of its rules are now changed by the owner (2026-10-11):
   - **AI-generated pictures are allowed** for these figures. They were made by Codex from our prompts. No credit line
     is needed. Write `src/<key>.source.json` as
     `{source: "AI-generated", tool: "Codex image generation", model: <manifest model>, prompt:
     "image_prompts/physiology/<name>.md", checked_against: "NCERT Fig <n> labels", retrieved: <date>}`.
     Update the licence section of that prompt file to say so.
   - `opencv-python-headless` is now installed in `/home/san/projects/questions_extraction/.venv` (needed by
     `raster_figure.py`).
2. `experiments/notes_gen/art/FIGURE_TOOLS.md`, the route 2 section only.
3. One example config: `experiments/notes_gen/art/figs/animal_cell.raster.json` (masks with pos/neg clicks plus
   `derive` mask maths, e.g. `"nucleus_envelope": "nucleus - _nucleoplasm - nucleus_nucleolus"`,
   `"plasma_membrane": "band(_topfill, 9)"`, colour picks). Look at how `figures-bio-cell.js` draws a raster entry,
   and use `licensedArt` in `figures-bio-physiology.js` (line ~27) or the same `art()` pattern.
Do not read whole big files (`figures-bio-art.js` is 2.3 MB; `figures-bio-physiology.js` is large): grep for the base
id and read only that block.

## The pictures
They are on branch `origin/figs/physiology-images`, folder `experiments/notes_gen/art/image_prompts/physiology/`
(`generated/*.png`, `manifest.json`). Fetch them, e.g.
`git -C /home/san/projects/questions_extraction fetch origin figs/physiology-images` then
`git archive origin/figs/physiology-images experiments/notes_gen/art/image_prompts/physiology/generated | tar -x -C <scratch dir>`.
Copy each chosen picture into `experiments/notes_gen/art/src/` as `<base key>_ai.png` (the raster config's `image`),
and let `raster_figure.py` store a WebP at a sensible `width` (about 1100 px; keep each figure's art under ~150 KB).

Already checked against the book's labels (inventory in the main checkout,
`experiments/notes_gen/art/figs/bio11_ch{16,18,19}.inventory.json`):

| Order | Fig | Base id | Picture | Notes |
|---|---|---|---|---|
| 1 | 19.1 endocrine glands (owner priority) | `endocrine_glands` | `fig19_1.png` | All 9 book glands present; brain glands are small, so click carefully (zoomed crop); testis is in an inset circle at lower right |
| 2 | 19.4 adrenal | `adrenal_view` | `fig19_4.png` | (a) kidney + gland, (b) section: cortex yellow, medulla dark red; capsule = `band()` |
| 3 | 19.3 thyroid / parathyroid | `thyroid_view` | `fig19_3.png` | (a) ventral with vocal-cord window, (b) dorsal with 4 parathyroids (yellow dots) |
| 4 | 19.2 pituitary + hypothalamus | `pituitary_hypothalamus` | `fig19_2.png` | Accepted although the manifest says needs_review (the artery is not a book label). Two neuron groups; portal network into the anterior lobe |
| 5 | 16.1 urinary system | `urinary_system` | `fig16_1.png` | Right (viewer's left) kidney whole, left kidney sectioned (cortex, medulla, pelvis) |
| 6 | 16.2 kidney section | `kidney_section` | **`fig16_2_try1.png`**, not `fig16_2.png` | Codex shrank its final into the canvas; try 1 is full size and correct |
| 7 | 19.5 hormone action (a)(b) | `hormone_action` | `fig19_5.png` | Pictures give membrane, receptor, hormone, nucleus/genome, complex, mRNA, proteins; the book's arrows and text boxes (Response 1, Biochemical responses, Physiological responses ...) are SVG on top, tagged as parts |
| 8 | 18.2 impulse conduction | `impulse_conduction` | `fig18_2.png` | A thin axon band: crop to it. The + / − charges, Na⁺ arrows and points A, B are SVG on top, tagged as parts |
| 9 | 16.5 + 16.6 | `nephron_transport`, `countercurrent` | **wait for `fig16_5_v2.png`** | Codex is regenerating it now (`CODEX_TASK_2.md`: one continuous vasa-recta loop from the efferent arteriole, smooth collecting duct, afferent wider than efferent). Do these last |

Keep the existing art for 16.3, 16.4, 18.1 (layout pass only, as in the base task), 18.3, 18.4.

## How to work (token budget: aim for ~10–20k per figure)
1. View each picture ONCE, downscaled, with a coordinate grid drawn on it (write a tiny helper), and write the
   `figs/<key>.raster.json` clicks from it: 1–3 pos points per part, neg points on touching neighbours, a box when a
   part is faint. Nested parts by `derive` rules, not extra clicks.
2. Run `raster_figure.py figs/<key>.raster.json`, look ONLY at `work/<key>/masks.png`, fix, rerun. Then `--embed`.
3. Labels and leaders in the base use the book's exact wording (inventory). Anchors on visible pixels; no crossing
   leaders; nothing clipped (`W`, `cols`).
4. `hover_check.py` exit code 0 for each figure. Use screenshots only for the final look (element-only, one per
   figure, plus lit states only for parts that failed or changed).
5. After figures 1–8 are done, `git fetch origin figs/physiology-images` and read the `fig16_5_v2.md` entry of
   `manifest.json`. If it is `done`, look at the picture once against the book's 16.5 and 16.6 labels and build both
   figures from it (the same picture; 16.6 adds the 300–1200 mOsmol/L gradient and the H2O, NaCl, urea arrows as
   SVG; 16.5 adds the substance arrows). If it is `needs_review` or still `todo`, report that and stop there.

## Already tested, don't redo
- Muse (`muse-spark-1.3-contributor`) and Terra (`gpt-5.6-terra`) cannot place click points accurately enough
  (tested on an OpenStax adrenal, 2026-10-11): fine for whole organs, wrong for internal parts. Don't use them for
  clicks. They are fine for reading label text.
- Colour clustering without SAM over-splits shading into bands. SAM + `derive` is the method.

## Finish with
The checks and the report format from the base task, plus the art size per figure, and the 16.5 / 16.6 status.
