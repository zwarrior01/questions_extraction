# Breathing and Exchange of Gases — factory notes

Completed steps 1–6 for `human_physiology_14_breathing_and_exchange_of_gases`, set 1, on 2026-11-29.

## Work completed

- Started the chapter and read CODEX_FACTORY.md, FIGKIT.md, REVIEW.md, all level briefs, the textbook passages and the six supplied reference sources, including PROFILE.md and the owner's five-model guide.
- Built a five-model, 20-level, 60-variant map covering all nine syllabus subtopics. Every one of the 294 numbered reference IDs occurs exactly once in `reference_map`; repeated questions remain separate reference records. The model-guide text is taxonomy, not an additional numbered question source.
- Wrote one original MCQ per variant, with a worked solution, misconception feedback for every distractor, and textbook chunk links. There are 10 numerical items (16.7%), five assertion–reason items (8.3%), one statements item (1.7%), three negative questions (5%), and four illustrated/graph items. Ordinary stems have a median of 14 words (reference median 15) and a maximum of 21. This closely follows the supplied form mix; difficulty is predominantly direct recall and short NEET reasoning, with a few level-3 applications. The references do not justify inventing Advanced-level physiology.
- Computed numerical options from equations using SymPy, then checked every numerical plan with the factory solver. Arithmetic keys were not estimated mentally. The plans preserve the given units, and their quoted text matches the stems.
- Used the existing breathing-mechanism and graph tools. Added `respiratory_identification` in `frontend/notes/figures-lab.js` to adapt the existing organ and circulation diagrams for phone-readable identification. Its brief and complete author review are in `experiments/figkit/briefs/` and `experiments/figkit/reviews/`. Final figkit check: 0 errors, 0 warnings. Inspected the final phone and laptop sheets. No promotion was run.

## Decisions and source limits

- Textbook passages **are present** in `chapter.json`; the questions were not written from a syllabus-only fallback. The supplied chapter text is the authority for core facts and NCERT's approximate normal values.
- No extra web references were needed: the supplied questions already cover the chapter's question forms. The supplied exam/year labels were retained for traceability, not independently authenticated. Several owner PYQ files repeat short cycles almost verbatim; they should not be treated as independent evidence of frequency or verified historical paper attribution.
- The unit introduction and Alfonso Corti biographical passage are not respiratory exam content and were not turned into questions. Their associated respiratory-system subtopic is otherwise covered.
- Retained clearly marked owner-reference extensions: voice pitch, hiccups, mature RBC metabolism, haem/globin binding sites, altitude acclimatisation, carbon monoxide interference, the Hering–Breuer reflex, and the NCERT biotechnology example of α₁-antitrypsin. These are standard school-level facts but are not all established by this chapter's supplied passages. Their inclusion follows the owner's reference coverage, not a claim that each appears in the local chapter text. Peripheral distractor facts such as named laryngeal cartilages, lung fissures and absolute alveolar counts are grouped with their anatomical skill; set 1 samples the core identification form rather than testing every fact in the same question. The guide's chloride-shift detail has no numbered reference question or local passage and was not expanded into a new question.
- Did not reproduce extraction errors: Aakash 18 confuses tidal volume with minute ventilation; core teaching remains approximately 500 mL per quiet breath. Aakash 54 has an ambiguous post-forced-expiration manoeuvre; the new item explicitly states its end-inspiratory endpoint. The strenuous-exercise oxygen-delivery reference lacks sufficient assumptions for an independent quantitative exercise model, so the new scaling item explicitly uses normal resting delivery.
- Atmospheric values are used as NCERT teaching comparisons, not as current atmospheric monitoring data. The oxygenated-blood pressure pair follows the NCERT table, distinct from its alveolar-air pair. No unsupported exact diffusion-membrane thickness was introduced.

## Validation and handoff

- `./qf.sh check map human_physiology_14_breathing_and_exchange_of_gases`: 0 problems; 294 references mapped.
- `./qf.sh check level human_physiology_14_breathing_and_exchange_of_gases all`: all 60 questions pass across all 20 levels.
- `./qf.sh figures human_physiology_14_breathing_and_exchange_of_gases`: 0 questions wait for a drawing.
- `./qf.sh finalize human_physiology_14_breathing_and_exchange_of_gases`: 60 items; 0 fail after shuffling.

The new figure tool intentionally remains in the lab for reviewer promotion; the factory can validate it with its normal lab-enabled writing workflow. Blind solving is still a separate-session review. Per the user's instructions, no git command, blind pack, factory render or export was run. The launcher handles those later steps.

## Factory issues

- Existing `gas_exchange_circuit` is too small at phone width and its figkit metadata lacks descriptions for two parameters and a nonempty example. Its standalone figkit check reported 24 errors. The permitted new adapter fixes the two chapter figures without editing the existing tool or suppressing checks.
- Figkit's unconditional Caveat-font check can flag existing biology diagrams with only Inter number labels or no text, even though those views do not use Caveat. The final adapter uses a visible kit caption and passes the font check normally.
- `qf.sh tool list` prints the catalogue but exits with status 1. This was informational and did not prevent authoring.
- No outstanding chapter map, level, figure-request or finalization failures remain. The source authenticity and cross-chapter scope qualifications above are for the owner's content review.

## Realism corrections — 2026-11-30

Revised C1.1, C1.2, C3.2, B2.2, D1.4, D3.3, E3.3 and E4.2 against the supplied exam profile and references. Removed answer clues, implausible distractors and the source citation in E4.2; aligned option categories and updated all affected solutions and feedback. C1.2 and C3.2 now test the same pulmonary/systemic oxygen-gradient skills through normal partial-pressure relationships (104/40 and 95/40 mm Hg), replacing subtraction with conceptual choices. B2.2 now applies inspiratory/expiratory capacity definitions to recover inspiratory capacity from vital capacity, expiratory capacity and tidal volume; its new numerical plan and options were solved using SymPy and verified by the factory. Variant IDs, difficulty ratings and textbook links were preserved; other draft items were unchanged.

All seven required level checks passed (C1, C3, B2, D1, D3, E3, E4). Finalization passed: 60 items, 0 fail after shuffling. No disputes, new factory issues or outstanding fixes from this request. No git, blind pack, render or export commands were run.

## Set 2 — 2026-11-30

Added one new question for each of the 60 variants across all 20 levels. The pattern map and set 1 drafts were left unchanged. New items use fresh contexts, data and distractor errors where the variant permits; stems and options were kept concise and in NEET style, with textbook terms such as “normal expiration,” realistic values, and no worksheet-style compound options. Numerical items include solver plans; diagram and graph items reuse the chapter's available tools. The mapped hiccup variant remains an owner-reference extension: it was retained because this set adds one question to every existing variant, and the item avoids defining the topic in the stem.

Validation: all 20 set 2 level checks passed (60 of 60); `./qf.sh figures human_physiology_14_breathing_and_exchange_of_gases` reported 0 questions waiting for a drawing; finalization reported 120 items and 0 failures after shuffling. No blind pack, render, export or git command was run, as instructed. Nothing remains for this set in the requested workflow.

## Blind disagreement fixes — 2026-11-30

Corrected B3.3-s2 to calculate the change in lung volume from maximal expiration (ERV + TV; residual volume is already present), and rewrote C1.1-s2 choices to state both O₂ and CO₂ directions explicitly. E1.2-s2 remains unchanged because option 2 is correct under the standard assertion–reason convention; documented the rationale in `auto/disputes.json`. Required B3, C1 and E1 set 2 checks passed; finalization passed with 120 items and 0 failures after shuffling. No blind pack, render, export or git command was run.

## Reviewer fixes — 2026-11-30

Corrected A1.3-s2's gas-exchange explanation and capillary distractor rationale, clarified the anatomical comparison in A2.4-s2, and replaced the duplicate inspiratory muscle choice in A5.1-s2 with a distinct distractor and rationale. A1, A2 and A5 set 2 checks passed; finalization passed with 120 items and 0 failures after shuffling. No blind pack, render, export or git command was run. No outstanding fixes from this request.

## Reviewer follow-up fixes — 2026-11-30

Updated A1.3-s2 so “Option 1 is incorrect because...” explains why a thick impermeable covering impedes diffusion; also corrected the worked solution to recognise capillaries in both alveoli and earthworm skin. In the current A5.1-s2 draft, the duplicate inspiratory pair occupied choices 1 and 3; replaced choice 3 with “Internal intercostals and diaphragm” and updated its distractor feedback. Both answer keys remain unchanged. A1 and A5 set 2 checks passed (3/3 and 4/4); finalization passed with 120 items and 0 failures after shuffling. No outstanding fixes or new factory issues. No git, blind pack, render or export commands were run.
