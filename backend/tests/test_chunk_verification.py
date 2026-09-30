from unittest.mock import patch

from backend.services import chunk_verification as cv

GOOD = "Motion is change in position of an object with time. We shall treat the objects in motion as point objects."
SPLIT = "w h o r e c o g n i s e d the fact that all bodies fall"


def test_readability_catches_extraction_damage():
    assert cv.readability_problems(GOOD) == []
    assert "symbol codes instead of letters" in cv.readability_problems(chr(0xF043) * 120)
    assert "words broken into single letters" in cv.readability_problems("constant ( 1 5 6 4 ) w h o r e c o g n i s e d")
    assert cv.readability_problems("the force F = G m M / r and v = u + a t") == []   # short variable runs are fine
    # maths from Work, Energy and Power that the first version wrongly flagged
    assert cv.readability_problems("( i ) A . A = A x A x + A y A y + A z A z Or, A 2 = A 2") == []
    assert cv.readability_problems("The time rate of change is d K d t = m v d t d t = F v") == []
    assert cv.readability_problems("we have K f x f d K = F d x K i x i and V f x i V i") == []   # subscripts i, f
    assert cv.readability_problems("In component form, we have : a a x i a y j a z k dv x") == []   # a = ax i + ay j + az k
    assert any(p.startswith("words run together") for p in cv.readability_problems(
        "theaccelerationduetogravityoftheearth and themechanicalenergyofanorbitingsatellite"))


def test_repair_similarity_allows_spacing_not_rewording():
    broken = "constant (1564-1642) w h o r e c o g n i s e d the fact"
    assert cv.repair_similarity(broken, "constant (1564-1642) who recognised the fact") == 1.0
    assert cv.repair_similarity(GOOD, "Motion means an object changes its place as time passes.") < cv.REPAIR_MIN_SIMILARITY


def test_reordered_lines_count_as_a_repair_but_new_words_do_not():
    mixed = "The change in the total energy is Example 7.8 A 400 kg satellite is in a circular orbit of radius"
    fixed = "Example 7.8 A 400 kg satellite is in a circular orbit of radius The change in the total energy is"
    assert cv.same_words_reordered(mixed, fixed)
    assert not cv.same_words_reordered(mixed, fixed + " which doubles the orbital speed of the satellite")
    # The Living World: a figure label printed letter by letter was mixed into the text; moving it out as a caption
    body = ("Higher the category, greater is the difficulty of determining the relationship to other taxa at the same "
            "level. Hence, the problem of classification becomes more complex. Taxonomic categories showing "
            "hierarchial arrangement in ascending order")
    assert cv.same_words_reordered(body, "Higher the category, greater is the difficulty of determining the relationship "
                                   "to other taxa at the same level. Hence, the problem of classification becomes more "
                                   "complex. Figure 1.1 Taxonomic categories showing hierarchial arrangement in ascending order")


def test_reorder_may_drop_the_running_header_and_join_split_letters():
    orig = ("Higher the category, greater is s h o w i n g the difficulty of determining the relationship to other taxa "
            "at the Reprint 2026-27 THE LIVING WORLD same level of the hierarchy. Taxonomic categories hierarchial")
    fixed = ("Higher the category, greater is the difficulty of determining the relationship to other taxa at the same "
             "level of the hierarchy. Figure 1.1 Taxonomic categories showing hierarchial")
    assert cv.same_words_reordered(orig, fixed)


def test_formulas_must_use_the_chunks_symbols_and_numbers():
    text = "the total mechanical energy is 1 2 G M m E m v 2 r and the escape speed is 11.2 km s-1"
    assert cv.formula_supported(r"E = \frac{1}{2} m v^2 - \frac{G M m}{r}", text)
    assert cv.formula_supported(r"v_e = 11.2\ \mathrm{km\,s^{-1}}", text)
    assert not cv.formula_supported(r"T^2 = \frac{4\pi^2 a^3}{G M}", text)      # a, T are not in the chunk
    assert not cv.formula_supported(r"g = 9.8", text)                           # 9.8 is not in the chunk


def _outline():
    text = "2.1 INTRODUCTION\n" + GOOD * 5 + "\n2.2 VELOCITY\n" + GOOD * 5 + "\nSUMMARY\n" + GOOD
    end = text.index("SUMMARY")
    return {"_text": text, "body_end": end,
            "sections": [{"number": "2.1", "title": "Introduction", "status": "ok", "start": 0, "end": 300},
                         {"number": "2.2", "title": "Velocity", "status": "ok", "start": 300, "end": end}]}


def _chunks():
    return [{"chunk_index": 0, "chunk_text": GOOD, "section_title": "2.1 Introduction", "section_number": "2.1"},
            {"chunk_index": 1, "chunk_text": SPLIT, "section_title": "2.2 Velocity", "section_number": "2.2"},
            {"chunk_index": 2, "chunk_text": GOOD, "section_title": "2.2 Velocity", "section_number": "2.2"},
            {"chunk_index": 3, "chunk_text": GOOD, "section_title": "Summary / Exercises", "section_number": None}]


SUBS = {"2.2": [{"id": "s-vel", "name": "Instantaneous velocity"}]}


def _run(answers, tmp_path):
    with patch.object(cv, "ask_models", side_effect=lambda prompts, label: (
            {k: {**v, "_model": "muse"} for k, v in answers.items() if k in prompts}, {"usd": 0.002, "errors": []})):
        return cv.verify_chapter_chunks("Test chapter", _outline(), _chunks(), SUBS, cache_dir=str(tmp_path))


def _ok(cid, **kw):
    return {"id": cid, "action": "ok", "subtopic": "", "formulas": [], "key_terms": [], "summary": "", "figures": [], **kw}


def test_one_call_per_section_repairs_enriches_and_links_subtopics(tmp_path):
    answers = {"2.1": {"chunks": [_ok("c0", key_terms=["point objects", "invented term"], summary="What motion is")]},
               "2.2": {"chunks": [_ok("c0", action="repair", text="who recognised the fact that all bodies fall",
                                      subtopic="Instantaneous velocity"),
                                  _ok("c1", subtopic="Uniform motion")],
                       "missing_subtopics": [{"name": "Uniform motion", "starts_with": "Motion is change in position of an object with time"}]},
               "end": {"chunks": [_ok("c0")]}}
    out, rep = _run(answers, tmp_path)
    assert rep["status"] == "ok" and rep["counts"]["repaired"] == 1
    assert [c["chunk_index"] for c in out] == [0, 1, 2, 3]                     # book order kept
    assert out[0]["key_terms"] == ["point objects"]                           # a term not in the text is dropped
    assert out[1]["chunk_text"].startswith("who recognised") and out[1]["subtopic_id"] == "s-vel"
    assert out[2]["subtopic_name"] == "Uniform motion" and not out[2].get("subtopic_id")   # proposal, not inserted
    assert rep["sections"]["2.2"]["missing_subtopics"][0]["anchor_found"]
    assert rep["flagged"][0]["original"] == SPLIT                             # the original is kept for audit


def test_rewording_is_rejected_and_blocks_embedding(tmp_path):
    answers = {"2.1": {"chunks": [_ok("c0")]},
               "2.2": {"chunks": [_ok("c0", action="repair", text="someone noticed this"), _ok("c1")]},
               "end": {"chunks": [_ok("c0")]}}
    out, rep = _run(answers, tmp_path)
    assert rep["status"] == "needs-review" and rep["counts"]["needs_review"] == 1
    assert out[1]["chunk_text"] == SPLIT


def test_unneeded_rewrite_of_a_clean_chunk_keeps_the_original_without_blocking(tmp_path):
    # Muse "repaired" a chunk the code found nothing wrong with, and added words: keep the original, no review
    answers = {"2.1": {"chunks": [_ok("c0", action="repair", text=GOOD + " Their masses, shapes and sizes matter.")]},
               "2.2": {"chunks": [_ok("c0", action="repair", text="who recognised the fact that all bodies fall"), _ok("c1")]},
               "end": {"chunks": [_ok("c0")]},
               }
    out, rep = _run(answers, tmp_path)
    assert rep["status"] == "ok" and out[0]["chunk_text"] == GOOD
    assert rep["flagged"][0]["decision"].startswith("kept original")


def test_worked_examples_are_not_proposed_as_subtopics(tmp_path):
    answers = {"2.1": {"chunks": [_ok("c0")], "missing_subtopics": [{"name": "Worked Example with a retarding force",
                                                                   "starts_with": "Motion is change in position of an object"}]},
               "2.2": {"chunks": [_ok("c0", action="repair", text="who recognised the fact that all bodies fall"), _ok("c1")]},
               "end": {"chunks": [_ok("c0")]}}
    _, rep = _run(answers, tmp_path)
    assert rep["sections"]["2.1"]["missing_subtopics"] == []


def test_damage_the_model_calls_ok_goes_to_review_and_furniture_is_dropped(tmp_path):
    answers = {"2.1": {"chunks": [_ok("c0", action="drop")]},
               "2.2": {"chunks": [_ok("c0"), _ok("c1")]},
               "end": {"chunks": [_ok("c0")]}}
    out, rep = _run(answers, tmp_path)
    assert rep["status"] == "needs-review" and rep["counts"]["dropped"] == 1 and len(out) == 3


def test_claimed_missing_heading_blocks_only_when_it_is_in_the_text(tmp_path):
    answers = {"2.1": {"chunks": [_ok("c0")], "missing_headings": ["2.7 SOMETHING INVENTED"]},
               "2.2": {"chunks": [_ok("c0", action="repair", text="who recognised the fact that all bodies fall"), _ok("c1")]},
               "end": {"chunks": [_ok("c0")]}}
    _, rep = _run(answers, tmp_path)
    assert rep["status"] == "ok" and rep["sections"]["2.1"]["confirmed_missing_headings"] == []


def test_answers_are_cached_so_a_rerun_does_not_pay_twice(tmp_path):
    answers = {"2.1": {"chunks": [_ok("c0")]},
               "2.2": {"chunks": [_ok("c0", action="repair", text="who recognised the fact that all bodies fall"), _ok("c1")]},
               "end": {"chunks": [_ok("c0")]}}
    _run(answers, tmp_path)
    with patch.object(cv, "ask_models", side_effect=AssertionError("should not be called")):
        _, rep = cv.verify_chapter_chunks("Test chapter", _outline(), _chunks(), SUBS, cache_dir=str(tmp_path))
    assert rep["status"] == "ok" and rep["cost"]["sections"]["cached"] == 3


def test_embedding_text_adds_clean_formulas_and_terms():
    t = cv.embedding_text({"chunk_text": "escape speed", "formulas": [{"latex": "v_e=\\sqrt{2gR}", "meaning": "escape speed"}],
                           "key_terms": ["escape speed"]})
    assert t.startswith("escape speed\nFormulas: v_e=\\sqrt{2gR}") and t.endswith("Key terms: escape speed")
