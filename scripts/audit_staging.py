"""
Which staged questions already live in production? Read-only by default.

    python scripts/audit_staging.py                  # report
    python scripts/audit_staging.py --delete-safe    # back up, then delete ONLY rows proven to be in production

A staged row counts as "in production" when a `questions` row has the same normalised question text
(LaTeX/whitespace/punctuation ignored) -- preferring one from the same batch (production.batch is the
staged session_id). Rows not found in production are never deleted by this script.
"""

import argparse
import collections
import json
import os
import re
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from backend.services.supabase_service import get_supabase_client  # noqa: E402


def fetch_all(sb, table, cols):
    rows, start = [], 0
    while True:
        chunk = sb.table(table).select(cols).range(start, start + 999).execute().data or []
        rows += chunk
        if len(chunk) < 1000:
            return rows
        start += 1000


def norm(text):
    s = str(text or "").lower()
    s = re.sub(r"\\(?:text|mathrm|rm)\s*\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\[a-z]+", " ", s)
    return re.sub(r"[^a-z0-9]+", "", s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--delete-safe", action="store_true")
    args = ap.parse_args()

    sb = get_supabase_client()
    staged = fetch_all(sb, "staged_questions", "*")
    prod = fetch_all(sb, "questions", "id,question_text,batch,question_type")
    by_text = collections.defaultdict(list)
    for p in prod:
        by_text[norm(p.get("question_text"))].append(p)

    groups = collections.defaultdict(list)
    for r in staged:
        qd = r.get("question_data") or {}
        vd = r.get("verification_data") or {}
        flagged = bool(vd.get("promoted_to_production"))
        key = norm(qd.get("question_text") or r.get("question_text"))
        hits = by_text.get(key, []) if len(key) >= 20 else []
        same_batch = [p for p in hits if p.get("batch") == r.get("session_id")]
        match = (same_batch or hits or [None])[0]
        if match:
            g = "A_flagged_and_in_production" if flagged else "C_not_flagged_but_in_production"
        else:
            g = "B_flagged_but_NOT_found" if flagged else "D_not_in_production"
        groups[g].append((r, match, bool(same_batch)))

    print(f"staged rows: {len(staged)} | production rows: {len(prod)}\n")
    for g in sorted(groups):
        rows = groups[g]
        status = collections.Counter({True: "verified", False: "failed", None: "pending"}[r.get("verified")] for r, _, _ in rows)
        kinds = collections.Counter(str((r.get("question_data") or {}).get("source_kind") or "generated") for r, _, _ in rows)
        same = sum(1 for _, _, s in rows if s)
        print(f"{g}: {len(rows)}   status {dict(status)}   source {dict(kinds)}"
              + (f"   matched in same batch: {same}/{len(rows)}" if g[0] in "AC" else ""))
    for g in ("B_flagged_but_NOT_found", "D_not_in_production"):
        for r, _, _ in groups.get(g, [])[:6]:
            print(f"   {g[0]} sample: {str((r.get('question_data') or {}).get('question_text'))[:90]}")

    safe = groups["A_flagged_and_in_production"] + groups["C_not_flagged_but_in_production"]
    print(f"\nSAFE TO DELETE (proven in production): {len(safe)}   KEEP: {len(staged) - len(safe)}")

    if args.delete_safe and safe:
        backup_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups")
        os.makedirs(backup_dir, exist_ok=True)
        path = os.path.join(backup_dir, f"staged_questions_deleted_{datetime.now():%Y%m%d_%H%M%S}.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump([{"staged_row": r, "production_id": m["id"]} for r, m, _ in safe], fh, ensure_ascii=False, default=str)
        print(f"backup: {path}")
        ids = [r["id"] for r, _, _ in safe]
        for i in range(0, len(ids), 100):
            sb.table("staged_questions").delete().in_("id", ids[i:i + 100]).execute()
        left = len(fetch_all(sb, "staged_questions", "id"))
        print(f"deleted {len(ids)}; staged rows now: {left}")


if __name__ == "__main__":
    main()
