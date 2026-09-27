import uuid
import pytest
from backend.services.supabase_service import get_supabase_client
from backend.services.review_queue_service import apply_review_decision
from backend.services.embedding_service import backfill_video_subtopic_segments_embeddings


def test_video_segment_embedding_at_approval_and_backfill():
    sb = get_supabase_client()
    
    ch_res = sb.table("chapters").select("id").limit(1).execute()
    assert ch_res.data, "No chapter found in DB"
    chapter_id = ch_res.data[0]["id"]

    vid_res = sb.table("video_resources").select("id").limit(1).execute()
    assert vid_res.data, "No video resource found in DB"
    video_id = vid_res.data[0]["id"]

    created_topic_ids = []
    created_subtopic_ids = []
    created_candidate_ids = []
    created_segment_ids = []

    try:
        # 1. Test Approval with New Topic & Subtopic -> Video segment receives embedding
        cand_id1 = str(uuid.uuid4())
        created_candidate_ids.append(cand_id1)
        test_topic_name = f"__Test_SegEmb_Topic_{uuid.uuid4().hex[:6]}"
        test_subtopic_name = f"__Test_SegEmb_Sub_{uuid.uuid4().hex[:6]}"

        sb.table("subtopic_match_candidates").insert({
            "id": cand_id1,
            "entity_type": "topic",
            "kind": "agent_ingest",
            "chapter_id": chapter_id,
            "source_video_id": video_id,
            "start_seconds": 9100,
            "end_seconds": 9200,
            "confidence": 0.0,
            "low_confidence": True,
            "new_subtopic_label": "Unmatched Segment 1",
            "agent_ingest_payload": {
                "key_concepts_summary": "Detailed summary covering units of measurement, physical quantities, and dimensional analysis.",
                "segments": [{"label": "Intro to Units", "start_timestamp": "01:40", "end_timestamp": "03:20", "type": "concept"}]
            },
            "status": "pending"
        }).execute()

        res1 = apply_review_decision(
            allow_similar_name=True,  # synthetic __Test_ names are intentionally alike
            item_id=cand_id1,
            decision="approve",
            proposed_name=test_topic_name,
            proposed_subtopic_name=test_subtopic_name
        )
        assert res1["status"] == "approved"
        seg_id1 = res1["video_segment_id"]
        created_segment_ids.append(seg_id1)

        # Verify video_subtopic_segments has non-null embedding
        seg_row1 = sb.table("video_subtopic_segments").select("*").eq("id", seg_id1).execute().data[0]
        assert seg_row1["embedding"] is not None
        assert "units of measurement" in seg_row1["description"]

        # Track created taxonomy
        created_topic_ids.append(seg_row1["topic_id"])
        created_subtopic_ids.append(seg_row1["subtopic_id"])

        # 2. Test Approval on Existing Match -> Video segment receives embedding
        cand_id2 = str(uuid.uuid4())
        created_candidate_ids.append(cand_id2)
        sb.table("subtopic_match_candidates").insert({
            "id": cand_id2,
            "entity_type": "topic",
            "kind": "agent_ingest",
            "chapter_id": chapter_id,
            "source_video_id": video_id,
            "start_seconds": 9210,
            "end_seconds": 9300,
            "confidence": 0.88,
            "low_confidence": False,
            "new_subtopic_label": "Matched Segment 2",
            "matched_topic_id": seg_row1["topic_id"],
            "matched_subtopic_id": seg_row1["subtopic_id"],
            "agent_ingest_payload": {
                "key_concepts_summary": "Practical examples and exercises for dimensional formulas and dimensional consistency.",
            },
            "status": "pending"
        }).execute()

        res2 = apply_review_decision(
            allow_similar_name=True,  # synthetic __Test_ names are intentionally alike
            item_id=cand_id2,
            decision="approve"
        )
        assert res2["status"] == "approved"
        seg_id2 = res2["video_segment_id"]
        created_segment_ids.append(seg_id2)

        seg_row2 = sb.table("video_subtopic_segments").select("*").eq("id", seg_id2).execute().data[0]
        assert seg_row2["embedding"] is not None
        assert "dimensional formulas" in seg_row2["description"]

        # 3. Test Approval with empty description -> Gracefully proceeds without error
        cand_id3 = str(uuid.uuid4())
        created_candidate_ids.append(cand_id3)
        sb.table("subtopic_match_candidates").insert({
            "id": cand_id3,
            "entity_type": "topic",
            "kind": "agent_ingest",
            "chapter_id": chapter_id,
            "source_video_id": video_id,
            "start_seconds": 9310,
            "end_seconds": 9400,
            "confidence": 0.85,
            "matched_topic_id": seg_row1["topic_id"],
            "matched_subtopic_id": seg_row1["subtopic_id"],
            "new_subtopic_label": "Matched Segment 3",
            "agent_ingest_payload": {},
            "status": "pending"
        }).execute()

        res3 = apply_review_decision(
            allow_similar_name=True,  # synthetic __Test_ names are intentionally alike
            item_id=cand_id3,
            decision="approve"
        )
        assert res3["status"] == "approved"
        seg_id3 = res3["video_segment_id"]
        created_segment_ids.append(seg_id3)

        seg_row3 = sb.table("video_subtopic_segments").select("*").eq("id", seg_id3).execute().data[0]
        assert seg_row3["id"] == seg_id3

        # 4. Test backfill function idempotency
        backfill_res = backfill_video_subtopic_segments_embeddings()
        assert backfill_res["status"] in ("success", "already_completed")

        print("PASS: All video segment embedding tests passed successfully.")

    finally:
        # Cleanup
        for sid in created_segment_ids:
            try: sb.table("video_subtopic_segments").delete().eq("id", sid).execute()
            except Exception: pass
        for cid in created_candidate_ids:
            try: sb.table("subtopic_match_candidates").delete().eq("id", cid).execute()
            except Exception: pass
        for stid in created_subtopic_ids:
            try: sb.table("subtopics").delete().eq("id", stid).execute()
            except Exception: pass
            try: sb.table("topic_subtopic_embeddings").delete().eq("subtopic_id", stid).execute()
            except Exception: pass
        for tid in created_topic_ids:
            try: sb.table("topics").delete().eq("id", tid).execute()
            except Exception: pass
            try: sb.table("topic_subtopic_embeddings").delete().eq("topic_id", tid).execute()
            except Exception: pass
