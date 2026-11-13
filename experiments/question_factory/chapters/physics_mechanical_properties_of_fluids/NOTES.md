# Mechanical Properties of Fluids — writer handoff

Completed CODEX_TASK_CHAPTER.md steps 1–7 on 2026-11-13, from `claude/question-factory` at `0927e275ba7f7b6ab6fcd35b99ba5e044ea88057`.

Branch: `codex/qf-physics_mechanical_properties_of_fluids-2026-11-13`.

## Completed

- Six models, 18 levels and 49 original question variants; all 17 chapter subtopics covered, none excused. The map check reports zero problems and 36 mapped reference questions/subparts.
- One item for every variant, with matching nature, difficulty and chunk provenance. Each item has four choices, three distractor explanations and a structured three-step solution. Each passing level was committed separately.
- All 49 level checks pass. The 33 numerical plans compute the keys through the wordless solver; their options, units and given-value quotes were checked. Numerical solutions include computed intermediate results where applicable. Options use Unicode exponents.
- Two figures: the existing `graph` for B3.3 and the new `spin_in_flow` for C3.2. The pressure graph was rendered and inspected at 360/720 px with no browser findings. The new tool passes figkit with zero errors and warnings; all four direction combinations were visually reviewed at both widths. See `experiments/figkit/reviews/spin_in_flow.md` for the complete REVIEW.md answers.
- `figures`: zero outstanding drawing requests. `finalize`: 49 items, zero failures after shuffling. `blind pack`: 49 questions written to `blind/BLIND.md` and `blind/pack.json`.
- Factory, solver, kit and book packs were not changed. The new figure remains in `frontend/notes/figures-lab.js` for reviewer promotion; questions using it are held back by the loader until promotion.

## References and scope

Private, ignored `refs/` holds provenance and selected NCERT exercise text plus relevant official JEE Advanced 2023 Paper 2 and 2024 Paper 2 items. See REFERENCE_NOTES.md for URLs and access details. Direct NCERT PDF requests returned HTTP 503, so the repository's NCERT chapter text supplied the exercises; SathEE returned HTTP 403. The accessible official papers provided the other two sources. Reference wording and numbers were not copied into the new questions; references identify examined skills.

The supplied Poiseuille law and Reynolds-number criterion are stated in their stems. Capillary/gas combinations state isothermal behaviour, negligible meniscus volume and the relevant reservoir assumptions. D2.3 keeps the sphere fully submerged throughout the rise, avoiding the partially emerging sphere ambiguity in the reference.

## Factory issues encountered

1. The level prompt requires assertion–reason options beginning “Both A and R …”, but `tools/generate.py`'s BANNED regex rejects that same wording as a prohibited combined option. The three assertion–reason items retain the standard logical choices and order with equivalent wording beginning “A and R are true; …”. No checker was modified.
2. A wordless plan with `theta = acos((Tsa-Tsl)/Tla)` and requested output unit `°` returned the radian number `1.0471975511965979` labelled as degrees, rather than converting to degrees. E3.2 explicitly asks for radians and uses `rad`, giving a correctly checked angle. No manual conversion was inserted into a plan and no solver code was changed. The given 60° angle in F3.1 is correctly converted on input.

## Review fixes — 2026-11-13

Pulled `codex/qf-physics_mechanical_properties_of_fluids-2026-11-13`, then merged
`origin/claude/question-factory` (`dad4e3b`) cleanly in merge commit `f127a50` before editing questions.
The merge supplies the new numerical-option style check; no factory or solver code was edited during this fix round.

- Fixed all 14 reviewer-marked variants: A1.3, A3.3, C1.2, C3.1, D2.1, D2.2, D2.3, D3.2, E3.2, F2.1, F2.2, F3.1, F3.2, F3.3.
- Fixed 11 additional variants flagged by the new option check: A3.1, A3.2, B1.1, B1.3, B2.2, B3.3, C1.1, C2.1, E2.2, F1.1, F1.3.
- Rounded numerical choices to at most three significant figures, used Unicode scientific notation for very small/large values, and updated matching plan values and worked conclusions. Wrong options remain distinct and more than 2% from the computed key. The equations and given quantities are unchanged.
- C3.1 now explicitly assumes the upper and lower flows share a common Bernoulli constant (equal upstream total pressure); its explanation states why this permits the pressure comparison.
- `./qf.sh check level physics_mechanical_properties_of_fluids all`: all 49 questions pass across all 18 levels, including every changed level (A1, A3, B1, B2, B3, C1, C2, C3, D2, D3, E2, E3, F1, F2, F3). The checked fixes were committed as `22b4834`.
- `finalize`: 49 items, zero failures after shuffling. `blind pack`: exactly the 25 changed questions. All 24 unchanged bank records, option orders and agreeing blind solves are preserved exactly.
- `export/questions.verified.csv` is byte-for-byte unchanged. No render, export or blind answer changes were made. No new factory issues or unresolved question-writing concerns arose.

## Next session

Start a **new session** with `experiments/question_factory/CODEX_TASK_BLIND.md` for this chapter.
Independently solve the **25 changed questions** in `blind/pack.json`, then run the blind check.
The old `blind/answers.json` is retained as prior-session history and does not answer the revised pack.
After agreement, render/export; the export preserves the reviewer's earlier “ok” on unchanged rows,
so only changed questions need another owner review. The revised blind solve and review remain outstanding.

## Set 2 — 2026-11-13

- Added 49 original questions across all 18 levels, one per existing variant, retaining each form, difficulty, role and chunk provenance. All 33 numerical keys were computed with the wordless solver; every item has a worked solution and three distractor explanations.
- Decisions: vary the tested mistakes as well as context and values. New cases include below-atmospheric gas pressure opposing efflux, incompatible gauge-pressure references, cooling rather than heating, reversed incident flow in the Magnus diagram, and an obtuse equilibrium contact angle. Contact-angle answers remain in radians; the new numerical angle is not a special multiple of π. Gas/capillary combinations explicitly state isothermal behaviour and the relevant volume and level assumptions.
- Reused `graph` for B3.3-s2 and `spin_in_flow` for C3.2-s2; no new figure tool was needed. The existing lab-tool promotion caveat for `spin_in_flow` still applies.
- Validation: all 49 set-2 items pass the 18 level checks, including comparison with earlier questions. `figures` reports **0 questions wait for a drawing**. `finalize` reports **98 items; 0 fail after shuffling**.
- Verified the map, earlier drafts/items/prompts, exports and blind materials are byte-for-byte unchanged. All 49 earlier bank records, including option orders and stored blind results, are unchanged.
- No git, blind pack, render or export was run. Set 2's independent blind solve and subsequent review remain for the later workflow. No unresolved writing concerns or new factory issues.

## Set 2 review fix — 2026-11-13

- Corrected C2.1-s2's 4.8 m distractor explanation: it uses the 2.4 m driving depth as both efflux head and fall height. Swapping the actual two distances leaves the range unchanged.
- Validation: `./qf.sh check level physics_mechanical_properties_of_fluids C2 --set 2` passes 3 of 3; `./qf.sh finalize physics_mechanical_properties_of_fluids` reports 98 items, 0 fail after shuffling.
- No unresolved issues for this correction. No git, blind pack, render or export was run.
