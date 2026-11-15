"""Worked and wordless solutions share question_solutions (kind column); reads and writes stay per kind, and keep
working on a table that does not have the kind column yet."""
import pytest
from fastapi.testclient import TestClient

from backend.services import notes_store, solutions_store

WORKED = {"schema_version": "3.2", "question_id": "QSOL_Q001", "computed": {"built_by": "solspec-3.2"}}
WORDLESS = {"id": "physics_x-A1.1", "steps": []}
KEY = "csv:intake_qf_x:physics_x-A1.1"
QID = "00000000-0000-0000-0000-000000000001"


class Table:
    """Just enough of the postgrest builder: eq / like / order / limit filters over a list of rows."""

    def __init__(self, db, has_kind):
        self.db, self.has_kind, self.filters, self.op, self.payload, self.n = db, has_kind, [], "select", None, None
        self.cols, self.desc = "*", False

    def select(self, cols):
        self.cols = cols
        return self

    def update(self, values):
        self.op, self.payload = "update", values
        return self

    def insert(self, row):
        self.op, self.payload = "insert", row
        return self

    def eq(self, col, value):
        self.filters.append((col, value))
        return self

    def order(self, col, desc=False):
        self.order_col, self.desc = col, desc
        return self

    def limit(self, n):
        self.n = n
        return self

    def execute(self):
        cols = [c for c, _ in self.filters] + (self.cols.split(",") if self.op == "select" else [])
        if not self.has_kind and ("kind" in cols or (self.payload and "kind" in self.payload)):
            raise Exception({"message": "column question_solutions.kind does not exist", "code": "42703"})
        if self.op == "insert":
            self.db.append(dict(self.payload))
            return type("R", (), {"data": [self.payload]})
        rows = [r for r in self.db if all(r.get(c) == v for c, v in self.filters)]
        if self.op == "update":
            for r in rows:
                r.update(self.payload)
        if self.desc:
            rows = sorted(rows, key=lambda r: r[self.order_col], reverse=True)
        return type("R", (), {"data": rows[: self.n] if self.n else rows})


@pytest.fixture
def db(monkeypatch):
    state = {"rows": [], "has_kind": True}
    client = type("C", (), {"table": lambda self, name: Table(state["rows"], state["has_kind"])})()
    monkeypatch.setattr(notes_store, "_anon", lambda: client)
    monkeypatch.setattr(notes_store, "_service_client", lambda: client)
    return state


def test_worked_and_wordless_are_published_side_by_side(db):
    solutions_store.save_solution(WORKED, KEY, question_id=QID, publish=True)
    solutions_store.save_solution(WORDLESS, KEY, question_id=QID, publish=True, kind="wordless", plan={"schema": "wsp-1"},
                                  short_id=WORDLESS["id"], schema_version="wsp-1", built_by="wsp-engine-test")
    assert solutions_store.published_solution(QID) == WORKED
    assert solutions_store.published_solution(QID, "wordless") == WORDLESS
    assert [r["status"] for r in db["rows"]] == ["published", "published"]


def test_republishing_one_kind_leaves_the_other_alone(db):
    solutions_store.save_solution(WORKED, KEY, question_id=QID, publish=True)
    solutions_store.save_solution(WORDLESS, KEY, question_id=QID, publish=True, kind="wordless", plan={},
                                  short_id="w", schema_version="wsp-1")
    newer = dict(WORDLESS, steps=[1])
    solutions_store.save_solution(newer, KEY, question_id=QID, publish=True, kind="wordless", plan={},
                                  short_id="w", schema_version="wsp-1")
    assert [(r["kind"], r["version"], r["status"]) for r in db["rows"]] == [
        ("worked", 1, "published"), ("wordless", 1, "superseded"), ("wordless", 2, "published")]
    assert solutions_store.published_solution(QID, "wordless") == newer


def test_a_wordless_row_needs_its_plan(db):
    with pytest.raises(ValueError):
        solutions_store.save_solution(WORDLESS, KEY, publish=True, kind="wordless")


def test_before_the_migration_worked_solutions_still_read_and_save(db):
    db["has_kind"] = False
    solutions_store.save_solution(WORKED, KEY, question_id=QID, publish=True)
    assert "kind" not in db["rows"][0]
    assert solutions_store.published_solution(QID) == WORKED
    with pytest.raises(Exception):
        solutions_store.published_solution(QID, "wordless")
    with pytest.raises(RuntimeError):
        solutions_store.save_solution(WORDLESS, KEY, kind="wordless", plan={}, short_id="w", schema_version="wsp-1")


def test_the_api_serves_each_kind_and_404s_the_missing_one(db):
    from backend.main import app
    solutions_store.save_solution(WORKED, KEY, question_id=QID, publish=True)
    api = TestClient(app)
    assert api.get(f"/api/solutions/{QID}.json").json() == WORKED
    assert api.get(f"/api/solutions/wordless/{QID}.json").status_code == 404
    solutions_store.save_solution(WORDLESS, KEY, question_id=QID, publish=True, kind="wordless", plan={},
                                  short_id="w", schema_version="wsp-1")
    assert api.get(f"/api/solutions/wordless/{QID}.json").json() == WORDLESS
    assert api.get("/api/solutions/wordless/bad key!.json").status_code == 400
