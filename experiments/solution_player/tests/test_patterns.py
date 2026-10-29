"""The pattern tab (tools/patterns.py): the tree is checked before anything is written.

    .venv/bin/python experiments/solution_player/tests/test_patterns.py
"""
import copy
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import patterns  # noqa: E402

fails = []
CH = "11111111-1111-4111-8111-111111111111"


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


def row(code, kind, parent="", **kw):
    r = {c: "" for c in patterns.PCOLS}
    r.update({"chapter_id": CH, "code": code, "kind": kind, "parent": parent, "name": f"name of {code}", "status": "active", **kw})
    return r


TREE = [row("A", "model"), row("A1", "level", "A"), row("A1.1", "variant", "A1"), row("A1.2", "variant", "A1",
        common_mistakes="sign error\nforgets the root")]


def run(rows, existing=()):
    rows = copy.deepcopy(rows)
    return rows, patterns.plan(rows, list(existing))


rows, w = run(TREE)
check([x["fields"]["code"] for x in w] == ["A", "A1", "A1.1", "A1.2"] and all(x["op"] == "insert" for x in w),
      "a new tree is inserted parents first")
ids = {r["code"]: r["pattern_id"] for r in rows}
check(w[2]["fields"]["parent_id"] == ids["A1"] and w[1]["fields"]["parent_id"] == ids["A"] and w[0]["fields"]["parent_id"] is None,
      "parent_id is the parent's id, not its code")
check(w[3]["fields"]["common_misconceptions"] == ["sign error", "forgets the root"], "common mistakes: one per line")

db = [{"id": x["id"], "chapter_id": CH, "code": x["fields"]["code"], "kind": x["fields"]["kind"],
       "parent_id": x["fields"]["parent_id"], "status": "active", "name": ""} for x in w]
rows2, w2 = run([{**r, "pattern_id": ""} for r in TREE], db)
check(all(x["op"] == "update" for x in w2) and [x["id"] for x in w2] == [x["id"] for x in w],
      "a second run without pattern_id finds the same patterns (no duplicates)")

renamed = copy.deepcopy(rows)
renamed[3]["code"], renamed[3]["name"] = "A1.2b", "renamed"
_, w3 = run(renamed, db)
check(len(w3) == 4 and w3[3]["op"] == "update" and w3[3]["fields"]["code"] == "A1.2b", "a code can be renamed (same id)")

moved = copy.deepcopy(rows)
moved.append(row("A2", "level", "A"))
moved[3]["parent"] = "A2"
r4, w4 = run(moved, db)
check(not w4 and "cannot change" in r4[3]["check"], f"an active variant cannot move to another level: {r4[3]['check'][:60]}")

retire = copy.deepcopy(rows)
retire[3].update(status="retired", replaced_by="A1.2")
retire.append(row("A1.2", "variant", "A1", name="by the formula, new meaning"))
r5, w5 = run(retire, db)
check(w5 and w5[0]["id"] == ids["A1.2"] and w5[0]["fields"]["status"] == "retired" and w5[-1]["op"] == "insert"
      and w5[0]["replaced_by"] == w5[-1]["id"] and w5[-1]["id"] != ids["A1.2"],
      "retire + a new pattern with the same code: retired first, replaced_by points to the new one")

for bad, msg, expect in [
    ([row("A", "model"), row("A1.1", "variant", "A")], "a variant directly under a model", "sits under a level"),
    ([row("A", "model", "B")], "a model with a parent", "has no parent"),
    ([row("A", "model"), row("A1", "level")], "a level without a parent", "needs its parent"),
    ([row("A", "model"), row("A1", "level", "Z")], "a parent that does not exist", "not a pattern of this chapter"),
    ([row("A", "model"), row("A", "model")], "the same code twice", "used twice"),
    ([row("A", "topic")], "an unknown kind", "kind must be"),
    ([row("A", "model", status="retired")], "retiring a pattern that is not in the database", "only be retired"),
]:
    r, w = run(bad)
    got = " | ".join(x["check"] for x in r if x["check"])
    check(not w and expect in got, f"refused: {msg} ({got[:70]})")
    check(all(not x["pattern_id"] for x in r), f"  and no id is kept for rows not written ({msg})")

check(patterns.bare("2: Biological Classification") == "biological classification", "chapter names match without their number")
CHAPTERS = [{"id": "c1", "name": "Thermodynamics", "subject": "Physics", "class": "Class 11"},
            {"id": "c2", "name": "Thermodynamics", "subject": "Chemistry", "class": "Class 11"}]
blank = {c: "" for c in patterns.PCOLS}
check(patterns.find_chapter({**blank, "chapter": "Thermodynamics", "subject": "Chemistry"}, CHAPTERS) == ("c2", None),
      "a repeated chapter name is told apart by subject")
check(patterns.find_chapter({**blank, "chapter": "Thermodynamics"}, CHAPTERS)[1].startswith("chapter 'Thermodynamics' is in several"),
      "a repeated chapter name without subject is refused")
check(patterns.codes("A1.2, B2.1;C1\nD") == ["A1.2", "B2.1", "C1", "D"], "codes split on commas, semicolons, new lines")


class FakeVariants(patterns.Variants):
    def __init__(self, have):
        self.have = have

    def of(self, subtopic_id):
        return self.have


v = FakeVariants({"A1.2": {"id": "p12", "kind": "variant"}, "B2.1": {"id": "p21", "kind": "variant"}, "A1": {"id": "p1", "kind": "level"}})
q = lambda p, o="": {"pattern": p, "other_patterns": o, "subtopic_id": "s"}
check(v.problems(q("A1.2", "B2.1")) == [] and v.links(q("A1.2", "B2.1")) == [("p12", "primary"), ("p21", "secondary")],
      "a question: main variant primary, the others secondary")
check(any("questions link to variants" in x for x in v.problems(q("A1"))), "a question cannot link to a level")
check(any("not a pattern" in x for x in v.problems(q("Z9"))), "an unknown code is refused")
check(any("needs the main variant" in x for x in v.problems(q("", "B2.1"))), "other_patterns without a main pattern is refused")
check(any("twice" in x for x in v.problems(q("A1.2", "A1.2"))), "the same variant twice is refused")
check(v.problems(q("")) == [], "no pattern: nothing to check")

print("PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
