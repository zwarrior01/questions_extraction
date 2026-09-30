"""
Diagram experiment: can a cheap model draw textbook diagrams for the notes, and what does it cost?

    python experiments/notes_gen/diagram_experiment.py              # all models x all tasks
    python experiments/notes_gen/diagram_experiment.py muse         # one model

Two ways of getting a figure:
  svg      the model writes the SVG itself (6 briefs: physics / chemistry / biology x easy / tough)
  compact  the model writes a small description and a library draws it
           (our plot spec for graphs, SMILES for molecules, Mermaid for process cycles)

Outputs: frontend/notes/data/diagrams/<model>/<task>.(svg|json|mmd|smi) plus index.json for the gallery page
(frontend/notes/diagrams.html), and every call's tokens / cost / time appended to experiments/notes_gen/diagram_runs.json.
"""

import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, "backend", ".env"))
from backend.services.llm_providers import get_chat_client  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "frontend", "notes", "data", "diagrams")
RUNS = os.path.join(HERE, "diagram_runs.json")

MODELS = {
    "muse": {"provider": "meta", "model": "muse-spark-1.3-contributor", "price": (0.10, 0.20),
             "kwargs": {"reasoning_effort": "medium"}},
    "luna": {"provider": "openai", "model": "gpt-6-luna", "price": (0.10, 0.50),
             "kwargs": {"reasoning_effort": "medium", "max_completion_tokens": 32000}},
}

STYLE = """Draw ONE diagram as an SVG for a student's handwritten-style study notes.

Hard rules:
- Output ONLY the <svg>...</svg> element. No markdown fences, no commentary.
- Root: <svg viewBox="0 0 560 320" xmlns="http://www.w3.org/2000/svg"> with no width/height attributes and a transparent background.
- No <script>, <image>, <foreignObject>, external links, or embedded fonts.
- Colours only through CSS variables, e.g. style="stroke:var(--ink);fill:none":
  --ink (main lines and text), --fig-v (blue), --fig-a (red), --amber, --green, --red, --pencil (grey),
  --fig-pos (light green fill), --fig-neg (light red fill), --sticky (light yellow fill), --paper (page colour).
- Text: <text font-family="Caveat, cursive" font-size="18" to "24" style="fill:var(--ink)">. Every label must be
  readable: no label may overlap another label or cross a line, and everything stays inside the viewBox with 10 px margin.
- Hand-drawn look: put filter="url(#nb-rough)" on groups of main strokes (never on text). The page defines it.
- Arrowheads: define <marker> elements in <defs>, with ids prefixed by the diagram id.
- Wrap each labelled part in <g data-figpart="{id}:{part}"> using exactly the part names given, so the notes can highlight it.
- Scientific accuracy comes first: correct directions, shapes, labels and relationships, as in the NCERT textbook."""

SVG_TASKS = [
    {"id": "phy-easy", "subject": "Physics", "level": "easy", "title": "v–t graph: chord vs tangent",
     "brief": "A velocity–time graph with axes labelled t and v. A smooth curve rising more and more steeply. Points at t₁ "
              "and t₂ with dashed drop lines to the t-axis. The chord joining them (label 'chord → average a') with a "
              "right-angle triangle showing Δt (horizontal) and Δv (vertical). The tangent at t₁ (label 'tangent → "
              "instantaneous a').", "parts": ["curve", "chord", "tangent"]},
    {"id": "phy-tough", "subject": "Physics", "level": "tough", "title": "Block on a rough inclined plane (free-body diagram)",
     "brief": "A block resting on a rough incline of angle θ (θ marked at the base). Forces drawn from the block's centre: "
              "weight mg vertically down; its components mg sin θ along the incline (down the slope) and mg cos θ "
              "perpendicular into the incline (dashed); normal reaction N perpendicular to the surface, out of it; "
              "friction f up the incline. Also mark the angle θ between mg and the perpendicular to the incline.",
     "parts": ["weight", "components", "normal", "friction", "angle"]},
    {"id": "chem-easy", "subject": "Chemistry", "level": "easy", "title": "Water molecule: bent shape",
     "brief": "H₂O: an oxygen atom with two O–H bonds in a bent shape, bond angle 104.5° marked with an arc, two lone pairs "
              "on oxygen (drawn as pairs of dots or lobes), partial charges δ− on O and δ+ on each H.",
     "parts": ["oxygen", "hydrogens", "lone-pairs", "angle"]},
    {"id": "chem-tough", "subject": "Chemistry", "level": "tough", "title": "Daniell cell",
     "brief": "Two beakers: left, a zinc rod in ZnSO₄(aq) labelled 'anode (−), oxidation: Zn → Zn²⁺ + 2e⁻'; right, a copper "
              "rod in CuSO₄(aq) labelled 'cathode (+), reduction: Cu²⁺ + 2e⁻ → Cu'. A salt bridge (inverted U tube) "
              "joining the solutions. An external wire across the top through a voltmeter reading 1.1 V. An arrow for "
              "electron flow in the wire from zinc to copper.",
     "parts": ["anode", "cathode", "salt-bridge", "electron-flow", "voltmeter"]},
    {"id": "bio-easy", "subject": "Biology", "level": "easy", "title": "The cell cycle",
     "brief": "A circular cell-cycle diagram, clockwise: G₁ phase, S phase (DNA synthesis), G₂ phase (together labelled "
              "interphase, the longest part) and M phase (mitosis + cytokinesis, a small slice). Arrows show the "
              "direction. A G₀ (quiescent stage) branch leaving from G₁.",
     "parts": ["g1", "s", "g2", "m", "g0"]},
    {"id": "bio-tough", "subject": "Biology", "level": "tough", "title": "Animal cell in metaphase",
     "brief": "An animal cell in metaphase of mitosis: cell membrane outline; centrosomes (with centriole pairs) at the "
              "two opposite poles; spindle fibres running from each pole to the chromosomes; four chromosomes, each "
              "two sister chromatids joined at a centromere, lined up on the metaphase plate (dashed line across the "
              "middle); kinetochores where the spindle fibres attach. No nuclear envelope. Label each structure.",
     "parts": ["centrosome", "spindle", "chromosome", "plate", "kinetochore"]},
]

COMPACT_TASKS = [
    {"id": "phy-easy-plot", "kind": "plot", "subject": "Physics", "title": "v–t graph: chord vs tangent (plot spec)",
     "prompt": "Describe this figure as JSON in the plot format below, and output ONLY the JSON.\n"
               "Figure: a velocity–time graph with v = 1 + 0.25*x^2 for x from 0 to 5; the chord from x=1 to x=4 "
               "(id 'chord', colour amber, label 'chord → average a'); the tangent at x=1 (id 'tangent', colour red, "
               "label 'tangent → instantaneous a'); points at x=1 and x=4.\n\n"
               "Plot format: {\"id\": \"fig-...\", \"x\": {\"label\": \"t\", \"min\": 0, \"max\": 5}, \"y\": {\"label\": \"v\", "
               "\"min\": 0, \"max\": 8}, \"items\": [{\"id\": \"...\", \"type\": \"curve\", \"fn\": \"formula in x\", \"color\": "
               "\"ink\", \"label\": \"...\"}, {\"id\": \"...\", \"type\": \"line\", \"from\": [x, y], \"to\": [x, y], \"color\": "
               "\"amber\", \"dashed\": false, \"label\": \"...\"}, {\"id\": \"...\", \"type\": \"point\", \"at\": [x, y], "
               "\"label\": \"...\"}]}. Formulas use x, numbers, + - * / ^ ( ). Colours: ink, v, a, amber, green, red."},
    {"id": "chem-smiles", "kind": "smiles", "subject": "Chemistry", "title": "Organic structures (SMILES)",
     "prompt": "Give the SMILES strings for these molecules, as JSON only: {\"ethanol\": \"...\", \"ethanoic acid\": \"...\", "
               "\"benzene\": \"...\", \"glucose (open chain)\": \"...\", \"aspirin\": \"...\"}. Output ONLY the JSON."},
    {"id": "bio-cycle-mermaid", "kind": "mermaid", "subject": "Biology", "title": "The cell cycle (Mermaid)",
     "prompt": "Write the cell cycle as a Mermaid flowchart (flowchart LR): G1 phase → S phase (DNA synthesis) → G2 phase "
               "→ M phase (mitosis + cytokinesis) → back to G1, with interphase grouped as a subgraph, and a G0 "
               "(quiescent stage) branch from G1 that can return to G1. Output ONLY the Mermaid code, no fences."},
]


def sanitize_svg(text: str) -> str:
    m = re.search(r"<svg[\s\S]*?</svg>", text or "", re.I)
    svg = m.group(0) if m else ""
    svg = re.sub(r"<script[\s\S]*?</script>|<foreignObject[\s\S]*?</foreignObject>|<image\b[^>]*>", "", svg, flags=re.I)
    svg = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*')", "", svg, flags=re.I)
    svg = re.sub(r"\s(?:xlink:)?href\s*=\s*(\"(?!#)[^\"]*\"|'(?!#)[^']*')", "", svg, flags=re.I)
    return svg


def call(tag: str, content: str):
    m = MODELS[tag]
    client = get_chat_client(m["provider"])
    t0 = time.perf_counter()
    resp = client.chat.completions.create(model=m["model"], messages=[{"role": "user", "content": content}], **m["kwargs"])
    u = resp.usage
    d = getattr(u, "completion_tokens_details", None)
    reasoning = getattr(d, "reasoning_tokens", None) if d else None
    usage = {"input_tokens": u.prompt_tokens, "output_tokens": u.completion_tokens, "reasoning_tokens": reasoning,
             "usd": round(u.prompt_tokens / 1e6 * m["price"][0] + u.completion_tokens / 1e6 * m["price"][1], 6),
             "seconds": round(time.perf_counter() - t0, 1), "finish_reason": resp.choices[0].finish_reason}
    return resp.choices[0].message.content or "", usage


def run_svg(tag: str, task: dict) -> dict:
    prompt = (f"{STYLE}\n\nDiagram id: {task['id']}\nParts to tag: {', '.join(task['parts'])}\n"
              f"Subject: {task['subject']} (Class 11 NCERT)\nWhat to draw: {task['brief']}")
    raw, usage = call(tag, prompt)
    svg = sanitize_svg(raw)
    path = os.path.join(OUT, tag, f"{task['id']}.svg")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(svg)
    return {"model_tag": tag, "model": MODELS[tag]["model"], "task": task["id"], "kind": "svg", "file": f"{tag}/{task['id']}.svg",
            "svg_bytes": len(svg.encode()), "parts_tagged": sorted(set(re.findall(r'data-figpart="[^:"]*:([^"]+)"', svg))),
            "ok": bool(svg), **usage}


def run_compact(tag: str, task: dict) -> dict:
    raw, usage = call(tag, task["prompt"])
    text = re.sub(r"^\s*```\w*|```\s*$", "", raw.strip(), flags=re.M).strip()
    ext = {"plot": "json", "smiles": "json", "mermaid": "mmd"}[task["kind"]]
    with open(os.path.join(OUT, tag, f"{task['id']}.{ext}"), "w", encoding="utf-8") as fh:
        fh.write(text)
    return {"model_tag": tag, "model": MODELS[tag]["model"], "task": task["id"], "kind": task["kind"],
            "file": f"{tag}/{task['id']}.{ext}", "chars": len(text), "ok": bool(text), **usage}


if __name__ == "__main__":
    tags = sys.argv[1:] or list(MODELS)
    jobs = []
    for tag in tags:
        os.makedirs(os.path.join(OUT, tag), exist_ok=True)
        jobs += [(run_svg, tag, t) for t in SVG_TASKS] + [(run_compact, tag, t) for t in COMPACT_TASKS]

    def go(job):
        fn, tag, task = job
        try:
            r = fn(tag, task)
        except Exception as e:  # one failed call must not stop the others
            r = {"model_tag": tag, "task": task["id"], "kind": "svg" if fn is run_svg else task["kind"], "ok": False,
                 "error": f"{type(e).__name__}: {e}"}
        print(f"{r['model_tag']:5} {r['task']:18} ok={r['ok']} out={r.get('output_tokens')} "
              f"reason={r.get('reasoning_tokens')} ${r.get('usd')} {r.get('seconds')}s {r.get('error', '')}", flush=True)
        return r

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(go, jobs))
    for r in results:
        r["date"] = str(date.today())

    old = json.load(open(RUNS, encoding="utf-8")) if os.path.exists(RUNS) else []
    with open(RUNS, "w", encoding="utf-8") as fh:
        json.dump(old + results, fh, ensure_ascii=False, indent=1)
    # the gallery reads the latest result per (model, task)
    latest = {}
    for r in old + results:
        latest[(r["model_tag"], r["task"])] = r
    index = {"svg_tasks": SVG_TASKS, "compact_tasks": [{k: v for k, v in t.items() if k != "prompt"} for t in COMPACT_TASKS],
             "models": {k: {"model": v["model"], "price": v["price"], "settings": v["kwargs"]} for k, v in MODELS.items()},
             "results": list(latest.values())}
    with open(os.path.join(OUT, "index.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, ensure_ascii=False, indent=1)
