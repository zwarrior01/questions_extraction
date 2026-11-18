# Diagram upgrade (v2) — one topic per turn

The notes are written. Now the diagrams get the care of a great teacher drawing on a board. Most current
`svg/*.svg` are boxes of text; replace that with real pictures of the physics and chemistry.

## Each turn
1. Open `queue_v2.csv` on this branch and take the FIRST row with status `pending`. Do only that topic.
2. Read the topic's `notes_part*.html`, `questions.json` and `svg/*.svg`.
3. Decide the 3–5 diagrams that would teach this topic best (you may merge, split or drop the old ones).
4. Draw each as SVG in `svg_v2/<key>.svg`:
   - real geometry: pipes and throats, streamlines, liquid levels, heights, force and velocity arrows, meniscus
     shapes, molecules, orbits, energy levels, apparatus, graphs with real axes and labelled curves;
   - before/after or cause→effect panels where they help; short formula labels are fine, paragraphs are not;
   - viewBox width 360 (any height), font-size ≥ 11, no external fonts or images, nothing overlapping, all inside;
   - every meaningful element in `<g id="...">`. **Keep an old id when the same thing still exists**, so the
     notes' existing links still work; new ids are fine for new parts.
5. **Render every SVG with your code tool, look at the picture, and fix what is cramped, wrong or ugly.**
   Physics must be right (streamlines never cross; fast flow + low pressure are in the narrow part; jets curve
   as projectiles; a soap bubble has two surfaces; water meniscus concave, mercury convex; etc.).
6. Write `svg_v2/README.md`: one line per diagram — `key | what it teaches | ids | which question ids use it |
   reusable setup name` (e.g. `tank_hole`, `u_tube`, `bohr_orbits`, `pv_graph`). The setup name lets us turn your
   best drawings into templates reused across chapters.
7. In `queue_v2.csv` set the row to `done` with `done_at` and a one-line `comment`; commit only this topic as
   `v2 <chapter>/<topic>: N diagrams`. Then stop and report: diagrams made, ids kept/added, any doubts.

**Size rules (added after V01):** each SVG has at most 3 panels and is at most ~1400 units tall. Draw each idea ONCE: never repeat a panel that already exists in another svg_v2 file (no "overview/map" file that copies the others). Put every label in clear space, never on top of a curve or line.

Never touch main or other branches, never open a pull request, never edit notes_part*.html or questions.json in
this pass. When I say "next", do the next pending row.
