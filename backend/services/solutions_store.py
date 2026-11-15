"""
Solutions in the database (table question_solutions, migrations 20261026_question_solutions.sql and
20261111_wordless_solutions.sql).

A question can have two published solutions, one of each kind:
- 'worked'    the worded "Check solution" page of the assignment results (schema 3.x, built by solspec)
- 'wordless'  the no-words practice solution for numericals (wsp-1 plan compiled to a player spec)

- Reading published solutions uses the normal (anon) client: row-level security lets anyone read status = 'published'.
- Saving needs the service-role key (SUPABASE_SERVICE_ROLE_KEY), like the notes. Only the solution builds save
  (experiments/solution_player/tools/solspec.py publish, and load_wordless.py), and only specs that passed every check.
- A new build is a new version of that kind; publishing it marks the previous published version of the same kind
  "superseded". Nothing is deleted.

A solution is found by the question's DB id (uuid), its source key (AAK_PHY_P03_CH09_SECA_Q003) or the spec's short id
(SECA_Q003), so the page and the app can ask with whichever they have.

Until the wordless migration is applied the table has no kind column; every row is then a worked solution, and the
reads and writes below fall back to that.
"""

import re
import time
from typing import Any, Dict, Optional

from backend.services import notes_store

UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
KINDS = ("worked", "wordless")


def _no_kind_column(e: Exception) -> bool:
    return "kind" in str(e) and ("42703" in str(e) or "does not exist" in str(e))


def _key_column(key: str) -> str:
    return "question_id" if UUID.match(key) else ("short_id" if re.fullmatch(r"[A-Z]{4}_Q\d{3}", key) else "source_key")


def published_solution(key: str, kind: str = "worked") -> Optional[Dict[str, Any]]:
    """The published spec of this kind for a question, or None."""
    q = notes_store._anon().table("question_solutions").select("spec").eq(_key_column(key), key) \
        .eq("status", "published")
    try:
        rows = q.eq("kind", kind).limit(1).execute().data
    except Exception as e:
        if kind != "worked" or not _no_kind_column(e):
            raise
        rows = notes_store._anon().table("question_solutions").select("spec").eq(_key_column(key), key) \
            .eq("status", "published").limit(1).execute().data
    return rows[0]["spec"] if rows else None


def save_solution(spec: Dict[str, Any], source_key: str, *, question_id: Optional[str] = None,
                  source_hash: Optional[str] = None, publish: bool = False, kind: str = "worked",
                  plan: Optional[Dict[str, Any]] = None, report: Optional[Dict[str, Any]] = None,
                  short_id: Optional[str] = None, schema_version: Optional[str] = None,
                  built_by: Optional[str] = None) -> Dict[str, Any]:
    """Store a new version of a built solution spec; with publish=True it becomes the one students see.

    Worked specs carry their own short id, schema version and builder; a wordless spec passes them in."""
    if kind not in KINDS:
        raise ValueError(f"unknown solution kind {kind!r}")
    if kind == "wordless" and plan is None:
        raise ValueError("a wordless solution must carry its plan")
    sb = notes_store._service_client()
    try:
        sb.table("question_solutions").select("kind").limit(1).execute()
        has_kind = True
    except Exception as e:
        if not _no_kind_column(e):
            raise
        if kind != "worked":
            raise RuntimeError("apply backend/migrations/20261111_wordless_solutions.sql before saving wordless rows")
        has_kind = False

    def same(q):   # this question's rows of this kind
        q = q.eq("source_key", source_key)
        return q.eq("kind", kind) if has_kind else q

    prev = same(sb.table("question_solutions").select("version")).order("version", desc=True).limit(1).execute().data
    version = (prev[0]["version"] + 1) if prev else 1
    now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    if publish:   # only one published row per question and kind (partial unique index): retire the old one first
        same(sb.table("question_solutions").update({"status": "superseded"})).eq("status", "published").execute()
    row = {"source_key": source_key, "question_id": question_id,
           "short_id": short_id or spec.get("question_id"), "version": version,
           "status": "published" if publish else "draft",
           "schema_version": schema_version or spec.get("schema_version"), "spec": spec,
           "built_by": built_by or (spec.get("computed") or {}).get("built_by"), "source_hash": source_hash,
           "published_at": now if publish else None}
    if has_kind:
        row.update(kind=kind, plan=plan, report=report)
    return sb.table("question_solutions").insert(row).execute().data[0]
