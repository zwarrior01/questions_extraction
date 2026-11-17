# Question factory: how the whole pipeline runs (operating manual)

Read this first in any new chat about the question factory. Keep it current: **every change to the pipeline updates
this file in the same commit.** Details of single tools live in README.md (commands) and CODEX_FACTORY.md (the rules
Codex writes by); this file is the map and the decisions.

Repo: `~/projects/qe_factory` (branch `claude/question-factory`, pushed to origin). Chapter runs:
`~/projects/qf_runs/<slug>/` (own git worktree, branch `codex/qf-<slug>-<date>`). Logs: `~/projects/qf_runs/logs/`.

## What it does

A textbook chapter → a pattern map (model > level > variant) → one MCQ per variant per set, with figures (our own
SVG tools), a worked solution, a wordless solution for numericals → checks → review sheet → owner accepts → Supabase.
Target: questions that read like real NEET/JEE (Aakash-level realism, about 4 / 5 on the benchmark).

## Who does what (no API keys anywhere: subscription logins)

| Work | Tool | Model, effort | Why |
|---|---|---|---|
| Set 1: design the map + write | Codex CLI | gpt-6.1-sol, high | the hardest step, shapes everything |
| Exam-gap extension (new variants) | Codex | sol, high | designing new kinds of question |
| Realism rewrites (low scorers) | Codex | sol, high | few questions; exam style is the hard part |
| Set 2+ on a finished map | Codex | **gpt-6.1-terra, high** | follows a plan + benchmark lessons; scored 3.8-4.05 |
| Fixes after review | Codex | terra, medium | small targeted edits |
| Blind solve (no key) | Codex | **gpt-6-luna, high** | checking only; numericals also go through code |
| Review: is it correct | agy (Antigravity) | gemini-3.8-flash-high | correctness is not saved on |
| Realism judge 1-5 vs real questions | agy | flash-high | kept on one setting so scores compare across sets |
| Blind test: real or generated | agy | flash-medium | yes/no answers |
| Sorting real questions into the map | agy | flash-low | simple matching (low agreed with medium 35/40) |
| PDF references: read pages | Codex | luna, low | most accurate in the test, ~1% of a 5-hour window per chapter |
| PDF references: box figures | agy | flash-low | box_2d 0-1000, PIL crops |

Gemini never writes questions (owner's rule). Every model/effort is overridable with env vars
(`QF_<ROLE>_MODEL` / `QF_<ROLE>_EFFORT`, `QF_GEMINI_*`). CLI setup and usage reading: memory `codex-agy-cli-setup`.

## The steps of one chapter run (`tools/auto.py`, decide() picks the next)

make (set 1) → blind → fix-blind → export → review → fix-review → benchmark (coverage + judge + blind test) →
extend (if ≥8% of real questions have no variant) → fix-realism (questions at ≤2, once per set) → more (set k) → … → done.
Each step commits and pushes the chapter branch. AUTO_REPORT.md and export/review_sheet.csv are written at the end.

Rules that matter (all learned the hard way, 2026-11-13/14):
- **Disputes**: Codex may keep a key against the blind solver; if Gemini's review passes the same unchanged question,
  the dispute is settled automatically (2 of 3 agree). Only a question Gemini also faults reaches the owner.
- **Fix rounds**: 3 per writing (set or extension), not per chapter.
- **Set writing**: a cheaper-model session that stops early but wrote questions continues on the same model; a set
  stops only after 2 sessions in a row with no progress (cap 15). Big chapters (122 variants) take ~8 Terra sessions.
- **Escalation** to the stronger model (logged in `qf_runs/escalations.log`): a Terra session that wrote nothing; a
  Terra-written set ≥0.3 below set 1 on realism; the same question needing a fix twice; Luna blind ≥10% wrong. A kind
  escalated in 2 chapters starts escalated. Only sets the cheaper model wrote count (`set_writer` in state.json).
- **Allowances**: wait at 85% of a 5-hour window; stop at 99% of Codex's week (the owner resets Codex himself) and 90%
  of Gemini's. `qf queue` retries hourly. `QF_NO_GATE=1` only for a one-off the owner asked for.
- Figure labels: Unicode superscripts are drawn as raised text (handwriting fonts have no glyphs) in every library.

## Commands

```
cd ~/projects/qe_factory/experiments/question_factory
./qf.sh start <slug> --subject <S>            # new chapter (takes in the reference library)
.venv/bin/python qf.py queue <slug> ... [--sets 2]   # runs chapters one after another (background, nohup)
.venv/bin/python qf.py auto <slug> --sets 2   # one chapter
.venv/bin/python tools/pdf_to_refs.py <pdf> --pages 31-64 --subject chemistry --slug <slug> --name aakash
./qf.sh load <slug> --batch qf_<x> --prefix <P> --accept <review_sheet.csv> --commit   # owner-accepted rows only
```
Watching: `tail ~/projects/qf_runs/logs/queue.log`; one wake per real event (READY / NEEDS / STOPPED / Traceback /
escalated), never a 30-minute monitor (each wake re-reads the whole chat and costs the owner's Claude allowance).

## References (benchmark against the real exam)

`~/projects/qf_refs/<subject>/<slug>/`: owner's PYQ sheets (pyq_*.csv, from Drive), Aakash (aakash.csv), PROFILE.md /
profile.json (stem length, style), figs/ (cropped reference figures). Copied into chapter refs/ (git-ignored) at
start. **Copyrighted: never committed, never copied into questions; only for coverage and realism.** The chemistry PYQ
sheets are mostly placeholder rows (owner: do not repair; skipped by the checker). PDFs reach the server via a
temporary Drive share link + curl (owner sets it private again).

## Output and loading

Per chapter `export/`: questions.csv (all columns), questions.verified.csv (Gemini verdicts), solutions/<id>.json
(worked solution, qx-solution 3.2), review/ (index.html, player.html + problems.js = wordless solutions of the
numericals), review_sheet.csv (owner's Accept column).
Loading (`tools/load_intake.py`, through `experiments/solution_player/tools/intake.py`): questions (LaTeX `$...$`) +
figures + published worked solutions in `question_solutions` + pattern links. **Factory questions get no
questions.explanation** (null); their worked solution is in question_solutions. Wordless specs load into the same table as `kind='wordless'` rows
(plan + spec) with questions_extraction `experiments/solution_player/tools/load_wordless.py <chapter dirs> [--apply]`
(fixed version on branch fix/wordless-loader-matching). It links a spec to its question only when options, key and
numbers still match the loaded question, and skips specs already published. DB writes and migrations
need the owner's OK; nothing loads before the owner accepts.

## State on 2026-11-17 (update when it changes)

9 chapters × 2 sets = 1,442 questions (sheets in each chapter's export/). Realism set 1 → set 2:
Solids 3.44/3.33, Fluids 3.42/3.47, Thermal 3.38/3.90, Thermodynamics 3.46/3.96, Structure of Atom 3.53/3.97,
Classification 3.69/3.86, Living World 3.20/3.87, Biological Classification 3.64/3.78, Plant Kingdom 3.82/4.05.
**Loaded 2026-11-15 (owner: "just push them into database"): 1,435 of 1,442**, every one with its worked solution
(question_solutions) and pattern link, all `is_servable`. Batches: qf_phy11_solids 49 + qf_phy11_solids_s2 112,
qf_phy11_fluids 49 + qf_phy11_fluids_s2 175, qf_phy11_thermal 160, qf_phy11_thermo 136, qf_chem11_atom 152,
qf_chem11_periodic 140, qf_bio11_living 110, qf_bio11_bioclass 244, qf_bio11_plants 108.
Held back (7, figure tool not promoted): Solids A1.3-s2 (inclined_plane_axis); Plant Kingdom B2.2, C1.2 and their -s2
(plant_body), F2.1 and F2.1-s2 (alternating_generations). Promote the tool, then rerun load: loaded rows are skipped.
Load all at once: `tools/load_all.sh` (copy in ~/projects/qf_runs/logs/) (from each run worktree, the main .env sourced). **--prefix
must be 4 capital letters** (a digit makes every row "todo" and the load writes nothing while still printing "Loaded").
Wordless solutions (numericals only): 419 built, **396 loaded** (2026-11-17, owner OK): Solids 31+54, Fluids 27+94,
Thermal 78, Thermodynamics 44, Structure of Atom 50, Periodicity 7, Living World 5, Biological Classification 4,
Plant Kingdom 2. Not loaded (23): 19 real mismatches (question rewritten after its spec was built; one with options in a
different order; π/surd answers the spec shows as long decimals, e.g. Fluids A6.4, A9.1, A11.1, E2.4, F1.4), Solids
A1.3-s2 (held back), and 3 Thermodynamics specs whose id lacks the chapter slug (A2.2-s2, E2.3-s2, F4.1-s2).
Theory questions have no wordless solution (by design; owner is deciding what they get).
Open: upload review sheets to Drive; promote the 3 figure tools; wordless storage + app pages (assignment → worked solution,
practice → wordless) being designed in a separate chat.

## On demand: one question for one student (teacher agent, 2026-11-16)

`tools/student_question.py --chapter-dir <run>/chapters/<slug> --variant A1.2 [--mistakes "a;b"] [--avoid-file seen.json]`
writes ONE fresh MCQ of a variant for one student. main_server's live teacher calls it when its plan would repeat a
question the student has already answered: every variant has two questions, so the next-day / weekly / monthly checks
run out of fresh forms. Same writer prompt (generate.SYSTEM), same checks (check_item: a numerical's plan is solved by
code), the blind solver must reach the key, and the worked-solution spec must pass the page's checks. It is told the
variant's existing questions (new situation, numbers and a different answer) and the student's mistakes on the skill
(wrong options built from them). API model QF_MODEL (gpt-5.6-luna), about 2-3 calls / 6-12k tokens / 20 s a question.
Variants that need a figure are refused. It writes nothing: the caller inserts the question for that student only
(questions.generated_for_student_id, no subtopic so no planner gives it to anyone else) and publishes the solution.
Needs `openai` + `python-dotenv` in the factory .venv (installed 2026-11-16).
