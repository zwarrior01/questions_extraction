# Stage 1 fixes (2026-10-10): before and after

Every fix is a new template version; the earlier versions and their pools are unchanged on disk, listed in
`index.json` as `retired`, and still open when a saved attempt is reopened (pilot page: "Reopen" in the attempts
table). All `in_review`. Examples below are taken from the served pools (before = old version, after = new).

| Finding (review 3b) | Before | After |
|---|---|---|
| PROJ-LEVEL: correct relation always first | v2: `−u_y = u_y − gT` ✓ is option 1 in all 20 instances | v3: options shuffled per instance; the correct one sits in positions 1, 2 and 3 across the pool |
| VA-DIR circle: stem says "constant speed", then asks about the speed | v1 last step: "At P, what is happening to the speed?" | v2 keeps "constant speed" in the question and asks "The speed is constant. Why can the car still have an acceleration?" (✓ the direction of the velocity keeps changing; ✗ it cannot; ✗ the speed rises and falls; ✗ a force pushes it outward), each wrong option with feedback |
| UCM spot-the-error: layout gave the faulty line away | v1 faulty: `r = 0.5 m`; correct: `r = 9 m (the radius is 9 m)` | v2 both: `r = … m (from the stated diameter, … m)`; a new check compares the words around the maths |
| UCM spot-the-error: one fault dominated | v1 faults: no_60, diameter, no_60, no_60 | v2: diameter, no_2pi, no_60, no_square (spread by a pool rule) |
| UCM radius questions: one weak wrong answer | v1: only v/r | v2: adds "radius taken as a diameter" (2a); neutral wording ("carries the rider") |
| REL-VEL: unrealistic swimmers | v1 swimmer speeds 1, 1.25, **2** m/s (authored up to 2.5) | v2: 0.75 to 1.5 m/s relative to the water, rivers 20 to 60 m; the limit note now says why (approximate) |
| REL-VEL: "no" only from equal speeds | v1: slower ×2, equal ×2 | v2: slower ×2, **equal ×2, faster ×2** (a pool rule requires all three) |
| REL-VEL: weak third option | "Yes, by pointing straight across" | "Yes, by pointing straight across, because the current does not change the crossing" (a real misconception, with feedback) |
| PROJ-COMPARE: 2 situations, one-sided statements | v1 pairs: same_uy, same_uy, flat_fast, flat_fast; statements favour A | v2: 6 different pairs (of 7); 13 statements in both directions and "equal", 6 shown per question, varied sets |
| VEC-COMP: one angle, two headings, variants repeat | v1: headings E_of_N, N_of_W; angle t435 only | v2: 6 headings, 3 angles; find_x and find_y draw their own situations |
| VEC-RESULTANT: 90° left one wrong answer; fixed option roles | v1 at 90°: add only; possible sizes always below/min/mid/max/above/zero | v2 at 90°: add, F₁ − F₂, √(F₁² − F₂²); possible sizes show 5 of 10 candidates (quarter points, the smaller force itself, near and far outside, zero) |
| PROJ-HEIGHT: one angle dominated range questions | v1 | v2: angles spread; per-variant situations |

Checks: every new instance passes all instance checks; the independent Python reference agrees with every instance of
every version (old and new); tests `qb_fixes.test.js` (7) cover each finding; the browser check reopens an attempt on a
retired version. Remaining known limits: option order within one seed is the same across the two contexts of a
variant (positions still vary across the pool); the possible-sizes subsets sometimes repeat between instances.
