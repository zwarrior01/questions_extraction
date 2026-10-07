# "Solve it": procedures for numericals and theory questions — plan (Oct 7 2026)

Prototype: `frontend/notes/solve-lab.html` (launch config `math-lab`, http://localhost:8014/notes/solve-lab.html).
Code: `solve-build.js` (pure, Node + browser), `solve-view.js`, `solve.css`; sample data `data/solve/samples.json`;
check `node experiments/notes_gen/solve_check.js [--verbose]`.

## 1. The idea

Each worked example or practice question carries one small **`solve` record**. Code turns it into five things:

| use | what the student gets | made by |
|---|---|---|
| **Watch** | the worked example, one step at a time; every decision posed as "Ask yourself …" | code from the record |
| **Solve along** | the student makes the decisions (≤ 5), mechanical steps are shown | code |
| **Try one** | numericals: same question, **new numbers**; theory: the exam MCQ. Hints on demand | engine (numbers) + code |
| **Diagnosis** | a wrong option is traced to the step that produced it | engine slips (numerical) / record structure (theory) |
| **Reflect** | confidence vs result, the slipped step, "which step decided it?", a pattern card kept in **My methods** | code |

The model never writes a number it computed and never writes a drill: it copies values from the question and names
the formula; for theory it gives verdicts with reasons. Everything else is built, so template improvements reach
every question and nothing has to be re-generated.

In the notes this replaces the static `example` block's steps with a **Solve it** strip under the example:
`Watch · Solve along · Try one`. Practice / exemplar questions get **hints while answering** and **Reflect after**.
The order follows worked-example fading: watch the first example → solve along the second → try one → exemplar
(with hints) → reflect.

## 2. Numericals: the moves

| move | asks the student | shown |
|---|---|---|
| Picture it (situation) | what kind of motion / process is this? | — |
| Plan (≥ 2 stages) | which missing quantity links the stages? | stage map: goal ← needs ← givens |
| Given | **only the hidden givens**: "brought to rest" → v = 0, "same brakes" → same a | table, phrases highlighted in the question |
| Units | convert one value (wrong options: factor upside down, half-converted) | unit_chain explainer with cancelling |
| Relation | which formula (distractors = the formula's known confusions) | why this one: "contains exactly u, v, s and a, nothing else"; rearranged form |
| Predict the unit (simple Qs) | what unit comes out (km/h × h = ?) | units cancel line |
| Put in | — | values in colour per symbol + units line with cancellation |
| Work it out | the value (options = real slips, each with its reason) | result, "keep it exact" tip for ugly intermediates, engine's steps under "How" |
| Sense check | what the sign / size means | — |
| Answer · Shortcut | — | boxed answer; topper's way when one exists |

### How many steps for NEET / JEE questions — the rules (coded, not left to the model)
1. **A stage = one unknown found with one relation.** Stages = intermediate unknowns + 1. Each stage repeats
   Given → (Units) → Relation → Put in → Work out. A relation already used is shown, not asked again.
2. **Ask decisions, show mechanics.** At most `ASK_BUDGET = 5` asks per question, chosen by priority:
   plan > key hidden given > relation > final value > other hidden givens > units > sense check > unit > situation.
   Everything else is shown. More than 5 real decisions means the example should be split in two.
3. **Ask a value only when it is the final answer or a clean number.** −625/144 m/s² is shown with "keep it exact".
4. **Plan map whenever there are ≥ 2 stages** (the JEE skill is choosing the route, not the arithmetic).
5. **Shortcut last**, never instead: the topper's way (s ∝ u²) after the full method.

Typical size: NEET 1–2 stages (5–8 steps, 4–5 asks), JEE Main 2–3 stages (10–14 steps, 5 asks), JEE Advanced
3–4 stages + a concept stage ("which law applies here?") — split into two linked examples if over 5 decisions.

### Slips (wrong answers the engine can make)
Per formula, a table of known slips computed from the same values: unit not changed first, forgot the 2 in 2as,
v − u for v² − u², forgot ½, forgot to square t, upside-down division, dropped minus sign. They give
(a) MCQ options for every compute step and every Try one, (b) **verified diagnoses** of stored MCQ options: the
exemplar sample's three wrong options are all explained this way, no model needed. This replaces most of the
mistake-drill pilot's model-written mistake plans (Oct 4); the model is only needed for wrong options no slip
reproduces.

## 3. Theory questions: a procedure per format

| format (NEET) | procedure the student practises | what code derives |
|---|---|---|
| **Combination options** ("which are phagocytic?") | decode the key word → judge each item once → options with a wrong item strike themselves | the answer (the only all-right option); which item sank a picked option |
| **How many statements are correct?** | judge each T/F on its own, write the fix for each false one, count at the end | the count → option; "you counted one too many: which statement fooled you?" |
| **Assertion–Reason** | A alone → R alone → read "A **because** R" aloud | the option from three booleans; the gate a picked option got wrong |
| **Why / how (board, descriptive)** | build the cause → effect chain (one card is a misconception trap) → model answer with examiner keywords | keyword check of the student's own answer |
| Match the following *(next)* | match the sure pairs first, then eliminate options | answer from the pairs |
| Sequence / order *(next)* | anchor first and last, then the middle | answer from the order |
| Diagram labels *(next)* | uses the figure tools' part links | — |
| Single-correct "which is incorrect" | eliminate: judge each option with a reason | same as combination options |

The record holds a verdict + one-line reason + note reference per item, so the theory "solution" is checkable:
if the derived option differs from the stored key, the build fails (a free answer-key audit for the bank).

## 4. Reflect: what it is for
- **Calibration**: "how sure will you be?" before answering; reflect says sure-and-wrong is the most useful mistake.
- **Locate the slip**: the path of moves with the slipped step red and hinted steps amber.
- **Self-explanation**: "which step decided this question?" — the record's `key_move`.
- **Transfer**: a practice question that `mirrors` a worked example shows both paths side by side ("same moves").
- **Pattern card** ("when … → do …") saved to **My methods** — a deck for spaced review later.

## 5. The record

Numerical (model writes; values only copied from the question):
```json
{ "kind": "numerical", "problem": "...",
  "given": [{"sym": "v", "value": "0 m/s", "from": "brought to rest", "hidden": true, "stage": "a", "label": "v_1",
             "key": false, "ask": null}],
  "stages": [{"id": "a", "formula": "eq3", "find": "a", "label": "a_1", "given": {"u": "72 km/h", "v": "0 m/s", "s": "20 m"}}],
  "situation": {"prompt", "choices", "answer", "why"}, "plan": {...}, "check": {...},      // optional asks
  "answer_as": "magnitude", "answer_note": "...", "insight": "...",
  "pattern": {"when": "...", "do": "..."}, "key_move": "given", "mirrors": "n2",
  "options": [...], "correct": 0 }                                                        // bank MCQs only
```
Theory: `eliminate {members[{name, verdict, why}], options[[names]]}`, `statements {statements[{text, verdict, why,
fix}], options}`, `assertion_reason {assertion, reason, a_true, r_true, explains, why{a, r, link}}`,
`chain {links[], traps[{text, why}], model_answer, keywords[{word, any[]}]}`; all with `cue`, `note`, `pattern`,
`key_move`.

Code checks before anything is stored: engine solves every stage; `expect` / stored key matches; every `from`
phrase occurs in the problem text; theory answer derivable and equal to the key; ask budget applied.

## 6. Pipeline and cost (proposal)
- **Offline, once per worked example and per unique bank question** (embeddings dedupe ~27% near-copies): Muse 1.3
  writes the record (pilot: plans cost ≈ $0.0005 each, 11/11 right) → `solve_check` → Jev yes/no on the text fields
  (why, pattern, fix) → Claude reviews a sample per chapter, like `fill_see.py`.
- **Live: $0** — walkthrough, twins, slips, diagnosis and reflection are code.
- Store: `block.solve` on note `example` blocks; `explanation.solve` on bank questions (practice + exemplar).
- Later: attempt rows (confidence, hints used, picked option, slipped move, key-move answer) → mastery per formula
  and per pattern; My methods in the DB with spaced review.

## 7. Gaps before chapters can use it
1. **Formula library** beyond kinematics: Laws of Motion (F = ma, friction, connected bodies), Work–Energy, Gravitation,
   circular motion, Ch 3 vectors/projectiles; chemistry mole/concentration (reuse `explainers-chem.js` formula
   engine). Each formula needs `confusions` and a few `SLIPS`.
2. Quantities beyond length/time (mass, force, energy, mol): extend `math-quantity.js` UNITS to more dimensions.
3. Graph / calculus / vector questions (x–t slope, area under v–t, components) — need figure-tool hooks.
4. Theory formats: match-the-following, sequence, multi-correct, diagram labels.
5. `fill_solve.py <chapter>` (model fills records, review file, `--apply`) and `notes.js` rendering of `block.solve`.

## 8. Decisions for the user
- Default entry in notes: **Watch** (example reads like the textbook) or **Solve along**?
- Ask budget of 5 — right for NEET? JEE Advanced examples may want 6.
- Does every worked example get Try one, or only those whose twin passes the realism check (no 360 km/h cars)?
- Theory first on which chapter (Bio Ch 15 Body Fluids has the most NEET statement / A–R questions)?

---

# Update (Oct 7, part 2): route-finder, two equations, the practice loop, local DB

## Engine: `frontend/notes/math-route.js`
- **Route-finder** `QXMath.route({given: {"u@1": …}, same: [["a@2","a@1"]], find, formulas?, pre?})`: quantities are
  `symbol@case`; a formula fires when all but one of its symbols are available; the cheapest chain wins (re-checked
  every pass, so a 1-stage route beats a 2-stage one). Output = stages + `signature` (`eq3:a>eq3:s`) and
  `method_key` (`eq3>eq3`). Records no longer list stages: the model writes values, phrases, links (`same_as`) and
  what is wanted. A record may still pin stages (the textbook's route); the build then reports the shorter one.
- **Two equations** (`simultaneous` tool): two formula instances sharing two unknowns → each checked to be linear
  (evaluated at sample points with exact fractions) → `p·u + q·a = r` → eliminate → back-substitute, every step shown.
  The route-finder uses it when no single formula has one unknown left. Interval questions need one **combine** step
  first ("64 m in the next 4 s" → 88 m in the first 8 s) — that is the key reading step and is asked.
- Slips grew: per formula (incl. average velocity), per chain (`eq3>eq3`: distance ∝ u, ∝ 1/u, unchanged), and
  inside two equations (the part instead of the total; interval length as t; ½ forgotten; the other unknown).

## The practice loop (`frontend/notes/solve-practice.html` + `solve-session.js`)
1. **Worked example**: the student walks its stored flow; each step is a choice and the saved answer guides
   (wrong → the reason, retry; two misses → shown). No values are typed.
2. **Practice**: question + options only; the server grades (the key never reaches the client).
3. **Wrong** → the slip that produces the picked option, then **this question's own flow** (same steps as the example).
4. **Check**: one unseen question of the same `method_key` (same signature first, near-copies excluded) as a plain
   MCQ: right = "you've got the flow"; wrong = method marked for review. No sibling left → (app) a new-numbers twin.

## Local DB (`experiments/solve_db/`) — nothing written to Supabase
| file | in production |
|---|---|
| `local_db/questions_snapshot.json` | 4 real `questions` rows (read-only copy, `snapshot.py`) |
| `local_db/questions_local.json` | 5 authored rows for methods the bank lacks (marked `solve_sample`) |
| `records.json` | what Muse would write per example / question |
| `local_db/question_solve.json` | **new table `question_solve`** (see `proposed_migration.sql`) |
| `local_db/note_examples.json` | the example block's `solve` object inside `chapter_notes.content` (no table) |
| `local_db/solve_attempts.json` | **new table `solve_attempts`**, written by main_server |

`node experiments/solve_db/build_local.js` builds every row (13 items, ~1.2 s, flows 2–8 KB each);
`python experiments/solve_db/server.py` (launch config `solve-db`, port 8016) serves the API and the page.

Results: all 13 build and check; the key check flags the two real "same brakes" rows (letter column B = 16 m,
stored text and engine = 32 m). 7 of 21 real wrong options are still unexplained (arbitrary distractors such as
"2980 cm"): they show "no known slip". Local API: ~3.5 ms server work, ~37 ms per call in the browser.

## Before the real DB
1. Review `proposed_migration.sql` (two tables, RLS on, service-role only so `correct_index` never reaches students).
2. Grade by `correct_text`, or rebuild flows after any option reorder.
3. main_server endpoints = the five in `server.py`; attempts follow the notes_attempts pattern.
4. Pipeline: Muse writes records per unique question (dedupe by embeddings) → `build_local.js` logic as a backend
   job → `needs_review` rows to Claude review → publish.

---

# Part 3 — theory questions in the same tables (2026-10-07)

Same two tables, same loop; `question_solve.kind` says which walk draws the flow. A theory record holds verdicts and
reasons only. Options and their order come from the bank row, and code reads them: AR wording in any order, "Two/Four",
"(i), (iii) & (iv)", "a(iv), b(i)". It then works out the answer, which is checked against both the stored answer text
and the letter column.

| method_key | kind | record | steps (Solve along) |
|---|---|---|---|
| `theory:assertion_reason` | assertion_reason | A, R, a_true, r_true, explains, why{a,r,link} | A true? → R true? → "A because R?" |
| `theory:how_many` | statements | statements[{text, verdict, why, fix}] | judge each → count |
| `theory:which_statements` | eliminate | members[{name, text, verdict, why, fix}] | judge → strike options → stop at one |
| `theory:match` | eliminate | columns + key{a:'iv'} + notes; code makes every pair | judge pairs → strike → stop at one |
| `theory:pick_one` (new) | pick_one | judged[{verdict, why, fix}] per option | what is asked? (code-made) → judge each → pick |

- **Striking:** a wrong member strikes the options that contain it. A right member strikes the options without it,
  but only when the answer lists every right member on offer (checked at build time). Rows that no remaining option
  uses are marked "not needed", so a 4×4 match takes about 3 judgements, not 11.
- **Diagnoses come from the structure:**
  - AR: the first step the picked option gets wrong (A, R or "because").
  - How many: counted n too many or too few.
  - Combination: the first wrong member it includes, or "leaves out (iv), which is true too".
  - Pick one: "that statement is true … the question asks for the one that is NOT correct".
- **Siblings:** a theory `signature` is `method@subtopic_id`, so the check question comes from the same subtopic first.
- **The flow carries the answers** (numbers or verdicts). `GET /question` now sends only the text and options.
  `GET /flow` returns the flow only after the student has answered that question, otherwise 403. main_server must do
  the same.

Local data:
- 18 real rows: Biology 11 Ch 1 The Living World, plus one Cell Cycle row (`snapshot.py`).
- Records in `records_theory.json`.
- 5 worked examples, written new for the local test.

Results:
- All 18 work out to the stored answer and agree with the letter column (no stale keys among them).
- In the browser, each family ran example → wrong answer → its own flow → check, with no errors.
- Server time: flow and check about 3–5 ms; answer about 28 ms (the JSON file write).

---

# Part 4 — solve records written at generation time: trial (2026-10-07)

- **Switch:** `backend/services/solve_records.py` holds the prompt block. It is off by default; turn it on with
  `SOLVE_RECORDS=1` or `generate_questions(..., solve_records=True)`.
- **Where the record goes:** it becomes `q_obj["solve"]`, so it travels inside `staged_questions.question_data` with
  no schema change.
- **Checker:** `experiments/solve_db/check_generated.js` reports, per item, whether the record reproduces the item's
  own key.
- **Runner:** `experiments/solve_db/gen_trial.py` (staging off: Supabase is only read).

**Physics 11 Ch 2, 24 questions over 5 calls (Muse 1.3):**
- **Theory: 15 of 15 checked.** That is 3 match, 4 true/false, 4 spoken theory, 2 combination statement sets,
  1 assertion–reason and 1 pick-one. The 2 statement-set failures in the first pass were a parser bug
  ("I and III only"), now fixed.
- **Numericals: 0 of 9 engine-checked.** All 9 fell back to `formula_text` because exam-level items go beyond the
  formula library:
  - vertical throw from a height (quadratic in t, g with sign)
  - distance in the nth second
  - train crossing (relative speed plus the sum of lengths)
  - reaction distance plus braking distance
  - x(t) polynomial with turning points
  - displacement past the stopping point

  All 9 keys were checked by hand and are correct; every `from` phrase was verbatim.
- **Cost:** records average 458 characters, about 11 KB over 24 items, roughly 2.7k of 53k output tokens (≈5%). The
  prompt is about 13.2k tokens per call, so the block adds roughly 1k.
- **Next:**
  - grow the formula library: nth second, vertical motion (`a = -g`, quadratic for t), relative motion with lengths,
    `pre` combine for reaction distance, displacement past a turning point
  - teach the prompt multi-stage records (cases, `pre`)
  - ask for student-facing full sentences in `why` (currently terse)

## Part 4b — formula library extended, re-check (same day)

What was added for the six cases:

| Case | Change |
|---|---|
| Thrown up from a height | `eq2` solved for t takes the smallest positive root (both roots shown with ±) |
| Distance in the nth second | new formula `s_nth`, always worked in SI (n counts seconds; the units line becomes a note) |
| Reaction + braking, up-and-down total | record field `total` (closing combines over stage results and plain values) |
| Trains crossing | already possible: `pre` combine of lengths + `rel_opp` + `speed`, with s linked to vr by `same_as` |
| Displacement past the stop | already possible: two cases, u and a linked |
| x(t) with turning points | new `math-motion.js` position tool: derivative, turning points, positions, legs; `work` steps in the view |

Other changes:
- **Carried slips:** every earlier step's slips are re-run through the rest of the chain ("used only 300 m instead of
  200 m + 300 m" → 6 s), and new slips were added for `eq2` solved for t and for relative speed.
- **Writer's reasons as fallback:** the question writer's `distractors` explain an option when no engine slip lands
  on it.
- **Smaller fixes:**
  - a phrase's LaTeX is compared as plain text
  - a leading "+" in a value is accepted
  - a too-narrow `formulas` list is widened instead of failing
  - case labels such as `s_{n,2}` render

Re-check of the 24 trial questions:
- **Records written by Claude:** 24 of 24 check, which shows the library can solve them.
- **Records Muse wrote from the new prompt:** one records-only call (`rewrite_records.py`; 3k prompt and 16.7k output
  tokens for 9 questions), 24 of 24 check. Two fixes were needed first, on the engine side ("+15", the formulas list).
- **Wrong options of the 9 numericals:** the engine explains 15 of 24 and Muse's own reasons cover the other 9.
- The lab and the local DB still pass; the nth-second and x(t) walkthroughs render in the browser.

---

# Part 5 — numericals for Class 6–12: given-matching + formula board (2026-10-07)

**Student flow (Solve along)**
1. **What is given?** A match-the-following step: each phrase of the question → the quantity it gives (u, v, m, R₁ …).
   - The record already holds the phrases (written at generation), so no model call is needed at practice time.
   - Wrong choices are the chapter's other quantities of the same kind. When there are none, quantities of other
     kinds are offered and the feedback points at the unit.
   - The last row is "what does the question ask for?".
2. **Formula board.** The chapter's formulas, with symbols coloured green (known), red (wanted) and amber (not
   known yet).
   - The student picks a formula with exactly one non-green symbol, solves it, that symbol turns green, and the
     board comes back.
   - When no formula is ready, the student picks the two that share the same two unknowns, which are then solved
     together.
   - Every ready formula is worked out with the known values. It is "also right" only if it gives the route's
     value; otherwise "it is the resistors in series (gives 9 Ω); this situation needs the resistors in parallel".
3. Units, put the values in, work it out, answer, as before.

**Engine**
- Units: 7 kinds of quantity (length, mass, time, current, temperature, amount, money). Units are parsed from what is
  written (J/(kg K), mol L⁻¹, ×10⁻³⁴, ₹ before the number). Unit systems: SI, km–h, chemistry (g, L, mol), money
  (₹, years). Code: `math-quantity.js`.
- `math-formulas.js`: 57 formulas.
  - Most are declared by shape (product / sum / reciprocal sum); code writes every rearrangement, the mix-ups and
    the slips.
  - Each symbol has one meaning (h height vs hP Planck); constants have standard values that a question can
    override.
  - Self-test `experiments/notes_gen/formula_check.js`: 374 rearrangements, all consistent.
- **Chapter formula banks** (`experiments/solve_db/build_banks.js` → `frontend/notes/data/solve/formula_banks.json`):
  16 banks from Class 7 to 12, stored once per chapter.
  - Each bank holds its formulas, its symbols with meaning and SI unit, and its constants.
  - The build refuses a letter printed for two quantities in one chapter: speed is v_s, molality b, molarity c,
    weight F_g.

**Test** (`experiments/solve_db/numericals_test/`: 90 questions)
- 32 written for the test (Class 7–12) and 58 sampled from the bank.
- Muse 1.3 wrote every record from the chapter-bank prompt (`rewrite_records.py`, about 61k prompt and 203k output
  tokens in total).

| | checked by the engine | formula in words (outside the library) | failed |
|---|---|---|---|
| Written for the test (32) | **32** | 0 | 0 |
| From the bank (58) | **30** | 20: angles/trigonometry, pulleys, vectors, graphs, eˣ | 8 |

- Of the 8 bank failures, 6 are match questions whose columns are not stored anywhere in the bank (a data
  problem), 1 needs t₁ + t₂ = T, and 1 is v = 2t²e⁻ᵗ.
- 46 of the 47 checked numericals have a formula board.
- The engine caught a wrong record before any student could see it: friction ignored, giving 6 m/s² against the
  key's 4 m/s². That was then fixed with `net_force` and a prompt line about linking equal quantities.
- Wrong options of the checked numericals: the engine explains 34 of 141; the writer's reasons cover the other 107.

**Next**
- Trigonometric resolution (projectiles, inclines, banking) would cover most of the 20 in-words fallbacks.
- Ask the bank owners about the column-less match questions.


## Part 6: trigonometry (2026-10-07)

**Engine.** Angles are an 8th kind of quantity (degree is the base unit; rad converts), so 30° can never stand where a
length goes. `Q.trig` / `Q.atrig` work in degrees and are exact at 0, 30, 90 … (sin 30° = 1/2). Options read "30^\circ",
"30°", "30 degrees" and degrees-minutes "23°12′". Substituted angles print as 30°.

**Formula shapes.** A factor may be a trig ratio: `'sin(th)'`, `'sin(2th)'`, `'tan(th)'`. A mono may have a squared
left side (`q: 2`, v² = rg tan θ). New shape `sum`: lhsᵠ = Σ ± k·Π (R² = F₁² + F₂² + 2F₁F₂ cos θ, a = g sin θ − μg cos θ,
c² = a² + b²); a symbol in one term only is solved for. Angles are solved through their trig factor
(θ = ½ sin⁻¹(Rg/u²)). Code adds the trig mix-ups: sin ↔ cos, tan ↔ cot, sin 2θ read as sin θ, the wrong inverse,
"did not divide by 2". `formula_check`: 82 formulas, 534 rearrangements consistent.

**Library (+25).** Class 10 maths: height_distance, slant_height, slant_base, pythagoras. Class 11: comp_x, comp_y,
proj_time, proj_height, proj_range, resultant, resultant_perp, river_resultant/time/drift/upstream, incline_force,
incline_normal, incline_acc, incline_acc_friction, angle_of_repose, banking, banking_max, banking_min, normal_pull,
work_angle. Banks: new cls10-trigonometry and phy11-ch6 (Work, Energy and Power); ch3 and ch5 extended. 18 banks, no clashes.

**Test** (`numericals_test/trig_all.json`, `records_trig_final.json`, `check_trig.txt`):

| | checked | words (formula_text) | failed |
|---|---|---|---|
| 18 authored (Class 10–11) | 18 | 0 | 0 |
| 36 from the bank (ch3 22, ch5 14) | 20 (11 numerical + 9 theory-like) | 15 | 1 |

Words: pulley/two-block systems, vector change of velocity, momentum change of a projectile, static-friction
comparisons, two-answer options. Failed (rejected safely): a ratio question where θ is never given and cancels.

**Flow fixes found on the way.** Bare-number options ("98", "in SI unit") read in the answer's unit; phrases copied
from inside \( \) render as maths; an all-green formula offered on the board says "everything in it is already known";
twins move angles to 30/37/45/53/60° instead of scaling, keep constants (also when g reaches a stage as a), accept
decimal answers when the original was decimal. Muse cost for the 58 records: 41k prompt + 149k output tokens.

**Gaps.** Ratio questions (an unknown that cancels), connected bodies over pulleys, vector algebra (î, ĵ, dot/cross).


## Part 7: any formula as a string, and pulleys (2026-10-07)

**Shape `expr`.** `expr('body_up', {eq: 'Tn = m*g + m*a'})`: the equation is parsed into a tree (+ − × ÷ ^n, sqrt, abs,
sin/cos/tan in degrees). A symbol that appears once is made the subject by undoing the operations around it; a symbol
that appears twice is not (it would need factorising). Fractions of fractions are tidied into one. Slips are the
equation with one thing changed (a term's sign, sin ↔ cos, a square dropped), solved the same way. `F.residual` gives
left − right, so the two-equation solver tests linearity without dividing by a trial zero. The hand-written
`bohr_transition`, `banking_max`, `banking_min` are now one line each (bohr also solves for n₁ now).

**Pulleys = one equation per body.** body_up, body_down, body_table, body_table_rough, body_incline_up/_down (+ _rough),
plus the Atwood shortcuts. A record gives one case per body, links the string's T and a (and g) with same_as, and pins
each body's equation to its case: `"formulas": ["body_up@1", "body_down@2"]` (route-finder honours `id@case`). The
existing simultaneous tool solves the pair. On the board, shared quantities print without a case number (T, a, g), and
the swapped pair (each equation written for the other body) is offered as the classic wrong pick.

**Options with words or two answers** ("1.0 m/s², m₁ moves up", "a = 5.2 m/s², T ≈ 14.4 N"): every quantity in the
option must be a value the engine found or a given, and one must be the asked answer. When two options have the same
numbers and differ only in words (direction), the record's wrong-option list decides (`key.words_decided_by: 'record'`).

**Test** (`numericals_test/pulley_all.json`, `records_pulley.json`, `check_pulley.txt`): 8 authored 8/8; 8 bank rows
5 checked, 2 in words (static friction comparison, movable pulley), 1 rejected (masses m and 2m: symbolic).
Muse: 15k prompt + 50k output tokens. Earlier sets unchanged (62/90, 38/54).

**Gaps.** Movable pulleys (string constraint a_A = 2a_B), "does it move at all?" static checks, symbolic masses.


## Part 8: movable pulleys and quantities with no number (2026-10-07)

**Movable pulley.** The block on a movable pulley hangs from two strands (2T) and moves half as far as the free end.
With a_M its acceleration, the free block's is 2a_M, so both bodies share T and a_M and the pair solver works as is:
body_movable_up/_down (`2*Tn = m*g ± m*aM`), body_free_down/_up/_table (`Tn = m*g ∓ 2*m*aM`, `Tn = 2*m*aM`), and
movable_constraint (`a = 2*aM`) as a last stage when the free block's acceleration is asked.

**No number ("masses m and 2m", "at the same angle θ").** Record: `{"sym": "m", "case": 2, "cancels": "m", "times": 2}`.
The engine solves with stand-ins (1 kg / 30°) and again with others (3 kg / 50°); different answers reject the record
("the answer depends on …"). The student sees a "No number for m" step, values read "3m (taken as 3 kg)".
A quantity the physics fixes (the first throw's range) must be linked, not cancelled: the check caught Muse doing that.

**Also fixed.** Constants are no longer injected into the asked quantity or a linked one (g on another planet was being
set to 9.8 m/s²). Values like 1/√3, √3/2, 1/\sqrt{3} are read. When a key only matches with g = 10 m/s² that the
question never states, the engine uses g = 10 and reports it as a warning (an audit finding about the question).
The plan line for connected bodies reads "one equation for each body".

**Test** (`movable_all.json`, `records_movable_final.json`, `check_movable.txt`): 7 authored 7/7; 3 bank rows 3/3
(movable pulley a_A = 4, a_B = 2; double rough incline m and 2m, flagged "key uses g = 10 m/s² not stated";
planet ratio g = 3.53 m/s²). Muse: 17k prompt + 66k output tokens incl. one rewrite. Earlier sets unchanged.
