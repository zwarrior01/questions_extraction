# Reference-inspired solution page

Open `frontend/solution_v2/reference/index.html` with the repository directory structure intact, or serve the repository locally and visit that path. This is a separate entry point: every file in this change is new. Existing solution pages, styles, data, tool implementations and routes are untouched. It uses no external libraries, font downloads, API calls, build service or database.

The supplied phone references guide the blue/white layout, SadhanaPath header, segmented progress, question card, interactive block diagram, pill controls, split component equations, three-row force calculation and green answer. The page adapts to two columns on desktop. It does not reproduce the decorative phone frame or system status bar.

Five steps cover givens/find, resolution, force balance, acceleration and recap. Tap a coloured quantity to highlight its geometry; tap or keyboard-activate an arrow to visit its working. Step playback and scrubbing drive the same reversible clock. Open **Watch the calculation** to see the project's `formula_sub`, `calc_lines` and `derive_steps` tools animate the arithmetic. Their background colours are adapted in the returned markup only. Library source is unchanged.

`forces.js` registers the isolated `reference_forces` SVG tool, with labelled semantic parts, proportionate 30° applied/components geometry, staged force reveals and quantity highlighting. The project has a general `free_body` tool; this separate renderer provides the reference's compact appearance and component placement without changing that shared tool. Arrow magnitudes are schematic, not a common force scale.

The example explicitly assumes sliding right with kinetic friction and g = 9.8 m/s². It retains Fₓ = 10√3 N, N = 39 N, f = 7.8 N and a = (50√3 − 39)/25 m/s², then rounds the acceleration to 1.90 m/s². Intermediate decimal component labels are marked approximate and never fed into the answer. The similar-question button doubles both mass and applied force; its workings update and the acceleration stays the same. It is a second controlled example, not a question generator.

Save uses local storage on the current device. Formula/Key idea reveal study cards. Playback speed, replay, reduced-motion taps and keyboard controls are functional. Optional Read aloud uses browser speech synthesis; it is independent of the animation clock and has no supplied recording. No fake narration timeline is shown. Browser voice availability and offline speech support vary.

## Verification

Run `python3 experiments/solution_v2/reference/check.py` from the repository root. Development checks require Python Playwright and `/usr/bin/chromium`; the page itself does not.

```text
Reference page: 199 checks pass; 45 frames; widths 320/400/1200; no errors or outside requests.
```

The checks cover all five scenes at 0/50/100% at each width, successful maths rendering, finite SVG, body overflow, links in both directions, keyboard activation, saving across reload, information dialog, play/pause, reduced motion, final answer, similar-question updates, independent evaluation of both examples and a Verdana/20 px stress check. Results are recorded in `results.json`. Node syntax checks also passed for both new JavaScript files.

I inspected all five completed step screenshots at 400 px, plus half-progress maths frames. Screenshots remain in `/tmp/solution-reference-review/`, outside the repository. No obvious overlaps remained in those frames; body-width assertions do not prove the absence of all possible internal text collisions.

I ran Chromium/Playwright over a loopback static server and Node syntax checks. I did not test direct file navigation for this new entry point, other browser engines, physical phones, real voice output, screen readers or weak-network conditions. The earlier managed Chromium file restriction still limits a direct-file claim. This standalone reference example is not yet wired into the production solution route or the ten-sample v2 player.
