"""Read-only: fetch the trigonometry test rows (Physics 11 Motion in a Plane, Laws of Motion) into db_pulley.json.

    python experiments/solve_db/numericals_test/pull_pulley.py

Picked 2026-10-07: Laws of Motion MCQs whose text has pulley/string/connected and numbers in the options. SELECT only.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / "backend" / ".env")
from backend.services.supabase_service import get_supabase_client  # noqa: E402

CH5 = "phy11-ch5"
IDS = {CH5: """cd1f342e-cd7e-404d-91fc-adcff290664c f5ab28dd-c7ce-4ebf-8553-29d890d0b220 06c37f49-239d-495e-b907-2ea7bb445c58
e79ec4e2-e77b-4d4e-9c7b-d58a0fd302fe e382cd94-c5dc-4814-8b85-55a8b6eb4d74 7eaf62f4-7489-46c3-99ff-5ed595e896a7
f3a5afe5-5867-4693-b3c2-d571f51554d3 21a31b2b-e795-4cc2-a53b-64bb2c6a4d8c""".split()}


def main():
    sb = get_supabase_client()
    out = []
    for bank, ids in IDS.items():
        rows = sb.table("questions").select("id, question_type, question_text, question_data").in_("id", ids).execute().data
        for r in sorted(rows, key=lambda r: ids.index(r["id"])):
            out.append({"question_number": f"db-{r['id']}", "id": r["id"], "bank": bank, "question_type": r["question_type"],
                        "question_text": r["question_text"], "question_data": r["question_data"]})
    dest = Path(__file__).with_name("db_pulley.json")
    dest.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(out)} rows -> {dest.name}")


if __name__ == "__main__":
    main()
