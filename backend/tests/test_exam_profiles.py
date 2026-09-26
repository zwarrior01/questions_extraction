import collections

from backend.services import exam_profiles as ep


def test_neet_mix_follows_profile_and_is_deterministic():
    slots = ep.plan_slots(20, "neet", "mcq")
    assert len(slots) == 20 and slots == ep.plan_slots(20, "neet", "mcq")
    levels = collections.Counter(s["difficulty_level"] for s in slots)
    assert levels == {1: 1, 2: 3, 3: 11, 4: 5}
    fmts = collections.Counter(s["format"] for s in slots)
    assert fmts["standard"] >= 10 and fmts["assertion_reason"] >= 2 and fmts["statement_set"] >= 3
    assert all(s["question_type"] == "mcq" for s in slots)


def test_jee_main_includes_numerical_fib_and_fixed_level_pins():
    slots = ep.plan_slots(10, "jee_main", "mixed", difficulty_level=4)
    assert {s["difficulty_level"] for s in slots} == {4}
    assert any(s["format"] == "numerical" and s["question_type"] == "fib" for s in slots)
    assert any(s["question_type"] == "theory" for s in slots)


def test_case_slots_come_in_groups_of_three():
    slots = ep.plan_slots(30, "board", "mcq")
    case = [s for s in slots if s["format"] == "case_based"]
    assert len(case) % 3 == 0 and len(case) >= 3
    groups = collections.Counter(s["case_group"] for s in case)
    assert set(groups.values()) == {3}
    block = ep.slot_plan_block(slots)
    assert "ONE case object" in block and len(slots) == 30


def test_rebalance_keeps_planner_order_and_hits_neet_mix():
    items = [{"question_type": "mcq", "difficulty_level": d} for d in [5, 5, 4, 4, 5, 3, 4, 5, 2, 4,
                                                                       5, 4, 3, 5, 4, 4, 5, 3, 4, 5]]
    before = [i["difficulty_level"] for i in items]
    ep.rebalance_difficulty(items, "neet")
    after = [i["difficulty_level"] for i in items]
    assert collections.Counter(after) == {1: 1, 2: 3, 3: 11, 4: 5}
    for a in range(20):
        for b in range(20):
            if before[a] < before[b]:
                assert after[a] <= after[b]


def test_single_type_and_exam_aliases():
    assert {s["format"] for s in ep.plan_slots(4, "neet", "mtf")} == {"match"}
    assert {s["question_type"] for s in ep.plan_slots(3, "JEE", "fib")} == {"fib"}
    assert ep.exam_key("CBSE") == "board" and ep.exam_key(None) == "mixed" and ep.exam_key("weird") == "mixed"
