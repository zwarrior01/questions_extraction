"""
Step 1: shared inputs, computed ONCE so every variant starts from byte-identical data.

    python experiments/jev_test/prepare.py            # video = $JEV_TEST_VIDEO or HYQdPGN3ZXQ

captions -> 3-minute windows (production build_windows) -> Muse describe (production describe_windows,
experiment-local cache) -> teaching units (production build_units) -> chapter index (production
load_chapter_index, read-only Supabase reads). Everything lands in out/snapshot/.
"""

import json
import os
import time

import numpy as np

from common import OUT, VIDEO_ID, MuseLLM, CURRENT_RUN, patch_embeddings, save, spent

CHAPTER_BY_VIDEO = {  # read from video_subtopic_segments -> topics.chapter_id (see report, "Decisions")
    "HYQdPGN3ZXQ": "f4639796-d4a8-49ff-b761-032cde9d4ee2",   # Motion in a Straight Line
    "tx76BJIqOd4": "22a92853-a286-4b55-bbe4-5af14603ecc7",   # Units and Measurement
}


def fetch_captions(video_id: str):
    """Same language order as run_video (hi, en, en-IN) and the same any-language fallback, without the
    production helper's write into the local SQLite transcript cache."""
    path = os.path.join(OUT, "snapshot", "captions.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    from youtube_transcript_api import YouTubeTranscriptApi
    api = YouTubeTranscriptApi()
    try:
        t = api.fetch(video_id, languages=["hi", "en", "en-IN"])
        how = "hi/en/en-IN"
    except Exception:
        t = api.fetch(video_id)
        how = "fallback: any language"
    snippets = [{"text": (s.text or "").strip(), "start": float(s.start), "duration": float(s.duration)} for s in t]
    data = {"video_id": video_id, "language": getattr(t, "language_code", None),
            "is_generated": getattr(t, "is_generated", None), "how": how, "snippets": snippets}
    save("snapshot/captions.json", data)
    return data


def main():
    from backend.services import video_auto_ingest as vai
    patch_embeddings()
    CURRENT_RUN[0] = "prepare"
    chapter_id = CHAPTER_BY_VIDEO[VIDEO_ID]
    t0 = time.time()

    cap = fetch_captions(VIDEO_ID)
    windows = vai.build_windows(cap["snippets"])
    print(f"captions: {len(cap['snippets'])} snippets, language={cap['language']} generated={cap['is_generated']}; "
          f"{len(windows)} windows; over 5000 chars: {sum(len(w['text']) > 5000 for w in windows)}")

    cache_path = os.path.join(OUT, "snapshot", "describe_cache.json")
    cache = json.load(open(cache_path, encoding="utf-8")) if os.path.exists(cache_path) else {}
    llm = MuseLLM("prepare")
    parts = vai.describe_windows(windows, llm, cache=cache, on_batch=lambda c: save("snapshot/describe_cache.json", c))
    save("snapshot/describe_cache.json", cache)
    save("snapshot/describe_calls.json", llm.calls)

    units = vai.build_units(parts)
    idx = vai.load_chapter_index(chapter_id)

    save("snapshot/windows.json", windows)
    save("snapshot/parts.json", parts)
    save("snapshot/units.json", units)
    save("snapshot/index.json", {k: idx[k] for k in ("chapter_id", "topics", "tname", "subs")}
         | {"chunks": [{"id": c["id"], "topic_id": c["topic_id"], "chunk_text": c["chunk_text"]} for c in idx["chunks"]]})
    np.savez(os.path.join(OUT, "snapshot", "index_arrays.npz"), S=idx["S"], C=idx["C"], chunk_sub=idx["chunk_sub"])
    save("snapshot/meta.json", {"video_id": VIDEO_ID, "chapter_id": chapter_id, "windows": len(windows),
                                "parts": len(parts), "units": len(units), "subtopics": len(idx["subs"]),
                                "topics": len(idx["topics"]), "textbook_chunks": len(idx["chunks"]),
                                "duration_sec": windows[-1]["end"], "seconds": round(time.time() - t0, 1),
                                "describe_tokens": llm.tokens})
    print(f"{len(parts)} parts -> {len(units)} units; {len(idx['subs'])} subtopics; spent so far ${spent():.4f}")


if __name__ == "__main__":
    main()
