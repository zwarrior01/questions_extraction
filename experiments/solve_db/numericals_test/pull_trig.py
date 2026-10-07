"""Read-only: fetch the trigonometry test rows (Physics 11 Motion in a Plane, Laws of Motion) into db_trig.json.

    python experiments/solve_db/numericals_test/pull_trig.py

Picked 2026-10-07 by a regex over question text (angle, °, incline, projectile, banked, river, resultant, sin/cos/tan)
with numbers in the options, 22 + 14 rows in md5(id) order. SELECT only; nothing is written to Supabase.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / "backend" / ".env")
from backend.services.supabase_service import get_supabase_client  # noqa: E402

CH3, CH5 = "phy11-ch3", "phy11-ch5"
IDS = {CH3: """458d7a40-0f27-44fe-9366-db9c40aca1b2 ac0d05ca-c5b6-47ee-947f-49beb8c6a7ca 19855a77-eeb3-48a3-91a5-201129fb17cd
2851507c-d024-4d07-a62c-3e0eb02d1808 3037e827-c043-4371-9c93-385e969f0713 e4d150ae-6ae0-4f7f-a760-d28851f1c2c0 14c3d580-cd68-49de-801e-5ee8975a8f93
0481a4be-7bd1-4e57-abba-28e5739899d7 d3a43627-2856-4c81-8092-23f465c40009 db5b7069-5ce9-478c-84a0-19d97ffd1773 e59b2323-d0ba-430f-b724-42057363e7d8
40f51af8-797e-4f85-aa19-d036d80960d4 463ef258-abd8-4212-bfd2-9b3da8c68beb d3a43627-2856-4c81-8092-23f465c40022 679a91be-50b6-4e60-a686-b87350e02da3
d3a43627-2856-4c81-8092-23f465c4001b 573783b4-44a6-44ec-92d5-e66455dd8e0a f6beadf5-6bae-44e4-9435-fe5c269befd0 44925eff-bf74-4578-909f-320be5e227d8
f924087c-363e-46ec-91c0-eb3340378137 d3a43627-2856-4c81-8092-23f465c40015 d3a43627-2856-4c81-8092-23f465c40008""".split(),
       CH5: """f5ab28dd-c7ce-4ebf-8553-29d890d0b220 59130aeb-b20c-454e-87bd-e038a59e7129 6a49714f-1936-42b4-b6b4-2f14dae40a4e
06c37f49-239d-495e-b907-2ea7bb445c58 2dded554-4c42-4014-90b4-a9635bc9f8c9 e79ec4e2-e77b-4d4e-9c7b-d58a0fd302fe c9ae7c24-d912-4e5a-9cac-6797c72a651c
5e120a81-0af0-48c2-adbf-b4939a8adb97 7eaf62f4-7489-46c3-99ff-5ed595e896a7 c3745cc4-dd12-4ce1-9025-4fa9adacff7c 0c6a27f8-3f79-47b5-9919-8dbe760be280
4565ba19-2bb8-4aec-ab18-1741406a149a f4dc9209-387a-4c9a-8d6b-f397a3760fe5 b50fcd41-45d3-4044-b766-ca4b1b92fb22""".split()}


def main():
    sb = get_supabase_client()
    out = []
    for bank, ids in IDS.items():
        rows = sb.table("questions").select("id, question_type, question_text, question_data").in_("id", ids).execute().data
        for r in sorted(rows, key=lambda r: ids.index(r["id"])):
            out.append({"question_number": f"db-{r['id']}", "id": r["id"], "bank": bank, "question_type": r["question_type"],
                        "question_text": r["question_text"], "question_data": r["question_data"]})
    dest = Path(__file__).with_name("db_trig.json")
    dest.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"{len(out)} rows -> {dest.name}")


if __name__ == "__main__":
    main()
