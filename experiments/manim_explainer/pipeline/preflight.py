"""Compile every piece of LaTeX in a spec (fast, cached) before rendering.

    python preflight.py specs/foo.json      -> JSON list of errors, exit 1 if any
"""
import json, sys, pathlib, logging
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent)); sys.path.insert(0, str(HERE))
from manim import MathTex, Tex, config, logger
from render_spec import givens_bar

logger.setLevel(logging.CRITICAL)


def use_cache_of(spec_id):
    """Share the renderer's Tex cache, so preflight work is not wasted."""
    config.media_dir = str(HERE / "out" / spec_id / "media")


def items(spec):
    if spec.get("givens"):
        yield "givens bar", lambda: givens_bar(spec)
    for bi, b in enumerate(spec.get("beats", [])):
        for li, l in enumerate(b.get("lines", []) if b["type"] == "problem" else []):
            yield f"beat {bi} line {li}", lambda l=l: Tex(l)
        for li, l in enumerate(b.get("lines", []) if b["type"] == "answer" else []):
            yield f"beat {bi} answer {li}", lambda l=l: MathTex(*(l if isinstance(l, list) else [l]))
        for si, s in enumerate(b.get("steps", [])):
            yield f"beat {bi} step {si}", lambda s=s: MathTex(*s["tex"])
            note = s.get("note")
            for ni, n in enumerate([note] if isinstance(note, str) else (note or [])):
                yield f"beat {bi} step {si} note {ni}", lambda n=n: MathTex(n)
        if b["type"] == "visual":
            p = b.get("params", {})
            for k, v in (p.get("labels") or {}).items():
                yield f"beat {bi} label {k}", lambda v=v: MathTex(v)
            for m in p.get("marks", []):
                yield f"beat {bi} mark", lambda m=m: MathTex(m["label"])
            for a in b.get("actions", []):
                if (a.get("args") or {}).get("label"):
                    yield f"beat {bi} point label", lambda a=a: MathTex(a["args"]["label"])


def preflight(spec):
    use_cache_of(spec.get("id", "_preflight"))
    errs = []
    for where, make in items(spec):
        try:
            make()
        except Exception as ex:
            errs.append(f"{where}: LaTeX does not compile ({str(ex).splitlines()[0][:80]})")
    return errs


if __name__ == "__main__":
    e = preflight(json.load(open(sys.argv[1])))
    print(json.dumps(e, indent=1))
    sys.exit(1 if e else 0)
