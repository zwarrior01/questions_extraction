import os
import uuid
import pytest
from backend.services.supabase_service import get_supabase_client
from backend.services.review_queue_service import apply_review_decision

def test_create_new_topic_and_subtopic_flow():
    sb = get_supabase_client()
    
    # 1. Fetch a real chapter and video
    ch_res = sb.table("chapters").select("id").limit(1).execute()
    assert ch_res.data, "No chapter found in DB"
    chapter_id = ch_res.data[0]["id"]

    vid_res = sb.table("video_resources").select("id").limit(1).execute()
    assert vid_res.data, "No video resource found in DB"
    video_id = vid_res.data[0]["id"]

    created_topic_ids = []
    created_subtopic_ids = []
    created_segment_ids = []
    created_candidate_ids = []

    try:
        # -------------------------------------------------------------
        # TEST 1: Full New Topic + Subtopic on Plain Unmatched Item
        # -------------------------------------------------------------
        test_topic_name = f"__Test_Topic_{uuid.uuid4().hex[:6]}"
        test_subtopic_name = f"__Test_Subtopic_{uuid.uuid4().hex[:6]}"

        cand_row1 = {
            "entity_type": "topic",
            "kind": "agent_ingest",
            "chapter_id": chapter_id,
            "source_video_id": video_id,
            "start_seconds": 100,
            "end_seconds": 200,
            "confidence": 0.0,
            "low_confidence": True,
            "new_subtopic_label": test_topic_name,
            "matched_topic_id": None,
            "matched_subtopic_id": None,
            "proposed_action": None, # Plain unmatched, NOT new_topic_candidate!
            "status": "pending",
            "agent_ingest_payload": {
                "key_concepts_summary": "Test concept summary for new topic creation.",
                "segments": [{"label": "Intro", "type": "concept", "start_timestamp": "01:40", "end_timestamp": "03:20"}]
            }
        }
        cand_res1 = sb.table("subtopic_match_candidates").insert(cand_row1).execute()
        item1_id = cand_res1.data[0]["id"]
        created_candidate_ids.append(item1_id)

        # Apply review decision with proposed_name and proposed_subtopic_name
        res1 = apply_review_decision(
            allow_similar_name=True,  # synthetic __Test_ names are intentionally alike
            item_id=item1_id,
            decision="approve",
            proposed_name=test_topic_name,
            proposed_subtopic_name=test_subtopic_name
        )
        assert res1["status"] == "approved"
        assert res1["video_segment_id"] is not None
        created_segment_ids.append(res1["video_segment_id"])

        # Verify topic was created in topics table
        t_res = sb.table("topics").select("*").eq("name", test_topic_name).execute()
        assert len(t_res.data) == 1
        new_topic_id = t_res.data[0]["id"]
        created_topic_ids.append(new_topic_id)

        # Verify subtopic was created in subtopics table
        s_res = sb.table("subtopics").select("*").eq("name", test_subtopic_name).execute()
        assert len(s_res.data) == 1
        new_subtopic_id = s_res.data[0]["id"]
        created_subtopic_ids.append(new_subtopic_id)
        assert s_res.data[0]["topic_id"] == new_topic_id

        # Verify topic_subtopic_embeddings table has both rows with valid embeddings and exactly one entity set
        emb_t = sb.table("topic_subtopic_embeddings").select("*").eq("topic_id", new_topic_id).execute()
        assert len(emb_t.data) == 1
        assert emb_t.data[0]["subtopic_id"] is None
        assert emb_t.data[0]["name"] == test_topic_name

        emb_s = sb.table("topic_subtopic_embeddings").select("*").eq("subtopic_id", new_subtopic_id).execute()
        assert len(emb_s.data) == 1
        assert emb_s.data[0]["topic_id"] is None
        assert emb_s.data[0]["name"] == test_subtopic_name

        # Verify video_subtopic_segments row
        seg_res1 = sb.table("video_subtopic_segments").select("*").eq("id", res1["video_segment_id"]).execute()
        assert len(seg_res1.data) == 1
        assert seg_res1.data[0]["topic_id"] == new_topic_id
        assert seg_res1.data[0]["subtopic_id"] == new_subtopic_id
        print("PASS: Test 1 - Full New Topic + Subtopic on Plain Unmatched Item verified.")

        # -------------------------------------------------------------
        # TEST 2: New Subtopic under Existing Topic
        # -------------------------------------------------------------
        test_subtopic_name2 = f"__Test_Subtopic2_{uuid.uuid4().hex[:6]}"
        cand_row2 = {
            "entity_type": "topic",
            "kind": "agent_ingest",
            "chapter_id": chapter_id,
            "source_video_id": video_id,
            "start_seconds": 300,
            "end_seconds": 400,
            "confidence": 0.45,
            "low_confidence": True,
            "new_subtopic_label": "Unmatched Topic",
            "matched_topic_id": None,
            "matched_subtopic_id": None,
            "proposed_action": None,
            "status": "pending",
            "agent_ingest_payload": {
                "key_concepts_summary": "Test concept summary for subtopic under existing topic.",
                "segments": []
            }
        }
        cand_res2 = sb.table("subtopic_match_candidates").insert(cand_row2).execute()
        item2_id = cand_res2.data[0]["id"]
        created_candidate_ids.append(item2_id)

        # Apply decision: target existing new_topic_id + new proposed_subtopic_name
        res2 = apply_review_decision(
            allow_similar_name=True,  # synthetic __Test_ names are intentionally alike
            item_id=item2_id,
            decision="approve",
            target_topic_id=new_topic_id,
            proposed_subtopic_name=test_subtopic_name2
        )
        assert res2["status"] == "approved"
        created_segment_ids.append(res2["video_segment_id"])

        # Verify only subtopic created, no new topic
        s_res2 = sb.table("subtopics").select("*").eq("name", test_subtopic_name2).execute()
        assert len(s_res2.data) == 1
        new_subtopic_id2 = s_res2.data[0]["id"]
        created_subtopic_ids.append(new_subtopic_id2)
        assert s_res2.data[0]["topic_id"] == new_topic_id

        # Verify embedding created for subtopic
        emb_s2 = sb.table("topic_subtopic_embeddings").select("*").eq("subtopic_id", new_subtopic_id2).execute()
        assert len(emb_s2.data) == 1
        assert emb_s2.data[0]["topic_id"] is None
        assert emb_s2.data[0]["name"] == test_subtopic_name2

        # Verify video segment linked to existing topic + new subtopic
        seg_res2 = sb.table("video_subtopic_segments").select("*").eq("id", res2["video_segment_id"]).execute()
        assert len(seg_res2.data) == 1
        assert seg_res2.data[0]["topic_id"] == new_topic_id
        assert seg_res2.data[0]["subtopic_id"] == new_subtopic_id2
        print("PASS: Test 2 - New Subtopic under Existing Topic verified.")

        # -------------------------------------------------------------
        # TEST 3: Guard on Plain Approve for Unmatched Item
        # -------------------------------------------------------------
        cand_row3 = {
            "entity_type": "topic",
            "kind": "agent_ingest",
            "chapter_id": chapter_id,
            "source_video_id": video_id,
            "start_seconds": 500,
            "end_seconds": 600,
            "confidence": 0.0,
            "low_confidence": True,
            "new_subtopic_label": "Unmatched Topic",
            "matched_topic_id": None,
            "matched_subtopic_id": None,
            "proposed_action": None,
            "status": "pending",
        }
        cand_res3 = sb.table("subtopic_match_candidates").insert(cand_row3).execute()
        item3_id = cand_res3.data[0]["id"]
        created_candidate_ids.append(item3_id)

        # Attempt plain approve without topic
        error_caught = False
        try:
            apply_review_decision(item_id=item3_id, decision="approve")
        except ValueError as e:
            error_caught = True
            assert "Cannot approve unmatched video segment" in str(e)
            print(f"PASS: Test 3 - Guard successfully raised ValueError: {e}")
        assert error_caught, "Expected ValueError when plain approving unmatched item with no topic"

    finally:
        # Cleanup test artifacts
        for sid in created_segment_ids:
            try: sb.table("video_subtopic_segments").delete().eq("id", sid).execute()
            except Exception: pass
        for cid in created_candidate_ids:
            try: sb.table("subtopic_match_candidates").delete().eq("id", cid).execute()
            except Exception: pass
        for stid in created_subtopic_ids:
            try:
                sb.table("topic_subtopic_embeddings").delete().eq("subtopic_id", stid).execute()
                sb.table("subtopics").delete().eq("id", stid).execute()
            except Exception: pass
        for tid in created_topic_ids:
            try:
                sb.table("topic_subtopic_embeddings").delete().eq("topic_id", tid).execute()
                sb.table("topics").delete().eq("id", tid).execute()
            except Exception: pass
        print("Cleanup completed.")

if __name__ == "__main__":
    test_create_new_topic_and_subtopic_flow()
