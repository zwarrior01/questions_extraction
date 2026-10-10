# Claude review request: LLM-authored Motion in a Plane pilot

Please review before implementing further changes. Give an independent opinion as a physics teacher and software architect. Your verdict should help us finish this chapter with a finite scope, not restart the engine or begin an endless series of reviews.

Repository: zwarrior01/questions_extraction
Branch: pilot/qb-motion-in-a-plane
Implementation commit: a4eedc31d88ce7ba8d9fb601fd87df7c7d310499
Compare with parent: 5983d70a1089f2a07fc1a53228833d8e06da7b81
This review-request commit contains documentation only.

## What the user wants

The LLM authors reusable JSON blueprints AND complete consistent case sets: givens, correct values, options, concise calculations for options, interactive solving steps, hints and figure parameters. Do not draw distance/time/speed independently from lists. Browser tools present the supplied content; they do not derive physics answers. Independent maths validation before publication is required and is compatible with this architecture.

Reuse existing notes tools: identify givens by matching, select a symbolic formula, show green known/red target/amber other unknown quantities, substitute, and enter an answer. Figures receive explicit parameters, rather than guessing from question prose. Explanations should be short and interactive; help should appear when requested, with no answer revealed before the relevant task.

Start with isolated relations and increase difficulty through reasoning patterns observed in reference questions, rather than treating extra formulas or bigger numbers as automatically harder. Fresh independent questions must test transfer; guided completion is not mastery.

## Delivered and measured

The new trial contains 6 families, 9 variants, 18 consistent case sets and 27 questions: components, circular acceleration, level-ground projectile time/range, horizontal release, range comparisons and river headings. All are in_review. The older calculation-driven chapter collection is separate: 380 served questions plus retired versions. Do not describe old-format coverage as already converted to the new format.

Muse: 5 calls, including 1 failed call; 4,748 input tokens, 88,426 completion tokens; USD 0.01816 at confirmed USD 0.10/input-million and 0.20/output-million. Build/check phase: 31.3 minutes. There were 29 editorial field corrections; this is not 29 incorrect questions. Codex billing counters are unavailable. Runtime LLM usage is zero.

Reported validation: 10 Python tests, 10 Node tests, 5 browser tests covering all 27 guided flows, 261 arithmetic traces, 552 KaTeX expressions with zero errors. Verify relevant claims; do not simply repeat them. Broader equivalent-unit/fraction entry, owner approval, student learning and complete chapter/exam coverage are not established.

## Read first, then inspect selectively

- experiments/qb/case_authoring/README.md
- experiments/qb/case_authoring/report.json, sources.json and review.json
- experiments/qb/CHECKPOINT.md and REVIEWER_HANDOVER.md
- frontend/notes/llm-case-flow.js and llm-case-pilot.html
- changes to frontend/notes/solve-view.js and solve.css
- experiments/qb/case_authoring/schema.v1.json, check.py and trace.py
- experiments/notes_gen/tests/*llm_case*
- earlier COVERAGE.md, BENCHMARK.md and chapter templates only as needed

Do not repeatedly dump full historical pools or provider replies. Read one example per variant, all changed shared logic, the review edits and focused edge cases. Expand inspection when a concrete concern justifies it.

## Questions to answer

1. Is this revised authoring/presentation approach a sound way to scale? What is genuinely reusable and what still needs subject-specific work? Compare with the earlier calculation-driven approach using evidence, not unsupported efficiency promises.

2. Find correctness and teaching problems: answer leaks, predictable option order/magnitude, misleading distractors, unit/sign/rounding mistakes, inconsistent displayed working, missing givens, inappropriate realism and weak hints. Check formula colours and supplied figure parameters. Do not infer a student's method solely because their number resembles a known mistake.

3. Review grading: correctness versus 5% guided close acceptance, retry/hint records, independent questions without percentage tolerance, near-zero/sign handling and multi-part completion. Could a conceptual mistake be waved through? Could a legitimate alternative be rejected? State what is implemented and what is only recommended.

4. Make ONE chapter coverage checklist. Compare the new trial AND the earlier bank with reference reasoning patterns, clearly separating:
   - concept/relationship;
   - reasoning demand;
   - representation (words, vectors, diagrams, graphs);
   - response format (single/multiple choice, numerical, matching, error analysis, short explanation).
Mark each as covered in the new format, partial, available only in the older format, or missing. Do not assume the generic missing-types list in our chat means those types are absent from the older bank.

5. Inspect lawfully accessible NCERT Exemplar and official past papers to understand their reasoning and assess our coverage. Source IDs, links and abstract skill tags are sufficient for records; do not copy existing stems, options or figures or send source question text to a model. Public availability is not a reproduction licence. Separate CBSE textbook/core, NEET, JEE Main and optional JEE Advanced extensions. Verify syllabus year and source access; do not claim current official alignment from older documents.
The official Exemplar source already inspected is:
https://ncert.nic.in/pdf/publication/exemplarproblem/classXI/physics/keep304.pdf
App chapter 3 corresponds to printed Exemplar chapter 4. Existing associations are mostly partial/prerequisite coverage, not proof of equivalence. If Aakash or other institute material is unavailable, say which material the owner should upload; do not claim institute equivalence.

6. Recommend the smallest completion plan: fix real blockers, reuse/convert existing useful families, and add only demonstrably missing core reasoning/representations. For each batch list its purpose, reusable parts, estimated effort and validation. Preserve saved attempts and immutable historical versions. Define what "chapter complete for a student trial" means separately from "validated exam difficulty" and optional advanced extensions.

7. Suggest cost improvements. Separate measured Muse tokens/cost, engineering effort and unavailable Claude/Codex billing. The 100,000-question USD 67 projection applies only to the measured numerical mix; it is not a Classes 6–12 quote. Recommend a small additional-case trial on an approved blueprint to measure marginal reuse cost. Avoid paid calls during this review. Do not invent five-hour usage/reset figures if you cannot access them.

## Deliver the review simply

Begin with a short plain-language verdict. Then:
- ranked findings with file/variant evidence, labelled verified or judgement;
- the single coverage checklist;
- a short plan to finish the core chapter, with a clear stopping point;
- what the owner must review or supply.

Limit the initial plain-language summary to about 300 words; place technical evidence after it. State any checks you could not run. Do not deploy, migrate, write to the database, alter question content, merge main or make paid model calls. This stage is review and planning; implementation follows our discussion of your findings.
