"""Trial: generate one chapter's questions WITH solve records and check them (nothing is written to Supabase).

    python experiments/solve_db/gen_trial.py                 # Physics 11 Ch 2, the default runs below
    node experiments/solve_db/check_generated.js experiments/solve_db/gen_trial/<file>.json

generate_questions() runs exactly as in production (same prompts, editor stage, rigor gate) with solve_records=True
and auto_stage_supabase=False; the database is only read (subtopics, textbook, bank context). Output goes to
experiments/solve_db/gen_trial/. Token use is read back from backend/token_usage_log.csv.
"""
import csv
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / "backend" / ".env")
from backend.routers.generation import _chapter_available_subtopics  # noqa: E402
from backend.services.llm_generation_service import generate_questions  # noqa: E402
from backend.services.supabase_service import get_supabase_client  # noqa: E402

CHAPTER_ID = "f4639796-d4a8-49ff-b761-032cde9d4ee2"   # Physics 11 Ch 2 Motion in a Straight Line
RUNS = [
    {"label": "neet_mixed", "question_type": "mixed", "num_questions": 10, "exam_target": "neet"},
    {"label": "jee_mixed", "question_type": "mixed", "num_questions": 8, "exam_target": "jee_main"},
    {"label": "mtf", "question_type": "mtf", "num_questions": 2, "exam_target": "neet"},
    {"label": "tof", "question_type": "tof", "num_questions": 2, "exam_target": "neet"},
    {"label": "theory", "question_type": "theory", "num_questions": 2, "exam_target": "neet"},
]
LOG = ROOT / "backend" / "token_usage_log.csv"


def log_rows():
    with open(LOG, encoding="utf-8") as f:
        return list(csv.reader(f))


def main():
    sb = get_supabase_client()
    chapter = sb.table("chapters").select("name").eq("id", CHAPTER_ID).execute().data[0]["name"].strip()
    subs = _chapter_available_subtopics(CHAPTER_ID)
    out_dir = Path(__file__).parent / "gen_trial"
    out_dir.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    before = len(log_rows())
    everything = []
    for run in RUNS:
        t0 = time.time()
        qs = generate_questions(
            topic_name=chapter, chapter_id=CHAPTER_ID, subject="Physics", available_subtopics=subs,
            num_questions=run["num_questions"], question_type=run["question_type"], exam_target=run["exam_target"],
            session_id=f"solve_trial_{stamp}", auto_stage_supabase=False, solve_records=True,
        )
        for q in qs:
            q["question_number"] = f"{run['label']}-{q['question_number']}"
            q["sources"] = None   # bulky, not needed for the check
        everything += qs
        print(f"[trial] {run['label']}: {len(qs)} questions in {time.time() - t0:.0f} s")
    path = out_dir / f"phy11_ch2_{stamp}.json"
    path.write_text(json.dumps(everything, indent=1, ensure_ascii=False), encoding="utf-8")
    new = log_rows()[before:]
    usage = [{"action": r[1], "model": r[2], "items": r[3], "prompt": int(r[4]), "output": int(r[5])} for r in new if len(r) > 5]
    (out_dir / f"phy11_ch2_{stamp}.usage.json").write_text(json.dumps(usage, indent=1), encoding="utf-8")
    print(f"[trial] {len(everything)} questions -> {path}")
    print(f"[trial] tokens: prompt {sum(u['prompt'] for u in usage)}, output {sum(u['output'] for u in usage)} over {len(usage)} calls")
    subprocess.run(["node", str(Path(__file__).parent / "check_generated.js"), str(path)], check=False)


if __name__ == "__main__":
    main()
