# Biology figures: the path that worked (route 2, AI pictures)

Used for NCERT Class 11 Human Physiology (ch 16, 18, 19), 2026-10-11/12. Start here for the next biology chapter.
Read this file, `FIGURE_TOOLS.md` (route 2 section only) and one finished config. Do not read whole big files
(`figures-bio-art.js` is ~3 MB): grep for the base id and read only that block.

## 0. Setup
- Python: `/home/san/projects/questions_extraction/.venv/bin/python` (PIL, cv2, playwright are there; system python has no PIL)
- SAM: `export QX_SAM_DIR=$HOME/qx-models/mobile_sam`
- Chromium libs: `export LD_LIBRARY_PATH=$HOME/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu`
- Preview server: `cd frontend && python3 -m http.server 8017 --bind 127.0.0.1` (8014-8016 belong to other work).
  From a laptop: `ssh -N -L 8017:127.0.0.1:8017 san@161.97.134.224`, then open
  `http://127.0.0.1:8017/notes/gallery.html#bio11-<ch>-fig-<ch>-<n>`.

## 1. Pictures
1. Inventory of book labels per figure: `figs/bio11_ch<N>.inventory.json` (exact wording to use).
2. Write one image prompt per figure (`image_prompts/<topic>/<fig>.md`, see `image_prompts/physiology/` and
   `IMAGE_PROMPTS_physiology.md`): plain white background, flat colours, one distinct colour per labelled part,
   no text, parts not overlapping, thin parts drawn wide enough to click.
3. The owner generates them (ChatGPT/Codex) and pushes to a branch with a `manifest.json` (status per picture).
4. Check each picture once against the book labels. Copy the chosen one to `src/<key>_ai.png` (crop/composite
   with PIL if needed) and write `src/<key>.source.json`:
   `{source:"AI-generated", tool:"Codex image generation", model:<manifest model>, prompt:"image_prompts/.../<name>.md",
   checked_against:"NCERT Fig <n> labels", retrieved:<date>}`. NCERT crops are reference only, never embedded.

## 2. Cut-outs (`figs/<key>.raster.json`, run `raster_figure.py`)
1. `tools/grid.py src.png out.png <scale> <step> [x0 y0 x1 y1]`: view the picture ONCE with a coordinate grid
   (and a zoomed crop for small parts). Write clicks from it.
2. Run `raster_figure.py figs/<key>.raster.json`; look only at `work/<key>/masks.png`. For a doubtful part,
   `tools/mz.py cfg out.png "part:x0,y0,x1,y1" ...` gives zoomed overlays. Fix, rerun, then `--embed`.
3. Pick the method per part (this is the main lesson):
   | Part looks like | Use |
   |---|---|
   | a whole organ with a clear edge | SAM `masks` (1-3 `pos`, `neg` on touching neighbours, `box` when faint, `largest` against specks) |
   | a nested part (cortex inside kidney, envelope) | `derive` mask maths: `a - b`, `band(a, px)`, `fill(close(a, n))` |
   | a capsule / membrane | `band(filled_organ, px)` |
   | thin tubes, dots, vessels, textured tissue (SAM leaks or speckles) | colour pick `{colour, tol, within:[poly], grow, minus}` |
   | two touching parts of one colour family | `{split:[a,b], metric:"(r-g<45)*(g-b>22)", threshold}` or `split` with `poly` |
   | an area defined by position (renal column, region of a section) | `{within:[poly], within_masks:[...], minus:[...]}` |
   Derive rules run in dict order: define a part before using it. Helper names start with `_`.
4. Sizes: `width` 760-1100 and `quality` 72-80 to keep each art under ~150 KB. `transparent_bg:false` when the
   picture's background touches parts. A config with no masks (picture only, SVG on top) is fine.
5. Schematic marks the book draws (arrows, +/- charges, numbers, gradient bars, text boxes) are SVG on top in the
   base, tagged as parts; don't try to get them from the picture.

## 3. The figure base (`frontend/notes/figures-bio-<topic>.js`)
- Draw the art with `licensedArt(id, key, x, y, w, W, H)`; set `W`, `H`, `cols` (left/right x, topY/bottomY),
  `parts: {id: [label, side]}`, `default_labels`, optional `label_x`. Leaders are sorted by anchor y per column.
- Move labels to the side where their part is in the picture (stops crossing leaders); widen `W` when labels clip.
- One picture can serve two figures (16.5 and 16.6 share `nephron_v2`; a helper filters the cuts per figure).
- Bump `?v=` of the changed js in figures.html, gallery.html, index.html, notes-guided.html, notes-qb.html.

## 4. Checks (all must pass)
- `hover_check.py "http://127.0.0.1:8017/notes/gallery.html#<figid>" <figid>` exit 0 per figure (a first-run
  failure can be load timing; rerun once).
- checkbank `"errors":[]` for the chapter's figures; node tests (2 known environmental failures).
- `tools/shot.py <figid> out.png [part ...]`: one element screenshot per figure, lit states only for changed parts.

## 5. Report
One table per chapter: ref, title, source, licence, route, parts, overlays/manual anchors, art KB, known defects;
then figures still without art. Ask the owner before commit/push.

## Pitfalls already hit
- SAM merges thin neighbours (thin limb + vasa recta) and fails on textured tissue: switch to colour picks.
- Cropping the picture changes SAM's masks: recheck clicks after any crop.
- Arrowheads hidden under other SVG: check z-order and position.
- Muse / Terra models cannot place clicks accurately; colour clustering without SAM over-splits shading.
- Each embedded raster adds ~100-150 KB to `figures-bio-art.js`; consider a per-topic art file if it grows more.
