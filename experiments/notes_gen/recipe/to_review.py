"""Wrap expanded steps into a full qx-solution spec the review player can open.  python to_review.py <outdir> recipes/*.json"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
dest = sys.argv[1]
for rp in sys.argv[2:]:
    r = json.load(open(rp, encoding="utf-8")); e = json.load(open(os.path.join(HERE, "out", r["qid"] + ".json"), encoding="utf-8"))
    pass
    spec = {"schema": "qx-solution", "schema_version": "3.2", "question_id": r["qid"],
            "source": {"source_key": "recipe:" + r["qid"], "authorship": "Expanded from a recipe by the cheap model; checked by the tools."},
            "meta": {"title": r["qid"], "chip": "Physics · Class 11 · recipe test", "subject": "Physics", "chapter": "Recipe test", "class": 11},
            "question": {"type": "numerical", "stem": [r["question"]], "answer": e["answer"]["text"]},
            "ask": r["question"], "steps": e["steps"], "answer": {"text": e["answer"]["text"]}, "plan": "", **({"figure": r["figure"]} if r.get("figure") else {}), **({"legend": e["legend"]} if e.get("legend") else {}), "computed": {"built_by": "recipe-expander", "quantities": {}, "tools": ["maths", "text"]}}
    json.dump(spec, open(os.path.join(dest, r["qid"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote", r["qid"])
