"""How many structurally different questions can each v3 generator produce? (deterministic, no model calls)

    python signature_space.py [n_seeds]  -> signature_space.json

For each generator, build problems for seeds 0..n-1 (variant chosen by the generator, as in production runs) and count:
  signatures       v3's own structural signature (model:variant:setup:unknown ...), i.e. distinct question designs
  answer_patterns  signature + the set of named errors used as distractors (a finer notion of structure)
  instances        distinct (signature, option texts): different numbers on the same design
The growth curve (distinct signatures after 50, 100, 200, ... seeds) shows where a generator saturates.
"""
import json
import sys
from pathlib import Path

V3 = Path(__file__).resolve().parents[2] / "v3"
sys.path.insert(0, str(V3)); sys.path.insert(0, str(V3 / "models"))
from common import rng_for  # noqa: E402
import run as v3run  # noqa: E402


def main(n):
    out = {}
    for name, mod in v3run.MODELS.items():
        sigs, pats, inst, fails, curve = set(), set(), set(), 0, {}
        for s in range(n):
            try:
                p = mod.generate(rng_for(s))
            except Exception:
                p = None
            if not p:
                fails += 1
                continue
            sigs.add(p["signature"])
            pats.add((p["signature"], tuple(sorted(str(o["error_id"]) for o in p["options"] if not o["is_key"]))))
            inst.add((p["signature"], tuple(o["text"] for o in p["options"])))
            if s + 1 in (50, 100, 200, 500, 1000, 2000, 5000):
                curve[s + 1] = len(sigs)
        out[name] = {"seeds": n, "no_problem": fails, "signatures": len(sigs), "answer_patterns": len(pats), "instances": len(inst), "growth": curve}
        print(name, out[name])
    (Path(__file__).parent / "signature_space.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 2000)
