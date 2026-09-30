import hashlib
import json
import uuid
from types import SimpleNamespace
from unittest.mock import patch

from backend.services import taxonomy_service as ts


class FakeTable:
    """Just enough of the supabase-py query builder for taxonomy_service."""

    def __init__(self, db, name):
        self.db, self.name, self.filters, self.op, self.payload = db, name, [], "select", None

    def select(self, *_):
        return self

    def eq(self, col, val):
        self.filters.append(lambda r: r.get(col) == val)
        return self

    def in_(self, col, vals):
        self.filters.append(lambda r: r.get(col) in set(vals))
        return self

    def insert(self, rows):
        self.op, self.payload = "insert", rows if isinstance(rows, list) else [rows]
        return self

    def update(self, values):
        self.op, self.payload = "update", values
        return self

    def execute(self):
        rows = self.db.setdefault(self.name, [])
        if self.op == "insert":
            new = [{"id": str(uuid.uuid4()), **r} for r in self.payload]
            rows.extend(new)
            return SimpleNamespace(data=new)
        hit = [r for r in rows if all(f(r) for f in self.filters)]
        if self.op == "update":
            for r in hit:
                r.update(self.payload)
        return SimpleNamespace(data=[dict(r) for r in hit])


class FakeDB:
    def __init__(self, **tables):
        self.tables = tables

    def table(self, name):
        return FakeTable(self.tables, name)


def test_every_topic_gets_a_subtopic_named_like_it():
    db = FakeDB(topics=[{"id": "t1", "name": "Linear Equations"}, {"id": "t2", "name": "2.1 Introduction"}],
                subtopics=[{"id": "s1", "topic_id": "t2", "name": "Rectilinear Motion"}])
    with patch.object(ts, "_client", return_value=db):
        added = ts.ensure_default_subtopics()
        assert [(r["topic_id"], r["name"], r["source"]) for r in added] == [("t1", "Linear Equations", "default")]
        assert ts.ensure_default_subtopics() == []                     # idempotent


def test_approving_for_a_section_without_topic_creates_it_with_default_and_links_chunks(tmp_path):
    texts = ["Momentum is the product of mass and velocity p = m v", "Impulse is force times time", "Summary text"]
    db = FakeDB(topics=[], subtopics=[],
                textbook_chunks=[{"id": f"k{i}", "chapter_id": "ch4", "section_number": s, "chunk_text": t, "topic_id": None,
                                  "subtopic_id": None} for i, (s, t) in enumerate(zip(["4.5", "4.5", None], texts))])
    md5 = lambda t: hashlib.md5(t.encode("utf-8")).hexdigest()  # noqa: E731
    report = {"chapter": "Laws Of Motion", "section_titles": {"4.5": "4.5 Newton's second law of motion"},
              "sections": {"4.5": {"missing_subtopics": [{"name": "Momentum", "starts_with": "Momentum is the product of mass"},
                                                         {"name": "Impulse", "starts_with": "Impulse is force times"}]}},
              "chunk_subtopics": [{"section": "4.5", "md5": md5(texts[0]), "subtopic_name": "Momentum"},
                                  {"section": "4.5", "md5": md5(texts[1]), "subtopic_name": "Impulse"},
                                  {"section": None, "md5": md5(texts[2]), "subtopic_name": None}]}
    (tmp_path / "ch4.json").write_text(json.dumps(report), encoding="utf-8")
    with patch.object(ts, "_client", return_value=db), patch.object(ts, "REPORTS_DIR", str(tmp_path)), \
            patch.object(ts, "DECISIONS_PATH", str(tmp_path / "decisions.json")):
        res = ts.decide("ch4", "4.5", "Momentum", approve=True)
        ts.decide("ch4", "4.5", "Impulse", approve=False)
    topic = db.tables["topics"][0]
    assert topic["name"] == "4.5 Newton's second law of motion" and topic["section_number"] == "4.5" and topic["source"] == "textbook"
    names = sorted(s["name"] for s in db.tables["subtopics"])
    assert names == ["4.5 Newton's second law of motion", "Momentum"]        # default + approved; rejected not inserted
    chunks = {c["id"]: c for c in db.tables["textbook_chunks"]}
    assert chunks["k0"]["subtopic_id"] == res["subtopic"]["id"] and res["chunks_linked"] == 1
    assert chunks["k1"]["topic_id"] == topic["id"] and chunks["k1"]["subtopic_id"] is None   # in the section, not approved
    assert chunks["k2"]["topic_id"] is None                                                 # summary stays chapter-level
    decisions = json.loads((tmp_path / "decisions.json").read_text(encoding="utf-8"))
    assert {v["decision"] for v in decisions.values()} == {"approved", "rejected"}
