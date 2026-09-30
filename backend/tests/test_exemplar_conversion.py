import json
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from backend.services import exemplar_conversion as conv

S1 = "11111111-1111-4111-8111-111111111111"
CATALOG = [{"key": "S1", "id": S1, "name": "Projectile Motion", "topic_name": "Motion", "topic_id": "t", "focus_concepts": []}]


def test_multi_correct_becomes_single_correct_statement_mcq():
    q = {"question_type": "mcq_multi", "question_text": "Which of the following are vectors?",
         "question_data": {"options": ["velocity", "speed", "force", "mass"], "correct_answers": ["velocity", "force"]},
         "official_answer": "(a), (c)"}
    out = conv.convert_multi_correct(q)
    assert out["question_type"] == "mcq"
    opts = out["question_data"]["options"]
    assert len(opts) == 4 and len(set(opts)) == 4
    assert out["question_data"]["correct_answer"] == "(i) and (iii) only" in opts
    assert "(iv) mass" in out["question_text"]
    assert out["answer_key"] == "ABCD"[opts.index("(i) and (iii) only")]


def _parent():
    return {"question_number": "3.25", "question_type": "theory", "question_text": "A ball is thrown at 30 degrees with 20 m/s. Find (a) range (b) max height.",
            "official_answer": "(a) 35.3 m (b) 5.1 m", "official_solution": "R = u^2 sin2θ/g ...", "exemplar_section": "Short Answer",
            "chapter_id": "c", "source_kind": "ncert_exemplar", "import_notes": [], "figure_url": None}


def _meta(payload):
    client = MagicMock()
    client.chat.completions.create.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload)))], usage=None)
    return client


def test_numerical_split_into_mcqs_and_bad_items_dropped():
    llm = [{"id": "X1", "category": "numerical", "items": [
        {"question_type": "mcq", "question_text": "A ball is thrown at 30° with 20 m/s. Its range is",
         "question_data": {"options": ["$35.3$ m", "$40.8$ m", "$20.4$ m", "$17.7$ m"], "correct_answer": "A"},
         "explanation": {"summary": "R = u²sin2θ/g", "steps": [{"title": "Apply", "text": "..."}]}, "s": "S1", "difficulty": 3},
        {"question_type": "mcq", "question_text": "Max height of the same ball is",
         "question_data": {"options": ["$5.1$ m", "$10.2$ m", "$2.5$ m", "$20.4$ m"], "correct_answer": "$5.1$ m"}, "s": "S1"},
        {"question_type": "theory", "question_text": "Derive the range formula step by step",
         "question_data": {"correct_answer": ""}},                     # empty answer -> dropped
        {"question_type": "essay", "question_text": "nope nope nope", "question_data": {}},  # unsupported type -> dropped
    ]}]
    with patch("backend.services.llm_generation_service.get_meta_client", return_value=_meta(llm)), \
         patch("backend.services.token_logger.log_token_usage"):
        res = conv.convert_subjective_questions([_parent()], CATALOG, "Motion In A Plane")
    items = res[0]
    # "Max height of the same ball" refers to another part; the mocked repair pass returns
    # nothing usable, so that item is dropped rather than staged dependent.
    assert [i["question_type"] for i in items] == ["mcq"]
    assert items[0]["question_data"]["correct_answer"] == "$35.3$ m" and items[0]["answer_key"] == "A"
    assert items[0]["question_number"] == "3.25-1" and items[0]["derived_from"] == "3.25"
    assert items[0]["subtopic_id"] == S1 and items[0]["needs_verification"] is False and items[0]["answer_source"] == "official"
    assert items[0]["section_label"] == "Section B"


def test_long_answer_split_supports_tof_mtf_theory():
    item_mtf = {"question_type": "mtf", "question_text": "Match the quantities with their expressions:",
                "question_data": {"left_column": [{"id": "1", "text": "Range"}, {"id": "2", "text": "Height"}],
                                  "right_column": [{"id": "A", "text": "$u^2\\sin 2\\theta/g$"}, {"id": "B", "text": "$u^2\\sin^2\\theta/2g$"}],
                                  "correct_pairs": [{"left_id": "1", "right_id": "A"}, {"left_id": "2", "right_id": "B"}],
                                  "options": ["1-A, 2-B", "1-B, 2-A"], "correct_answer": "1-A, 2-B"}}
    llm = [{"id": "X1", "category": "long_answer", "items": [
        {"question_type": "theory", "question_text": "Why is the path of a projectile parabolic?",
         "question_data": {"correct_answer": "Horizontal velocity is constant while vertical motion is uniformly accelerated."}},
        {"question_type": "tof", "question_text": "At maximum height the velocity of a projectile is zero.", "question_data": {"correct_answer": "false"}},
        item_mtf]}]
    with patch("backend.services.llm_generation_service.get_meta_client", return_value=_meta(llm)), \
         patch("backend.services.token_logger.log_token_usage"):
        items = conv.convert_subjective_questions([_parent()], [], "Motion")[0]
    assert [i["question_type"] for i in items] == ["theory", "tof", "mtf"]
    assert items[1]["question_data"]["correct_answer"] == "False"
    assert items[2]["section_label"] == "Section C"


def test_questions_without_official_answer_are_not_sent():
    p = _parent()
    p["official_answer"] = p["official_solution"] = ""
    with patch("backend.services.llm_generation_service.get_meta_client") as client:
        assert conv.convert_subjective_questions([p], [], "Motion") == {}
        client.assert_not_called()


def test_converted_items_reuse_parent_figure():
    parent = _parent()
    parent.update(has_figure=True, figure_url="https://x/fig.jpg", media_url="https://x/fig.jpg",
                  figure_description="trajectory diagram", figure_box=[1, 2, 3, 4])
    item = {"question_type": "tof", "question_text": "In the figure shown, the path is parabolic.",
            "question_data": {"correct_answer": "True"}}
    out = conv.normalize_converted_item(item, parent, 1, [])
    assert out["figure_url"] == out["media_url"] == "https://x/fig.jpg" and out["has_figure"] is True


def test_dependent_and_derivation_items_are_repaired_to_be_self_contained():
    first = [{"id": "X1", "category": "derivation", "items": [
        {"question_type": "theory", "question_text": "Derive the expression for the range of a projectile.",
         "question_data": {"correct_answer": "R = u^2 sin 2θ / g"}},
        {"question_type": "mcq", "question_text": "For the same ball, the time of flight is",
         "question_data": {"options": ["$2.04$ s", "$1.02$ s", "$4.08$ s", "$3.5$ s"], "correct_answer": "$2.04$ s"}},
    ]}]
    repaired = [
        {"id": "R1", "item": {"question_type": "theory",
                              "question_text": "Why is the horizontal velocity of a projectile constant when air resistance is neglected?",
                              "question_data": {"correct_answer": "No horizontal force acts, so horizontal acceleration is zero."}}},
        {"id": "R2", "item": {"question_type": "mcq",
                              "question_text": "A ball is thrown at 30° above the horizontal with 20 m/s. Its time of flight is",
                              "question_data": {"options": ["$2.04$ s", "$1.02$ s", "$4.08$ s", "$3.5$ s"], "correct_answer": "$2.04$ s"}}},
    ]
    client = MagicMock()
    client.chat.completions.create.side_effect = [
        SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(p)))], usage=None)
        for p in (first, repaired)
    ]
    with patch("backend.services.llm_generation_service.get_meta_client", return_value=client), \
         patch("backend.services.token_logger.log_token_usage"):
        items = conv.convert_subjective_questions([_parent()], [], "Motion")[0]
    assert [i["question_type"] for i in items] == ["theory", "mcq"]
    assert "Derive" not in items[0]["question_text"] and "same ball" not in items[1]["question_text"]
    assert [i["question_number"] for i in items] == ["3.25-1", "3.25-2"]
    assert "_problems" not in items[0] and "_raw_item" not in items[0]


def test_item_problem_detection():
    assert conv.item_problems("mcq", "For the same ball find its speed")
    assert conv.item_problems("mcq", "Using the result of part (a), find h")
    assert conv.item_problems("theory", "Prove that the path is parabolic")
    assert not conv.item_problems("mcq", "In the figure shown, the ball is thrown at 20 m/s. Find its range.")
    assert not conv.item_problems("mcq", "Obtain the range numerically: a ball thrown at 20 m/s at 30°")
