"""
Can a cheap model solve vector problems with our figure tools, and what does reusing the tools save?

    python experiments/notes_gen/figure_tool_llm_test.py              # both models, both ways, every problem
    python experiments/notes_gen/figure_tool_llm_test.py luna         # one model

Each problem is solved two ways by each model:
  tool   the model writes {tool, params} for a figure tool (vector_diagram, vector_add, projectile) plus the worked
         steps and the answer; code draws the figure and computes the vectors itself (figtools.js compute)
  svg    the model draws the figure as an SVG itself, plus the steps and the answer (the old way)
Graded by code: the answer against the known one, and (tool way) whether the figure is valid and the vectors it
computes match the answer. Tokens, cost and time of every call go to experiments/notes_gen/figure_tool_runs.json;
the figures go to frontend/notes/data/diagrams/tools/ for frontend/notes/tool-test.html.
"""

import json
import math
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
from diagram_experiment import MODELS, STYLE, call, sanitize_svg  # noqa: E402

FIGTOOLS = os.path.join(HERE, "figtools.js")
RUNS = os.path.join(HERE, "figure_tool_runs.json")
OUT = os.path.join(ROOT, "frontend", "notes", "data", "diagrams", "tools")
TOOLS = ["vector_diagram", "vector_add", "projectile"]

# answer: {key: (value, tolerance)}; angles in degrees
PROBLEMS = [
    {"id": "rain", "source": "NCERT Example 3.1",
     "text": "Rain is falling vertically with a speed of 35 m/s. Wind starts blowing after some time with a speed of 12 m/s in the east to west direction. "
             "In which direction should a boy waiting at a bus stop hold his umbrella?",
     "answer": {"resultant_speed": (37.0, 0.3), "angle_from_vertical_deg": (18.92, 0.4)}},
    {"id": "boat", "source": "NCERT Example 3.3",
     "text": "A motorboat is racing towards north at 25 km/h and the water current in that region is 10 km/h in the direction of 60° east of south. "
             "Find the resultant velocity of the boat.",
     "answer": {"resultant_speed": (21.8, 0.2), "angle_east_of_north_deg": (23.4, 0.4)}},
    {"id": "three-forces", "source": "made up",
     "text": "Three forces act on a particle: 10 N towards east, 10 N towards north and 5 N towards south-west. Find the magnitude and direction of the net force.",
     "answer": {"net_force": (9.14, 0.05), "angle_north_of_east_deg": (45.0, 0.4)}},
    {"id": "relative", "source": "made up",
     "text": "Car A moves north at 54 km/h and car B moves east at 36 km/h. Find the velocity of B relative to A (v_B − v_A): its magnitude and its angle south of east.",
     "answer": {"relative_speed": (64.9, 0.3), "angle_south_of_east_deg": (56.3, 0.4)}},
    {"id": "parallelogram", "source": "made up",
     "text": "Two forces of 5 N and 8 N act at a point with an angle of 120° between them. Find the resultant and the angle it makes with the 5 N force.",
     "answer": {"resultant": (7.0, 0.05), "angle_with_5N_deg": (81.79, 0.4)}},
    {"id": "components", "source": "made up",
     "text": "A force of 20 N acts at 30° above the horizontal. Find its horizontal and vertical components.",
     "answer": {"horizontal": (17.32, 0.05), "vertical": (10.0, 0.05)}},
    {"id": "cricket", "source": "NCERT Example 3.8",
     "text": "A cricket ball is thrown at a speed of 28 m/s in a direction 30° above the horizontal. Calculate (a) the maximum height, (b) the time taken by the ball "
             "to return to the same level, and (c) the distance from the thrower to the point where the ball returns to the same level. Take g = 9.8 m/s².",
     "answer": {"max_height_m": (10.0, 0.1), "time_s": (2.86, 0.03), "range_m": (69.3, 0.5)}},
]


def node(*args, stdin=None):
    r = subprocess.run(["node", FIGTOOLS, *args], input=stdin, capture_output=True, text=True, encoding="utf-8")
    return r.stdout


def catalog():
    return [t for t in json.loads(node("catalog")) if t["tool"] in TOOLS]


ANSWER_RULE = ('"answer": {%s} (numbers only, no units)')

TOOL_PROMPT = """You are writing a worked solution for a Class 11 NCERT physics student, with ONE figure.
Draw the figure with one of these figure tools (definitions below). You only give the tool name and its params as JSON: the app draws it,
adds vectors (sum), works out components and angles, and can play the construction step by step (build: true). Do not compute coordinates
the tool can work out itself.

Figure tools:
{tools}

Problem: {problem}

Output ONLY a JSON object: {{"figure": {{"tool": "...", "params": {{...}}}}, "steps": ["short worked steps"], {answer}}}"""

SVG_PROMPT = """You are writing a worked solution for a Class 11 NCERT physics student, with ONE figure that you draw yourself as an SVG.

SVG rules:
{style}

Problem: {problem}

Output ONLY a JSON object: {{"svg": "<svg ...>...</svg>", "steps": ["short worked steps"], {answer}}}"""


def answer_keys(pr):
    return ANSWER_RULE % ", ".join(f'"{k}": number' for k in pr["answer"])


def parse_json(raw):
    t = re.sub(r"^\s*```\w*|```\s*$", "", (raw or "").strip(), flags=re.M).strip()
    m = re.search(r"\{[\s\S]*\}", t)
    return json.loads(m.group(0)) if m else None


def grade_answer(pr, got):
    out = {}
    for k, (v, tol) in pr["answer"].items():
        g = (got or {}).get(k)
        try:
            out[k] = abs(float(g) - v) <= tol
        except (TypeError, ValueError):
            out[k] = False
    return out


def figure_numbers(fig):
    """what the figure tool itself works out, flattened to a list of numbers (sizes, components, angles, readouts)"""
    res = json.loads(node("compute", "-", stdin=json.dumps(fig)) or "{}")
    if not res.get("ok"):
        return None, res.get("error") or "compute failed"
    nums = []
    r = res["result"]
    for v in r.get("vectors", []) if isinstance(r, dict) else []:
        nums += [v["mag"], abs(v["x"]), abs(v["y"]), abs(v["angle_deg"]), 90 - abs(v["angle_deg"]), abs(180 - abs(v["angle_deg"]))]
    for k, v in (r.items() if isinstance(r, dict) else []):
        if isinstance(v, str):
            nums += [float(x.replace("−", "-")) for x in re.findall(r"[−-]?\d+(?:\.\d+)?", v)]
    return nums, None


def run(tag, pr, mode):
    if mode == "tool":
        prompt = TOOL_PROMPT.format(tools="\n".join("- " + json.dumps(t, ensure_ascii=False) for t in catalog()), problem=pr["text"], answer=answer_keys(pr))
    else:
        prompt = SVG_PROMPT.format(style=STYLE, problem=pr["text"], answer=answer_keys(pr))
    raw, usage = call(tag, prompt)
    rec = {"model_tag": tag, "model": MODELS[tag]["model"], "problem": pr["id"], "mode": mode, **usage}
    try:
        data = parse_json(raw)
    except Exception as e:  # noqa: BLE001
        data, rec["parse_error"] = None, str(e)
    rec["answer_ok"] = grade_answer(pr, (data or {}).get("answer"))
    rec["answer_all_ok"] = all(rec["answer_ok"].values())
    os.makedirs(os.path.join(OUT, tag), exist_ok=True)
    if mode == "tool":
        fig = (data or {}).get("figure") or {}
        rec["figure"] = fig
        nums, err = figure_numbers(fig) if fig.get("tool") else (None, "no figure")
        rec["figure_error"] = err
        # every expected magnitude must be among the numbers the tool itself worked out (angles may be given another way)
        mags = [(k, v, tol) for k, (v, tol) in pr["answer"].items() if not k.endswith("_deg")]
        rec["figure_matches"] = bool(nums) and all(any(abs(n - v) <= tol for n in nums) for _, v, tol in mags)
        json.dump(fig, open(os.path.join(OUT, tag, f"{pr['id']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    else:
        svg = sanitize_svg((data or {}).get("svg") or "")
        rec["svg_bytes"] = len(svg.encode())
        rec["figure_error"] = None if svg else "no svg"
        open(os.path.join(OUT, tag, f"{pr['id']}.svg"), "w", encoding="utf-8").write(svg)
    rec["steps"] = (data or {}).get("steps")
    rec["answer"] = (data or {}).get("answer")
    return rec


if __name__ == "__main__":
    tags = sys.argv[1:] or list(MODELS)
    jobs = [(t, pr, m) for t in tags for pr in PROBLEMS for m in ("tool", "svg")]

    def go(job):
        t, pr, m = job
        try:
            r = run(t, pr, m)
        except Exception as e:  # noqa: BLE001
            r = {"model_tag": t, "problem": pr["id"], "mode": m, "error": f"{type(e).__name__}: {e}"}
        print(f"{r['model_tag']:5} {r['problem']:14} {r['mode']:4} answer={r.get('answer_all_ok')} fig={r.get('figure_matches', '-')} "
              f"err={r.get('figure_error') or r.get('error') or ''} in={r.get('input_tokens')} out={r.get('output_tokens')} "
              f"reason={r.get('reasoning_tokens')} ${r.get('usd')} {r.get('seconds')}s", flush=True)
        return r

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(go, jobs))
    for r in results:
        r["date"] = str(date.today())
    old = json.load(open(RUNS, encoding="utf-8")) if os.path.exists(RUNS) else []
    json.dump(old + results, open(RUNS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"problems": PROBLEMS, "results": results}, open(os.path.join(OUT, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"done in {time.time() - t0:.0f}s")
