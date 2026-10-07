"""Ask the generation model for solve records only, for questions that already exist (no regeneration).

    python experiments/solve_db/rewrite_records.py <questions.json> <out.json> [question_number ...]

Questions are grouped by their chapter bank ("bank" field: a key of frontend/notes/data/solve/formula_banks.json);
each group's prompt carries that bank (formula ids, symbols with meanings and SI units, constants), so the record
uses the same symbols as the student's board. Up to 12 questions per call, 4 calls at a time.
Writes {question_number: solve} to <out.json>; check it with
    node experiments/solve_db/check_generated.js <questions.json> --records <out.json>
Nothing is written to Supabase. Token use goes to backend/token_usage_log.csv like every generation call.
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / "backend" / ".env")
from backend.services.llm_generation_service import _chat_with_fallback, get_meta_client  # noqa: E402
from backend.services.model_registry import get_task_model  # noqa: E402
from backend.services.solve_records import SOLVE_RECORD_BLOCK  # noqa: E402
from backend.services.token_logger import log_token_usage  # noqa: E402

BANKS = json.loads((ROOT / "frontend/notes/data/solve/formula_banks.json").read_text(encoding="utf-8"))
CHUNK, WORKERS = 6, 4


def bank_block(key):
    b = BANKS.get(key)
    if not b:
        return ""
    lines = [f"FORMULA BANK: {b['title']} (Class {b['class']}). Use ONLY these symbol ids in \"given\", \"find\" and \"total\";",
             "\"formulas\" may list only these formula ids. When the question needs a relation that is not here, write",
             "{\"kind\": \"numerical\", \"formula_text\": ...} instead.", "Formulas:"]
    lines += [f"- {f['id']}: {f['name']}: ${f['latex']}$" for f in b["formulas"]]
    lines.append("Symbols (id → printed, meaning, SI unit):")
    lines += [f"- {s['id']} → {s['tex']}, {s['name']}, {s['si_unit']}" for s in b["symbols"]]
    if b["constants"]:
        lines.append("Constants (the standard value is used unless the question states its own; then give it as a given):")
        lines += [f"- {c['id']} = {c['value']}" for c in b["constants"]]
    return "\n".join(lines)


def entry(q):
    qd = q.get("question_data") or {}
    e = {"question_number": q["question_number"], "question_type": q["question_type"], "question_text": q["question_text"]}
    if qd.get("options"):
        e["options"] = qd["options"]
        e["correct_answer"] = qd.get("correct_answer")
    if qd.get("blanks"):
        e["blank"] = {k: qd["blanks"][0].get(k) for k in ("correct", "unit")}
    return e


def call(bank, chunk, model):
    system = ("You write solve records for existing exam questions. You never change a question.\n\n" + SOLVE_RECORD_BLOCK.strip()
              + "\n\n" + bank_block(bank)
              + "\n\nOUTPUT: ONLY a JSON object {\"<question_number>\": <solve object>} with one entry per question, no commentary.")
    user = "Write the solve record for each question:\n" + json.dumps([entry(q) for q in chunk], ensure_ascii=False, indent=1)
    t0 = time.time()
    resp, used = _chat_with_fallback(get_meta_client(), [{"role": "system", "content": system}, {"role": "user", "content": user}], model, "Solve records")
    log_token_usage(action=f"Solve records only ({bank}, {len(chunk)} questions)", model_name=used, items_count=len(chunk), response_obj=resp)
    text = (resp.choices[0].message.content or "").strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1].rsplit("```", 1)[0]
    import json_repair
    records = json_repair.loads(text) or {}
    u = getattr(resp, "usage", None)
    usage = {"bank": bank, "n": len(chunk), "prompt": getattr(u, "prompt_tokens", 0), "output": getattr(u, "completion_tokens", 0), "s": round(time.time() - t0)}
    print(f"  {bank}: {len(records)}/{len(chunk)} records in {usage['s']} s, tokens {usage['prompt']} + {usage['output']}", flush=True)
    return records, usage


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    wanted = set(sys.argv[3:])
    items = [q for q in json.loads(src.read_text(encoding="utf-8")) if not wanted or q["question_number"] in wanted]
    groups = {}
    for q in items:
        groups.setdefault(q.get("bank"), []).append(q)
    jobs = [(bank, qs[i:i + CHUNK]) for bank, qs in groups.items() for i in range(0, len(qs), CHUNK)]
    model = get_task_model("generation")
    print(f"{len(items)} questions, {len(jobs)} calls ({model})", flush=True)
    records, usage = {}, []
    with ThreadPoolExecutor(WORKERS) as pool:
        for recs, u in pool.map(lambda j: call(j[0], j[1], model), jobs):
            records.update(recs)
            usage.append(u)
    out.write_text(json.dumps(records, indent=1, ensure_ascii=False), encoding="utf-8")
    out.with_suffix(".usage.json").write_text(json.dumps(usage, indent=1), encoding="utf-8")
    print(f"{len(records)} records -> {out}; tokens prompt {sum(u['prompt'] for u in usage)}, output {sum(u['output'] for u in usage)}")


if __name__ == "__main__":
    main()
