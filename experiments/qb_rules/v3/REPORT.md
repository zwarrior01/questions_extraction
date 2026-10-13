# Independent engineering review: AI question generation for Units and Measurements

Reviewer: Claude (Opus 5.5), 2026-10-12. Branch `pilot/qb-motion-in-a-plane`, nothing pushed, nothing in production
touched. Every claim below is labelled **[confirmed]** (checked against code, data or by hand), **[measured]** (from a
pre-registered run, with its sample size), **[hypothesis]** or **[recommendation]**.

## Summary

**Diagnosis [confirmed].** The pilot's answers were almost always right (0 wrong keys in 72 items checked by hand) and its
questions were mostly not usable. The dominant defect is that the question states the knowledge it is meant to test
(15 of 30 new v2 items in the stem, 6 more in their assumptions), which no gate, judge or blind solver detected. The
rulebook cannot prevent this because it never says what an item may state and what it tests. The reported 3/10 to 6/10
improvement does not hold up under one fixed rubric. The v2 gates approved 17 of 30 new items, of which 13 are unusable.

**What I built.** v3 inverts control: code owns the problem, the answer and distractors computed from named mistakes,
with explicit "must state" and "must not state" lists per item model; Muse (the same model as v2) writes only the
words, through slots it cannot change. 7 item models cover 10 UM rules, including 5 rules no earlier experiment touched.

**Measured, pre-registered (PREREG.md, committed before generation).**

| | v2 (frozen) | v3 |
|---|---|---|
| Usable (accept or minor edit), six shared topic families | 5/18 = 28% (95% CI 13-51%) | **34/36 = 94% (82-99%)** |
| Same, if v2's assumptions are shown to students | 2/18 = 11% | 34/36 = 94% |
| Held-out rules (never used in tuning) | n/a | 10/11; `dim_const` 6/6 |
| Wrong keys | 0/30 | 0/42 |
| Items that print the tested knowledge | 15/30 (+6 via assumptions) | 0/42 |
| Precision of automatic approval | 4/17 = 24% | 40/42 = 95% |
| Difficulty label exactly right (my judgement) | 14/30 | 33/42 |
| Generator cost per item (Muse) | $0.0040 | $0.0005 (+ unpriced DeepSeek/Gemini checks, ~1.3k tokens/item) |

All pre-registered expectations (H1-H5) were met. **Read these numbers with the limits in section 6**: one reviewer
(me), who also designed v3 and the rubric, with only partial blinding; v3 covers only the computable UM skills; and the
v3 verifier approved all 42 of its own items, so its quality came from construction. Its ability to reject was shown
only on planted defects.

**Judgement.** The architecture is sound and ready for a larger UM pilot with your audit. It is **not** ready to
generate thousands of items unattended. Before Motion in a Straight Line and Motion in a Plane: an owner audit of the
review sheet, conceptual item types (A-R, statements, classification) built on a verified proposition bank, a
diversity budget, and an interactive step type for dimensions.


---

## 1. What exists (three systems, not one)

The repository contains three question-generation systems, and the experiment under review is only one of them:

| System | Where | Who decides the physics | How answers are checked |
|---|---|---|---|
| Production generation | `backend/services/llm_generation_service.py`, `item_writing.py`, `solve_records.py` | the LLM | Gemini verifier; optional `solve` record from which code derives the answer and the interactive flow |
| Template families (Motion in a Plane, 130 served instances) | `experiments/qb`, `frontend/notes/qb-generic.js` | Claude-authored templates; Muse only drafts wording | engine checks + independent Python reference |
| Rule-based pilot (the subject of this review) | `experiments/qb_rules` (v1, v2) | the LLM, from a one-line rule | v2: a solver that reads a `spec` the same LLM wrote in the same call; Muse judges |

**[confirmed]** The template-family system already embodies the stronger design (code owns the problem, the model
words it), but its families are hand-authored and its owner review found repetition and layout leaks. The rule-based
pilot inverted that control and lost what made the templates reliable.

## 2. Diagnosis of the existing pilot

### 2.1 The rulebook is an index, not a specification [confirmed]

Of the 24 fields per rule, 9 are identical boilerplate across all 68 rules (`correct_option_logic`,
`originality_constraints`, `answer_uniqueness`, `variation_dimensions`, `status`, `rule_version`, `provenance`,
`human_approval_required`, `subject`). The UM rules carry kinematics boilerplate ("specify coordinate conventions,
initial/boundary conditions"). What varies per rule is about six short phrases (topic, micro-skill, misconception,
representation, a one-line construction instruction, a verification-method name).

What a generator needs and the rulebook cannot express:

- **What the item tests vs what it may state.** No field says "the dimensions of surface tension are the tested
  knowledge; never print them" versus "the order-of-magnitude threshold is a convention; always print it". This single
  gap produced most of the defects below.
- **The error model.** Misconceptions are named in words, so distractors are imagined by the LLM rather than computed.
- **Difficulty drivers.** L1-L5 are attached to rules, but difficulty belongs to items and comes from structure
  (a triangular vs a coupled exponent system, a hidden intermediate, an inverse question), not from the rule name.
- **Variation structure.** "Change reasoning objective, givens, mathematical family" is the same sentence for all 68.
- **Exam profile.** One L1-L5 scale for school, NEET, JEE Main and Advanced.

Some rules are themselves weak constructs: PHY-UM-06's micro-skill is "apply *stated* rounding method", which can
only produce reading-comprehension items.

### 2.2 The reported improvement (3/10 to 6/10) is not supported [confirmed]

I re-solved all 22 pilot items by hand and labelled them under one written rubric (`eval/RUBRIC.md`,
`eval/gold_pilot_items.json`). Every key was correct in both v1 and v2: correctness was never the problem.

| | v1 originals | v2 fresh |
|---|---|---|
| Usable (accept or minor edit), assumptions hidden from students | 2/10 | 4/10 |
| Usable, assumptions shown | 1/10 | 3/10 |
| Approved by the v2 gates ("ready for human review") | n/a | 7/10, of which I would reject 3 |

With n = 10 per arm these differences are noise (Wilson 95% intervals overlap almost entirely). Two of my v1 labels
(a "pick the longest option" cue) were added after a detector flagged them; that change lowered v1, and it is disclosed
in the gold file. The comparison in the earlier report also mixed different items (originals vs a fresh batch),
recalibrated gates after seeing the fresh results, and used one model as generator, judge and blind solver.

### 2.3 The dominant failure: the question states what it is meant to test [confirmed]

The v1 prompt asked for "every needed constant, convention and rounding rule in assumptions"; v2 added "every convention
the answer depends on is stated" and a deterministic check that rewards convention words. The generator complied by
printing the tested knowledge:

| Item | What the stem or its assumptions state |
|---|---|
| v2 UM-01 (base quantities) | the complete list of SI base quantities and base units |
| v2 UM-06 (rounding) | the full round-half-to-even algorithm |
| v2 UM-09 (uncertainty in a difference; misconception: subtracting errors) | "absolute uncertainties always add" |
| v2 UM-10 (error in a product) | the propagation formula ΔY/Y = Σ\|p_i\|Δx_i/x_i |
| v2 UM-03 (unit conversion), assumptions | the conversion formula with a = 1, b = 2, c = -3 |
| v2 UM-16 (power law), assumptions | the dimensional formulas of every quantity |

7 of 10 v1 items and 7 of 10 v2 items leak through the stem or the assumptions. No gate caught any of them: the
LLM skill judge passed **10/10** v2 items, including UM-06 where its own note says the student "must apply the *stated*
round-half-to-even rule". The blind solver agreed 10/10 because a leaked item is easier to solve. **A blind solve rewards
leaks.** A further schema problem: production question objects have no assumptions field, so whether the assumptions
are shown to students was never decided, and the verdict on 4 items depends on it.

### 2.4 Other defect classes [confirmed]

- **Convergence cue**: in v2 UM-16 (fresh and regenerated) each distractor changes one exponent of the key, so the key
  is the component-wise majority and can be picked with no physics. Not caught by any gate or judge.
- **Length / unique-form cues** in v1 (UM-01, UM-02, UM-05, UM-10): the key is the longest option or the only one with a
  different form.
- **Spec-stem divergence**: v2's solver checks the `spec`, written by the same model in the same call. When the two
  disagree the solver tests the wrong artefact (UM-01, UM-05, UM-10 in v2).
- **Difficulty**: the "L4" power-law items are L2 (triangular systems). In the knowledge base built for v3, only 5 of
  24 real power-law relations give a coupled system at all; the rest are solved one exponent at a time.
- **Physics plausibility**: an invented law (v2 regen UM-16), a plastic with density 7.1 g/cm³ (v1 UM-10).

### 2.5 Is the verification trustworthy? [confirmed / measured]

Not as built. It checks whether the answer is right, and the answer was almost always right. It does not check whether
the item tests anything. The LLM judges are same-vendor, unrepeatable (the earlier report observed this), and on the 10
fresh items their skill, distractor and difficulty verdicts had no discriminating power: they passed everything I would
reject. Nobody had measured any verifier's recall; section 4 does.

## 3. The v3 architecture and why

### 3.1 Principle: put each decision where it can be verified

| Decision | Who makes it in v3 | Why |
|---|---|---|
| Physics, numbers, answer | code (item model + knowledge base) | exact and testable; a key cannot be wrong unless the model is |
| Distractors | code: each one is the result of a **named, computed mistake** (wrong dimensions for surface tension, inverted unit ratio, forgetting the power of a squared quantity...) | a distractor is plausible because a real mistake produces it, and its feedback is known |
| What the stem must state / must not state | the item model, explicitly | stops the leak at the source |
| Difficulty | structural drivers (coupled vs triangular system, inverse question, hidden intermediate, unfamiliar quantity) | difficulty from demand, not length |
| Anti-cue constraints | code: no component-wise-majority key, uniform option notation, key rank balanced across the pool, the rule's central misconception must be among the distractors, every exponent must vary across options | each constraint exists because a real defect was found |
| Wording and situation | LLM (Muse), through slots | language is what LLMs do well; slots stop it changing numbers or maths |
| Verification | generic cue checks, record checks, cross-vendor ask round trip, two blind solvers, a critic | different vendors from the writer; each check measured below |

This is the established method of automatic item generation (cognitive model, item model, generated items) with an LLM
for the surface. The expensive, expert part (an item model) is reviewed **once** and then yields many items; human
review moves from every item to every item model. The existing Motion-in-a-Plane template families are the same idea
hand-written in JSON; v3 adds the error model, the leak contract, computed difficulty drivers and LLM-varied wording.

### 3.2 What was built (`experiments/qb_rules/v3/`)

| File | Content |
|---|---|
| `kb.py` | dimension algebra (exact fractions); 48 quantities with correct and **commonly mistaken** dimensions; 24 physically real power laws, each validated to give a unique solution equal to the textbook exponents |
| `models/*.py` | 7 item models, 25 variants: `dim_power` (UM-13/16), `unit_sys` (UM-03/18), `err_prop` (UM-10/11), `abs_unc` (UM-09), `sigfig` (UM-05), `dim_const` (UM-14/15, held out), `dim_equiv` (UM-02) |
| `common.py` | candidate errors, distractor selection under anti-cue constraints, number formatting |
| `realize.py` | the writer prompt; the writer never sees the answer or the options |
| `verify.py` | generic checks (usable on any MCQ, including v1/v2), record checks, cross-vendor checks, decision |
| `test_models.py` | offline tests: keys re-derived independently, rendering valid for every variant and 40 seeds, implied values physically plausible |
| `run.py`, `mutate.py`, `leak_paraphrase.py`, `packet.py`, `review_sheet.py`, `analysis.py`, `export.py` | generation, seeded-defect tests, blinded packet, owner review sheet, analysis, export |
| `eval/` | rubric, gold labels for the 22 pilot items, labels for the 72 evaluation items, results |
| `runs/` | every run with every model reply, decision, usage and code hashes |

Development surfaced its own bugs. Reading the 35 development items (all of which **passed** verification) and the
offline smoke-test output found about a dozen defects in my item models that no check caught. Examples: a power law rendered as Δp/l^a instead of (Δp/l)^a; TeX
outside maths; a pendulum implying g = 7.0 m/s²; cues my own constraints created (the key always the largest
"maximum error", then always in third position). Each was fixed in the item model, so every later item inherits the fix,
and each became an offline test or a constraint.

## 4. Verification: what each check can and cannot do [measured]

### 4.1 Planted defects (only in items the stack had approved, so a catch is caused by the defect)

| Planted defect | v3 stack | v2 stack (gates + Muse judges) |
|---|---|---|
| wrong key | 42/42 (blind solvers) | 17/17 |
| duplicate option | 42/42 | 17/17 |
| cue (majority pattern or key-only clause) | 42/42 | 11/17 |
| a given number changed | 24/24, by construction: a v3 writer cannot type numbers | 5/9 |
| required convention deleted | 15/15 (3 more were harness errors and are excluded) | 1/7 |
| **leak sentence (my wording)** | 42/42, but circular: the patterns and the sentences have the same author | 1/12 (the skill judge flagged none) |

### 4.2 Leak detection, measured honestly

> **Erratum (2026-10-13, found during the validation experiments).** The critic-on-pilot figures (2/6 hidden, 0/14
> shown) are **void**. In `runs/critic_on_pilot.json`, 15 of 23 hidden-reading calls and all 23 shown-reading calls
> returned a Gemini HTTP 429 "spending cap exceeded" error, and the analysis counted an error as "no leak found".
> What remains valid: the v2 skill judge passed leaking items (v2's own run files), and on paraphrased leaks the critic
> flagged 39/42. Whether an LLM critic detects real, condition-phrased leaks is **not established**; it is re-measured
> in `../v4/exp2_verification/`. Separately, v3's `decide()` treats a critic call that errored as a pass (fail-open).
> No critic call errored in the v3 evaluation run (`runs/eval.json`: 0 errors), so the v3 results are unaffected, but
> the defect is real; new code fails closed.

| Test | Deterministic patterns | Gemini critic |
|---|---|---|
| Leak hints written by another vendor (GPT-6 Luna), 42 inserted sentences | 11/42 | 39/42 |
| The **real** leaks in the 22 pilot items, assumptions hidden (6 gold leaks) | n/a | 2/6, plus 3 false alarms on 17 clean items |
| The real leaks, assumptions shown (14 gold leaks) | n/a | **0/14** |

**Conclusion [measured].** Post-hoc review, by pattern or by LLM, does not reliably catch the leaks that actually occur:
they are phrased as reasonable conventions. Leaks must be prevented by construction (the writer never receives the rule;
maths only through slots; per-model must-not-state lists) and checked by a human once per item model. The v3 critic is
still useful for blunt hints and is kept, but no claim of automated leak detection is made.

### 4.3 Other measured properties

- **Generic cue checks** (option form, length, convergence, key in stem) found all 6 cues in the 22 pilot items with no
  false alarms. Two of those six gold labels were added after the check flagged them (disclosed in the gold file).
- **Blind solving** catches wrong keys (100% when planted) and nothing else useful: it passed every leaked item.
- **Robustness**: the frozen v2 pipeline crashed on 2 of 4 batches (an unparseable number in its own spec raised an
  exception in the realism gate, and v2 saves only at the end, so 20 items were lost). The third batch was run with a
  one-line wrapper that records such a crash as a gate failure; disclosed in PREREG deviations below.
- **Difficulty**: within one level for 42/42 v3 and 29/30 v2 items; exact for 33/42 and 14/30. These are my
  judgements, not calibrated data.
- **Diversity**: 31 distinct structures in 42 v3 items. Repeats: three perimeter items, two identical deep-water-wave
  items (one counted unusable), two glycerine-viscosity conversions. v2 repeated whole constructs across batches
  (three "count the copper atoms" items, the same "surface tension and spring constant" key in all three UM-02 items).
- **Positional cue**: "pick the largest value" finds the key in 30% of numeric items in both arms (chance 25%).
- **Platform**: all 42 v3 items export to the production question object (`export.py`) and pass the production linter
  (`question_quality.lint_question`) with no issues.

## 5. Deviations from the pre-registration (all disclosed)

1. v2 batch `rep2` and its rerun `rep2b` crashed (section 4.3); the third v2 batch is `rep2c`, run through
   `v2_safe_run.py` (exceptions in v2's realism gate recorded as failures; generation and gate logic unchanged).
2. In `mutate.py` the v2 output name was changed so batches could be run separately; the convention-deletion harness
   removed the wrong occurrence in 3 v3 items, which are excluded rather than counted as misses.
3. Rubric interpretation decided during labelling and applied to both arms: dimensional formulas printed in a
   power-law stem are coded SKILL (major), not LEAK; positional patterns are measured at pool level, not coded per item;
   STYLE-only items count as "accept" (the rubric's rule), even when the wording needs polishing (one v3 item is garbled).

## 6. Limitations [confirmed]

- **One reviewer, not blind.** I designed v3 and the rubric and labelled both arms. v2 items are recognisable (they have
  an assumptions list). The leak problem was found in the pilot before v3 existed, which reduces but does not remove the
  bias. The owner review sheet (`eval/review_sheet.html`, `eval/owner_labels.csv`) exists so you can audit a sample.
- **Coverage.** v3 covers the computable UM skills. Conceptual rules (UM-01, 04, 06, 07, 08, 12, 17, 19, 20) need a
  different item model (section 7). The comparison is on the six shared families; v2's worst families (UM-01, 06) are
  outside it.
- **Depth.** v3 items are clean, but most are L2-L3. Only the coupled exponent systems, the error budgets and two
  dim_const forms reach L4. "Usable" means defensible and testing the intended skill, not "as rich as the best
  publisher items".
- **Small n.** 36 vs 18 on the primary comparison; the gap (94% vs 28%) is far outside the intervals, but per-family
  rates (n = 6 or 3) are not reliable.
- **No students.** Difficulty and distractor plausibility are expert judgements; only response data can calibrate them.
- **Same-session tuning.** The item models were developed and evaluated in one session by the same agent; the held-out
  rules test transfer of the method to new rules, not to a new author.

## 7. Recommendations

**Adopt [recommendation]**
1. Item models as the unit of authoring and review. Each model: knowledge, error model (computed mistakes), must-state
   and must-not-state lists, difficulty drivers, anti-cue constraints, offline tests. Review once, then generate.
2. LLMs for wording, situations and for **drafting** new item models and knowledge-base entries, which code then
   validates (as `kb.validate()` does for power laws). Do not let an LLM author answers, distractors or difficulty.
3. Retire the 68-rule rulebook as a generation input; keep it as a coverage index. Replace each rule by a construct
   card: tested knowledge, allowed givens, central misconception with its computation, difficulty drivers per exam
   profile (school, NEET, JEE Main, JEE Advanced).
4. Keep the measurement discipline: pre-register, freeze code, seeded defects for every new check, paraphrase tests
   for any leak or cue detector, blinded packets, and an owner audit sample before any claim.

**Build next, in order**
1. Owner audit of `eval/review_sheet.html` (at least 20 items from both arms) to measure my agreement with you.
2. A proposition-bank item model for conceptual items: verified true statements and misconception-negations with their
   reasons, from which A-R, statement-set and classification items are assembled and their truth computed. This covers
   the UM rules v3 does not.
3. A diversity budget per model (cap per structural signature; situations drawn without replacement).
4. The interactive layer: map `steps` and `slips` to the guided engine; add a dimension-vector answer type.
5. Then SL and MP: port the MP template families into this item-model form rather than writing a third system.

**Do not** [recommendation]: add more LLM judges to catch leaks or measure quality (measured above: they miss the real
cases); scale on blind-solve agreement (it rewards leaks); or compare pipelines on different item sets or after changing
the checks.

## 8. Readiness

| Question | Answer |
|---|---|
| Is the UM generation and evaluation process trustworthy and repeatable? | **For the computable skills, yes at pilot scale**: pre-registered, frozen, reproducible from seeds, with known error rates. Not yet confirmed by a second reviewer. |
| Ready to expand to SL and MP? | **Not yet.** First the owner audit and the conceptual item model. The method transfers (held-out UM rules 10/11), but SL/MP need their own item models; the MP templates are the natural starting point. |
| Ready for thousands per chapter? | **No.** Diversity and conceptual coverage are the limits, not cost: a v3 item costs about $0.0005 to word and seconds to verify. |

