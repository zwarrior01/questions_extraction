"""fill_see --apply: only accepted, checked proposals go in; nothing already in a note is lost; repeat runs change nothing.
Runs in a temporary folder (no model, Jev or database calls).

    .venv/bin/python -m pytest experiments/notes_gen/tests -q
"""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import fill_see as fs  # noqa: E402

CH = "ch-test"
SORT = {"prompt": "Sort", "bins": [{"id": "a", "label": "A"}, {"id": "b", "label": "B"}],
        "items": [{"text": "x", "bin": "a"}, {"text": "y", "bin": "a"}, {"text": "z", "bin": "b"}, {"text": "w", "bin": "b"}]}
CHAIN = {"start": {"value": 60, "unit": "cm"}, "factors": [{"num": {"value": 1, "unit": "m"}, "den": {"value": 100, "unit": "cm"}}],
         "result": {"value": 0.6, "unit": "m"}}
BAD_CHAIN = {"start": {"value": 1, "unit": "m"}, "factors": [{"num": {"value": 2, "unit": "cm"}, "den": {"value": 1, "unit": "m"}}],
             "result": {"value": 2, "unit": "cm"}}
MANUAL = {"type": "mnemonic", "data": {"items": [{"word": "Lazy", "stands_for": "Length"}, {"word": "Mice", "stands_for": "Mass"},
                                                 {"word": "Take", "stands_for": "Time"}]}}


@pytest.fixture
def box(tmp_path, monkeypatch):
    out, notes = tmp_path / "see_runs", tmp_path / "chapters"
    (notes / CH).mkdir(parents=True)
    out.mkdir()
    monkeypatch.setattr(fs, "OUT", str(out))
    monkeypatch.setattr(fs, "NOTES", str(notes))
    monkeypatch.setattr(fs, "BACKUPS", str(out / "backups"))
    note = {"subtopics": [{"blocks": [{"id": "b1", "type": "para", "text": "one"},
                                      {"id": "b2", "type": "para", "text": "two", "see": [MANUAL]}]}]}
    (notes / CH / "1.1.note.json").write_text(json.dumps(note, ensure_ascii=False, indent=1), encoding="utf-8")

    def run(name, proposals, jev=None, schema=fs.RUN_SCHEMA):
        body = {"topics": [{"topic": "1.1", "proposals": proposals, "jev_flags": {} if jev is None else jev}]}
        if schema:
            body["schema"] = schema
        (out / name).write_text(json.dumps(body, ensure_ascii=False, indent=1), encoding="utf-8")

    class Box:
        pass
    b = Box()
    b.run, b.note_file, b.out = run, notes / CH / "1.1.note.json", out
    b.note = lambda: json.loads(b.note_file.read_text(encoding="utf-8"))
    b.see = lambda block: [v["type"] for blk in b.note()["subtopics"][0]["blocks"] if blk["id"] == block for v in blk.get("see") or []]
    return b


def prop(block, type_, data, **kw):
    return {"block": block, "type": type_, "label": "chip", "data": data, **kw}


def accept(p, facts=False):
    return {**p, "review": {"decision": "accept", "pid": fs.proposal_id(p["block"], p["type"], p["data"]),
                            "facts": "checked" if facts else None}}


def test_pending_is_not_applied_and_accepted_is(box):
    box.run(f"{CH}.json", [prop("b1", "sort", SORT), accept(prop("b1", "unit_chain", CHAIN))])
    fs.apply(CH, write=True)
    assert box.see("b1") == ["unit_chain"]
    assert box.see("b2") == ["mnemonic"]   # hand-written, not in any run: kept


def test_dry_run_writes_nothing(box):
    box.run(f"{CH}.json", [accept(prop("b1", "unit_chain", CHAIN))])
    before = box.note_file.read_bytes()
    fs.apply(CH, write=False)
    assert box.note_file.read_bytes() == before
    assert not (box.out / "backups").exists()


def test_repeat_apply_is_identical(box):
    box.run(f"{CH}.json", [accept(prop("b1", "unit_chain", CHAIN))])
    fs.apply(CH, write=True)
    once, mtime = box.note_file.read_bytes(), box.note_file.stat().st_mtime_ns
    fs.apply(CH, write=True)
    assert box.note_file.read_bytes() == once and box.note_file.stat().st_mtime_ns == mtime


def test_failing_validation_is_blocked(box):
    box.run(f"{CH}.json", [accept(prop("b1", "unit_chain", BAD_CHAIN))])
    fs.apply(CH, write=True)
    assert box.see("b1") == []


def test_jev_flag_needs_facts_checked(box):
    p = accept(prop("b1", "sort", SORT))
    box.run(f"{CH}.json", [p], jev={"0": [["'x' belongs to A", "contradicted", 0.8]]})
    fs.apply(CH, write=True)
    assert box.see("b1") == []
    box.run(f"{CH}.json", [accept(prop("b1", "sort", SORT), facts=True)], jev={"0": [["'x' belongs to A", "contradicted", 0.8]]})
    fs.apply(CH, write=True)
    assert box.see("b1") == ["sort"]


def test_unavailable_fact_check_needs_facts_checked(box):
    box.run(f"{CH}.json", [accept(prop("b1", "sort", SORT))], jev={"error": "Jev down"})
    fs.apply(CH, write=True)
    assert box.see("b1") == []


def test_same_proposal_in_two_runs_is_added_once(box):
    p = accept(prop("b1", "unit_chain", CHAIN))
    box.run(f"{CH}.json", [p])
    box.run(f"{CH}.t2.json", [p])
    fs.apply(CH, write=True)
    assert box.see("b1") == ["unit_chain"]


def test_conflicting_decisions_block(box):
    p = prop("b1", "unit_chain", CHAIN)
    box.run(f"{CH}.json", [accept(p)])
    box.run(f"{CH}.t2.json", [{**p, "review": {"decision": "reject"}}])
    fs.apply(CH, write=True)
    assert box.see("b1") == []


def test_edit_after_decision_needs_a_new_one(box):
    p = accept(prop("b1", "unit_chain", CHAIN))
    p["data"] = {**CHAIN, "title": "edited"}
    box.run(f"{CH}.json", [p])
    fs.apply(CH, write=True)
    assert box.see("b1") == []


def test_legacy_content_is_kept_and_not_counted_as_accepted(box):
    # an old run whose kept proposal is already in the note, and one that was never applied
    note = box.note()
    note["subtopics"][0]["blocks"][0]["see"] = [{"type": "sort", "label": "chip", "data": SORT}]
    box.note_file.write_text(json.dumps(note, ensure_ascii=False, indent=1), encoding="utf-8")
    box.run(f"{CH}.json", [prop("b1", "sort", SORT), prop("b1", "unit_chain", CHAIN), prop("b1", "unit_chain", BAD_CHAIN, drop=True)],
            schema=None)
    before = box.note_file.read_bytes()
    fs.apply(CH, write=True)
    assert box.note_file.read_bytes() == before   # nothing removed, nothing added
    e = {x["pid"]: x for x in fs.load_entries(CH)}
    assert e[fs.proposal_id("b1", "unit_chain", BAD_CHAIN)]["decisions"][0]["decision"] == "reject"
    assert all(x["legacy"] for x in e.values())


def test_remove_and_replace_are_explicit(box):
    manual_id = fs.proposal_id("b2", MANUAL["type"], MANUAL["data"])
    new = prop("b2", "unit_chain", CHAIN, replaces=manual_id)
    box.run(f"{CH}.json", [accept(new)])
    fs.apply(CH, write=True)
    assert box.see("b2") == ["unit_chain"]
    box.run(f"{CH}.json", [{**new, "review": {"decision": "remove", "pid": fs.proposal_id("b2", "unit_chain", CHAIN)}}])
    fs.apply(CH, write=True)
    assert box.see("b2") == []


def test_backup_restores_the_note(box):
    original = box.note_file.read_bytes()
    box.run(f"{CH}.json", [accept(prop("b1", "unit_chain", CHAIN))])
    fs.apply(CH, write=True)
    backups = list((box.out / "backups" / CH).glob("*/1.1.note.json"))
    assert len(backups) == 1 and backups[0].read_bytes() == original


def test_decide_records_the_decision(box):
    p = prop("b1", "sort", SORT)
    box.run(f"{CH}.json", [p], jev={"0": [["'x' belongs to A", "not_stated", 0.5]]})
    pid = fs.proposal_id("b1", "sort", SORT)
    fs.decide(CH, [pid], "accept", True, "tester", "read the flagged claim; the book says so in 1.1")
    rv = json.loads((box.out / f"{CH}.json").read_text(encoding="utf-8"))["topics"][0]["proposals"][0]["review"]
    assert rv["decision"] == "accept" and rv["facts"] == "checked" and rv["pid"] == pid and rv["by"] == "tester"
    fs.apply(CH, write=True)
    assert box.see("b1") == ["sort"]


def test_decide_legacy_unflagged_skips_flagged(box):
    note = box.note()
    note["subtopics"][0]["blocks"][0]["see"] = [{"type": "sort", "label": "chip", "data": SORT},
                                                {"type": "unit_chain", "label": "chip", "data": CHAIN}]
    box.note_file.write_text(json.dumps(note, ensure_ascii=False, indent=1), encoding="utf-8")
    box.run(f"{CH}.json", [prop("b1", "sort", SORT), prop("b1", "unit_chain", CHAIN)],
            jev={"0": [["'x' belongs to A", "contradicted", 0.9]]}, schema=None)
    fs.decide(CH, ["legacy-unflagged"], "accept", False, "tester", None)
    props = json.loads((box.out / f"{CH}.json").read_text(encoding="utf-8"))["topics"][0]["proposals"]
    assert props[0].get("review") is None            # flagged by Jev: decided one by one
    assert props[1]["review"]["decision"] == "accept"  # unit_chain: code-checked, already in the note
