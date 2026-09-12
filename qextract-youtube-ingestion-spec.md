# Q-Extract — YouTube Video Ingestion Feature Spec
**Date compiled**: 2026-09-11
**Status**: Design complete, not yet built. New standalone page, separate from the existing HITL Extraction Wizard.
**Project**: Q-Extract AI (`question_extract`) — shares the Supabase database with Sadhana (mobile app).

---

## 1. Feature Summary

A new page where the user pastes a YouTube URL, selects board/class/subject/chapter (same taxonomy as the existing extraction wizard), and the system extracts **precise, timestamp-accurate topic and subtopic segments** from the video. The editor reviews and confirms topic/subtopic assignment against existing taxonomy before anything commits. Output feeds the shared `video_subtopic_segments` table (already used by Sadhana's YouTube remediation feature).

**Core problem this solves**: earlier testing (documented in the Sadhana remediation spec, Section 4) showed Gemini's video-understanding segmentation degrading on long videos — producing oversized, mechanically uniform time blocks instead of real topic boundaries (e.g. six consecutive 20:00 segments matching a stated ceiling, not actual content breaks). This spec replaces raw video-understanding with **transcript-based segmentation**, since YouTube's own caption timestamps are already accurate to the second — the LLM's job becomes picking which existing timestamp is a topic boundary, not estimating time from watching video.

---

## 2. Why Not Video-Understanding, Why Not Multi-Agent

- **Transcript over raw video**: YouTube auto-captions already carry accurate per-line timestamps. Feeding the LLM the transcript (with timestamps attached) turns segmentation into a text-classification task, not a blind time-estimation task. Tradeoff: transcript-only can't see board/diagram content — only spoken words. Silent topic changes with no verbal cue could be missed. **Needs a spot-check on 2–3 real target videos for caption quality before this is trusted at scale** (accuracy depends on transcript quality, not on which tool fetches it — see Section 4).
- **Plain orchestrated pipeline over multi-agent framework**: the task is a fixed, known sequence of steps, not something needing autonomous planning/reflection. An agentic framework spends tokens on overhead (planning, inter-agent messaging) this task doesn't need. Use the same pattern already proven in Q-Extract's generation/verification split (`verification_batch_service.py`) — code orchestrates, LLM calls are scoped and single-purpose.
- **Single full-transcript topic pass over fixed-window chunking**: confirmed the Muse Spark Contributor models have a ~1,048,576 token context window. Even a 12-hour marathon lecture is only ~130k–150k tokens as transcript text — comfortably inside the window. Chunking by fixed time windows (e.g. 0–2hr, 2–4hr) creates artificial seams that cut real topics in half and require extra reconciliation logic. One full-transcript pass has no seams to merge, and is likely cheaper (avoids repeated prompt overhead + a seam-reconciliation call).
  - **Known residual risk**: "lost in the middle" — long-context models can pay less attention to content in the middle of a very long input. Not pre-solved by chunking; instead caught by the same validation + drill-down loop already in the pipeline (Section 4, steps 5–6). A missed or fuzzy boundary shows up as a gap or an abnormally long segment, and drill-down re-runs only that specific window.
  - Separate, real constraint: **output token caps are typically much smaller than context windows.** Confirm the model's max-output limit before assuming a 12-hour video's full topic list (dozens of topics, each with name + range + description) fits in one response.

---

## 3. Transcript Acquisition

- **Do not use the YouTube Data API's `captions.download` endpoint.** Confirmed via testing/research: it requires OAuth from the actual video's channel owner — not usable for third-party educational channels the user doesn't own. No tier or key upgrade fixes this; it's an ownership check, not an access-level check.
- **Use a third-party transcript library** (e.g. `youtube-transcript-api` in Python) — no auth required, works on any public video's existing caption track. Both this and the official API (where usable) read the *same* underlying caption data — there is no separate "more accurate" official source. Accuracy is a property of the caption track itself, not the fetching method.
- **Known operational risk**: transcript-fetch libraries relying on YouTube's internal endpoint can get blocked from datacenter/cloud IPs ("confirm you're not a bot" challenges). Works reliably from a local machine; flag before deploying this ingestion job to a cloud server.
- **Channel/creator metadata**: user will enter `content_creators.youtube_channel_id` manually. No API call needed for this — confirmed there's no accuracy benefit to using the Data API here, since channel ID lookup has nothing to do with transcript/timestamp precision.

---

## 4. Pipeline Stages

**Stage 0 — Transcript fetch** (code, no LLM)
Pull full timestamped transcript for the given YouTube URL.

**Stage 1 — Topic-level discovery** (single LLM call, full transcript)
Send the entire transcript in one call. Output: ordered list of topics, each with a name, start/end timestamp (must be an actual transcript-line timestamp, never estimated/rounded), and short description.

**Stage 2 — Topic validation** (code)
Check for gaps between consecutive topics, and flag any single topic spanning an unusually long duration for closer review.

**Stage 3 — Subtopic-level pass, per topic** (LLM call, one per topic — NOT one call for the whole video)
For each discovered topic, re-send only that topic's transcript window and ask for subtopic-level segments within it. This narrower scope is what gives precise, tight timestamps — the same principle already used in the Sadhana remediation spec's ingestion pipeline (Section 4 there).

**Stage 4 — Subtopic validation** (code)
Per topic: check gaps between subtopic segments, flag segments exceeding a max-duration threshold (recommend reusing the 20–25 min ceiling from the remediation spec), and flag suspiciously uniform consecutive durations (possible mechanical slicing, same failure mode seen previously).

**Stage 5 — Drill-down retry** (LLM call, scoped only to the failing window)
For any topic or subtopic segment that fails validation, re-run extraction scoped to just that narrower window. Repeat until compliant. Never re-run the full transcript.

**Stage 6 — Reconciliation** (LLM call, reused from existing project pattern)
Match newly-found subtopic labels against existing `subtopics` rows (handles phrasing variants). Write proposed matches to `subtopic_match_candidates` — do not auto-commit.

**Stage 7 — Human review**
Editor reviews proposed topic/subtopic assignments against the existing taxonomy for the selected board/class/subject/chapter. Confirms or corrects each mapping before commit.

**Stage 8 — Commit**
Insert resolved rows into `video_subtopic_segments` (and `video_resources` / `content_creators` if not already present, using the manually-entered channel ID from Section 3).

---

## 5. New Page Requirements

- **Selectors**: board, class, subject, chapter — reuse the existing taxonomy-picker component from the HITL Extraction Wizard rather than rebuilding it.
- **YouTube URL field.**
- **Model selector**: default to Meta (matching the existing default pattern in the generation studio), with the ability to scroll/change to an alternate model.
- **Extract button** → runs Stages 0–6 above, surfaces results for review.
- **Editor review UI**: for each proposed topic/subtopic segment, the editor picks the matching existing topic/subtopic from the chapter's taxonomy (dropdown), or flags it into the `subtopic_match_candidates` review flow if nothing matches. Manual timestamp override should be available before commit.
- **Playback test panel**: embed the YouTube video for the given URL using the **YouTube IFrame Player API**. Each confirmed segment in the list is clickable; clicking calls `player.seekTo(start_seconds, true)` to jump the embedded player to that exact point. This is the direct test of "does the timestamp actually land where it should."

---

## 6. Open Decisions / Gaps Not Yet Resolved

- **Frontend framework**: Q-Extract's SPA framework (React / Vue / other) isn't specified in current project docs. Needed before wiring up the IFrame Player API integration.
- **Transcript library choice**: confirm which specific library/package before implementation (e.g. `youtube-transcript-api`), and whether it needs to run locally vs. on a server (see IP-blocking risk in Section 3).
- **Caption quality spot-check**: pull transcripts for 2–3 real target videos (ideally including code-switched Hindi/English coaching content) and manually assess quality before trusting this pipeline on the full video library.
- **Model max-output token limit**: confirm the actual output cap for the Muse Spark Contributor tier being used, to make sure Stage 1's full topic list for the longest marathon videos fits in one response.
- **Max topic-duration threshold before treating Stage 3's per-topic call as itself needing internal scoping** — not expected to be a common case, but not yet defined numerically.

---

## 7. Explicitly Out of Scope for First Version

- Fixed-window / time-based chunking of the topic-level pass — rejected in favor of single full-transcript pass (Section 2).
- YouTube Data API for channel/creator lookup — manual entry instead (Section 3).
- Raw video-understanding (Gemini watching video directly) as the primary segmentation method — transcript-based approach adopted instead; video-understanding could be revisited later only if transcript quality proves insufficient on real content.
