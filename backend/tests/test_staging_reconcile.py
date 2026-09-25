from backend.services import staging_reconcile as sr


class FakeQuery:
    def __init__(self, db, table):
        self.db, self.table, self.filters, self.op, self.window = db, table, [], "select", None

    def select(self, *_):
        return self

    def order(self, *_):
        return self

    def delete(self):
        self.op = "delete"
        return self

    def in_(self, col, values):
        self.filters.append((col, set(map(str, values))))
        return self

    def range(self, start, end):
        self.window = (start, end + 1)
        return self

    def execute(self):
        rows = [r for r in self.db[self.table] if all(str(r.get(c)) in v for c, v in self.filters)]
        if self.op == "delete":
            self.db[self.table] = [r for r in self.db[self.table] if r not in rows]
        elif self.window:
            rows = rows[self.window[0]:self.window[1]]
        return type("Res", (), {"data": rows})()


class FakeClient:
    def __init__(self, db):
        self.db = db

    def table(self, name):
        return FakeQuery(self.db, name)


def _staged(i, text, verified=True, **vdata):
    return {"id": f"s{i}", "session_id": "sess1", "question_number": i, "verified": verified,
            "verification_data": vdata, "question_data": {"question_text": text}}


def _db():
    return {
        "staged_questions": [
            _staged(1, "What is  inertia?", promoted_to_production=True),  # promoted, whitespace differs
            _staged(2, "Define force."),                                    # promoted, no marker
            _staged(3, "Define momentum."),                                 # verified, not promoted
            _staged(4, "Define work.", verified=False),                     # failed
            _staged(5, "Define power.", verified=None),                     # unverified
            _staged(6, "Define energy.", promoted_to_production=True),      # marker but missing
            _staged(7, "Define speed.", needs_human_review=True),
        ],
        "questions": [
            {"id": "p1", "batch": "sess1", "question_text": "What is inertia?"},
            {"id": "p2", "batch": "sess1", "question_text": "Define force."},
            {"id": "p9", "batch": "other", "question_text": "Define momentum."},  # other session: no match
        ],
    }


def _setup(monkeypatch, db):
    client = FakeClient(db)
    monkeypatch.setattr(sr, "get_supabase_client", lambda: client)

    def fake_promote(question_ids):
        promoted = []
        for qid in question_ids:
            row = next(r for r in db["staged_questions"] if r["id"] == qid)
            pid = "new-" + qid
            db["questions"].append({"id": pid, "batch": row["session_id"], "question_text": row["question_data"]["question_text"]})
            db["staged_questions"].remove(row)
            promoted.append({"id": qid, "production_id": pid})
        return {"promoted_questions": promoted, "failures": []}

    monkeypatch.setattr(sr, "promote_verified_questions", fake_promote)


def test_dry_run_classifies_and_changes_nothing(monkeypatch):
    db = _db()
    _setup(monkeypatch, db)
    result = sr.reconcile_staging(apply=False)
    assert result["before"]["counts"] == {
        "in_production": 2, "eligible_to_promote": 1, "failed_verification": 1,
        "unverified": 1, "marked_promoted_but_missing": 1, "needs_human_review": 1,
    }
    assert len(db["staged_questions"]) == 7
    assert "dry run" in sr.format_report(result)


def test_apply_deletes_duplicates_promotes_rest_and_keeps_unready(monkeypatch):
    db = _db()
    _setup(monkeypatch, db)
    result = sr.reconcile_staging(apply=True)
    assert result["deleted_already_in_production"] == 2
    assert result["promotion"]["confirmed_in_production"] == 1
    assert sorted(r["id"] for r in db["staged_questions"]) == ["s4", "s5", "s6", "s7"]
    assert result["remaining_already_in_production"] == 0
    assert "AFTER: 4 staged row(s)" in sr.format_report(result)
