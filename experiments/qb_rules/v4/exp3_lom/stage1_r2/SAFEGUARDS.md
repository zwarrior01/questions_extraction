# Safeguards against the reproduced verification failures (proposal; no production code changed)

Each failure mode was reproduced by a script in `evidence/failure_modes/`; outputs are in `evidence/outputs/`. For
each there are two proposals:
- **Experimental (Stage 2):** what the experimental code will do. It is built and tested in Stage 2, after Gate 1.
- **Production (later):** a change the owner may approve separately. Nothing here changes production code.

The common principle: **fail closed.** A check that errors, or cannot read its input, reports "needs review", never
"pass". Every safeguard gets a regression test that replays the reproduced failure.

## FM1: the route finder returns a wrong answer as a success
**Reproduced** (`fm1_route_finder_wrong_success.js`). A puck sliding to rest on a level floor gives `ok = true` and
-16.32 m, against 16 m by hand. The unpinned route chained the friction coefficient through the angle-of-repose and
incline formulas, which do not apply to a level floor, and a negative distance was accepted.

**Experimental:**
- Stage 2 does not call the unpinned route finder.
- Keys come from the K-engines, and each key is compared with an independent reference solver written from the
  construct card alone. Any disagreement rejects the item.
- Range checks per quantity: distance ≥ 0, normal force ≥ 0, 0 ≤ static friction ≤ μ_s N, speed ≥ 0.

**Production (later):**
- `solve-build` should give each formula preconditions (for example, incline formulas need an incline angle stated
  in the question).
- It should refuse a route that uses a formula whose preconditions are not met, and add the same range checks.
- `ok` should be false when any of these fails.
- Until then, the production solve-record trial (`SOLVE_RECORDS`, off by default) should require the `formulas` list
  in every record.

## FM2: a malformed assertion–reason record gives a wrong key with `ok = true`
**Reproduced** (`fm2_assertion_reason_malformed.js`). Verdicts under `assertion.verdict` and `reason.verdict` are
ignored; the builder falls back to defaults and keys "Both A and R are false" instead of "A true, R false".

**Experimental (K7):**
- Statement items are assembled by code from the statement bank. Truth values and explanation links are typed
  booleans with a strict schema: required fields, no unknown fields.
- The key is computed from the bank. Any schema error stops the build.
- Regression test: the FM2 record must be rejected.

**Production (later):** add the same schema check to `solve-build`'s theory kinds. Reject unknown or missing
verdict fields instead of defaulting.

## FM3: figure accessibility labels expose the tested relation
**Reproduced** (`fm3_figure_label_leak.js`). Four of four question-mode figures carry the tool title (for example
"apparent weight N = m(g + a)") as their `aria-label`. A custom label removes it.

**Experimental (K8, K9):**
- Every figure in an item gets a neutral label ("Figure for question n").
- A leak scan runs over every SVG text node, `title` and `aria-label`, against the card's must-withhold statements and
  their symbolic forms. Any match rejects the item.
- Regression test: the four FM3 figures with default labels must be rejected.

**Production (later):** in question mode (`hints: false`), use a neutral default label.

## FM4: critic failures or malformed check replies are accepted
**Reproduced** (`fm4_malformed_check_replies.py`, stubbed model calls). Five unsafe outcomes:
- v3's `decide()` returns `auto_pass` when the critic call failed.
- My Exp 2 extract check counts `"true"`, `"True"` or `"yes"` written as strings, and clauses given as bare strings,
  as "no leak".

Because Exp 2 did not keep raw replies, its extract figures should be read as lower bounds. Its critic and solve
figures are unaffected: those fail closed.

**Experimental:**
- All model-reply parsing uses strict typed schemas. A value of the wrong type is an error, and every error means
  "needs review".
- v4 code never uses v3's `decide()`.
- Raw model replies are stored with every check, so results can be re-scored.
- Following Exp 2, LLM leak checks are a pre-screen only, never a gate.
- Regression test: the FM4 replies must all yield an error or a flag.

**Production (later):** the same strict parsing wherever production code reads model verdicts.

## FM5: no physical-validity check for free-body diagrams
**Reproduced** (`fm5_free_body_no_physics_check.js`). `free_body`'s `validate()` checks formats only (a control case
shows it rejects a bad body type). Six physically invalid diagrams pass and render:
- a normal force pulling into the surface;
- friction perpendicular to the surface;
- an extra "centripetal force";
- a "force of motion";
- unbalanced forces on a body said to be at rest;
- a force the body exerts on the floor.

**Experimental (K8):** a physical-validity checker, with the rules listed in the LOM-14 card:
- every force has an agent and a type;
- normal forces push, are perpendicular and are non-negative;
- friction is parallel to the surface and at most μ_s N when static;
- tension pulls along the string;
- no fictitious forces in the ground frame;
- ΣF = ma agrees with the stated motion;
- no force exerted by the body.

The correct diagram must pass every rule. Each wrong diagram must fail exactly one named rule. That rule is also the
explanation shown to the student. Measured: the checker's recall on a set of deliberately invalid diagrams (target
≥ 95%).

**Production (later):** none needed for notes. The notes tool draws what it is told; the checker belongs to the
question capability.

## Also found while reproducing (minor, recorded)
- `free_body`'s `validate()` accepted a non-numeric force size (`mag: "heavy"`) while rejecting the bad body type.
  This is a format gap, harmless for notes.
- The original Stage 1 probes depended on ignored `scratch/` folders. They are now preserved in `evidence/` with a
  runner (`run_evidence.sh`) and their outputs.
