"""
Study-notes generation experiment: the same spec + NCERT section, written by different models.

    python experiments/notes_gen/generate_notes.py muse nano      # run one or more models
    python experiments/notes_gen/generate_notes.py --list         # show recorded runs

For each model it writes the note to frontend/notes/data/phy11-ch2-acceleration.<tag>.note.json (the notes page
can switch to it) and appends tokens / cost / time to experiments/notes_gen/runs.json. Nothing touches the database.
"""

import json
import os
import re
import sys
import time
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, "backend", ".env"))
from backend.services.llm_providers import get_chat_client  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "frontend", "notes", "data")
RUNS = os.path.join(HERE, "runs.json")

# tag -> provider, model id, $ per 1M tokens (input, output), extra create() kwargs
MODELS = {
    "muse": {"provider": "meta", "model": "muse-spark-1.3-contributor", "price": (0.10, 0.20),
             "kwargs": {"reasoning_effort": "low", "temperature": 0.4}},
    "nano": {"provider": "openai", "model": "gpt-5-nano", "price": (0.05, 0.40),
             "kwargs": {"reasoning_effort": "low", "max_completion_tokens": 32000}},
    "nano-med": {"provider": "openai", "model": "gpt-5-nano", "price": (0.05, 0.40),
                 "kwargs": {"reasoning_effort": "medium", "max_completion_tokens": 32000}},
    # GPT-6 Luna: $0.10 in / $0.01 cached / $0.50 out per 1M; reasoning none..max (default medium)
    "luna": {"provider": "openai", "model": "gpt-6-luna", "price": (0.10, 0.50),
             "kwargs": {"reasoning_effort": "low", "max_completion_tokens": 32000}},
    "luna-med": {"provider": "openai", "model": "gpt-6-luna", "price": (0.10, 0.50),
                 "kwargs": {"reasoning_effort": "medium", "max_completion_tokens": 32000}},
}

TOPIC = {
    "chapter": {"id": "f4639796-d4a8-49ff-b761-032cde9d4ee2", "number": 2, "name": "Motion in a Straight Line",
                "subject": "Physics", "class": 11},
    "topic": {"id": "c303d4c5-e6f7-4a8b-0c1d-2e3f4a5b6c7d", "number": "2.3", "name": "Acceleration"},
    "source": "NCERT Physics Class XI Part 1, Chapter 2 (Motion in a Straight Line), Section 2.3",
}
SUBTOPICS = [
    {"key": "avg-inst", "id": "f3a3e3d1-1234-4567-890a-bcdef1234567", "name": "Average vs. Instantaneous Acceleration"},
    {"key": "signs", "id": "8d4ae8b3-a39b-48f9-a08e-7bd7228dbda6", "name": "Positive, negative acceleration and retardation"},
    {"key": "zero", "id": "e4ec37c1-be9a-4e12-afbd-cfe1665ead00", "name": "Zero acceleration"},
    {"key": "graphs", "id": "f3a3e3d2-1234-4567-890a-bcdef1234567", "name": "Graphical Interpretation"},
    {"key": "area", "id": "f3a3e3d3-1234-4567-890a-bcdef1234567", "name": "Area Under the Curve"},
]
# The ideas the question bank tests (student answers are tagged with these keys), and where each belongs.
CONCEPTS = [
    ("avg-acc-formula", "Average acceleration = Δv ÷ Δt", "avg-inst"),
    ("inst-acc-derivative", "a = dv/dt (differentiate carefully)", "avg-inst"),
    ("uniform-vs-nonuniform", "Uniform vs non-uniform acceleration", "avg-inst"),
    ("sign-speeding-up", "Signs of v and a decide speeding up / slowing down", "signs"),
    ("zero-v-nonzero-a", "Zero velocity can have non-zero acceleration", "zero"),
    ("speed-vs-velocity-acc", "Constant speed ≠ zero acceleration", "zero"),
    ("vt-slope", "Slope of v–t graph = acceleration", "graphs"),
    ("xt-curvature", "Bend of x–t graph tells the sign of a", "graphs"),
    ("a-from-v-x", "Acceleration from a v–x graph", "graphs"),
    ("vt-area-displacement", "Area under v–t = displacement (not distance)", "area"),
    ("at-area-dv", "Area under a–t = change in velocity", "area"),
    ("graph-shape-conversion", "Changing one graph into another", "area"),
]


def build_prompt() -> str:
    spec = open(os.path.join(HERE, "note_spec.md"), encoding="utf-8").read()
    source = open(os.path.join(HERE, "source_2_3.txt"), encoding="utf-8").read()
    subs = "\n".join(f'- key "{s["key"]}", id "{s["id"]}", name "{s["name"]}"' for s in SUBTOPICS)
    cons = "\n".join(f'- "{k}": "{label}" (belongs in subtopic "{sub}")' for k, label, sub in CONCEPTS)
    return (f"{spec}\n\n# Your task\n\nWrite the note for {TOPIC['chapter']['subject']} Class {TOPIC['chapter']['class']}, "
            f"Chapter {TOPIC['chapter']['number']} {TOPIC['chapter']['name']}, topic {TOPIC['topic']['number']} "
            f"{TOPIC['topic']['name']}.\n\n## Subtopics (use exactly these, in this order)\n{subs}\n\n"
            f"## Concepts (every key must appear in `concepts`)\n{cons}\n\n"
            f"## Source section (text extracted from the PDF; formulas are garbled, so rebuild them correctly)\n"
            f"<<<\n{source}\n>>>\n")


def parse_json(text: str):
    text = re.sub(r"^\s*```(?:json)?|```\s*$", "", (text or "").strip(), flags=re.M)
    start, end = text.find("{"), text.rfind("}")
    raw = text[start:end + 1] if start >= 0 else text
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        import json_repair
        return json_repair.repair_json(raw, return_objects=True)


def validate(note: dict) -> list:
    """Structural problems the page would trip over (not a quality check)."""
    problems, ids = [], set()
    blocks = list(note.get("intro") or []) + [b for s in note.get("subtopics") or [] for b in s.get("blocks") or []]
    for b in blocks:
        if b.get("id") in ids:
            problems.append(f"duplicate block id {b.get('id')}")
        ids.add(b.get("id"))
        if b.get("level") not in ("core", "more"):
            problems.append(f"{b.get('id')}: level {b.get('level')!r}")
        if b.get("type") in ("definition", "formula", "trap") and not b.get("quick"):
            problems.append(f"{b.get('id')}: {b.get('type')} without quick")
        if b.get("type") == "figure" and not (b.get("template") or b.get("spec")):
            problems.append(f"{b.get('id')}: figure without template/spec")
    given = [s["key"] for s in SUBTOPICS]
    got = [s.get("key") for s in note.get("subtopics") or []]
    if got != given:
        problems.append(f"subtopics {got} != {given}")
    for s in note.get("subtopics") or []:
        if not any(b.get("type") == "check" for b in s.get("blocks") or []):
            problems.append(f"subtopic {s.get('key')} has no check block")
    for k, _, _ in CONCEPTS:
        c = (note.get("concepts") or {}).get(k)
        if not c:
            problems.append(f"concept {k} missing")
        elif c.get("block") not in ids:
            problems.append(f"concept {k} -> unknown block {c.get('block')}")
    return problems


def finish(note: dict, tag: str, author: dict) -> dict:
    """Wraps the model's body with the fields the app owns."""
    return {"schema": "qx-notes/v1", "id": f"phy11-ch2-2.3.{tag}", "status": "prototype",
            "generated_on": "2026-08-22", "reading_level": "class10-75", "language": "en",
            "source": TOPIC["source"], "chapter": TOPIC["chapter"], "topic": TOPIC["topic"], "author": author,
            "concepts": note.get("concepts") or {}, "intro": note.get("intro") or [],
            "subtopics": note.get("subtopics") or [], "recap": note.get("recap") or []}


def run(tag: str) -> dict:
    m = MODELS[tag]
    client = get_chat_client(m["provider"])
    prompt = build_prompt()
    t0 = time.perf_counter()
    resp = client.chat.completions.create(model=m["model"], messages=[{"role": "user", "content": prompt}], **m["kwargs"])
    secs = round(time.perf_counter() - t0, 1)
    u = resp.usage
    details = getattr(u, "completion_tokens_details", None)
    reasoning = getattr(details, "reasoning_tokens", None) if details else None
    usd = u.prompt_tokens / 1e6 * m["price"][0] + u.completion_tokens / 1e6 * m["price"][1]
    raw = resp.choices[0].message.content or ""
    os.makedirs(os.path.join(HERE, "raw"), exist_ok=True)
    with open(os.path.join(HERE, "raw", f"{tag}.txt"), "w", encoding="utf-8") as fh:
        fh.write(raw)
    body = parse_json(raw) if raw.strip() else {}
    note = finish(body if isinstance(body, dict) else {}, tag,
                  {"kind": "llm", "model": m["model"], "tag": tag, "settings": m["kwargs"]})
    problems = validate(note)
    with open(os.path.join(DATA, f"phy11-ch2-acceleration.{tag}.note.json"), "w", encoding="utf-8") as fh:
        json.dump(note, fh, ensure_ascii=False, indent=1)
    record = {"tag": tag, "model": m["model"], "date": str(date.today()), "seconds": secs,
              "input_tokens": u.prompt_tokens, "output_tokens": u.completion_tokens, "reasoning_tokens": reasoning,
              "visible_output_tokens": (u.completion_tokens - reasoning) if reasoning is not None else None,
              "usd": round(usd, 6), "finish_reason": resp.choices[0].finish_reason,
              "blocks": sum(len(s.get("blocks") or []) for s in note["subtopics"]) + len(note["intro"]),
              "problems": problems}
    runs = json.load(open(RUNS, encoding="utf-8")) if os.path.exists(RUNS) else []
    runs.append(record)
    with open(RUNS, "w", encoding="utf-8") as fh:
        json.dump(runs, fh, indent=1)
    return record


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--list"]:
        for r in json.load(open(RUNS, encoding="utf-8")) if os.path.exists(RUNS) else []:
            print(r)
        sys.exit()
    if args == ["--prompt"]:
        print(build_prompt())
        sys.exit()
    for tag in args or list(MODELS):
        try:
            r = run(tag)
            print(f"{tag}: {r['input_tokens']:,} in / {r['output_tokens']:,} out "
                  f"(reasoning {r['reasoning_tokens']}), ${r['usd']:.5f}, {r['seconds']}s, "
                  f"{r['blocks']} blocks, finish={r['finish_reason']}, problems={len(r['problems'])}")
            for p in r["problems"][:15]:
                print("   -", p)
        except Exception as e:  # keep going with the other model
            print(f"{tag}: FAILED {type(e).__name__}: {e}")
