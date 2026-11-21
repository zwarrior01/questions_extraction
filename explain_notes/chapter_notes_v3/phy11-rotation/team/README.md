# Notes team: NCERT Class 11 Physics, Chapter 6 (System of Particles and Rotational Motion)

## Goal
Every section page must be good enough that a student of any level never has to re-ask ChatGPT.
- Narration and story first.
- Concepts built from pictures.
- Interactive animated SVG labs.
- Derivations step by step.
- Comparison tables and flowcharts.
- Every relevant NCERT Exemplar problem solved step by step.
- Everything is grounded in the NCERT text in `source/`: no idea in the source may be missing, and no wrong physics may be added.

## Who does what

**Slim team, from 6.3 on (owner's decision, 2026-11-21).**
- One **Planner** (Luna, `roles/planner.md`) replaces the Creative, both Designers and their critiques.
- The Lead only judges.
- At most 1 improvement round.
- The standard is ChatGPT's in-chat LIVE INTERACTIVE SIMULATIONS (the owner's "Explore the wheel" screenshot), rebuilt faithfully in the HTML from a simulation spec.
- `archive_full_team/` keeps the old 6.3 and 6.4 plans.

The original roles, kept for reference:
| Role | Model | Writes |
|---|---|---|
| Lead | Codex gpt-6.1-sol | `chapter_plan.md`; per section `04_plan.md` + `prompts.json` (from the proposals), `07_verdict.json` (from the review); keeps `playbooks/` and `toolkit.md` up to date |
| Exemplar | Codex gpt-6-luna | `exemplar/map.md` (once): each Exemplar problem → section, text, figure, independent step-by-step key |
| Creative | Codex gpt-6-luna | `sections/6.NN/01_creative.md`: the best visual and interactive ways to show this section |
| Designer A, Designer B | Codex gpt-6-luna | `02_proposal_A.md` / `02_proposal_B.md`, then `03_critique_by_A.md` / `03_critique_by_B.md` |
| Writer | ChatGPT (chat, autopilot) | the page, taught turn by turn from `prompts.json`, committed to the branch |
| Critic | Codex gpt-6-luna | `06_review.json` (+ `06_review_r2.json` after an improvement round) |
| Coordinator | Claude | runs `team.py`, the phone and SVG checks and the budget; reports to the owner. Writes no teaching content |

## Flow for each section (in order 6.1 → 6.12)
1. Creative.
2. Designers propose (A: story and intuition first; B: problem solving and exam first).
3. Designers critique each other.
4. Lead: plan + ChatGPT prompts.
5. ChatGPT writes and commits.
6. Phone and fact checks.
7. Critic.
8. Lead verdict:
   - accept, or improve (follow-up prompts in the same chat, at most 2 rounds);
   - LESSONS into the playbooks and toolkit;
   - amendments to the next section's prompts.

## Files
- `source/6.NN.md`: NCERT text of each section. `6.00-intro.md` is the chapter intro and goes with 6.1.
- `exemplar/keep307.txt`: NCERT Exemplar Chapter 7 (= our Chapter 6), problems 7.1–7.28.
  - Figures are in the PDF: https://ncert.nic.in/pdf/publication/exemplarproblem/classXI/physics/keep307.pdf
- `playbooks/*.md`: rules each role has learned. Read yours before you start.
- `toolkit.md`: visual and interactive patterns ChatGPT has built, and whether each worked on a phone.
- `reference/`: earlier ChatGPT pages (6.01, 6.02) the owner made by hand-prompting. They are the current quality bar, not a ceiling.
- `sections/6.NN/`: the full discussion and decisions for each section, kept as the audit trail.
