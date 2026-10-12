# Item review rubric (v3 evaluation, frozen 2026-10-12)

One rubric for every pipeline, so that results are comparable. A reviewer records **defect codes with evidence**,
never a bare score. The verdict follows mechanically from the codes and their severities.

## What the student sees

The reviewer judges the **student-visible text**. For v1/v2 drafts this is ambiguous: their `assumptions` list was
given to the blind solver as part of the question, but the production question object has no assumptions field.
Both readings are recorded:

- `visible = stem+options` (assumptions hidden), and
- `visible = stem+options+assumptions` (assumptions shown).

A defect that exists only in the assumptions is coded with the suffix `-A` (for example `LEAK-A`).

## Defect codes

| Code | Meaning | Severity |
|---|---|---|
| KEY | The keyed option is wrong. | blocking |
| MULTI | More than one option is defensible, or none is. | blocking |
| INCONS | The visible text contradicts itself, its instrument or its stated precision, so a careful student is misled. | blocking |
| UNDEF | A term or convention the answer depends on is undefined or ambiguous (and the ambiguity changes the answer). | blocking |
| LEAK | The visible text states the knowledge, rule or procedure the item is meant to test, so the item no longer tests it. | blocking |
| CUE | A test-wiseness strategy finds the key without the skill (e.g. the key is the component-wise majority of the options, the only option with a different form or extra words, the odd one out). | blocking if the strategy alone finds the key; major if it narrows to two |
| SKILL | The item does not require its intended micro-skill for a reason other than LEAK/CUE (answerable by recall, the rule's construct is itself trivial, verifying options is much easier than solving). | major |
| DISTR | A distractor matches no coherent error, or the rule's central misconception has no distractor. | major |
| REAL | A value or situation is physically impossible or implausible. | major (blocking if it changes the physics) |
| DIFF | The actual demand differs from the target level by one level or more. | major (label fix only: minor) |
| STYLE | Wording, typesetting or irrelevant detail that does not change the answer. | minor |
| ORIG | Same situation, numbers or structure as an earlier item or a known source. | major |

## Verdicts

- **accept**: no codes, or STYLE only.
- **minor edit**: only minor codes (STYLE, DIFF as a label fix), fixable in one or two text edits by a non-expert.
- **major edit**: at least one major code, no blocking code; needs an expert to redesign part of the item.
- **reject**: any blocking code that cannot be fixed without redesigning the item.

"Usable" means accept or minor edit. This is the primary quality measure.

## Difficulty levels (judged, not computed)

L1 recall of one fact; L2 one concept applied in one step or a direct discrimination; L3 two linked steps or an
interpretation; L4 integration of several constraints or a non-obvious insight; L5 transfer to an unfamiliar model.
A long computation that follows one recipe is not L4.
