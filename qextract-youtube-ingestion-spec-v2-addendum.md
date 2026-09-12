# Addendum: Embedding-Based Topic/Subtopic Localization
**Supersedes**: Sections on Stage 1 (Topic-level discovery) and Stage 3 (Subtopic-level pass) 
in `qextract-youtube-ingestion-spec.md`. Sections 5, 6, 7 of the original spec remain valid.

**Date**: 2026-09-12
**Reason for change**: Original Stage 1 asked an LLM to freely discover topics from scratch 
across a full transcript. Two problems surfaced during design review:
1. A topic can be non-contiguous — briefly touched early, then properly discussed much later 
   (e.g. mentioned at 1h, properly covered at 7h in a 12h video). Free-form discovery with one 
   start/end pair per topic silently loses the second occurrence.
2. Since the chapter's topic/subtopic taxonomy is already selected before ingestion starts 
   (board/class/subject/chapter picker), there's no need to make the LLM invent topic names — 
   classification against a known, closed set is a more reliable task than open-ended discovery.

---

## New Approach: Chunk → Embed → Threshold-Cross → Recursive Zoom-In

### Step 1 — Chunk the transcript
Split the transcript into fixed-size time chunks (starting point: 15–20 min each — this is a 
tuning knob, not a fixed constant; expose it as configurable and adjust based on real results). 
No LLM involved — plain code.

### Step 2 — Embed
- Embed each chunk's transcript text.
- Embed each known topic for the selected chapter (name + description + keywords) — **cache 
  this per chapter**, reusable across every video ingested for that chapter, so it's computed 
  once, not per video.
- Embedding calls have a real (small) cost — not free, unlike chunking. Budget for it, but it's 
  far cheaper than generation calls since there's no output token cost.

### Step 3 — Score (no LLM)
Compute cosine similarity between every chunk and every known topic. This produces a real, 
comparable number per chunk-topic pair — replacing the earlier idea of asking an LLM to output 
a 0–100 confidence score, which tends to be inconsistent between runs. Cosine similarity is 
deterministic and stable.

### Step 4 — Threshold-crossing (no LLM)
Set a relevance threshold (tunable, determine empirically from real scores). Walk chunks 
chronologically per topic; find where the topic's score crosses the threshold going up (rough 
start) and where it crosses going down (rough end). This handles non-contiguous topics 
naturally — a topic can cross the threshold multiple separate times across the video, each 
producing its own candidate window. No special-casing needed for the "touched early, discussed 
later" scenario — it falls out of the same mechanism.

### Step 5 — Recursive zoom-in on the crossing point (no LLM, until the last step)
Rather than guessing the boundary is at the midpoint between two chunks:
1. Take the chunk where the threshold crossing happens.
2. Split *only that chunk* into smaller windows (e.g. halve it — ~2-3 min windows).
3. Re-embed and re-score just those smaller windows against the topic.
4. Find the new, narrower crossing point.
5. Repeat once or twice more, halving each time, until down to a handful of transcript lines.

This narrows "somewhere in a 20-minute chunk" down to "somewhere in 2-3 lines" using evidence 
at each step, not a single guess.

### Step 6 — Final precision pass (LLM, narrow scope only)
Only now bring in an LLM call — and only for the few remaining lines from Step 5. Ask it to 
confirm the exact line/timestamp where the topic shift happens. This is the same "narrow scope 
= reliable precision" principle from the original spec, just applied at the very end instead of 
across the whole video.

**Cost shape**: LLM calls now fire only at actual detected transitions (e.g. ~8 calls for a 
video with 8 real topic changes), not once per topic across a full transcript. Everything before 
Step 6 is embeddings + arithmetic — no generation tokens spent.

---

## Layer 2 — Subtopics (same mechanism, narrower scope)

Once a topic's window is pinned down (e.g. Topic 5: 1h12m–2h05m), repeat Steps 1–6 **inside just 
that window**, scoring against that topic's known subtopics instead of the chapter's topics. 
Same code path, same logic, called with a narrower time range and a different comparison set — 
no new mechanism needed.

---

## Fail-Proof Handling: Content Not in the Existing Taxonomy

Any transcript stretch that doesn't cross the relevance threshold for *any* known topic/subtopic 
needs explicit handling — don't silently drop it and don't blindly force-merge it either:

- **Short unmatched stretch** (under ~1-2 min, tunable): merge into whichever neighboring 
  topic/subtopic scores closer to it. Almost always transition chatter or a teacher aside, not 
  real content worth its own entry.
- **Longer unmatched stretch**: do NOT force-merge. Flag as "possible topic/subtopic not yet in 
  taxonomy" — route into the same human-review pattern as `subtopic_match_candidates`, rather 
  than silently burying real teaching content inside the wrong neighbor.

---

## What Human Review Actually Sees Now

Not the full video, and not a free-form topic list to sanity-check from scratch. Instead:
- Each topic/subtopic's localized window (from Step 6), for a quick confirm/adjust.
- Any long unmatched stretches flagged as possible missing taxonomy entries.
- Any non-contiguous topic occurrences (topic appears in more than one window) — surfaced 
  automatically, not something the reviewer has to notice by watching the whole video.

This keeps review to a short, targeted checklist instead of requiring anyone to watch hours of 
footage hoping to catch a missed recurrence.

---

## Open Items Still Needing Real-World Tuning
- Chunk size for Step 1 (starting point: 15-20 min).
- Relevance threshold for Step 4 (determine from real similarity score distributions).
- Short-vs-long cutoff for the fail-proof merge rule (starting point: 1-2 min).
- Which embedding model/provider to use — not yet decided; needs a real cost/quality comparison 
  before implementation.
