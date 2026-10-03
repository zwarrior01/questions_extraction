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
