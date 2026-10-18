"""The publication gate end to end, with synthetic questions only: intentionally wrong keys,
broken LaTeX, edited options and keys, and a blind solver that disagrees. No network."""
import copy
import types

import pytest

from backend.services import blind_check as bc
from backend.services import verification_batch_service as vbs
from backend.services.question_quality import apply_review_edit, lint_question, markup_issues

OK, WRONG, TAB, BRACE = (f"{c * 8}-0000-4000-8000-00000000000{i}" for i, c in enumerate("abcd", 1))


def mcq(options, key, text="A ball is thrown at 20 m/s at 30 degrees above the horizontal. Its time of flight (g = 10) is"):
    return {"question_type": "mcq", "question_text": text, "difficulty_level": 3,
            "question_data": {"options": list(options), "correct_answer": key},
            "explanation": {"summary": "T = 2u sin(theta) / g = 2 s.", "steps": [{"text": "uy = 10 m/s"}]}}


FLIGHT = ["1 s", "2 s", "4 s", "3.5 s"]


# --------------------------------------------------------------------------- markup and lint

@pytest.mark.parametrize("text, expected", [
    ("$2.34\\text{ kg$", ["unbalanced_braces"]),            # the 2.34 kg incident
    ("$5\text{ m}$", ["control_character"]),                 # \t of \text eaten by JSON escaping
    ("$\frac{1}{2}$", ["control_character"]),                # \f of \frac
    ("$x^2", ["unbalanced_dollar"]),
    ("\\(x^2", ["unbalanced_math_delimiters"]),
    ("$\\left(\\frac{a}{b}$", ["unbalanced_left_right"]),
    ("$\\{x\\}$ costs \\$5, $$E=mc^2$$, $a \\\\ b$", []),
    ("(1, -1, -1)", []),
])
def test_markup_issues_match_the_database_rules(text, expected):
    # Same cases as SadhanaPath backend example/tests/sql/publication_guards.sql.
    assert markup_issues(text) == expected


def test_lint_blocks_corrupted_markup_and_labels_but_not_style():
    assert lint_question(mcq(FLIGHT, "2 s")) == []
    tab = lint_question(mcq(["$1\text{ s}$", "$2\\text{ s}$", "4 s", "8 s"], "$2\\text{ s}$"))
    assert any(i.startswith("[MARKUP] control character in option 1") for i in tab)
    brace = lint_question(mcq(["$2.34\\text{ kg$", "2.3 kg", "2.340 kg", "2.3432 kg"], "2.3 kg"))
    assert any(i.startswith("[MARKUP] unbalanced braces in option 1") for i in brace)
    labels = lint_question(mcq(["(A) 1 s", "(B) 2 s", "(C) 4 s", "(D) 8 s"], "(B) 2 s"))
    assert any("starts with a label" in i for i in labels)
    assert lint_question(mcq(["$\\sqrt{2}$ s", "2 s", "4 s", "8 s"], "2 s")) == []   # notation is never blocked


# --------------------------------------------------------------------------- review edits

def test_review_edit_moves_the_key_inward_so_publishing_sees_it():
    # The review form sends labelled options and a letter; publishing reads question_data.
    q = mcq(FLIGHT, "1 s")
    q["options"] = [{"label": "A", "text": "1 s"}, {"label": "B", "text": "2 s"}, {"label": "C", "text": "4 s"}, {"label": "D", "text": "3.6 s"}]
    q["answer_key"] = "B"
    apply_review_edit(q)
    assert q["question_data"]["correct_answer"] == "2 s"
    assert q["question_data"]["options"] == ["1 s", "2 s", "4 s", "3.6 s"]   # edited option kept
    assert q["correct_answer"] == q["answer_key"] == "B"
    q["answer_key"] = "5 s"
    with pytest.raises(ValueError):
        apply_review_edit(q)
    tof = {"question_type": "tof", "question_text": "Speed is a vector.", "question_data": {"correct_answer": "True"}, "answer_key": "false"}
    apply_review_edit(tof)
    assert tof["question_data"]["correct_answer"] == "False"


# --------------------------------------------------------------------------- blind solve

def test_blind_render_hides_the_key_and_explanation_and_shuffles():
    q = mcq(FLIGHT, "2 s")
    text, order = bc.render(q, "Q1", OK)
    assert sorted(order) == [0, 1, 2, 3] and order != [0, 1, 2, 3]
    assert "Claimed" not in text and "2u sin" not in text and "Explanation" not in text
    assert bc.render(q, "Q1", OK)[1] == order                       # reproducible
    letter = "ABCD"[order.index(1)]
    assert bc.judge(q, order, letter)["agrees"] is True
    wrong = bc.judge(q, order, "ABCD"[order.index(2)])
    assert wrong["agrees"] is False and wrong["answer"] == "4 s"
    none = bc.judge(q, order, "none", "needs the figure")
    assert none["agrees"] is False and none["answer"] is None and none["why"] == "needs the figure"
    assert bc.judge(q, order, "(" + letter + ")")["agrees"] is True
    tof = {"question_type": "tof", "question_text": "Range is maximum at 45 degrees.", "question_data": {"correct_answer": "True"}}
    assert bc.judge(tof, [], "true")["agrees"] is True and bc.judge(tof, [], "False")["agrees"] is False


def test_promotion_requires_agreement_on_the_current_question():
    q = mcq(FLIGHT, "2 s")
    _, order = bc.render(q, "Q1", OK)
    assert "not verified for this answer key" in bc.promotion_block(q, {})
    agree = {"blind_check": bc.judge(q, order, "ABCD"[order.index(1)])}
    assert bc.promotion_block(q, agree) is None
    edited = copy.deepcopy(q)
    edited["question_data"]["correct_answer"] = "4 s"                  # key changed after the solve
    assert "changed after the blind solve" in bc.promotion_block(edited, agree)
    reworded = copy.deepcopy(q)
    reworded["question_data"]["options"][3] = "3.6 s"                  # option changed after the solve
    assert "changed after the blind solve" in bc.promotion_block(reworded, agree)
    disagree = {"blind_check": bc.judge(q, order, "ABCD"[order.index(2)])}
    assert "a reviewer must decide" in bc.promotion_block(q, disagree)
    disagree["blind_check"]["reviewer_approved_at"] = "2026-10-17T10:00:00"
    assert "a reviewer must decide" in bc.promotion_block(q, disagree)      # an override names its reviewer
    disagree["blind_check"]["reviewer"] = "owner"
    assert bc.promotion_block(q, disagree) is None
    assert bc.promotion_block({"question_type": "theory", "question_data": {}}, {}) is None


# The database recomputes this hash (SQL public.question_content_sha256, SadhanaPath migration
# 20261020090000); the same vectors are asserted in example/tests/sql/key_confirmation.sql.
SHA_VECTORS = [
 [
  {
   "question_type": "mcq",
   "question_text": "What is 2 + 2?",
   "correct_answer": "4",
   "question_data": {
    "options": [
     "3",
     "4",
     "5",
     "22"
    ],
    "correct_answer": "4"
   }
  },
  "b22cb71bd7e78584f6e8b74a1943363f49c3194eb46916ec4fd8f85467a20db7"
 ],
 [
  {
   "question_type": "mcq",
   "question_text": "Find  $\\frac{1}{2}$\n of\t10 — in kg ",
   "correct_answer": "$5\\text{ kg}$",
   "question_data": {
    "options": [
     "μ",
     "$5\\text{ kg}$",
     "５ kg",
     "Ä  b"
    ],
    "correct_answer": "$5\\text{ kg}$"
   }
  },
  "f340948ce66f2a0bf620f04a4bbd0068f606eb211b7f1a37ae0921429387883a"
 ],
 [
  {
   "question_type": "tof",
   "question_text": "Light behaves as a wave.",
   "correct_answer": "TRUE",
   "question_data": {}
  },
  "b6cc1140868c6b11ed0594cf4fae5ce1c419cf29920678a5930e273f02f1d71a"
 ]
]


@pytest.mark.parametrize("row, expected", SHA_VECTORS)
def test_content_hash_matches_the_database(row, expected):
    assert bc.db_content_sha256(row) == expected


def test_content_hash_ignores_option_order_and_whitespace_but_not_content():
    row = {"question_type": "mcq", "question_text": "What is 2 + 2?", "question_data": {"options": ["3", "4", "5", "22"], "correct_answer": "4"}}
    same = {"question_type": "mcq", "question_text": " What  is 2 + 2?", "question_data": {"options": ["22", " 4", "5", "3"], "correct_answer": "4"}}
    rekeyed = copy.deepcopy(row); rekeyed["question_data"]["correct_answer"] = "5"
    reworded = copy.deepcopy(row); reworded["question_data"]["options"][3] = "2 2"
    assert bc.db_content_sha256(row) == bc.db_content_sha256(same)
    assert len({bc.db_content_sha256(x) for x in (row, rekeyed, reworded)}) == 3


# --------------------------------------------------------------------------- fakes

class Query:
    def __init__(self, db, table):
        self.db, self.table, self.filters, self.op, self.payload = db, table, [], "select", None

    def select(self, *_):
        return self

    def in_(self, col, values):
        self.filters.append((col, set(map(str, values))))
        return self

    def eq(self, col, value):
        self.filters.append((col, {str(value)}))
        return self

    def update(self, payload):
        self.op, self.payload = "update", payload
        return self

    def insert(self, payload):
        self.op, self.payload = "insert", payload
        return self

    def delete(self):
        self.op = "delete"
        return self

    def upsert(self, payload):
        self.op = "noop"
        return self

    def execute(self):
        rows = self.db.setdefault(self.table, [])
        if self.op == "insert":
            new = [dict(p, id=f"prod-{len(rows) + i + 1}") for i, p in enumerate(
                self.payload if isinstance(self.payload, list) else [self.payload])]
            rows.extend(new)
            return types.SimpleNamespace(data=new)
        hits = [r for r in rows if all(str(r.get(c)) in v for c, v in self.filters)]
        if self.op == "update":
            for r in hits:
                r.update(self.payload)
        if self.op == "delete":
            self.db[self.table] = [r for r in rows if r not in hits]
        return types.SimpleNamespace(data=[dict(r) for r in hits])


class Supabase:
    def __init__(self, staged, validator=None):
        self.db = {"staged_questions": staged, "questions": []}
        self.validator = validator or (lambda args: [])
        self.rpc_calls = []

    def table(self, name):
        return Query(self.db, name)

    def rpc(self, name, args):
        self.rpc_calls.append((name, args))
        result = self.validator(args)
        if isinstance(result, Exception):
            raise result
        return types.SimpleNamespace(execute=lambda: types.SimpleNamespace(data=result))


class Solver:
    """Answers each question with the letter of its true option, ``truth`` = {stem fragment: option text}."""

    def __init__(self, truth):
        self.truth, self.calls = truth, []
        self.chat = types.SimpleNamespace(completions=types.SimpleNamespace(create=self.create))

    def create(self, **kwargs):
        self.calls.append(kwargs)
        prompt = kwargs["messages"][1]["content"]
        results = []
        for n, block in enumerate(prompt.split("### ")[1:], 1):
            answer = next((a for stem, a in self.truth.items() if stem in block), None)
            letter = next((ln[0] for ln in block.splitlines() if ln[1:3] == ") " and ln[3:] == answer), "none")
            results.append({"id": f"Q{n}", "answer": letter, "why": "" if letter != "none" else "cannot tell"})
        content = __import__("json").dumps({"results": results})
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=types.SimpleNamespace(content=content))], usage=None)


def staged(sid, q):
    return {"id": sid, "verified": True, "question_data": q, "session_id": "gen_synthetic",
            "verification_data": {"needs_human_review": False, "history": []}}


# --------------------------------------------------------------------------- end to end

def test_blind_check_holds_an_intentionally_wrong_key(monkeypatch):
    rows = [staged(OK, mcq(FLIGHT, "2 s")), staged(WRONG, mcq(FLIGHT, "4 s", "Same throw. Time to reach the top is"))]
    # True answers: 2 s for flight; 1 s for time to the top, which the wrong key does not name.
    sb, solver = Supabase(rows), Solver({"time of flight": "2 s", "reach the top": "1 s"})
    monkeypatch.setattr("backend.services.model_registry.get_task_model", lambda task, explicit=None: explicit or "solver-x")
    out = bc.run_blind_check([OK, WRONG], model="deepseek-v4-flash", client=solver, client_sb=sb)
    assert out["agree"] == 1 and out["disagree"] == 1
    sent = solver.calls[0]["messages"][1]["content"]
    assert "2u sin" not in sent and "Claimed" not in sent                # nothing that gives the key away
    by_id = {r["id"]: r for r in sb.db["staged_questions"]}
    assert by_id[OK]["verification_data"]["blind_check"]["agrees"] is True and by_id[OK]["verified"] is True
    held = by_id[WRONG]
    assert held["verified"] is False and held["verification_data"]["needs_human_review"] is True
    assert held["verification_data"]["blind_check"]["answer"] == "1 s"


def _promote(monkeypatch, rows, validator=None):
    sb = Supabase(rows, validator)
    monkeypatch.setattr(vbs, "get_supabase_client", lambda: sb)
    monkeypatch.setattr(vbs, "_resolve_promotion_subtopics", lambda outer, cache: ("sub-1", []))
    monkeypatch.setattr(vbs, "_link_question_subtopics", lambda *a, **k: None)
    return sb, vbs.promote_verified_questions([r["id"] for r in rows])


def _with_blind(sid, q, truth):
    row = staged(sid, q)
    _, order = bc.render(q, "Q1", sid)
    letter = next(("ABCDEFGH"[pos] for pos, i in enumerate(order) if q["question_data"]["options"][i] == truth), "none")
    row["verification_data"]["blind_check"] = bc.judge(q, order, letter)
    return row


def test_promotion_publishes_only_checked_valid_questions(monkeypatch):
    rows = [
        _with_blind(OK, mcq(FLIGHT, "2 s"), "2 s"),                                          # good
        staged(WRONG, mcq(FLIGHT, "4 s")),                                                 # never blind-checked
        _with_blind(TAB, mcq(["$1\text{ s}$", "2 s", "4 s", "8 s"], "2 s"), "2 s"),        # corrupted LaTeX
        _with_blind(BRACE, mcq(["1 s", "2 s", "4 s", "8 s"], "8 s"), "2 s"),              # solver disagrees
    ]
    sb, result = _promote(monkeypatch, rows)
    assert result["promoted_count"] == 1
    [published] = sb.db["questions"]
    data = published["question_data"]
    assert sorted(data["options"]) == sorted(FLIGHT) and data["correct_answer"] == "2 s" == published["correct_answer"]
    assert data["correct_answer_format"] == data["top_level_correct_answer_format"] == "text"
    assert "correct_option_index" not in published
    errors = {f.get("staged_id") or f.get("id"): f["error"] for f in result["failures"]}
    assert "not verified for this answer key" in errors[WRONG]
    assert "[MARKUP] control character" in errors[TAB]
    assert "a reviewer must decide" in errors[BRACE]
    assert {r["id"] for r in sb.db["staged_questions"]} == {WRONG, TAB, BRACE}   # stay in staging
    # The database check ran on the exact row that was inserted.
    [(name, args)] = sb.rpc_calls
    assert name == "question_content_issues" and args["p_question_data"] == data


def test_promotion_ties_the_blind_check_to_the_published_content_and_records_overrides(monkeypatch):
    agreed = _with_blind(OK, mcq(FLIGHT, "2 s"), "2 s")
    overridden = _with_blind(WRONG, mcq(FLIGHT, "4 s", "Same throw. Time to reach the top is"), "1 s")
    overridden["verification_data"]["blind_check"].update(reviewer="owner", reviewer_approved_at="2026-10-17T10:00:00",
                                                          reviewer_note="variant with a different launch angle")
    sb, result = _promote(monkeypatch, [agreed, overridden])
    assert result["promoted_count"] == 2 and result["needs_approval"] == []
    for published in sb.db["questions"]:
        check = published["verification_data"]["blind_check"]
        assert check["content_sha256"] == bc.db_content_sha256(published)          # what the database recomputes
    approvals = [args for name, args in sb.rpc_calls if name == "approve_question_key"]
    assert len(approvals) == 1 and approvals[0]["p_reviewer"] == "owner"
    assert approvals[0]["p_question_id"] == sb.db["questions"][1]["id"] and "different launch angle" in approvals[0]["p_reason"]
    # If the database refuses the override, the row stays held and the result says so.
    def validator(args):
        return RuntimeError("permission denied for function approve_question_key") if "p_reviewer" in args else []
    sb, result = _promote(monkeypatch, [copy.deepcopy(overridden)], validator=validator)
    assert result["promoted_count"] == 1 and "held for review" in result["needs_approval"][0]["error"]


def test_promotion_obeys_the_database_check_and_fails_closed(monkeypatch):
    row = _with_blind(OK, mcq(FLIGHT, "2 s"), "2 s")
    sb, result = _promote(monkeypatch, [copy.deepcopy(row)], validator=lambda args: ["key_not_one_option"])
    assert result["promoted_count"] == 0 and "key_not_one_option" in result["failures"][0]["error"]
    sb, result = _promote(monkeypatch, [copy.deepcopy(row)], validator=lambda args: RuntimeError("function does not exist"))
    assert result["promoted_count"] == 0 and "publication check unavailable" in result["failures"][0]["error"]
    assert sb.db["questions"] == []


def test_review_endpoint_keeps_published_key_in_step_and_records_blind_decisions(monkeypatch):
    from fastapi import HTTPException
    from backend.routers import generation as gen
    from backend.routers.generation import UpdateStagedQuestionRequest as Edit

    q = mcq(FLIGHT, "4 s")
    _, order = bc.render(q, "Q1", WRONG)
    row = staged(WRONG, q)
    row["verification_data"]["blind_check"] = bc.judge(q, order, "ABCD"[order.index(1)])   # solver says 2 s
    sb = Supabase([row])
    saved = {}
    monkeypatch.setattr(gen, "get_supabase_client", lambda: sb)
    monkeypatch.setattr(gen, "update_staged_question", lambda staged_id, **kw: saved.update(kw) or True)
    labelled = [{"label": "ABCD"[i], "text": t} for i, t in enumerate(FLIGHT)]

    # A reviewer fixes the key with the letter: the copy that gets published follows.
    gen.api_update_staged_question(WRONG, Edit(options=labelled, answer_key="B"))
    assert saved["question_data"]["question_data"]["correct_answer"] == "2 s"
    with pytest.raises(HTTPException) as err:
        gen.api_update_staged_question(WRONG, Edit(options=labelled, answer_key="9 s"))
    assert err.value.status_code == 400

    # A plain (or bulk) approval never overrides the disagreement.
    sb.db["staged_questions"][0]["question_data"] = mcq(FLIGHT, "4 s")
    gen.api_update_staged_question(WRONG, Edit(approve=True, review_notes="Approved via Bulk Action"))
    assert "reviewer_approved_at" not in saved["verification_data"]["blind_check"]
    assert "a reviewer must decide" in bc.promotion_block(saved["question_data"], saved["verification_data"])
    # An override needs a named reviewer and a reason, and applies to the version that was solved.
    for bad in (Edit(approve=True, override_blind_check=True, review_notes="checked"),
                Edit(approve=True, override_blind_check=True, reviewed_by="owner")):
        with pytest.raises(HTTPException) as err:
            gen.api_update_staged_question(WRONG, bad)
        assert err.value.status_code == 400
    gen.api_update_staged_question(WRONG, Edit(approve=True, override_blind_check=True, reviewed_by="owner",
                                               review_notes="checked: 4 s is right for this variant"))
    decided = saved["verification_data"]["key_review"]
    assert decided["reviewer"] == "owner" and decided["approved_at"]
    assert bc.promotion_block(saved["question_data"], saved["verification_data"]) is None
    # The decision applies to the version the reviewer saw: an edit afterwards voids it.
    edited = copy.deepcopy(saved["question_data"])
    edited["question_data"]["correct_answer"] = "1 s"
    assert bc.promotion_block(edited, saved["verification_data"]) is not None


def test_wizard_export_writes_one_text_key_and_single_backslashes(monkeypatch):
    from backend.services import supabase_service as ss
    sb = Supabase([])
    monkeypatch.setattr(ss, "get_supabase_client", lambda *a, **k: sb)
    labelled = [{"label": "A", "text": "$\\frac{1}{2}$ s"}, {"label": "B", "text": "1 s"}, {"label": "C", "text": "2 s"}]
    ss.insert_questions([{"question_type": "mcq", "question_text": "Find $\\frac{t}{2}$", "options": labelled, "answer_key": "C"}], "wizard")
    [row] = sb.db["questions"]
    assert row["correct_answer"] == row["question_data"]["correct_answer"] == "2 s"        # not "C" beside the text
    assert row["question_data"]["top_level_correct_answer_format"] == "text"
    assert row["question_text"] == "Find $\\frac{t}{2}$" and markup_issues(row["question_data"]["options"][0]) == []
    with pytest.raises(ValueError):
        ss.insert_questions([{"question_type": "mcq", "question_text": "Find t", "options": labelled, "answer_key": "E"}], "wizard")


# --------------------------------------------------------------------------- existing verification as the gate

def _auditor_pass(sid, q, derived):
    """A staged row after the existing auditor's verdict was applied (no blind check, no extra model)."""
    row = staged(sid, q)
    vbs.record_key_verification(row["verification_data"], q, True, derived)
    return row


def test_derived_answer_must_name_the_key():
    q = mcq(FLIGHT, "2 s")
    assert bc.derived_matches_key(q, "B") and bc.derived_matches_key(q, "(B)") and bc.derived_matches_key(q, "B) 2 s")
    assert bc.derived_matches_key(q, "2 s")
    assert not bc.derived_matches_key(q, "C") and not bc.derived_matches_key(q, "4 s") and not bc.derived_matches_key(q, "")
    assert not bc.derived_matches_key(q, "Z") and not bc.derived_matches_key(q, "E")        # outside the options
    tricky = mcq(["A force of 2 N", "B is larger", "neither", "both"], "B is larger")
    assert bc.derived_matches_key(tricky, "B is larger") and not bc.derived_matches_key(tricky, "A force of 2 N")
    tof = {"question_type": "tof", "question_text": "Range peaks at 45 degrees.", "question_data": {"correct_answer": "True"}}
    assert bc.derived_matches_key(tof, "True") and bc.derived_matches_key(tof, "true.") and not bc.derived_matches_key(tof, "False")


def test_existing_verification_pass_allows_publication_without_any_blind_solve(monkeypatch):
    def no_model(*a, **k):
        raise AssertionError("a model was called")
    monkeypatch.setattr("backend.services.llm_providers.get_chat_client", no_model)          # no DeepSeek or any other call
    monkeypatch.setattr(bc, "run_blind_check", no_model)
    row = _auditor_pass(OK, mcq(FLIGHT, "2 s"), "B")
    assert "blind_check" not in row["verification_data"]
    sb, result = _promote(monkeypatch, [row])
    assert result["promoted_count"] == 1 and result["failures"] == []
    [published] = sb.db["questions"]
    kv = published["verification_data"]["key_verification"]
    assert kv["content_sha256"] == bc.db_content_sha256(published)       # what the database recomputes
    assert not [c for c in sb.rpc_calls if c[0] == "approve_question_key"]


def test_failed_missing_or_contradicting_verification_blocks_publication(monkeypatch):
    failed = staged(OK, mcq(FLIGHT, "2 s"))
    vbs.record_key_verification(failed["verification_data"], failed["question_data"], False, "B")   # auditor said no
    missing = staged(WRONG, mcq(FLIGHT, "4 s"))
    contradicts = _auditor_pass(TAB, mcq(FLIGHT, "4 s", "Same throw. Time to reach the top is"), "A")  # derived 1 s, key 4 s
    unreadable = _auditor_pass(BRACE, mcq(FLIGHT, "2 s", "Time of flight again"), "")
    sb, result = _promote(monkeypatch, [failed, missing, contradicts, unreadable])
    assert result["promoted_count"] == 0 and sb.db["questions"] == []
    errors = {f.get("staged_id") or f.get("id"): f["error"] for f in result["failures"]}
    assert "not verified" in errors[OK] and "not verified" in errors[WRONG]
    assert "a reviewer must decide" in errors[TAB] and "a reviewer must decide" in errors[BRACE]


def test_verification_does_not_survive_an_edit_or_a_forged_record(monkeypatch):
    q = mcq(FLIGHT, "2 s")
    row = _auditor_pass(OK, q, "B")
    assert bc.promotion_block(q, row["verification_data"]) is None
    for edit in (lambda e: e["question_data"].__setitem__("correct_answer", "4 s"),               # key changed after the verdict
                 lambda e: e["question_data"]["options"].__setitem__(3, "3.6 s"),                  # option changed
                 lambda e: e.__setitem__("question_text", "A different question")):
        edited = copy.deepcopy(q)
        edit(edited)
        assert "changed after verification" in bc.promotion_block(edited, row["verification_data"])
    forged = {"key_verification": {"passed": True, "derived_matches_key": True, "derived_answer": "B"}}   # no fingerprint
    assert bc.promotion_block(q, forged) is not None
    wrong_key = mcq(FLIGHT, "4 s")
    lying = {"key_verification": bc.verification_record(wrong_key, "B")}      # says the key matches; B is 2 s, the key 4 s
    assert lying["key_verification"]["derived_matches_key"] is False and bc.promotion_block(wrong_key, lying) is not None
    lying["key_verification"]["derived_matches_key"] = True                    # tampered flag: recomputed locally, still blocked
    assert bc.promotion_block(wrong_key, lying) is not None


def test_verdict_application_records_and_clears_the_evidence():
    q = mcq(FLIGHT, "2 s")
    vdata = vbs.apply_verification_result(None, True, "Verified.", "B")
    vbs.record_key_verification(vdata, q, True, "B")
    assert vdata["key_verification"]["derived_matches_key"] is True and vdata["key_verification"]["fingerprint"] == bc.content_fingerprint(q)
    vdata["key_review"] = {"reviewer": "owner"}
    vbs.record_key_verification(vdata, q, False, "C")                           # a later failed audit withdraws everything
    assert "key_verification" not in vdata and "key_review" not in vdata
    theory = {"question_type": "theory", "question_text": "Explain.", "question_data": {}}
    vbs.record_key_verification(vdata, theory, True, "")
    assert "key_verification" not in vdata                                      # only auto-graded types are gated


def test_reviewer_decision_publishes_a_key_the_pipeline_did_not_confirm(monkeypatch):
    from backend.routers import generation as gen
    from backend.routers.generation import UpdateStagedQuestionRequest as Edit
    from fastapi import HTTPException

    q = mcq(FLIGHT, "4 s", "Same throw. Time to reach the top is")
    row = _auditor_pass(WRONG, q, "A")                                          # auditor derived 1 s: contradicts the key
    sb, saved = Supabase([row]), {}
    monkeypatch.setattr(gen, "get_supabase_client", lambda: sb)
    monkeypatch.setattr(gen, "update_staged_question", lambda staged_id, **kw: saved.update(kw) or True)
    gen.api_update_staged_question(WRONG, Edit(approve=True, review_notes="Approved via Bulk Action"))   # plain approval
    assert "a reviewer must decide" in bc.promotion_block(saved["question_data"], saved["verification_data"])
    for bad in (Edit(approve=True, override_key_check=True, review_notes="checked"), Edit(approve=True, override_key_check=True, reviewed_by="owner")):
        with pytest.raises(HTTPException) as err:
            gen.api_update_staged_question(WRONG, bad)
        assert err.value.status_code == 400
    gen.api_update_staged_question(WRONG, Edit(approve=True, override_key_check=True, reviewed_by="owner", review_notes="variant: 4 s is right"))
    assert bc.promotion_block(saved["question_data"], saved["verification_data"]) is None
    sb2, result = _promote(monkeypatch, [{**row, "question_data": saved["question_data"], "verification_data": saved["verification_data"]}])
    assert result["promoted_count"] == 1
    [approval] = [a for n, a in sb2.rpc_calls if n == "approve_question_key"]       # recorded in the database by name
    assert approval["p_reviewer"] == "owner" and "4 s is right" in approval["p_reason"]
    # An edit after the decision voids it.
    edited = copy.deepcopy(saved["question_data"])
    edited["question_data"]["correct_answer"] = "2 s"
    assert bc.promotion_block(edited, saved["verification_data"]) is not None
    # A key the pipeline already confirmed needs no override.
    good = _auditor_pass(OK, mcq(FLIGHT, "2 s"), "B")
    sb.db["staged_questions"] = [good]
    with pytest.raises(HTTPException) as err:
        gen.api_update_staged_question(OK, Edit(approve=True, override_key_check=True, reviewed_by="owner", review_notes="x"))
    assert "already confirmed" in err.value.detail
