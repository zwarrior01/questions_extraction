"""Figure gallery: every figure tool with every slot bound and shown (long realistic values), built into a player and
QA-checked like a real solution. python -m wsp.figgallery <out_dir>   (alternative slots: only one of each pair)"""
import json
import os
import shutil
import sys

from .colors import PALETTE
from .units import unit_tex

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = json.load(open(os.path.join(ROOT, "figtools.json")))
SAMPLE = "7.854\\times10^{-3}"
SYMS = {}


def spec_for(tool, meta):
    vars_, given, bind, st = {}, {}, {}, {"show": 1, "labels": 1}
    st.update(meta.get("state", {}))
    cols = list(PALETTE.values())
    i = 0
    for slot, sm in meta["slots"].items():
        if sm.get("alt_of"):
            continue
        qid = "q" + str(i)
        vars_[qid] = {"tex": "x_{%d}" % (i + 1), "color": cols[i % len(cols)], "unit": unit_tex(sm["unit"]), "part": None}   # symbols as short as real ones (F_1, \\rho_w)
        given[qid] = [SAMPLE, unit_tex(sm["unit"])]
        bind[slot] = qid
        st["show_" + slot] = 1
        st["val_" + qid] = SAMPLE
        st.update(sm.get("on_use_state", {}))
        st.update(sm.get("found_state", {}))
        i += 1
    acts = [{"chips": list(vars_)}, {"fig": st, "dur": 10}]
    return {"id": "fig-" + tool, "subject": "figure tool", "tabTex": tool, "question": meta["summary"], "marks": [],
            "vars": vars_, "given": given, "figure": {"type": tool, "bind": bind, "state": {}}, "steps": [{"icon": "given", "hold": 500, "acts": acts}], "answers": {}}


def build(out):
    specs = [spec_for(t, m) for t, m in MANIFEST["tools"].items()]
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "problems.js"), "w").write("const PROBLEMS = " + json.dumps(specs, ensure_ascii=False) + ";\n")
    for f in ("engine.js", "figtools.js", "index.html"):
        shutil.copy2(os.path.join(ROOT, f), out)
    sys.path.insert(0, ROOT)
    import build as B
    B.vendor(out)
    return specs


if __name__ == "__main__":
    build(sys.argv[1])
    from .qa import run
    res = run(sys.argv[1], workers=3)
    for r in res:
        probs = [p for p in r["problems"] if "page scrolls" not in p or "phone" in p]
        print(("OK  " if not probs else "QA  ") + r["id"], "; ".join(probs)[:700])
