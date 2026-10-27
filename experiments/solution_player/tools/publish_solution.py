"""Save a built, checked solution into the database (table question_solutions), like the notes pipeline saves notes.

    # 1. build and check (needs sympy):   ~/manim-test/.venv/bin/python tools/solspec.py build SECA_Q003
    # 2. save it (needs supabase + SUPABASE_SERVICE_ROLE_KEY in .env), from the repo root:
    .venv/bin/python experiments/solution_player/tools/publish_solution.py SECA_Q003 --dry-run    # checks only
    .venv/bin/python experiments/solution_player/tools/publish_solution.py SECA_Q003              # as a draft
    .venv/bin/python experiments/solution_player/tools/publish_solution.py SECA_Q003 --publish    # students see it
    .venv/bin/python experiments/solution_player/tools/publish_solution.py SECA_Q003 --publish --question-id <uuid>

Refuses to save a file the build did not write, or a build older than its authored spec (questions/<id>.json changed
since): rebuild first. The row is keyed by source.source_key (the CSV key, e.g. AAK_PHY_P03_CH09_SECA_Q003);
--question-id links it to the questions row once that question is in the database.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, REPO)


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    qid, publish = argv[0], "--publish" in argv
    question_id = argv[argv.index("--question-id") + 1] if "--question-id" in argv else None
    built = os.path.join(REPO, "frontend", "solution", "data", qid + ".json")
    authored = os.path.join(HERE, "..", "questions", qid + ".json")
    spec = json.load(open(built))
    comp = spec.get("computed") or {}
    if not str(comp.get("built_by", "")).startswith("solspec-3"):
        sys.exit(f"{built}: not written by solspec 3.x; run solspec.py build first")
    src = json.load(open(authored))
    body = {k: v for k, v in src.items() if k != "computed"}
    if hashlib.md5(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest() != comp.get("source_hash"):
        sys.exit(f"{qid}: questions/{qid}.json changed since the last build; run solspec.py build {qid} first")
    key = (spec.get("source") or {}).get("source_key")
    if not key:
        sys.exit(f"{qid}: source.source_key is missing (the CSV key, e.g. AAK_PHY_P03_CH09_SECA_Q003)")
    if "--dry-run" in argv:
        print(f"{qid}: ok to save as {key} ({'published' if publish else 'draft'}), {len(json.dumps(spec)) // 1024} KB; dry run, nothing written")
        return
    from dotenv import load_dotenv
    load_dotenv(os.path.join(REPO, ".env"))
    load_dotenv(os.path.join(REPO, "backend", ".env"))
    from backend.services import solutions_store
    row = solutions_store.save_solution(spec, key, question_id=question_id, source_hash=comp["source_hash"], publish=publish)
    print(f"{qid}: saved {key} version {row['version']} as {row['status']}")


if __name__ == "__main__":
    main(sys.argv[1:])
