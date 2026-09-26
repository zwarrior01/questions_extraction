"""
Re-verify production questions whose verification was bypassed (simulation-only batches).

    python scripts/reverify_production.py --limit 16     # pilot
    python scripts/reverify_production.py                # all remaining

Uses the Settings verification model (default muse-spark-1.3-contributor) with the same
grouped moderator prompt as staging, then writes an honest verified flag, the moderator's
remarks and difficulty rating to the production row. Option order is not changed.
"""

import argparse
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from backend.services.supabase_service import get_supabase_client  # noqa: E402
from backend.services import verification_batch_service as vbs  # noqa: E402
from backend.services.llm_providers import get_chat_client, provider_for_model  # noqa: E402
from backend.services.model_registry import get_task_model  # noqa: E402


def pending_rows(sb):
    rows, start = [], 0
    while True:
        chunk = (sb.table("questions").select("*").eq("is_simulation_only", True)
                 .range(start, start + 999).execute().data or [])
        rows += chunk
        if len(chunk) < 1000:
            break
        start += 1000
    return [r for r in rows if "bypassed" in str((r.get("verification_data") or {}).get("remarks") or "")]


def as_item(r):
    return {"id": r["id"], "question_data": {
        "question_type": r.get("question_type"), "question_text": r.get("question_text"),
        "question_data": r.get("question_data") or {}, "explanation": r.get("explanation"),
        "correct_answer": r.get("correct_answer"), "difficulty_level": r.get("difficulty_level")}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--model", default=None)
    args = ap.parse_args()

    model = get_task_model("verification", args.model)
    provider = provider_for_model(model)
    sb = get_supabase_client()
    rows = pending_rows(sb)
    if args.limit:
        rows = rows[:args.limit]
    print(f"{len(rows)} production question(s) to re-verify with {provider}:{model}")
    if not rows:
        return

    items = [as_item(r) for r in rows]
    requests, groups = vbs.build_chat_requests(items, provider)
    client = get_chat_client(provider)

    def one(req):
        key, messages = req
        for attempt in range(3):
            try:
                return key, client.chat.completions.create(**vbs._chat_create_kwargs(provider, model, messages))
            except Exception as e:
                print(f"  {key} attempt {attempt + 1} failed: {str(e)[:120]}")
                if "quota" in str(e).lower() or "insufficient" in str(e).lower():
                    sys.exit("quota/spend cap reached -- stopping.")
                time.sleep(3 * (attempt + 1))
        return key, None

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=vbs.VERIFIER_DIRECT_CONCURRENCY) as ex:
        results = list(ex.map(one, requests))

    verdicts, usage = {}, [0, 0, 0]
    for key, resp in results:
        if resp is None:
            continue
        u = resp.usage
        usage[0] += u.prompt_tokens or 0
        usage[1] += u.completion_tokens or 0
        usage[2] += u.total_tokens or 0
        verdicts.update(vbs.parse_group_verdicts(resp.choices[0].message.content or "", groups[key]))
    vbs._log_batch_usage(model, len(verdicts), *usage)

    by_id = {r["id"]: r for r in rows}
    passed = failed = relabelled = 0
    for qid, v in verdicts.items():
        r = by_id[qid]
        vdata = vbs.apply_verification_result(r.get("verification_data"), v["verified"],
                                              vbs.format_verdict_remarks(v), v["derived_answer"],
                                              source=f"reverify:{model}")
        q = vbs.apply_moderator_level({"difficulty_level": r.get("difficulty_level")}, v.get("level"), vdata)
        update = {"verified": v["verified"], "verification_data": vdata}
        if q.get("difficulty_level") != r.get("difficulty_level"):
            update["difficulty_level"] = q["difficulty_level"]
            relabelled += 1
        sb.table("questions").update(update).eq("id", qid).execute()
        passed += v["verified"]
        failed += not v["verified"]
        if not v["verified"]:
            print(f"  FAIL {vbs.format_verdict_remarks(v)[:90]} | {str(r.get('question_text'))[:70]}")

    print(f"\n{len(verdicts)}/{len(rows)} verdicts in {time.time() - t0:.0f}s: {passed} passed, {failed} failed, "
          f"{relabelled} difficulty relabelled | tokens in {usage[0]}, out {usage[1]}, total {usage[2]}")


if __name__ == "__main__":
    main()
