# Reference → abstract pattern → original blueprint → checked questions

This is a small **authoring experiment**, separate from the frozen Motion in a Plane chapter. It does not claim to generate every chapter automatically. All output remains `in_review`.

## The practical process

1. Read material you may lawfully access. Record its URL/item ID and broad concept/reasoning/representation tags. `sources.json` records what was accessible and what was actually inspected. Do not call public PDFs “open source”. This tool has no source-bank upload or bulk PDF-to-LLM endpoint.
2. Combine overlapping patterns using syllabus concepts and given/asked roles. A blueprint also specifies assumptions, reasoning steps, representations, mistakes, precision and variations. `patterns.json` contains three examples. Exact pattern keys merge source associations; semantic duplicates still need a person to reconcile their terminology. Source order is not a generation plan.
3. Write or reuse one checked mathematical plan in the existing question schema. The pilot links to the original trajectory plan. Concepts/formulae alone do not specify valid question sampling, solutions, misconceptions or grading. New mathematical operations need a solver/checker before publication.
4. Muse writes language from the **original abstraction**, not source questions. Only six registered wording fields are editable. Parameters, calculation chain, answers, choices, grading precision and known errors remain fixed. Source links/tags are kept for provenance and are excluded from the model request.
5. Review every drafted field. In this trial, Muse omitted units in both stems; the reviewer supplied them. Two hints were revised. Automated checks protect structure and maths, but do not prove teaching quality or originality.
6. Generate a finite number of distinct instances; independently check answers; test solving; export for review. No LLM call occurs when a student solves these questions.

**Reuse figures:** use `QXFigures`/existing figure builders when representation is needed, binding figure data to the same instance. The new core graphical-addition format reuses `vectors` with added vertex labels. This trajectory-coefficient trial needs no drawing. A request to add a new tool should state the missing capability, its inputs, validation and interaction needs.

**Support both outputs:** a repeated numerical pattern can become a reusable family; conceptual items may need separately authored variations with distinct reasoning. The first executable pilot exercises a numerical family. A full conceptual-item authoring/validation pipeline has not been implemented here.

## Run without another paid call

From the repository root:

```sh
python experiments/qb/authoring/draft.py --draft experiments/qb/authoring/pilot/reviewed-wording.json
node experiments/qb/authoring/generate.js --count 12
python experiments/notes_gen/tests/test_qb_authoring.py
```

The count is bounded to 1–200 and the generator refuses insufficient distinct valid cases. The current blueprint has a small parameter space; a larger requested pool can legitimately be rejected. An independent reference solver must be registered for a new base template. Node starts a read-only Python subprocess; restrictive environments may require subprocess permission.

For an explicitly intended new authoring call:

```sh
python experiments/qb/authoring/draft.py --call-muse
```

Uses the configured `META_API_KEY` and Meta endpoint, never printing the key. One call per invocation; no automatic paid retries. The raw reply, reviewed wording, change log and usage are separate files. Only original specification data leave the application. The adapter records usage before checking an empty result. The request file is an original authoring artifact, not extracted source content.

## Review and output

Serve `frontend` locally and open `/notes/qb-authoring.html`. It presents the 12 drafts with reviewer answers and the existing Guided/On your own activity. `/notes/qb-pilot.html` still serves the frozen 380-question chapter pool.

- `pilot/template.draft.json`: schema-compatible draft.
- `pilot/instances.draft.json`: 12 questions, solutions, hints and grading from the same plan.
- `pilot/review.json`: all six fields reviewed; four changed.
- `pilot/validation.json`: 12/12 agree with the independent reference; structural checks pass; human approval pending.
- `pilot/database-export.json`: proposed `qb_templates`/`qb_instances` records, **not imported**. Database constraints/access rules/server integration must be checked before importing.
- `pilot/usage.json`: successful Muse call, 611 input and 3,871 completion tokens, $0.000835 at the user-confirmed project price.
- `pilot/first-call-failure.json`: earlier call returned no draft with a 1,800-token cap. Its usage was lost before the original logger ran; total cost for both calls is therefore not known. Completion tokens can include model reasoning, so six short fields still used more than their visible text suggests.

No comparison against a complete institute bank, no demonstrated learning transfer and no verified exam difficulty. Source figures were not visually audited through PDF text extraction. New sources do not make copying their wording/diagrams/distractors permissible. Basic mathematical abstractions reduce copying risk, but this workflow makes no rights-clearance guarantee.

## Next checkpoint

Stop expanding this chapter. Ask the owner/subject reviewer to review the new formats and this 12-question authoring trial. If it is useful, extend the blueprint/compiler registry a few patterns at a time. Private institute references for the requested benchmark are unavailable here; the user can supply material for a lawful, local comparison. Do not promise that students can “easily solve Aakash” without calibrated comparisons and student evidence.
