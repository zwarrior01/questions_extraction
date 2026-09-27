"""Offline tests for the automatic video pipeline's consolidation and staging rules (no network)."""
import json
from unittest.mock import patch

import numpy as np

from backend.services import video_auto_ingest as vai


def _idx():
    subs = [
        {"id": "sA1", "name": "Newton's second law", "topic_id": "TA", "topic_name": "Laws of motion", "key": "S1"},
        {"id": "sA2", "name": "Impulse", "topic_id": "TA", "topic_name": "Laws of motion", "key": "S2"},
        {"id": "sB1", "name": "Static friction", "topic_id": "TB", "topic_name": "Friction", "key": "S3"},
    ]
    return {"topics": [{"id": "TA", "name": "Laws of motion"}, {"id": "TB", "name": "Friction"}],
            "tname": {"TA": "Laws of motion", "TB": "Friction"}, "subs": subs, "S": np.eye(3, dtype=np.float32),
            "chunks": [], "C": np.zeros((0, 3), np.float32), "chunk_sub": np.zeros(0, int)}


def _p(start, end, sub, typ="concept", method="embedding", score=0.7, q=None, summary="s"):
    return {"start": start, "end": end, "type": typ, "status": "matched", "sub_idx": sub, "method": method,
            "score": score, "question_types": q or [], "summary": summary, "keywords": []}


def test_scattered_topic_gets_preview_and_main_ranges_not_one_span():
    H = 3600
    pieces = [_p(120, 240, 0)]                                              # 0:02-0:04 intro of Laws of motion
    pieces += [_p(300 + k * 180, 480 + k * 180, 2) for k in range(40)]      # long friction block
    pieces += [_p(2 * H + 34 * 60 + k * 180, 2 * H + 37 * 60 + k * 180, 0) for k in range(23)]  # 2:34-3:43 main
    rows = vai.consolidate(pieces, _idx(), video_end=4 * H)
    lom = next(r for r in rows if r["topic_name"] == "Laws of motion")
    roles = [g["role"] for g in lom["ranges"]]
    assert roles == ["preview", "main"]
    assert vai.to_sec(lom["ranges"][0]["end"]) <= 240                        # the preview did not swallow friction
    assert lom["start"] == 2 * H + 34 * 60                                   # the row's link is the main range


def test_short_unsure_flip_is_smoothed_but_a_confident_one_is_kept():
    pieces = [_p(0, 180, 0), _p(180, 360, 2, method="llm", score=0.3), _p(360, 540, 0)]
    rows = vai.consolidate(pieces, _idx(), video_end=540)
    assert [r["topic_name"] for r in rows] == ["Laws of motion"]
    pieces = [_p(0, 180, 0), _p(180, 360, 2, method="embedding", score=0.8), _p(360, 540, 0)]
    rows = vai.consolidate(pieces, _idx(), video_end=540)
    assert {r["topic_name"] for r in rows} == {"Laws of motion", "Friction"}


def test_each_solved_question_keeps_its_own_timestamped_subsegment():
    pieces = [_p(0, 180, 0), _p(180, 360, 0, typ="practice_questions", q=["NEET PYQ"], summary="Q1: block on incline"),
              _p(360, 540, 0, typ="practice_questions", q=["JEE Main PYQ"], summary="Q2: two blocks with pulley")]
    rows = vai.consolidate(pieces, _idx(), video_end=540)
    segs = rows[0]["segments"]
    assert [s["type"] for s in segs] == ["concept", "practice_questions", "practice_questions"]
    assert [(s["start_timestamp"], s["end_timestamp"]) for s in segs[1:]] == [("00:03:00", "00:06:00"), ("00:06:00", "00:09:00")]
    assert segs[1]["question_types"] == ["NEET PYQ"] and segs[2]["title"] == "Q2: two blocks with pulley"


def test_parts_split_windows_and_continuations_join_into_units():
    text = "[00:00:00] अगला सवाल एक ब्लॉक इनक्लाइन पर है [00:01:30] v = u + at से निकालो"
    windows = [{"i": 0, "start": 0, "end": 180, "text": text}, {"i": 1, "start": 180, "end": 360, "text": text}]
    reply = json.dumps([
        {"w": 1, "parts": [
            {"at": None, "cont": False, "kind": "concept", "sum": "incline forces", "kw": ["inclined plane"], "q": [], "ev": ["एक ब्लॉक इनक्लाइन पर है"]},
            {"at": "[00:01:30]", "cont": False, "kind": "question", "sum": "Q: block speed after 2 s", "kw": ["equations of motion"],
             "q": ["numericals"], "ev": ["v = u + at से निकालो"]}]},
        {"w": 2, "parts": [
            {"at": None, "cont": True, "kind": "question", "sum": "Q continued: final speed", "kw": ["equations of motion"],
             "q": ["numericals"], "ev": ["v = u + at से निकालो"]}]}], ensure_ascii=False)

    class FakeLLM:
        tokens = {}

        def ask(self, *a, **k):
            return reply

    parts = vai.describe_windows(windows, FakeLLM())
    assert [(p["start"], p["end"], p["kind"]) for p in parts] == [(0, 90, "concept"), (90, 180, "question"), (180, 360, "question")]
    with patch("backend.services.embedding_service.embed_texts", side_effect=lambda t: [[1.0, 0.0] if "incline" in x else [0.0, 1.0] for x in t]):
        units = vai.build_units(parts)
    assert [(u["start"], u["end"], u["type"]) for u in units] == [(0, 90, "concept"), (90, 360, "practice_questions")]
    assert units[1]["title"] == "Q: block speed after 2 s" and len(units[1]["parts"]) == 2


def test_similar_consecutive_units_share_one_llm_decision():
    idx = _idx()
    units = [{"start": k * 120, "end": (k + 1) * 120, "type": "practice_questions", "status": "unsure", "summary": f"Q{k}",
              "keywords": [], "evidence": [], "candidates": [(2, 0.5), (0, 0.4)]} for k in range(3)]
    units.append({"start": 360, "end": 480, "type": "concept", "status": "unsure", "summary": "impulse", "keywords": [],
                  "evidence": [], "candidates": [(1, 0.5), (0, 0.45)]})
    P = np.array([[1, 0, 0], [0.98, 0.1, 0], [0.97, 0.12, 0], [0, 1, 0]], dtype=np.float32)
    seen = []

    class FakeLLM:
        tokens = {}

        def ask(self, stage, system, user):
            seen.append(user)
            return '[{"p":1,"s":"S3"},{"p":2,"s":"S2"}]'

    vai.adjudicate(units, idx, FakeLLM(), P)
    assert seen[0].count("\nP") + seen[0].startswith("P") == 2          # 4 units, 2 decisions
    assert [u["sub_idx"] for u in units] == [2, 2, 2, 1]
    assert [u["method"] for u in units] == ["llm", "llm_block", "llm_block", "llm"]


def test_windows_the_model_skipped_are_retried_then_flagged_not_dropped():
    windows = [{"i": k, "start": k * 180, "end": (k + 1) * 180, "text": f"[00:0{k}:00] v = u + at {k}"} for k in range(3)]
    part = '{"at":null,"cont":false,"kind":"concept","sum":"equations of motion","kw":["equations of motion"],"q":[],"ev":["v = u + at"]}'
    calls = []

    class FakeLLM:
        tokens = {}

        def ask(self, stage, system, user):
            calls.append(stage)
            if stage == "describe":
                return f'[{{"w":1,"parts":[{part}]}}]'          # windows 2 and 3 missing from the answer
            if len(calls) == 2:
                return f'[{{"w":1,"parts":[{part}]}}]'          # retry recovers window 2 only
            return "not json"

    pieces = vai.describe_windows(windows, FakeLLM())
    assert calls[0] == "describe" and calls.count("describe_retry") == 2   # one small batch per retry round
    assert [p["type"] for p in pieces] == ["concept", "concept", "offtopic"]
    assert pieces[2]["undescribed"] and pieces[2]["needs_check"]


def test_a_continuation_with_unrelated_content_is_not_joined():
    parts = [{"start": 0, "end": 180, "summary": "friction", "keywords": [], "type": "concept", "kind": "concept",
              "question_types": [], "evidence": [], "grounded": True, "needs_check": False, "cont": False, "rechecked": False},
             {"start": 180, "end": 360, "summary": "relative velocity", "keywords": [], "type": "concept", "kind": "concept",
              "question_types": [], "evidence": [], "grounded": True, "needs_check": False, "cont": True, "rechecked": False}]
    with patch("backend.services.embedding_service.embed_texts", side_effect=lambda t: [[1.0, 0.0], [0.0, 1.0]]):
        units = vai.build_units(parts)
    assert len(units) == 2


def test_in_window_switch_splits_the_window():
    windows = [{"i": 0, "start": 0, "end": 180, "text": "..."}]
    reply = ('[{"w":1,"sum":"second law","kw":["Newton\'s second law"],"type":"concept","q":[],"switch_at":"[00:01:40]",'
             '"after":{"sum":"friction intro","kw":["static friction"],"type":"concept","q":[]}}]')

    class FakeLLM:
        tokens = {}

        def ask(self, *a, **k):
            return reply

    pieces = vai.describe_windows(windows, FakeLLM())
    assert [(p["start"], p["end"]) for p in pieces] == [(0, 100), (100, 180)]
    assert pieces[1]["keywords"] == ["static friction"]


def test_grounding_rechecks_unbacked_windows_and_flags_the_rest():
    text = "[00:00:00] तो F = ma लगाओ ब्लॉक पर। एक्सेलरेशन क्या आएगा? दो मीटर पर सेकंड स्क्वायर।"
    windows = [{"i": 0, "start": 0, "end": 180, "text": text}, {"i": 1, "start": 180, "end": 360, "text": text}]
    first = ('[{"w":1,"sum":"Newton second law on a block","kw":["Newton\'s second law"],"type":"concept","q":[],'
             '"ev":["F = ma लगाओ ब्लॉक पर"]},'
             '{"w":2,"sum":"Coulomb law between charges","kw":["Coulomb\'s law"],"type":"concept","q":[],'
             '"ev":["दो आवेशों के बीच बल"]}]')
    recheck = '[{"w":1,"sum":"still invented","kw":["x"],"type":"concept","q":[],"ev":["not in the text at all"]}]'
    calls = []

    class FakeLLM:
        tokens = {}

        def ask(self, stage, system, user):
            calls.append(stage)
            return first if stage == "describe" else recheck

    pieces = vai.describe_windows(windows, FakeLLM())
    assert calls == ["describe", "recheck"]            # only the unbacked window was re-read
    assert pieces[0]["grounded"] and not pieces[0]["needs_check"]
    assert pieces[1]["needs_check"] and pieces[1]["rechecked"]
    assert [e["found"] for e in pieces[0]["evidence"]] == [True]


def test_ground_quotes_is_punctuation_and_spacing_insensitive():
    text = "[00:01:10] वेलोसिटी  कैसी है?  नेगेटिव।  v = u + at"
    res = vai.ground_quotes(["वेलोसिटी कैसी है नेगेटिव", "v=u+at", "acceleration is constant"], text)
    assert [r["found"] for r in res] == [True, True, False]


def test_staging_splits_new_subtopics_into_their_own_review_items():
    rows = [{"topic_id": "TA", "topic_name": "Laws of motion", "is_new_topic": False, "start": 0, "end": 540,
             "confidence": 0.7, "ranges": [{"start": "00:00:00", "end": "00:09:00", "role": "main"}],
             "concept_summary": "c", "key_concepts_summary": "k",
             "segments": [{"label": "Newton's second law", "subtopic_id": "sA1", "type": "concept", "role": "main",
                           "start_timestamp": "00:00:00", "end_timestamp": "00:06:00", "question_types": []},
                          {"label": "Pseudo force", "subtopic_id": None, "type": "concept", "role": "main",
                           "start_timestamp": "00:06:00", "end_timestamp": "00:09:00", "question_types": [],
                           "new_subtopic": True}]}]
    result = {"rows": rows, "youtube_url": "x", "chapter_id": "ch", "duration_sec": 540, "stats": {"model": "m"}}
    with patch("backend.services.video_ingest_service.stage_for_review", side_effect=lambda *a, **k: a[3]):
        matches = vai.stage_result(result)
    assert len(matches) == 2
    assert matches[0]["segments"][0]["subtopic_id"] == "sA1" and len(matches[0]["segments"]) == 1
    assert matches[1]["proposed_action"] == "new_subtopic_candidate"
    assert matches[1]["new_topic_suggestion"]["suggested_subtopic_name"] == "Pseudo force"
    assert matches[1]["matched_topic_id"] == "TA"


def test_review_approval_blocks_duplicate_names():
    import pytest
    from backend.services import review_queue_service as rq

    class Q:
        def __init__(self, data):
            self.data = data

        def select(self, *a, **k):
            return self

        def eq(self, *a, **k):
            return self

        def in_(self, *a, **k):
            return self

        def execute(self):
            return type("R", (), {"data": self.data})()

    class Client:
        def table(self, name):
            return Q([{"id": "T1", "name": "2.3 Acceleration"}] if name == "topics"
                     else [{"id": "S1", "name": "Instantaneous Speed", "topic_id": "T1"}])

    with pytest.raises(ValueError, match="already exists"):
        rq._guard_duplicate_name(Client(), "ch", "instantaneous speed", "subtopic")
    vec = {"Instantaneous speed of a body": [1, 0.1], "2.3 Acceleration": [0, 1], "Instantaneous Speed": [1, 0.12],
           "Pseudo force": [0.2, -1]}
    with patch("backend.services.embedding_service.embed_texts", side_effect=lambda t: [vec[x] for x in t]):
        with pytest.raises(ValueError, match="means the same"):
            rq._guard_duplicate_name(Client(), "ch", "Instantaneous speed of a body", "subtopic")
        rq._guard_duplicate_name(Client(), "ch", "Pseudo force", "subtopic")  # genuinely new: allowed


def test_topic_without_subtopics_is_matchable_under_its_own_name():
    with patch("backend.services.supabase_service.get_supabase_client") as sb, \
            patch("backend.services.embedding_service.embed_texts", side_effect=lambda t: np.eye(len(t), 4)):
        q = sb.return_value.table.return_value.select.return_value
        q.eq.return_value.execute.side_effect = [
            type("R", (), {"data": [{"id": "T1", "name": "Dynamics"}]})(),       # topics
            type("R", (), {"data": []})(),                                      # textbook chunks
        ]
        q.in_.return_value.execute.return_value = type("R", (), {"data": []})()  # no subtopics
        idx = vai.load_chapter_index("ch")
    assert idx["subs"][0]["name"] == "Dynamics" and idx["subs"][0]["id"] is None and idx["subs"][0]["virtual"]
