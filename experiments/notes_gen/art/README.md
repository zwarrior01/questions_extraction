# Third-party art restyled into book figures

| Figure | Source | Licence | Credit shown in the figure |
|---|---|---|---|
| Fig 15.2 Section of the heart (`heart_section` base) | Servier Medical Art, SMART heart physiology kit, slide "Heart (5)" (`src/servier_heart.pptx`) | CC BY 4.0 | "Adapted from Servier Medical Art (smart.servier.com), CC BY 4.0" |
| Fig 8.4 Fluid mosaic membrane (`plasma_membrane`) | [Cell membrane detailed diagram en.svg](https://commons.wikimedia.org/wiki/File:Cell_membrane_detailed_diagram_en.svg), Mariana Ruiz (`src/c_membrane.svg`) | Public domain | none needed |
| Fig 8.7 Mitochondrion (`mitochondrion`) | [Animal mitochondrion diagram en.svg](https://commons.wikimedia.org/wiki/File:Animal_mitochondrion_diagram_en.svg), Mariana Ruiz (`src/c_mito.svg`) | Public domain | none needed |
| Fig 8.8 Chloroplast (`chloroplast`) | [Chloroplast (standalone version)-en.svg](https://commons.wikimedia.org/wiki/File:Chloroplast_(standalone_version)-en.svg), Kelvinsong (`src/c_chl_kelvin.svg`) | CC0 | none needed |
| Fig 8.3 (a) Plant cell (`plant_cell`) | [Plant cell structure-en.svg](https://commons.wikimedia.org/wiki/File:Plant_cell_structure-en.svg), Mariana Ruiz (`src/c_plant.svg`) | Public domain | none needed |
| Fig 8.11 Nucleus (`nucleus`) | [Diagram human cell nucleus.svg](https://commons.wikimedia.org/wiki/File:Diagram_human_cell_nucleus.svg), Mariana Ruiz (`src/c_nucleus.svg`), recoloured purple | Public domain | none needed |
| Fig 8.5 Endoplasmic reticulum (`endoplasmic_reticulum` base) | [Nucleus ER golgi.svg](https://commons.wikimedia.org/wiki/File:Nucleus_ER_golgi.svg), Magnus Manske; derivative by Pbrks | CC BY 3.0 / GFDL 1.2+ | "Adapted from M. Manske / Pbrks, Wikimedia Commons, CC BY 3.0" |

Rebuild Fig 8.5: `python er_restyle.py` (keeps the nucleus and ER, drops the Golgi, vesicles and numbers, recolours to
the NCERT look, writes `er_restyled.svg`), then `python er_swap.py` (trims it and replaces `ER_ART` in
`frontend/notes/figures-bio-cell.js`). Element indices in `er_restyle.py` refer to the source file's document order.

Rebuild Fig 15.2: `python pptx2svg.py src/servier_heart.pptx 7 refs/heart_s7.svg` (PowerPoint vectors to flat SVG in
slide units), `python heart_build.py` (tags each shape with a part, splits the shared chamber and wall shapes into
chambers and septa with clipped copies, adds the pulmonary veins), `python heart_embed.py` (writes the base in
`frontend/notes/figures-bio-physiology.js`). Paths in the scripts point at the scratchpad they were written in; adjust
`S` when re-running.

Figs 8.4, 8.7, 8.8 (art in `frontend/notes/figures-bio-art.js`, drawn by `art()` in figures-bio-cell.js):
`flat.sh src/c_x.svg refs/f_x.svg` flattens a source in headless Edge through `flatten.html` (served from
frontend/notes/_ref) so every shape is top level and numbered; `python art_build.py <config>` recolours, tags parts
and compacts; `python art_embed.py <config> <key> "<credit>"` writes the entry.

## make_figure.py: the automated pipeline (Oct 2026)

    python experiments/notes_gen/art/make_figure.py <key> --base <base> --src commons:File:X.svg | file.svg | deck.pptx --slide N
        [--namer claude|luna|muse] [--book book_figure.png] [--embed]

1. flattens the source and measures every shape (headless Edge), 2. drops the source's own text, label lines, label
boxes and background, 3. groups shapes by colour (near shades merged; a colour split into clusters when far apart;
specks and repeated small look-alikes such as DNA rings kept as one group), 4. names each group with a part of the base
(or none/drop), 5. tags, compacts, crops, 6. puts each label's anchor on visible pixels of its part, 7. writes
work/<key>/review.png (every part lit on its own) and figs/<key>.json (all decisions; edit `groups`, `shapes`,
`regions`, `recolour`, `anchors`, `vb` and rerun, no new naming needed).

Naming, measured on the mitochondrion (33 groups before motif grouping, 17 after; reference = Claude's naming):
Muse 19/33, Luna 21/33 and 13/17 (both mix up ribosomes / ATP synthase / cristae; ~3 min, ~5k in + 5-7k out).
Default is `--namer claude`: the tool writes work/<key>/to_name.txt and the group sheets, Claude names the groups in
the session (two images, a few thousand tokens) and reruns. Use luna for unattended batches, then review review.png.

## raster_figure.py: pictures that behave like SVG figures (Oct 2026)

For a painted/AI picture with no vector shapes (Fig 8.3 b animal cell, AI-generated for the project and checked against
the book's labels). Each part becomes an exact cut-out of the picture:
1. `segment.py` runs Segment Anything (MobileSAM ONNX, Apache-2.0, from vietanhdev/segment-anything-onnx-models,
   mobile_sam_20230629; kept outside the repo in %LOCALAPPDATA%/qx-models/mobile_sam, 37 MB) on the CPU: a few
   clicks per part (pos / neg points, optional box) give its silhouette; encoding ~15 s, ~2 s per part.
2. `derive` rules in the config make the rest: mask maths ("nucleus - _nucleoplasm - nucleus_nucleolus"),
   band(m, px), close(m, px), fill(m), colour picks (ribosome dots), and split (two touching parts by area/colour).
   Masks named with a leading _ are helpers. A mask entry can keep only its largest piece or drop specks.
3. Each silhouette is traced to a vector outline (OpenCV) and used as a clip path: the picture is stored once (WebP,
   transparent page) and each part is a <use> of it clipped to its outline. CSS (.cutbase / .cut in figures.css and
   notes.css): lighting a part dims the picture and shows that cut-out with the usual glow.
4. work/<key>/masks.png shows every silhouette; anchors from the config are snapped onto their part.

    python experiments/notes_gen/art/raster_figure.py experiments/notes_gen/art/figs/animal_cell.raster.json --embed
