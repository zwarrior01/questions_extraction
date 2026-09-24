from unittest.mock import patch

from backend.services import exemplar_service as ex

NAME = "Motion In A Plane"
CH3 = "Chapter 3 Motion in a Plane"
CH2 = "Chapter 2 Motion in a Straight Line"
CH4 = "Chapter 4 Laws of Motion"


def a(heading, number, answer="(b)", solution=""):
    return {"chapter_heading": heading, "number": number, "answer": answer, "solution": solution}


def test_numbering_helpers():
    assert ex.chapter_prefix(["3.1", "3.2", "3.3", "4.1"]) == "3"
    assert ex.chapter_prefix(["1", "2", "3"]) is None
    assert ex.number_key("3.12", "3") == "12"
    assert ex.number_key("12.", None) == "12"
    assert ex.number_prefix("3.12") == "3" and ex.number_prefix("12") is None


def test_heading_matching_prefers_title():
    assert ex.heading_matches(CH3, "3", NAME) is True
    assert ex.heading_matches(CH2, "3", NAME) is False
    assert ex.heading_matches("Chapter 3", "3", NAME) is True
    assert ex.heading_matches("UNKNOWN", "3", NAME) is None
    # different edition numbering: title wins over number
    assert ex.heading_matches("Chapter 4 Motion in a Plane", "3", NAME) is True


def test_answers_continue_into_next_chapter_file_unprefixed():
    own = [a(CH2, "30"), a(CH3, "1"), a(CH3, "2")]              # own file starts with chapter 2's tail
    nxt = [a("UNKNOWN", "3"), a("UNKNOWN", "4"), a(CH4, "1", "(d)")]  # our answers continue, then ch 4 starts
    got = ex.select_chapter_answers([("own", own), ("next", nxt)], "3", NAME, None)
    assert sorted(got, key=int) == ["1", "2", "3", "4"]
    assert got["1"]["_role"] == "own" and got["3"]["_role"] == "next"
    assert got["1"]["answer"] == "(b)"  # chapter 4's answer "1" must NOT overwrite ours


def test_answers_starting_in_previous_chapter_file():
    prev = [a(CH2, "29"), a(CH3, "1"), a(CH3, "2")]            # our heading starts inside ch2's file
    own = [a("UNKNOWN", "3"), a("UNKNOWN", "4"), a(CH4, "1")]
    got = ex.select_chapter_answers([("previous", prev), ("own", own)], "3", NAME, None)
    assert sorted(got, key=int) == ["1", "2", "3", "4"]


def test_leading_unknown_entries_in_own_file_belong_to_previous_chapter():
    own = [a("UNKNOWN", "28"), a(CH3, "1")]
    got = ex.select_chapter_answers([("own", own)], "3", NAME, None)
    assert list(got) == ["1"]


def test_prefixed_numbers_decide_membership_regardless_of_headings():
    own = [a("UNKNOWN", "2.30"), a("UNKNOWN", "3.1"), a(CH4, "4.1")]
    nxt = [a("UNKNOWN", "3.2", "(a), (c)")]
    got = ex.select_chapter_answers([("own", own), ("next", nxt)], "3", NAME, "3")
    assert sorted(got) == ["1", "2"]


def test_option_letter_parsing():
    assert ex.parse_option_letters("(b)") == ["B"]
    assert ex.parse_option_letters("(a), (c)") == ["A", "C"]
    assert ex.parse_option_letters("b and d") == ["B", "D"]
    assert ex.parse_option_letters("12 m/s") == []


def test_build_staged_question_types_and_parking_notes():
    chapter = {"id": "c1", "name": NAME}
    raw_single = {"number": "3.1", "kind": "single", "text": "A vector...", "options": ["$1$", "$2$", "$3$", "$4$"], "page": 2}
    q = ex.build_staged_question(raw_single, a(CH3, "3.1", "(c)", "Because."), chapter, [])
    assert q["question_type"] == "mcq" and q["question_data"]["correct_answer"] == "$3$"
    assert q["answer_key"] == "C" and q["source_kind"] == "ncert_exemplar" and not q["import_notes"]

    raw_multi = {"number": "3.20", "kind": "multiple", "text": "Which are true?", "options": ["w", "x", "y", "z"]}
    m = ex.build_staged_question(raw_multi, a(CH3, "3.20", "(a), (d)"), chapter, [])
    assert m["question_type"] == "mcq_multi" and m["question_data"]["correct_answers"] == ["w", "z"]

    raw_sa = {"number": "3.30", "kind": "subjective", "text": "Explain...", "has_figure": True, "figure_description": "graph", "page": 7}
    t = ex.build_staged_question(raw_sa, None, chapter, [])
    assert t["question_type"] == "theory"
    assert any("not found" in n for n in t["import_notes"]) and any("Figure required" in n for n in t["import_notes"])


def test_dedupe_keeps_longest_text_across_page_windows():
    items = [{"number": "3.5", "text": "short"}, {"number": "3.6", "text": "x"}, {"number": "3.5", "text": "much longer text"}]
    out = ex.dedupe_questions(items, "3")
    assert [i["text"] for i in out] == ["much longer text", "x"]


def test_import_orchestration_fetches_next_file_only_when_needed():
    chapter = {"id": "c3", "name": NAME, "subject_id": "s", "sequence_order": 3,
               "exemplar_questions": "Q3", "exemplar_answers": "A3"}
    chapters = [{"id": "c2", "exemplar_answers": "A2"}, chapter, {"id": "c4", "exemplar_answers": "A4"}]
    extracted = {
        ("Q3", "questions"): [{"number": f"3.{i}", "kind": "single", "text": f"Question {i} about vectors",
                               "options": ["p", "q", "r", "s"]} for i in (1, 2, 3)],
        ("A3", "answers"): [a(CH3, "3.1"), a(CH3, "3.2")],
        ("A4", "answers"): [a("UNKNOWN", "3.3", "(a)"), a(CH4, "4.1")],
    }
    calls = []

    def fake_extract(url, kind, *args, **kwargs):
        calls.append(url)
        return extracted[(url, kind)]

    class SB:
        def table(self, _):
            return self
        def select(self, *_):
            return self
        def eq(self, *_):
            return self
        def delete(self):
            return self
        def execute(self):
            return type("R", (), {"data": []})()

    saved = []
    with patch.object(ex, "get_chapter_record", return_value=chapter), \
         patch.object(ex, "get_subject_chapters", return_value=chapters), \
         patch.object(ex, "extract_from_pdf", side_effect=fake_extract), \
         patch.object(ex, "load_chapter_catalog", return_value=[]), \
         patch("backend.services.supabase_service.get_supabase_client", return_value=SB()), \
         patch("backend.services.supabase_service.save_staged_question", side_effect=lambda **kw: saved.append(kw)):
        summary = ex.import_chapter_exemplar("c3", enrich=False)

    assert calls == ["Q3", "A3", "A4"]           # previous chapter's file never needed
    assert summary["answers_matched"] == 3 and summary["staged_count"] == 3
    assert summary["answer_files_used"] == ["own", "next"]
    assert saved[2]["question_data"]["question_data"]["correct_answer"] == "p"
    assert all(s["session_id"] == summary["session_id"] for s in saved)


def test_render_and_crop_figures(tmp_path):
    import io
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (600, 800), "white")
    ImageDraw.Draw(img).rectangle([150, 200, 450, 400], outline="black", width=5)
    buf = io.BytesIO()
    img.save(buf, "PDF")
    with patch("backend.services.cropper.STATIC_DIR", str(tmp_path)), \
         patch("backend.services.cropper.FIGURES_DIR", str(tmp_path)), \
         patch.dict("os.environ", {"SUPABASE_URL": ""}):
        pages = ex.render_pdf_pages(buf.getvalue(), "testfile", scale=1.0)
        assert len(pages) == 1
        items = [
            {"number": "3.1", "has_figure": True, "figure_box": [250, 250, 500, 750], "page": 1},
            {"number": "3.2", "has_figure": True, "figure_box": [1, 2, 3, 4], "page": 9},
            {"number": "3.3", "has_figure": False},
        ]
        ex.crop_question_figures(items, pages)
    assert items[0]["figure_url"].startswith("/static/figures/")
    assert "out of range" in items[1]["figure_error"]
    q = ex.build_staged_question({**items[0], "kind": "subjective", "text": "Explain the figure."},
                                 a(CH3, "3.1", "ans", "sol"), {"id": "c", "name": NAME}, [])
    assert q["figure_url"] == items[0]["figure_url"] and not q["import_notes"]


def test_exemplar_staging_auto_verifies_without_gemini():
    chapter = {"id": "c3", "name": NAME, "subject_id": None, "exemplar_questions": "Q3", "exemplar_answers": "A3"}
    raws = [{"number": "3.1", "kind": "single", "text": "A vector quantity is", "options": ["speed", "velocity", "mass", "time"]},
            {"number": "3.2", "kind": "single", "text": "Unanswered question here", "options": ["a1", "b1", "c1", "d1"]}]
    extracted = {("Q3", "questions"): raws, ("A3", "answers"): [a(CH3, "3.1", "(b)", "Velocity has direction.")]}

    class SB:
        def table(self, _): return self
        def select(self, *_): return self
        def eq(self, *_): return self
        def execute(self): return type("R", (), {"data": []})()

    saved = []
    with patch.object(ex, "get_chapter_record", return_value=chapter), \
         patch.object(ex, "extract_from_pdf", side_effect=lambda url, kind, *x, **k: extracted[(url, kind)]), \
         patch.object(ex, "load_chapter_catalog", return_value=[]), \
         patch("backend.services.supabase_service.get_supabase_client", return_value=SB()), \
         patch("backend.services.supabase_service.save_staged_question", side_effect=lambda **kw: saved.append(kw)):
        summary = ex.import_chapter_exemplar("c3", enrich=False)
    assert saved[0]["verified"] is True and saved[0]["verification_data"]["needs_human_review"] is False
    assert saved[1]["verified"] is None and saved[1]["verification_data"]["needs_human_review"] is True
    assert summary["auto_verified"] == 1 and summary["parked_for_review"] == 1
