"""Muse drafts the WORDING of a question family from an abstract skeleton (local files only; no database writes).

    python experiments/qb/muse_draft.py experiments/qb/muse/rel_vel.skeleton.json   # one call → <name>.muse.json + log

What Muse receives: the skeleton (our own original specification: structure, numbers, ids, and "TODO: …" notes saying
what each piece of wording must do) and the writing rules below. Nothing else: no question bank rows, no Exemplar or
textbook text, no student data, no credentials (the key travels only in the request header to the provider).

What comes back is merged by PATH: only fields that were "TODO: …" in the skeleton are taken from Muse; every other
field (parameters, the calculation, mistakes' changes, truth rules, levels) stays exactly as written by us. Fields Muse
left empty or still marked TODO are reported. Claude then reviews and corrects the result before it becomes a template.

Usage is logged to experiments/qb/muse_log.json: model, prompt and completion tokens, seconds, and the cost at the
project's recorded Muse price (USD 0.10 per million input tokens, 0.20 per million output tokens, as in
backend/services/exemplar_v2.py; the price itself is not verified here).
"""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")          # META_API_KEY only; never printed
from backend.services.llm_providers import get_chat_client  # noqa: E402

MODEL = "muse-spark-1.3-contributor"
PRICE_IN, PRICE_OUT = 0.10, 0.20     # USD per million tokens (project's recorded figure)
LOG = Path(__file__).with_name("muse_log.json")

RULES = """You write the wording of ORIGINAL physics practice questions for Indian Class 11 students (NCERT level,
NEET/JEE preparation). You receive a JSON skeleton. Replace the value of EVERY string that starts with "TODO:" with
finished wording that does what the TODO says, then return the WHOLE JSON. Rules:
1. Change nothing else: keep every key, id, number, list order and every non-TODO value exactly as given.
2. Where a TODO is inside a list of one string (e.g. "assumptions"), return a list of finished strings.
3. Keep placeholders exactly: {name} (filled with a given value, e.g. {vb}, {d}, {object}, {dp_words}) and {{id}}
   (filled with a calculated number). Use only placeholders the TODO mentions or that already appear nearby.
   In stems, write the givens only as {vb}, {vr}, {d}; never write a number yourself.
4. Maths goes inside $...$ in LaTeX; in JSON, backslashes are doubled (e.g. "$\\\\sin\\\\alpha$").
5. Never state or hint at the final answer in a stem, an ask or a first hint. A first hint has no numbers.
6. Feedback on a wrong NUMBER describes it as a possibility ("This value is what dividing by ... gives"), never as
   certain knowledge of what the student did. Feedback on a wrong CHOICE explains why that option is wrong.
7. Plain, friendly, exact English for a 16-year-old. Short sentences. No exclamation marks. Original wording only:
   do not copy any textbook, exam or website.
8. Return only the JSON object, with no commentary and no code fences."""


def todo_paths(node, path=()):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from todo_paths(v, path + (k,))
    elif isinstance(node, list):
        if len(node) == 1 and isinstance(node[0], str) and node[0].startswith("TODO:"):
            yield path, "list"
        else:
            for i, v in enumerate(node):
                yield from todo_paths(v, path + (i,))
    elif isinstance(node, str) and node.startswith("TODO:"):
        yield path, "str"


def get(node, path):
    for p in path:
        node = node[p]
    return node


def put(node, path, value):
    for p in path[:-1]:
        node = node[p]
    node[path[-1]] = value


def merge(skeleton, draft):
    """Take only the TODO fields from Muse's draft; report anything missing or unfinished."""
    out, problems = json.loads(json.dumps(skeleton)), []
    for path, kind in todo_paths(skeleton):
        try:
            v = get(draft, path)
        except (KeyError, IndexError, TypeError):
            problems.append(f"{'/'.join(map(str, path))}: missing in the draft")
            continue
        good = (isinstance(v, list) and v and all(isinstance(x, str) and x.strip() and not x.startswith("TODO") for x in v)) if kind == "list" \
            else (isinstance(v, str) and v.strip() and not v.startswith("TODO"))
        if not good:
            problems.append(f"{'/'.join(map(str, path))}: not finished")
            continue
        put(out, path, v)
    return out, problems


def parse_json(text):
    """The reply's JSON object. One bounded repair: a reply that closes the object early (a stray "}" followed by more
    keys) is retried with that single brace removed, at most 3 times; anything else is reported as not valid JSON."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    body = text[text.index("{"): text.rindex("}") + 1]
    for _ in range(4):
        try:
            return json.loads(body)
        except json.JSONDecodeError as e:
            obj, end = json.JSONDecoder().raw_decode(body)
            if end >= len(body) or body[end:].lstrip()[:1] != "," or body[end - 1] != "}":
                raise e
            body = body[:end - 1] + body[end:]          # drop the one brace that closed the object too early
    return json.loads(body)


def main(path):
    sk_path = Path(path)
    skeleton = json.loads(sk_path.read_text(encoding="utf-8"))
    client = get_chat_client("meta")
    t0 = time.time()
    resp = client.chat.completions.create(model=MODEL, messages=[
        {"role": "system", "content": RULES},
        {"role": "user", "content": json.dumps(skeleton, ensure_ascii=False)}], temperature=0.4)
    secs = time.time() - t0
    text = resp.choices[0].message.content or ""
    usage = getattr(resp, "usage", None)
    pin, pout = (getattr(usage, "prompt_tokens", None), getattr(usage, "completion_tokens", None)) if usage else (None, None)
    raw = sk_path.with_suffix("").with_suffix(".muse.raw.txt")
    raw.write_text(text, encoding="utf-8")
    try:
        draft, parse_error = parse_json(text), None
    except Exception as e:  # noqa: BLE001
        draft, parse_error = {}, str(e)
    merged, problems = merge(skeleton, draft) if draft else (skeleton, ["the reply was not valid JSON"])
    sk_path.with_suffix("").with_suffix(".muse.json").write_text(json.dumps(merged, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    entry = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "skeleton": sk_path.name, "model": MODEL,
             "prompt_tokens": pin, "completion_tokens": pout, "seconds": round(secs, 1),
             "cost_usd": round((pin or 0) * PRICE_IN / 1e6 + (pout or 0) * PRICE_OUT / 1e6, 6) if pin is not None else None,
             "todo_fields": sum(1 for _ in todo_paths(skeleton)), "unfinished": len(problems), "parse_error": parse_error}
    log = json.loads(LOG.read_text(encoding="utf-8")) if LOG.exists() else {"about": __doc__.split("\n\n")[0], "calls": []}
    log["calls"].append(entry)
    LOG.write_text(json.dumps(log, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(entry, indent=1))
    for p in problems[:20]:
        print("  ", p)


def reparse(path):
    """Merge again from the saved raw reply (no model call)."""
    sk_path = Path(path)
    skeleton = json.loads(sk_path.read_text(encoding="utf-8"))
    raw = sk_path.with_suffix("").with_suffix(".muse.raw.txt").read_text(encoding="utf-8")
    merged, problems = merge(skeleton, parse_json(raw))
    sk_path.with_suffix("").with_suffix(".muse.json").write_text(json.dumps(merged, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"re-merged without a model call; unfinished: {len(problems)}")
    for p in problems[:20]:
        print("  ", p)


if __name__ == "__main__":
    reparse(sys.argv[2]) if sys.argv[1] == "--reparse" else main(sys.argv[1])
