"""
Proof run of the paper-setter pipeline on one chapter (nothing is written to Supabase).

    python scripts/proof_run.py "Laws of Motion" --n 10 --exam neet --type mcq
    python scripts/proof_run.py "Laws of Motion" --n 6 --exam jee_main --type mixed

Generates a set, then audits it the way a moderation board would: format and difficulty mix,
answer-key positions, free checks (rigor gate + numeric calc), and a blind moderator pass
(the Settings verification model) that re-solves every item and re-rates its difficulty.
Writes the full set + verdicts to scripts/proof_runs/<chapter>_<exam>.json.
"""

import argparse
import collections
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from backend.services import llm_generation_service as gen  # noqa: E402
from backend.services import verification_batch_service as vbs  # noqa: E402
from backend.services.llm_providers import get_chat_client, provider_for_model  # noqa: E402
from backend.services.model_registry import get_task_model  # noqa: E402
from backend.services.question_quality import prepare_for_verification  # noqa: E402
from backend.services.supabase_service import get_supabase_client  # noqa: E402
from backend.services.taxonomy_resolver import load_chapter_catalog  # noqa: E402

TOKENS = collections.Counter()
_orig_log = gen.log_token_usage


def _count_tokens(action, model_name, items_count, response_obj):
    u = getattr(response_obj, "usage", None)
    if u is not None:
        TOKENS["gen_prompt"] += getattr(u, "prompt_tokens", 0) or 0
        TOKENS["gen_output"] += getattr(u, "completion_tokens", 0) or 0
    return _orig_log(action, model_name, items_count, response_obj)


gen.log_token_usage = _count_tokens


def moderate(questions):
    model = get_task_model("verification")
    provider = provider_for_model(model)
    items = [{"id": str(i), "question_data": q} for i, q in enumerate(questions)]
    requests, groups = vbs.build_chat_requests(items, provider)
    client = get_chat_client(provider)
    verdicts = {}
    for key, messages in requests:
        r = client.chat.completions.create(**vbs._chat_create_kwargs(provider, model, messages))
        TOKENS["mod_prompt"] += r.usage.prompt_tokens or 0
        TOKENS["mod_output"] += r.usage.completion_tokens or 0
        verdicts.update(vbs.parse_group_verdicts(r.choices[0].message.content or "", groups[key]))
    return verdicts, model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("chapter")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--exam", default="neet")
    ap.add_argument("--type", default="mcq")
    ap.add_argument("--difficulty", type=int, default=0, help="0 = the exam's real mix")
    args = ap.parse_args()

    ch = get_supabase_client().table("chapters").select("id,name").ilike("name", f"%{args.chapter}%").execute().data
    if not ch:
        sys.exit(f"No chapter matching {args.chapter!r}")
    chapter = ch[0]
    subtopics = [{"id": c["id"], "name": c["name"]} for c in load_chapter_catalog(chapter["id"])]
    print(f"Chapter: {chapter['name']} ({len(subtopics)} subtopics) | exam {args.exam} | {args.n} x {args.type}\n")

    t0 = time.time()
    qs = gen.generate_questions(topic_name=chapter["name"], chapter_id=chapter["id"], subject="Physics",
                                available_subtopics=subtopics or None, num_questions=args.n,
                                question_type=args.type, difficulty_level=args.difficulty or None,
                                exam_target=args.exam)
    t_gen = time.time() - t0

    local = {}
    for i, q in enumerate(qs):
        _, _, issues = prepare_for_verification(q)
        local[i] = issues
    to_moderate = [q for i, q in enumerate(qs) if not local[i]]
    idx_map = [i for i in range(len(qs)) if not local[i]]
    verdicts, mod_model = moderate(to_moderate) if to_moderate else ({}, "-")
    verdicts = {idx_map[int(k)]: v for k, v in verdicts.items()}

    fmt = collections.Counter(q.get("format") for q in qs)
    typ = collections.Counter(q["question_type"] for q in qs)
    declared = collections.Counter(q["difficulty_level"] for q in qs)
    rated = collections.Counter(v.get("level") for v in verdicts.values())
    keys = collections.Counter(q["correct_answer"] for q in qs if q["question_type"] == "mcq")
    passed = sum(1 for v in verdicts.values() if v["verified"])
    off = sum(1 for i, v in verdicts.items() if v.get("level") and abs(v["level"] - qs[i]["difficulty_level"]) >= 2)
    flags = sum(1 for q in qs if q.get("quality_flags"))

    print(f"\n{'=' * 70}\nSUMMARY  ({len(qs)} questions, generation {t_gen:.0f}s)")
    print(f"types {dict(typ)} | formats {dict(fmt)}")
    print(f"declared difficulty {dict(sorted(declared.items()))} | moderator-rated {dict(sorted((k, v) for k, v in rated.items() if k))}")
    print(f"MCQ key positions {dict(sorted(keys.items()))}")
    print(f"free checks: {flags} with quality flags, {sum(1 for x in local.values() if x)} blocked by local gate")
    print(f"moderator ({mod_model}): {passed}/{len(verdicts)} passed; {off} difficulty labels off by >= 2")
    print(f"tokens: generation {TOKENS['gen_prompt']} in / {TOKENS['gen_output']} out; "
          f"moderation {TOKENS['mod_prompt']} in / {TOKENS['mod_output']} out; "
          f"total {sum(TOKENS.values())} ({sum(TOKENS.values()) / max(1, len(qs)):.0f} per question)")
    for i, q in enumerate(qs):
        v = verdicts.get(i)
        status = "LOCAL:" + "; ".join(local[i]) if local[i] else (vbs.format_verdict_remarks(v) if v else "no verdict")
        print(f"  Q{i + 1} [{q['question_type']}/{q.get('format')} L{q['difficulty_level']}"
              f"{'->' + str(v.get('level')) if v and v.get('level') else ''}] {status[:80]}")

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "proof_runs")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{chapter['name'].replace(' ', '_')}_{args.exam}_{args.type}.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({"questions": qs, "verdicts": {str(k): v for k, v in verdicts.items()},
                   "local_issues": {str(k): v for k, v in local.items()}, "tokens": dict(TOKENS)},
                  fh, ensure_ascii=False, indent=1, default=str)
    print(f"\nfull set: {path}")


if __name__ == "__main__":
    main()
