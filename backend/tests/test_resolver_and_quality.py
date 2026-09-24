from backend.services.taxonomy_resolver import (
    build_subtopic_catalog,
    catalog_from_available_subtopics,
    resolve_subtopic_id,
    lexical_classify,
    classify_questions,
    format_catalog_for_prompt,
)
from backend.services.question_quality import repair_question, lint_question, prepare_for_verification

S1 = "11111111-1111-4111-8111-111111111111"
S2 = "22222222-2222-4222-8222-222222222222"
S3 = "33333333-3333-4333-8333-333333333333"

TAXONOMY = [
    {"id": "t1", "name": "Vectors", "subtopics": [
        {"id": S1, "name": "Addition of Vectors - Graphical Method"},
        {"id": S2, "name": "Resolution of Vectors"},
    ]},
    {"id": "t2", "name": "Projectile Motion", "subtopics": [
        {"id": S3, "name": "Range and Time of Flight of a Projectile"},
    ]},
]


def test_catalog_keys_and_prompt():
    cat = build_subtopic_catalog(TAXONOMY)
    assert [c["key"] for c in cat] == ["S1", "S2", "S3"]
    assert cat[2]["topic_name"] == "Projectile Motion"
    block = format_catalog_for_prompt(cat)
    assert "# Vectors" in block and "S3: Range and Time of Flight of a Projectile" in block


def test_resolve_variants():
    cat = build_subtopic_catalog(TAXONOMY)
    assert resolve_subtopic_id("S2", cat) == S2
    assert resolve_subtopic_id("[s3]", cat) == S3
    assert resolve_subtopic_id(S1.upper(), cat) == S1
    assert resolve_subtopic_id("33333333-3333", cat) == S3  # truncated UUID
    assert resolve_subtopic_id("Projectile Motion - Range and Time of Flight of a Projectile", cat) == S3
    assert resolve_subtopic_id("Resolution of vector", cat) == S2  # fuzzy
    assert resolve_subtopic_id("S9", cat) is None
    assert resolve_subtopic_id("custom_thermodynamics", cat) is None
    assert resolve_subtopic_id("", cat) is None


def test_legacy_available_subtopics_adapter():
    cat = catalog_from_available_subtopics([{"id": S1, "name": "Vectors - Addition of Vectors - Graphical Method"}])
    assert cat[0]["topic_name"] == "Vectors"
    assert resolve_subtopic_id("S1", cat) == S1


def test_lexical_classification():
    cat = build_subtopic_catalog(TAXONOMY)
    text = "A ball is projected at 30 degrees. Find the range and time of flight of the projectile."
    assert lexical_classify(text, cat) == S3
    assert lexical_classify("zzz qqq", cat) is None
    res = classify_questions([{"question_text": text}], cat, use_llm=False)
    assert res[0]["subtopic_id"] == S3 and res[0]["method"] == "lexical"


def test_repair_letter_answer_and_lint_ok():
    q = {
        "question_type": "mcq",
        "question_text": "The resultant of two perpendicular vectors of magnitude 3 and 4 is",
        "question_data": {"options": ["5 ", "7", "1", "12"], "correct_answer": "A"},
        "explanation": {"summary": "Use Pythagoras.", "steps": []},
    }
    fixed, changes = repair_question(q)
    assert fixed["question_data"]["correct_answer"] == "5"
    assert fixed["answer_key"] == "A"
    assert changes
    assert lint_question(fixed) == []


def test_lint_catches_structural_defects():
    q = {
        "question_type": "mcq",
        "question_text": "Pick one of these options please",
        "question_data": {"options": ["$x", "b", "b"], "correct_answer": "z"},
        "explanation": {},
    }
    _, _, issues = prepare_for_verification(q)
    joined = " ".join(issues)
    for tag in ("[STRUCTURE]", "[POOR_DISTRACTOR]", "[ANSWER_MISMATCH]", "[EXPLANATION]"):
        assert tag in joined
    assert "LATEX" not in joined  # formatting is normalised by the app, never blocking


def test_tof_and_multi_correct():
    tof, _ = repair_question({"question_type": "tof", "question_text": "Speed is a scalar quantity.",
                              "question_data": {"correct_answer": "true"}, "explanation": "x"})
    assert tof["question_data"]["correct_answer"] == "True"
    multi, _ = repair_question({"question_type": "mcq_multi", "question_text": "Which are vectors quantities?",
                                "question_data": {"options": ["velocity", "speed", "force", "mass"],
                                                  "correct_answers": ["a", "c"]},
                                "explanation": "x"})
    assert multi["question_data"]["correct_answers"] == ["velocity", "force"]
    assert lint_question(multi) == []
