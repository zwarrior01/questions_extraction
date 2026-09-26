"""
Balance correct-answer positions in the production `questions` table (zero tokens). Dry run by default.

    python scripts/balance_production.py            # report only
    python scripts/balance_production.py --apply    # write

Production stores the key as text (question_data.correct_answer / correct_answer), so only the
order of question_data.options changes and answers stay correct. Balancing is done per subtopic,
so every practice set a student sees is balanced. Items whose explanation names an option by
letter are left alone (paper_editor decides).
"""

import argparse
import collections
import os
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from backend.services.supabase_service import get_supabase_client  # noqa: E402
from backend.services import paper_editor as pe  # noqa: E402


def key_positions(rows):
    c = collections.Counter()
    for r in rows:
        opts, key = pe._mcq_parts(r)
        if key in opts and opts.index(key) < 4:
            c["ABCD"[opts.index(key)]] += 1
    return dict(sorted(c.items()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    sb = get_supabase_client()
    rows, start = [], 0
    while True:
        chunk = (sb.table("questions").select("id,question_type,question_data,explanation,subtopic_id")
                 .eq("question_type", "mcq").range(start, start + 999).execute().data or [])
        rows += chunk
        if len(chunk) < 1000:
            break
        start += 1000
    print(f"{len(rows)} production MCQs; key positions before: {key_positions(rows)}")

    groups = collections.defaultdict(list)
    for r in rows:
        groups[r.get("subtopic_id")].append(r)

    updates, after = [], []
    for sub, items in groups.items():
        balanced, _ = pe.balance_answer_positions(items, seed=zlib.crc32(str(sub).encode()))
        for old, new in zip(items, balanced):
            after.append(new)
            if new["question_data"].get("options") != (old.get("question_data") or {}).get("options"):
                updates.append((old["id"], new["question_data"]))

    unmovable = sum(1 for r in rows if not pe._movable(r))
    print(f"key positions after:  {key_positions(after)}")
    print(f"{len(updates)} rows would change option order; {unmovable} left as is "
          f"(explanation names a letter, not 4 options, or key not found)")
    if args.apply:
        import json
        from datetime import datetime
        backup = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups",
                              f"production_options_{datetime.now():%Y%m%d_%H%M%S}.json")
        os.makedirs(os.path.dirname(backup), exist_ok=True)
        originals = {r["id"]: (r.get("question_data") or {}).get("options") for r in rows}
        with open(backup, "w", encoding="utf-8") as fh:
            json.dump({rid: originals[rid] for rid, _ in updates}, fh, ensure_ascii=False)
        print(f"backup of original option order: {backup}")
        for rid, qd in updates:
            sb.table("questions").update({"question_data": qd}).eq("id", rid).execute()
        print("applied.")
    else:
        print("[DRY RUN -- nothing written]")


if __name__ == "__main__":
    main()
