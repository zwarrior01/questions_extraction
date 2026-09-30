"""
Study-notes pipeline core, for any topic of any chapter (spec v1.1).

A topic config (cfg) carries everything the model needs:
    {"chapter": {...}, "topic": {"id", "number", "name"}, "source": "NCERT ... Section 2.4",
     "source_text": "...", "subtopics": [{"key", "id", "name"}], "concepts": [(key, label, subtopic_key)] | None,
     "out_path": ".../2.4.note.json", "tag": "..."}
If no concept list is given, the model defines 2–4 concepts per subtopic (the personal layer then maps student
answers by subtopic). Flow: write → check (structure, style, figure values, Jev coverage) → one repair → check.
"""

import io
import json
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, "backend", ".env"))
from backend.services.llm_providers import get_chat_client, provider_for_model  # noqa: E402
import generate_notes as g  # noqa: E402  (JSON parsing)

PRICES = {"muse-spark-1.3-contributor": (0.10, 0.20), "gpt-6-luna": (0.10, 0.50)}
BATCH_DISCOUNT = 0.5
SETTINGS = {"meta": {"reasoning_effort": "low", "temperature": 0.4},
            "openai": {"reasoning_effort": "low", "max_completion_tokens": 32000}}
BATCH_POLL_SECONDS = 20
BATCH_MAX_WAIT = int(os.getenv("NOTES_BATCH_MAX_WAIT", str(90 * 60)))
JEV_GAP_CONFIDENCE = 0.5


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40] or "part"


# ---------------------------------------------------------------------------- prompt
def figure_tools() -> str:
    out = subprocess.run(["node", os.path.join(HERE, "figtools.js"), "catalog"], capture_output=True, text=True,
                         encoding="utf-8", check=True).stdout
    return "\n".join("- " + json.dumps(t, ensure_ascii=False) for t in json.loads(out))


def spec_text() -> str:
    return open(os.path.join(HERE, "note_spec_v1_1.md"), encoding="utf-8").read().replace("{{FIGURE_TOOLS}}", figure_tools())


def build_prompt(cfg: dict) -> str:
    c, t = cfg["chapter"], cfg["topic"]
    subs = "\n".join(f'- key "{s["key"]}", id "{s["id"]}", name "{s["name"]}"' for s in cfg["subtopics"])
    if cfg.get("concepts"):
        cons = ("## Concepts (every key must appear in `concepts`)\n" +
                "\n".join(f'- "{k}": "{label}" (belongs in subtopic "{sub}")' for k, label, sub in cfg["concepts"]))
    else:
        cons = ("## Concepts\nDefine 2–4 concepts per subtopic: the ideas exam questions test and students get wrong. "
                "Use kebab-case keys that start with the subtopic key (e.g. \"" + cfg["subtopics"][0]["key"] + "-...\"), "
                "each with `label`, `block` (the id of the block that teaches it) and `tip` (a one-line fix).")
    return (f"{spec_text()}\n\n# Your task\n\nWrite the note for {c['subject']} Class {c['class']}, Chapter {c['number']} "
            f"{c['name']}, topic {t['number']} {t['name']}.\n\n## Subtopics (use every one exactly once, with these keys/ids/names; "
            f"order them the way the textbook teaches them)\n{subs}\n\n"
            f"{cons}\n\n## Source section (text extracted from the PDF; formulas are garbled, so rebuild them correctly)\n"
            f"<<<\n{cfg['source_text']}\n>>>\n")


def repair_prompt(body: dict, problems: list) -> str:
    return ("You wrote this study note JSON. An automatic check found the problems listed below. Fix ALL of them and "
            "return the COMPLETE corrected JSON object (same shape: concepts, intro, subtopics, recap). Keep everything "
            "that is already correct. Output ONLY the JSON.\n\nProblems:\n" + "\n".join(f"- {p}" for p in problems) +
            "\n\nThe rules you must follow:\n" + spec_text() + "\n\nYour JSON:\n" + json.dumps(body, ensure_ascii=False))


# ---------------------------------------------------------------------------- checks
def structural_problems(note: dict, cfg: dict) -> list:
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
    got = [s.get("key") for s in note.get("subtopics") or []]
    want = [s["key"] for s in cfg["subtopics"]]
    if sorted(got) != sorted(want) or len(set(got)) != len(got):
        problems.append(f"subtopics must be exactly these keys, each once: {want} (got {got})")
    for s in note.get("subtopics") or []:
        if not any(b.get("type") == "check" for b in s.get("blocks") or []):
            problems.append(f"subtopic {s.get('key')} has no check block")
    concepts = note.get("concepts") or {}
    for k in ([c[0] for c in cfg["concepts"]] if cfg.get("concepts") else []):
        if k not in concepts:
            problems.append(f"concept {k} missing")
    if not concepts:
        problems.append("concepts is empty")
    for k, c in concepts.items():
        if not isinstance(c, dict) or c.get("block") not in ids:
            problems.append(f"concept {k} -> unknown block {c.get('block') if isinstance(c, dict) else c}")
    return problems


def figure_problems(note_path: str) -> list:
    out = subprocess.run(["node", os.path.join(HERE, "figtools.js"), "check", note_path], capture_output=True, text=True,
                         encoding="utf-8").stdout or "[]"
    return [f"figure block {x['block']} ({x['tool']}): {'; '.join(x['errors'])}" for x in json.loads(out)]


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
        if core and not any(re.search(r"\b(you|your|See,|Think|Imagine|Now here|no\?|right\?)\b", b.get("text", "")) for b in core):
            probs.append(f"style: subtopic {name}: core paragraphs read like a textbook; talk to the student as in the voice examples")
    return probs


import threading  # noqa: E402

_JEV_LOCK = threading.Lock()  # the Jev SDK crashed (Windows access violation) when topics ran it in parallel


def coverage_verdicts(note: dict, source_text: str):
    """Jev: every source statement vs the note. Returns (statements, answers)."""
    with _JEV_LOCK:
        return _coverage_verdicts(note, source_text)


def _coverage_verdicts(note: dict, source_text: str):
    from typesafe_sdk import Choice
    import verify_notes as v
    statements = v.source_statements(source_text)
    note_text = {b["id"]: v.flatten(b) for _, b in v.blocks_of(note) if b.get("id")}
    qs = {f"s{i:02d}": Choice(
        instructions=f"The study note (`note`) was written from a textbook section. How does the note deal with textbook statement `statements.s{i:02d}`?",
        criteria={"covered": "The note states or clearly explains the same idea correctly",
                  "partly": "The note touches the idea but leaves out an important part of it",
                  "missing": "The note does not mention this idea at all",
                  "contradicted": "The note says something that disagrees with this statement"}) for i in range(len(statements))}
    ans = v.Jev().ask("notes coverage", {"note": note_text, "statements": {f"s{i:02d}": s for i, s in enumerate(statements)}}, qs)
    return statements, ans


def coverage_problems(note: dict, cfg: dict) -> list:
    if os.getenv("NOTES_JEV_IN_LOOP", "1") != "1":
        return []
    try:
        statements, ans = coverage_verdicts(note, cfg["source_text"])
    except Exception as e:  # Jev down must not block notes
        print(f"   Jev coverage skipped: {e}", flush=True)
        return []
    return [f"coverage: the note {'CONTRADICTS' if a.choice == 'contradicted' else 'does not fully cover'} this NCERT "
            f"statement; cover it in the right subtopic: \"{statements[int(k[1:])][:220]}\""
            for k, a in ans.items() if a.choice != "covered" and a.confidence >= JEV_GAP_CONFIDENCE]


def check(note: dict, path: str, cfg: dict) -> list:
    return structural_problems(note, cfg) + figure_problems(path) + style_problems(note) + coverage_problems(note, cfg)


def is_structural(p: str) -> bool:
    return not p.startswith(("style:", "coverage:")) and "without quick" not in p and ": level" not in p


# ---------------------------------------------------------------------------- model calls
def _usage(u, model: str, batch: bool) -> dict:
    get = (lambda k: u.get(k)) if isinstance(u, dict) else (lambda k: getattr(u, k, None))
    d = get("completion_tokens_details")
    reasoning = (d.get("reasoning_tokens") if isinstance(d, dict) else getattr(d, "reasoning_tokens", None)) if d else None
    pin, pout = get("prompt_tokens") or 0, get("completion_tokens") or 0
    price, k = PRICES.get(model, (0, 0)), (BATCH_DISCOUNT if batch else 1.0)
    return {"input_tokens": pin, "output_tokens": pout, "reasoning_tokens": reasoning,
            "usd": round((pin / 1e6 * price[0] + pout / 1e6 * price[1]) * k, 6)}


def realtime(model: str, prompt: str):
    provider = provider_for_model(model)
    t0 = time.perf_counter()
    resp = get_chat_client(provider).chat.completions.create(model=model, messages=[{"role": "user", "content": prompt}],
                                                             **SETTINGS[provider])
    info = _usage(resp.usage, model, False)
    info.update(seconds=round(time.perf_counter() - t0, 1), finish=resp.choices[0].finish_reason, mode="realtime")
    return resp.choices[0].message.content or "", info


def batch(model: str, prompt: str, resume: str = None, label: str = "notes"):
    client = get_chat_client("openai")
    t0 = time.perf_counter()
    if resume:
        b = client.batches.retrieve(resume)
    else:
        line = {"custom_id": label, "method": "POST", "url": "/v1/chat/completions",
                "body": {"model": model, "messages": [{"role": "user", "content": prompt}], **SETTINGS["openai"]}}
        f = client.files.create(file=("notes_batch.jsonl", io.BytesIO((json.dumps(line) + "\n").encode("utf-8"))), purpose="batch")
        b = client.batches.create(input_file_id=f.id, endpoint="/v1/chat/completions", completion_window="24h",
                                  metadata={"task": "study-notes", "label": label[:60]})
    print(f"   [{label}] batch {b.id}: {b.status}", flush=True)
    while b.status in ("validating", "in_progress", "finalizing"):
        if time.perf_counter() - t0 > BATCH_MAX_WAIT:
            raise TimeoutError(f"batch {b.id} still {b.status}; resume later")
        time.sleep(BATCH_POLL_SECONDS)
        b = client.batches.retrieve(b.id)
    if b.status != "completed" or not b.output_file_id:
        raise RuntimeError(f"batch {b.id} ended {b.status}")
    body = json.loads(client.files.content(b.output_file_id).text.strip().splitlines()[0])["response"]["body"]
    info = _usage(body["usage"], model, True)
    info.update(seconds=round(time.perf_counter() - t0, 1), finish=body["choices"][0].get("finish_reason"),
                mode="batch", batch_id=b.id)
    return body["choices"][0]["message"]["content"] or "", info


# ---------------------------------------------------------------------------- one topic
def finish(body: dict, cfg: dict, author: dict) -> dict:
    return {"schema": "qx-notes/v1", "id": f"{cfg['chapter']['id'][:8]}-{cfg['topic']['number']}", "status": "draft",
            "generated_on": time.strftime("%Y-%m-%d"), "reading_level": "class10-75", "language": "en",
            "source": cfg["source"], "chapter": cfg["chapter"], "topic": cfg["topic"], "author": author,
            "concepts": body.get("concepts") or {}, "intro": body.get("intro") or [],
            "subtopics": body.get("subtopics") or [], "recap": body.get("recap") or []}


def attempt(model: str, mode: str, cfg: dict, steps: list) -> tuple:
    """Write, check, repair once. Returns (note, remaining problems)."""
    call = realtime if mode == "realtime" else (lambda m, p: batch(m, p, label=f"notes-{cfg['topic']['number']}"))
    raw, info = call(model, build_prompt(cfg))
    steps.append({"step": "write", "model": model, **info})
    body = g.parse_json(raw) if raw.strip() else {}
    if not isinstance(body, dict) or not body.get("subtopics"):
        raise ValueError("model returned no usable note JSON")
    author = {"kind": "llm", "model": model, "mode": mode, "spec": "v1.1", "settings": SETTINGS[provider_for_model(model)]}

    def save(b):
        note = finish(b, cfg, author)
        os.makedirs(os.path.dirname(cfg["out_path"]), exist_ok=True)
        with open(cfg["out_path"], "w", encoding="utf-8") as fh:
            json.dump(note, fh, ensure_ascii=False, indent=1)
        return note

    note = save(body)
    problems = check(note, cfg["out_path"], cfg)
    steps.append({"step": "check", "problems": problems})
    if problems:
        raw2, info2 = call(model, repair_prompt(body, problems))
        steps.append({"step": "repair", "model": model, **info2})
        body2 = g.parse_json(raw2) if raw2.strip() else {}
        if isinstance(body2, dict) and body2.get("subtopics"):
            note = save(body2)
            problems = check(note, cfg["out_path"], cfg)
            steps.append({"step": "check after repair", "problems": problems})
    return note, problems


def run_topic(cfg: dict, primary: str, fallback: str, force_fallback: bool = False) -> dict:
    """Primary model in real time; on failure or structural problems, fallback model through the Batch API."""
    steps, used = [], None
    if not force_fallback:
        try:
            note, problems = attempt(primary, "realtime", cfg, steps)
            if any(is_structural(p) for p in problems):
                raise ValueError(f"structural problems after repair: {problems[:4]}")
            used = (primary, "realtime", problems)
        except Exception as e:
            steps.append({"step": "primary failed → fallback", "error": f"{type(e).__name__}: {e}"})
            print(f"   [{cfg['topic']['number']}] primary failed: {e}", flush=True)
    if used is None:
        note, problems = attempt(fallback, "batch", cfg, steps)
        used = (fallback, "batch", problems)
    total = {k: round(sum(s.get(k) or 0 for s in steps), 6) for k in ("input_tokens", "output_tokens", "usd", "seconds")}
    return {"topic": cfg["topic"]["number"], "model": used[0], "mode": used[1], "remaining_problems": used[2],
            "total": total, "steps": steps}
