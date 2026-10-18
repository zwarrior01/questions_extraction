import os
import re
import uuid
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query, Body, BackgroundTasks
from pydantic import BaseModel, Field

from backend.services.llm_generation_service import (
    generate_questions,
    generate_curriculum_blueprint,
    execute_curriculum_blueprint,
    extract_chapter_taxonomy,
    auto_fix_questions_bulk,
    DEFAULT_GENERATION_MODEL
)
from backend.services.verification_batch_service import (
    submit_verification_batch,
    poll_and_process_batches,
    process_corrections,
    human_correct_questions,
    promote_verified_questions,
    DEFAULT_VERIFIER_MODEL
)
from backend.services.supabase_service import (
    get_supabase_client,
    update_staged_question,
    get_staged_questions,
    get_chapter_taxonomy,
    save_chapter_taxonomy
)

router = APIRouter(prefix="/api/generation", tags=["Question Generation & Verification Pipeline"])

# ==============================================================================
# Request & Response Pydantic Schemas
# ==============================================================================

class CheckTaxonomyRequest(BaseModel):
    chapter_id: Optional[str] = Field(None, description="Chapter UUID to check")

class ExtractTaxonomyRequest(BaseModel):
    chapter_id: Optional[str] = Field(None, description="Target chapter UUID")
    chapter_name: Optional[str] = Field("", description="Main chapter name")
    sources: Optional[List[Dict[str, Any]]] = Field(None, description="3-Tier source references (esp. Textbook)")
    model_name: Optional[str] = Field(None, description="Meta model string (default: Settings -> Models)")
    api_key: Optional[str] = Field(None, description="Optional Meta API key override")

class SaveTaxonomyRequest(BaseModel):
    chapter_id: str = Field(..., description="Target chapter UUID")
    topics: List[Dict[str, Any]] = Field(..., description="Approved topics and subtopics hierarchy")

class GenerateQuestionsRequest(BaseModel):
    chapter_id: Optional[str] = Field(None, description="Target chapter ID / UUID for chapter-level generation")
    subtopic_id: Optional[str] = Field(None, description="Target subtopic ID / UUID")
    topic_name: Optional[str] = Field("", description="Main chapter or topic name")
    subtopic_name: Optional[str] = Field("", description="Target subtopic name")
    num_questions: Optional[int] = Field(5, ge=1, le=50, description="Number of questions to generate")
    question_type: Optional[str] = Field("mixed", description="Question type: mcq, theory, tof, mtf, mixed")
    difficulty_level: Optional[int] = Field(None, ge=1, le=5, description="1 (Easy) to 5 (Hard); omit for the exam's real difficulty mix")
    section_label: Optional[str] = Field(None, description="Adaptive test section label (e.g. 'Section A', 'auto')")
    section_index: Optional[int] = Field(None, description="Adaptive test section index (e.g. 0, 1, 2)")
    session_id: Optional[str] = Field(None, description="Staging session ID; generated automatically if omitted")
    sources: Optional[List[Dict[str, Any]]] = Field(None, description="3-Tier source references")
    distribution_targets: Optional[List[Dict[str, Any]]] = Field(None, description="Grouped targets for multi-subtopic/type distribution")
    model_name: Optional[str] = Field(None, description="Meta model string (default: Settings -> Models)")
    api_key: Optional[str] = Field(None, description="Optional Meta API key override")
    exam_target: Optional[str] = Field("mixed", description="neet | jee_main | jee_advanced | board | mixed")

class PlanGenerationRequest(BaseModel):
    chapter_id: Optional[str] = Field(None, description="Target chapter UUID")
    chapter_name: Optional[str] = Field("", description="Main chapter or topic name")
    total_questions: Optional[int] = Field(20, ge=1, le=500, description="Total target questions across blueprint")
    sources: Optional[List[Dict[str, Any]]] = Field(None, description="3-Tier source references")
    model_name: Optional[str] = Field(None, description="Meta model string (default: Settings -> Models)")
    api_key: Optional[str] = Field(None, description="Optional Meta API key override")
    auto_count: bool = Field(False, description="Ignore total_questions: generate only what is missing per subtopic/type after counting existing (incl. exemplar) questions")
    target_per_subtopic: Optional[Dict[str, int]] = Field(None, description="Auto mode target per subtopic, e.g. {'mcq':5,'theory':1,'tof':1,'mtf':1}")

class ExecutePlanRequest(BaseModel):
    session_id: Optional[str] = Field(None, description="Staging session ID")
    chapter_id: Optional[str] = Field(None, description="Target chapter UUID")
    chapter_name: Optional[str] = Field("", description="Main chapter name")
    blueprint: List[Dict[str, Any]] = Field(..., description="List of blueprint slot allocations")
    sources: Optional[List[Dict[str, Any]]] = Field(None, description="3-Tier source references")
    model_name: Optional[str] = Field(None, description="Meta model string (default: Settings -> Models)")
    api_key: Optional[str] = Field(None, description="Optional Meta API key override")
    max_chunk_size: Optional[int] = Field(15, ge=1, le=25, description="Maximum question chunk size per LLM call")
    exam_target: Optional[str] = Field("mixed", description="neet | jee_main | jee_advanced | board | mixed")

class SubmitBatchRequest(BaseModel):
    model_name: Optional[str] = Field(None, description="Gemini verifier model (default: Settings -> Models -> Verification)")
    api_key: Optional[str] = Field(None, description="Optional Gemini API key override")
    question_ids: Optional[List[str]] = Field(None, description="Limit submission to these staged question UUIDs")
    session_id: Optional[str] = Field(None, description="Limit submission to one staging session")
    group_size: Optional[int] = Field(None, ge=1, le=20, description="Questions per Gemini request (default VERIFIER_GROUP_SIZE)")

class ProcessCorrectionsRequest(BaseModel):
    model_name: Optional[str] = Field(None, description="Meta model string for corrections (default: Settings -> Models)")
    meta_api_key: Optional[str] = Field(None, description="Optional Meta API key override")

class HumanCorrectRequest(BaseModel):
    question_ids: List[str] = Field(..., description="List of staged question UUIDs to correct and resend")
    fix_prompt: Optional[str] = Field(None, description="Optional human fix prompt/guidance")
    model_name: Optional[str] = Field(None, description="Meta model string for corrections (default: Settings -> Models)")
    meta_api_key: Optional[str] = Field(None, description="Optional Meta API key override")

class AutoFixBulkRequest(BaseModel):
    question_ids: List[str] = Field(..., description="List of staged question UUIDs to auto-fix")
    model_name: Optional[str] = Field(None, description="Meta model string for auto-fix (default: Settings -> Models)")
    api_key: Optional[str] = Field(None, description="Optional Meta API key override")

class PromoteQuestionsRequest(BaseModel):
    question_ids: Optional[List[str]] = Field(None, description="Optional list of staged question UUIDs to promote. If omitted, all verified & approved questions are promoted.")

class RelinkSubtopicsRequest(BaseModel):
    question_ids: List[str] = Field(..., min_length=1, description="Staged question UUIDs to (re)link")
    chapter_id: Optional[str] = Field(None, description="Chapter to classify against when a question has none recorded")
    use_llm: bool = Field(True, description="Use the Meta model (short keys, cheap); falls back to lexical matching")
    only_unlinked: bool = Field(False, description="Skip questions that already have a valid subtopic")
    model_name: Optional[str] = None
    api_key: Optional[str] = None


class DeleteStagedQuestionsRequest(BaseModel):
    question_ids: List[str] = Field(..., min_length=1, description="Staged question UUIDs to permanently delete")


class UpdateStagedQuestionRequest(BaseModel):
    question_text: Optional[str] = None
    question_type: Optional[str] = None
    question_number: Optional[str] = None
    options: Optional[List[Dict[str, Any]]] = None
    answer_key: Optional[str] = None
    explanation: Optional[Any] = None
    subtopic_id: Optional[str] = None
    sources: Optional[List[Dict[str, Any]]] = None
    verified: Optional[bool] = None
    approve: Optional[bool] = False
    review_notes: Optional[str] = None
    # Publishing a key the verification pipeline has not confirmed (or contradicted) is a separate,
    # named decision: a plain (or bulk) approval never overrides it. override_blind_check is the
    # older name of the same flag.
    override_key_check: Optional[bool] = False
    override_blind_check: Optional[bool] = False
    reviewed_by: Optional[str] = None


def _chapter_available_subtopics(chapter_id: Optional[str]) -> Optional[List[Dict[str, Any]]]:
    """Chapter taxonomy as [{id, name: 'Topic - Subtopic', topic_name, subtopic_name}] (None if unavailable)."""
    if not chapter_id:
        return None
    try:
        subtopics_list = []
        for topic in get_chapter_taxonomy(chapter_id) or []:
            top_name = topic.get("name", "")
            for sub in topic.get("subtopics", []) or []:
                if sub.get("id") and sub.get("name"):
                    subtopics_list.append({
                        "id": str(sub["id"]),
                        "name": f"{top_name} - {sub['name']}" if top_name else sub["name"],
                        "topic_name": top_name,
                        "subtopic_name": sub["name"],
                    })
        return subtopics_list or None
    except Exception as e:
        print(f"[Generation Router] Warning: Could not fetch taxonomy for chapter {chapter_id}: {e}")
        return None


# ==============================================================================
# 1. INITIAL GENERATION TRIGGER
# ==============================================================================

@router.post("/generate")
def api_generate_questions(payload: GenerateQuestionsRequest):
    """
    Triggers question generation using Meta's Model API with 3-Tier Source caching,
    strict question type blueprints, dynamic subtopic mapping, diagnostic keywords, and automatic staging in Supabase.
    """
    if not payload.chapter_id and not payload.subtopic_id and not payload.subtopic_name:
        raise HTTPException(status_code=400, detail="Either chapter_id or subtopic_id (or subtopic_name) must be provided.")

    session_id = payload.session_id or f"gen_session_{uuid.uuid4().hex[:10]}"

    available_subtopics = _chapter_available_subtopics(payload.chapter_id)
    subtopic_id = payload.subtopic_id
    if subtopic_id and subtopic_id.startswith("custom_"):
        subtopic_id = None  # legacy UI placeholder id; the name is used as focus instead

    try:
        questions = generate_questions(
            subtopic_id=subtopic_id or "",
            topic_name=payload.topic_name or "",
            subtopic_name=payload.subtopic_name or "",
            chapter_id=payload.chapter_id,
            available_subtopics=available_subtopics,
            direct_sources=payload.sources,
            num_questions=payload.num_questions or 5,
            question_type=payload.question_type or "mcq",
            difficulty_level=payload.difficulty_level,
            exam_target=payload.exam_target,
            section_label=payload.section_label,
            section_index=payload.section_index,
            distribution_targets=payload.distribution_targets,
            model_name=payload.model_name,
            api_key=payload.api_key,
            session_id=session_id,
            auto_stage_supabase=True
        )

        return {
            "status": "success",
            "message": f"Successfully generated {len(questions)} question(s) and staged in Supabase.",
            "session_id": session_id,
            "count": len(questions),
            "questions": questions
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Question generation failed: {str(e)}")


@router.post("/plan")
def api_generate_curriculum_plan(payload: PlanGenerationRequest):
    """
    Generates a balanced curriculum blueprint matrix distributing total_questions across subtopics,
    question types, sections, and difficulties using Meta's Model API.
    """
    if not payload.chapter_id and not payload.chapter_name:
        raise HTTPException(status_code=400, detail="Either chapter_id or chapter_name must be provided.")

    if payload.auto_count:
        if not payload.chapter_id:
            raise HTTPException(status_code=400, detail="Auto count needs a chapter.")
        from backend.services.coverage_service import get_chapter_coverage, blueprint_from_gaps
        from backend.services.taxonomy_resolver import load_chapter_catalog
        try:
            coverage = get_chapter_coverage(payload.chapter_id, payload.target_per_subtopic)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Could not compute chapter coverage: {e}")
        if not coverage["subtopics_count"]:
            raise HTTPException(status_code=400, detail="This chapter has no topics/subtopics yet. Extract the taxonomy first.")
        blueprint = blueprint_from_gaps(coverage["gaps"], load_chapter_catalog(payload.chapter_id))
        total = sum(s["count"] for s in blueprint)
        return {
            "status": "success",
            "message": (f"Existing questions (incl. exemplar) cover part of the chapter; {total} more needed "
                        f"({', '.join(f'{v} {k}' for k, v in coverage['to_generate_by_type'].items() if v)})."
                        if total else "This chapter already meets the coverage target. Nothing to generate."),
            "chapter_name": payload.chapter_name,
            "chapter_id": payload.chapter_id,
            "total_questions": total,
            "slots_count": len(blueprint),
            "blueprint": blueprint,
            "coverage": coverage,
        }

    available_subtopics = None
    if payload.chapter_id:
        try:
            taxonomy_data = get_chapter_taxonomy(payload.chapter_id)
            if taxonomy_data:
                subtopics_list = []
                for topic in taxonomy_data:
                    top_name = topic.get("name", "")
                    for sub in topic.get("subtopics", []) or []:
                        s_id = sub.get("id")
                        s_name = sub.get("name")
                        if s_id and s_name:
                            full_name = f"{top_name} - {s_name}" if top_name else s_name
                            subtopics_list.append({
                                "id": str(s_id),
                                "name": full_name,
                                "topic_name": top_name or payload.chapter_name or "",
                                "subtopic_name": s_name
                            })
                if subtopics_list:
                    available_subtopics = subtopics_list
        except Exception as e:
            print(f"[Plan Endpoint] Warning: Could not fetch taxonomy for chapter {payload.chapter_id}: {e}")

    try:
        blueprint = generate_curriculum_blueprint(
            chapter_name=payload.chapter_name or "General STEM",
            total_questions=payload.total_questions or 20,
            chapter_id=payload.chapter_id,
            available_subtopics=available_subtopics,
            direct_sources=payload.sources,
            model_name=payload.model_name,
            api_key=payload.api_key
        )

        total_planned = sum(int(slot.get("count", 1)) for slot in blueprint)

        return {
            "status": "success",
            "message": f"Generated curriculum blueprint with {len(blueprint)} slots totaling {total_planned} questions.",
            "chapter_name": payload.chapter_name,
            "chapter_id": payload.chapter_id,
            "total_questions": total_planned,
            "slots_count": len(blueprint),
            "blueprint": blueprint
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to generate curriculum blueprint: {str(e)}")


@router.post("/execute-plan")
def api_execute_curriculum_plan(payload: ExecutePlanRequest, background_tasks: BackgroundTasks):
    """
    Executes a human-approved curriculum blueprint matrix asynchronously using BackgroundTasks.
    Returns immediately with status='processing' and session_id to prevent gateway timeouts (502).
    """
    if not payload.blueprint:
        raise HTTPException(status_code=400, detail="Blueprint array cannot be empty.")

    session_id = payload.session_id or f"plan_exec_{uuid.uuid4().hex[:10]}"
    total_planned = sum(int(slot.get("count", 1)) for slot in payload.blueprint)

    try:
        # Spawn execution in background thread without blocking main request
        background_tasks.add_task(
            execute_curriculum_blueprint,
            blueprint=payload.blueprint,
            session_id=session_id,
            chapter_id=payload.chapter_id,
            chapter_name=payload.chapter_name or "",
            direct_sources=payload.sources,
            model_name=payload.model_name,
            api_key=payload.api_key,
            max_chunk_size=payload.max_chunk_size or 15,
            exam_target=payload.exam_target
        )

        return {
            "status": "processing",
            "message": f"Blueprint execution started in background for {len(payload.blueprint)} slots totaling {total_planned} questions.",
            "session_id": session_id,
            "total_planned": total_planned,
            "slots_count": len(payload.blueprint)
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to start blueprint execution: {str(e)}")


@router.get("/session/{session_id}")
def api_get_session_questions(session_id: str):
    """
    Fetches staged questions generated for a specific blueprint execution session.
    """
    try:
        rows = get_staged_questions(session_id)
        questions = []
        for r in rows:
            q_data = r.get("question_data") or {}
            if "verified" not in q_data:
                q_data["verified"] = r.get("verified")
            if "verification_data" not in q_data:
                q_data["verification_data"] = r.get("verification_data")
            if "staged_id" not in q_data:
                q_data["staged_id"] = r.get("id")
            questions.append(q_data)

        return {
            "status": "success",
            "session_id": session_id,
            "count": len(questions),
            "questions": questions
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to fetch session questions: {str(e)}")


@router.post("/check-taxonomy")
def api_check_chapter_taxonomy(payload: CheckTaxonomyRequest):
    """
    Checks if a chapter already has topics and subtopics stored in Supabase.
    """
    if not payload.chapter_id:
        return {"has_taxonomy": False, "topics_count": 0, "subtopics_count": 0, "taxonomy": []}

    try:
        taxonomy_data = get_chapter_taxonomy(payload.chapter_id) or []
        topics_count = len(taxonomy_data)
        subtopics_count = sum(len(t.get("subtopics") or []) for t in taxonomy_data)

        return {
            "chapter_id": payload.chapter_id,
            "has_taxonomy": (topics_count > 0 and subtopics_count > 0),
            "topics_count": topics_count,
            "subtopics_count": subtopics_count,
            "taxonomy": taxonomy_data
        }
    except Exception as e:
        print(f"[Check Taxonomy] Error checking taxonomy for {payload.chapter_id}: {e}")
        return {"has_taxonomy": False, "topics_count": 0, "subtopics_count": 0, "taxonomy": []}


@router.post("/extract-taxonomy")
def api_extract_chapter_taxonomy(payload: ExtractTaxonomyRequest):
    """
    Extracts a canonical hierarchical list of Topics & Subtopics from the provided Textbook Source
    using Meta AI (Senior NCERT Taxonomist).
    """
    if not payload.chapter_name and not payload.chapter_id:
        raise HTTPException(status_code=400, detail="chapter_name or chapter_id is required.")

    try:
        topics = extract_chapter_taxonomy(
            chapter_name=payload.chapter_name or "General STEM",
            direct_sources=payload.sources,
            model_name=payload.model_name,
            api_key=payload.api_key,
            chapter_id=payload.chapter_id
        )

        total_subtopics = sum(len(t.get("subtopics") or []) for t in topics)

        return {
            "status": "success",
            "message": f"Successfully extracted {len(topics)} topics and {total_subtopics} subtopics from textbook context.",
            "chapter_id": payload.chapter_id,
            "chapter_name": payload.chapter_name,
            "topics_count": len(topics),
            "subtopics_count": total_subtopics,
            "topics": topics
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to extract chapter taxonomy: {str(e)}")


@router.post("/save-taxonomy")
def api_save_chapter_taxonomy(payload: SaveTaxonomyRequest):
    """
    Saves approved Topics and Subtopics into Supabase tables `topics` and `subtopics`.
    """
    if not payload.chapter_id:
        raise HTTPException(status_code=400, detail="chapter_id is required to save taxonomy.")
    if not payload.topics:
        raise HTTPException(status_code=400, detail="topics array cannot be empty.")

    try:
        created_taxonomy = save_chapter_taxonomy(
            chapter_id=payload.chapter_id,
            topics_data=payload.topics
        )

        total_subtopics = sum(len(t.get("subtopics") or []) for t in created_taxonomy)

        return {
            "status": "success",
            "message": f"Successfully saved {len(created_taxonomy)} topics and {total_subtopics} subtopics to Supabase.",
            "chapter_id": payload.chapter_id,
            "topics": created_taxonomy
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to save taxonomy to database: {str(e)}")


# ==============================================================================
# 2. BATCH VERIFICATION STATE MACHINE (FOR CRON TRIGGERS)
# ==============================================================================

@router.post("/submit-batch")
def api_submit_verification_batch(payload: Optional[SubmitBatchRequest] = None):
    """
    Submits pending, unverified staged questions to the verification model chosen in Settings
    (Gemini/OpenAI Batch API, or grouped direct calls for Muse/DeepSeek). Sets
    verification_batch_id locks in Supabase and records the job for /poll-batches.
    """
    from backend.services.model_registry import get_task_model
    model_name = get_task_model("verification", payload.model_name if payload else None)
    api_key = payload.api_key if payload else None

    try:
        result = submit_verification_batch(
            model_name=model_name,
            api_key=api_key,
            question_ids=payload.question_ids if payload else None,
            session_id=payload.session_id if payload else None,
            group_size=payload.group_size if payload else None,
        )
        batch_status = result.pop("status", "submitted")
        return {
            "status": "success",
            "batch_status": batch_status,
            **result
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to submit verification batch: {str(e)}")

@router.get("/poll-batches")
def api_poll_verification_batches(api_key: Optional[str] = Query(None)):
    """
    Polls active verification batches from Google GenAI Batch API.
    Parses completed results, applies the verification verdict, updates question history,
    and flags items needing human review. (Triggered by external cron services).
    """
    try:
        results = poll_and_process_batches(api_key=api_key)
        return {
            "status": "success",
            "processed_batches_count": len(results),
            "batches": results
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to poll verification batches: {str(e)}")

@router.post("/process-corrections")
def api_process_corrections(payload: Optional[ProcessCorrectionsRequest] = None):
    """
    Finds failed questions (verified=False and needs_human_review=False), injects the verifier's
    critique as strict correction constraints, and triggers Meta's Model API to re-generate fixed versions.
    """
    from backend.services.model_registry import get_task_model
    model_name = get_task_model("autofix", payload.model_name if payload else None)
    meta_api_key = payload.meta_api_key if payload else None

    try:
        corrected = process_corrections(model_name=model_name, meta_api_key=meta_api_key)
        return {
            "status": "success",
            "corrected_count": len(corrected),
            "questions": corrected
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to process corrections: {str(e)}")


@router.post("/human-correct")
def api_human_correct_questions(payload: HumanCorrectRequest):
    """
    Human-initiated question correction and resend with optional fix prompt.
    Reuses the Meta LLM correction pipeline from process_corrections, respecting attempt cap rules.
    """
    if not payload.question_ids:
        raise HTTPException(status_code=400, detail="No question_ids provided for correction.")

    try:
        result = human_correct_questions(
            question_ids=payload.question_ids,
            fix_prompt=payload.fix_prompt,
            model_name=payload.model_name,
            meta_api_key=payload.meta_api_key
        )
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to process human correction: {str(e)}")


@router.post("/auto-fix-bulk")
def api_auto_fix_bulk(payload: AutoFixBulkRequest):
    """
    Auto-fixes a list of failed staged questions using Meta AI based on Gemini QA verifier remarks.
    """
    if not payload.question_ids:
        raise HTTPException(status_code=400, detail="No question_ids provided for auto-fix.")

    try:
        fixed = auto_fix_questions_bulk(
            question_ids=payload.question_ids,
            model_name=payload.model_name,
            api_key=payload.api_key
        )
        return {
            "status": "success",
            "message": f"Successfully auto-fixed {len(fixed)} question(s).",
            "total_requested": len(payload.question_ids),
            "fixed_count": len(fixed),
            "questions": fixed
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Bulk auto-fix failed: {str(e)}")


class BlindCheckRequest(BaseModel):
    question_ids: List[str] = Field(..., min_length=1, description="Staged question UUIDs to solve blind.")
    model: Optional[str] = Field(None, description="Solver model; defaults to the 'blind_verification' task model.")


@router.post("/blind-check")
def api_blind_check(payload: BlindCheckRequest):
    """
    Solves the selected MCQ / true-false staged questions from stem and shuffled options only
    (no key, no explanation) and stores the result. Promotion requires the solver to agree with
    the current key, or a reviewer to approve the key after seeing the disagreement.
    """
    try:
        from backend.services.blind_check import run_blind_check
        return run_blind_check(payload.question_ids, model=payload.model)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Blind check failed: {str(e)}")


@router.post("/promote-to-production")
def api_promote_to_production(payload: Optional[PromoteQuestionsRequest] = None):
    """
    Promotes verified and approved AI-generated staged questions into the production `questions` table
    after applying Unicode->LaTeX normalization and delimiter escaping.
    """
    question_ids = payload.question_ids if payload else None
    try:
        result = promote_verified_questions(question_ids=question_ids)
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to promote questions: {str(e)}")

# ==============================================================================
# 3. HUMAN REVIEW ENDPOINT (FOR FLUTTERFLOW FRONTEND UI)
# ==============================================================================

@router.get("/manual-review")
def api_get_manual_review_queue():
    """
    Retrieves all questions from Supabase staged_questions that have failed automated verification
    multiple times (needs_human_review = True), returning the full verification history and remarks
    for human review and approval in the FlutterFlow frontend.
    """
    try:
        client_sb = get_supabase_client()
        res = client_sb.table("staged_questions").select("*").execute()
        rows = res.data or []

        review_queue = []
        for r in rows:
            vdata = r.get("verification_data") or {}
            if vdata.get("needs_human_review") is True:
                review_queue.append({
                    "id": r.get("id"),
                    "session_id": r.get("session_id"),
                    "question_number": r.get("question_number"),
                    "page_number": r.get("page_number"),
                    "verified": r.get("verified"),
                    "verification_batch_id": r.get("verification_batch_id"),
                    "verification_data": vdata,
                    "sources": r.get("sources"),
                    "question_data": r.get("question_data"),
                    "created_at": r.get("created_at")
                })

        return {
            "status": "success",
            "count": len(review_queue),
            "questions": review_queue
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to fetch manual review queue: {str(e)}")


SESSION_ID_PATTERN = re.compile(r"^([A-Za-z0-9_-]{11})_([0-9a-fA-F-]{36}|topic)$")


def _parse_session_id(session_id: Optional[str]):
    """Splits a '{video_id}_{topic_id}' session_id into (video_id, topic_id).
    Returns (None, None) if session_id doesn't match the video-ingest convention
    (e.g. legacy chapter-level generation sessions like 'gen_session_xxxx')."""
    if not session_id:
        return None, None
    m = SESSION_ID_PATTERN.match(session_id)
    if not m:
        return None, None
    return m.group(1), m.group(2)


@router.get("/staged-questions")
def api_get_staged_questions(
    status: Optional[str] = Query("all", description="Filter by status: 'all', 'verified', 'failed', 'unverified'")
):
    """
    Retrieves questions from Supabase staged_questions with database-level verification status filtering.
    Allowed status values:
    - 'verified': verified == True
    - 'failed': verified == False
    - 'unverified': verified IS NULL
    - 'all' (or omitted): no filter, returns all questions

    Each row also carries `video_id`/`topic_id` (parsed from session_id, where available)
    and best-effort `video_title`/`topic_name` labels for the Review & Format video/batch filter.
    """
    try:
        client_sb = get_supabase_client()
        query = client_sb.table("staged_questions").select("*")

        status_clean = (status or "all").strip().lower()
        if status_clean == "verified":
            query = query.eq("verified", True)
        elif status_clean == "failed":
            query = query.eq("verified", False)
        elif status_clean == "unverified":
            query = query.is_("verified", "null")
        elif status_clean == "all":
            pass
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status filter '{status}'. Allowed values: 'all', 'verified', 'failed', 'unverified'."
            )

        res = query.order("created_at", desc=True).execute()
        rows = res.data or []

        # Parse video_id/topic_id out of each session_id, then batch-resolve
        # human-readable labels (video title, topic name) in two lookups total.
        parsed_by_session: Dict[str, tuple] = {}
        video_ids = set()
        topic_ids = set()
        for r in rows:
            sid = r.get("session_id")
            if sid not in parsed_by_session:
                v_id, t_id = _parse_session_id(sid)
                parsed_by_session[sid] = (v_id, t_id)
                if v_id:
                    video_ids.add(v_id)
                if t_id and t_id != "topic":
                    topic_ids.add(t_id)

        video_titles: Dict[str, str] = {}
        if video_ids:
            try:
                vres = client_sb.table("video_resources").select("youtube_video_id, title") \
                    .in_("youtube_video_id", list(video_ids)).execute()
                for v in (vres.data or []):
                    if v.get("title"):
                        video_titles[v["youtube_video_id"]] = v["title"]
            except Exception as e:
                print(f"[Staged Questions] Video title lookup failed (non-fatal): {e}")

        topic_names: Dict[str, str] = {}
        if topic_ids:
            try:
                tres = client_sb.table("topics").select("id, name").in_("id", list(topic_ids)).execute()
                for t in (tres.data or []):
                    if t.get("name"):
                        topic_names[t["id"]] = t["name"]
            except Exception as e:
                print(f"[Staged Questions] Topic name lookup failed (non-fatal): {e}")

        # Resolve subtopic/topic labels so every review card shows what it is linked to.
        from backend.services.taxonomy_resolver import is_uuid
        sub_ids = {
            str((r.get("question_data") or {}).get("subtopic_id"))
            for r in rows if is_uuid((r.get("question_data") or {}).get("subtopic_id"))
        }
        subtopic_labels: Dict[str, Dict[str, Any]] = {}
        if sub_ids:
            try:
                sub_list = list(sub_ids)
                for i in range(0, len(sub_list), 100):
                    sres = client_sb.table("subtopics").select("id, name, topics(name)").in_("id", sub_list[i:i + 100]).execute()
                    for srow in sres.data or []:
                        subtopic_labels[srow["id"]] = {
                            "subtopic_name": srow.get("name"),
                            "subtopic_topic_name": (srow.get("topics") or {}).get("name"),
                        }
            except Exception as e:
                print(f"[Staged Questions] Subtopic label lookup failed (non-fatal): {e}")

        staged_list = []
        for r in rows:
            vdata = r.get("verification_data") or {}
            sid = r.get("session_id")
            v_id, t_id = parsed_by_session.get(sid, (None, None))
            staged_list.append({
                "id": r.get("id"),
                "session_id": sid,
                "video_id": v_id,
                "topic_id": t_id,
                "video_title": video_titles.get(v_id) if v_id else None,
                "topic_name": topic_names.get(t_id) if t_id else None,
                "question_number": r.get("question_number"),
                "page_number": r.get("page_number"),
                "verified": r.get("verified"),
                "verification_batch_id": r.get("verification_batch_id"),
                "verification_data": vdata,
                "sources": r.get("sources"),
                "question_data": r.get("question_data"),
                "created_at": r.get("created_at"),
                **subtopic_labels.get(str((r.get("question_data") or {}).get("subtopic_id")),
                                      {"subtopic_name": None, "subtopic_topic_name": None}),
            })

        return {
            "status": "success",
            "count": len(staged_list),
            "questions": staged_list
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to fetch staged questions: {str(e)}")


@router.delete("/staged-questions")
def api_delete_staged_questions(payload: DeleteStagedQuestionsRequest):
    """
    Permanently deletes the given staged questions from Supabase staged_questions.
    Irreversible. Rows already promoted to production are unaffected (their data
    already lives in the `questions` table); rows that are verified but not yet
    promoted are lost for good if deleted here -- the caller is expected to have
    confirmed this with the user before calling.
    """
    valid_ids = []
    for qid in payload.question_ids:
        try:
            uuid.UUID(str(qid))
            valid_ids.append(str(qid))
        except (ValueError, AttributeError, TypeError):
            continue

    if not valid_ids:
        raise HTTPException(status_code=400, detail="No valid staged question UUIDs provided.")

    try:
        client_sb = get_supabase_client()
        res = client_sb.table("staged_questions").delete().in_("id", valid_ids).execute()
        deleted_count = len(res.data or [])
        return {
            "status": "success",
            "deleted_count": deleted_count,
            "deleted_ids": [row.get("id") for row in (res.data or [])]
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to delete staged questions: {str(e)}")


@router.put("/staged-questions/{staged_id}")
def api_update_staged_question(staged_id: str, payload: UpdateStagedQuestionRequest):
    """
    Updates a question in Supabase staged_questions. If approve is True, marks verified = True,
    sets needs_human_review = False, and logs human review resolution in history.
    """
    # Validate UUID format
    try:
        uuid.UUID(str(staged_id))
    except (ValueError, AttributeError, TypeError):
        raise HTTPException(status_code=404, detail="Staged question not found.")

    try:
        from datetime import datetime
        client_sb = get_supabase_client()
        res = client_sb.table("staged_questions").select("*").eq("id", staged_id).execute()
        if not res.data:
            raise HTTPException(status_code=404, detail="Staged question not found.")

        row = res.data[0]
        q_data = row.get("question_data") or {}
        v_data = row.get("verification_data") or {
            "remarks": None,
            "regeneration_attempts": 0,
            "needs_human_review": False,
            "history": []
        }

        # Update question_data fields if supplied
        if payload.question_text is not None:
            q_data["question_text"] = payload.question_text
        if payload.question_type is not None:
            q_data["question_type"] = payload.question_type
        if payload.question_number is not None:
            q_data["question_number"] = payload.question_number
        if payload.options is not None:
            q_data["options"] = payload.options
        if payload.answer_key is not None:
            q_data["answer_key"] = payload.answer_key
            q_data["correct_answer"] = payload.answer_key
        if payload.explanation is not None:
            q_data["explanation"] = payload.explanation
        if payload.subtopic_id is not None:
            q_data["subtopic_id"] = payload.subtopic_id
        if payload.options is not None or payload.answer_key is not None or payload.question_type is not None:
            # Publishing reads question_data.options / correct_answer: keep them in step with the edit.
            from backend.services.question_quality import apply_review_edit
            try:
                apply_review_edit(q_data)
            except ValueError as e:
                raise HTTPException(status_code=400, detail=str(e))

        verified = payload.verified
        if payload.approve:
            from backend.services.blind_check import content_fingerprint, has_valid_verification
            if payload.override_key_check or payload.override_blind_check:
                if not (payload.reviewed_by or "").strip() or not (payload.review_notes or "").strip():
                    raise HTTPException(status_code=400, detail="Overriding the key check needs reviewed_by and review_notes (why the key is right)")
                if has_valid_verification(q_data, v_data):
                    raise HTTPException(status_code=400, detail="The verification pipeline already confirmed this key; no override is needed")
                # A named reviewer accepts this exact content as it is now.
                v_data["key_review"] = {"reviewer": payload.reviewed_by.strip(), "note": payload.review_notes.strip(),
                                        "approved_at": datetime.utcnow().isoformat(),
                                        "fingerprint": content_fingerprint(q_data)}
            verified = True
            v_data["needs_human_review"] = False
            v_data["remarks"] = payload.review_notes or "Manually approved by human reviewer."
            history = v_data.get("history") or []
            history.append({
                "attempt": len(history) + 1,
                "timestamp": datetime.utcnow().isoformat(),
                "verdict": "approved_by_human",
                "remarks": v_data["remarks"]
            })
            v_data["history"] = history

        success = update_staged_question(
            staged_id=staged_id,
            question_data=q_data,
            question_number=payload.question_number or row.get("question_number"),
            verified=verified if verified is not None else row.get("verified"),
            verification_data=v_data,
            sources=payload.sources or row.get("sources")
        )

        if not success:
            raise HTTPException(status_code=500, detail="Failed to update staged question in database.")

        return {
            "status": "success",
            "message": "Question updated successfully.",
            "question": {
                "id": staged_id,
                "question_data": q_data,
                "verified": verified,
                "verification_data": v_data
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to update staged question: {str(e)}")



@router.post("/relink-subtopics")
def api_relink_subtopics(payload: RelinkSubtopicsRequest):
    """
    (Re)links staged questions to subtopics of their chapter using the shared resolver
    (compact LLM classification with short keys, lexical fallback). Fixes questions that
    were generated or imported without a usable subtopic.
    """
    from backend.services.taxonomy_resolver import load_chapter_catalog, classify_questions, is_uuid

    ids = [q for q in payload.question_ids if is_uuid(q)]
    if not ids:
        raise HTTPException(status_code=400, detail="No valid staged question UUIDs provided.")
    try:
        client_sb = get_supabase_client()
        rows = []
        for i in range(0, len(ids), 100):
            rows.extend(client_sb.table("staged_questions").select("*").in_("id", ids[i:i + 100]).execute().data or [])

        by_chapter: Dict[str, List[Dict[str, Any]]] = {}
        no_chapter = []
        for r in rows:
            qd = r.get("question_data") or {}
            if payload.only_unlinked and is_uuid(qd.get("subtopic_id")):
                continue
            chapter_id = qd.get("chapter_id") or payload.chapter_id
            if chapter_id:
                by_chapter.setdefault(chapter_id, []).append(r)
            else:
                no_chapter.append(str(r["id"]))

        linked, unresolved = 0, []
        for chapter_id, chapter_rows in by_chapter.items():
            catalog = load_chapter_catalog(chapter_id)
            if not catalog:
                unresolved.extend(str(r["id"]) for r in chapter_rows)
                continue
            results = classify_questions([r.get("question_data") or {} for r in chapter_rows], catalog,
                                         use_llm=payload.use_llm, model_name=payload.model_name, api_key=payload.api_key)
            for r, res in zip(chapter_rows, results):
                if not res["subtopic_id"]:
                    unresolved.append(str(r["id"]))
                    continue
                qd = dict(r.get("question_data") or {})
                qd.update({
                    "subtopic_id": res["subtopic_id"],
                    "secondary_subtopic_ids": res["secondary_subtopic_ids"],
                    "subtopic_link": f"relinked_{res['method']}",
                    "chapter_id": chapter_id,
                })
                client_sb.table("staged_questions").update({"question_data": qd}).eq("id", r["id"]).execute()
                linked += 1

        return {
            "status": "success",
            "linked_count": linked,
            "unresolved_ids": unresolved,
            "missing_chapter_ids": no_chapter,
            "message": f"Linked {linked} question(s) to subtopics."
                       + (f" {len(no_chapter)} had no chapter (select a chapter and retry)." if no_chapter else "")
                       + (f" {len(unresolved)} could not be matched." if unresolved else ""),
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to relink subtopics: {e}")


@router.post("/requeue-latex-failures")
def api_requeue_latex_failures():
    """
    LaTeX/formatting is no longer a verification failure (the app normalises it).
    Questions previously failed ONLY for formatting are reset to unverified (their attempt is
    refunded) so the next batch verifies them on content alone.
    """
    try:
        client_sb = get_supabase_client()
        rows = client_sb.table("staged_questions").select("id, verification_data, question_data").eq("verified", False).execute().data or []
        reset = 0
        for r in rows:
            vdata = r.get("verification_data") or {}
            tags = set(re.findall(r"\[([A-Z_]+)\]", str(vdata.get("remarks") or "")))
            if not tags or not tags <= {"LATEX_ERROR", "LOCAL_CHECK"} or "LATEX_ERROR" not in tags:
                continue
            vdata.update(remarks=None, status="pending", needs_human_review=False,
                         regeneration_attempts=max(0, int(vdata.get("regeneration_attempts") or 0) - 1))
            qd = r.get("question_data") or {}
            qd.update(verified=None, verification_data=vdata)
            client_sb.table("staged_questions").update({
                "verified": None, "verification_data": vdata, "question_data": qd, "verification_batch_id": None
            }).eq("id", r["id"]).execute()
            reset += 1
        return {"status": "success", "reset_count": reset,
                "message": f"Reset {reset} LaTeX-only failure(s) to unverified. Submit a batch to re-verify them."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to requeue LaTeX failures: {e}")


@router.get("/coverage/{chapter_id}")
def api_chapter_coverage(chapter_id: str):
    """Existing questions per subtopic/type (incl. exemplar) and what still needs generating."""
    from backend.services.coverage_service import get_chapter_coverage
    try:
        return {"status": "success", **get_chapter_coverage(chapter_id)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Could not compute coverage: {e}")
