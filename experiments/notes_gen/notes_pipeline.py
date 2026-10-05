"""
Study-notes pipeline (spec v1.1): primary model in real time, fallback model through the OpenAI Batch API.

    python experiments/notes_gen/notes_pipeline.py                  # Muse first, Luna Batch only if Muse fails
    python experiments/notes_gen/notes_pipeline.py --force-fallback # skip Muse (tests the fallback end to end)
    python experiments/notes_gen/notes_pipeline.py --resume <batch_id>

Flow for either model:
    write → check (structure + style + figure values) → if problems: ONE repair round with the exact problem list
    → check again. Muse fails over to Luna if its call errors, its JSON is unusable, or structural problems remain.
Models come from the model registry task "notes" (default Muse 1.3 contributor, fallback GPT-6 Luna).
Nothing touches the database: notes go to frontend/notes/data/phy11-ch2-acceleration.<tag>.note.json and every
step's tokens / cost / time go to experiments/notes_gen/pipeline_runs.json.
"""

import io
import json
import os
import re
import subprocess
import sys
import time
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, "backend", ".env"))
from backend.services.llm_providers import get_chat_client, provider_for_model  # noqa: E402
from backend.services.model_registry import get_task_fallback, get_task_model  # noqa: E402
import generate_notes as g  # noqa: E402  (topic, subtopics, concepts, parsing, structural checks)

DATA = g.DATA
RUNS = os.path.join(HERE, "pipeline_runs.json")
# $ per 1M tokens (input, output). Batch API is half price.
PRICES = {"muse-spark-1.3-contributor": (0.10, 0.20), "gpt-6-luna": (0.10, 0.50)}
BATCH_DISCOUNT = 0.5
SETTINGS = {"meta": {"reasoning_effort": "low", "temperature": 0.4},
            "openai": {"reasoning_effort": "low", "max_completion_tokens": 32000}}
BATCH_POLL_SECONDS = 20
BATCH_MAX_WAIT = int(os.getenv("NOTES_BATCH_MAX_WAIT", str(90 * 60)))


# ---------------------------------------------------------------------------- prompt
def figure_tools() -> str:
    out = subprocess.run(["node", os.path.join(HERE, "figtools.js"), "catalog"], capture_output=True, text=True,
                         encoding="utf-8", check=True).stdout
    tools = json.loads(out)
    return "\n".join("- " + json.dumps(t, ensure_ascii=False) for t in tools)


def build_prompt() -> str:
    spec = open(os.path.join(HERE, "note_spec_v1_1.md"), encoding="utf-8").read().replace("{{FIGURE_TOOLS}}", figure_tools())
    source = open(os.path.join(HERE, "source_2_3.txt"), encoding="utf-8").read()
    subs = "\n".join(f'- key "{s["key"]}", id "{s["id"]}", name "{s["name"]}"' for s in g.SUBTOPICS)
    cons = "\n".join(f'- "{k}": "{label}" (belongs in subtopic "{sub}")' for k, label, sub in g.CONCEPTS)
    t = g.TOPIC
    return (f"{spec}\n\n# Your task\n\nWrite the note for {t['chapter']['subject']} Class {t['chapter']['class']}, "
            f"Chapter {t['chapter']['number']} {t['chapter']['name']}, topic {t['topic']['number']} {t['topic']['name']}.\n\n"
            f"## Subtopics (use exactly these, in this order)\n{subs}\n\n## Concepts (every key must appear in `concepts`)\n{cons}\n\n"
            f"## Source section (text extracted from the PDF; formulas are garbled, so rebuild them correctly)\n<<<\n{source}\n>>>\n")


def repair_prompt(note_body: dict, problems: list) -> str:
    return ("You wrote this study note JSON. An automatic check found the problems listed below. Fix ALL of them and "
            "return the COMPLETE corrected JSON object (same shape: concepts, intro, subtopics, recap). Keep everything "
            "that is already correct. Output ONLY the JSON.\n\nProblems:\n" + "\n".join(f"- {p}" for p in problems) +
            "\n\nThe rules you must follow (same spec as before):\n" +
            open(os.path.join(HERE, "note_spec_v1_1.md"), encoding="utf-8").read().replace("{{FIGURE_TOOLS}}", figure_tools()) +
            "\n\nYour JSON:\n" + json.dumps(note_body, ensure_ascii=False))


# ---------------------------------------------------------------------------- checks


def style_problems(note: dict) -> list:
    probs = []
    for s in note.get("subtopics") or []:
        blocks = s.get("blocks") or []
        text = json.dumps(blocks, ensure_ascii=False)
        name = s.get("key")
        if "==" not in text:
            probs.append(f"style: subtopic {name}: add at least one ==highlight== on the most important phrase")
        if not re.search(r"__[^_]+__", text):
            probs.append(f"style: subtopic {name}: add at least one __underline__")
        if "**" not in text:
            probs.append(f"style: subtopic {name}: bold the **key terms**")
        if not any(b.get("type") == "topper" for b in blocks):
            probs.append(f"style: subtopic {name}: add one topper block (level more) with a loose 75%-student `average` answer")
        if not any(b.get("type") == "trap" for b in blocks):
            probs.append(f"style: subtopic {name}: add at least one trap block from a real exam mistake")
        figs = [b.get("fig_id") or b.get("template") for b in blocks if b.get("type") == "figure"]
        if figs and not any("{{" + f + "." in text for f in figs if f):
            probs.append(f"style: subtopic {name}: link a paragraph to its figure with {{{{fig_id.part|words}}}}")
        core = [b for b in blocks if b.get("level") == "core" and b.get("type") == "para"]
        chatty = [b for b in core if re.search(r"\b(you|your|See,|Think|Imagine|Now here|no\?|right\?)\b", b.get("text", ""))]
        if core and not chatty:
            probs.append(f"style: subtopic {name}: core paragraphs read like a textbook; talk to the student as in the voice examples")
    return probs


def figure_problems(note_path: str) -> list:
    out = subprocess.run(["node", os.path.join(HERE, "figtools.js"), "check", note_path], capture_output=True, text=True,
                         encoding="utf-8").stdout or "[]"
    return [f"figure block {x['block']} ({x['tool']}): {'; '.join(x['errors'])}" for x in json.loads(out)]


JEV_GAP_CONFIDENCE = 0.5  # only confident gaps go to the repair round; the rest are for a human reviewer


def coverage_problems(note: dict) -> list:
    """Jev reads the note against every NCERT statement (~$0.001); confident gaps become repair instructions."""
    if os.getenv("NOTES_JEV_IN_LOOP", "1") != "1":
        return []
    try:
        from typesafe_sdk import Choice
        import verify_notes as v
        statements = v.source_statements(open(os.path.join(HERE, "source_2_3.txt"), encoding="utf-8").read())
        blocks = [b for _, b in v.blocks_of(note)]
        note_text = {b["id"]: v.flatten(b) for b in blocks if b.get("id")}
        qs = {f"s{i:02d}": Choice(
            instructions=f"The study note (`note`) was written from a textbook section. How does the note deal with textbook statement `statements.s{i:02d}`?",
            criteria={"covered": "The note states or clearly explains the same idea correctly",
                      "partly": "The note touches the idea but leaves out an important part of it",
                      "missing": "The note does not mention this idea at all",
                      "contradicted": "The note says something that disagrees with this statement"}) for i in range(len(statements))}
        ans = v.Jev().ask("pipeline coverage", {"note": note_text, "statements": {f"s{i:02d}": s for i, s in enumerate(statements)}}, qs)
    except Exception as e:  # Jev down must not block notes
        print(f"   Jev coverage skipped: {e}", flush=True)
        return []
    out = []
    for k, a in ans.items():
        if a.choice != "covered" and a.confidence >= JEV_GAP_CONFIDENCE:
            s = statements[int(k[1:])]
            out.append(f"coverage: the note {'CONTRADICTS' if a.choice == 'contradicted' else 'does not fully cover'} this NCERT statement; "
                       f"cover it in the right subtopic: \"{s[:220]}\"")
    return out


def check(note: dict, path: str) -> list:
    structural = [p for p in g.validate(note) if "figure without template/spec" not in p]
    return structural + figure_problems(path) + style_problems(note) + coverage_problems(note)


def is_structural(p: str) -> bool:
    """Problems that break the page or the personal layer. Style gaps and missing `quick`/`level` only weaken it."""
    return not p.startswith(("style:", "coverage:")) and "without quick" not in p and ": level" not in p


# ---------------------------------------------------------------------------- model calls
def usage_of(u, model: str, batch: bool) -> dict:
    d = getattr(u, "completion_tokens_details", None) if not isinstance(u, dict) else u.get("completion_tokens_details")
    reasoning = (getattr(d, "reasoning_tokens", None) if d is not None and not isinstance(d, dict) else (d or {}).get("reasoning_tokens"))
    pin = u["prompt_tokens"] if isinstance(u, dict) else u.prompt_tokens
    pout = u["completion_tokens"] if isinstance(u, dict) else u.completion_tokens
    price = PRICES.get(model, (0, 0))
    k = BATCH_DISCOUNT if batch else 1.0
    return {"input_tokens": pin, "output_tokens": pout, "reasoning_tokens": reasoning,
            "usd": round((pin / 1e6 * price[0] + pout / 1e6 * price[1]) * k, 6)}


def realtime(model: str, prompt: str):
    provider = provider_for_model(model)
    t0 = time.perf_counter()
    resp = get_chat_client(provider).chat.completions.create(
        model=model, messages=[{"role": "user", "content": prompt}], **SETTINGS[provider])
    info = usage_of(resp.usage, model, batch=False)
    info.update(seconds=round(time.perf_counter() - t0, 1), finish=resp.choices[0].finish_reason, mode="realtime")
    return resp.choices[0].message.content or "", info


def batch(model: str, prompt: str, resume: str = None):
    """One request through the OpenAI Batch API; waits (polling) until it finishes or BATCH_MAX_WAIT passes."""
    client = get_chat_client("openai")
    t0 = time.perf_counter()
    if resume:
        b = client.batches.retrieve(resume)
    else:
        line = {"custom_id": "notes-2.3", "method": "POST", "url": "/v1/chat/completions",
                "body": {"model": model, "messages": [{"role": "user", "content": prompt}], **SETTINGS["openai"]}}
        f = client.files.create(file=("notes_batch.jsonl", io.BytesIO((json.dumps(line) + "\n").encode("utf-8"))), purpose="batch")
        b = client.batches.create(input_file_id=f.id, endpoint="/v1/chat/completions", completion_window="24h",
                                  metadata={"task": "study-notes", "topic": "phy11-ch2-2.3"})
    print(f"   batch {b.id}: {b.status}", flush=True)
    while b.status in ("validating", "in_progress", "finalizing"):
        if time.perf_counter() - t0 > BATCH_MAX_WAIT:
            raise TimeoutError(f"batch {b.id} still {b.status}; resume later with --resume {b.id}")
        time.sleep(BATCH_POLL_SECONDS)
        b = client.batches.retrieve(b.id)
        print(f"   batch {b.id}: {b.status} {getattr(b, 'request_counts', '')}", flush=True)
    if b.status != "completed" or not b.output_file_id:
        err = client.files.content(b.error_file_id).text[:500] if getattr(b, "error_file_id", None) else ""
        raise RuntimeError(f"batch {b.id} ended {b.status} {err}")
    row = json.loads(client.files.content(b.output_file_id).text.strip().splitlines()[0])
    body = row["response"]["body"]
    info = usage_of(body["usage"], model, batch=True)
    info.update(seconds=round(time.perf_counter() - t0, 1), finish=body["choices"][0].get("finish_reason"),
                mode="batch", batch_id=b.id)
    return body["choices"][0]["message"]["content"] or "", info


# ---------------------------------------------------------------------------- one model, write + repair
def attempt(model: str, mode: str, tag: str, steps: list, resume: str = None):
    call = realtime if mode == "realtime" else (lambda m, p: batch(m, p, resume))
    raw, info = call(model, build_prompt())
    steps.append({"step": "write", "model": model, **info})
    body = g.parse_json(raw) if raw.strip() else {}
    if not isinstance(body, dict) or not body.get("subtopics"):
        raise ValueError("model returned no usable note JSON")
    path = os.path.join(DATA, f"phy11-ch2-acceleration.{tag}.note.json")

    def save(b):
        note = g.finish(b, tag, {"kind": "llm", "model": model, "tag": tag, "settings": {"mode": mode, **SETTINGS[provider_for_model(model)]},
                                 "spec": "v1.1"})
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(note, fh, ensure_ascii=False, indent=1)
        return note

    note = save(body)
    problems = check(note, path)
    steps.append({"step": "check", "problems": problems})
    if problems:
        raw2, info2 = (realtime if mode == "realtime" else (lambda m, p: batch(m, p)))(model, repair_prompt(body, problems))
        steps.append({"step": "repair", "model": model, **info2})
        body2 = g.parse_json(raw2) if raw2.strip() else {}
        if isinstance(body2, dict) and body2.get("subtopics"):
            note = save(body2)
            problems = check(note, path)
            steps.append({"step": "check after repair", "problems": problems})
    return note, problems, path


def main():
    args = sys.argv[1:]
    force_fb = "--force-fallback" in args
    resume = args[args.index("--resume") + 1] if "--resume" in args else None
    primary, fallback = get_task_model("notes"), get_task_fallback("notes")
    steps, result = [], {}
    used = None
    if not force_fb and not resume:
        try:
            note, problems, path = attempt(primary, "realtime", "muse-v11", steps)
            if any(is_structural(p) for p in problems):
                raise ValueError(f"structural problems after repair: {problems[:5]}")
            used = ("muse-v11", primary, "realtime", problems, path)
        except Exception as e:
            steps.append({"step": "primary failed → fallback", "error": f"{type(e).__name__}: {e}"})
            print(f"primary {primary} failed: {e}", flush=True)
    if used is None:
        from backend.services.model_registry import get_fallback_mode
        mode = "batch" if resume else get_fallback_mode()   # resuming always means an earlier batch
        tag = "luna-batch-v11" if mode == "batch" else "luna-v11"
        note, problems, path = attempt(fallback, mode, tag, steps, resume)
        used = (tag, fallback, mode, problems, path)
    tag, model, mode, problems, path = used
    total = {k: sum(s.get(k) or 0 for s in steps) for k in ("input_tokens", "output_tokens", "usd", "seconds")}
    result = {"date": str(date.today()), "tag": tag, "model": model, "mode": mode, "file": os.path.relpath(path, ROOT),
              "remaining_problems": problems, "total": total, "steps": steps}
    runs = json.load(open(RUNS, encoding="utf-8")) if os.path.exists(RUNS) else []
    with open(RUNS, "w", encoding="utf-8") as fh:
        json.dump(runs + [result], fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: result[k] for k in ("tag", "model", "mode", "total", "remaining_problems")}, ensure_ascii=False, indent=1))
    for s in steps:
        print(" ", s.get("step"), {k: s.get(k) for k in ("input_tokens", "output_tokens", "reasoning_tokens", "usd", "seconds", "batch_id") if s.get(k) is not None},
              (f"{len(s['problems'])} problems" if "problems" in s else ""), s.get("error", ""))


if __name__ == "__main__":
    main()
