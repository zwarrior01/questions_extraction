"""
Automatic video ingestion from YouTube captions (replaces the old transcript-localisation Path 1).

Why this design (measured on lectures already ingested through Path 2):
  * Hindi/Hinglish captions write English physics terms in Devanagari, so embedding raw transcript
    windows and vector-searching the English textbook barely works (28-44% topic agreement, 0-15%
    through textbook chunks). An LLM reads the Hindi fine, so the transcript is turned into short
    English descriptions FIRST, and only those are embedded.
  * Forcing the LLM to pick from the topic list mislabels content the list does not have, and a
    teacher may never say a concept's name. So the LLM describes without seeing the taxonomy and
    names concepts by their standard names (writes F = ma -> "Newton's second law"); embeddings
    then find candidates; the LLM only adjudicates unsure pieces, with NEW always allowed.

Stages (LLM tokens only where marked):
  1. fetch captions (free) -> 3-minute windows with [h:mm:ss] markers every ~30 s, filler squeezed
  2. DESCRIBE  [LLM]  per window: English summary, canonical concept keywords, type
                      (concept | practice_questions | doubt | revision | offtopic), question kinds, and
                      an in-window switch time with a description of the part after it
  3. MATCH     [1 embedding call per video]  descriptions vs chapter subtopics ("topic > subtopic")
                      and the chapter's stored textbook-chunk vectors (bridged chunk -> nearest subtopic)
  4. ADJUDICATE [LLM, unsure pieces only]  top-5 candidates or NEW
  5. DISCOVER  [LLM, one call]  NEW pieces grouped and named as a new subtopic of an existing topic or a
                      new topic (subtopic = topic name when there is no finer split); names that
                      duplicate the taxonomy (embedding) are mapped to the existing entity
  5b. BOUNDARIES [Jev, one small call per topic change]  each place where the topic changes (or teaching starts
                      or stops next to an off-topic stretch) is moved from Muse's ~30 s marker onto the caption line
                      where the teacher actually switches; topics are never changed (VIDEO_BOUNDARY_REFINE=off disables)
  6. CONSOLIDATE (code) + one LLM call for summaries: one row per topic per video, every time range
                      with its role (main / preview / practice / revision / continued), sub-segments
  7. STAGE     rows -> review queue (subtopic_match_candidates, kind 'agent_ingest')

Raw transcript text is only held in memory during a run; nothing but the final segments is stored.
"""

import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np

WINDOW_SEC = 180
MARK_SEC = 30
DESCRIBE_BATCH = 8
DESCRIBE_WORKERS = 3
ADJUDICATE_BATCH = 20
ACCEPT_SCORE = 0.56       # combined similarity to auto-accept a subtopic without an LLM call
                          # (0.52 let a v dv/dx piece through as "graphical derivation"; all accepts >= 0.57 were right)
ACCEPT_MARGIN = 0.05      # ... and its lead over the second candidate
DUPLICATE_NAME_SIM = 0.86  # a discovered name this close to an existing subtopic IS that subtopic
BOOK_SUPPORT_SIM = 0.45   # a piece this close to a textbook chunk is "in the textbook"
FLIP_MAX_SEC = 240        # an A-B-A flip this short (and unsure) is smoothed back to A
BOUNDARY_REFINE = os.getenv("VIDEO_BOUNDARY_REFINE", "jev").strip().lower()  # "jev" | "off"
BOUNDARY_SPAN_SEC = 45    # caption lines this far either side of Muse's boundary are the candidates (its error was <= ~35 s)
BOUNDARY_WORKERS = 4

PIECE_TYPES = {"concept", "practice_questions", "doubt", "revision", "offtopic"}


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------

def hms(sec: float) -> str:
    sec = int(max(0, sec))
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def to_sec(ts: Any) -> Optional[int]:
    try:
        parts = [int(float(x)) for x in str(ts).strip().strip("[]").split(":")]
    except (TypeError, ValueError):
        return None
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    return None


def _unit(m: np.ndarray) -> np.ndarray:
    m = np.asarray(m, dtype=np.float32)
    if m.ndim == 1:
        m = m[None, :]
    return m / (np.linalg.norm(m, axis=1, keepdims=True) + 1e-9)


def _cos(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine similarity of two vectors (1-D or one row) as a plain float. _unit returns a row, so row @ row.T is a
    1-element array, which NumPy 2.5+ no longer converts with float()."""
    return float(_unit(a)[0] @ _unit(b)[0])


def _parse_vec(v: Any) -> Optional[np.ndarray]:
    if v is None:
        return None
    try:
        arr = np.asarray(json.loads(v) if isinstance(v, str) else v, dtype=np.float32)
        return arr if arr.ndim == 1 and arr.size > 0 else None
    except Exception:
        return None


def _json_list(text: str) -> List[Any]:
    import json_repair
    t = (text or "").strip()
    if t.startswith("```"):
        t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    parsed = json_repair.repair_json(t, return_objects=True)
    if isinstance(parsed, dict):
        parsed = parsed.get("results") or parsed.get("items") or [parsed]
    return parsed if isinstance(parsed, list) else []


_FILLER = re.compile(r"(?:(?<=\s)|^)(?:बेटा|बेटे|बच्चों|समझ\s*गए\??|ठीक\s*है\??|ओके|अच्छा[।,]?|हां[।,]?|हम्म)(?=[\s।,?]|$)")


def squeeze(text: str) -> str:
    """Drops chatter fillers and immediate repeats ("क्या है? क्या है?") -- ~15-25% fewer tokens."""
    t = _FILLER.sub(" ", text)
    t = re.sub(r"(\b[^\s।?]+(?:\s+[^\s।?]+){0,3}[।?]?)(?:\s+\1)+", r"\1", t)
    return re.sub(r"\s+", " ", t).strip()


# ---------------------------------------------------------------------------
# LLM plumbing (model = Settings -> "Video topic detection", default muse-spark-1.3-contributor)
# ---------------------------------------------------------------------------

class _LLM:
    def __init__(self, model: Optional[str] = None):
        from backend.services.model_registry import get_task_model
        from backend.services.llm_providers import get_chat_client, provider_for_model
        self.model = get_task_model("video", model)
        self.provider = provider_for_model(self.model)
        self.client = get_chat_client(self.provider)
        self.tokens: Dict[str, int] = {}
        # Hidden reasoning was ~91% of Muse's output on describe batches; "low" cut a batch from 25.8k to
        # 13.8k tokens (3x faster) with equally good descriptions. Empty = provider default.
        self.effort = os.getenv("VIDEO_REASONING_EFFORT", "low").strip().lower() if self.provider in ("meta", "openai") else ""

    def ask(self, stage: str, system: str, user: str, retries: int = 3) -> str:
        from backend.services.token_logger import log_token_usage
        last = None
        for attempt in range(retries):
            try:
                extra = {"reasoning_effort": self.effort} if self.effort else {}
                r = self.client.chat.completions.create(
                    model=self.model, temperature=0, **extra,
                    messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
                self.tokens[stage] = self.tokens.get(stage, 0) + int(getattr(r.usage, "total_tokens", 0) or 0)
                try:
                    log_token_usage(action=f"Video Auto-Ingest ({stage})", model_name=self.model, items_count=1, response_obj=r)
                except Exception:
                    pass
                return r.choices[0].message.content or ""
            except Exception as e:
                last = e
                if self.effort and "reasoning" in str(e).lower():  # model does not take the parameter
                    self.effort = ""
                    continue
                if "quota" in str(e).lower() or "insufficient" in str(e).lower():
                    break
                time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"{stage} failed: {last}")


# ---------------------------------------------------------------------------
# 1. windows
# ---------------------------------------------------------------------------

def build_windows(snippets: List[Dict[str, Any]], window_sec: int = WINDOW_SEC) -> List[Dict[str, Any]]:
    buckets: Dict[int, List[str]] = {}
    last_mark: Dict[int, float] = {}
    for s in snippets:
        start = float(s.get("start") or 0)
        w = int(start // window_sec)
        parts = buckets.setdefault(w, [])
        if start - last_mark.get(w, -1e9) >= MARK_SEC:
            parts.append(f"[{hms(start)}]")
            last_mark[w] = start
        parts.append(str(s.get("text") or ""))
    return [{"i": w, "start": w * window_sec, "end": (w + 1) * window_sec, "text": squeeze(" ".join(buckets[w]))}
            for w in sorted(buckets)]


# ---------------------------------------------------------------------------
# 2. describe (taxonomy-free)
# ---------------------------------------------------------------------------

DESCRIBE_SYSTEM = """You index a recorded physics/chemistry/biology lecture (usually Hindi or Hinglish) for an
Indian exam-prep app. Each 3-minute window is split into PARTS = teaching units as the teacher runs them: one
solved question, one derivation, one explanation. Describe each part in ENGLISH -- do not use or invent a
syllabus, just describe what the text shows.
For each window return "parts" (1-3, in time order). Each part:
- "at": the [h:mm:ss] marker where the part starts (null for the first part, which starts with the window).
- "cont": FIRST part only -- true if it continues the unit already running at the end of the previous window
  (the same question, derivation or explanation carries on); false if something new starts. Later parts: false.
  Teachers signal new units: "next question", "अगला सवाल", "question number 3", reading options, "answer is".
- "kind": question (solving a question/numerical/MCQ) | example (worked example) | derivation | concept |
  doubt (answering a student) | revision (quick recap of earlier topics) | offtopic (intro, break, ads,
  motivation, other subject).
- "sum": <= 22 words. For a question: what it asks (e.g. "Q: time for two trains to cross each other").
- "kw": 3-8 STANDARD concept names as a textbook would write them, even when the teacher never says the name
  (teacher writes F = ma for a block -> "Newton's second law"). Concepts only.
- "q": for questions/examples, kinds like "NEET PYQ", "JEE Main PYQ", "JEE Advanced", "numericals",
  "conceptual MCQs", "assertion-reason"; else [].
- "ev": 2-3 EVIDENCE quotes copied VERBATIM from the window text (same script and spelling, 3-12 words each):
  the formula, definition or question sentence. Never translate or paraphrase a quote; [] for offtopic.
Start a new part only for a real change of unit (new question, derivation finished, new idea).
The evidence quotes are checked against the transcript.
Return ONLY JSON: [{"w":1,"parts":[{"at":null,"cont":false,"kind":"concept","sum":"...","kw":["..."],"q":[],"ev":["..."]}]}]"""

# "fine" (default): the model splits windows into parts wherever a unit changes.
# "lean": one part per window unless something really changes. Measured on a 1.9 h lecture it saved no tokens
# (the cost is reading/reasoning over the transcript, not writing) and lost accuracy (69% -> 52% agreement,
# 20 -> 11 solved questions), so it is kept only as an option.
PARTS_MODE = os.getenv("VIDEO_PARTS_MODE", "fine").strip().lower()
if PARTS_MODE != "fine":
    DESCRIBE_SYSTEM += """
MOST WINDOWS ARE ONE PART. Add a second part only when a NEW question starts or the subject clearly changes
inside the window; never split one explanation, one derivation or one solution into several parts."""

STRICT_SYSTEM = DESCRIBE_SYSTEM + """
STRICT RE-CHECK: an earlier description of this window could not be backed by quotes from its text. Read the
text again, copy the evidence quotes character-for-character first, and base "sum" and "kw" ONLY on them."""

KIND_TYPE = {"question": "practice_questions", "example": "practice_questions", "practice_questions": "practice_questions",
             "derivation": "concept", "concept": "concept", "doubt": "doubt", "revision": "revision", "offtopic": "offtopic"}
UNIT_MAX_SEC = 25 * 60     # a continued unit is split after this long
UNIT_JOIN_SIM = 0.50       # a "continues" link is ignored when the two parts do not look alike


def _parts_of(x: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Parts of one window description; also reads the older single-description format."""
    if isinstance(x.get("parts"), list) and x["parts"]:
        return [p for p in x["parts"] if isinstance(p, dict)]
    first = {**x, "at": None, "cont": None, "kind": x.get("type")}
    parts = [first]
    if isinstance(x.get("after"), dict) and x.get("switch_at"):
        parts.append({**x["after"], "at": x["switch_at"], "cont": False, "kind": x["after"].get("type")})
    return parts


def _norm_quote(s: str) -> str:
    s = re.sub(r"\[\d{1,2}:\d{2}(?::\d{2})?\]", " ", str(s or ""))
    return re.sub(r"[\s।॥.,!?;:'\"()\-]+", "", s).lower()


def ground_quotes(quotes: List[Any], text: str) -> List[Dict[str, Any]]:
    """Which evidence quotes really occur in the window text (whitespace/punctuation-insensitive, 80% fuzzy)."""
    from difflib import SequenceMatcher
    hay = _norm_quote(text)
    out = []
    for q in quotes or []:
        q = str(q or "").strip()
        n = _norm_quote(q)
        if len(n) < 4:
            continue
        found = n in hay
        if not found and hay:
            m = SequenceMatcher(None, hay, n, autojunk=False).find_longest_match(0, len(hay), 0, len(n))
            found = m.size >= 0.8 * len(n)
        out.append({"quote": q[:160], "found": bool(found)})
    return out


def _part_type(p: Dict[str, Any]) -> str:
    return KIND_TYPE.get(str(p.get("kind") or p.get("type") or "concept").lower(), "concept")


def describe_windows(windows: List[Dict[str, Any]], llm: _LLM,
                     progress: Optional[Callable[[str, float], None]] = None,
                     cache: Optional[Dict[str, Any]] = None,
                     on_batch: Optional[Callable[[Dict[str, Any]], None]] = None) -> List[Dict[str, Any]]:
    """Returns the lecture as parts (pieces). ``cache``: str(window index) -> description (resume)."""
    batches = [windows[b:b + DESCRIBE_BATCH] for b in range(0, len(windows), DESCRIBE_BATCH)]
    by_window: Dict[int, Dict[str, Any]] = {}
    cache = cache if cache is not None else {}
    done = [0]

    def parse(out, batch):
        res = {}
        for x in out:
            if isinstance(x, dict):
                try:
                    j = int(x.get("w") or 0)
                except (TypeError, ValueError):
                    continue
                if 1 <= j <= len(batch):
                    res[batch[j - 1]["i"]] = x
        return res

    def run(batch_idx: int):
        batch = batches[batch_idx]
        if all(str(w["i"]) in cache for w in batch):
            return {w["i"]: cache[str(w["i"])] for w in batch}
        prev_tail = ""
        prev = next((w for w in windows if w["i"] == batch[0]["i"] - 1), None)
        if prev:
            prev_tail = f"(end of the previous window, for context only: ...{prev['text'][-400:]})\n\n"
        user = prev_tail + "\n\n".join(
            f"#{j + 1} ({hms(w['start'])}-{hms(w['end'])}):\n{w['text'][:5000]}" for j, w in enumerate(batch))
        return parse(_json_list(llm.ask("describe", DESCRIBE_SYSTEM, user)), batch)

    with ThreadPoolExecutor(max_workers=DESCRIBE_WORKERS) as ex:
        for res in ex.map(run, range(len(batches))):
            by_window.update(res)
            for i, d in res.items():
                cache[str(i)] = d
            if on_batch:
                on_batch(cache)
            done[0] += 1
            if progress:
                progress("describe", done[0] / max(1, len(batches)))

    # Windows the model returned nothing usable for (truncated / malformed JSON) are retried in small
    # batches; they must never silently turn into "off-topic" (that once dropped 18 minutes of teaching).
    for _ in range(2):
        missing = [w for w in windows if w["i"] not in by_window]
        if not missing:
            break
        for b in range(0, len(missing), 3):
            small = missing[b:b + 3]
            user = "\n\n".join(f"#{j + 1} ({hms(w['start'])}-{hms(w['end'])}):\n{w['text'][:5000]}" for j, w in enumerate(small))
            try:
                got = parse(_json_list(llm.ask("describe_retry", DESCRIBE_SYSTEM, user)), small)
            except Exception:
                got = {}
            by_window.update(got)
            for i, d in got.items():
                cache[str(i)] = d
        if on_batch:
            on_batch(cache)
    undescribed = {w["i"] for w in windows if w["i"] not in by_window}

    # Grounding: a window whose teaching parts cannot be backed by quotes from its own text may be a
    # misreading. Re-read it once with a strict prompt; if still unbacked it is flagged for review.
    def grounded(x: Dict[str, Any], text: str) -> bool:
        return all(_part_type(p) == "offtopic" or any(e["found"] for e in ground_quotes(p.get("ev") or [], text))
                   for p in _parts_of(x))

    suspects = [w for w in windows if w["i"] in by_window and not by_window[w["i"]].get("_rechecked")
                and not grounded(by_window[w["i"]], w["text"])]
    for b in range(0, len(suspects), 4):
        batch = suspects[b:b + 4]
        user = "\n\n".join(f"#{j + 1} ({hms(w['start'])}-{hms(w['end'])}):\n{w['text'][:5000]}" for j, w in enumerate(batch))
        try:
            redo = parse(_json_list(llm.ask("recheck", STRICT_SYSTEM, user)), batch)
        except Exception:
            redo = {}
        for w in batch:
            x = redo.get(w["i"])
            if x and (grounded(x, w["text"]) or not grounded(by_window[w["i"]], w["text"])):
                by_window[w["i"]] = x
            by_window[w["i"]]["_rechecked"] = True
            cache[str(w["i"])] = by_window[w["i"]]
        if on_batch:
            on_batch(cache)
    suspect_ids = {w["i"] for w in suspects}

    pieces: List[Dict[str, Any]] = []
    for w in windows:
        if w["i"] in undescribed:  # visible gap for the reviewer, excluded from matching
            pieces.append({"start": w["start"], "end": w["end"], "summary": "(not described: the model returned no answer)",
                           "keywords": [], "type": "offtopic", "kind": "undescribed", "question_types": [], "evidence": [],
                           "grounded": False, "needs_check": True, "undescribed": True, "cont": False, "rechecked": False})
            continue
        x = by_window[w["i"]]
        parts = _parts_of(x)
        starts = []
        for k, p in enumerate(parts):
            t = to_sec(p.get("at")) if (k and p.get("at")) else None
            starts.append(t if (t is not None and w["start"] < t < w["end"]) else (w["start"] if k == 0 else None))
        kept = [(s, p) for s, p in zip(starts, parts) if s is not None]
        kept.sort(key=lambda sp: sp[0])
        for k, (start, p) in enumerate(kept):
            end = kept[k + 1][0] if k + 1 < len(kept) else w["end"]
            if end <= start:
                continue
            t = _part_type(p)
            evidence = ground_quotes(p.get("ev") or [], w["text"])
            ok = t == "offtopic" or any(e["found"] for e in evidence)
            pieces.append({
                "start": int(start), "end": int(end),
                "summary": str(p.get("sum") or "").strip(),
                "keywords": [str(kw).strip() for kw in (p.get("kw") or []) if str(kw).strip()][:8],
                "type": t, "kind": str(p.get("kind") or t),
                "question_types": [str(q) for q in (p.get("q") or []) if str(q).strip()],
                "evidence": evidence, "grounded": ok, "needs_check": not ok,
                "cont": bool(p.get("cont")) if k == 0 else False,
                "rechecked": w["i"] in suspect_ids,
            })
    return pieces


def build_units(pieces: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Joins parts that continue each other into teaching units (one question, one derivation...).
    A "continues" link is honoured only for compatible kinds, similar content and units under 25 minutes,
    so one wrong link cannot glue two topics together.
    """
    from backend.services.embedding_service import embed_texts
    if not pieces:
        return []
    V = _unit(embed_texts([_piece_text(p) for p in pieces]))
    units: List[Dict[str, Any]] = []
    for i, p in enumerate(pieces):
        u = units[-1] if units else None
        join = (u is not None and p["cont"] and p["type"] != "offtopic" and u["type"] != "offtopic"
                and (p["type"] == u["type"] or {p["type"], u["type"]} <= {"concept", "revision"})
                and p["end"] - u["start"] <= UNIT_MAX_SEC and p["start"] - u["end"] <= 5
                and _cos(V[i], V[u["_members"]].mean(0)) >= UNIT_JOIN_SIM)
        if join:
            u["_members"].append(i)
            u["end"] = p["end"]
        else:
            units.append({"_members": [i], "start": p["start"], "end": p["end"], "type": p["type"]})
    out = []
    for u in units:
        ms = [pieces[i] for i in u["_members"]]
        kws: List[str] = []
        for m in ms:
            kws += [k for k in m["keywords"] if k not in kws]
        needs = any(m["needs_check"] for m in ms)
        out.append({
            "start": u["start"], "end": u["end"], "type": u["type"], "kind": ms[0]["kind"],
            "title": ms[0]["summary"],
            "summary": " / ".join(m["summary"] for m in ms if m["summary"])[:400],
            "keywords": kws[:10],
            "question_types": sorted({q for m in ms for q in m["question_types"]}),
            "evidence": [e for m in ms for e in m["evidence"]],
            "grounded": not needs, "needs_check": needs,
            "undescribed": any(m.get("undescribed") for m in ms),
            "rechecked": any(m["rechecked"] for m in ms),
            "parts": [{"start": m["start"], "end": m["end"], "summary": m["summary"], "kind": m["kind"]} for m in ms],
        })
    return out


# ---------------------------------------------------------------------------
# 3. chapter index (loaded once per chapter; textbook vectors are the stored ones)
# ---------------------------------------------------------------------------

def load_chapter_index(chapter_id: str) -> Dict[str, Any]:
    from backend.services.supabase_service import get_supabase_client
    from backend.services.embedding_service import embed_texts
    sb = get_supabase_client()
    topics = sb.table("topics").select("id,name").eq("chapter_id", chapter_id).execute().data or []
    tname = {t["id"]: t["name"] for t in topics}
    subs = []
    if topics:
        subs = sb.table("subtopics").select("id,name,topic_id").in_("topic_id", list(tname)).execute().data or []
    # every topic needs at least one subtopic to be matchable: use the topic itself (same name rule)
    covered = {s["topic_id"] for s in subs}
    for t in topics:
        if t["id"] not in covered:
            subs.append({"id": None, "name": t["name"], "topic_id": t["id"], "virtual": True})
    for k, s in enumerate(subs):
        s["key"] = f"S{k + 1}"
        s["topic_name"] = tname.get(s["topic_id"], "")
    sub_text = [f"{s['topic_name']} > {s['name']}" if s["name"] != s["topic_name"] else s["name"] for s in subs]
    S = _unit(embed_texts(sub_text)) if subs else np.zeros((0, 1536), np.float32)

    chunks = sb.table("textbook_chunks").select("id,topic_id,chunk_text,embedding").eq("chapter_id", chapter_id) \
        .execute().data or []
    vecs, kept = [], []
    for c in chunks:
        v = _parse_vec(c.get("embedding"))
        if v is not None and v.size == S.shape[1]:
            vecs.append(v)
            kept.append(c)
    C = _unit(np.stack(vecs)) if vecs else np.zeros((0, S.shape[1] or 1536), np.float32)
    chunk_sub = (C @ S.T).argmax(1) if len(kept) and len(subs) else np.zeros(0, int)
    return {"chapter_id": chapter_id, "topics": topics, "tname": tname, "subs": subs, "S": S,
            "chunks": kept, "C": C, "chunk_sub": chunk_sub}


# ---------------------------------------------------------------------------
# 3-4. match + adjudicate
# ---------------------------------------------------------------------------

def _piece_text(p: Dict[str, Any]) -> str:
    return (p["summary"] + (" | " + ", ".join(p["keywords"]) if p["keywords"] else "")).strip() or "none"


def match_pieces(pieces: List[Dict[str, Any]], idx: Dict[str, Any]) -> np.ndarray:
    """Scores every non-offtopic piece; accepts confident ones. Returns the piece vectors."""
    from backend.services.embedding_service import embed_texts
    P = _unit(embed_texts([_piece_text(p) for p in pieces])) if pieces else np.zeros((0, 1536), np.float32)
    S, C, subs = idx["S"], idx["C"], idx["subs"]
    sim_s = P @ S.T if len(subs) else np.zeros((len(pieces), 0))
    sim_c = P @ C.T if len(idx["chunks"]) else np.zeros((len(pieces), 0))
    for i, p in enumerate(pieces):
        p["book_support"] = float(sim_c[i].max()) if sim_c.shape[1] else 0.0
        if p["type"] == "offtopic" or not len(subs):
            p["status"] = "skip"
            continue
        book = np.zeros(len(subs), np.float32)
        if sim_c.shape[1]:
            for c in sim_c[i].argsort()[-5:]:
                j = int(idx["chunk_sub"][c])
                book[j] = max(book[j], float(sim_c[i, c]))
        combined = 0.8 * sim_s[i] + 0.2 * book
        order = combined.argsort()[::-1]
        p["candidates"] = [(int(j), float(combined[j])) for j in order[:5]]
        top, second = combined[order[0]], (combined[order[1]] if len(order) > 1 else 0.0)
        p["score"], p["margin"] = float(top), float(top - second)
        if top >= ACCEPT_SCORE and top - second >= ACCEPT_MARGIN and p.get("grounded", True):
            p["sub_idx"], p["status"], p["method"] = int(order[0]), "matched", "embedding"
        else:
            p["status"] = "unsure"
    return P


ADJUDICATE_SYSTEM = """Match each lecture piece to the ONE chapter subtopic it actually teaches. The candidates are
the closest subtopics by meaning. Judge by what is taught, not by shared words. Each piece has an English
summary and verbatim quotes from the (Hindi/Hinglish) lecture; trust the quotes over the summary when they
disagree. If none of the candidates is what the piece teaches (the concept is missing from the syllabus
list), answer "NEW".
Return ONLY JSON: [{"p":1,"s":"S4"}] -- "s" is a candidate key or "NEW"."""


BLOCK_SIM = 0.80  # consecutive unsure units this alike (same kind, same top candidate) share one decision


def _blocks(unsure: List[Dict[str, Any]], P: Optional[np.ndarray], pieces: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
    """Runs of adjacent, similar unsure units (e.g. five significant-figure questions in a row)."""
    if P is None:
        return [[p] for p in unsure]
    pos = {id(p): i for i, p in enumerate(pieces)}
    blocks: List[List[Dict[str, Any]]] = []
    for p in unsure:
        prev = blocks[-1][-1] if blocks else None
        if prev is not None and pos[id(p)] == pos[id(prev)] + 1 and p["type"] == prev["type"] \
                and p["candidates"][0][0] == prev["candidates"][0][0] \
                and _cos(P[pos[id(p)]], P[pos[id(blocks[-1][0])]]) >= BLOCK_SIM:
            blocks[-1].append(p)
        else:
            blocks.append([p])
    return blocks


def adjudicate(pieces: List[Dict[str, Any]], idx: Dict[str, Any], llm: _LLM, P: Optional[np.ndarray] = None) -> None:
    unsure = [p for p in pieces if p.get("status") == "unsure"]
    subs = idx["subs"]
    by_key = {s["key"]: j for j, s in enumerate(subs)}
    blocks = _blocks(unsure, P, pieces)
    for b in range(0, len(blocks), ADJUDICATE_BATCH):
        batch = blocks[b:b + ADJUDICATE_BATCH]
        lines = []
        for k, blk in enumerate(batch, 1):
            p = blk[0]
            cands = "; ".join(f"{subs[j]['key']} {subs[j]['topic_name']} > {subs[j]['name']}" for j, _ in p["candidates"])
            quotes = " | ".join(e["quote"] for q in blk[:2] for e in q.get("evidence") or [] if e.get("found"))[:300]
            more = f" (+{len(blk) - 1} similar consecutive: " + "; ".join(q["summary"][:60] for q in blk[1:3]) + ")" if len(blk) > 1 else ""
            lines.append(f"P{k} [{p['type']}] {_piece_text(p)}{more}" + (f"\n   quotes: {quotes}" if quotes else "")
                         + f"\n   candidates: {cands}")
        out = _json_list(llm.ask("adjudicate", ADJUDICATE_SYSTEM, "\n".join(lines)))
        for x in out:
            if not isinstance(x, dict):
                continue
            m = re.search(r"\d+", str(x.get("p") or ""))
            if not m or not 1 <= int(m.group()) <= len(batch):
                continue
            blk = batch[int(m.group()) - 1]
            choice = str(x.get("s") or "").strip().upper()
            allowed = {subs[j]["key"] for j, _ in blk[0]["candidates"]}
            for p in blk:
                if choice in allowed:
                    p["sub_idx"], p["status"], p["method"] = by_key[choice], "matched", "llm" if p is blk[0] else "llm_block"
                elif choice == "NEW":
                    p["status"] = "new"
    for p in unsure:  # no usable answer: keep the best candidate, flagged low-confidence
        if p.get("status") == "unsure":
            p["sub_idx"], p["status"], p["method"] = p["candidates"][0][0], "matched", "fallback"


# ---------------------------------------------------------------------------
# 5. discover new topics / subtopics
# ---------------------------------------------------------------------------

DISCOVER_SYSTEM = """Some parts of a lecture teach concepts that are missing from the chapter's syllabus list.
For each group, decide where it belongs:
- "parent": the key of the EXISTING topic it belongs under (T-keys below), or "NEW" if it is a separate topic.
- "topic_name": only when parent is NEW -- a short textbook-style topic name.
- "subtopic_name": a short textbook-style name of the CONCEPT (e.g. "Average speed and average velocity"). Never
  name the activity: no "example", "problems", "practice", "revision", "calculation", "introduction to". Groups
  that teach the same concept MUST get the same subtopic_name. If the group is a whole new topic with no finer
  division, use the topic name again.
- "existing": if the group actually teaches an EXISTING subtopic from the list (just worded differently), its
  S-key; otherwise null.
- "in_scope": false if it is outside this chapter (another chapter or subject); true otherwise.
Never repeat a name already in the list; prefer an existing topic as parent when it fits.
Return ONLY JSON: [{"g":1,"parent":"T2","topic_name":null,"subtopic_name":"...","existing":null,"in_scope":true}]"""

MIN_PROPOSAL_SEC = 150  # smaller discoveries that are only practice/revision are folded into the best candidate


def discover(pieces: List[Dict[str, Any]], P: np.ndarray, idx: Dict[str, Any], llm: _LLM) -> List[Dict[str, Any]]:
    from backend.services.embedding_service import embed_texts
    new_ids = sorted((i for i, p in enumerate(pieces) if p.get("status") == "new"), key=lambda i: pieces[i]["start"])
    if not new_ids:
        return []

    # group by meaning; a piece that directly continues the previous group needs less similarity
    groups: List[Dict[str, Any]] = []
    for i in new_ids:
        v = _unit(P[i])
        best, best_sim = None, 0.0
        for g in groups:
            sim = _cos(v, g["centroid"])
            if pieces[i]["start"] - g["end"] <= WINDOW_SEC:
                sim += 0.1  # adjacency bonus
            if sim > best_sim:
                best, best_sim = g, sim
        if best is not None and best_sim >= 0.74:
            best["members"].append(i)
            best["centroid"] = P[best["members"]].mean(0)
            best["end"] = max(best["end"], pieces[i]["end"])
        else:
            groups.append({"members": [i], "centroid": P[i].copy(), "end": pieces[i]["end"]})

    subs, topics = idx["subs"], idx["topics"]
    tkeys = {f"T{k + 1}": t for k, t in enumerate(topics)}
    listing = []
    for k, t in tkeys.items():
        names = [f"{s['key']} {s['name']}" for s in subs if s["topic_id"] == t["id"]]
        listing.append(f"{k} {t['name']}: " + "; ".join(names))
    lines = []
    for g_i, g in enumerate(groups, 1):
        ms = [pieces[i] for i in g["members"]]
        kws = sorted({k for p in ms for k in p["keywords"]})[:12]
        mins = sum(p["end"] - p["start"] for p in ms) // 60
        lines.append(f"G{g_i} ({mins} min): " + " / ".join(p["summary"] for p in ms[:4]) + f" | concepts: {', '.join(kws)}")
    out = _json_list(llm.ask("discover", DISCOVER_SYSTEM, "SYLLABUS:\n" + "\n".join(listing) + "\n\nGROUPS:\n" + "\n".join(lines)))
    decided: Dict[int, Dict[str, Any]] = {}
    for x in out:
        if isinstance(x, dict):
            m = re.search(r"\d+", str(x.get("g") or ""))
            if m:
                decided[int(m.group())] = x
    by_key = {s["key"]: j for j, s in enumerate(subs)}

    # one proposal per (parent, concept name); groups the model mapped to an existing subtopic are matched
    merged: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for g_i, g in enumerate(groups, 1):
        x = decided.get(g_i) or {}
        members = g["members"]
        existing = by_key.get(str(x.get("existing") or "").strip().upper())
        if existing is not None:
            for i in members:
                pieces[i].update(sub_idx=existing, status="matched", method="discovered_existing")
            continue
        if x.get("in_scope") is False:
            for i in members:
                pieces[i].update(status="out_of_scope", type="offtopic")
            continue
        parent = tkeys.get(str(x.get("parent") or "").strip().upper())
        sub_name = str(x.get("subtopic_name") or "").strip()
        topic_name = parent["name"] if parent else (str(x.get("topic_name") or "").strip() or sub_name)
        sub_name = sub_name or topic_name
        key = (parent["id"] if parent else f"new:{topic_name.lower()}", sub_name.lower())
        prop = merged.setdefault(key, {"members": [], "parent_topic_id": parent["id"] if parent else None,
                                       "topic_name": topic_name, "subtopic_name": sub_name, "in_scope": True})
        prop["members"].extend(members)
    proposals = list(merged.values())

    # names that duplicate the taxonomy by meaning are the existing subtopic; near-identical proposals merge
    if proposals and len(subs):
        texts = [f"{p['topic_name']} > {p['subtopic_name']}" if p["subtopic_name"] != p["topic_name"] else p["subtopic_name"]
                 for p in proposals]
        N = _unit(embed_texts(texts))
        sims = N @ idx["S"].T
        for p, row in zip(proposals, sims):
            j = int(row.argmax())
            p["nearest_existing"] = {"name": subs[j]["name"], "topic": subs[j]["topic_name"], "similarity": round(float(row[j]), 3)}
            if row[j] >= DUPLICATE_NAME_SIM:
                p["duplicate_of"] = j
        pp = N @ N.T
        for a in range(len(proposals)):
            for b in range(a):
                pa, pb = proposals[a], proposals[b]
                if pa.get("absorbed") or pb.get("absorbed") or pa["parent_topic_id"] != pb["parent_topic_id"]:
                    continue
                if pp[a, b] >= 0.85:
                    pb["members"].extend(pa["members"])
                    pa["absorbed"] = True
        proposals = [p for p in proposals if not p.get("absorbed")]

    kept = []
    for p in proposals:
        ms = [pieces[i] for i in p["members"]]
        p["duration"] = sum(m["end"] - m["start"] for m in ms)
        p["book_support"] = round(max(m["book_support"] for m in ms), 3)
        teaches = any(m["type"] in ("concept", "doubt") for m in ms)
        if "duplicate_of" in p:
            for i in p["members"]:
                pieces[i].update(sub_idx=p["duplicate_of"], status="matched", method="discovered_existing")
        elif p["duration"] < MIN_PROPOSAL_SEC and not teaches:
            for i in p["members"]:  # too small to be a syllabus entry: keep it under its best candidate
                pieces[i].update(sub_idx=pieces[i]["candidates"][0][0], status="matched", method="fallback")
        else:
            for i in p["members"]:
                pieces[i]["status"], pieces[i]["proposal"] = "proposed", p
            kept.append(p)
    return kept


# ---------------------------------------------------------------------------
# 5b. topic boundaries (Jev)
# ---------------------------------------------------------------------------

BOUNDARY_QUESTION = ("In `transcript_lines` (a Hindi/Hinglish lecture), at which line does the teacher stop `before` "
                     "and begin `after`?")


def _side(p: Dict[str, Any], idx: Dict[str, Any]) -> Tuple[Optional[str], Dict[str, str]]:
    """(topic key or None when not teaching, what the boundary question is told about this side)."""
    ent = _entity(p, idx) if p["type"] != "offtopic" else None
    if not ent:
        return None, {"topic": "not teaching (intro, break, chat, other subject)", "what_happens": p.get("summary") or ""}
    label = ent[1] if ent[3] == ent[1] else f"{ent[1]} > {ent[3]}"
    return ent[0], {"topic": label, "what_happens": p.get("summary") or ""}


def refine_boundaries(pieces: List[Dict[str, Any]], snippets: List[Dict[str, Any]], idx: Dict[str, Any]) -> Dict[str, Any]:
    """
    Moves each topic boundary from Muse's ~30 s marker onto the caption line where the teacher actually switches
    ("अब बढ़ते हैं ... की तरफ"). Only where the topic changes, or teaching starts/stops next to an off-topic stretch;
    only within +/- BOUNDARY_SPAN_SEC; Muse's topic decisions are never changed. Measured on a 2 h lecture: Muse's
    boundaries were 3-35 s off and Jev picked the spoken transition line at all 10 of them, including the ones it
    gave low confidence, so there is no confidence gate. Any failure keeps Muse's boundary.
    """
    from backend.services import jev_client
    stats: Dict[str, Any] = {"considered": 0, "moved": 0, "errors": 0}
    if BOUNDARY_REFINE == "off":
        return {**stats, "skipped": "VIDEO_BOUNDARY_REFINE=off"}
    if not jev_client.jev_available():
        return {**stats, "skipped": "no JEV_API_KEY"}
    from typesafe_sdk import Choice

    seq = sorted((p for p in pieces if not p.get("undescribed")), key=lambda p: p["start"])
    jobs = []
    for a, b in zip(seq, seq[1:]):
        (ka, sa), (kb, sb) = _side(a, idx), _side(b, idx)
        if ka == kb or abs(b["start"] - a["end"]) > 5:  # same topic, both off-topic, or not adjacent
            continue
        t = b["start"]
        lines = [s for s in snippets if t - BOUNDARY_SPAN_SEC <= float(s.get("start") or 0) < t + BOUNDARY_SPAN_SEC][:120]
        if len(lines) < 3:
            continue
        state = {"before": sa, "after": sb,
                 "transcript_lines": "\n".join(f"L{i:03d}| [{hms(float(s['start']))}] {s.get('text') or ''}" for i, s in enumerate(lines))}
        jobs.append((a, b, t, lines, state))
    stats["considered"] = len(jobs)

    def decide(job):
        _, _, _, lines, state = job
        q = {"start": Choice(instructions=BOUNDARY_QUESTION, criteria={f"L{i:03d}": None for i in range(len(lines))})}
        return jev_client.ask(state, q, action="Video Auto-Ingest (boundary)")["start"]

    with ThreadPoolExecutor(max_workers=BOUNDARY_WORKERS) as ex:
        futures = [ex.submit(decide, j) for j in jobs]
    for (a, b, t, lines, _), fut in zip(jobs, futures):
        try:
            ans = fut.result()
            new_t = int(float(lines[int(ans.choice[1:])]["start"]))
        except Exception as e:
            stats["errors"] += 1
            stats["last_error"] = str(e)[:200]
            continue
        # checked against the current times: a neighbouring boundary may already have moved
        if new_t != t and a["start"] < new_t < b["end"] and b["start"] == t:
            a["end"] = b["start"] = new_t
            b["boundary"] = {"muse": t, "jev": new_t, "confidence": round(float(ans.confidence), 3)}
            stats["moved"] += 1
    return stats


# ---------------------------------------------------------------------------
# 6. consolidate into rows
# ---------------------------------------------------------------------------

def _entity(p: Dict[str, Any], idx: Dict[str, Any]) -> Optional[Tuple[str, str, Optional[str], str]]:
    """(topic_key, topic_name, subtopic_id, subtopic_name) of a piece; topic_key 'new:<name>' for new topics."""
    if p.get("status") == "matched":
        s = idx["subs"][p["sub_idx"]]
        return s["topic_id"], s["topic_name"], s["id"], s["name"]
    if p.get("status") == "proposed":
        prop = p["proposal"]
        key = prop["parent_topic_id"] or f"new:{prop['topic_name'].lower()}"
        return key, prop["topic_name"], None, prop["subtopic_name"]
    return None


def consolidate(pieces: List[Dict[str, Any]], idx: Dict[str, Any], video_end: int) -> List[Dict[str, Any]]:
    seq = [p for p in sorted(pieces, key=lambda p: p["start"]) if p["type"] != "offtopic" and _entity(p, idx)]
    for p in seq:
        p["entity"] = _entity(p, idx)

    # smooth short, unsure A-B-A flips
    for k in range(1, len(seq) - 1):
        a, b, c = seq[k - 1], seq[k], seq[k + 1]
        if a["entity"][0] == c["entity"][0] != b["entity"][0] and b["end"] - b["start"] <= FLIP_MAX_SEC \
                and b.get("method") in ("fallback", "llm", "llm_block") and b.get("score", 0) < ACCEPT_SCORE:
            b["entity"], b["smoothed"] = a["entity"], True

    # contiguous ranges per topic (a range continues across pieces of the same topic)
    ranges: List[Dict[str, Any]] = []
    for p in seq:
        if ranges and ranges[-1]["topic"] == p["entity"][0] and p["start"] - ranges[-1]["end"] <= WINDOW_SEC:
            ranges[-1]["end"] = max(ranges[-1]["end"], p["end"])
            ranges[-1]["pieces"].append(p)
        else:
            ranges.append({"topic": p["entity"][0], "topic_name": p["entity"][1], "start": p["start"],
                           "end": p["end"], "pieces": [p]})

    rows: Dict[str, Dict[str, Any]] = {}
    for r in ranges:
        rows.setdefault(r["topic"], {"topic": r["topic"], "topic_name": r["topic_name"], "ranges": []})["ranges"].append(r)

    out = []
    for row in rows.values():
        def teach(r):
            return sum(p["end"] - p["start"] for p in r["pieces"] if p["type"] in ("concept", "doubt"))
        main = max(row["ranges"], key=lambda r: (teach(r), r["end"] - r["start"]))
        main_len = max(1, main["end"] - main["start"])
        subsegs = []
        for r in row["ranges"]:
            dur = r["end"] - r["start"]
            kinds = {p["type"] for p in r["pieces"]}
            if r is main:
                role = "main"
            elif kinds <= {"practice_questions"}:
                role = "practice"
            elif kinds <= {"revision"}:
                role = "revision"
            elif r["end"] <= main["start"] and dur < 0.35 * main_len:
                role = "preview"
            elif r["start"] >= main["end"] and dur < 0.35 * main_len:
                role = "revision" if r["start"] > 0.85 * video_end else "revisit"
            else:
                role = "continued"
            r["role"] = role
            for p in r["pieces"]:
                label, sid = p["entity"][3], p["entity"][2]
                ptype = p["type"] if p["type"] != "revision" else "concept"
                if subsegs and subsegs[-1]["label"] == label and subsegs[-1]["type"] == ptype != "practice_questions" \
                        and subsegs[-1]["role"] == role and p["start"] - to_sec(subsegs[-1]["end_timestamp"]) <= WINDOW_SEC:
                    subsegs[-1]["end_timestamp"] = hms(p["end"])
                    subsegs[-1]["question_types"] = sorted(set(subsegs[-1]["question_types"]) | set(p["question_types"]))
                    subsegs[-1]["_summaries"].append(p["summary"])
                    subsegs[-1]["needs_check"] = subsegs[-1]["needs_check"] or bool(p.get("needs_check"))
                else:
                    subsegs.append({"label": label, "subtopic_id": sid, "type": ptype, "role": role,
                                    "title": p.get("title") or p["summary"][:120],
                                    "start_timestamp": hms(p["start"]), "end_timestamp": hms(p["end"]),
                                    "question_types": list(p["question_types"]), "_summaries": [p["summary"]],
                                    "new_subtopic": sid is None, "needs_check": bool(p.get("needs_check"))})
        confs = [p.get("score", 0.5) for r in row["ranges"] for p in r["pieces"]]
        out.append({
            "topic_id": None if str(row["topic"]).startswith("new:") else row["topic"],
            "topic_name": row["topic_name"],
            "is_new_topic": str(row["topic"]).startswith("new:"),
            "start": main["start"], "end": main["end"],
            "ranges": [{"start": hms(r["start"]), "end": hms(r["end"]), "role": r["role"]} for r in row["ranges"]],
            "segments": subsegs,
            "confidence": round(float(np.mean(confs)) if confs else 0.5, 3),
        })
    return sorted(out, key=lambda r: r["start"])


SUMMARY_SYSTEM = """Write the index entry for each topic block of a recorded lecture, from the notes given.
"concept_summary": 2-3 sentences on what the block teaches and how (derivations, examples, question practice).
"key_concepts": 4-10 comma-separated standard concept names.
Return ONLY JSON: [{"r":1,"concept_summary":"...","key_concepts":"..."}]"""


def summarize_rows(rows: List[Dict[str, Any]], llm: _LLM) -> None:
    if not rows:
        return
    lines = []
    for k, r in enumerate(rows, 1):
        notes = [s for seg in r["segments"] for s in seg["_summaries"] if s][:14]
        lines.append(f"R{k} {r['topic_name']}: " + " / ".join(notes))
    out = _json_list(llm.ask("summaries", SUMMARY_SYSTEM, "\n".join(lines)))
    got = {}
    for x in out:
        if isinstance(x, dict):
            m = re.search(r"\d+", str(x.get("r") or ""))
            if m:
                got[int(m.group())] = x
    for k, r in enumerate(rows, 1):
        x = got.get(k) or {}
        r["concept_summary"] = str(x.get("concept_summary") or "").strip()
        r["key_concepts_summary"] = str(x.get("key_concepts") or "").strip()
        for seg in r["segments"]:
            seg.pop("_summaries", None)


# ---------------------------------------------------------------------------
# run + stage
# ---------------------------------------------------------------------------

_CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache", "video_auto")


def _describe_cache(video_id: str, model: str) -> Tuple[Dict[str, Any], Callable[[Dict[str, Any]], None]]:
    """Per-video describe results on disk, so an interrupted 12-hour run resumes instead of re-paying."""
    os.makedirs(_CACHE_DIR, exist_ok=True)
    # v3: descriptions are split into teaching parts with evidence quotes (older caches are not reused)
    mode = "" if PARTS_MODE == "fine" else "_lean"
    effort = os.getenv("VIDEO_REASONING_EFFORT", "low").strip().lower()
    mode += f"_{effort}" if effort else ""
    path = os.path.join(_CACHE_DIR, f"{video_id}_{re.sub(r'[^A-Za-z0-9.-]', '_', model)}_w{WINDOW_SEC}_v3{mode}.json")
    try:
        with open(path, "r", encoding="utf-8") as fh:
            cache = json.load(fh)
    except (FileNotFoundError, json.JSONDecodeError):
        cache = {}

    def save(c: Dict[str, Any]) -> None:
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(c, fh, ensure_ascii=False)
        os.replace(tmp, path)
    return cache, save


def run_video(youtube_url: str, chapter_id: str, model: Optional[str] = None,
              progress: Optional[Callable[[str, float], None]] = None,
              chapter_index: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Full pipeline for one video. Returns rows, proposals, pieces and stats (nothing is written)."""
    from backend.services.youtube_service import fetch_youtube_transcript, extract_video_id
    t0 = time.time()
    snippets = fetch_youtube_transcript(youtube_url, ["hi", "en", "en-IN"]).get("snippets") or []
    if not snippets:
        raise RuntimeError("No captions available for this video.")
    windows = build_windows(snippets)
    video_end = windows[-1]["end"]
    llm = _LLM(model)
    idx = chapter_index or load_chapter_index(chapter_id)
    if progress:
        progress("fetched", 0.05)
    cache, save_cache = _describe_cache(extract_video_id(youtube_url), llm.model)
    parts = describe_windows(windows, llm, progress, cache=cache, on_batch=save_cache)
    pieces = build_units(parts)  # the rest of the pipeline works on teaching units
    P = match_pieces(pieces, idx)
    accepted_by_embedding = sum(1 for p in pieces if p.get("method") == "embedding")
    adjudicate(pieces, idx, llm, P)
    proposals = discover(pieces, P, idx, llm)
    if progress:
        progress("boundaries", 0.95)
    boundaries = refine_boundaries(pieces, snippets, idx)
    rows = consolidate(pieces, idx, video_end)
    summarize_rows(rows, llm)
    if progress:
        progress("done", 1.0)
    active = [p for p in pieces if p.get("status") not in ("skip", "out_of_scope")]
    return {
        "youtube_url": youtube_url, "chapter_id": chapter_id, "duration_sec": video_end,
        "rows": rows, "proposals": [{k: v for k, v in p.items() if k != "members"} for p in proposals],
        "pieces": pieces,
        "stats": {
            "windows": len(windows), "parts": len(parts), "pieces": len(pieces),
            "offtopic": sum(1 for p in pieces if p["type"] == "offtopic"),
            "accepted_by_embedding": accepted_by_embedding,
            "matched_by_llm": sum(1 for p in pieces if p.get("method") == "llm"),
            "matched_with_block": sum(1 for p in pieces if p.get("method") == "llm_block"),
            "fallback": sum(1 for p in pieces if p.get("method") == "fallback"),
            "new_pieces": sum(1 for p in pieces if p.get("status") == "proposed"),
            "mapped_to_existing_after_discovery": sum(1 for p in pieces if p.get("method") == "discovered_existing"),
            "out_of_scope": sum(1 for p in pieces if p.get("status") == "out_of_scope"),
            "rows": len(rows), "proposals": len(proposals),
            "rechecked": sum(1 for p in pieces if p.get("rechecked")),
            "boundaries": boundaries,
            "needs_check": sum(1 for p in pieces if p.get("needs_check")),
            "undescribed_minutes": round(sum(p["end"] - p["start"] for p in parts if p.get("undescribed")) / 60, 1),
            "transcript_chars": sum(len(w["text"]) for w in windows),
            "llm_tokens": dict(llm.tokens), "model": llm.model, "seconds": round(time.time() - t0),
        },
        "_active_pieces": len(active),
    }


def stage_result(result: Dict[str, Any], title: Optional[str] = None) -> Dict[str, Any]:
    """Writes a run's rows into the existing review queue (one agent_ingest item per topic row)."""
    from backend.services.video_ingest_service import stage_for_review
    def clean(segs):
        return [{k: v for k, v in s.items() if k not in ("new_subtopic", "_summaries")} for s in segs]

    matches = []
    for r in result["rows"]:
        base = {
            "topic_label": r["topic_name"],
            "confidence": r["confidence"],
            "matched_topic_id": r["topic_id"],
            "key_concepts_summary": r.get("key_concepts_summary", ""),
            "concept_summary": r.get("concept_summary", ""),
            "model_name": result["stats"].get("model"),
            "ranges": r["ranges"],
        }
        if r["is_new_topic"]:
            # new topic: approval creates the topic and its subtopic (topic name when there is no finer split)
            new_subs = [s for s in r["segments"] if s.get("new_subtopic")]
            matches.append({**base, "start_timestamp": hms(r["start"]), "end_timestamp": hms(r["end"]),
                            "segments": clean(r["segments"]), "is_new_topic_candidate": True,
                            "new_topic_suggestion": {"suggested_topic_name": r["topic_name"],
                                                     "suggested_subtopic_name": new_subs[0]["label"] if new_subs else r["topic_name"],
                                                     "rationale": r.get("concept_summary", "")}})
            continue
        known = [s for s in r["segments"] if not s.get("new_subtopic")]
        if known:
            matches.append({**base, "start_timestamp": hms(r["start"]), "end_timestamp": hms(r["end"]),
                            "segments": clean(known)})
        # each new subtopic of an existing topic (incl. a topic that had no subtopic yet) is its own review
        # item; approving it creates the subtopic under the topic with the suggested name
        by_label: Dict[str, List[Dict[str, Any]]] = {}
        for s in r["segments"]:
            if s.get("new_subtopic"):
                by_label.setdefault(s["label"], []).append(s)
        for label, segs in by_label.items():
            matches.append({**base, "topic_label": f"{r['topic_name']} > {label}",
                            "start_timestamp": segs[0]["start_timestamp"], "end_timestamp": segs[-1]["end_timestamp"],
                            "segments": clean(segs),
                            # marked in the payload: the table's proposed_action CHECK constraint only allows the
                            # older values (create_new / merge_existing / new_topic_candidate / null)
                            "new_topic_suggestion": {"kind": "new_subtopic", "suggested_subtopic_name": label,
                                                     "rationale": r.get("concept_summary", "")}})
    return stage_for_review(result["youtube_url"], result["chapter_id"], {"total_video_duration": hms(result["duration_sec"])},
                            matches, title=title)
