# Question-engineering architecture: assessment and recommended direction (2026-10-13)

This answers the owner's brief "Architecture Review: Building a Self-Expanding AI Question-Generation System". It is
an assessment, not an implementation. No code, data, branch or production system was changed for it.

**Read this first: who wrote it.** I built v3 and evaluated it in the previous session. This is not an independent
review of v3. I re-inspected the code, run logs, rulebook and the older Motion-in-a-Plane (MP) template system for
this document, but my judgement of v3 is that of its author. Section 13 proposes tests that do not depend on me.

Every claim carries one of these labels:

| Label | Meaning |
|---|---|
| **[Measured]** | A number from a run or labelled set in this repository; the file is named |
| **[Inspected]** | Read directly from code or data in this repository |
| **[Judgement]** | My engineering or assessment opinion; reasonable people could differ |
| **[Hypothesis]** | Plausible, untested; Section 13 says how to test it |

---

> **Erratum (2026-10-13, after commit 1197a83).** The figure "LLM critics found 0 of 14 real leaks phrased as
> conditions" (Sections 0 and 1) is void: those critic calls had failed with API spending-cap errors that were counted
> as "no leak found". See the erratum in `v3/REPORT.md`. Whether LLM critics catch real leaks is being re-measured in
> `v4/exp2_verification/`. The other evidence cited for "judges miss leaks" (v2's skill judge passing leaking items)
> stands, but is weaker on its own.

## 0. Bottom line

1. **A "self-expanding teacher" is not achievable reliably with current methods if it means autonomous. A version
   with human approval at the capability level is achievable.**
   - Coding agents can do most of the discovery, design, implementation and mechanical verification for a new
     chapter.
   - They cannot be the final judge of whether an item model tests the right skill, withholds the right knowledge,
     or uses misconceptions real students hold.
   - The evidence is from this project:
     - LLM critics found 0 of 14 real leaks phrased as conditions.
     - When I built v3, about ten defects were found only by reading rendered output. No automated check caught them.
     - Two answer-position cues came from my own design choices.
   - The owner's approval should move from individual questions to capabilities. That move is what makes the system
     sustainable.
2. **v3 is the right kind of system, but it is not yet the reusable library this brief asks for.**
   - About two thirds of v3's non-evaluation code is model-specific: 1,160 lines across 7 item models, against
     about 650 lines of shared harness and 221 lines of knowledge base. [Inspected]
   - It is closer to "bespoke models on a shared harness" than to "capabilities reused across chapters".
   - The unit of reuse needs to change (Section 5).
3. **Recommended direction: a capability library with chapter knowledge packs.** It has four layers:
   - **Solver engines**, which compute answers. These are general.
   - **Assessment archetypes**, which are question patterns such as "inverse", "scaling", "statement set" or
     "spot the error". These are general across subjects.
   - **Knowledge packs**, which hold each chapter's quantities, relations, propositions, misconceptions and contexts
     as reviewed data.
   - **Item models**, which become mostly configuration of the three layers above.

   Wording should be drafted by Muse **once per template**, offline, and reviewed. It should not be drafted per
   question at run time. Run-time generation then needs no LLM call, and leak review becomes a per-template task a
   human can actually do.
4. **Strong models design and build, and Muse drafts and paraphrases. At run time, the code is what produces
   questions.**
   - Muse's role can safely expand to drafting wording templates, context libraries and explanation prose.
   - Muse should not construct problems or judge quality. Neither should any cheap model. The measurements below
     support this.
5. **L4–L5 reasoning is not demonstrated.** v3's evaluated items are L2–L3 apart from 4 items targeted at L4, and
   those levels are my judgement.
   - Multi-concept items are plausible as compositions of solver engines.
   - "Insight" problems (choosing a frame, symmetry, a limiting case) are each a design act. They should be authored
     as low-volume capabilities, or as strong-model-authored items with per-item review, until evidence says
     otherwise.
6. **The binding constraint is the owner's review time and subject expertise, not tokens.**
   - Runtime inference is already near zero: Muse cost $0.0005 per item in the v3 evaluation. [Measured]
   - At roughly 105 NCERT Class 11–12 chapters, per-model review at ~30 minutes is about 750 hours for bespoke item
     models.
   - The architecture must cut that, mainly through archetypes and data-level review (Section 10).
   - Biology and Chemistry will need a subject reviewer other than the owner unless the owner has that expertise.
7. **Do not commit to the full build yet.** Section 13 lists four staged experiments with go/stop criteria. The most
   important is a fresh agent onboarding an unseen chapter (Laws of Motion) under a written protocol, with your time
   recorded. That one experiment answers most of the open questions in this brief.

---

## 1. What has been demonstrated, and how strongly

| Claim | Evidence | Strength |
|---|---|---|
| LLM-only generation (v1/v2) gets keys right | 0 wrong keys in 52 items re-solved by hand (`v3/eval/gold_pilot_items.json`, `labels_eval.json`) | **[Measured]**, one rater |
| LLM-only generation mostly fails to test its skill, because it prints the tested knowledge | v2: 15/30 items leak in the stem, 6 more via assumptions | **[Measured]**, one rater |
| LLM judges and blind solving do not catch leaks | Skill judge passed 10/10 leaking pilot items. Gemini critic: 0/14 on leaks phrased as conditions. Blind solving rewards leaks | **[Measured]** (`runs/critic_on_pilot.json`) |
| Code-owned construction with slot-filled wording removes leaks and raises usable rate on computable UM skills | v3 34/36 vs v2 5/18 on shared families. Pre-registered, but labels are mine and v2 items are recognisable | **[Measured]**, author-rated; needs owner audit |
| v3's own checker does not add much over its construction | Approved 42/42, including both unusable items | **[Measured]** |
| v3 checks do catch planted correctness and cue defects | Seeded defects: key 42/42, duplicate 42/42, cue 42/42 | **[Measured]** (`runs/mutations_v3.json`). The leak and number figures are circular by construction |
| Muse is reliable in the slot-filling role | 77/77 first-attempt passes on record checks (dev1, dev2, eval). About 2,400 output tokens and ~30 s per item, mostly hidden reasoning for a ~45-word stem | **[Measured]** (`runs/*.json` usage) |
| v3 generalises to rules not used during development | 10/11 usable on held-out rules, all within the same chapter | **[Measured]**, small n |
| The approach works for conceptual, graphical, assertion–reason or L4–L5 items | No evidence | Not demonstrated |
| Capabilities transfer across chapters or subjects | No evidence | **[Hypothesis]** |
| Difficulty labels match real students | No student data | Not demonstrated |
| Exported items fit the app | All 42 pass `lint_question` | **[Measured]**, but the lint is structural only (`backend/services/question_quality.py:130`) |

The repository holds **three separate generation systems**: [Inspected]

- the production LLM path with `solve` records (`backend/services/solve_records.py`);
- the MP template families (`qx-qb-template/v2`, 10 template families in `frontend/notes/data/qb/templates`, JS
  engine in `frontend/notes/qb-generic.js`, Python reference solver);
- v3 (Python item models).

They share ideas but not code. Each has something the others lack:

| System | What it does best |
|---|---|
| Production | Breadth |
| MP | Guided steps, spot-the-error, alternative-path checks, browser checks, an interactive format already served |
| v3 | Code-owned problems, computed distractors, leak contracts, cue control |

A fourth system would be a mistake. The plan below merges them.

---

## 2. A. The 68-rule rulebook

### What it contains [Inspected: `rules/physics_rules.json`]

Of the 24 fields per rule, 9 are identical across all 68 rules. These are:

- correct-option logic;
- answer uniqueness;
- originality constraints;
- variation dimensions;
- provenance;
- approval;
- status;
- version;
- tags.

They state genuine universal principles: one verified answer, no copying, vary the reasoning and not just the
numbers. But they are stated as prose, not as anything checkable.

The other 15 fields form a **skills catalogue** for three chapters: topic, micro-skill, reasoning pattern, *one*
misconception, representation, verification method, target level. The `quality_gates` (Q01 to Q06 and onward) and
`difficulty_profiles` blocks are universal and reasonable.

### Universal vs chapter-specific [Judgement]

- **Universal, and reusable across all four subjects:**
  - the gates;
  - the difficulty-profile idea;
  - the boilerplate principles;
  - the *form* of the reasoning-pattern and verification-method fields.

  In v3 these became code: cue checks G1–G6, distractor selection, rank balancing, the leak contract. That code is
  the real universal asset.
- **Chapter-specific:** each rule's topic, skill, misconception and level.
- **In between, and the most valuable discovery:** the *reasoning patterns and verification methods cluster.* Mapped
  by me, the 68 rules need only about seven solver engines:

| Engine | Rules it serves | Count |
|---|---|---|
| Dimension and unit algebra (exists in v3 `kb.py`) | UM-02, 03, 13–18, 20 | 9 |
| Measurement numerics: significant figures, rounding, order of magnitude, uncertainty, simulated readings | UM-05–12 | 8 |
| Constant-acceleration kinematics in 1-D and 2-D, with phases, events and two bodies | SL-01, 04–12, 21; MP-08, 13–20 | 20 |
| Calculus on motion functions and graphs: derivatives, areas, extrema, v dv/dx | SL-13–20, 22; MP-21 | 10 |
| Vector algebra: components, resultant, rotation, products, relative velocity | MP-02–07, 09–11, 22 | 10 |
| Circular kinematics | MP-23–25 | 3 |
| Proposition bank (truth, classification, assertion–reason) | UM-01, 19; SL-02, 03; MP-01, 26 | 6 |
| Bespoke | UM-04 (angle geometry), MP-12 (symmetric pursuit) | 2 |

Rough reuse ratios follow from this: 68 rules, about 7 engines, perhaps 12 archetypes (Section 5). 1-D kinematics is
a special case of the 2-D engine, and the vector engine is what Newton's laws, work and electrostatics need. Whether
that reuse holds in practice is the main **[Hypothesis]** to test.

### Does the rulebook say what an item must test, reveal, withhold and how to verify it?

**No.** [Inspected] Specifically:

- **Withholding:** no field says what the stem may state and what it must not state. This is the gap that produced
  the leaks.
- **Misconceptions:** each is a single phrase, not a computable error. "Adding absolute errors for products" names a
  mistake but does not define the wrong answer it produces.
- **Difficulty:** there are no drivers; the level is a label.
- **Verification:** the method is named ("symbolic dimension checker") but not specified.
- **Shortcuts:** the rulebook never says which shortcut strategies the item must defeat.

These are exactly the fields v3's item models had to invent. In the proposed design they live in the **construct
card** of each item model. The rulebook should be retired as an input to generation and kept as a coverage checklist.

### Generalising across subjects [Judgement]

The universal layer generalises: gates, cue control, misconception-driven distractors, withhold contracts,
archetypes. The engines and knowledge do not, and should not be forced to.

| Subject | Fit with code-owned construction | Main engines | Main risk |
|---|---|---|---|
| Mathematics | Best fit: a CAS verifies everything | Symbolic algebra (sympy), geometry, combinatorics enumeration | Leaking the method; insight problems |
| Physics | Good | The engines above, plus mechanics, fields and circuits | Diagrams, insight problems |
| Chemistry | Mixed | Stoichiometry, equilibrium, thermodynamics, kinetics and electrochemistry calculators; structure tools (e.g. RDKit) for organic chemistry | Inorganic and organic facts with exceptions; an NCERT-specific "expected answer" |
| Biology | Weakest fit for computation | Proposition banks, relation graphs (part-of, function, sequence, cause), genetics calculators, data-interpretation simulators | Factual truth relative to NCERT framing, which needs expert review |

Subject depth is kept by keeping knowledge packs subject-owned while sharing the assessment machinery.

---

## 3. B. Can agents expand the system's capabilities themselves?

### What my own v3 build shows about agent-built capabilities [Measured from the build log in this repo's history]

One agent session (me) built 7 item models, a knowledge base, a verifier and an evaluation. It worked, but the defects
are instructive:

| Defect class | Examples | Caught by |
|---|---|---|
| Rendering and grammar | Power law printed as Δp/l^a; TeX outside maths; "a energy" | Reading output |
| Scientific realism | A pendulum setup implying g = 7.05 m/s² | Reading output, then a realism rule |
| Assessment design | All exponent options sharing a component; equal-share distractor missing; key always the largest value, then always in position 2 after my first fix | Reading output, then pool statistics |
| Coverage | Two variants never generated; the significant-figure sum setups never made the two rules disagree | Reading generation statistics |
| Checker false positives | G2 and G4 flagging valid items | Reading output |

Every one was caught by someone **reading rendered items or pool statistics**, not by an LLM judge. The lesson is
that an agent can build capabilities, but acceptance needs:

- rendered samples read by a human or a strong model;
- deterministic pool-level statistics: key position, key rank, coverage of every variant;
- a human decision.

### How much can be automated [Judgement]

| Stage | Automatable? | Human role |
|---|---|---|
| Chapter analysis: concepts, relations, prerequisites, candidate misconceptions | Mostly; strong model | **Approve** the construct map (scope, misconceptions, what counts as tested knowledge) |
| Match to existing engines and archetypes; list gaps | Yes | None |
| Knowledge-pack rows (relations, quantities, propositions) | Yes, with automated checks (dimensional consistency as `kb.validate()` does, CAS identities, cross-vendor truth vote for propositions) | Review flagged rows plus a sample |
| New engine | Yes, if a second agent independently implements a reference solver (Section 9) | Approve test evidence, not code |
| New item model (configuration plus construct card) | Yes | **Approve** the construct card and 15–20 rendered items |
| New archetype | Partly | **Approve**, rarely; archetypes are few and global |
| Bulk generation and deterministic checks | Yes | None |
| Production audit | Sampling | Read a small random sample; respond to student-data alarms |

### Which construction approach? [Judgement, from this repository's evidence]

| Approach | Evidence in this repo | Verdict |
|---|---|---|
| **LLM authoring plus LLM judges** (v1/v2, production) | Leaks dominate; judges miss them | Not for bulk. Keep for coverage gaps with per-item review |
| **LLM authoring plus a structured `solve` record that code checks** (production trial) | Catches wrong keys; cannot catch leaks or wrong skill | Useful for L4–L5 low-volume authoring, with per-item review |
| **Declarative template DSL** (MP `qx-qb-template/v2`) | Works, but parameter sets end up hand-enumerated (e.g. precomputed sin/cos values for 5 launch pairs), and logic lives across JSON and a 640-line JS engine. Each new capability means extending the engine | Not as the authoring language. Keep its student-facing format and interactive features |
| **Bespoke Python item models** (v3) | Highest measured quality; 94–273 lines each; low reuse | Right for novel patterns; too costly as the only unit at scale |
| **Constraint-based generation** | v3 already does this inside models (rejection sampling with realism, discrimination and cue constraints) | A technique inside models, not an architecture |
| **Engines + archetypes + knowledge packs, configured into item models; Python as the escape hatch** | Partial: `dim_power` is already generic over a relation table; `kb.Q` already stores per-quantity misconceptions as data | **Recommended.** Do not design a new DSL up front; let configuration formats emerge from the second and third reuse |

### General vs chapter-specific methods

A method earns "general" status when a second chapter uses it without changing its code. Until then it stays in the
chapter's pack. This is a rule the system can enforce: an engine records which item models import it.

---

## 4. Recommended architecture

```
                 ┌───────────────────────────── built by strong models, approved by the owner ───────────┐
 Curriculum ──►  Construct map (per chapter)       Engines (general)          Archetypes (general)
                 skills, misconceptions,           compute answers +           question patterns: given/withheld,
                 prerequisites, withhold list      error operators             distractor sources, shortcut list,
                        │                          (named wrong answers)       cue rules, step structure
                        ▼                                 │                           │
                 Knowledge pack (data)  ──────────────────┴────────────┬──────────────┘
                 quantities, relations, propositions,                  ▼
                 explanation links, contexts                 Item model = archetype + engine + pack slice
                                                             + construct card (tests / may state / must withhold /
                                                               drivers / level)
                 ┌──────────────────────── offline, once per template ───────────────────────────────────┐
                 Muse drafts K wording templates per variant × context; deterministic checks; owner/strong
                 model reviews the templates (not the items)
                 └───────────────────────────────────────────────────────────────────────────────────────┘
                                                                       ▼
 Run time (no LLM):  seed → parameters → solution graph → options from error operators → constraints
                     (discrimination, shortcuts, cues, realism) → fill approved template → export
                                                                       ▼
                     production q_obj  +  guided-steps JSON (qb-generic / solve-build)  +  signature
                                                                       ▼
 Feedback:           student responses per option (error id) and per guided step → item statistics,
                     misconception prevalence, difficulty calibration → flags back to item models
```

### One canonical internal representation: the solution graph [Judgement]

Each item's code produces a graph:

- nodes are given, intermediate and target quantities, or propositions;
- edges are engine operations;
- each edge carries the named wrong turns (error operators) a student could take.

Five things then come from this one object instead of being separately written:

1. **The answer**: evaluate the graph.
2. **Distractors**: apply error operators at an edge and propagate.
3. **Explanation steps and the guided interactive flow**: walk the graph. v3's `design.guided_steps` and the MP
   engine's steps are already this, informally.
4. **The diversity signature**: the shape of the graph with quantities abstracted away (Section 8).
5. **Difficulty drivers**: depth, branching, number of engines involved, inverse edges (Section 7).

This is the main structural change I would make to v3.

### Template-level wording [Judgement, partly Measured]

v3 calls Muse once per item. The MP system called Muse once per family: 2 calls drafted the wording for 36 instances,
at $0.0082 (`experiments/qb/STAGE2.md`). [Measured] The per-template approach is better on every axis that matters:

- **Leaks:** a reviewer can read 40 templates, not 4,000 items. Leaks by construction then become leaks by review,
  the only method shown to work.
- **Cost and latency:** zero at run time. v3 currently spends ~30 s and ~2,400 output tokens per item.
- **Reproducibility:** the same seed always gives the same text.

What is lost is surface variety. That matters little, because structural diversity is what counts and comes from the
graph. Surface variety can come from K templates per variant multiplied by a context library.

### Construct card: the replacement for the rulebook entry

Each item model carries a construct card with these fields:

- skill tested;
- prerequisite knowledge assumed;
- **may state** (conventions);
- **must withhold** (tested knowledge, enforced by templates and slots);
- misconceptions, each with its error operator;
- shortcut strategies the item must defeat;
- difficulty drivers and their ranges;
- level targets;
- verification method;
- representation;
- the approver and date.

The owner approves this card, not the code.

---

## 5. Model strategy

### What Muse can do

| Role | Status | Evidence |
|---|---|---|
| Fill wording around code-owned slots | Reliable | 77/77 first-pass on record checks **[Measured]**; wording was usable apart from STYLE notes on 7/42 items |
| Draft wording *templates* per variant, reviewed once | Reliable enough | MP Stage 2 **[Measured]**, though one draft intro leaked ("the starting coordinates are not needed"). That is why templates are reviewed |
| Draft context and scenario libraries (objects, settings, plausible magnitudes) | Plausible | **[Hypothesis]**; realism must be enforced by code ranges, as v3's IMPLIED rules do |
| Draft explanation prose from solution-graph steps | Plausible | Same slot pattern; **[Hypothesis]** |
| Paraphrase stored propositions | Risky: truth can drift in a paraphrase | Needs an equivalence check and sampling |
| Construct problems, choose misconceptions, design distractors | No | v1/v2 **[Measured]** |
| Judge leaks, skill validity or quality | No, and neither can the flash-class cross-vendor judges tested here | **[Measured]** |

**What strong models should do (Opus class):**

- chapter analysis and construct maps;
- engines, archetypes and item models;
- knowledge-pack authoring;
- the reference re-implementation (Section 9);
- reading rendered samples before the owner does;
- failure investigation;
- L4–L5 authoring until those patterns become capabilities.

**What deterministic code should do:** everything at run time, as listed in Section 4.

### Routing [Judgement]

Route by **item type and measured reliability**, not by a per-question uncertainty estimate. A cheap model's
confidence is not a reliable signal, and the measured judge failures show it.

| Item category | Construction | Wording | Run-time LLM | Human |
|---|---|---|---|---|
| L1–L3 computable (most of physics, chemistry, maths) | Engine + archetype | Approved templates | None | Per template and item model |
| Conceptual: classification, statement set, assertion–reason | Proposition bank + archetype; options computed from stored truth values and stored explanation links | Stored text, optionally Muse paraphrase plus check | None, or paraphrase only | Per proposition (bank review) and item model |
| Graph or diagram | Engine + code-rendered SVG from the same data | Templates | None | Per item model; render tests |
| L4 multi-concept | Composed engines (chained graph) | Templates | None | Per item model |
| L5 insight | Strong model authors items with a `solve` record checked by code, *or* a bespoke capability once a pattern recurs | Strong model | Per item | **Per item** (low volume) |

### Cost per accepted question

Define it per item model:

```
cost per accepted = (agent build tokens + owner approval minutes × rate + template review) / accepted items over model life
                  + run-time inference + run-time verification + audit sampling share + rejected-draft share
```

What is known: [Measured]

- v3 run-time Muse cost is $0.00053 per item.
- Verifier tokens are about 1,300 per item, unpriced because the repo records no DeepSeek or Gemini prices.
- All 42 eval items passed first time, so there was no rejected-draft overhead.

What is not known: the development and approval terms. The MP `authoring_log.json` has the fields, but they are all
`null`. **Start recording agent tokens and owner minutes per item model now.** Without that, nobody can compute the
true cost.

My expectation is that amortised owner time dominates by one or two orders of magnitude. That is why the plan targets
review time, not tokens. [Judgement]

### Where deterministic methods should replace LLM calls

Three places:

- per-item wording, replaced by templates;
- the round-trip "ask" check, unnecessary when the text is a reviewed template;
- per-item blind solving, which moves to a sample per template at acceptance time.

That removes all four of v3's per-item LLM calls. [Judgement]

---

## 6. C. Genuine reasoning and difficulty

### Making items require understanding, not recognition [Judgement; v3 provides partial evidence]

1. **Discrimination constraint (generic and enforceable).** Choose parameters so that every registered misconception
   gives a different, wrong answer, and the correct reasoning is *necessary*. v3 did this by hand: in the
   significant-figure sum items the decimal-place rule and the significant-figure rule must disagree. It should
   become a standard check: evaluate every error operator, and reject the parameters if any operator reaches the key.
2. **Shortcut defeat (generic).** Each archetype lists test-wise strategies: pick the extreme, pick the middle, pick
   the option most like the others, plug numbers into the familiar formula, ignore the exponent. The item must not be
   solvable by any of them. v3 does part of this (convergence, rank balancing); it should be a declared list per
   archetype.
3. **Withholding by construction:** templates plus slots, and the construct card.
4. **Unfamiliar transfer:**
   - unfamiliar quantities (v3's `familiarity` field);
   - inverse direction;
   - qualitative versions with no numbers;
   - "which is possible";
   - contrasting cases;
   - representation shifts (graph to equation).

### L4–L5

- **L4 is plausible through composition** [Hypothesis]. Examples:
  - two-phase motion (kinematics engine twice, linked by continuity);
  - force resolution feeding kinematics;
  - an uncertainty in a derived quantity feeding a comparison.

  The solution graph makes the composition explicit. The verifier checks each link, plus an alternative path where
  one exists (energy vs kinematics). The MP engine already has an "alternative path" check.
- **L5 is mostly not compositional.** It usually turns on one insight: change frame, use symmetry, take a limiting
  case, notice that a quantity is conserved, or reverse the model. Each insight is a separate design; there is no
  general generator for insight.

  Recommendation:
  - capture each recurring insight as its own small capability (e.g. "relative frame removes the common
    acceleration");
  - until then, have a strong model author L5 items with a code-checked `solve` record, and review each one.

  The volume needed is low, perhaps tens per chapter, so per-item review is affordable there. That is an assumption
  about product needs, and the owner should confirm it.

### Defining difficulty

Difficulty is not one scale; it is exam-relative. Record **drivers** per item, all computable from the solution graph
or the template:

- **Intended drivers:**
  - steps (graph depth);
  - concepts or engines integrated;
  - inverse or coupled solving;
  - representation translation;
  - unfamiliarity;
  - insight required;
  - misconception attractiveness (later measured from student choice rates).
- **Nuisance load, to cap separately:**
  - stem length (v3 median 45 words [Measured]);
  - number of givens not used;
  - arithmetic operations and digit complexity;
  - reading complexity.

An exam profile (NEET, JEE Main, JEE Advanced) is then a target distribution over drivers, formats and a time budget,
not a single "L" number. This is the answer to false difficulty: nuisance load is measured and capped, never counted
as difficulty.

### Calibration with student data

Once responses exist:

- Fit a Rasch or 2PL IRT model per item.
- Regress item difficulty on the drivers, as in the linear logistic test model (LLTM) approach. New items from a
  calibrated item model then inherit predicted difficulty before any student sees them.
- Check how much isomorphic items from one model vary. If siblings differ a lot, a driver is missing.

Responses pooled per item model reach usable sample sizes much sooner than per item. [Judgement; this is standard
automatic-item-generation practice, not yet tried here]

---

## 7. D. Diversity and originality

### What diversity is

Two items are the same if their solution graphs are isomorphic once quantities and contexts are abstracted away:

- same archetype;
- same graph shape;
- same given and withheld roles;
- same error operators in the options.

v3's `signature` field is a crude version of this. It measured 31 distinct signatures in 42 items, including three
near-identical perimeter items. [Measured]

**Measuring it:**

- **Per chapter:** the number of distinct graph classes, the entropy across them, and coverage of the skills ×
  archetypes × levels × representations grid.
- **Per class:** a cap (a diversity budget).

**Spotting structural duplicates in free-written items:** canonicalise the `solve` record into a graph and compare
the graphs, not the text. The production `solve` records make this possible for the LLM path too. [Inspected]

**An honest limit on volume.** Each item model yields a bounded number of structurally distinct items. Beyond that
you have parameter variations. Isomorphic practice items are educationally legitimate for drill and spaced practice,
but they are not "thousands of different questions". Set bank targets in distinct graph classes per skill, not raw
counts. [Judgement]

### Originality

The recommended pipeline never takes source questions as input:

- engines encode physics;
- knowledge packs encode facts;
- archetypes encode assessment patterns that are not anyone's property;
- contexts come from our own library.

The remaining risks and their mitigations:

1. **A strong model reproducing a memorised textbook or coaching problem**, especially at L5. Mitigation: a local,
   offline similarity screen against the owner's reference bank, comparing text n-grams and structure. The bank is
   used as a negative filter only, never as generation input, and never sent to any API. This keeps the
   `*.bank_text.json` protection intact.
2. **Distinctive scenarios.** Mitigation: contexts come from our library, which records its provenance.
3. **Copying a figure layout.** Mitigation: diagrams are generated by code from problem data.

---

## 8. E. Verification

### Breaking the circularity

The circularity risk is real: in v3, the leak patterns came from the same contract the generator obeyed, so they
caught 42/42 seeded leaks but only 11/42 paraphrased ones. [Measured] Five defences, in order of cost:

1. **Separate the specification from both generator and checker.** The owner-approved construct card is the spec.
   Agent A writes the generator. Agent B writes a reference solver from the card alone, without seeing A's code.
   They are compared on every generated item, and any disagreement is investigated.

   This N-version approach is what the MP `reference.py` did ("closed forms written separately"), and it agreed on
   all 36 instances plus 6 hand-worked cases. [Inspected]
2. **Property and metamorphic tests on engines:**
   - dimensional consistency;
   - limits ("as θ→0 the range →0");
   - scaling ("doubling u quadruples H");
   - symmetry.
3. **Check the checkers with seeded defects.** v3's `mutate.py` does this. Keep it, but generate the mutations with a
   different model than the one that wrote the checks. The paraphrase test showed why.
4. **A blind cross-vendor solve on a sample per template.** This catches undetermined, multi-answer and inconsistent
   text. It cannot catch leaks or a wrong skill.
5. **Student data:**
   - an item whose key has negative discrimination is almost certainly mis-keyed or ambiguous;
   - a distractor chosen by under ~5% of students is not working.

   This is the only check fully independent of the system's own assumptions.

### Leakage, ambiguity, weak distractors, wrong skill

| Defect | Primary defence | Secondary |
|---|---|---|
| Leak | Withhold list on the construct card, plus template review (by construction) | One cheap experiment worth running (Section 13, Exp 2) |
| Ambiguous assumptions | "May state" list; blind solve per template; unique-answer check across interpretations | Student discrimination |
| Ineffective distractor | Each distractor is an error operator; discrimination constraint | Student choice frequency |
| Wrong skill tested | Discrimination and shortcut-defeat constraints; owner approval of the card | Student data: the item correlates with the wrong skill cluster |
| Wrong key | Engine plus independent reference solver | Blind solve; student discrimination |

### By item type

| Type | Correctness | Specific risks and checks |
|---|---|---|
| Numerical | Engine + reference solver + metamorphic tests | Rounding margins (MP has `boundary_margin`), option distinctness after rounding |
| Conceptual statements | Truth stored once per proposition in a reviewed bank, with a pointer to the NCERT section (no copied text) and a "conditions" field | Statements that are only true under conditions; two statements that are each true but jointly mislead. Assemble options by code from truth values |
| Assertion–reason | Truth of A and R from the bank. "R explains A" stored as an explicit, reviewed link, never inferred at run time | The explanation link is the hard judgement; review it once |
| Graphical | The graph is rendered by code from the same function the answer uses | Readability (key features on gridlines), render tests (MP has browser checks) |
| Multi-correct | Each option evaluated independently | All-true and none-true balance across the pool |
| Multi-concept | Every link of the chain plus an alternative path | Hidden coupling between steps |
| L5 authored | `solve` record reproduces the key (production `solve_records.py`) | Leaks and originality: per-item human review |

---

## 9. F. Operations and cost for a solo developer

### Scale arithmetic [Judgement; assumptions stated]

- **Scope:** about 105 NCERT Class 11–12 chapters across the four subjects (my approximate count of the rationalised
  books).
- **Fully bespoke models:** v3 needed 7 item models for 10 of UM's 20 rules. Fully bespoke would be roughly 15–20
  item models per chapter, or about 1,500–2,000 models. At an unmeasured guess of 30 minutes of owner approval each,
  that is 750–1,000 hours.
- **With archetypes and packs:** the owner instead reviews:
  - the construct map (~1 hour per chapter);
  - flagged pack rows plus a sample;
  - one sample sheet per item model, which is lighter because the archetype is already trusted.

  A plausible target is 4–8 owner hours per chapter, or 400–850 hours spread over the build-out. That is still large.
  It is feasible only if:
  - approvals are spread over time;
  - subject reviewers are paid for Chemistry and Biology at the item-model level. The architecture makes that
    possible because review is per model, not per item;
  - approval time is measured, so the estimate is replaced by data.
- **Inference:** negligible at run time (Section 5). Strong-model build sessions are the main token cost and are
  not yet measured.

### Where automation pays most

In order:

1. reading rendered samples before the owner does (strong model);
2. pool statistics: key position, key rank, variant coverage, signatures, nuisance load;
3. reference re-implementation;
4. knowledge-pack validation;
5. regression rebuilds. The MP `build_pool.js --check` byte-identical rebuild is a pattern to keep.

### What would make it too complex or expensive

| Risk | Mitigation |
|---|---|
| Item-model sprawl, with each model a bespoke code island | Archetypes first; a model's "general" status is earned by reuse; deprecate rather than edit approved models |
| Silent systematic errors: one wrong pack row or misconception reaches thousands of items | Version every pack row and model; stamp items with model version and seed; regenerate on fix; student-data alarms per model |
| Three generation stacks drifting apart | Merge into one Python construction layer emitting both production `q_obj` and the guided/MP JSON |
| Monoculture: every item looks alike | Diversity budget per graph class; archetype mix targets per exam profile |
| Biology and Chemistry correctness beyond the owner's expertise | Subject reviewer per pack; proposition banks pointing to NCERT sections |
| Agent-built capability passes its own tests but is wrong | N-version reference; a rendered-sample read; owner approval; student data |

---

## 10. G. Long-term architecture, integration and learning data

### Lifecycle of a capability

`proposed → built → self-tested → reference-agreed → sample-reviewed → approved → in use → (flagged → revised as a
new version | deprecated)`

Approved artefacts are immutable and versioned. Items carry `(item_model@version, pack@version, seed)`, so any item
can be regenerated byte-identically.

### Integration with existing formats [Inspected]

- v3's `export.py` already writes the production `q_obj` with `design.guided_steps` and per-option error ids. All 42
  items pass the structural lint.
- The MP engine (`qb-generic.js`) has the richest interactive layer: hints, spot-the-error, alternative paths.

Plan:

- Make the solution graph emit both formats.
- Add answer types the guided engine lacks. Dimension vectors, sets and graph points are needed for UM and
  conceptual items.
- Port the 8 MP families onto the vector and kinematics engines as the first reuse test, rather than maintaining two
  stacks.

### Student data, the most valuable long-term input

Because every distractor and every guided-step slip carries an error id, each response is direct evidence about a
named misconception. Log:

- choice per option;
- slip per step;
- time;
- hint use.

That gives:

| Data | Uses |
|---|---|
| Per item | Difficulty, discrimination, mis-key alarms |
| Per error operator | Prevalence, so misconceptions no student holds can be retired and new ones discovered from unexplained wrong answers |
| Per driver | Calibrated difficulty for new items |
| Per student | Adaptive practice targeting their misconceptions |

The design process improves from this evidence, not from more LLM judging.

---

## 11. What is unlikely to work [Judgement, mostly backed by Measured items above]

- **LLM generation checked by LLM judges as the bulk path, at any model tier tested here.** Leaks and wrong-skill
  items pass.
- **A universal question DSL designed in advance.** The MP JSON templates already show logic leaking into the engine
  and data being enumerated by hand.
- **Per-item human review at scale.**
- **An automatic leak detector you can trust without human review of templates.**
- **"Thousands of genuinely different questions per chapter" from a handful of models.**
- **Autonomous discovery of L5 insight problems.**
- **Difficulty labels without student data treated as anything more than design intent.**

---

## 12. Cross-reference to the brief

| Brief question | Section |
|---|---|
| Rulebook reuse (A) | 2 |
| Self-expansion, automation, approvals, choice of approach (B) | 3, 4 |
| Reasoning, L4–L5, difficulty, calibration (C) | 6 |
| Diversity, originality (D) | 7 |
| Verification (E) | 8 |
| Operations and cost (F) | 9, and 5 for inference |
| Architecture, integration, student data (G) | 4, 10 |
| Model strategy (brief §5) | 5 |

---

## 13. How to validate this before investing heavily

Run these in order. Each is small, and each has a criterion that would change the plan.

**Exp 0: owner audit of v3** (pending from the previous review)
- **Design:** label about 20 items in `v3/eval/review_sheet.html` without seeing my labels.
- **Go:** agreement on usable/unusable is at least 80%.
- **If it fails:** my labels, and so the 94% figure, are not trustworthy. Fix the rubric before anything else.

**Exp 1: template-level wording**
- **Design:** for 3 v3 models, have Muse draft K = 4 templates per variant once. Review them; generate 60 items with
  no run-time LLM.
- **Measure:** owner review minutes, usable rate (owner, blind), cost.
- **Go:** the usable rate is not worse than v3's per-item wording, and review time is under 1 minute per template.

**Exp 2: cheap leak-detector test on existing labelled data**
- **Design:** a "misconception-primed solver". A model is told to hold the target misconception and answer the item.
  If the stem leaks the rule, the text corrects it and it answers correctly.
- **Data:** the 14 real leaks, 17 clean pilot items and 42 paraphrases already labelled in this repo.
- **Go:** recall of at least 0.8 with at most 10% false positives. Otherwise drop automated leak detection for good.

**Exp 3: the decisive one, onboarding an unseen chapter (Class 11 Laws of Motion)**
- **Design:** a *fresh* agent session that did not build v3 follows a written onboarding protocol:
  - construct map;
  - engine/archetype match;
  - knowledge pack;
  - item models;
  - reference solver;
  - sample sheets.
- **Approver:** you, recording minutes.
- **Reuse condition:** it must reuse the vector engine (to be extracted from MP and v3 work first) and at least three
  archetypes.
- **Measure:**
  - share of construct-map skills covered;
  - reuse ratio (engine and archetype imports vs new code);
  - agent tokens;
  - owner minutes;
  - blind usable rate judged by you and, ideally, one practising physics teacher;
  - defects found after approval.
- **Go:**

  | Measure | Threshold |
  |---|---|
  | Owner time | ≤ 8 h for the chapter |
  | Usable rate (blind) | ≥ 85% |
  | Item models built on existing engines and archetypes | ≥ 50% |
  | Wrong keys | None |

- **Stop or rethink:** owner time above about 15 h, or reuse below 25%. Either means capabilities are not
  accumulating and the plan's economics fail.

**Exp 4: L4–L5 pilot** (in parallel with Exp 3, small)
- **Design:** two composed item models (L4), plus 20 strong-model-authored L5 items with code-checked `solve`
  records.
- **Measure:** cost and owner minutes per accepted item, and whether a practising teacher agrees with the level.

**Before scaling past two chapters:** log option choices with error ids in the app, so calibration data starts
accumulating early.

**Do not start yet:**
- Chemistry or Biology packs (until Exp 3 passes);
- a DSL;
- an autonomous agent orchestrator;
- the full MP port (only the vector engine extraction Exp 3 needs).
