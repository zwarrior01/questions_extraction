import json
from types import SimpleNamespace
from unittest.mock import patch, MagicMock

from backend.services import llm_generation_service as gen
from backend.services.chapter_sources import select_relevant_context, split_into_sections, build_chapter_sources

S1 = "11111111-1111-4111-8111-111111111111"
S2 = "22222222-2222-4222-8222-222222222222"
AVAILABLE = [
    {"id": S1, "name": "Vectors - Resolution of Vectors"},
    {"id": S2, "name": "Projectile Motion - Range of a Projectile"},
]

TEXTBOOK = (
    "Intro text about motion.\n"
    "3.2 Scalars and Vectors\n" + "vector scalar magnitude direction " * 200 + "\n"
    "3.10 Projectile Motion\n" + "projectile range trajectory parabola " * 200 + "\n"
    "3.11 Uniform Circular Motion\n" + "circular centripetal angular " * 200 + "\n"
)


def _fake_client(payload):
    client = MagicMock()
    resp = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload)))], usage=None)
    client.chat.completions.create.return_value = resp
    return client


def _q(text, sub):
    return {
        "question_text": text, "question_type": "mcq", "subtopic_id": sub,
        "question_data": {"options": ["a", "b", "c", "d"], "correct_answer": "a"},
        "explanation": {"summary": "s", "steps": []}, "difficulty_level": 3,
    }


def test_generated_questions_link_by_key_and_never_default_to_first():
    payload = [
        _q("Find the range of the projectile launched at 45 degrees.", "S2"),
        _q("Resolve the vector into components.", S1[:13]),          # truncated uuid
        _q("A projectile has maximum range when", "S99"),             # invalid key -> lexical
        _q("Completely unrelated gibberish zzz.", "nonsense"),        # -> unlinked, NOT S1
    ]
    with patch.object(gen, "get_meta_client", return_value=_fake_client(payload)), \
         patch.object(gen, "log_token_usage"):
        qs = gen.generate_questions(topic_name="Motion in a Plane", available_subtopics=AVAILABLE,
                                    num_questions=4, question_type="mcq", exam_target="neet")
    assert [q["subtopic_id"] for q in qs] == [S2, S1, S2, None]
    assert qs[0]["subtopic_link"] == "llm_tag" and qs[2]["subtopic_link"] == "lexical"
    assert qs[0]["exam_target"] == "neet"


def test_system_prompt_uses_short_keys_not_uuids():
    prompt = gen.build_generation_system_prompt(available_subtopics=AVAILABLE, subject="Physics")
    assert "S2: Range of a Projectile" in prompt
    assert S1 not in prompt
    assert "EXAM CALIBRATION" in prompt


def test_section_split_and_focus_selection():
    secs = split_into_sections(TEXTBOOK)
    assert [s["heading"] for s in secs][:2] == ["Introduction", "3.2 Scalars and Vectors"]
    focused = select_relevant_context(TEXTBOOK, ["Range of a Projectile"], budget_chars=9000)
    assert "projectile" in focused and "centripetal" not in focused
    spread = select_relevant_context(TEXTBOOK, None, budget_chars=3000)
    # chapter-level context must cover every section, including the last one
    assert "centripetal" in spread and "vector" in spread


def test_build_chapter_sources_respects_manual_textbook_and_autoloads_otherwise():
    manual = [{"type": "textbook", "title": "Notes", "content": "my notes"}]
    assert build_chapter_sources("any-chapter", manual) == manual
    with patch("backend.services.chapter_sources.get_chapter_record",
               return_value={"name": "Motion In A Plane", "textbook_url": "https://drive.google.com/file/d/abc/view"}), \
         patch("backend.services.chapter_sources.load_document_text", return_value=TEXTBOOK):
        out = build_chapter_sources("chap-1", [{"type": "textbook", "title": "", "content": ""}], ["projectile"])
    assert len(out) == 1 and out[0]["title"] == "NCERT Textbook - Motion In A Plane"
    assert "projectile" in out[0]["content"]
