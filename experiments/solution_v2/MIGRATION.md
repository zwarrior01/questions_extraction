# Migration: qx-solution 3.2 → reviewed scenes

No existing schema, expander, recipe or renderer is changed. v2 lives at its own entry point and reads `frontend/solution_v2/data.js`. The existing player remains the fallback.

## New authored contract

The checked-in bundle is `{schema: "qx-scene", version: 1, lessons, coverage}`. A lesson contains:

- `id`, `title`, `family`, and the full original chapter `question` object.
- `quantities: [{id, label, color, home}]`. `home` is the zero-based reverse-link scene destination. IDs connect text, figure and calculation, independent of display wording.
- `diagram`: one registered symbolic scene mode for these samples. A general library release should also admit a normal `{fig, params}` recipe plus quantity-to-part bindings. Current diagram modes are explicitly a prototype registry, not a universal renderer.
- `scenes`: ordered immutable teaching states. Every sample begins with Given then Find.
- `answer` and `note`: reviewed result and visible source/model assumptions.

Each scene has `id`, `phase`, `title`, `lines`, `focus`, optional `pose`, optional `math`, and optional `claim` or `match`. One line contains one idea; `{quantityId|visible label}` creates a coloured link. `math` holds one existing tool and its original parameters; `bindings` maps the substitution tool's local palette slots to quantity IDs. `pose` changes the explanatory geometry. It is not a new physical given.

`claim = {label, verdict}` records a necessary/true claim and authored evidence in the scene lines. `match = {left, right, angle}` records one checked pair. Assertion–reason becomes three separately justified claim scenes, including the explanation relation. A multipart answer has part-labelled phases and a final collected result. No automatic physics inference is delegated to the player.

## Old field mapping

| v3.2 | v2 mapping / required review |
|---|---|
| `question`, source metadata | Preserve full original text/options; reconcile cheap-model type with chapter source. |
| `steps[].title` | Scene title/phase; explicitly establish Given and Find. |
| Several text lines in one block | Separate linked rows. Split combined givens manually if necessary. |
| Several maths blocks in one step | One scene per block, preserving order and dependencies. |
| `maths.data.tool/params` | Same tool API; playback uses its `animate.end(params)`. |
| `beats` | No correctness semantics. Runtime tool duration supplies the transition clock. |
| `[[part|word]]` | Candidate part reference; reviewer assigns a stable quantity ID. |
| `legend` | Starting point for quantity identities, not proof of correct colour/part binding. |
| Step figure override | Resolve independently against the base figure, then store the full scene state. Never mutate cumulative state. |
| `answer` | Independently check; fix invalid, incomplete or prematurely rounded answers. |
| Plan/mistake/remember/long prose | Short evidence or optional ledger detail, not compulsory paragraph scenes. |

## Conservative converter

```
python3 experiments/solution_v2/tools/convert.py INPUT.json OUTPUT.json
```

The converter accepts qx-solution 3.2 and emits **`qx-scene-draft`**, not a published lesson. It preserves the exact original spec and question; expands multiple maths blocks into separate scene candidates; resolves figure overrides against the base; and records legacy part links. Every result has `review_required: true`. Unknown block types are preserved in the original source and explicitly reported as unmapped.

The draft is deliberately not loaded by the v2 page. A reviewer must assign quantities and diagram mode, simplify wording, validate the tools, check the physics and promote the result into the reviewed authoring source. This prevents the converter from silently certifying the very issues found in the sample batch. Tests run all ten legacy samples through the converter and check exact source preservation and the review gate.

## Authoring and regeneration

`tools/build.py` is the deterministic reviewed authoring source for the ten examples. It uses small helpers to build scenes, fills stable IDs/reverse links, embeds the original chapter questions, and writes the file-safe `data.js`. It also emits `COVERAGE.md` for both chapters. Run it locally with Python; no API, model or database is involved.

A future recipe revision should add quantity IDs, one-purpose scenes, explicit source assumptions, reverse-link destinations, and reviewed claim/match relations. The expander should output a draft of this contract, validate each existing maths tool, then require independent arithmetic/physics review. Colour bindings and figure-part existence should be checked before publication. The old recipe expander has not been edited or run.

## Physics changes from the samples

- Correct source types from the chapter data instead of accepting every concept/match/derivation as `numerical`.
- 4.5: normalized same-speed geometry; no invented displayed launch speed.
- 4.24: explicitly choose g = 9.8, retain exact t and x, then approximate only the final inverse tangent. No recycled rounded 17.5 s or 3500 m.
- 4.27: do not divide by cosθ, which is zero for one row. Divide A·B by the nonzero magnitude product 8 instead.
- 4.33: give both the full ground speed and ground direction; distinguish the 5 m/s components from 5√2 m/s.
- 4.31 and 4.35: keep domain, landing-level and running-direction assumptions explicit; retain the nonzero flight-time root. Use atan2 for the general direction statement.

I ran Node, Python/SymPy and Chromium/Playwright checks. File navigation was blocked by managed browser policy; browser checks used loopback static serving. No API expander, database load, deployment, Safari/Firefox, physical-phone or screen-reader test was run.
