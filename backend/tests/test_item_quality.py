import json
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from backend.services import item_writing as iw
from backend.services import llm_generation_service as gen
from backend.services import model_registry as reg
from backend.services.bank_context import covered_concepts, select_anchors


def _mcq(text, opts=("$2\\,m$", "$4\\,m$", "$6\\,m$", "$8\\,m$"), key=None, diff=3, design=None):
    item = {"question_text": text, "question_type": "mcq", "difficulty_level": diff,
            "question_data": {"options": list(opts), "correct_answer": key or opts[1]}}
    if design is not None:
        item["design"] = design
    return item


# ---------------- rigor gate ----------------

@pytest.mark.parametrize("stem", [
    "What is the SI unit of impulse?",
    "Define projectile motion.",
    "The rate of change of velocity is known as",
    "Who proposed the three laws of motion?",
])
def test_recall_stems_fail_above_level_1(stem):
    assert any("recall" in i for i in iw.rigor_issues(_mcq(stem, diff=3)))
    assert iw.rigor_issues(_mcq(stem, diff=1)) == []


def test_target_difficulty_overrides_a_lower_self_label():
    # model labelled it 1 but the request asked for 4 -> still judged at L4
    assert iw.rigor_issues(_mcq("Define impulse.", diff=1), target_difficulty=4)


def test_give_away_and_catch_all_options():
    long_key = "It increases because the net external torque on the system is zero throughout"
    item = _mcq("A skater pulls in her arms while spinning. What happens to her angular speed?",
                opts=("It decreases", long_key, "It stays same", "It becomes zero"), key=long_key)
    assert any("longer" in i for i in iw.rigor_issues(item))
    item = _mcq("A ball is thrown up; at the top which is zero?", opts=("velocity", "acceleration", "force", "All of the above"))
    assert any("all/none" in i for i in iw.rigor_issues(item))


def test_design_with_one_step_fails_at_l3_but_rich_design_passes():
    thin = _mcq("A car moves 20 m in 2 s. Find its speed.", design={"concepts": ["speed"], "steps": 1})
    rich = _mcq("A car moves 20 m in 2 s then brakes uniformly to rest in 5 m. Find the retardation.",
                design={"concepts": ["average speed", "v^2 = u^2 + 2as"], "steps": 3})
    assert iw.rigor_issues(thin) and iw.rigor_issues(rich) == []


def test_difficulty_directive_pins_level():
    assert "difficulty_level 4" in iw.difficulty_directive(4)
    assert "L3-L4" in iw.difficulty_directive(0)


def test_system_prompt_has_pedagogy_and_valid_json_example():
    prompt = gen.build_generation_system_prompt(subject="Physics")
    for block in ("RIGOR LADDER", "ARCHETYPES", "DISTRACTORS", "DESIGN FIRST", "EXAM PROFILES"):
        assert block in prompt
    example = json.loads(iw.anchor_example_json())
    q = example[0]
    assert q["question_data"]["correct_answer"] == q["question_data"]["options"][2]  # key not in slot A
    assert iw.rigor_issues(q) == []  # our own anchor passes our own gate


# ---------------- rigor upgrade round-trip ----------------

def _resp(payload):
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload)))], usage=None)


def test_only_failing_items_are_rewritten_in_one_follow_up_call():
    good = _mcq("Two blocks connected by a string over a pulley... find the tension.",
                design={"concepts": ["newton 2nd law", "constraint"], "steps": 3})
    bad = _mcq("What is the SI unit of force?")
    fixed = _mcq("A 2 kg block on a smooth incline of 30 deg is pushed... find the normal force.",
                 design={"concepts": ["free body diagram", "components"], "steps": 2})
    client = MagicMock()
    client.chat.completions.create.side_effect = [_resp([good, bad]), _resp([fixed])]
    with patch.object(gen, "get_meta_client", return_value=client), patch.object(gen, "log_token_usage"):
        qs = gen.generate_questions(topic_name="Laws of Motion", num_questions=2, question_type="mcq",
                                    difficulty_level=3, rigor_upgrade=True)
    assert client.chat.completions.create.call_count == 2
    follow_up = client.chat.completions.create.call_args_list[1].kwargs["messages"]
    assert follow_up[-2]["role"] == "assistant" and "R1." in follow_up[-1]["content"] and "R2." not in follow_up[-1]["content"]
    assert [q["question_text"][:10] for q in qs] == [good["question_text"][:10], fixed["question_text"][:10]]
    assert qs[1]["design"]["steps"] == 2 and qs[1]["quality_flags"] == []


def test_no_follow_up_call_when_everything_passes_or_disabled():
    bad = _mcq("What is the SI unit of force?")
    client = MagicMock()
    client.chat.completions.create.return_value = _resp([bad])
    with patch.object(gen, "get_meta_client", return_value=client), patch.object(gen, "log_token_usage"):
        qs = gen.generate_questions(num_questions=1, question_type="mcq", rigor_upgrade=False)
    assert client.chat.completions.create.call_count == 1
    assert qs[0]["quality_flags"]  # flagged for the reviewer instead


# ---------------- model registry ----------------

def test_registry_resolution_and_persistence(tmp_path, monkeypatch):
    monkeypatch.setattr(reg, "SETTINGS_PATH", str(tmp_path / "models.json"))
    assert reg.get_task_model("generation") == "muse-spark-1.3-contributor"
    reg.update_settings({"generation": {"model": "muse-spark-1.2-contributor", "fallback": ""}})
    assert reg.get_task_model("generation") == "muse-spark-1.2-contributor"
    assert reg.get_task_fallback("generation") == ""
    assert reg.get_task_model("generation", "custom-x") == "custom-x"      # per-request wins
    assert reg.get_task_model("generation", "auto") == "muse-spark-1.2-contributor"
    with pytest.raises(ValueError):
        reg.update_settings({"nope": {"model": "x"}})
    reg.reset_settings()
    assert reg.get_task_model("generation") == "muse-spark-1.3-contributor"


def test_generation_uses_saved_model(tmp_path, monkeypatch):
    monkeypatch.setattr(reg, "SETTINGS_PATH", str(tmp_path / "models.json"))
    reg.update_settings({"generation": {"model": "muse-spark-1.3-contributor"}})
    client = MagicMock()
    client.chat.completions.create.return_value = _resp([])
    with patch.object(gen, "get_meta_client", return_value=client), patch.object(gen, "log_token_usage"):
        gen.generate_questions(num_questions=1, question_type="mcq")
    assert client.chat.completions.create.call_args.kwargs["model"] == "muse-spark-1.3-contributor"


# ---------------- bank context ----------------

def test_anchor_selection_prefers_relevant_hard_exemplar_items():
    rows = [
        {"source_kind": "ncert_exemplar_mcq", "question_text": "A projectile is fired at angle theta; show the range is maximum at 45 degrees and compare heights.", "difficulty_level": 4, "question_type": "mcq"},
        {"source_kind": "ncert_exemplar_mcq", "question_text": "A vector has magnitude 5 and makes 37 degrees with x axis; find components.", "difficulty_level": 2, "question_type": "mcq"},
        {"source_kind": "generated", "question_text": "A projectile question that is not from the exemplar source and must be ignored.", "difficulty_level": 5},
        {"required_keywords": ["projectile_range"]}, {"required_keywords": ["projectile_range", "vector"]},
    ]
    anchors = select_anchors(rows, ["Projectile Motion"], "mcq", k=1)
    assert anchors and anchors[0].startswith("A projectile is fired")
    assert covered_concepts(rows) == ["projectile_range"]


def test_depth_levers_required_by_level():
    few = _mcq("A 2 kg block on a rough incline is pushed by a horizontal force; find the work done by friction.",
               diff=4, design={"concepts": ["friction", "work"], "steps": 3, "levers": ["combine"]})
    enough = _mcq("A 2 kg block on a rough incline is pushed by a horizontal force; find the work done by friction.",
                  diff=4, design={"concepts": ["friction", "work"], "steps": 3, "levers": ["combine", "hidden"]})
    assert any("lever" in i for i in iw.rigor_issues(few))
    assert iw.rigor_issues(enough) == []


def test_prompt_is_compact_and_has_both_anchors():
    prompt = gen.build_generation_system_prompt(subject="Physics")
    # ~16k after compaction; +~1.8k for the NEET/JEE exam profiles and format rules (~450 tokens a call)
    assert len(prompt) < 18000
    assert "DEPTH LEVERS" in prompt and "SOLVE BEFORE OPTIONS" in prompt
    anchors = json.loads(iw.anchor_example_json())
    assert [a["difficulty_level"] for a in anchors] == [3, 4]
    assert all(iw.rigor_issues(a) == [] for a in anchors)
