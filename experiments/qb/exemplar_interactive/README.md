# Units and Measurement: third Exemplar pipeline setup

Scope: **pipeline setup and offline smoke preview**, not chapter extraction.
The official database chapter is `22a92853-a286-4b55-bbe4-5af14603ecc7`, titled
**Units and Measurement** (owner calls it Units and Dimensions).
On 2026-10-11, read-only metadata inspection found both `exemplar_questions` and
`exemplar_answers` empty. No PDFs were downloaded or extracted in this phase.

## What works now

1. `inspect` reads that chapter's PDF-link readiness, without model calls or writes.
2. A source-bundle contract keeps each question's original number, page, text,
   options, figure flag and separate official answer evidence.
3. An injectable Muse contributor drafts the supplied-data Guided Solve plan.
   Three **original synthetic fixtures** exercise this path offline: a numerical
   MCQ, a subjective-to-MCQ item, and a conceptual MCQ. These are infrastructure
   demonstrations, not a sample extraction or chapter coverage claim.
4. Structural checks reject key conflicts, changed native MCQ wording/options,
   missing reveals, coincident wrong/right answers and invalid precision rules.
5. Local stage output preserves source separately, content hashes, `in_review`,
   permission `pending`, and unresolved/rejected items. Nothing is promoted.
6. A static preview uses the existing coloured Guided Solve renderer, matching,
   hints, worked reveals, final solution and browser-local saved attempts.

**The renderer does no physics.** Muse supplies values/working; setup validation
checks shape and key consistency. It does **not** independently verify arbitrary
physics. Every staged item explicitly says `physics: not_independently_verified`.
Do not use these checks as approval of solutions, copyright or student delivery.

Native MCQs preserve option order in this setup (including multiple-correct
questions). Subjective conversion retains the original separately. Official
indices are never applied to newly invented options. Missing official answers
are labelled model-only, never invented as official. Source diagrams are deferred
until transcription and figure-tool mapping are added; they are not discarded.

## Owner/Claude functionality check (no paid calls)

From the repository root on the VPS:

```bash
git pull --ff-only origin pilot/qb-database-practice
python3 -m unittest experiments.qb.exemplar_interactive.test_pipeline -q
python3 -m backend.services.exemplar_interactive smoke --output /tmp/exemplar-units-smoke-001
python3 -m http.server 8015 --bind 127.0.0.1 --directory frontend
```

Use a **new empty output directory** for each smoke run; previous runs are never
overwritten. The checked-in preview is an original, fixed smoke fixture. Running
smoke writes private stage files and does not replace browser fixtures.

On Windows PowerShell, keep this separate terminal running:

```powershell
ssh -N -L 8015:127.0.0.1:8015 san@161.97.134.224
```

Open <http://localhost:8015/notes/exemplar-interactive.html>.
If port 8015 already serves this repository's frontend, reuse that server.
Try a wrong answer, Hint → Show this step → Use the worked value, finish the
solution, switch to On your own, and try the dark theme at phone width.

Optional readiness check (configured server credentials, GET metadata only):

```bash
python3 -m backend.services.exemplar_interactive inspect
```

Optional offline browser checks (installed Playwright/Chromium and local KaTeX):

```bash
QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium QB_KATEX_DIR=/path/to/katex/dist python3 -m experiments.qb.exemplar_interactive.browser_check
```

## Muse adapter, wired but not run

Model: `muse-spark-1.3-contributor`; existing Meta provider configuration.
Pricing: $0.10 input / $0.20 output per million tokens. Calls log provider usage,
seconds, failure status and cost to private `usage.json`; unavailable usage stays
null. No database token logger is used. SDK retries are disabled. Each call has a
120-second timeout and 6,500-output-token cap. No automatic repairs or paid retry.
`--max-calls` caps requests, not token spend. API keys stay on the server.

After owner review and once a **reviewed transcribed source bundle** exists:

```bash
python3 -m backend.services.exemplar_interactive author --source /private/path/units-source.json --output /private/path/units-run-001 --max-calls 1 --run-paid-muse
```

This is deliberately opt-in. It is **not** an extraction command and was not run.
The first real trial should use one transcribed item to check the provider and
output before spending on the complete chapter. Missing/failed items remain in
the run summary. The CLI is restricted to this chapter in setup phase.

## Next phase, only after setup review

- Supply the chapter's question PDF and answer PDF, or fill its existing links.
- Add PDF → reviewed source-bundle extraction using Muse, preserving printed
  numbering and page evidence. Existing v1/v2 extraction/importers stay intact;
  don't call their staging/promote functions or database token loggers.
- Verify answer-key matching/coverage. Key-only PDFs give correct options, not
  necessarily full solutions. Never silently associate keys by array position.
- Map diagrams to existing figure tools; defer unsupported diagrams explicitly.
- Add appropriate independent solution checks; key matching alone is insufficient.
- Run the **whole chapter** into private staging, account for every source item,
  and review before any later database import. No DB importer/migration is added
  by this setup phase, and no existing questions should be deleted.

Source PDFs, extracted copyrighted text and live model drafts must stay out of
Git and frontend static directories. `private_output` rejects repository paths and
nonempty output directories. Private preparation or conversion does not establish
permission; publication remains pending the owner's permission process.
