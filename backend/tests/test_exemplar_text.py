"""Text-first exemplar reading, inline answers, free checks (no network)."""
from backend.services import exemplar_conversion as conv
from backend.services import exemplar_service as svc
from backend.services import exemplar_text as txt


def test_page_usable_rejects_scans_and_accepts_text_layer():
    assert not txt.page_is_usable("")
    assert not txt.page_is_usable("12\n\n  ")
    page = ("Q. 1 As we go from species to kingdom in a taxonomic hierarchy, the number of common characteristics "
            "(a) will decrease (b) will increase (c) remain same (d) may increase or decrease Ans. (a) Lower the taxa, "
            "more are the characteristics that the members within the taxon share.")
    assert txt.page_is_usable(page)


def test_clean_page_text_fixes_box_spaces_and_glyph_names():
    assert txt.clean_page_text("(a)□will□decrease /c75Thinking") == "(a) will decrease Thinking"


def test_windows_carry_next_page_as_context_only():
    texts = ["page one text", "page two text", "page three text", "page four text"]
    wins = txt._windows(texts, [1, 2, 3, 4])
    assert [(a, b) for a, b, _ in wins] == [(1, 3), (4, 4)]
    assert "=== Continues on next page ===\npage four text" in wins[0][2]


def test_numeric_key_note_accepts_unit_shift_and_flags_mismatch():
    assert conv.numeric_key_note("$3.50\\text{ km}$", "3.5 km") is None
    assert conv.numeric_key_note("$3500\\text{ m}$", "3.5 km") is None
    assert conv.numeric_key_note("$6.12\\text{ km}$", "3.5 km").startswith("Check:")
    assert conv.numeric_key_note("Impulse and area", "(d)") is None


def test_item_problems_catch_same_references_and_unspeakable_theory():
    assert conv.item_problems("mcq", "For the same inclined plane projection, what is the time of flight?")
    assert not conv.item_problems("mcq", "Two balls are thrown with the same speed of 10 m/s. Which lands first?")
    assert conv.item_problems("theory", "What happens to the normal component?", "It becomes $v_0\\cos\\theta$.")
    assert not conv.item_problems("theory", "What happens to the normal component?", "It reverses direction.")


def test_mtf_labels_are_stripped():
    item = {"question_type": "mtf", "question_text": "Match the phase with its event.",
            "question_data": {"left_column": [{"id": "1", "text": "(a) Zygotene"}, {"id": "2", "text": "(b) Pachytene"}],
                              "right_column": [{"id": "A", "text": "(i) Synapsis"}, {"id": "B", "text": "(ii) Crossing over"}],
                              "correct_pairs": [{"left_id": "1", "right_id": "A"}, {"left_id": "2", "right_id": "B"}],
                              "options": ["1-A, 2-B", "1-B, 2-A"], "correct_answer": "1-A, 2-B"}}
    out = conv.normalize_converted_item(item, {"question_number": "7", "official_answer": "a-i, b-ii"}, 1, [])
    assert [c["text"] for c in out["question_data"]["left_column"]] == ["Zygotene", "Pachytene"]
    assert sorted(c["text"] for c in out["question_data"]["right_column"]) == ["Crossing over", "Synapsis"]


def test_derived_answer_is_applied_and_parked():
    q = {"question_type": "mcq", "question_data": {"options": ["w", "x", "y", "z"], "correct_answer": ""},
         "import_notes": [], "official_answer": ""}
    svc.apply_derived_answer(q, "C")
    assert q["question_data"]["correct_answer"] == "y" and q["answer_key"] == "C"
    assert q["answer_source"] == "derived_from_textbook"
    assert any(n.startswith("Answer derived") for n in q["import_notes"])


def test_explanation_from_printed_solution_needs_no_llm():
    e = svc.explanation_from_solution(
        "Thinking Process: Lower the taxa, more are the characteristics. As we go up, common features decrease. "
        "So species share the most. Hence option (a) is correct.", "(a)")
    assert e["summary"].startswith("Lower the taxa") and len(e["steps"]) == 2


def test_same_source_detects_one_pdf_for_questions_and_answers():
    url = "https://drive.google.com/file/d/1wm5PI3gsrdnIuUrzLCEAJvz34IgFz72y/view?usp=drive_link"
    assert svc.same_source(url, url.replace("?usp=drive_link", ""))
    assert not svc.same_source(url, "")


def test_mtf_key_is_shuffled_and_stays_consistent():
    qd = {"left_column": [{"id": "1", "text": "Pressing"}, {"id": "2", "text": "Drying"}, {"id": "3", "text": "Poisoning"}],
          "right_column": [{"id": "A", "text": "flatten"}, {"id": "B", "text": "remove water"}, {"id": "C", "text": "kill insects"}],
          "correct_pairs": [{"left_id": "1", "right_id": "A"}, {"left_id": "2", "right_id": "B"}, {"left_id": "3", "right_id": "C"}],
          "options": ["1-A, 2-B, 3-C", "1-B, 2-A, 3-C"], "correct_answer": "1-A, 2-B, 3-C"}
    out = conv.shuffle_mtf(qd, "seed")
    assert out["correct_answer"] != "1-A, 2-B, 3-C" and out["correct_answer"] in out["options"]
    right = {r["id"]: r["text"] for r in out["right_column"]}
    assert {p["left_id"]: right[p["right_id"]] for p in out["correct_pairs"]} == {"1": "flatten", "2": "remove water", "3": "kill insects"}


def test_longest_option_key_is_flagged():
    opts = ["Digger, pruning knife, vasculum, polythene bags, newspapers, blotting papers and a plant press",
            "Centrifuge", "Beakers", "Quadrat"]
    assert conv.option_length_problem(opts, opts[0])
    assert conv.option_length_problem(["Zygotene", "Pachytene", "Diplotene", "Diakinesis"], "Pachytene") is None


def test_section_numbering_restart_and_page_break_repair():
    items = [
        {"_window": 1, "section": "MCQ", "number": "1", "text": "Genus represents"},
        {"_window": 1, "section": "MCQ", "number": "5", "text": "Phylum is used for"},
        {"_window": 1, "section": "Very Short Answer", "number": "1", "text": "Name two taxonomists"},
        {"_window": 1, "section": "Long Answer", "number": "5", "text": "Define a taxon."},
        {"_window": 2, "section": "Short Answer", "number": "5", "text": "Define a taxon."},
        {"_window": 2, "section": "Short Answer", "number": "6", "text": "A student was puzzled"},
        {"_window": 2, "section": "Short Answer", "number": "1", "text": "A ball of snow"},
    ]
    items[6]["_window"] = 1  # a genuine Short Answer Q1 printed earlier
    assert svc.repair_section_continuations(items) == 2
    assert items[5]["section"] == "Long Answer"
    assert svc.numbering_restarts(items, None)
    keys = [svc.question_key(it, None, True) for it in svc.dedupe_questions(items, None, True)]
    assert keys == ["MCQ:1", "MCQ:5", "VSA:1", "LA:5", "LA:6", "SA:1"]


def test_converted_mcqs_keyed_a_are_spread_over_all_positions():
    from backend.services.paper_editor import balance_answer_positions
    items = [{"question_type": "mcq", "correct_answer": "A",
              "options": [{"label": L, "text": t} for L, t in zip("ABCD", [f"right {i}", "w1", "w2", "w3"])],
              "question_data": {"options": [f"right {i}", "w1", "w2", "w3"], "correct_answer": f"right {i}"}}
             for i in range(8)]
    out, stats = balance_answer_positions(items, seed=1)
    assert [stats[f"key_{L}"] for L in "ABCD"] == [2, 2, 2, 2]
    for q in out:
        qd = q["question_data"]
        assert q["options"][qd["options"].index(qd["correct_answer"])]["label"] == q["correct_answer"]


def test_options_that_name_other_options_never_move():
    from backend.services.paper_editor import options_point_at_options
    assert options_point_at_options(["x", "y", "Both (a) and (b)", "z"])
    assert options_point_at_options(["x", "y", "z", "All of the above"])
    assert options_point_at_options(["x", "y", "z", "neither a nor b"])
    assert not options_point_at_options(["(i) and (iii)", "(ii) and (iv)", "(i) only", "(iv) only"])
    assert not options_point_at_options(["A cell wall", "Both nucleus and plastids", "Only ribosomes", "Golgi"])
