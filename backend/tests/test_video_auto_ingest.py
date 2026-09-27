"""Offline tests for the automatic video pipeline's consolidation and staging rules (no network)."""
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


def test_practice_questions_stay_in_their_topic_with_kinds():
    pieces = [_p(0, 180, 0), _p(180, 360, 0, typ="practice_questions", q=["NEET PYQ"]),
              _p(360, 540, 0, typ="practice_questions", q=["JEE Main PYQ"])]
    rows = vai.consolidate(pieces, _idx(), video_end=540)
    segs = rows[0]["segments"]
    assert [s["type"] for s in segs] == ["concept", "practice_questions"]
    assert segs[1]["question_types"] == ["JEE Main PYQ", "NEET PYQ"] and segs[1]["end_timestamp"] == "00:09:00"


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
