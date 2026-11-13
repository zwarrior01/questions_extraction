# Question factory: chapter → grouped MCQs → checks → review → Supabase

## Without any API (Codex): the owner's flow
1. Codex: "Read `experiments/question_factory/CODEX_TASK_CHAPTER.md` on branch `claude/question-factory` and do it for
   chapter <name>." Codex builds the pattern map, writes and checks every question (numericals solved by code,
   figures by the figure library, worked solutions by the solution page's own checks), makes missing figure tools
   with figkit, and stops at the blind pack.
2. Codex, a NEW session: CODEX_TASK_BLIND.md for that chapter (it solves without the keys; then render + export).
3. ChatGPT, a new chat: paste `chapters/<slug>/export/REVIEW_PACK.md`, upload `questions.csv` and `figs/`; commit
   the returned file as `export/questions.verified.csv`.
4. Rows marked `fix`: Codex with CODEX_TASK_FIX.md, then 2 and 3 again (only changed rows need review).
5. New figure tools: Claude reviews and promotes them (until then the loader holds those rows back).
6. On the VPS: `./qf.sh load <slug> --batch <name> --prefix ABCD` (dry run), then with `--commit`.
Codex's handbook: CODEX_FACTORY.md. Chapters it can make: `./qf.sh chapters` (data in db/, refreshed by
`tools/export_db.py`). Sources to search: SOURCES.md.

## Automatic runs (Codex + Gemini, nobody in the loop)
`./qf.sh auto <slug>` does steps 1-4 above by itself: Codex (`codex exec`, the ChatGPT plan) writes, blind-solves in a
folder with no keys, and fixes; Gemini 3.8 Flash (`agy`, the Google AI Pro plan) reviews every new or changed question
and its figure, writing `export/questions.verified.csv`. Each step is committed and pushed to the chapter's branch; the
run lives in its own worktree (`~/projects/qf_runs/<slug>`), logs in `~/projects/qf_runs/logs/<slug>/`, and ends with
`chapters/<slug>/AUTO_REPORT.md`. Run it again to resume. `./qf.sh auto <slug> --next` says what it would do next;
`./qf.sh auto <slug> --sets N` gives every variant N questions: sets 2..N reuse the chapter's map (no new web search or
map), and only the new questions are blind-solved, reviewed and, at load, inserted (a question already loaded is never
loaded again). `./qf.sh auto usage` shows both plans' 5-hour and weekly allowances (it waits above 85 % of a 5-hour one and stops above
90 % of a weekly one). Long runs: `nohup ./qf.sh auto <slug> > /dev/null 2>&1 &`.
No API is ever billed: API keys are removed from both tools' environment and Codex is held to the ChatGPT login.
A question Codex leaves unchanged against a reviewer's or the blind solver's point is a "dispute" for Claude and the
owner. Steps 5-6 (Claude's check and figure-tool promotion, the owner's load) stay as they are.

Setup, once per server: `npm i -g @openai/codex` then `codex login --device-auth`; Antigravity CLI
(`curl -fsSL https://antigravity.google/cli/install.sh | bash`) then `agy` to sign in. On Ubuntu 24.04 Codex's
sandbox needs bubblewrap allowed by AppArmor (needs sudo):

    sudo apt install -y bubblewrap
    printf 'abi <abi/4.0>,\ninclude <tunables/global>\nprofile bwrap /usr/bin/bwrap flags=(unconfined) {\n  userns,\n  include if exists <local/bwrap>\n}\n' | sudo tee /etc/apparmor.d/bwrap
    sudo apparmor_parser -r /etc/apparmor.d/bwrap

## With the API (Luna): the pilot's way


Owner's project (2026-11-13). Pick a chapter; Luna 5.6 writes MCQs from the chapter's pattern map; code and a blind
solver check every question; Claude checks one question per model; the set goes to a Google Sheet for the owner's
agents; only after the owner's OK does anything go to Supabase (`questions`, `problem_patterns`,
`question_pattern_map`, `question_solutions`).

Run (Python: `~/manim-test/wordless/.venv/bin/python`, which has the wordless solver and the project's API client;
figures: `~/manim-test/.venv-shot/bin/python` with LD_LIBRARY_PATH for Chromium):

| step | tool | output |
|---|---|---|
| A. chapter data (read-only) | `fetch_chapter.py <chapter_id> <slug>` | `chapter.json` (topics, subtopics, chunks) |
| B1. syllabus + owner's grouping | `digest.py <slug> [owner.csv]` | `digest.json` (structure only, no source text) |
| B2. reference questions | by hand / web sweep into `refs/` (git-ignored: copyrighted) | `refs/sources.json` + texts |
| B3. pattern map | `pattern_map.py <slug>` | `pattern_tree.json` (model > level > variant, one anchor per level), `coverage.json` |
| C. write | `generate.py <slug> [--levels ..] [--note ..]` | `items/<level>.json`; numericals carry a plan that code solves; 2 repair rounds |
| D1. shuffle + recheck | `finalize.py <slug>` | `bank.json` (keys spread, explanations never name an option) |
| D2. blind solve | `blind.py <slug>` | `bank.json` gains `blind` (numericals: own plan solved by code) |
| figures | `render_figs.py <slug>` | `figs/<variant>.png` (the app's own figure page) |
| E. export | `export.py <slug>` (QF_REVIEW_URL=...) | `export/questions.csv`, `pattern_map.csv`, `figure_requests.csv`, `review/` |
| F. figures for requests | `attach_figures.py <slug>` once figkit has promoted the tools | the question gets `figure`; then finalize, render_figs, export |

Checks every question passes: four distinct options, one key, no "none of these"; a numerical's plan solves to the
keyed option and no other option is within 2 %; the figure validates with the library itself and does not show the
answer; the blind solver (no key) agrees. Claude then checks one question per model (owner's rule: if it is wrong,
stop checking that model, fix the cause, regenerate the model). `claude_review.json` records what was found and fixed.

Pilot: Physics 11 Mechanical Properties of Solids (`chapters/phy11_solids`): 6 models, 19 levels, 44 variants
(all 24 subtopics, all 15 of the owner's variations, 51 reference questions placed); 44 MCQs, 44/44 code checks and
blind solves agree, 28 wordless solutions (QA clean), 10 drawings requested for new figure tools.

## Figures the tools cannot draw yet
The writer asks for them (`figure_request`); they become briefs for new general tools, made with
`experiments/figkit` (the figure studio: Codex makes a tool, figkit checks it, Claude reviews and promotes it
into `frontend/notes/figures-phys-ext.js`). The Solids pilot's 10 requests are briefs in `experiments/figkit/briefs/`.
