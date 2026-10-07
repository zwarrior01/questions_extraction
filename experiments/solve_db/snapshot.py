"""Copy a few production `questions` rows into the local JSON DB (read-only: SELECT only, nothing is written to Supabase).

    python experiments/solve_db/snapshot.py            # the ids in IDS below
    python experiments/solve_db/snapshot.py <id> ...   # other ids

Rows keep every column except `embedding`; the subtopic name rides along as `_subtopic_name` for the local UI.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / "backend" / ".env")
from backend.services.supabase_service import get_supabase_client  # noqa: E402

# Physics 11 Ch 2 numericals the engine can already solve (2026-10-07)
IDS = [
    "49e827fd-a224-47a3-a5bb-66453e0371aa",  # 30 km/h stops in 8 m → 60 km/h (letter key stale: B=16 m, text says 32 m)
    "c1b86196-5c84-4753-a332-90dc0165bff9",  # duplicate of the above, same stale letter
    "c348d9a3-9f87-4ffd-b167-79bbab682d69",  # 20 → 60 km/h in 4 h, distance
    "5bf7f4b7-23aa-44b8-a1d7-46fdcb1bd3c4",  # rest → 144 km/h in 20 s, distance (options mix cm and m)
    # Biology 11 Ch 1 The Living World (+ one Cell Cycle) theory questions, one family per format
    "550e8400-e29b-41d4-a716-446655440049", "c801a070-07a6-40e7-8810-1e7a0b41d097", "717bda27-13fc-46f3-8159-c56630da426b",
    "550e8400-e29b-41d4-a716-446655440030", "550e8400-e29b-41d4-a716-446655440025",          # assertion-reason
    "9899f67e-6623-4335-8f0c-6db4dfc3d83e", "7ba478ef-640a-4c83-875e-aa1a035ac53a",          # how many of the following
    "99676f3a-df19-43b8-9629-02727d6ae804", "df54c50b-1292-4e9e-8057-3aa47417ab14", "93673396-2120-471d-8ee9-247bd682371a",  # which statements (combination)
    "2394bddb-9584-4862-b90e-a8bad1fc455d", "f0631a9c-ef84-460c-ab60-5dce45ca5419",          # match the columns
    "e871de37-fb89-4cec-b166-78e8bbfb2205", "b8d83f0b-c11d-47a8-82c5-0f0e9e826aea", "0f9b9e25-80f5-4151-a29e-490a1327296c",
    "7bad6029-bf41-4dd5-a960-465728ce00c8", "8097d010-753d-443f-8bf0-a90ca2087826", "5cfc217f-bd7a-4b75-90ca-79ddd10cde06",  # pick the (in)correct statement
]
COLS = ("id, question_text, correct_answer, ai_hint, question_type, question_data, media_url, section_label, is_ai_generated, "
        "section_index, keywords, difficulty_level, required_keywords, subtopic_id, correct_option_index, options, time_stamp, "
        "batch, explanation, verified, verification_data, sources, is_simulation_only")


def main():
    ids = sys.argv[1:] or IDS
    sb = get_supabase_client()
    rows = sb.table("questions").select(COLS).in_("id", ids).execute().data or []
    subs = {s["id"]: s["name"] for s in sb.table("subtopics").select("id, name").in_("id", list({r["subtopic_id"] for r in rows if r.get("subtopic_id")})).execute().data or []}
    for r in rows:
        r["_subtopic_name"] = subs.get(r.get("subtopic_id"))
        r["_source"] = "production snapshot 2026-10-07"
    out = Path(__file__).parent / "local_db" / "questions_snapshot.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(sorted(rows, key=lambda r: r["id"]), indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(rows)} rows -> {out}")


if __name__ == "__main__":
    main()
