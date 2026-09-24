from backend.services.coverage_service import compute_gaps, blueprint_from_gaps

CAT = [{"key": "S1", "id": "s1", "name": "Vectors", "topic_name": "T", "focus_concepts": ["resolution"]},
       {"key": "S2", "id": "s2", "name": "Projectiles", "topic_name": "T", "focus_concepts": []}]


def test_gaps_subtract_existing_exemplar_questions():
    existing = {"s1": {"mcq": 6, "theory": 1}, "s2": {"mcq": 2}}
    gaps = compute_gaps(CAT, existing, {"mcq": 5, "theory": 1, "tof": 1, "mtf": 1})
    got = {(g["subtopic_id"], g["question_type"]): g["count"] for g in gaps}
    assert got == {("s1", "tof"): 1, ("s1", "mtf"): 1, ("s2", "mcq"): 3, ("s2", "theory"): 1,
                   ("s2", "tof"): 1, ("s2", "mtf"): 1}


def test_blueprint_fills_gaps_exactly_with_difficulty_spread():
    gaps = compute_gaps(CAT, {}, {"mcq": 5, "theory": 1, "tof": 0, "mtf": 0})
    bp = blueprint_from_gaps(gaps, CAT)
    assert sum(s["count"] for s in bp) == 12
    mcq_s1 = {s["difficulty_level"]: s["count"] for s in bp if s["subtopic_id"] == "s1" and s["question_type"] == "mcq"}
    assert mcq_s1 == {2: 1, 3: 2, 4: 1, 5: 1}
    assert all(s["section_label"] == "Section A" for s in bp if s["question_type"] == "theory")
