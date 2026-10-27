"""Build and check solution specs (schema qx-solution 1.0).

    PY=~/manim-test/.venv/bin/python          # any Python 3 with sympy
    $PY tools/solspec.py build SECA_Q003       # questions/SECA_Q003.json -> player/data/SECA_Q003.json (only if every check passes)
    $PY tools/solspec.py build --all
    $PY tools/solspec.py check player/data/SECA_Q003.json      # re-check a built spec; fails if 'computed' is stale
    $PY tools/solspec.py graph fixtures/stress_strain_ok.json  # labelled-point check for a stress-strain graph

What 'check' proves (each failure names the beat or field):
  1. schema       the JSON matches schema/solution.schema.json
  2. math         every quantity parses; the answer is a number; the keyed option equals it and no other option does;
                  a ratio option 'a:b' has value a/b
  3. working      every step / check beat carries 'equal' or 'holds', and sympy proves each one
  4. no leak      no answer phrase, and no figure layer that shows an answer-role label, before the beat marked
                  reveals_answer; exactly one beat is marked
  5. figure       labels point at real quantities; states use known layers; drawn sizes come from the quantities
                  (computed here, never typed); a graph passes the labelled-point rules
  6. audio        a clip is attached only if its key is md5(say)[:12], so edited text never plays old audio
  7. tex          braces balance and there is no stray $ (KaTeX rendering is checked in the browser test)
"""
import hashlib
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCHEMA = os.path.join(ROOT, "schema", "solution.schema.json")
QDIR = os.path.join(ROOT, "questions")
PLAYER = os.path.join(ROOT, "player")
DIST = os.path.join(PLAYER, "data")
AUDIO = os.path.join(PLAYER, "audio")
BUILD_VERSION = "solspec-1.0"

# compare_wires drawing constants (SVG units). Only the build turns quantities into sizes.
WIRE_MAX_W, WIRE_MIN_W = 24.0, 5.0
WIRE_MAX_LEN = 104.0
XSEC_MAX_R, XSEC_MIN_R = 22.0, 5.0
DOTS_MAX = 12
COMPARE_LAYERS = {"base", "L", "r", "F", "dots", "stress"}
LABEL_LAYERS = {"L", "r", "F", "stress"}          # a wire label key is the layer that shows it


def cid(text):
    return hashlib.md5(text.strip().encode()).hexdigest()[:12]


class Report:
    def __init__(self, name):
        self.name, self.errors, self.notes = name, [], []

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def note(self, msg):
        self.notes.append(msg)

    def print(self):
        for n in self.notes:
            print("  ok   " + n)
        for e in self.errors:
            print("  FAIL " + e)
        print(f"{self.name}: {'PASS' if not self.errors else 'FAIL'} ({len(self.errors)} error(s))")


# ---------------------------------------------------------------- 1. schema (the subset of JSON Schema we use)
def validate(inst, schema, root, path, rep):
    if "$ref" in schema:
        ref = schema["$ref"]
        node = root
        for part in ref.lstrip("#/").split("/"):
            node = node[part]
        return validate(inst, node, root, path, rep)
    types = schema.get("type")
    if types:
        tl = types if isinstance(types, list) else [types]
        okt = {"object": isinstance(inst, dict), "array": isinstance(inst, list), "string": isinstance(inst, str),
               "integer": isinstance(inst, int) and not isinstance(inst, bool),
               "number": isinstance(inst, (int, float)) and not isinstance(inst, bool),
               "boolean": isinstance(inst, bool), "null": inst is None}
        if not any(okt[t] for t in tl):
            rep.err(path or "/", f"expected {types}, got {type(inst).__name__}")
            return
    if "const" in schema and inst != schema["const"]:
        rep.err(path, f"must be {schema['const']!r}")
    if "enum" in schema and inst not in schema["enum"]:
        rep.err(path, f"{inst!r} not one of {schema['enum']}")
    if isinstance(inst, str) and "pattern" in schema and not re.search(schema["pattern"], inst):
        rep.err(path, f"{inst!r} does not match {schema['pattern']}")
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in schema and inst < schema["minimum"]:
            rep.err(path, f"below {schema['minimum']}")
        if "maximum" in schema and inst > schema["maximum"]:
            rep.err(path, f"above {schema['maximum']}")
        if "exclusiveMinimum" in schema and inst <= schema["exclusiveMinimum"]:
            rep.err(path, f"must be > {schema['exclusiveMinimum']}")
    if isinstance(inst, list):
        if len(inst) < schema.get("minItems", 0):
            rep.err(path, f"needs at least {schema['minItems']} item(s)")
        if "maxItems" in schema and len(inst) > schema["maxItems"]:
            rep.err(path, f"at most {schema['maxItems']} item(s)")
        if "items" in schema:
            for i, v in enumerate(inst):
                validate(v, schema["items"], root, f"{path}[{i}]", rep)
    if isinstance(inst, dict):
        for k in schema.get("required", []):
            if k not in inst:
                rep.err(path or "/", f"missing '{k}'")
        props = schema.get("properties", {})
        extra = schema.get("additionalProperties", True)
        for k, v in inst.items():
            if k in props:
                validate(v, props[k], root, f"{path}.{k}", rep)
            elif extra is False:
                rep.err(path or "/", f"unknown field '{k}'")
            elif isinstance(extra, dict):
                validate(v, extra, root, f"{path}.{k}", rep)
    for sub in schema.get("allOf", []):
        if "if" in sub:
            probe = Report("probe")
            validate(inst, sub["if"], root, path, probe)
            if not probe.errors and "then" in sub:
                validate(inst, sub["then"], root, path, rep)
        else:
            validate(inst, sub, root, path, rep)


# ---------------------------------------------------------------- 2-3. math
class Math:
    def __init__(self, spec, rep):
        m = spec["math"]
        self.rep = rep
        self.sym = {k: sp.Symbol(k, positive=True) for k in m["symbols"]}
        self.sample = {self.sym[k]: v.get("sample", 1) for k, v in m["symbols"].items()}
        self.ns = dict(self.sym)
        self.ns.update({"pi": sp.pi, "sqrt": sp.sqrt, "Rational": sp.Rational})
        self.q = {}
        for name, d in m["quantities"].items():
            e = self.parse(d["expr"], f"math.quantities.{name}")
            if e is not None:
                self.q[name] = e
                self.ns[name] = e

    def parse(self, s, where):
        try:
            return sp.sympify(s, locals=self.ns)
        except Exception as e:  # noqa: BLE001
            self.rep.err(where, f"cannot parse {s!r}: {e}")
            return None

    def equal(self, a, b):
        d = sp.simplify(a - b)
        if d == 0:
            return True
        free = list(d.free_symbols)    # belt and braces: numeric spot checks at random positive values
        for _ in range(5):
            vals = {s: random.uniform(0.3, 3.0) for s in free}
            if abs(complex(d.evalf(subs=vals))) > 1e-9 * (1 + abs(complex(a.evalf(subs=vals)))):
                return False
        return True


def ratio_of(tex):
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*:\s*(\d+(?:\.\d+)?)\s*", tex)
    return sp.nsimplify(m.group(1)) / sp.nsimplify(m.group(2)) if m else None


def check_math(spec, M, rep):
    ans = M.parse(spec["math"]["answer"]["expr"], "math.answer.expr")
    if ans is None:
        return None
    ans = sp.simplify(ans)
    if ans.free_symbols:
        rep.err("math.answer", f"answer still depends on {sorted(map(str, ans.free_symbols))}: {ans}")
        return None
    opts = spec["question"]["options"]
    key = spec["question"]["answer"]
    if key > len(opts):
        rep.err("question.answer", f"option {key} does not exist")
        return ans
    hits = []
    for i, o in enumerate(opts, 1):
        v = M.parse(o["value"], f"question.options[{i}].value")
        if v is None:
            continue
        r = ratio_of(o["tex"])
        if r is not None and not M.equal(r, v):
            rep.err(f"question.options[{i}]", f"tex {o['tex']!r} is {r} but value says {v}")
        if M.equal(v, ans):
            hits.append(i)
        if i != key and not o.get("why_wrong"):
            rep.err(f"question.options[{i}]", "wrong option without why_wrong")
    if hits != [key]:
        rep.err("question.answer", f"answer {ans} matches option(s) {hits}, key says {key}")
    else:
        rep.note(f"answer {spec['math']['answer'].get('tex', '')} = {ans}, option {key}, and only option {key}")
    return ans


def check_working(spec, M, rep):
    n, e0 = 0, len(rep.errors)
    for b in spec["beats"]:
        where = f"beat {b['id']}"
        if b["kind"] in ("step", "check") and not (b.get("equal") or b.get("holds")):
            rep.err(where, "a step or check beat needs 'equal' or 'holds' so sympy can prove it")
        chain = [M.parse(s, where) for s in b.get("equal", [])]
        if None not in chain:
            for a, c in zip(chain, chain[1:]):
                if not M.equal(a, c):
                    rep.err(where, f"not equal: {a}  vs  {c}")
            n += max(len(chain) - 1, 0)
        for h in b.get("holds", []):
            lhs, _, rhs = h.partition("==")
            a, c = M.parse(lhs, where), M.parse(rhs, where)
            if a is not None and c is not None:
                if not M.equal(a, c):
                    rep.err(where, f"does not hold: {h}")
                n += 1
    if len(rep.errors) == e0:
        rep.note(f"{n} equalities in the working proved with sympy")


# ---------------------------------------------------------------- 4. answer leak
def beat_texts(b):
    out = [b.get(k, "") for k in ("say", "text", "tex", "note")]
    if b.get("reveal"):
        out += [b["reveal"]["text"], b["reveal"]["say"]]
    return out


def norm(s):
    return re.sub(r"\s+", "", s.lower())


def reveal_index(spec, rep):
    marks = [i for i, b in enumerate(spec["beats"]) if b.get("reveals_answer")]
    if len(marks) != 1:
        rep.err("beats", f"exactly one beat must set reveals_answer (found {len(marks)})")
        return None
    return marks[0]


def check_leak(spec, rep, ri):
    if ri is None:
        return
    key = spec["question"]["answer"]
    phrases = list(spec["math"]["answer"].get("phrases", []))
    phrases.append(spec["question"]["options"][key - 1]["tex"])
    phrases = list(dict.fromkeys(phrases))
    for b in spec["beats"][:ri]:
        for t in beat_texts(b):
            for p in phrases:
                if p and norm(p) in norm(t):
                    rep.err(f"beat {b['id']}", f"mentions the answer ({p!r}) before beat {spec['beats'][ri]['id']}")
    gate = [i for i, b in enumerate(spec["beats"]) if b["kind"] == "gate"]
    if len(gate) != 1:
        rep.err("beats", "needs exactly one gate beat")
    elif any(b["kind"] in ("plan", "given", "unknown", "predict", "step", "check", "answer") for b in spec["beats"][:gate[0]]):
        rep.err("beats", "working starts before the try-it-yourself gate")
    elif gate[0] > ri:
        rep.err("beats", "answer revealed before the gate")
    else:
        rep.note(f"nothing names the answer before beat '{spec['beats'][ri]['id']}', and the gate comes first")


# ---------------------------------------------------------------- 5. figure
def label_of(spec, M, qname, rep, where):
    qs = spec["math"]["quantities"]
    if qname not in qs:
        rep.err(where, f"unknown quantity {qname!r}")
        return None
    d = qs[qname]
    tex = d["tex"]
    if d.get("relative_to"):
        base = d["relative_to"]
        if base not in M.q:
            rep.err(where, f"relative_to {base!r} is not a quantity")
            return None
        f = sp.simplify(M.q[qname] / M.q[base])
        if f.free_symbols:
            rep.err(where, f"{qname}/{base} = {f} is not a number")
            return None
        tex = qs[base]["tex"] if f == 1 else (sp.latex(f) + qs[base]["tex"] if f.is_integer
                                              else r"\tfrac{%s}{%s}" % (sp.fraction(f)[0], sp.fraction(f)[1]) + qs[base]["tex"])
    return {"tex": tex, "role": d["role"], "q": qname}


def sample_value(M, qname, rep, where):
    e = M.q.get(qname)
    if e is None:
        rep.err(where, f"unknown quantity {qname!r}")
        return None
    v = float(e.subs(M.sample))
    if not math.isfinite(v) or v <= 0:
        rep.err(where, f"{qname} has no positive sample value ({v})")
        return None
    return v


def compute_compare_wires(spec, M, rep):
    fig = spec["figure"]
    wires = fig["wires"]
    vals = {}
    for w in wires:
        for k in ("radius", "length", "force"):
            vals[(w["id"], k)] = sample_value(M, w[k], rep, f"figure.wires[{w['id']}].{k}")
    if None in vals.values():
        return None
    out = []
    rmax = max(vals[(w["id"], "radius")] for w in wires)
    lmax = max(vals[(w["id"], "length")] for w in wires)
    fmax = max(vals[(w["id"], "force")] for w in wires)
    for w in wires:
        rr = vals[(w["id"], "radius")] / rmax
        lr = vals[(w["id"], "length")] / lmax
        fr = vals[(w["id"], "force")] / fmax
        width, xr = round(WIRE_MAX_W * rr, 2), round(XSEC_MAX_R * rr, 2)
        if width < WIRE_MIN_W or xr < XSEC_MIN_R:
            rep.err(f"figure.wires[{w['id']}]", f"radius ratio too large to draw to scale ({rr:.3f}); needs a 'not to scale' figure")
        labels = {}
        for layer, qn in w.get("labels", {}).items():
            if layer not in LABEL_LAYERS:
                rep.err(f"figure.wires[{w['id']}].labels", f"unknown layer {layer!r}")
                continue
            lab = label_of(spec, M, qn, rep, f"figure.wires[{w['id']}].labels.{layer}")
            if lab:
                labels[layer] = lab
        out.append({"id": w["id"], "name": w["name"], "material": w.get("material", "steel"),
                    "width": width, "length": round(WIRE_MAX_LEN * lr, 2), "xsec_r": xr,
                    "dots": max(1, round(DOTS_MAX * fr)), "labels": labels})
    # drawn to scale: the drawn ratios are the quantity ratios
    a, b = out
    ra = vals[(wires[0]["id"], "radius")] / vals[(wires[1]["id"], "radius")]
    if abs(a["width"] / b["width"] - ra) > 0.02 * ra or abs(a["xsec_r"] / b["xsec_r"] - ra) > 0.02 * ra:
        rep.err("figure", "drawn radii are not in the ratio of the quantities")
    else:
        rep.note(f"figure drawn to scale: radius ratio {ra:g} (widths {a['width']} : {b['width']})")
    return {"wires": out}


def check_states(spec, rep, ri, computed):
    fig = spec.get("figure")
    if not fig:
        return
    layers = COMPARE_LAYERS if fig["type"] == "compare_wires" else {"axes", "curve", "points", "regions"} | {p["id"] for p in fig.get("points", [])}
    for name, ls in fig["states"].items():
        for l in ls:
            if l not in layers:
                rep.err(f"figure.states.{name}", f"unknown layer {l!r}")
    cur, shown = [], {}
    for i, b in enumerate(spec["beats"]):
        st = (b.get("fig") or {}).get("state")
        if st:
            if st not in fig["states"]:
                rep.err(f"beat {b['id']}", f"unknown figure state {st!r}")
                continue
            cur = fig["states"][st]
        for l in cur:
            shown.setdefault(l, i)
    if fig["type"] == "compare_wires" and computed and ri is not None:
        for w in computed["wires"]:
            for layer, lab in w["labels"].items():
                if lab["role"] == "answer" and layer in shown and shown[layer] < ri:
                    rep.err(f"figure layer {layer}", f"shows answer label {lab['tex']} at beat "
                            f"{spec['beats'][shown[layer]]['id']}, before the answer is reached")
                if lab["role"] == "given" and layer not in shown:
                    pass
        used = {b["fig"]["state"] for b in spec["beats"] if (b.get("fig") or {}).get("state")}
        unused = set(fig["states"]) - used
        if unused:
            rep.err("figure.states", f"defined but never used: {sorted(unused)}")
        rep.note(f"figure states in order: {[b['fig']['state'] for b in spec['beats'] if (b.get('fig') or {}).get('state')]}")


# stress-strain (or any 'labelled point' graph): the physics rules a drawn curve must satisfy
GRAPH_ORDER = ["origin", "proportional_limit", "elastic_limit", "yield", "ultimate", "fracture"]
GRAPH_LABELS = {
    "origin": {"O"},
    "proportional_limit": {"proportional limit"},
    "elastic_limit": {"elastic limit", "elastic limit (yield point)"},
    "yield": {"yield point", "elastic limit (yield point)"},
    "ultimate": {"ultimate tensile strength", "ultimate strength"},
    "fracture": {"fracture point", "fracture"},
}


def check_graph(fig, rep):
    pts = fig.get("points", [])
    if not pts:
        rep.err("figure.points", "no points")
        return
    ids = [p["id"] for p in pts]
    if len(set(ids)) != len(ids):
        rep.err("figure.points", "duplicate point ids")
    kinds = {}
    for i, p in enumerate(pts):
        ks = p["kind"] if isinstance(p["kind"], list) else [p["kind"]]
        for k in ks:
            if k not in GRAPH_ORDER:
                rep.err(f"point {p['id']}", f"unknown kind {k!r}")
            elif k in kinds:
                rep.err(f"point {p['id']}", f"second {k} point")
            else:
                kinds[k] = i
        lab = p.get("label", "")
        if "break" in lab.lower():
            rep.err(f"point {p['id']}", f"label {lab!r}: 'breaking' is ambiguous (ultimate or fracture?); use the standard name")
        elif lab and not any(lab.lower() == l.lower() for k in ks for l in GRAPH_LABELS.get(k, ())):
            rep.err(f"point {p['id']}", f"label {lab!r} is not the name of a {'/'.join(ks)} point")
    missing = [k for k in GRAPH_ORDER if k not in kinds]
    for k in missing:
        rep.err("figure.points", f"missing the {k.replace('_', ' ')} point")
    if missing:
        return
    n_err = len(rep.errors)
    idx = [kinds[k] for k in GRAPH_ORDER]
    if idx != sorted(idx):
        rep.err("figure.points", "points out of order (must be O, proportional limit, elastic limit, yield, ultimate, fracture)")
    xs, ys = [p["x"] for p in pts], [p["y"] for p in pts]
    if any(b <= a for a, b in zip(xs, xs[1:])):
        rep.err("figure.points", "strain must increase strictly from point to point")
    o = pts[kinds["origin"]]
    if (o["x"], o["y"]) != (0, 0) or kinds["origin"] != 0:
        rep.err("point " + o["id"], "the curve starts at the origin (0, 0)")
    if kinds["fracture"] != len(pts) - 1:
        rep.err("figure.points", "the curve must end at the fracture point; nothing is drawn beyond fracture")
    u = kinds["ultimate"]
    if any(y >= ys[u] for i, y in enumerate(ys) if i != u):
        rep.err("point " + pts[u]["id"], "ultimate tensile strength must be the single highest stress on the curve")
    if any(b < a for a, b in zip(ys[:u], ys[1:u + 1])):
        rep.err("figure.points", "stress may not fall before the ultimate point")
    if ys[-1] >= ys[u]:
        rep.err("point " + pts[-1]["id"], "fracture stress must be below the ultimate stress (necking)")
    p, e = kinds["proportional_limit"], kinds["elastic_limit"]
    if p != 1:
        rep.err("figure.points", "the proportional limit is the first point after O (the straight part O to P)")
    s0 = ys[p] / xs[p]
    if e > p and (ys[e] - ys[p]) / (xs[e] - xs[p]) > s0 + 1e-9:
        rep.err("figure.points", "the curve may not get steeper after the proportional limit")
    regions = {r["kind"]: r for r in fig.get("regions", [])}
    el = regions.get("elastic")
    pid = {k: pts[i]["id"] for k, i in kinds.items()}
    if not el or el["from"] != pid["origin"] or el["to"] != pid["elastic_limit"]:
        rep.err("figure.regions", f"the elastic region runs from {pid['origin']} to the elastic limit {pid['elastic_limit']}")
    pl = regions.get("plastic")
    if not pl or pl["from"] != pid["elastic_limit"] or pl["to"] != pid["fracture"]:
        rep.err("figure.regions", f"the plastic region runs from the elastic limit {pid['elastic_limit']} to fracture {pid['fracture']}")
    for r in fig.get("regions", []):
        if r["kind"] not in ("elastic", "plastic", "necking"):
            rep.err("figure.regions", f"unknown region {r['kind']!r}")
        if r["kind"] == "necking" and (r["from"] != pid["ultimate"] or r["to"] != pid["fracture"]):
            rep.err("figure.regions", "necking runs from the ultimate point to fracture")
    if len(rep.errors) == n_err and not n_err:
        rep.note(f"graph points in order {ids}; elastic {el['from']}-{el['to']}, plastic {pl['from']}-{pl['to']}; ends at fracture")


# ---------------------------------------------------------------- 6-7. audio, tex
def tex_lint(spec, rep):
    def lint(s, where):
        depth = 0
        for ch in re.sub(r"\\[{}]", "", s):
            depth += ch == "{"
            depth -= ch == "}"
            if depth < 0:
                break
        if depth != 0:
            rep.err(where, f"unbalanced braces in {s!r}")
        if "$" in s:
            rep.err(where, "display tex must not contain $")
    for b in spec["beats"]:
        if b.get("tex"):
            lint(b["tex"], f"beat {b['id']}.tex")
    for i, o in enumerate(spec["question"]["options"], 1):
        lint(o["tex"], f"question.options[{i}].tex")
    for i, line in enumerate(spec["question"]["stem"]):
        if line.count("$") % 2:
            rep.err(f"question.stem[{i}]", "unpaired $")


def attach_audio(spec):
    """Point each narration at its clip if one exists for exactly this text."""
    n = have = 0
    def one(holder, say, voice):
        nonlocal n, have
        n += 1
        k = cid(say)
        path = os.path.join(AUDIO, k + ".m4a")
        if os.path.exists(path):
            have += 1
            holder["audio"] = {"src": f"audio/{k}.m4a", "key": k, "secs": clip_secs(path)}
            if os.path.exists(os.path.join(AUDIO, k + ".webm")):
                holder["audio"]["opus"] = f"audio/{k}.webm"
        else:
            holder["audio"] = None
    for b in spec["beats"]:
        if b.get("say"):
            one(b, b["say"], b.get("voice", "main"))
        if b.get("reveal"):
            one(b["reveal"], b["reveal"]["say"], "main")
    return have, n


def clip_secs(path):
    if not shutil.which("ffprobe"):
        return None
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return round(float(out), 2) if out else None


def check_audio(spec, rep):
    n = 0
    for b in spec["beats"]:
        for holder in ([b] + ([b["reveal"]] if b.get("reveal") else [])):
            a = holder.get("audio")
            if not a:
                continue
            n += 1
            if a["key"] != cid(holder["say"]):
                rep.err(f"beat {b['id']}", "audio key does not match the narration text (text edited after the clip was made)")
            for f in (a["src"], a.get("opus")):
                if f and not os.path.exists(os.path.join(PLAYER, f)):
                    rep.err(f"beat {b['id']}", f"audio file missing: {f}")
    rep.note(f"{n} narration clip(s) attached, each matching md5 of its text")


# ---------------------------------------------------------------- driver
def run_checks(spec, name):
    rep = Report(name)
    with open(SCHEMA) as fh:
        schema = json.load(fh)
    validate(spec, schema, schema, "", rep)
    if rep.errors:
        return rep, None
    rep.note("schema qx-solution 1.0")
    M = Math(spec, rep)
    ans = check_math(spec, M, rep)
    check_working(spec, M, rep)
    ri = reveal_index(spec, rep)
    check_leak(spec, rep, ri)
    computed = {"built_by": BUILD_VERSION, "answer_value": str(ans) if ans is not None else None}
    fig = spec.get("figure")
    if fig:
        if fig["type"] == "compare_wires":
            computed["figure"] = compute_compare_wires(spec, M, rep)
        elif fig["type"] == "stress_strain":
            check_graph(fig, rep)
            computed["figure"] = {}
        check_states(spec, rep, ri, computed.get("figure"))
    tex_lint(spec, rep)
    check_audio(spec, rep)
    return rep, computed


def build(qid):
    src = os.path.join(QDIR, qid + ".json")
    with open(src) as fh:
        spec = json.load(fh)
    spec.pop("computed", None)
    have, n = attach_audio(spec)
    rep, computed = run_checks(spec, qid)
    if not rep.errors:
        spec["computed"] = computed
        os.makedirs(DIST, exist_ok=True)
        with open(os.path.join(DIST, qid + ".json"), "w") as fh:
            json.dump(spec, fh, indent=1, ensure_ascii=False)
        rep.note(f"narration: {have}/{n} clips found; wrote player/data/{qid}.json")
        write_index()
    rep.print()
    return not rep.errors


def write_index():
    ids = sorted(f[:-5] for f in os.listdir(DIST) if re.fullmatch(r"[A-Z]{4}_Q\d{3}\.json", f))
    with open(os.path.join(DIST, "index.json"), "w") as fh:
        json.dump({"questions": ids}, fh, indent=1)


def check_dist(path):
    with open(path) as fh:
        spec = json.load(fh)
    stored = spec.pop("computed", None)
    rep, computed = run_checks(spec, os.path.basename(path))
    if not rep.errors and stored != computed:
        rep.err("computed", "stale: rebuild with 'solspec.py build' (the computed block does not match the spec)")
    rep.print()
    return not rep.errors


def check_graph_file(path):
    with open(path) as fh:
        fig = json.load(fh)
    rep = Report(os.path.basename(path))
    check_graph(fig, rep)
    rep.print()
    return not rep.errors


if __name__ == "__main__":
    random.seed(7)
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "build":
        ids = sorted(f[:-5] for f in os.listdir(QDIR) if re.fullmatch(r"[A-Z]{4}_Q\d{3}\.json", f)) if a[1] == "--all" else [a[1]]
        sys.exit(0 if all([build(i) for i in ids]) else 1)
    if len(a) == 2 and a[0] == "check":
        sys.exit(0 if check_dist(a[1]) else 1)
    if len(a) == 2 and a[0] == "graph":
        sys.exit(0 if check_graph_file(a[1]) else 1)
    sys.exit(__doc__)
