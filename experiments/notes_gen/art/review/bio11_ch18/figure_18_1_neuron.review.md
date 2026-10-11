# Figure 18.1 demo review — Structure of a neuron

Status: **in review**. This is one demo figure, not a complete Chapter 18 bank.

| Book ref | Source | Author | Licence | Route | Parts | Manual anchors | Known defects / limits |
|---|---|---|---|---|---:|---:|---|
| Figure 18.1 | `dbcls_motor_neuron.svg` — [Bioicons source page](https://github.com/duerrsimon/bioicons/blob/main/static/icons/cc-by-4.0/Human_physiology/DBCLS/Motor_neuron.svg) | Database Center for Life Science (DBCLS) | CC BY 4.0 | 1 (`make_figure.py`) | 10 | 10 | Reviewer sign-off is still pending. Nissl granules, the Schwann-cell sleeve/nucleus, and the node marker are small route-1 overlays because the licensed source did not distinguish them. The book's printed spelling “Schwan cell” is deliberately retained. |

The source licence was checked against Bioicons' `static/icons/cc-by-4.0/LICENSE`, which states Creative Commons Attribution 4.0 International. The rendered figure includes a visible attribution line. The NCERT crop was used only as a private reference and is not embedded in the output.

## Crop check

The stored Figure 18.1 crop includes the complete diagram, all ten printed labels, the figure number, and caption. It also includes adjacent page text, but no labelled part is clipped.

## Label-to-part check

`Elements lit` counts tagged visual SVG nodes, excluding the label-and-leader node. The browser check also asserted that no node belonging to another part was lit. Coordinates are final 820 × 760 figure coordinates.

| Label | Part id | Elements lit | Anchor (x, y) |
|---|---|---:|---:|
| Dendrites | `dendrites` | 84 | (360.6, 129.6) |
| Nissl’s granules | `nissl_granules` | 1 (group of 9 ellipses) | (410.0, 171.7) |
| Cell body | `cell_body` | 27 | (399.0, 184.5) |
| Nucleus | `nucleus` | 5 | (439.3, 149.7) |
| Schwan cell | `schwan_cell` | 1 (group of 2 ellipses) | (442.9, 297.9) |
| Axon | `axon` | 43 | (433.8, 246.7) |
| Myelin sheath | `myelin_sheath` | 132 | (421.0, 405.8) |
| Node of Ranvier | `node_of_ranvier` | 1 | (415.5, 371.0) |
| Axon terminal | `axon_terminal` | 6 | (336.8, 627.1) |
| Synaptic knob | `synaptic_knob` | 7 | (287.4, 700.3) |

## Verification

- `figtools.js checkbank`: `errors: []` for the Figure 18.1 bank entry.
- Real Chromium hover check: all 10 labels activated their own part; `foreign_lit` was 0 for every label.
- Light- and dark-theme full renders were visually inspected.
- JavaScript tests: 132 passed, 0 failed after creating the documented dry-run fixture and installing PGlite under `/tmp`.
- Python tests: 169 passed plus 4 subtests. The repository venv needed the runtime's existing SymPy site-packages on `PYTHONPATH`; no package was installed into the repository for this.

Review artefacts:

- Full figure: `figure_18_1_neuron.png`
- Per-part isolation sheet: `../../work/neuron_structure/review.png` (ignored work artefact)
- Hover screenshot: `../../work/neuron_structure/hover_myelin.png` (ignored work artefact)
