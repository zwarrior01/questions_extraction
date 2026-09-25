"""
Reconciles staged_questions against the production `questions` table.

Rows promoted before promotion started deleting the staged row are still sitting in staging
(some carry verification_data.promoted_to_production, older ones may not). This module
cross-checks every staged row against production and, when applied:

  * deletes a staged row ONLY when a matching production row is confirmed to exist,
  * promotes verified, approved rows that are not in production yet (promotion deletes them),
  * leaves everything else (unverified, failed, needs human review, promoted-but-missing) alone
    and reports it.

A staged row matches a production row when both come from the same session (production
`batch` == staged `session_id`) and have the same question text after LaTeX normalisation.
"""
import re
from typing import Any, Dict, List, Optional, Tuple

from backend.services.supabase_service import get_supabase_client
from backend.services.verification_batch_service import normalize_latex, promote_verified_questions

PAGE_SIZE = 1000
DEFAULT_BATCH = "ai_generated_batch"


def _text_key(text: Any) -> str:
    """Whitespace/case-insensitive comparison key for question text."""
    return re.sub(r"\s+", " ", str(text or "")).strip().lower()


def _staged_text(row: Dict[str, Any]) -> str:
    outer = row.get("question_data") or {}
    return outer.get("question_text") or row.get("question_text") or ""


def _staged_batch(row: Dict[str, Any]) -> str:
    return row.get("session_id") or DEFAULT_BATCH


def _fetch_all(query_factory) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    start = 0
    while True:
        page = query_factory().range(start, start + PAGE_SIZE - 1).execute().data or []
        rows.extend(page)
        if len(page) < PAGE_SIZE:
            return rows
        start += PAGE_SIZE


def _fetch_staged(client_sb) -> List[Dict[str, Any]]:
    return _fetch_all(lambda: client_sb.table("staged_questions").select("*").order("id"))


def _fetch_production(client_sb, batches: List[str]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for i in range(0, len(batches), 50):
        chunk = batches[i:i + 50]
        rows.extend(_fetch_all(lambda: client_sb.table("questions")
                               .select("id, batch, question_text")
                               .in_("batch", chunk).order("id")))
    return rows


def _build_index(prod_rows: List[Dict[str, Any]]) -> Dict[Tuple[str, str], str]:
    by_text: Dict[Tuple[str, str], str] = {}
    for p in prod_rows:
        by_text.setdefault((p.get("batch") or DEFAULT_BATCH, _text_key(p.get("question_text"))), str(p["id"]))
    return by_text


def _find_production_match(row: Dict[str, Any], by_text) -> Optional[str]:
    raw = _staged_text(row)
    if not raw:
        return None
    batch = _staged_batch(row)
    for candidate in (normalize_latex(raw), raw):
        match = by_text.get((batch, _text_key(candidate)))
        if match:
            return match
    return None


def _classify(row: Dict[str, Any], by_text) -> Tuple[str, Optional[str]]:
    prod_id = _find_production_match(row, by_text)
    if prod_id:
        return "in_production", prod_id
    vdata = row.get("verification_data") or {}
    if vdata.get("promoted_to_production") is True or row.get("promoted_to_production") is True:
        return "marked_promoted_but_missing", None
    if row.get("verified") is True:
        if vdata.get("needs_human_review") is True:
            return "needs_human_review", None
        return "eligible_to_promote", None
    if row.get("verified") is False:
        return "failed_verification", None
    return "unverified", None


def _summarise(client_sb) -> Dict[str, Any]:
    staged = _fetch_staged(client_sb)
    batches = sorted({_staged_batch(r) for r in staged})
    by_text = _build_index(_fetch_production(client_sb, batches))
    buckets: Dict[str, List[Dict[str, Any]]] = {}
    for r in staged:
        category, prod_id = _classify(r, by_text)
        buckets.setdefault(category, []).append({
            "id": str(r["id"]),
            "production_id": prod_id,
            "session_id": r.get("session_id"),
            "question_number": r.get("question_number"),
            "question_text": _staged_text(r)[:100],
        })
    return {"total_staged": len(staged), "counts": {k: len(v) for k, v in buckets.items()}, "buckets": buckets}


def _production_ids_exist(client_sb, ids: List[str]) -> set:
    found = set()
    for i in range(0, len(ids), 100):
        res = client_sb.table("questions").select("id").in_("id", ids[i:i + 100]).execute()
        found |= {str(r["id"]) for r in res.data or []}
    return found


def reconcile_staging(apply: bool = False) -> Dict[str, Any]:
    """
    apply=False: report only (nothing is written).
    apply=True: delete staged rows already in production, promote the eligible rest, then
    re-check staging and report what is left and why.
    """
    client_sb = get_supabase_client()
    before = _summarise(client_sb)
    result: Dict[str, Any] = {"applied": apply, "before": before}
    if not apply:
        return result

    # 1. Delete rows whose production copy is confirmed, re-checking the production ids first.
    dup_rows = before["buckets"].get("in_production", [])
    existing = _production_ids_exist(client_sb, sorted({r["production_id"] for r in dup_rows}))
    deletable = [r["id"] for r in dup_rows if r["production_id"] in existing]
    deleted: List[str] = []
    for i in range(0, len(deletable), 100):
        res = client_sb.table("staged_questions").delete().in_("id", deletable[i:i + 100]).execute()
        deleted += [str(r["id"]) for r in res.data or []]
    result["deleted_already_in_production"] = len(deleted)

    # 2. Promote verified, approved rows that production does not have yet.
    eligible = [r["id"] for r in before["buckets"].get("eligible_to_promote", [])]
    promo = promote_verified_questions(question_ids=eligible) if eligible else {"promoted_count": 0, "promoted_questions": [], "failures": []}
    promoted = promo.get("promoted_questions") or []
    confirmed = _production_ids_exist(client_sb, [str(p["production_id"]) for p in promoted if p.get("production_id")])
    result["promotion"] = {
        "attempted": len(eligible),
        "promoted": len(promoted),
        "confirmed_in_production": len(confirmed),
        "failures": promo.get("failures") or [],
    }

    # 3. Cross-check: everything left in staging, and whether any of it is in production.
    after = _summarise(client_sb)
    result["after"] = after
    result["remaining_already_in_production"] = after["counts"].get("in_production", 0)
    return result


def format_report(result: Dict[str, Any]) -> str:
    labels = {
        "in_production": "already in questions table (safe to delete)",
        "eligible_to_promote": "verified, NOT in questions yet (will be promoted)",
        "marked_promoted_but_missing": "marked promoted but NOT found in questions (kept, check manually)",
        "needs_human_review": "verified but flagged for human review (kept)",
        "failed_verification": "failed verification (kept)",
        "unverified": "not verified yet (kept)",
    }

    def block(title: str, summary: Dict[str, Any]) -> List[str]:
        lines = [f"{title}: {summary['total_staged']} staged row(s)"]
        for key, label in labels.items():
            if summary["counts"].get(key):
                lines.append(f"  {summary['counts'][key]:>5}  {label}")
        return lines

    lines = block("BEFORE" if result["applied"] else "STAGING (dry run, nothing changed)", result["before"])
    if result["applied"]:
        p = result["promotion"]
        lines += [
            "",
            f"Deleted from staging (confirmed in questions): {result['deleted_already_in_production']}",
            f"Promoted now: {p['promoted']} of {p['attempted']} (confirmed in questions: {p['confirmed_in_production']})",
        ]
        for f in p["failures"]:
            lines.append(f"  promotion failed for {f['id']}: {f['error']}")
        lines += [""] + block("AFTER", result["after"])
        lines.append(f"Cross-check: staged rows still matching a questions row = {result['remaining_already_in_production']}")
    return "\n".join(lines)
