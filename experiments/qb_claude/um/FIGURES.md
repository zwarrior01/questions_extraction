# Figure register: Units and Measurement

Every figure used by a UM question, where it came from, and where it is stored.

## Original figures (uploaded)

Drawn with the project figure library (`frontend/notes/figures.js`) from each question's own numbers, so they are
our work. Stored in Supabase Storage, public bucket `question-media`, named by content hash (`publish_figures.py`).
No question row points at them yet: the questions are not in the database.

| Figure | Question | Storage path | Tool(s) |
|---|---|---|---|
| `um07` | um07 | `question-media/figures/618760c93dd72513.png` | target_shots |
| `um09` | um09 | `question-media/figures/e3f42c0ceae0b35d.png` | vernier_caliper |
| `um10` | um10 | `question-media/figures/2264d643e3658ea4.png` | screw_gauge |
| `um12` | um12 | `question-media/figures/5571221d57de796a.png` | wound_thread |
| `um20` | um20 | `question-media/figures/5c8f249ceefe63fb.png` | parallax_reading |
| `t8_01` | t8-01 | `question-media/figures/6400bebe648e12ad.png` | vernier_caliper |
| `t8_02` | t8-02 | `question-media/figures/6419faa95a9d7206.png` | screw_gauge |

Specs are in `figs.js`, the library's computed readings in `figs_compute.json`, and URLs in `figure_urls.json`.

## Figures cropped from official papers (not uploaded)

These are crops of the printed figures in official JEE Advanced / IIT-JEE papers (jeeadv.ac.in archive). The
reuse terms are not stated, so they stay in the repo only, flagged `figure_cropped_from_official_paper` in
`pyq/pyq.json`. Options after review: keep with attribution, or redraw with the figure library (all four are
drawable: three vernier scales and a potential curve; two of the verniers are non-standard and need a library extension).

| Question | File | Source page | Redraw with |
|---|---|---|---|
| pyq-ja-2021-1-01 | `pyq/figures/ja_2021_1_q01.png` | ja_2021_1 p1, box [315, 605, 905, 805] | vernier_caliper (standard 10 VSD = 9 MSD, with a negative zero error) |
| pyq-ja-2025-1-04 | `pyq/figures/ja_2025_1_q04.png` | ja_2025_1 p12, box [415, 1130, 855, 1352] | vernier_caliper (non-standard: 10 VSD = 7 MSD; library supports n VSD = n-1 MSD only, needs an extension) |
| pyq-ja-2010-1-71 | `pyq/figures/ja_2010_1_q71.png` | ja_2010_1 p21, box [785, 295, 1120, 500] | fx_graph / potential_curve |
| pyq-ja-2016-2-06 | `pyq/figures/ja_2016_2_q06.png` | ja_2016_2 p4, box [345, 262, 945, 725] | vernier_caliper (C2 has VSD > MSD: needs an extension) |
