# Third-party art restyled into book figures

| Figure | Source | Licence | Credit shown in the figure |
|---|---|---|---|
| Fig 8.5 Endoplasmic reticulum (`endoplasmic_reticulum` base) | [Nucleus ER golgi.svg](https://commons.wikimedia.org/wiki/File:Nucleus_ER_golgi.svg), Magnus Manske; derivative by Pbrks | CC BY 3.0 / GFDL 1.2+ | "Adapted from M. Manske / Pbrks, Wikimedia Commons, CC BY 3.0" |

Rebuild Fig 8.5: `python er_restyle.py` (keeps the nucleus and ER, drops the Golgi, vesicles and numbers, recolours to
the NCERT look, writes `er_restyled.svg`), then `python er_swap.py` (trims it and replaces `ER_ART` in
`frontend/notes/figures-bio-cell.js`). Element indices in `er_restyle.py` refer to the source file's document order.
