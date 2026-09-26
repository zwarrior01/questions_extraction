"""
Dry run of the automatic video pipeline against videos already ingested through Path 2.

    python scripts/test_auto_ingest.py HYQdPGN3ZXQ tx76BJIqOd4

Nothing is written to Supabase. For each video: agreement with the stored Path 2 topics (raw, and
merge-aware = custom duplicate topics counted as their NCERT equivalent), coverage, rows with roles and
sub-segments, discovered subtopics/topics, how many pieces embeddings settled without an LLM call,
and tokens. Full results go to scripts/proof_runs/auto_ingest_<video>.json.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

from backend.services.supabase_service import get_supabase_client  # noqa: E402
from backend.services import video_auto_ingest as vai  # noqa: E402

# custom (Path 2) topic -> NCERT topic it duplicates, used only for the merge-aware score
MERGE = {
    "introduction and mechanics foundations": "2.1 introduction",
    "distance and displacement": "2.1 introduction",
    "acceleration and calculus basics": "2.3 acceleration",
    "graphical analysis of motion": "2.3 acceleration",
    "introduction to units and measurements": "1.2 the international system of units",
    "accuracy, precision, and errors": "1.3 significant figures",
}


def canon(name):
    n = str(name or "").strip().lower()
    return MERGE.get(n, n)


def main():
    sb = get_supabase_client()
    for yid in sys.argv[1:]:
        vr = sb.table("video_resources").select("id,title").eq("youtube_video_id", yid).execute().data[0]
        gold = sb.table("video_subtopic_segments").select("topic_id,start_seconds,end_seconds").eq("video_id", vr["id"]).execute().data
        chapter_id = sb.table("topics").select("chapter_id").eq("id", gold[0]["topic_id"]).execute().data[0]["chapter_id"]
        idx = vai.load_chapter_index(chapter_id)
        tname = idx["tname"]

        def progress(stage, frac):
            print(f"\r   {stage} {frac:5.0%}", end="", flush=True)

        res = vai.run_video(yid, chapter_id, progress=progress, chapter_index=idx)
        print()
        rows, st = res["rows"], res["stats"]

        def topic_at(t):
            for r in rows:
                for rg in r["ranges"]:
                    if vai.to_sec(rg["start"]) <= t < vai.to_sec(rg["end"]):
                        return r["topic_name"]
            return None

        raw = merged = total = 0
        for g in gold:
            for t in range(int(g["start_seconds"] or 0), int(g["end_seconds"] or 0), 30):
                pred = topic_at(t)
                total += 1
                raw += pred == tname.get(g["topic_id"])
                merged += canon(pred) == canon(tname.get(g["topic_id"]))
        covered = sum(1 for t in range(0, res["duration_sec"], 30) if topic_at(t))
        gold_cov = sum(int(g["end_seconds"] or 0) - int(g["start_seconds"] or 0) for g in gold)

        print(f"\n{'=' * 78}\n{vr['title'][:70]}  ({res['duration_sec'] / 3600:.1f} h)")
        print(f"agreement with Path 2: raw {raw / max(1, total):.0%}, merge-aware {merged / max(1, total):.0%}  ({total} samples)")
        print(f"coverage: new pipeline {covered * 30 / res['duration_sec']:.0%} of the video | Path 2 {gold_cov / res['duration_sec']:.0%}")
        print(f"pieces {st['pieces']} (offtopic {st['offtopic']}) | settled by embeddings {st['accepted_by_embedding']}, "
              f"by LLM {st['matched_by_llm']}, fallback {st['fallback']}, new {st['new_pieces']}, "
              f"new->existing {st['mapped_to_existing_after_discovery']}, out of scope {st['out_of_scope']}")
        print(f"rows {st['rows']} (Path 2 stored {len(gold)}) | proposals {st['proposals']} | "
              f"tokens {st['llm_tokens']} total {sum(st['llm_tokens'].values()):,} | {st['seconds']} s | "
              f"transcript {st['transcript_chars']:,} chars after squeeze")
        for r in rows:
            flag = "  [NEW TOPIC]" if r["is_new_topic"] else ""
            print(f"\n  ROW {r['topic_name']}{flag}   main {vai.hms(r['start'])}-{vai.hms(r['end'])}   conf {r['confidence']}")
            print(f"      ranges: " + ", ".join(f"{g['start']}-{g['end']} {g['role']}" for g in r["ranges"]))
            for s in r["segments"]:
                q = f" q={s['question_types']}" if s["question_types"] else ""
                new = " (NEW subtopic)" if s.get("new_subtopic") else ""
                print(f"      {s['start_timestamp']}-{s['end_timestamp']} [{s['type']}/{s['role']}] {s['label']}{new}{q}")
            if r.get("concept_summary"):
                print(f"      summary: {r['concept_summary'][:220]}")
        for p in res["proposals"]:
            print(f"\n  PROPOSAL {'new topic' if not p['parent_topic_id'] else 'new subtopic'}: "
                  f"{p['topic_name']} > {p['subtopic_name']}  ({p['duration'] // 60} min, textbook support "
                  f"{p['book_support']:.2f}, nearest existing: {p.get('nearest_existing')})")
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "proof_runs", f"auto_ingest_{yid}.json")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump({k: v for k, v in res.items()}, fh, ensure_ascii=False, indent=1, default=str)
        print(f"\n  full result: {out}")


if __name__ == "__main__":
    main()
