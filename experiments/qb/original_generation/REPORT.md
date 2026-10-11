# Motion In A Plane original-generation pilot report

Status: **in review**. This is a small experiment, not a production bank, an
exam-equivalence claim, or a copyright-clearance opinion. No database content,
production note, deployment, saved attempt, existing bank or version was
changed.

## Outcome

Muse drafted 30 original candidates from the source-free abstract profile and
precomputed original case tuples. Twenty-nine passed the generation contract;
one was rejected because a declared wrong component operation produced the
same value as the correct operation for that tuple. It was not repaired or
replaced. The accepted set contains 19 numerical and 10 select-all decision
questions across six families.

The browser payload is the existing `qx-guided-plan/v2` contract. It uses the
existing matching, tabs, hints, worked reveal, mistake-first numerical checker,
5% guided-final tolerance, strict independent submission, supplied figures and
complete-solution view. The browser receives stored values and performs no
physics derivation.

## Collective chapter profile

The full source-free profile is in `chapter-profile.json`. Its main judgement is
that this collection emphasises symbolic/qualitative comparison and necessary
conditions more than direct substitution. Core concepts are vectors and their
components, two-dimensional kinematics, projectile comparisons and constraints,
and uniform circular motion. Typical prerequisites are signed components,
trigonometry, algebra and one-dimensional kinematics.

Estimated balance: about two-thirds qualitative or symbolic and about one-third
direct or linked quantitative. Comparison/implication reasoning and
multi-statement formats are prominent. Estimated difficulty is centred on
intermediate items, with smaller foundational and advanced groups. These are
reviewer estimates, not measured source weights or validated exam levels.

The profile was derived collectively from 27 question-only database records.
No answer, answer-key, explanation or stored solution field was retrieved.
Eleven of those records carry an AI-generated flag, and most lack a preserved
source question number, so collection fidelity and completeness were not
independently checked against the PDF. Both database links exist, but only
question records were used. The database records no licence; permission remains
pending.

## Distribution

| Dimension | Count |
|---|---:|
| Accepted / rejected | 29 / 1 |
| Numerical / decision | 19 / 10 |
| Vector projection | 5 |
| Resultant by components | 4 |
| Average velocity in 2-D | 5 |
| Constant acceleration in 2-D | 5 |
| Projectile comparisons | 5 |
| Uniform circular-motion reasoning | 5 |
| Foundational / intermediate / advanced (estimate) | 3 / 24 / 2 |

The planned 6 / 18 / 6 difficulty spread was not achieved. The result is more
strongly concentrated at the estimated intermediate level and has less advanced
constraint/inverse work than intended.

## Correctness and ambiguity

Independent Python recomputation passed all 29 retained items. For the 19
numerical plans it checked answers, intermediates, distractor rules, units,
signs, positive domains, rounding, answer uniqueness, wrong-method collisions
and vector-figure parameters. The 10 decision keys were recomputed from their
declared physical conditions.

All 10 conceptual items were then read option by option. Reviewer judgement:
their keys are correct, distractors have a single intended interpretation under
the stated assumptions, and no material ambiguity was found. This human/model
judgement is distinct from the computational checks and is not subject-expert or
owner approval.

Numerical correct-option and formula-choice positions are deterministically
mixed. Named mistakes are checked before the guided 5% tolerance. Intermediate
steps, formula choices, conceptual items and independent attempts have no
percentage tolerance.

## Similarity screening

Performed against the private question-only collection:

- exact and near-exact normalised wording;
- number-normalised wording;
- distinctive shared phrases;
- manual scenario, reasoning-structure and option-pattern review.

No lexical or distinctive-phrase flag fired. Nineteen items are recorded as
`pass`. Ten remain `manual_review`: the five same-speed projectile-comparison
items and five UCM statement items use standard select-all structures that also
occur in the source collection. Their contexts, wording, angles and statement
mixes are independently designed, but the structural overlap should remain
visible to the owner. Shared formulas and standard problem types were not
treated as evidence of copying.

Semantic embedding similarity was not performed because this experiment did
not find an existing practical read-only path that avoided unnecessary external
processing. No embedding score was invented. Closest-source IDs and private
screening details stay outside Git. Similarity screening is a risk filter, not
proof of copyright clearance.

## Critical comparison with the source collection

The scores below are **reviewer judgements on a 1–10 scale**, where a higher
score means the generated sample more closely approaches the observed source
collection on that dimension. They are not validated Exemplar equivalence.

| Dimension | Score | Reason |
|---|---:|---|
| Depth | 5/10 | Several numerical items link three steps and the decisions compare dependencies, but the set lacks rotated geometry, inverse constraints and extended multi-part synthesis. |
| Reasoning | 6/10 | It tests signs, component combination, average velocity, independent axes and comparison logic. Much of the numerical set still follows a visible calculation path. |
| Misconceptions | 7/10 | Named sign, sine/cosine, vector-magnitude, time-factor and constant-speed misconceptions receive concise feedback. The set does not yet probe enough alternative conceptual interpretations. |
| Distractors | 7/10 | Numerical distractors are recomputed wrong methods and conceptual distractors are plausible. One collision was correctly rejected; distractor quality has no student-response evidence. |
| Variety | 6/10 | Six families, varied contexts, numerical and select-all formats provide breadth, but five cases per family make the structures repetitive and matching/written/figure-reading formats are absent. |
| Estimated difficulty alignment | 5/10 | Most retained items appear intermediate, with only two estimated advanced items. The source collection appears to have a wider tail of constraints and non-standard geometry. |

## Muse usage

- Model: `muse-spark-1.3-contributor`
- Calls: 7, one family or small batch per call
- Provider-reported input tokens: 14,674
- Provider-reported output tokens: 47,625
- Recorded cost: **$0.0109924** at $0.10/M input and $0.20/M output
- Provider-call elapsed time: **446.888 seconds**
- Paid retries: 0
- Local JSON syntax repairs: 5 repeated extra closing braces in one five-item response
- Pilot cap: $0.10

The cap check ran before every call. Provider usage was available for every
call. No claim is made about Codex or Claude allowances, costs or reset times.

## Remaining weaknesses and smallest next step

The sample is too concentrated at intermediate difficulty, has only six
question structures, and leaves 10 similarity decisions for owner review.
Conceptual correctness has not been checked by an independent subject expert,
and the source collection itself was not verified against its PDF. The browser
data necessarily exposes answer keys, so this is practice rather than secure
assessment.

The smallest next step is an owner/physics review of the five representative
plans and the 10 `manual_review` similarity cases. If accepted, add one bounded
three-item batch testing an inverse or constraint family; do not expand the
whole chapter until that harder family and the interaction are approved.
