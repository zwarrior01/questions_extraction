# Jev in the video auto-ingest pipeline: experiment report

Video: **HYQdPGN3ZXQ**, "Motion in a Straight Line | Class 11 Physics | Complete Chapter" (Prashant Kirad), 2 h 03 min (7,380 s).
Chapter `f4639796-…`: 9 topics, 22 subtopics, 43 textbook chunks.
Date: 2026-09-28. Every claim is marked **[V]** VERIFIED (seen in code, docs or data) or **[I]** INFERRED.

> **No accuracy result is claimed yet.** `ground_truth_template.csv` is still empty. Everything below is either
> label-free (calls, cost, time, disagreement, confidence) or clearly marked as inferred. Once you fill the CSV,
> `score.py` writes the accuracy tables into the SCORES block of this file.

---

## 1. What was tested and why

The audit (`audit/pipeline_audit.md`) lists every decision in the live auto-ingest path. I tested Jev on the three decisions most likely to matter, and nothing else.

| Run | Change (everything else identical) | Why this decision point |
|---|---|---|
| **B** | none: production `match_pieces` → Muse `adjudicate` → Muse `discover` → `consolidate` | Baseline |
| **B2** | none: B run a second time | Muse's run-to-run noise. Without it, any difference between B and a variant is uninterpretable [I] |
| **J1** | Jev replaces the Muse **adjudicator**: the same unsure units and the same top-5 candidates + NEW, one Choice per unit | The LLM decides most topic assignments. In the audit's test video that was 39 of 53 units, and here 30-34 of 59 [V: `out/runs/B*/summary.json`]. It is a closed choice, which is exactly what Jev is built for. It also removes the audit's **silent top-candidate fallback** (Jev always answers) and gives a confidence per unit. The audit found row confidence was uninformative (failure points 5-7) |
| **J2** | Jev decides **every** unit over **all 22 subtopics** + NEW; embedding auto-accept bypassed | Tests the "replace embeddings/vector search" idea directly: is the embedding top-5 shortlist limiting? Only 7 of 59 units passed the 0.56 embedding accept here [V] |
| **J3** | B's topic decisions unchanged; Jev moves each **topic boundary** to the caption line where the new topic starts (±90 s window, applied only at confidence ≥ 0.5) | Timestamp error is half the goal. The audit's failure point 2 says boundaries can only fall on ~30 s markers. This is the only place Jev reads raw Hindi, so it depends on the language gate |

Not tested, and why:
- **Describe** needs generated English text, which Jev can't produce [V: docs].
- **Discover** writes names, which Jev can't do. It stays Muse in every run.
- **Unit joining and smoothing** are simple rules with little room to gain [I].

## 2. Decisions I made, with reasons

1. **Video.** HYQdPGN3ZXQ is the only cached lecture in the 2-3 h range (2.05 h). The other, tx76BJIqOd4, is 1.95 h [V: `backend/cache/video_auto/`]. Its chapter has 22 subtopics, compared with 11, so the decisions are harder. Another video can be run with `JEV_TEST_VIDEO=<id>`, plus its chapter id in `prepare.py`.
2. **One shared snapshot** (`out/snapshot/`): captions, windows, the Muse describe output, teaching units and the chapter index are computed **once**. Every run starts from identical inputs, and describe (the expensive LLM step) is paid once rather than five times [V].
3. **Production code is reused as-is**, imported read-only: `build_windows`, `describe_windows`, `build_units`, `load_chapter_index`, `match_pieces`, `adjudicate`, `discover`, `consolidate` from `backend/services/video_auto_ingest.py` [V]. Three things are replaced at runtime only, with no file edits:
   - The LLM wrapper, with the **same** model (`muse-spark-1.3-contributor`), temperature 0 and `reasoning_effort=low`. It avoids writing the production token log and records usage.
   - `embed_texts`, same model, with usage tracking.
   - The caption fetch: the production helper writes the local SQLite, so the YouTube caption API is called directly with the same language order `hi, en, en-IN` and the same fallback [V: `common.py`, `prepare.py`].
4. **Nothing is written to Supabase.** Only reads: chapter taxonomy, textbook chunks, video row [V: code].
5. **Jev client:** `typesafe-sdk` 0.7.2 called directly.
   - Model pinned to `jev-1.13.0`, not the moving `jev-latest` alias [V].
   - The Pydantic AI (`TypeSafeModel`) and LangChain (`TypeSafeClassifier`) integrations wrap the same API [V: their docs]. They'd add dependencies without changing what Jev sees.
6. **How Jev was already wired:**
   - The key is `JEV_API_KEY` in `backend/.env`. The SDK's default variable is `TYPESAFE_API_KEY`, so the key is passed explicitly [V].
   - No production code path uses Jev. The only other user is the earlier experiment `scripts/jev_exemplar_experiment.py` [V: grep].
7. **Jev input:**
   - J1 and J2 see the same information as the Muse adjudicator: kind, English summary, concept names, and up to 3 verified Hindi quotes (Muse gets ≤ 300 characters of quotes) [V: `variants.py`, `video_auto_ingest.py:541-547`].
   - J1 decides every unsure unit individually. Muse groups similar consecutive units into shared decisions (`_blocks`); Jev is cheap enough not to need that. This is a deliberate difference in the step under test [V].
8. **Jev choices map onto production statuses:** a pick sets `method="llm"`, so the production smoothing rule treats Jev exactly like the Muse adjudicator. NEW goes to the same Muse `discover` [V].
9. **J3 thresholds were fixed before running:** confidence ≥ 0.5, candidate lines within ±90 s, and the new time must stay inside the neighbouring units [V: `variants.py:26-27`].
10. **Gate pass rules were fixed before running** (see §3) [V: `gate.py` docstring].
11. **Row summaries (`summarize_rows`) are skipped in every run.** They don't affect topics or timestamps, and skipping saves Muse calls equally for all runs [V].

## 3. Gate: can Jev read this material? **Passed** [V: `out/gate.json`]

| Check | Result | Pass rule |
|---|---|---|
| A. 12 synthetic lecture snippets in **Hinglish Devanagari**, 12 concept labels (labels known by construction) | **12/12** | English ≥ 10/12 |
| A. Same 12 snippets in **English** | **12/12** | Hindi ≥ 9/12 |
| B. 52 real units: Jev's subtopic from **raw Hindi captions** vs from **Muse's English summary** (agreement, not accuracy) | **81%** | Hindi also needs ≥ 60% agreement |

- The synthetic snippets are easy by design, so they show only that Jev *reads* Devanagari Hinglish, not that it's accurate on real lectures [I].
- The 81% agreement is between two Jev readings, not against truth [V].

## 4. Results per run (label-free; accuracy withheld until ground truth exists)

<!-- SCORES:START (written by score.py; do not edit by hand) -->

_Scored 2026-09-28 11:34. Ground truth: **not filled yet: accuracy numbers are withheld**._

#### Calls, cost, time per run [VERIFIED: out/ledger.json, out/runs/*/summary.json]

| Run | What decides | Muse calls (in/out tok) | Jev calls (questions, in tok) | Decision-stage time | Decision-stage cost | Whole run (after shared prep) | Cost of the run (Muse+Jev) | Video seconds with a topic | Topic segments |
|---|---|---|---|---|---|---|---|---|---|
| B | embeddings + Muse adjudicator | 4 (9,168/9,339) | 0 (0, 0) | 48.0 s | $0.00193 | 96.0 s | $0.0028 | 93% | 14 |
| B2 | same as B (repeat) | 4 (9,122/12,701) | 0 (0, 0) | 57.8 s | $0.00227 | 108.2 s | $0.0034 | 93% | 15 |
| J1 | embeddings + Jev adjudicator | 1 (866/2,761) | 2 (45, 24,723) | 1.4 s | $0.00104 | 28.6 s | $0.0017 | 93% | 16 |
| J2 | Jev over all 22 subtopics | 1 (819/2,712) | 3 (52, 59,568) | 2.0 s | $0.00250 | 27.7 s | $0.0031 | 93% | 13 |
| J3 | B + Jev boundary refinement | 0 (0/0) | 10 (10, 40,035) | 5.0 s | $0.00168 | 5.0 s | $0.0017 | 93% | 14 |

Total spent so far, every paid call in out/ledger.json (shared prep, gate, runs, and two discarded attempts): **$0.0398**. Embeddings are under $0.0001 per run and are left out of the per-run columns.

#### How much each run disagrees with the baseline B (per second of video; no ground truth needed)

| Run | Raw topic names | Merge-aware | Units whose subtopic differs from B |
|---|---|---|---|
| B2 | 7.0% | 3.8% | 7 / 59 |
| J1 | 5.7% | 2.4% | 4 / 59 |
| J2 | 18.6% | 12.1% | 14 / 59 |
| J3 | 0.9% | 0.9% | 0 / 59 |

B2 is the same pipeline run again, so its row is Muse's own run-to-run noise.

#### Jev confidence distribution

| Run | n | <0.5 | 0.5-0.7 | 0.7-0.8 | 0.8-0.9 | >=0.9 |
|---|---|---|---|---|---|---|
| J1 | 45 | 2 | 7 | 2 | 5 | 29 |
| J2 | 52 | 4 | 8 | 4 | 3 | 33 |
| J3_boundaries | 10 | 4 | 0 | 2 | 2 | 2 |

<!-- SCORES:END -->

Reading the numbers [I unless marked]:
- **Speed [V].** The decision step went from **48-58 s** (Muse adjudicator) to **1.4 s** (J1) and **2.0 s** (J2). Whole post-describe runs: 96-108 s vs 28 s. The run is still dominated by the shared describe step (~4 min here, [V] `out/snapshot/meta.json`), which Jev can't replace.
- **Cost [V].** J1's decision step is about half of Muse's ($0.0010 vs $0.0019-0.0023). J2 costs **more** ($0.0025) because each of 52 questions carries a 22-option list, and Jev bills per question. J3's boundary step reads raw Hindi lines, ~4k tokens per boundary.
  - At this video's size the whole decision stage is about a tenth of a cent either way. Per 1,000 twelve-hour videos, J1 would save roughly **$3-6** out of the ~$75 the audit estimates [I: scaled from these numbers].
  - Jev is not a meaningful cost lever here; speed and confidence are the real differences.
- **Disagreement against the noise floor [V].**
  - B2, the baseline run again, already differs from B on 7 of 59 units (7.0% of seconds, 3.8% merge-aware).
  - **J1 differs from B on only 4 units** (5.7% / 2.4%), which is *within* Muse's own noise. J1 is at least not wildly different from the baseline.
  - **J2 differs on 14 units** (18.6% / 12.1%), well above the noise floor.
  - **J3** changes no topics and moves 6 of 10 boundaries by 3-20 s.
- **Where J2 disagrees [V: `out/scores.json`].** Many of J2's 14 disagreements pick one of the four **duplicate custom topics** (e.g. "Graph slopes and areas…" instead of NCERT "Graphical Interpretation"). Those count as disagreements on raw names but may be equally right; the merge-aware number partly removes that. The rest are genuine interpretation differences, such as nth-second distance filed under "Galileo's Law of Odd Numbers" versus "Calculus Derivation".
- **Confidence vs agreement [V].** When Jev disagreed with the baseline, its confidence was lower:
  - J2: median **0.60** on the 14 disagreements vs **0.95** on the 38 agreements; only 4 of 14 disagreements were ≥ 0.8.
  - J1: 0.83 vs 0.96.
  - This is **not** proof of calibration: agreeing with B is not the same as being right. The calibration table in the SCORES block (confidence bucket vs correctness) settles it once the CSV exists.

### Per-unit disagreement examples (full lists in `out/scores.json`; raw text per window in `out/runs/<run>/windows.json`)

| Time | B (who decided) | Variant (who decided, Jev confidence) | Unit summary (Muse) |
|---|---|---|---|
| 00:01:03-00:05:05 | Overview and definitions (Muse NEW → mapped to existing) | J1: Defining Motion (Jev, 0.68) | Mechanics branch, kinematics vs dynamics, rest and motion basics |
| 00:19:34-00:21:00 | Defining Instantaneous Velocity (Muse) | J1/J2: Instantaneous Speed (Jev NEW → mapped; 0.88 / 0.46) | Velocity as displacement by time, vector, zero or negative |
| 01:03:12-01:04:45 | Galileo's Law of Odd Numbers (Muse) | J2: new "Displacement in nth second of motion" (Jev NEW, 0.60) | Distance travelled in nth second |
| 01:24:00-01:27:00 | Free-fall (embedding) | J2: Galileo's Law of Odd Numbers (Jev, 0.92) | Q: body covers 9 m in third second, find the fourth |
| 01:27:00-01:34:34 | Graphical Interpretation (embedding) | J2: Graph slopes and areas… (duplicate custom topic) (Jev, 0.99) | Slope of x-t and v-t graphs |
| 01:48:33-01:51:32 | new "Impossible motion-time graphs" (Muse NEW) | J1/J2: Graph slopes and areas… (Jev, 0.83 / 0.93) | Four impossible motion graphs |

Which side of each row is right is not known until you fill in the ground truth.

J3 boundary moves [V: `out/runs/J3/calls.json`]:
- Applied: 305→308 s, 1080→1085, 1777→1793, 2437→2448, 5705→5719, 6034→6054.
- Not applied, confidence < 0.5: 2798, 5220, 6513, 6692.
- The chosen lines are mostly spoken transitions, e.g. "अब आते हैं अपन ग्राफिकल डेरिवेशन ऑफ मोशन" ("now we come to the graphical derivation of motion") at confidence 0.99.

## 5. Could the known audit issues distort the comparison?

| Audit issue | Could it distort? | How the test stays fair |
|---|---|---|
| 5,000-character cap per window | **No, for this video [V]:** 0 of 41 windows exceed it (`prepare.py` output) | Same windows for all runs |
| One staged segment per topic, covering only its longest stretch | **Yes.** It would hide real gains and losses elsewhere in the video | Scored on the **full timeline** (every range and sub-segment). A separate "as staged (main range only)" column shows the production effect [V: `score.py`] |
| Boundaries only on ~30 s markers | Yes, for timestamp error. Identical in B/B2/J1/J2; J3 is designed to escape it | J3 = B plus boundaries only, so its effect is isolated. Your CSV's precision limits how small an improvement can be measured [I] |
| Silent top-candidate fallback | Could flatter or hurt B | **Did not happen**: 0 silent fallbacks in B and B2 [V]. (The one "folded (small discovery)" is a different rule, shared by all runs) |
| Muse is not deterministic | Yes: B vs B2 differ on 7 units | B2 gives the noise floor. A variant needs to beat B by more than B2's gap before calling it better |
| Duplicate custom topics in the taxonomy (4 of 9 topics) | Yes: a "wrong" topic may be a synonym | Raw **and** merge-aware scoring (merge map reused from `scripts/test_auto_ingest.py`) |
| Discover (Muse) still runs after J1/J2 | Its noise enters J1/J2 as well as B | Same code for all; B2 bounds it |
| One video, ~52 decisions | Small sample: a difference of 2-3 units is noise [I] | Report counts, not just percentages |

## 6. Spending [V: `out/ledger.json`]

| Item | Cost |
|---|---|
| Shared prep: Muse describe + retries + re-read, embeddings | $0.0129 |
| Language gate (Jev): real-Hindi part ~$0.0074 because raw Devanagari is token-heavy | $0.0095 |
| Runs B, B2, J1, J2, J3, including two discarded attempts: first B before a label fix (~$0.0027) and a J3 attempt that crashed after its Jev calls (~$0.0017) | $0.0174 |
| **Total** | **$0.0398 of the $0.10 budget** |

## 7. Open questions

1. **Taxonomy duplicates.** Should the ground truth use NCERT topics only? `ground_truth_topics.txt` recommends it. The merge plan in `scripts/backups/taxonomy_merge_plan_f4639796….json` has target ids that look like placeholders (`f2a2e2d3-1234-4567-…`), so I used the name-based merge map from the scripts instead [V].
2. **Granularity.** Is topic-level ground truth enough for you, or do you also want subtopic accuracy? The scorer uses the optional `subtopic` column if you fill it.
3. **Is one video enough?** At ~52 decisions, the smallest difference that can be trusted is a few units [I].
4. **Is "Distance and Displacement" (a custom topic) its own topic, or part of 2.1 Introduction?** The merge map treats it as 2.1 [V: `score.py`]. Your labels decide which reading is scored as correct.

## 8. Recommendation

**Provisional, before ground truth [I]:**
- **J1** (Jev as adjudicator) is the only variant that is plausibly a safe swap. It stays within Muse's own noise, it's 35× faster at that step and about half the price, it never falls back silently, and it gives a per-unit confidence.
- **J2** changes many decisions and costs more. Don't adopt it unless the ground truth shows it is clearly more accurate.
- **J3** is cheap, but its moves (3-20 s) may be smaller than hand-labelling precision.

**Decision rules, fixed now, before seeing ground truth.** They're applied to the merge-aware topic accuracy on taught seconds:
- Adopt **J1** if it is no worse than B by more than B2's gap from B.
- Adopt **J2** only if it beats B by more than that gap.
- Adopt **J3** if the median start/end error improves by ≥ 15 s with no loss in topic accuracy.
- Adopt Jev confidence routing only if the ≥ 0.8 bucket is clearly more accurate than the < 0.5 bucket.
- If none of these hold, the recommendation is **do not use Jev in this pipeline**.

## 9. Files

| Path | What |
|---|---|
| `common.py` | Ledger, budget stop, Muse/Jev/embedding wrappers |
| `prepare.py` | Shared snapshot |
| `gate.py` | Language gate |
| `variants.py` | Runs B, B2, J1, J2, J3 |
| `score.py` | Scoring (`--watch` re-scores automatically when the CSV changes) |
| `ground_truth_template.csv` | For you to fill in |
| `ground_truth_topics.txt` | Allowed names and rules for the CSV |
| `out/snapshot/` | Captions, windows (raw text), describe cache and calls, units, chapter index |
| `out/runs/<run>/windows.json` | **Per window:** raw text and every unit in it, with summary, evidence quotes, candidates (names + scores), status, who decided, Jev probabilities and confidence, final topic/subtopic, start/end |
| `out/runs/<run>/units.json`, `rows.json`, `proposals.json`, `calls.json` (raw Muse answers, Jev calls, J3 boundary moves), `summary.json` | The rest of each run's output |
| `out/gate.json`, `out/scores.json`, `out/ledger.json` | Gate results, scores, spend |
