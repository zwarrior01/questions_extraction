from backend.services import paper_editor as pe


def _mcq(key_pos=0, expl="a = F/m"):
    opts = ["1 m", "2 m", "3 m", "4 m"]
    return {"question_type": "mcq", "question_text": f"Q{key_pos}",
            "question_data": {"options": list(opts), "correct_answer": opts[key_pos]},
            "options": [{"label": "ABCD"[i], "text": o} for i, o in enumerate(opts)],
            "correct_answer": "ABCD"[key_pos], "explanation": {"summary": expl}}


def test_balance_spreads_keys_evenly_and_keeps_labels_consistent():
    items = [_mcq(0) for _ in range(40)]
    out, stats = pe.balance_answer_positions(items, seed=1)
    assert [stats[f"key_{L}"] for L in "ABCD"] == [10, 10, 10, 10]
    for q in out:
        inner = q["question_data"]
        letter = q["correct_answer"]
        assert inner["options"]["ABCD".index(letter)] == inner["correct_answer"]
        assert q["options"]["ABCD".index(letter)]["text"] == inner["correct_answer"]


def test_items_whose_explanation_names_a_letter_are_not_moved():
    q = _mcq(0, expl="Option B is wrong because it doubles the force.")
    out, stats = pe.balance_answer_positions([q] * 4, seed=2)
    assert stats["movable"] == 0 and all(x["correct_answer"] == "A" for x in out)


def test_numbered_and_ordinal_option_references_block_moves():
    for expl in ("Hence option (2) is correct.", "So (3) is the answer.", "The first option ignores friction.",
                 "Option 4) doubles g.", "Thus answer (B)."):
        assert not pe._movable(_mcq(0, expl=expl)), expl
    assert pe._movable(_mcq(0, expl="Using (i) and (ii), a = 2 m/s^2 in 2 steps."))


def test_assertion_reason_items_never_move_even_untagged():
    opts = ["Both A and R are true and R is the correct explanation of A",
            "Both A and R are true but R is NOT the correct explanation of A",
            "A is true but R is false", "A is false but R is true"]
    q = {"question_type": "mcq", "question_text": "Assertion (A): x. Reason (R): y.",
         "question_data": {"options": opts, "correct_answer": opts[0]}, "explanation": {"summary": "s"}}
    assert not pe._movable(q)
    out, stats = pe.balance_answer_positions([q] * 4, seed=1)
    assert stats["moved"] == 0 and all(x["question_data"]["options"] == opts for x in out)


def _mtf():
    return {"question_type": "mtf", "question_text": "Match",
            "question_data": {
                "left_column": [{"id": str(i), "text": f"L{i}"} for i in range(1, 5)],
                "right_column": [{"id": L, "text": f"R{L}"} for L in "ABCD"],
                "correct_pairs": [{"left_id": str(i + 1), "right_id": L} for i, L in enumerate("ABCD")],
                "options": ["1-A, 2-B, 3-C, 4-D", "1-B, 2-A, 3-D, 4-C", "1-C, 2-D, 3-A, 4-B", "1-D, 2-C, 3-B, 4-A"],
                "correct_answer": "1-A, 2-B, 3-C, 4-D"},
            "correct_answer": "A",
            "explanation": {"steps": [{"text": "Dust stays at rest, so $1 \\to A$."}, {"text": "Bus braking, 2 - B. In 2-D motion it differs."}]}}


def test_mtf_identity_is_relabelled_consistently():
    q, reason = pe.fix_mtf_identity(_mtf(), seed=3)
    assert reason is None
    inner = q["question_data"]
    key = {p["left_id"]: p["right_id"] for p in inner["correct_pairs"]}
    assert not all(key[str(i + 1)] == "ABCD"[i] for i in range(4))
    right = {r["id"]: r["text"] for r in inner["right_column"]}
    assert right[key["1"]] == "RA" and right[key["2"]] == "RB"  # content still matches
    assert inner["correct_answer"] == ", ".join(f"{i}-{key[str(i)]}" for i in range(1, 5))
    assert inner["correct_answer"] in inner["options"]
    steps = q["explanation"]["steps"]
    assert f"\\to {key['1']}$" in steps[0]["text"] and f"2 - {key['2']}" in steps[1]["text"]
    assert "2-D motion" in steps[1]["text"]


def test_mtf_skipped_when_explanation_uses_loose_letters():
    q = _mtf()
    q["explanation"] = {"summary": "Row 1 matches (A) because..."}
    _, reason = pe.fix_mtf_identity(q, seed=1)
    assert reason == "explanation_names_letters"


def test_near_duplicates_against_set_and_reference():
    items = [{"question_text": "A 2 kg block on a smooth table is pulled by 10 N. Find its acceleration."},
             {"question_text": "A 2 kg block on a smooth table is pulled by 10 N. Find the acceleration."},
             {"question_text": "Explain why static friction is self-adjusting."}]
    refs = ["Explain why static friction is called self-adjusting."]
    hits = pe.find_near_duplicates(items, refs, threshold=0.8)
    found = {i: src for i, src, _ in hits}
    assert found.get(1) == "item:0" and found.get(2) == "ref:0" and 0 not in found
