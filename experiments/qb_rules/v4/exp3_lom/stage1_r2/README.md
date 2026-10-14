# Laws of Motion Stage 1, revision r2 (2026-10-14): response to Astra's review

Revises Stage 1 only. Stage 2 has not started, and Gate 1 is waiting for the owner. The original Stage 1 files in
`../stage1/` are unchanged.

| File | What it is |
|---|---|
| `ASTRA_FINDINGS_AS_RECEIVED.md` | Astra's findings as the owner relayed them (the full review is not in the repo) |
| `ASTRA_RESPONSE.md` | Each finding: confirmed, corrected or disputed, with evidence |
| `CHANGES.md` | Every change to the construct map, with its reason and source (generated) |
| `construct_map_r2.json` / `.md` | The revised map: intent, may state, must withhold, physical validity, typed misconceptions with status and worked examples (generated) |
| `coverage_map_r2.json` / `.md` | Skill to capability, status per dimension (IQ/IN/EX/NEW/DEF), planned stage for all 38 skills (generated) |
| `corrections.py` | The revisions applied to `../stage1/construct_data.py` |
| `operators.py`, `test_operators.py` | Executable wrong-answer operators and their validation (hand-worked case, plus a 2,000-sample sweep) |
| `capabilities.py` | The capability list (K1–K11) and the skill plan |
| `STAGE2_PLAN.md` | The revised Stage 2 experiment (not started) |
| `SAFEGUARDS.md` | Fail-closed proposals for the five reproduced failure modes (no production change) |
| `evidence/` | The preserved Stage 1 and coverage-audit probes, five failure-mode reproductions, `run_evidence.sh`, and all outputs |
| `gate1/` | The owner's review sheets: `gate1_cards.html` (38 skills), `gate1_decisions.html` (8 decisions) |

To rebuild: `python test_operators.py && python build_r2.py && python gate1/build_gate1.py && bash evidence/run_evidence.sh`
