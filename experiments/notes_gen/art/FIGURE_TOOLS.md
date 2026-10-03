# Figure tools: making textbook figures that look professional and light up part by part

Start here in a new session. These tools turn a source picture or drawing into a figure-bank base: our labels and
leader lines on top, and every labelled part lighting along its exact edge when its label is hovered (the same
behaviour as the hand-made SVG figures).

Everything lives in `experiments/notes_gen/art/`. The art ends up in `frontend/notes/figures-bio-art.js`
(`QXFigures.bio.art.<key>`), and a base in `frontend/notes/figures-bio-cell.js` draws it with
`art(id, key, x, y, width, W, H)`. Other base files (e.g. `figures-bio-physiology.js`) can call the same helper or
embed their own art, as the heart does.

## Choosing a route (best first)

| Route | Use when | Tool | Typical cost |
|---|---|---|---|
| 1. Free vector art | an openly licensed SVG / PowerPoint drawing shows the book's labels | `make_figure.py` | ~30k new tokens |
| 2. A picture with exact cut-outs | no free art fits; the user generates a picture (AI tool) | `raster_figure.py` | ~10–15k new tokens |
| 3. Hand-drawing | neither works | code in the figure files (Golgi 8.6) | ~1M tokens |

Before building, always check the art against the book's figure: every label of the book must be visible, and the
biology must be right (e.g. 8.3 b needed microvilli and a peroxisome added before it passed).

### Licences
- Public domain and CC0: use freely.
- CC BY: allowed, but the figure must show a credit line. Put it in the art's `credit`, and `art()` writes it in
  the figure's corner.
- CC BY-SA (most Commons hearts and chromosomes), NC and ND: don't use.
- Good sources:
  - Wikimedia Commons: Mariana Ruiz / LadyofHats drawings are public domain; Kelvinsong; "NIH BioArt" (public
    domain, but simple icons); "DBCLS" (CC BY 4.0).
  - Servier Medical Art (CC BY 4.0, PowerPoint kits at smart.servier.com/image-kits-by-category/).
- The Commons API rate-limits at about 10 quick requests. Pause between downloads.

## Route 1: `make_figure.py` (vector art)

```bash
python experiments/notes_gen/art/make_figure.py <key> --base <base> --src commons:File:Name.svg
python experiments/notes_gen/art/make_figure.py <key> --base <base> --src deck.pptx --slide 7
python experiments/notes_gen/art/make_figure.py <key> --base <base> --embed          # after naming
```

What it does:
1. Flattens the source and measures every shape in headless Edge (`flatten`-style code inside the script).
   PowerPoint decks go through `pptx2svg.py` first.
2. Drops the source's own text, label lines, label boxes and background.
3. Groups the shapes by colour:
   - near shades are merged;
   - a colour is split when its shapes are far apart;
   - specks and repeated look-alikes (DNA rings, pores) stay as one group.
4. Naming. With the default `--namer claude`, it writes `work/<key>/to_name.txt` and `groups*.png` (one tile per
   group, with a dashed box round it). Claude reads the sheets and fills `figs/<key>.json` `"groups"`:
   `{"G1": "<part id>" | "none" | "drop"}`. `--namer luna|muse` asks a model instead. Tested on the mitochondrion:
   Luna 13/17 and Muse weaker, so the result still needs checking on the review sheet.
5. Rerun. It tags, recolours, crops, compacts, places the anchors on visible pixels and writes
   `work/<key>/review.png` (each part lit on its own). Add `--embed` to write the art.

Fix-ups in `figs/<key>.json`, rerun with no new naming needed:
- `shapes`: per-shape overrides, `{"295": "central_microtubule"}`.
- `recolour`: `{"#abcdef": "#123456"}`.
- `vb`: crop box in source units.
- `anchors`: `{part: [[x, y]]}`.
- `regions`: a part that is an area of a bigger shape, `{part: {"group": "G5", "poly": [[x, y], ...]}}`.
- `extra`: shapes the source lacks, as SVG markup in source units with `data-figpart="%%part"` (the 8.10 central
  sheath).

Older one-off scripts from before this tool (kept so their figures can be rebuilt):
- `art_build.py` + `art_embed.py`: 8.3 a, 8.4, 8.7, 8.8, 8.11.
- `heart_build.py` + `heart_embed.py`: 15.2, from Servier via `pptx2svg.py`.
- `er_restyle.py` + `er_swap.py`: 8.5.

## Route 2: `raster_figure.py` (a picture + exact cut-outs)

```bash
python experiments/notes_gen/art/raster_figure.py experiments/notes_gen/art/figs/<key>.raster.json           # masks only
python experiments/notes_gen/art/raster_figure.py experiments/notes_gen/art/figs/<key>.raster.json --embed
```

How it works:
- `segment.py` runs Segment Anything (MobileSAM ONNX, CPU only). The model lives outside the repo, in
  `%LOCALAPPDATA%\qx-models\mobile_sam`. If it's missing, download `mobile_sam_20230629.zip` (37 MB, Apache-2.0) from
  huggingface.co/vietanhdev/segment-anything-onnx-models and unzip it there.
- A few clicks per part give its silhouette. Each silhouette is traced to a clip path over one stored WebP.
- CSS `.cutbase` / `.cut` in `figures.css` and `notes.css`: lighting a part dims the picture and shows that cut-out
  with the glow.

The config (coordinates in the picture's own px; make a grid image first to read them):

```json
{ "key": "animal_cell", "base": "animal_cell", "image": "experiments/notes_gen/art/src/x.webp", "width": 1100, "quality": 80,
  "masks":  { "golgi": [{"pos": [[985, 690]]}],
              "mitochondrion": [{"pos": [[262, 722]]}, {"pos": [[604, 955]]}],
              "microvilli": [{"pos": [[845, 45]], "box": [790, 5, 1348, 430], "largest": true}],
              "_face": [{"pos": [...], "neg": [...]}] },
  "derive": { "nucleus_envelope": "nucleus - _nucleoplasm - nucleus_nucleolus",
              "plasma_membrane": "band(_topfill, 9)",
              "_topfill": "fill(close(_top, 15))",
              "ribosomes": {"colour": "#911210", "tol": 55, "within": [[x, y], ...], "within_masks": ["rough_er"], "grow": 2},
              "centromere": {"within": [[x, y], ...], "within_masks": ["_A"], "minus": ["kinetochore"]} },
  "anchors": { "golgi": [[1125, 690]] } }
```

The rules:
- **Masks:** one entry per instance. `pos` and `neg` are clicks, plus an optional `box`, `largest` and
  `min_area`. Names starting with `_` are helpers, not parts.
- **Mask maths in `derive`:**
  - `a - b + c`;
  - `band(m, px)`: a band along the edge of a mask, e.g. a membrane;
  - `close(m, px)`: bridges small gaps;
  - `fill(m)`: fills holes;
  - `organelles`: the union of every non-helper mask.
- **Colour pick:** `{colour, tol, within, within_masks, grow}`, for scattered dots.
- **Area of an object:** `{within: polygon, within_masks: [...], minus: [...]}`, for a centromere, satellite,
  arm or one chromatid.
- **Split:** `{split: [a, b], poly: [...]}` divides two touching masks by area. Splitting by colour is unreliable
  when shading overlaps; extra `neg` clicks worked better for rough vs smooth ER.
- **Anchors:** placed anchors are snapped onto their part. Without them, an anchor is put inside the part on its
  label's side, which can cross leaders, so give anchors for crowded figures.
- **Review sheets:** `work/<key>/masks.png` shows every silhouette.

Configs so far (`figs/*.raster.json`): animal_cell (8.3 b), cell_shapes (8.1), ribosome (8.9), chromosome (8.12),
chromosome_types (8.13).

## Checking a figure

- Run `node experiments/notes_gen/figtools.js checkbank frontend/notes/data/figures/<chapter>.json`. Every entry
  should show `"errors":[]`.
- `frontend/notes/_ref/lit_sheet.html?base=<base>`: the base drawn once per label, each with its part lit. Screenshot
  it in headless Edge, the way the tools' `artlib.screenshot` does.
- `frontend/notes/_preview_base.html?bases=a,b`: the bases with hover. It needs the `notes-static` preview server
  (port 8010; `frontend` is served at the root, so pages are at `/notes/...`).
- Every label must light something. In the gallery, check that each `.fig-label`'s `data-figpart` matches
  non-label elements. Part ids must match exactly: a component's `metacentric_satellite` won't light a label
  `satellite`.
- After changing figure code, bump `?v=` on `figures-bio-art.js` / `figures-bio-cell.js` (and the css) in
  `figures.html`, `gallery.html` and `index.html`.

## Gotchas met so far

- Writing JS through bash heredocs or Python strings: a `\n` inside a label text such as `'Large\nsubunit'` becomes a
  real newline and breaks the file. Fix it with the Edit tool, or write `\\n`.
- raster_figure.py reads each label's side (left/right/top/bottom) from the figure scripts. If those scripts don't
  load (a syntax error), every auto anchor lands on the right and the leaders cut across the picture (8.9 once).
  Run `checkbank` before `--embed`.
- NIH BioArt SVGs use an `ns0:` tag prefix. Browsers don't draw them inline until it's removed.
- MobileSAM ONNX expects the picture scaled to fit a 682 × 1024 canvas, placed top-left (handled in `segment.py`).
- A stuck headless-Edge profile gives no screenshot. Use a fresh temporary profile each run (as `artlib` does), and
  check that the preview server is up (`curl localhost:8010`).
- Inline `<style>` in review pages is page-wide. Scope each tile's rules with an id.
- Measured token cost (Oct 4, 2026): one figure via route 2 is about 4k output + 10k new context. In a very long
  session the cached re-read dominates, so start figure work in a fresh session.
