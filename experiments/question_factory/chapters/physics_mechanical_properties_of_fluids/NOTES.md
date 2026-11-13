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

## Next session

STOPPED after packing. No independent blind answers, blind check, export, database load or figure promotion were performed in this writer session.

Start a **new session** with `experiments/question_factory/CODEX_TASK_BLIND.md` for this chapter. It should independently solve the 49-question blind pack before any subsequent render/export/review/load steps. The independent solve and reviewer assessment remain outstanding; this writer's checks do not replace them.
