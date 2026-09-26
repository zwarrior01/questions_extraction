"""
One-off repair of the staged question bank (zero tokens). Dry run by default.

    python scripts/repair_bank.py            # report only
    python scripts/repair_bank.py --apply    # write changes to Supabase

1. Items marked verified by a "simulation-only" batch (verification bypassed) go back to pending.
2. Match-the-following keys of 1-A, 2-B, 3-C, 4-D are relabelled (paper_editor.fix_mtf_identity).
3. MCQ / MTF answer positions are balanced across the whole staged set.
4. Near-duplicates (within staging, or of a production question) are flagged for human review.
Rows already promoted to production are never touched.
"""

import argparse
import os
import sys
import zlib
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from backend.services.supabase_service import get_supabase_client  # noqa: E402
from backend.services import paper_editor as pe  # noqa: E402


def fetch_all(sb, table, cols):
    rows, start = [], 0
    while True:
        chunk = sb.table(table).select(cols).range(start, start + 999).execute().data or []
        rows += chunk
        if len(chunk) < 1000:
            return rows
        start += 1000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dup-threshold", type=float, default=0.88)
    args = ap.parse_args()

    sb = get_supabase_client()
    rows = fetch_all(sb, "staged_questions", "id,verified,verification_data,question_data,verification_batch_id")
    prod = fetch_all(sb, "questions", "question_text")
    now = datetime.now().isoformat()

    promoted = [r for r in rows if (r.get("verification_data") or {}).get("promoted_to_production")]
    work = [r for r in rows if r not in promoted and not r.get("verification_batch_id")]
    bypassed_all = [r for r in rows if r.get("verified") and "bypassed" in str((r.get("verification_data") or {}).get("remarks") or "")]
    print(f"staged {len(rows)} | promoted (untouched) {len(promoted)} | editable {len(work)} | production {len(prod)}")
    print(f"bypassed-but-verified: {len(bypassed_all)} total, "
          f"{sum(1 for r in bypassed_all if r in promoted)} of them already promoted to production")

    changes = {}  # id -> {"question_data":..., "verified":..., "verification_data":...}

    def change(r, **kw):
        c = changes.setdefault(r["id"], {})
        c.update(kw)

    # 1. reset bypassed
    for r in work:
        vd = r.get("verification_data") or {}
        if r.get("verified") and "bypassed" in str(vd.get("remarks") or ""):
            hist = list(vd.get("history") or []) + [{"timestamp": now, "status": "reset", "source": "repair_bank",
                                                     "remarks": "Verification had been bypassed (simulation batch)."}]
            vd = {**vd, "status": "pending", "remarks": None, "needs_human_review": False, "history": hist}
            change(r, verified=None, verification_data=vd)

    # 2. MTF identity keys
    qds = {r["id"]: r.get("question_data") or {} for r in work}
    mtf_fixed, mtf_skipped = 0, {}
    for r in work:
        q = qds[r["id"]]
        new, reason = pe.fix_mtf_identity(q, seed=zlib.crc32(str(r["id"]).encode()))
        if reason:
            mtf_skipped[reason] = mtf_skipped.get(reason, 0) + 1
        elif new is not q:
            qds[r["id"]] = new
            mtf_fixed += 1
    print(f"MTF identity keys fixed: {mtf_fixed}; skipped: {mtf_skipped}")

    # 3. balance answer positions over the editable set
    ids = [r["id"] for r in work]
    balanced, stats = pe.balance_answer_positions([qds[i] for i in ids], seed=2026)
    print("answer positions after balancing:", {k: v for k, v in stats.items() if k.startswith("key_")},
          f"(moved {stats['moved']} of {stats['movable']} movable)")
    for i, q in zip(ids, balanced):
        if q != (next(r for r in work if r["id"] == i).get("question_data") or {}):
            qds[i] = q
            change(next(r for r in work if r["id"] == i), question_data=q)

    # 4. near-duplicates (only generated items are flagged; exemplar originals are the reference)
    gen = [r for r in work if not str((r.get("question_data") or {}).get("source_kind") or "").startswith("ncert")]
    hits = pe.find_near_duplicates([qds[r["id"]] for r in gen], [p.get("question_text") or "" for p in prod],
                                   threshold=args.dup_threshold)
    for idx, src, sim in hits:
        r = gen[idx]
        other = (gen[int(src.split(':')[1])]["id"] if src.startswith("item:") else f"production #{src.split(':')[1]}")
        vd = dict(changes.get(r["id"], {}).get("verification_data") or r.get("verification_data") or {})
        vd.update({"status": "failed", "needs_human_review": True,
                   "remarks": f"[DUPLICATE] {sim:.0%} similar to {other}; keep one, reword or delete."})
        vd["history"] = list(vd.get("history") or []) + [{"timestamp": now, "status": "failed", "source": "repair_bank",
                                                           "remarks": vd["remarks"]}]
        change(r, verified=False, verification_data=vd)
    print(f"near-duplicates flagged: {len(hits)} "
          f"({sum(1 for _, s, _ in hits if s.startswith('item'))} within staging, "
          f"{sum(1 for _, s, _ in hits if s.startswith('ref'))} of production)")
    for idx, src, sim in hits[:5]:
        print(f"   {sim:.2f}  {str(qds[gen[idx]['id']].get('question_text'))[:90]}")

    print(f"\nrows to update: {len(changes)}" + ("" if args.apply else "  [DRY RUN -- nothing written]"))
    if args.apply:
        for rid, c in changes.items():
            if "question_data" not in c:
                c["question_data"] = qds[rid]
            qd = dict(c["question_data"])
            if "verification_data" in c:
                qd["verification_data"] = c["verification_data"]
            if "verified" in c:
                qd["verified"] = c["verified"]
            c["question_data"] = qd
            sb.table("staged_questions").update(c).eq("id", rid).execute()
        print("applied.")


if __name__ == "__main__":
    main()
