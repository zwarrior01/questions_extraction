import json

from backend.services import verification_batch_service as vbs

ID_A = "aaaaaaaa-0000-4000-8000-000000000001"
ID_B = "bbbbbbbb-0000-4000-8000-000000000002"
ID_C = "cccccccc-0000-4000-8000-000000000003"


def _mcq(text="A body moves with uniform velocity. Its acceleration is"):
    return {
        "question_type": "mcq",
        "question_text": text,
        "question_data": {"options": ["zero", "constant", "increasing", "decreasing"], "correct_answer": "zero"},
        "options": [{"label": "A", "text": "zero"}],
        "required_keywords": ["should_not_be_sent"],
        "section_label": "Section B",
        "explanation": {"summary": "Uniform velocity means no change.", "steps": [{"step_number": 1, "title": "t", "text": "a = dv/dt = 0"}]},
    }


class FakeQuery:
    def __init__(self, db, table):
        self.db, self.table, self.filters, self.payload, self.op = db, table, [], None, "select"

    def select(self, *_):
        self.op = "select"
        return self

    def update(self, payload):
        self.op, self.payload = "update", payload
        return self

    def in_(self, col, values):
        self.filters.append((col, set(map(str, values))))
        return self

    def eq(self, col, value):
        self.filters.append((col, {str(value)}))
        return self

    def is_(self, col, value):
        self.filters.append((col, {"None"} if value == "null" else {str(value)}))
        return self

    def upsert(self, payload):
        rows = self.db.setdefault(self.table, [])
        rows[:] = [r for r in rows if r.get("session_id") != payload.get("session_id")] + [dict(payload)]
        self.op = "noop"
        return self

    def _match(self, row):
        return all(str(row.get(c)) in vals for c, vals in self.filters)

    def execute(self):
        rows = [r for r in self.db.setdefault(self.table, []) if self._match(r)]
        if self.op == "update":
            for r in rows:
                r.update(self.payload)
        return type("Res", (), {"data": [dict(r) for r in rows]})()


class FakeSupabase:
    def __init__(self, rows):
        self.db = {"staged_questions": rows}

    def table(self, name):
        return FakeQuery(self.db, name)


def test_render_is_compact_and_drops_metadata():
    text = vbs.render_question_for_verifier(_mcq(), "Q1")
    assert "A) zero" in text and "Claimed: A" in text
    assert "should_not_be_sent" not in text and "Section B" not in text
    assert "{" not in text  # plain text, not JSON


def test_official_key_marker_for_exemplar():
    q = _mcq()
    q["source_kind"] = "ncert_exemplar"
    assert "Claimed (official key): A" in vbs.render_question_for_verifier(q, "Q1")


def test_grouping_amortizes_system_prompt():
    rows = [{"id": f"id{i}", "question_data": _mcq()} for i in range(10)]
    lines, groups = vbs.build_batch_request_lines(rows, group_size=4)
    assert len(lines) == 3
    assert groups["g0"] == ["id0", "id1", "id2", "id3"] and groups["g2"] == ["id8", "id9"]
    req = json.loads(lines[0])
    assert req["key"] == "g0"
    assert req["request"]["generationConfig"]["responseMimeType"] == "application/json"
    assert "systemInstruction" in req["request"]
    assert "scratchpad" not in lines[0].lower()


def test_parse_group_verdicts_maps_labels_and_ignores_junk():
    raw = json.dumps([
        {"id": "Q2", "ok": False, "ans": "B", "cat": ["WRONG_ANSWER"], "fix": "Answer should be B."},
        {"id": "Q1", "ok": True, "ans": "A", "cat": [], "fix": ""},
        {"id": "Q9", "ok": True, "ans": "", "cat": [], "fix": ""},
    ])
    v = vbs.parse_group_verdicts(raw, [ID_A, ID_B])
    assert v[ID_A]["verified"] is True
    assert v[ID_B]["verified"] is False and v[ID_B]["categories"] == ["WRONG_ANSWER"]
    assert "[WRONG_ANSWER]" in vbs.format_verdict_remarks(v[ID_B])
    assert vbs.parse_group_verdicts("not json at all", [ID_A]) == {}


def test_pass_preserves_history_and_failures_cap_to_human_review():
    v = vbs.apply_verification_result(None, False, "[X] bad", "B")
    assert v["regeneration_attempts"] == 1 and not v["needs_human_review"]
    v = vbs.apply_verification_result(v, False, "[X] still bad", "B")
    assert v["regeneration_attempts"] == 2 and v["needs_human_review"]
    passed = vbs.apply_verification_result({"history": [{"status": "failed"}], "regeneration_attempts": 1}, True, "ok", "A")
    assert passed["status"] == "passed" and passed["regeneration_attempts"] == 1
    assert len(passed["history"]) == 2


def test_process_batch_output_applies_and_releases():
    batch = "batches/xyz"
    rows = [
        {"id": qid, "verification_batch_id": batch, "verified": None, "question_data": _mcq(), "verification_data": None}
        for qid in (ID_A, ID_B, ID_C)
    ]
    sb = FakeSupabase(rows)
    sdata = {"groups": {"g0": [ID_A, ID_B, ID_C]}, "question_ids": [ID_A, ID_B, ID_C]}
    verdict_text = json.dumps([
        {"id": "Q1", "ok": True, "ans": "A", "cat": [], "fix": ""},
        {"id": "Q2", "ok": False, "ans": "C", "cat": ["SCIENTIFIC_FLAW"], "fix": "Fix units."},
    ])
    items = [{"key": "g0", "response": {
        "candidates": [{"content": {"parts": [{"text": "thinking...", "thought": True}, {"text": verdict_text}]}}],
        "usageMetadata": {"promptTokenCount": 900, "candidatesTokenCount": 120, "thoughtsTokenCount": 300, "totalTokenCount": 1320},
    }}]
    stats = vbs.process_batch_output(sb, batch, sdata, items)
    assert (stats["passed"], stats["failed"], stats["released"]) == (1, 1, 1)
    assert stats["output_tokens"] == 420 and stats["total_tokens"] == 1320
    by_id = {r["id"]: r for r in sb.db["staged_questions"]}
    assert by_id[ID_A]["verified"] is True and by_id[ID_A]["verification_batch_id"] is None
    assert by_id[ID_B]["verified"] is False and "[SCIENTIFIC_FLAW]" in by_id[ID_B]["verification_data"]["remarks"]
    assert by_id[ID_C]["verified"] is None and by_id[ID_C]["verification_batch_id"] is None


def test_legacy_single_question_output_still_parses():
    batch = "batches/old"
    rows = [{"id": ID_A, "verification_batch_id": batch, "verified": None, "question_data": _mcq(), "verification_data": None}]
    sb = FakeSupabase(rows)
    legacy_text = '<scratchpad>solve...</scratchpad>\n{"verified": false, "derived_answer": "B", "remarks": "[SCIENTIFIC_FLAW] wrong"}'
    items = [{"custom_id": ID_A, "response": {"candidates": [{"content": {"parts": [{"text": legacy_text}]}}]}}]
    stats = vbs.process_batch_output(sb, batch, {"question_ids": [ID_A]}, items)
    assert stats["failed"] == 1


def test_verdict_text_is_capped_to_ten_words():
    raw = json.dumps([{"id": "Q1", "ok": False, "ans": "the answer is definitely option B here",
                       "cat": ["WRONG_ANSWER"], "fix": " ".join(["word"] * 30)}])
    v = vbs.parse_group_verdicts(raw, [ID_A])[ID_A]
    assert len(v["fix"].split()) == 10 and len(v["derived_answer"].split()) == 6
    assert vbs.format_verdict_remarks({"verified": True, "derived_answer": "A"}) == "Verified."
    assert "max 10 words" in vbs.build_verifier_system_prompt()


def test_latex_only_failures_count_as_pass_and_figure_is_described():
    raw = json.dumps([
        {"id": "Q1", "ok": False, "ans": "A", "cat": ["LATEX_ERROR"], "fix": "Wrap x^2 in delimiters"},
        {"id": "Q2", "ok": False, "ans": "C", "cat": ["LATEX_ERROR", "WRONG_ANSWER"], "fix": "Answer is C"},
    ])
    v = vbs.parse_group_verdicts(raw, [ID_A, ID_B])
    assert v[ID_A]["verified"] is True
    assert v[ID_B]["verified"] is False and v[ID_B]["categories"] == ["WRONG_ANSWER"]
    assert "LATEX" not in vbs.build_verifier_system_prompt().split("IGNORE ALL FORMATTING")[0]
    q = _mcq()
    q.update(has_figure=True, figure_description="velocity-time graph")
    assert "Figure: velocity-time graph" in vbs.render_question_for_verifier(q, "Q1")


# ---------------------------------------------------------------------------
# Provider-agnostic verification
# ---------------------------------------------------------------------------

def test_provider_for_model():
    from backend.services.llm_providers import provider_for_model
    assert provider_for_model("muse-spark-1.3-contributor") == "meta"
    assert provider_for_model("deepseek-v4-flash") == "deepseek"
    assert provider_for_model("gpt-5-mini") == "openai"
    assert provider_for_model("gemini-3.6-flash") == "gemini"


def test_chat_requests_group_and_json_mode():
    rows = [{"id": f"id{i}", "question_data": _mcq()} for i in range(5)]
    reqs, groups = vbs.build_chat_requests(rows, "deepseek", group_size=4)
    assert [k for k, _ in reqs] == ["g0", "g1"] and groups["g1"] == ["id4"]
    assert '{"results": [...]}' in reqs[0][1][0]["content"]
    meta_reqs, _ = vbs.build_chat_requests(rows, "meta", group_size=4)
    assert '"results"' not in meta_reqs[0][1][0]["content"]  # Muse has no JSON mode: plain array
    assert "response_format" not in vbs._chat_create_kwargs("meta", "muse-spark-1.3-contributor", [])
    assert "temperature" not in vbs._chat_create_kwargs("openai", "gpt-5-mini", [])


def _chat_resp(text, prompt=500, completion=80):
    from types import SimpleNamespace as NS
    return NS(choices=[NS(message=NS(content=text))],
              usage=NS(prompt_tokens=prompt, completion_tokens=completion, total_tokens=prompt + completion))


def test_direct_mode_verifies_in_background(monkeypatch):
    from unittest.mock import MagicMock
    rows = [{"id": qid, "verification_batch_id": None, "verified": None, "question_data": _mcq(),
             "verification_data": None, "session_id": "s1"} for qid in (ID_A, ID_B)]
    sb = FakeSupabase(rows)
    client = MagicMock()
    client.chat.completions.create.return_value = _chat_resp(json.dumps({"results": [
        {"id": "Q1", "ok": True, "ans": "A", "cat": [], "fix": ""},
        {"id": "Q2", "ok": False, "ans": "B", "cat": ["WRONG_ANSWER"], "fix": "Answer is B"},
    ]}))
    monkeypatch.setattr(vbs, "get_supabase_client", lambda: sb)
    monkeypatch.setattr("backend.services.llm_providers.get_chat_client", lambda provider, key=None: client)
    monkeypatch.setattr(vbs, "_log_batch_usage", lambda *a, **k: None)

    res = vbs.submit_verification_batch(model_name="deepseek-v4-flash")
    assert res["status"] == "submitted" and res["mode"] == "direct_v1" and res["provider"] == "deepseek"
    worker = vbs._DIRECT_JOBS.get(res["batch_id"])
    if worker:
        worker.join(5)

    by_id = {r["id"]: r for r in sb.db["staged_questions"]}
    assert by_id[ID_A]["verified"] is True and by_id[ID_A]["verification_batch_id"] is None
    assert by_id[ID_B]["verified"] is False
    sess = sb.db["staged_sessions"][0]["session_data"]
    assert sess["status"] == "completed" and sess["token_usage"]["total_tokens"] == 580
    assert client.chat.completions.create.call_args.kwargs["model"] == "deepseek-v4-flash"


def test_interrupted_direct_job_is_released_on_poll(monkeypatch):
    batch = "direct-dead"
    sb = FakeSupabase([{"id": ID_A, "verification_batch_id": batch, "verified": None, "question_data": _mcq()}])
    sb.db["staged_sessions"] = [{"session_id": f"batch_{batch}", "session_data": {
        "batch_id": batch, "status": "running", "format": "direct_v1", "provider": "meta", "question_ids": [ID_A]}}]
    monkeypatch.setattr(vbs, "get_supabase_client", lambda: sb)
    out = vbs.poll_and_process_batches()
    assert out[0]["status"] == "failed"
    assert sb.db["staged_questions"][0]["verification_batch_id"] is None


def test_openai_batch_output_applies():
    batch = "batch_abc"
    sb = FakeSupabase([{"id": ID_A, "verification_batch_id": batch, "verified": None, "question_data": _mcq(),
                        "verification_data": None}])
    items = [{"custom_id": "g0", "response": {"status_code": 200, "body": {
        "choices": [{"message": {"content": json.dumps({"results": [{"id": "Q1", "ok": True, "ans": "A", "cat": [], "fix": ""}]})}}],
        "usage": {"prompt_tokens": 400, "completion_tokens": 50, "total_tokens": 450}}}}]
    stats = vbs.process_openai_batch_output(sb, batch, {"groups": {"g0": [ID_A]}, "question_ids": [ID_A]}, items)
    assert stats["passed"] == 1 and stats["total_tokens"] == 450
