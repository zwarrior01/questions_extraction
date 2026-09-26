"""Post-processing of the new formats and the editor stage, with a mocked model response."""
import json
from types import SimpleNamespace as NS
from unittest.mock import MagicMock, patch

from backend.services import llm_generation_service as gen
from backend.services.exam_profiles import ASSERTION_REASON_OPTIONS


def _resp(items):
    return NS(choices=[NS(message=NS(content=json.dumps(items)))],
              usage=NS(prompt_tokens=10, completion_tokens=10, total_tokens=20))


def _std(i, key_idx=0, calc=""):
    opts = [f"${v}\\,\\text{{m}}$" for v in (10 + i, 20 + i, 30 + i, 40 + i)]
    return {"question_type": "mcq", "format": "standard", "difficulty_level": 3,
            "question_text": f"A block {i} slides; how far does it go before stopping?",
            "design": {"calc": calc, "concepts": ["a", "b"], "steps": 2, "levers": ["combine"]},
            "question_data": {"options": opts, "correct_answer": opts[key_idx]},
            "explanation": {"summary": "s", "steps": [{"step_number": 1, "title": "t", "text": "x"}]}}


def _run(items, **kw):
    client = MagicMock()
    client.chat.completions.create.return_value = _resp(items)
    with patch.object(gen, "get_meta_client", return_value=client), patch.object(gen, "log_token_usage"):
        out = gen.generate_questions(num_questions=len(items), question_type=kw.pop("question_type", "mcq"),
                                     use_bank_context=False, rigor_upgrade=False, **kw)
    return out, client


def test_slot_plan_is_sent_and_keys_are_balanced():
    out, client = _run([_std(i) for i in range(8)], exam_target="neet")
    user = client.chat.completions.create.call_args.kwargs["messages"][1]["content"]
    assert "SLOT PLAN" in user and "Target Exam: neet" in user
    letters = sorted(q["correct_answer"] for q in out)
    assert letters == ["A", "A", "B", "B", "C", "C", "D", "D"]
    for q in out:
        opts = q["question_data"]["options"]
        assert opts["ABCD".index(q["correct_answer"])] == q["question_data"]["correct_answer"]
        assert q["editor_balanced"] and q["format"] == "standard"


def test_assertion_reason_options_are_canonical():
    ar = {"question_type": "mcq", "format": "assertion_reason", "difficulty_level": 3,
          "question_text": "Assertion (A): A passenger jerks forward when a bus brakes.\nReason (R): Inertia of motion.",
          "question_data": {"options": ["both true, R explains", "both true, R doesn't", "A true R false", "A false R true"],
                            "correct_answer": "both true, R explains"},
          "explanation": {"summary": "s"}}
    out, _ = _run([ar])
    q = out[0]
    assert q["question_data"]["options"] == ASSERTION_REASON_OPTIONS
    assert q["question_data"]["correct_answer"] == ASSERTION_REASON_OPTIONS[0]


def test_case_based_expands_and_numerical_becomes_fib():
    case = {"question_type": "case", "format": "case_based", "passage": "A lift of mass 500 kg accelerates up at 2 m/s^2.",
            "questions": [_std(1), _std(2), _std(3)]}
    num = {"question_type": "fib", "format": "numerical", "difficulty_level": 4,
           "question_text": "The tension in the cable is [1] N.", "design": {"calc": "500*(10+2)"},
           "question_data": {"blanks": [{"id": "1", "correct": "6000", "unit": "N", "tolerance": 1,
                                         "word_bank": ["5000", "4000", "1000"]}]},
           "explanation": {"summary": "T = m(g+a)"}}
    out, _ = _run([case, num], question_type="mixed", exam_target="jee_main")
    cases = [q for q in out if q["format"] == "case_based"]
    assert len(cases) == 3 and len({q["case_group_id"] for q in cases}) == 1
    assert all(q["question_text"].startswith("A lift of mass") for q in cases)
    fib = [q for q in out if q["question_type"] == "fib"][0]
    assert fib["question_data"]["blanks"][0]["correct"] == "6000"
    assert fib["question_data"]["blanks"][0]["word_bank"][0] == "6000" and fib["quality_flags"] == []


def test_wrong_numeric_key_is_flagged_and_blocks_verification():
    item = _std(0, key_idx=1, calc="10")  # calc says 10 m, key is 20 m
    out, _ = _run([item])
    assert any("design.calc evaluates to 10" in f for f in out[0]["quality_flags"])
    from backend.services.question_quality import prepare_for_verification
    _, _, issues = prepare_for_verification(out[0])
    assert any(i.startswith("[WRONG_ANSWER]") for i in issues)


def test_simulation_batches_are_no_longer_auto_verified(monkeypatch):
    monkeypatch.delenv("SIMULATION_SKIP_VERIFICATION", raising=False)
    out, _ = _run([_std(0)], is_simulation_only=True)
    assert out[0]["verified"] is None and out[0]["is_simulation_only"] is True
