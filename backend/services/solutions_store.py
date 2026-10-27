"""
Worked solutions in the database (table question_solutions, migration 20261026_question_solutions.sql).

- Reading published solutions uses the normal (anon) client: row-level security lets anyone read status = 'published'.
- Saving needs the service-role key (SUPABASE_SERVICE_ROLE_KEY), like the notes. Only the solution build
  (experiments/solution_player/tools/solspec.py publish) saves, and only a spec that passed every check.
- A new build is a new version; publishing it marks the previous published version "superseded". Nothing is deleted.

A solution is found by the question's DB id (uuid), its source key (AAK_PHY_P03_CH09_SECA_Q003) or the spec's short id
(SECA_Q003), so the page and the app can ask with whichever they have.
"""

import re
import time
from typing import Any, Dict, Optional

from backend.services import notes_store

UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)


def published_solution(key: str) -> Optional[Dict[str, Any]]:
    col = "question_id" if UUID.match(key) else ("short_id" if re.fullmatch(r"[A-Z]{4}_Q\d{3}", key) else "source_key")
    rows = notes_store._anon().table("question_solutions").select("spec").eq(col, key).eq("status", "published") \
        .limit(1).execute().data
    return rows[0]["spec"] if rows else None


def save_solution(spec: Dict[str, Any], source_key: str, *, question_id: Optional[str] = None,
                  source_hash: Optional[str] = None, publish: bool = False) -> Dict[str, Any]:
    """Store a new version of a built solution spec; with publish=True it becomes the one students see."""
    sb = notes_store._service_client()
    prev = sb.table("question_solutions").select("version").eq("source_key", source_key) \
        .order("version", desc=True).limit(1).execute().data
    version = (prev[0]["version"] + 1) if prev else 1
    now = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    if publish:   # only one published row per question (partial unique index): retire the old one first
        sb.table("question_solutions").update({"status": "superseded"}).eq("source_key", source_key) \
            .eq("status", "published").execute()
    row = {"source_key": source_key, "question_id": question_id, "short_id": spec["question_id"], "version": version,
           "status": "published" if publish else "draft", "schema_version": spec["schema_version"], "spec": spec,
           "built_by": (spec.get("computed") or {}).get("built_by"), "source_hash": source_hash,
           "published_at": now if publish else None}
    return sb.table("question_solutions").insert(row).execute().data[0]
