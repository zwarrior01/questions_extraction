# Notes: interactive solution player (planning log)

Living file. Read this first in any new chat. Append new feedback and decisions at the bottom of each section; do not rewrite history.
Status (2026-10-26): v3 BUILT in `experiments/solution_player/` (Claude's own redesign, D13): written, figure-linked, no narration.
v1 (narrated) and v2 (linked cards) kept in `archive/`. Owner reviews via a claude.ai artifact (project is on a VPS). No app or DB changes, no commits.

## 1. Goal
After a test, a student who got a question wrong taps "Check solution". Instead of a rendered video, the Flutter app opens a page that
explains the solution step by step: narration, formulas written out, and a figure that changes with each step. Steps advance as the
student scrolls. It should feel like the Manim videos (3Blue1Brown style), but run in-app with no render time.

## 2. Background (what already exists)
- 26 Model 1 (CH09-M1) per-question Manim videos plus 5 Ch8 model videos: `~/manim-test/pipeline2` (outputs `out_q/`, `out_p2/`).
  Source of truth for step content: `q1b_a.py`, `q1b_b.py`, `q1b_c.py` (question dicts), `solve2.py` (QScene flow), `figs*.py` (Manim figures).
- Narration clips are already generated, cleaned of the end burst ("zap") and the opening click ("tap"), cached by `md5(text)[:12]` in
  `~/manim-test/pipeline2/audio/clips`. TTS is deterministic. Reuse them; do not regenerate.
- Verification: sympy scripts `verify_q1b_*.py` and notes `q1b_notes_*.md` (keys re-derived independently).
- Notes already reach the mobile app from this project (see git log: "Solve with me" prototype, Laws of Motion MCQ; `experiments/notes_gen`).
  NOT yet checked: exactly how the Flutter app renders notes (native vs web view). Check read-only before deciding.
- Questions will be loaded into the DB by the owner's OTHER pipeline. Do not load questions from here unless asked.

## 3. Owner requirements and feedback (keep adding)
- Smooth, animated, scroll-driven explanation like the videos. Diagram, narration and written working all connected.
- Student first gets time to try the question: pause 8 s in the per-question videos (3 s in model videos). In-app: a "try it yourself" gate.
- Colours: green = given, yellow = unknown/answer. Never reveal the answer before solving.
- NO MISTAKES in diagrams and graphs (owner saw a wrong elasticity point on a graph). Open: M5 `CurveFig` in `figs.py` has no separate
  elastic-limit point and its "elastic" brace ends at yield. Ask which point the owner meant before changing.
- Audio: no zap at sentence ends, no tap at starts. Main voice Charon, second voice Sulafat for "common mistake" callouts.
- Budget habits: Google TTS batch only, pessimistic Rs 90/$ ledger. DB read-only unless the owner says otherwise. No git commits/pushes unless asked.
- Known unresolved: SECB_Q019 figure was inferred (compare with real figure); SECD_Q015 key arguable; 11 clips flagged in
  `work/q/anomalies.json` not listened to; model-video "rushed start / missing spoken intro" never decided.
- Model plan: design the base with Opus (medium/high effort); routine conversion of questions later with Sonnet. So the base must be
  documented well enough that a cheaper model can add questions by editing data only.

## 4. Architecture (lead-architect recommendation)
Principle: separate CONTENT (data), VERIFICATION (math), and RENDERER (player). One spec, many consumers.

1. **Solution spec (JSON, versioned)** - the contract. Per question: `question_id`, `schema_version`, `steps[]`.
   A step = `{id, say (text), audio (clip key/url), tex (formula), note, fig_state (named state + numeric params), color roles}`.
   Also: `givens`, `unknown`, `predict` beat, `check` line, `trap` (second voice), `concept` pointer, `pause_secs`.
   Figure numbers are COMPUTED by the generator from the verified math, never typed by hand.
2. **Figure library = parametric components, one definition of "what the figure is"**
   - Describe each figure type once as data + a small set of named states (e.g. `StretchFig`: params L, A, F, dL; states: rest, loaded, labelled).
   - Renderers read the same description: Manim (for videos, thumbnails, YouTube) and Flutter `CustomPainter` (in-app).
     Do not write the geometry twice by hand without a shared param schema; share the schema and the test fixtures.
   - Graph figures (stress-strain etc.) get a typed list of labelled points (proportional limit, elastic limit, yield, ultimate, fracture)
     validated by a checker (ordering, no missing point, label matches the physics definition) before anything renders.
3. **Reuse across notes, explanations and solutions**: the same primitives (formula reveal, highlight given/unknown, figure state change,
   callout, takeaway) back the notes, the model explanations and the per-question solutions. Notes and solutions differ in sequencing,
   not in primitives. Keep Manim as an OFFLINE exporter for flagship videos, fed by the same spec, not as a separate content source.
4. **Storage**: spec JSON in Supabase (table or storage bucket), audio clips in storage (compressed, e.g. AAC/Opus), referenced by key.
   Figure code lives in the app (renderer) and the project (generator, verifier, Manim exporter). Values live in the JSON.
   Serve through the authenticated API after the test; answer keys never ship inside the app bundle.
5. **Verification gate in the project**: sympy check of every number, graph-point checker, schema validation, contact-sheet render of
   every figure state. A spec cannot be published until all pass. This is where "no mistakes in diagrams" is enforced.
6. **Player (Flutter)**: generic, data-driven. Scroll triggers the next step (step-based, not frame-scrubbed), formula animates in,
   figure moves to the new state, narration clip plays on tap (browsers/phones need a gesture), replay-one-step, optional slider for
   interactive figures, "try it yourself" gate before step 1.
7. **Where each thing lives**: content, TTS, verification, exporters -> this project. Player and figure painters -> Flutter app.
   If notes currently use a web view, a quick web player can prove the feel first using the same spec; move to native Flutter if needed.

## 5. Decisions so far
- D1: Move from per-question videos to an in-app scroll player as the main way to check solutions. Keep a few flagship videos.
- D2: Store tools (figure/explanation components) in code; store values in JSON loaded from Supabase and fed into those tools (owner's idea; agrees with section 4).
- D3 (revised 2026-10-26): Notes already reach the app as a notes PAGE served from this project. Build the solution player the same way:
  a web page in this project, opened by Flutter in a web view with the user's auth token. Reason (owner): no heavy figure code in the app,
  update without an app release, one codebase for notes and solutions. Honest caveat: web JS is also viewable, so protection comes from
  authenticated, post-test access to solution JSON/audio (signed URLs, rate limits), not from hiding the renderer.

- D4 (2026-10-26): Include narration audio in the in-app solutions as OPTIONAL: every step always has on-screen text/captions; audio plays on tap
  ("play narration"), per step, with replay. Clips reuse the cleaned Google TTS clips (about Rs 1.1 per question at the Rs 90/$ ledger).
  Consider tiers: audio for high-value/common-mistake questions first, text-only steps for the rest, add audio later without changing the spec
  (the `audio` field in each step is simply empty until generated). Store as AAC/Opus, not WAV.
- D5 (2026-10-26, blueprint): the player lives in `experiments/solution_player/` for now, as a static page in the notes-page style
  (KaTeX 0.16.8 from the CDN, `qx_theme`, `?embed=1`, host messages on the `QXNotesHost` channel / parent frame:
  `qx-solution:ready|step|concept|done`). Moving it to `frontend/solution/` is a copy when the owner approves.
- D6: the spec is two files. `questions/<id>.json` is authored; `tools/solspec.py build` checks it and writes `player/data/<id>.json`
  with a `computed` block (drawn sizes, label texts/roles, answer value) and audio refs. The player reads only built specs.
  Drawn sizes come from sympy-evaluated quantities, never from typed display numbers (the Manim `w=0.4/0.2` are not used).
- D7: every step and check carries `equal` (the sides of its formula) or `holds` (`a == b`); sympy proves each. Exactly one beat is
  `reveals_answer`; no answer phrase or answer-role figure label may appear before it, and the gate must come first.
- D8: audio is attached only when its key equals md5(current say)[:12], so edited text never plays a stale clip. Clips ship as
  AAC 48 kb/s (.m4a, for iOS/Android web views) plus Opus 24 kb/s (.webm), and the player picks one with canPlayType. SECA_Q003: 19 clips,
  8.4 MB WAV -> 1.2 MB AAC + 0.6 MB Opus. Reason for the Opus copy: open-source Chromium (Playwright, some desktop Linux) cannot decode AAC.
- D9: graphs use a labelled-point spec (`stress_strain`) with a physics checker; the renderer draws O->P straight and a monotone cubic after it
  (no overshoot, ends at fracture). The M5 CurveFig, as drawn, fails the checker: no elastic-limit point
  (`fixtures/stress_strain_bad_m5.json`). It also uses `set_points_smoothly`, which can overshoot so the visual peak is not the labelled one.
- D10: the blueprint question stays SECA_Q003. It has every extra (predict, check, trap, concept) and a figure whose states carry the idea
  (same number of force dots in a small vs a big cross-section). Weakness: it has no numbers, only ratios. SECA_Q010 is the next one to port
  because it exercises numbers and a stretch brace.
- D11 (2026-10-26, owner): NO NARRATION in the in-app solution. Owner: the TTS sounds unprofessional and breaks up between steps; this is not
  a video, so the page should tell the story itself. Replaces D4/D8 for the player (clips stay in pipeline2 for the videos).
  Version 2 instead: every line has a short written reason (`why`) and the formula; every quantity in a formula is linked to the figure
  and to the Given chips. While a piece is written its quantities light up in the figure and a readout names them ("A1 = 4 pi r^2 ·
  cross-section area of wire 1"); tapping a symbol, chip or figure part lights up the others. Predict became a tap-to-pick question
  whose right answer the build computes. Schema 2.0.
- D12: formulas are authored as sympy `eq` chains; the build proves them AND renders the TeX from the same string (a small printer over
  the Python syntax tree keeps the written order and fractions), so what the student reads is what was proved. This closes the
  "checker proves `equal`, not the TeX" gap for every `eq` line. Hand TeX (`\q{}`/`\v{}` links) is left only for ratios and `= ?`, and
  needs `holds` in given/step/check beats. The leak check also fails any line whose value equals the answer before the reveal.

- D13 (2026-10-26, owner asked Claude to redesign with its own taste: simple, smooth, scales, anyone can follow). v3:
  one clean column instead of cards; numbered steps on a rail (title + short reason + formula); Given/Find line; sticky
  figure with one explanation line under it (no chip rows); answer line with the option number; mistake / remember /
  model-video link / folded full working. Authoring shrank (SECA_Q003: 151 -> 95 lines): the author writes quantities and
  steps; the build derives Given, Find, the answer line, the think-first answer, and WHAT THE FIGURE SHOWS AT EACH STEP
  (a part appears when its quantity is first used; answer labels only from the revealing step), so figure states are no
  longer authored and cannot leak or go out of order. Write-in is faster (0.48 s per piece).

## 6. Open questions (answer before building)
- RESOLVED: Flutter shows notes through the notes page served from this project (owner, 2026-10-26).
- Still check read-only: how that page is embedded (web view? auth?) so the player can reuse it.
- RESOLVED (owner): the wrong graph was the stress-strain graph for a stretched wire/rod, drawn in the MODEL concept videos (M5 CurveFig), beyond the
  breaking point: the plastic, elastic and breaking points were wrong/confusing. The per-question graphs looked fine so far (not fully verified).
  TODO: rebuild this curve from a labelled-point spec (proportional limit, elastic limit, yield, ultimate, fracture; plastic region
  after elastic limit; fracture ends the curve) and run the checker.
- Figure coverage: which figure types does Model 1 need (list from `figs*.py`) and in what order do we port them?
- Audio format and size budget for in-app clips; offline caching policy.
- Supabase layout: table vs storage for the spec; versioning and cache invalidation.
- Do other chapters/models use the same primitives? Define the minimal primitive set before porting.

- NEW (blueprint): Flutter side not touched. Needs a route for `solution/?q=<id>&embed=1&picked=<n>` and a handler for `qx-solution:concept`
  (open the model video at m:ss). Confirm the model-video key format (`CH09-M1` is a placeholder).
- NEW: Serving. The spec contains the answer and the working, so production should serve `data/<id>.json` and the audio only through an authenticated,
  post-test endpoint. The blueprint reads static files.
- NEW: `why_wrong` for option 1 of SECA_Q003 ("copies the radius ratio") is new text written for the blueprint. Options 2 and 4 come from say_ans.
  The `given_r`/`given_f` formulas (`r1:r2 = 2r:r`, `F1 = F2 = F`) were also added and do not appear in the video.
- NEW: The stress-strain convention follows NCERT Fig 9.3 (B = yield point = elastic limit). If the owner wants separate elastic-limit and yield
  points, the checker already allows it (two points in order).
- NEW: The checker proves the `equal`/`holds` expressions, not the TeX itself. A typo in `tex` that is not mirrored in `equal` would pass.
  Next: parse each tex chunk with sympy's LaTeX parser (needs antlr4) or compare numerically.
  UPDATE (v2): solved for `eq` lines (TeX rendered from the proof). Still open for the few hand-TeX lines (e.g. `1:4`), which carry `holds`.
- NEW (v2): the `why` lines of SECA_Q003 are new written text (not the narration). Owner to read them for tone.

## 7. Suggested next steps (not started)
1. Inventory `figs*.py` figure types and states; write the param schema for each.
2. Draft the solution spec JSON schema and convert ONE question (e.g. SECA_Q003) by hand as the reference.
3. Inspect the Flutter notes screen and decide native vs web view.
4. Build the graph-point checker and schema validator.
5. Prototype the player on 2-3 questions; then batch-convert the rest with a cheaper model.

## 7b. Next steps after the blueprint (2026-10-26)
1. Owner reviews SECA_Q003 on a phone (README "Open it"). Decide: gate length, the Narrate toggle, dark vs paper look, card density.
2. Port SECA_Q010 (adds the `dl` stretch brace and the break mark to `compare_wires`), then the rest of q1b_a, with Sonnet following the README recipe.
3. Rebuild the M5 stress-strain curve from `fixtures/stress_strain_ok.json` (owner to confirm the point convention) and re-render that Manim segment.
4. Flutter: open the page in the existing notes web view with `embed=1&picked=n`; handle `qx-solution:concept`.
5. Serving: authenticated `/api/solutions/<id>` + signed audio URLs. Spec JSON in Supabase storage, keyed by question_id + schema_version.
6. TeX-vs-math check (see open questions) and a contact-sheet screenshot step in the publish gate.

## 7c. Next steps after v2 (2026-10-26)
1. Owner reviews v2 on a phone (artifact link). Decide: is the figure big enough, chips row, write-in speed (0.85 s per piece), gate length.
2. Then the same as 7b items 2-6, minus the audio work.

## 7d. Next steps after v3 (2026-10-26)
1. Owner looks at v3 on a phone (same artifact link).
2. Port SECA_Q010 with the importer + README recipe and time it end to end (gives the real per-question cost).
3. Then 7b items 2-6, minus audio.

## 8. Change log
- 2026-10-26: file created from the planning chat. No code or data changed.
- 2026-10-26: blueprint built in `experiments/solution_player/` (see README there): schema 1.0, solspec.py build/check, importers for pipeline2
  dicts and clips, player page, figure renderers (compare_wires, stress_strain), figlab contact sheet, Playwright check (phone + desktop,
  light + dark: PASS). SECA_Q003 builds with 14 sympy-proved equalities and 19/19 narration clips. No DB, app, TTS or git changes.
- 2026-10-26: v2 per owner feedback (no narration). Schema 2.0 (`lines` with `eq` chains or linked hand TeX, `why`, predict `compare`),
  solspec.py renders TeX from the proved chains and links quantities, player rewritten (no audio; write-in with figure/chip/readout
  linking; tap to link), compare_wires laid out with each cross-section beside its wire, browser check rewritten (links, taps, predict):
  PASS at phone + desktop, light + dark. SECA_Q003: 20 equalities proved. v1 archived; audio removed from the player folder.
- 2026-10-26: v3 redesign (D13). Schema 3.0 (steps + derived Given/Find/answer/figure layers), solspec.py derives and checks
  them, page rewritten (rail, Given/Find, sticky figure + tip line, answer block, folded full working), figlab shows the figure
  per step, importer drafts v3, browser check rewritten: PASS phone + desktop, light + dark. v2 archived in archive/linked_v2.
- 2026-10-26: v3 step reveal is now SCROLL-DRIVEN (owner: the timed write-in finished a whole step before they could follow).
  A step pins under the figure; one piece per 64 px of scroll (or per tap on Next), folding back on scroll up. Answer labels in
  the figure wait for the last piece of the revealing step. Taps on symbols inside fractions now reach them (KaTeX layout boxes
  let pointer events through). Browser check updated (one piece per Next, fold-back, real hit-test): PASS.
- 2026-10-26: D14 the page moved to `frontend/solution/` (served like `frontend/notes/`, deployed with frontend on Vercel). The build writes
  `frontend/solution/data/<id>.json`; tools, schema, authored questions and tests stay in `experiments/solution_player/`. Embed mode fixed
  (pinned step offset without the sticky top bar). App URL: `/solution/index.html?q=<id>&embed=1&picked=<n>`; host messages on QXNotesHost.
- 2026-10-26: D15 reusable MOVES (owner idea: a cancellation tool written once and reused, e.g. 4/2 and 2F/F). The build detects the move
  between two sides of an '=' (`experiments/solution_player/tools/moves.py`, exact checks only) and the page animates it with a shared tool
  (`frontend/shared/moves.js` + `.css`, loadable by notes / Solve-with-me later). Built: substitute (value drops in, "put in" note) and
  cancel (own scroll stop, red strike-through, "cancel F/F = 1" note). SECA_Q003 gets 4 substitutions + 2 cancels with no authoring.
  Next: compute (4/2 -> 2) and flip. tests/test_moves.py + browser check: PASS.
- 2026-10-26: D16 storage. Solutions get their own table `question_solutions` (migration file 20261026_question_solutions.sql, NOT applied),
  same pattern as chapter_notes: versions, draft/published/superseded, spec jsonb = the built file, RLS read-published. Not in
  questions.explanation (different shape; pipeline's add_extra_escapes would double the backslashes). Keyed by the CSV source key
  (questions has no source-key column, and SECA_Q003 is not loaded yet: read-only check 2026-10-26), question_id filled once loaded.
  Added: backend/services/solutions_store.py, backend/routers/solutions.py (GET /api/solutions/<key>.json, registered in main.py),
  tools/publish_solution.py (dry-run tested; refuses stale builds), page reads the API first then the static file. No DB writes made.
  Open: the question loader should store the CSV key on each question so solutions link automatically.
