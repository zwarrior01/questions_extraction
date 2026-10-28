"""The 3.2 checker (tools/blocks.py) passes what is right and refuses what is broken:

    ~/manim-test/.venv/bin/python experiments/solution_player/tests/test_blocks.py
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import blocks  # noqa: E402

QDIR = os.path.join(HERE, "..", "questions")
fails = []


def check(cond, msg):
    print(("  ok   " if cond else "  FAIL ") + msg)
    if not cond:
        fails.append(msg)


def errors(spec):
    rep, _ = blocks.run_checks(spec, "test")
    return rep.errors


def load(qid):
    with open(os.path.join(QDIR, qid + ".json")) as fh:
        return json.load(fh)


# every tool's own examples, and every 3.2 question as written
check(not blocks.check_catalog().errors, "every tool's examples pass")
ids = sorted(f[:-5] for f in os.listdir(QDIR) if f.endswith(".json") and load(f[:-5])["schema_version"] == "3.2")
for qid in ids:
    e = errors(load(qid))
    check(not e, f"{qid} passes as written {e[:1]}")


def broken(qid, msg, change, expect):
    s = copy.deepcopy(load(qid))
    change(s)
    e = errors(s)
    check(any(expect in x for x in e), f"refused: {msg} {'' if any(expect in x for x in e) else e[:2]}")


def blk(s, i, j=0):
    return s["steps"][i]["blocks"][j]["data"]


broken("CONC_Q001", "a tool that does not exist", lambda s: s["steps"][0]["blocks"][0].update(tool="mindmap"), "no tool called 'mindmap'")
broken("CONC_Q001", "a field the tool does not take", lambda s: blk(s, 0).update(colour="red"), "unknown field 'colour'")
broken("CONC_Q001", "a text too long for a phone", lambda s: blk(s, 0)["columns"].__setitem__(0, "x" * 25), "at most 24")
broken("CONC_Q001", "the answer is not the key", lambda s: s["answer"].update(option=3), "the key is option 2")
broken("CONC_Q001", "the keyed option says why it is wrong", lambda s: s["question"]["options"][1].update(why_wrong="no"), "keyed option cannot")
broken("CONC_Q001", "an unpaired $", lambda s: blk(s, 1)["lines"].append("costs $5"), "unpaired $")
broken("CONC_Q001", "unbalanced braces in TeX", lambda s: blk(s, 1)["lines"].append("$\\frac{1}{2$"), "unbalanced braces")
broken("STMT_Q001", "a compare row with a value too many", lambda s: blk(s, 2)["rows"][0]["values"].append("x"), "3 values for 2 columns")
broken("TRUF_Q001", "true/false answer against the key", lambda s: s["answer"].update(value="True"), "must be 'False'")
broken("TRUF_Q001", "a flowchart arrow to nowhere", lambda s: blk(s, 0)["nodes"][0].update(next="zz"), "not a box")
broken("TRUF_Q001", "a flowchart box nothing leads to", lambda s: blk(s, 0)["nodes"].insert(2, {"id": "lost", "type": "end", "text": "x"}), "no arrow leads to ['lost']")
broken("TRUF_Q001", "a box in a group that does not exist", lambda s: blk(s, 0)["nodes"][0].update(group="nope"), "group 'nope' is not in 'groups'")
broken("TRUF_Q001", "a colour the flowchart does not have", lambda s: blk(s, 0)["groups"][0].update(color="pink"), "not one of")
broken("MTCH_Q001", "a decision without 'no'", lambda s: blk(s, 0)["nodes"][0].pop("no"), "needs 'yes' and 'no'")
broken("MTCH_Q001", "a match question without columns", lambda s: s["question"].pop("columns"), "needs its two columns")
broken("OPEN_Q001", "a written answer with no model answer", lambda s: s["answer"].pop("model"), "needs a model answer")
broken("HIER_Q001", "a figure tool that does not exist", lambda s: s["figure"].update(fig="hierarchy"), 'no figure tool called "hierarchy"')
broken("HIER_Q001", "a figure param the tool does not take", lambda s: s["figure"]["params"].update(ranks_shown=7), 'takes no param "ranks_shown"')
broken("LABL_Q001", "a part the drawing does not have", lambda s: s["figure"]["params"]["labels"].append("nucleuss"), '"nucleuss" is not a part of plant_cell')
broken("LABL_Q001", "a step's figure params that do not draw", lambda s: s["steps"][2]["figure"]["params"].update(label_mode="letters"), "label_mode")
broken("LABL_Q001", "a question figure with a wrong base", lambda s: s["question"]["figure"]["params"].update(base="plant_cel"), "base must be one of")
broken("LABL_Q001", "a word linked to a part the figure lacks", lambda s: blk(s, 0)["lines"].append("See the [[centriole]]."), "the figure has no part 'centriole'")
broken("CONC_Q001", "a word link with no pinned figure", lambda s: blk(s, 1)["lines"].append("See the [[nucleus]]."), "need a pinned figure")
broken("CONC_Q001", "a step that changes a figure that is not there", lambda s: s["steps"][0].update(figure={"params": {}}), "pins none")
broken("CONC_Q001", "a solution with a TODO left in it", lambda s: s.update(ask="TODO: what is asked"), "still says TODO")
broken("DEFN_Q001", "a step with no blocks", lambda s: s["steps"][0].update(blocks=[]), "at least 1")


def reaction(eq):
    s = copy.deepcopy(load("CONC_Q001"))
    s["steps"][0]["blocks"] = [{"tool": "reaction", "data": {"equation": eq}}]
    return errors(s)


check(not reaction("2Mg(s) + O2(g) -> 2MgO(s)"), "a balanced equation passes")
check(not reaction("N2(g) + 3H2(g) <=> 2NH3(g)"), "an equilibrium (<=>) passes")
e = reaction("Mg + O2 -> MgO")
check(any("balanced: 2Mg + O2 -> 2MgO" in x for x in e), f"refused: no coefficients, and it tells the balanced form {e[:1]}")
e = reaction("2Mg + O2 -> MgO")
check(any("not balanced for Mg, O" in x for x in e), f"refused: wrong coefficients {e[:1]}")
e = reaction("2Mg + O2 = 2MgO")
check(any("does not match" in x for x in e), f"refused: an arrow that is not -> or <=> {e[:1]}")
e = reaction("2Mq + O2 -> 2MqO")
check(bool(e), f"refused: an element that does not exist {e[:1]}")

# the question's own figure must not show the answer
s = load("TEST_Q011")
s["question"]["figure"]["params"]["label_mode"] = "text"
e = errors(s)
check(any("shows the answer (stipe, pileus, gills, annulus)" in x for x in e),
      f"refused: a question figure with the parts named {e[:1]}")
s = load("LABL_Q001")
s["question"]["figure"]["params"]["label_mode"] = "blank"
check(not errors(s), "a question figure with blank boxes passes")
q = {"type": "mcq", "stem": ["x"], "answer": 1, "options": [{"text": "(a) Skeletal - Triceps, (b) Smooth - Stomach"}]}
check(blocks.figure_leaks(q, ["Triceps (arm)"]) == ["triceps"], "a leak is found inside a longer label")
check(blocks.figure_leaks(q, ["a", "b", "III"]) == [], "letters and numerals on a figure are no leak")
check(blocks.figure_leaks({**q, "options": [{"text": "Dedifferentiation"}]}, ["Differentiation"]) == [],
      "numbering is stripped only before a separator (Dedifferentiation stays whole)")

print("PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
