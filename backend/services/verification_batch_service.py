import os
import json
import re
import random
import tempfile
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from dotenv import load_dotenv

# Load environment variables
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
load_dotenv(env_path)

from backend.services.supabase_service import get_supabase_client, add_extra_escapes
from backend.services.llm_generation_service import generate_questions, DEFAULT_GENERATION_MODEL

DEFAULT_VERIFIER_MODEL = os.getenv("VERIFIER_MODEL", "gemini-3.6-flash")

def get_gemini_client(api_key: Optional[str] = None):
    """Initializes and returns the Google GenAI client."""
    from google import genai
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY is not configured in environment or request.")
    key = key.strip("'\" ")
    return genai.Client(api_key=key)

def build_verifier_system_prompt() -> str:
    """Rigorous system prompt for the Honest Solver verification loop with stringent QA checks, schema awareness, and delimiter tolerance."""
    return """You are an elite STEM Senior Professor and Independent Chief Examination Verifier for competitive NEET / JEE Main & Advanced examinations.

You are given a proposed question JSON containing the question text, question type, question data (housing all structural elements), options, proposed correct answer, and structured explanation.

================================================================================
CRITICAL UNIVERSAL ARCHITECTURE & EVALUATION RULES:
================================================================================
1. UNIVERSAL SCHEMA AWARENESS (TWO-FIELD ARCHITECTURE):
   Understand our Two-Field Architecture. "question_text" contains ONLY the core question stem or directive. "question_data" houses all structural elements:
   - For 'mtf': Columns and pairings are in "question_data" (e.g. left_column, right_column, correct_pairs, options).
   - For 'tof': The true/false nature and answer are in "question_data".
   - For 'fib': The blanks and answers are in "question_data".
   - For 'mcq': The choices (A, B, C, D) are in "question_data" (or options).
   - For 'theory': The core derivation or problem directive is in "question_text", and the model answer/solution is in "question_data".
   NEVER fail a question for an 'Incomplete Stem' just because the options, columns, or true/false labels are missing from the "question_text". You must evaluate the question by combining both fields.

2. LATEX DELIMITER TOLERANCE:
   - Do NOT fail a question for using $...$ or $$...$$ delimiters. Single and double dollar signs are perfectly valid LaTeX delimiters alongside \\( ... \\) and \\[ ... \\].
   - Only flag LaTeX errors if mathematical variables or equations are left entirely as raw plaintext without ANY valid delimiters (e.g., raw unformatted x^2, H2O without sub, sin(theta), m/s^2).

3. EXAM PATTERN & QUESTION TYPE EXEMPTION:
   - While this system targets NEET/JEE, it also builds foundational knowledge across diverse assessment modalities.
   - Do NOT reject theory, tof (True/False), or fib (Fill-in-the-blanks) questions for violating the 'strictly objective/MCQ' competitive exam pattern. Evaluate them on their scientific accuracy, conceptual depth, and clarity based on their specific question type.

================================================================================
CRITICAL VERIFICATION WORKFLOW:
================================================================================
1. INDEPENDENT FIRST-PRINCIPLES SOLUTION (<scratchpad>):
   - DO NOT look at or bias yourself with the proposed correct answer initially.
   - You MUST solve the question independently from fundamental physical, mathematical, and chemical laws inside a `<scratchpad> ... </scratchpad>` block.
   - Show all necessary formulas, derivations, unit conversions, and calculations step-by-step.
   - Arrive at your own independently derived answer (e.g. "A", "B", "C", "D", "True", "False", or specific numerical/algebraic derivation).

2. STRINGENT QUALITY ASSURANCE CHECKS:
   You MUST set `"verified": false` and detail the exact failure in `"remarks"` if the question fails ANY of the following criteria:

   a) SCIENTIFIC & MATHEMATICAL SOUNDNESS:
      - Is the question physically, chemically, and mathematically flawless?
      - Are all physical constants, approximations, and boundary conditions standard and accurate?
      - Does your independently derived answer match the provided `correct_answer`?

   b) STRICT LATEX FORMATTING COMPLIANCE:
      - ALL math, physics, and chemistry variables, equations, chemical formulas, fractions, powers, Greek letters, vectors, and units MUST be enclosed in valid LaTeX delimiters (\\( ... \\), \\[ ... \\], $...$, or $$...$$).
      - Reject only if equations/symbols are left as raw plaintext or have broken syntax.

   c) PROFESSIONAL NEET / JEE & ACADEMIC STANDARD:
      - The phrasing, depth, and terminology must be academically rigorous and match high competitive standards.
      - The question stem must be self-contained and unambiguous given its type and question_data parameters (e.g., standard approximations or boundary conditions).
      - The question must be free from colloquialisms or grammatical tells that hint at the answer.

   d) DISTRACTOR PLAUSIBILITY & TRAP INTEGRITY (MCQ / MTF):
      - Distractors (incorrect options) must NOT be trivially eliminable via obvious dimensional analysis errors, unit mismatches, or grammatical discrepancies (unless testing dimensional analysis).
      - Distractors must represent genuine conceptual misconceptions or common calculation slips.
      - Exactly ONE option/code must be correct. Reject questions with multiple correct options or zero matching options.

   e) EXPLANATION QUALITY:
      - Is the provided explanation accurate, rigorous, and step-by-step?
      - Does it correctly explain why the correct option/answer holds and why common student misconceptions fail?

3. STRUCTURED JSON OUTPUT:
   After the `<scratchpad>`, return a single JSON object with this exact schema:
   {
     "verified": true, // true ONLY if the question passes ALL scientific, LaTeX, academic standard, and distractor checks
     "derived_answer": "A", // Your independently derived answer (e.g. "A", "True", "1-A, 2-B, 3-C, 4-D", or derived expression)
     "remarks": "Comprehensive critique. If verified=false, clearly specify the exact failure category (e.g. [LATEX_ERROR], [SCIENTIFIC_FLAW], [POOR_DISTRACTOR], [AMBIGUOUS_STEM]) and provide actionable correction guidance."
   }

Return ONLY the `<scratchpad>` followed by the valid JSON object.
"""

def clean_json_response(text: str) -> str:
    """Removes scratchpad, markdown fences, and isolates the JSON object."""
    # Strip scratchpad if present
    if "</scratchpad>" in text:
        text = text.split("</scratchpad>")[-1]
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\n?", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\n?```$", "", text)
    return text.strip()

# ==============================================================================
# 1. SUBMIT VERIFICATION BATCH
# ==============================================================================

def submit_verification_batch(
    model_name: str = DEFAULT_VERIFIER_MODEL,
    api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Queries Supabase staged_questions for rows where verified IS NULL AND verification_batch_id IS NULL,
    formats them into Google GenAI JSONL batch format, uploads, creates the batch job,
    and updates the database state machine.
    """
    client_sb = get_supabase_client()
    client_genai = get_gemini_client(api_key)

    # 1. Query unverified & unassigned staged questions
    res = client_sb.table("staged_questions") \
        .select("*") \
        .is_("verified", "null") \
        .is_("verification_batch_id", "null") \
        .execute()

    rows = res.data or []
    rows = [r for r in rows if not (r.get("verification_data") or {}).get("needs_human_review")]
    if not rows:
        return {
            "status": "idle",
            "message": "No unverified questions pending batch submission.",
            "submitted_count": 0
        }

    print(f"[Verification Batch] Found {len(rows)} unverified questions. Preparing JSONL batch...")

    system_prompt = build_verifier_system_prompt()
    batch_lines = []
    question_ids = []

    # 2. Format JSONL for GenAI Batch API
    for r in rows:
        q_id = str(r["id"])
        q_data = r.get("question_data") or {}
        
        question_payload = {
            "question_text": q_data.get("question_text", ""),
            "question_type": q_data.get("question_type", "mcq"),
            "question_data": q_data.get("question_data", {}),
            "options": q_data.get("options", []),
            "correct_answer": q_data.get("correct_answer", q_data.get("answer_key", "")),
            "explanation": q_data.get("explanation", {}),
            "required_keywords": q_data.get("required_keywords", []),
            "section_label": q_data.get("section_label", ""),
            "section_index": q_data.get("section_index", 0)
        }

        user_content = (
            f"Please independently solve and rigorously verify the following question:\n\n"
            f"{json.dumps(question_payload, indent=2)}"
        )

        line_dict = {
            "custom_id": q_id,
            "request": {
                "contents": [
                    {"role": "user", "parts": [{"text": f"{system_prompt}\n\n{user_content}"}]}
                ]
            }
        }
        batch_lines.append(json.dumps(line_dict))
        question_ids.append(q_id)

    # 3. Write temp JSONL file
    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False, encoding="utf-8") as f:
        for line in batch_lines:
            f.write(line + "\n")
        temp_file_path = f.name

    try:
        # Upload batch file to Google GenAI
        print(f"[Verification Batch] Uploading JSONL file ({len(batch_lines)} items) to Google GenAI...")
        uploaded_file = client_genai.files.upload(
            file=temp_file_path,
            config={"mime_type": "text/plain"}
        )
        print(f"[Verification Batch] Uploaded file reference: {uploaded_file.name}")

        # Create batch job with fallback
        candidates = [model_name, "gemini-2.5-flash", "gemini-3.6-flash"]
        seen = set()
        ordered_candidates = [c for c in candidates if c and not (c in seen or seen.add(c))]
        
        batch_job = None
        used_batch_model = model_name
        last_err = None
        for candidate in ordered_candidates:
            try:
                print(f"[Verification Batch] Attempting batch creation with model '{candidate}'...")
                batch_job = client_genai.batches.create(
                    model=candidate,
                    src=uploaded_file.name
                )
                used_batch_model = candidate
                break
            except Exception as e:
                print(f"[Verification Batch] Model '{candidate}' batch creation failed: {e}")
                last_err = e

        if not batch_job:
            raise last_err or RuntimeError("All batch model candidates failed.")

        batch_id = batch_job.name
        print(f"[Verification Batch] Created batch job: {batch_id} with model '{used_batch_model}' (State: {batch_job.state})")

        # 4. Update Supabase staged_questions with verification_batch_id
        for q_id in question_ids:
            client_sb.table("staged_questions").update({
                "verification_batch_id": batch_id
            }).eq("id", q_id).execute()

        # 5. Insert tracking session in staged_sessions
        session_record = {
            "session_id": f"batch_{batch_id.replace('/', '_')}",
            "session_data": {
                "batch_id": batch_id,
                "model_name": model_name,
                "status": "polling",
                "question_count": len(question_ids),
                "question_ids": question_ids,
                "created_at": datetime.now().isoformat(),
                "file_name": uploaded_file.name
            }
        }
        client_sb.table("staged_sessions").upsert(session_record).execute()

        return {
            "status": "submitted",
            "batch_id": batch_id,
            "submitted_count": len(question_ids),
            "question_ids": question_ids
        }

    finally:
        if os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception:
                pass

# ==============================================================================
# 2. POLL AND PROCESS BATCHES
# ==============================================================================

def poll_and_process_batches(api_key: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Polls active batches from staged_sessions, retrieves completed batch results from Gemini,
    parses verification verdicts, and updates staged_questions and staged_sessions.
    """
    import json_repair

    client_sb = get_supabase_client()
    client_genai = get_gemini_client(api_key)

    # 1. Fetch all polling batch sessions
    res_sess = client_sb.table("staged_sessions").select("*").execute()
    sessions = res_sess.data or []

    polling_sessions = []
    for s in sessions:
        sdata = s.get("session_data") or {}
        if sdata.get("status") == "polling" and sdata.get("batch_id"):
            polling_sessions.append(s)

    if not polling_sessions:
        print("[Verification Polling] No active batches in 'polling' state.")
        return []

    processed_results = []

    for s in polling_sessions:
        sdata = s.get("session_data") or {}
        batch_id = sdata["batch_id"]
        sess_id = s["session_id"]

        print(f"[Verification Polling] Checking status for batch: {batch_id}...")

        try:
            job = client_genai.batches.get(name=batch_id)
            state_str = str(job.state).upper()
            print(f"[Verification Polling] Batch {batch_id} state: {state_str}")

            if "SUCCEEDED" in state_str:
                # Batch finished successfully
                output_file_name = None
                if hasattr(job, "dest") and job.dest:
                    output_file_name = getattr(job.dest, "file_name", None) or job.dest
                if not output_file_name:
                    output_file_name = getattr(job, "output_file", None)

                results_map = {}

                # Read output content
                if output_file_name:
                    print(f"[Verification Polling] Downloading output file: {output_file_name}...")
                    file_content_bytes = client_genai.files.download(file=output_file_name)
                    output_text = file_content_bytes.decode("utf-8") if isinstance(file_content_bytes, bytes) else str(file_content_bytes)
                    for line in output_text.strip().split("\n"):
                        if not line.strip():
                            continue
                        try:
                            item = json.loads(line)
                            cid = item.get("custom_id")
                            resp = item.get("response", {})
                            candidates = resp.get("candidates", [])
                            if candidates:
                                text_content = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                                results_map[cid] = text_content
                        except Exception as e:
                            print(f"[Verification Polling] Error parsing result line: {e}")

                # Update staged_questions
                passed_count = 0
                failed_count = 0

                for q_id, raw_verdict_text in results_map.items():
                    # Each result is processed independently -- a malformed/truncated verdict
                    # for one question (e.g. Gemini output cut off before the JSON verdict was
                    # emitted) must never abort processing of the other results in this batch.
                    try:
                        # Parse JSON verdict
                        cleaned = clean_json_response(raw_verdict_text)
                        verdict_json: Any = {}
                        try:
                            verdict_json = json.loads(cleaned)
                        except Exception:
                            try:
                                verdict_json = json_repair.repair_json(cleaned, return_objects=True)
                            except Exception as e:
                                print(f"[Verification Polling] Failed parsing verdict for {q_id}: {e}")

                        if not isinstance(verdict_json, dict):
                            # json.loads/json_repair succeeded but produced a non-dict (e.g. an
                            # empty string) -- typically an incomplete/truncated model response
                            # with no closing </scratchpad> or JSON body at all.
                            print(f"[Verification Polling] Verdict for {q_id} was not a JSON object (got {type(verdict_json).__name__}); treating as unparseable.")
                            verdict_json = {
                                "verified": False,
                                "remarks": "Verifier response could not be parsed as a JSON object (raw output was likely incomplete or truncated). Treated as failed verification for retry."
                            }

                        is_verified = bool(verdict_json.get("verified", False))
                        remarks = verdict_json.get("remarks", "No remarks provided.")
                        derived_ans = verdict_json.get("derived_answer", "")

                        # Fetch current question
                        q_res = client_sb.table("staged_questions").select("*").eq("id", q_id).execute()
                        if not q_res.data:
                            continue

                        q_row = q_res.data[0]
                        if q_row.get("verification_batch_id") != batch_id:
                            continue

                        if (q_row.get("verification_data") or {}).get("needs_human_review"):
                            continue

                        vdata = q_row.get("verification_data") or {
                            "remarks": None,
                            "regeneration_attempts": 0,
                            "needs_human_review": False,
                            "history": []
                        }
                        history = vdata.get("history") or []

                        if is_verified:
                            passed_count += 1
                            vdata = {
                                "status": "passed",
                                "derived_answer": derived_ans,
                                "remarks": remarks
                            }
                        else:
                            failed_count += 1
                            attempts = int(vdata.get("regeneration_attempts", 0))
                            if attempts >= 2:
                                vdata["needs_human_review"] = True
                                # do not increment further, do not touch remarks/history again
                            else:
                                attempts += 1
                                vdata["regeneration_attempts"] = attempts
                                vdata["remarks"] = remarks
                                if attempts >= 2:
                                    vdata["needs_human_review"] = True
                                history.append({
                                    "timestamp": datetime.now().isoformat(),
                                    "status": "failed",
                                    "attempt": attempts,
                                    "derived_answer": derived_ans,
                                    "remarks": remarks
                                })
                                vdata["history"] = history

                        # Update question_data embedded structure
                        q_data = q_row.get("question_data") or {}
                        q_data["verified"] = is_verified
                        q_data["verification_data"] = vdata

                        # Clear lock and save to Supabase
                        client_sb.table("staged_questions").update({
                            "verified": is_verified,
                            "verification_data": vdata,
                            "question_data": q_data,
                            "verification_batch_id": None
                        }).eq("id", q_id).execute()
                    except Exception as item_err:
                        print(f"[Verification Polling] Unexpected error processing verdict for {q_id}, skipping (will remain locked and retried on next poll): {item_err}")
                        continue

                # Mark batch session as completed
                sdata["status"] = "completed"
                sdata["passed_count"] = passed_count
                sdata["failed_count"] = failed_count
                sdata["completed_at"] = datetime.now().isoformat()
                client_sb.table("staged_sessions").update({
                    "session_data": sdata
                }).eq("session_id", sess_id).execute()

                print(f"[Verification Polling] Batch {batch_id} completed: {passed_count} passed, {failed_count} failed.")
                processed_results.append({
                    "batch_id": batch_id,
                    "status": "completed",
                    "passed": passed_count,
                    "failed": failed_count
                })

            elif "FAILED" in state_str or "CANCELLED" in state_str or "EXPIRED" in state_str:
                # Release locks
                err_msg = getattr(job, "error", None) or "Batch failed in Gemini API"
                print(f"[Verification Polling] Batch {batch_id} ended with state: {state_str}. Error: {err_msg}")
                
                # Release locks for questions in this batch
                client_sb.table("staged_questions").update({
                    "verification_batch_id": None
                }).eq("verification_batch_id", batch_id).execute()

                sdata["status"] = "failed"
                sdata["error"] = str(err_msg)
                client_sb.table("staged_sessions").update({
                    "session_data": sdata
                }).eq("session_id", sess_id).execute()

                processed_results.append({
                    "batch_id": batch_id,
                    "status": "failed",
                    "error": str(err_msg)
                })

            else:
                # Still running / pending
                print(f"[Verification Polling] Batch {batch_id} is still in progress ({state_str}).")
                processed_results.append({
                    "batch_id": batch_id,
                    "status": "in_progress",
                    "state": state_str
                })

        except Exception as e:
            print(f"[Verification Polling] Error checking batch {batch_id}: {e}")

    return processed_results

# ==============================================================================
# 3. PROCESS CORRECTIONS
# ==============================================================================

def correct_single_staged_question(
    row: Dict[str, Any],
    fix_prompt: Optional[str] = None,
    model_name: str = DEFAULT_GENERATION_MODEL,
    meta_api_key: Optional[str] = None,
    is_human_initiated: bool = False
) -> Optional[Dict[str, Any]]:
    """
    Core helper to re-generate/correct a single staged question using Meta LLM.
    Used by both automated process_corrections() and human_correct_questions().
    """
    client_sb = get_supabase_client()
    staged_id = row["id"]
    q_data = row.get("question_data") or {}
    vdata = row.get("verification_data") or {}
    subtopic_id = row.get("subtopic_id") or q_data.get("subtopic_id", "General")
    subject = q_data.get("subject", "General")
    q_type = q_data.get("question_type", "mcq")
    diff_level = q_data.get("difficulty_level", 3)
    sources = row.get("sources") or q_data.get("sources") or []

    verifier_remarks = vdata.get("remarks") or "Fix scientific and distractor inaccuracies."
    prev_q_text = q_data.get("question_text", "")
    prev_answer = q_data.get("correct_answer", q_data.get("answer_key", ""))

    human_guidance = ""
    if fix_prompt and fix_prompt.strip():
        human_guidance = f"\nHUMAN REVIEWER FIX INSTRUCTION:\n{fix_prompt.strip()}\n"

    correction_guidance = (
        f"PREVIOUS REJECTED QUESTION:\n"
        f"Question: {prev_q_text}\n"
        f"Claimed Answer: {prev_answer}\n\n"
        f"VERIFIER CRITIQUE & REASONS FOR REJECTION:\n"
        f"{verifier_remarks}\n"
        f"{human_guidance}\n"
        f"CORRECTION INSTRUCTION:\n"
        f"Create a corrected, scientifically rigorous question on the same subtopic that completely "
        f"resolves the critique and guidance above. Ensure the correct option is unambiguous and distractors are distinct."
    )

    try:
        # Re-generate question using Meta's Model API
        new_qs = generate_questions(
            subtopic_id=subtopic_id,
            topic_name=subject,
            subtopic_name=subject,
            direct_sources=[{"type": "textbook", "title": "Correction Guidance", "content": correction_guidance}] + sources,
            num_questions=1,
            question_type=q_type,
            difficulty_level=diff_level,
            model_name=model_name,
            api_key=meta_api_key
        )

        if not new_qs:
            return None

        new_q = new_qs[0]

        history = list(vdata.get("history") or [])
        if is_human_initiated:
            prompt_used = fix_prompt.strip() if fix_prompt and fix_prompt.strip() else "none"
            history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "action": "human_initiated_resend",
                "fix_prompt": prompt_used,
                "remarks": f"Human-initiated resend. Fix prompt: {prompt_used}"
            })

        # Preserve history and attempt count, leave attempt-cap logic untouched
        new_vdata = {
            "remarks": None,
            "regeneration_attempts": vdata.get("regeneration_attempts", 0),
            "needs_human_review": False,
            "history": history
        }
        new_q["verification_data"] = new_vdata
        new_q["verified"] = None
        new_q["id"] = staged_id

        # Overwrite staged_questions row and reset lock & verification status
        client_sb.table("staged_questions").update({
            "question_data": new_q,
            "verified": None,
            "verification_batch_id": None,
            "verification_data": new_vdata
        }).eq("id", staged_id).execute()

        return {
            "id": staged_id,
            "question_text": new_q.get("question_text")
        }
    except Exception as e:
        print(f"[Corrections] Failed to regenerate question {staged_id}: {e}")
        return None


def process_corrections(
    model_name: str = DEFAULT_GENERATION_MODEL,
    meta_api_key: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Queries staged_questions for failed questions (verified = False and needs_human_review = False).
    Re-generates improved questions with the Verifier's remarks appended as strict correction constraints.
    Overwrites the row, resets verified = NULL and verification_batch_id = NULL for the next verification batch.
    """
    client_sb = get_supabase_client()

    # Query failed questions that do NOT need human review yet
    res = client_sb.table("staged_questions") \
        .select("*") \
        .eq("verified", False) \
        .execute()

    rows = res.data or []
    eligible_rows = []
    for r in rows:
        vdata = r.get("verification_data") or {}
        if not vdata.get("needs_human_review", False):
            eligible_rows.append(r)

    if not eligible_rows:
        print("[Corrections Loop] No failed questions eligible for automated regeneration.")
        return []

    print(f"[Corrections Loop] Processing corrections for {len(eligible_rows)} failed questions...")

    corrected_records = []
    for r in eligible_rows:
        staged_id = r["id"]
        res_item = correct_single_staged_question(
            row=r,
            fix_prompt=None,
            model_name=model_name,
            meta_api_key=meta_api_key,
            is_human_initiated=False
        )
        if res_item:
            print(f"[Corrections Loop] Successfully regenerated and reset question {staged_id}.")
            corrected_records.append({
                "id": staged_id,
                "status": "regenerated",
                "question_text": res_item.get("question_text")
            })

    return corrected_records


def human_correct_questions(
    question_ids: List[str],
    fix_prompt: Optional[str] = None,
    model_name: str = DEFAULT_GENERATION_MODEL,
    meta_api_key: Optional[str] = None
) -> Dict[str, Any]:
    """
    Human-initiated question correction and resend with optional fix prompt.
    Reuses the Meta LLM correction/regeneration pipeline from process_corrections.
    Strictly enforces attempt cap: skips rows where needs_human_review is True AND regeneration_attempts >= 2.
    """
    client_sb = get_supabase_client()
    processed = []
    skipped = []
    failures = []

    clean_fix_prompt = (fix_prompt or "").strip()

    for q_id in question_ids:
        try:
            # 1. Fetch current question row
            res = client_sb.table("staged_questions").select("*").eq("id", q_id).execute()
            if not res.data:
                failures.append({
                    "id": q_id,
                    "reason": "Question not found in staged_questions."
                })
                continue

            row = res.data[0]
            vdata = row.get("verification_data") or {}
            attempts = int(vdata.get("regeneration_attempts", 0))
            needs_review = vdata.get("needs_human_review") is True

            # 2. Check if permanently parked at attempt cap
            if needs_review and attempts >= 2:
                skipped.append({
                    "id": q_id,
                    "reason": f"Question permanently parked for human review (regeneration_attempts={attempts} >= 2, needs_human_review=True)."
                })
                continue

            # 3. Perform correction/regeneration
            res_item = correct_single_staged_question(
                row=row,
                fix_prompt=clean_fix_prompt if clean_fix_prompt else None,
                model_name=model_name,
                meta_api_key=meta_api_key,
                is_human_initiated=True
            )

            if res_item:
                processed.append({
                    "id": q_id,
                    "question_text": res_item.get("question_text")
                })
            else:
                failures.append({
                    "id": q_id,
                    "reason": "Meta LLM generation failed or returned empty results."
                })

        except Exception as e:
            failures.append({
                "id": q_id,
                "reason": str(e)
            })

    return {
        "status": "success",
        "processed": len(processed),
        "skipped": skipped,
        "failures": failures
    }


# ==============================================================================
# 4. LATEX NORMALIZATION & PROMOTION TO PRODUCTION ENGINE
# ==============================================================================

def normalize_latex(val: Any, parent_key: Optional[str] = None) -> Any:
    """
    Recursively normalizes mathematical expressions by converting unicode math symbols
    to LaTeX commands, bracket-matching square roots, and ensuring mathematical expressions
    containing LaTeX commands, superscripts, or subscripts are enclosed in LaTeX delimiters ($...$).
    Excludes metadata and identifier keys from mutation.
    """
    if val is None:
        return None

    if isinstance(val, list):
        return [normalize_latex(item, parent_key=parent_key) for item in val]

    if isinstance(val, dict):
        EXCLUDED_KEYS = {
            "id", "staged_id", "subtopic_id", "chapter_id", "left_id", "right_id",
            "session_id", "question_type", "section_label", "status", "figure_url",
            "url", "cache_id", "type", "step_number"
        }
        res = {}
        for k, v in val.items():
            if k in EXCLUDED_KEYS:
                res[k] = v
            else:
                res[k] = normalize_latex(v, parent_key=k)
        return res

    if isinstance(val, str):
        text = val
        if not text.strip():
            return text

        # 1. Unicode replacements
        replacements = [
            ("⁻¹", r"^{-1}"),
            ("⁻²", r"^{-2}"),
            ("²", r"^2"),
            ("³", r"^3"),
            ("≈", r"\approx"),
            ("≠", r"\neq"),
            ("≤", r"\le"),
            ("≥", r"\ge"),
            ("μ", r"\mu"),
            ("θ", r"\theta"),
            ("Ω", r"\Omega"),
            ("σ", r"\sigma"),
            ("π", r"\pi"),
            ("Δ", r"\Delta"),
            ("α", r"\alpha"),
            ("β", r"\beta"),
            ("λ", r"\lambda"),
            ("°", r"^\circ"),
            ("×", r"\times"),
            ("÷", r"\div"),
        ]
        for uni, lat in replacements:
            text = text.replace(uni, lat)

        # 2. Square root bracket matching
        text = re.sub(r"√\(([^)]+)\)", r"\\sqrt{\1}", text)
        text = re.sub(r"√\{([^}]+)\}", r"\\sqrt{\1}", text)
        text = re.sub(r"√([0-9a-zA-Z\\]+)", r"\\sqrt{\1}", text)
        text = text.replace("√", r"\sqrt")

        # 3. Delimiter wrapping: if a segment has math operators or LaTeX commands (\, ^, _) and is not inside $...$, $$...$$, \(...\), or \[...\]
        has_delimiter = bool(
            re.search(r"\$.*?\$", text) or 
            re.search(r"\\\(.*?\\\)", text) or 
            re.search(r"\\\[.*?\\\]", text)
        )

        if not has_delimiter:
            if any(cmd in text for cmd in [r"\mu", r"\theta", r"\Omega", r"\sigma", r"\pi", r"\Delta", r"\alpha", r"\beta", r"\lambda", r"^\circ", r"\times", r"\div", r"\sqrt", r"\frac", r"\approx", r"\le", r"\ge", r"\ne", r"\to", r"\in", r"\sin", r"\cos", r"\tan", r"\omega"]) or re.search(r"(?:\^|_)\{?[0-9a-zA-Z\\+-]+\}?", text):
                atom_pattern = re.compile(
                    r"(?:\\[a-zA-Z]+(?:\{[^}]*\})*|\d+\.\d+|[a-zA-Z0-9]+)"
                    r"(?:(?:\^|_)(?:\{[^}]*\}|\\[a-zA-Z]+|-?[0-9a-zA-Z]+))*"
                )
                raw_matches = list(atom_pattern.finditer(text))
                math_matches = [m for m in raw_matches if re.search(r"[\\^_]", m.group(0))]

                if math_matches:
                    merged = []
                    cur_start, cur_end = math_matches[0].start(), math_matches[0].end()
                    for m in math_matches[1:]:
                        if m.start() == cur_end:
                            cur_end = m.end()
                        else:
                            merged.append((cur_start, cur_end))
                            cur_start, cur_end = m.start(), m.end()
                    merged.append((cur_start, cur_end))

                    parts = []
                    last_idx = 0
                    for start, end in merged:
                        parts.append(text[last_idx:start])
                        parts.append(f"${text[start:end]}$")
                        last_idx = end
                    parts.append(text[last_idx:])
                    text = "".join(parts)

        return text

    return val


# =========================================================================
# MCQ OPTION-ORDER SHUFFLING (de-biasing the correct answer's position)
#
# Staged MCQ generation has a measured bias toward the correct answer landing
# on option A (~66% of a 50-question sample vs. ~25% expected by chance).
# Shuffling is applied here, at promotion time, operating only on the
# text-matched representation (options: plain text array, correct_answer:
# the literal correct text) -- that representation's correctness is
# order-independent by construction, so reordering it requires no other
# bookkeeping. The separate, letter/position-based top-level representation
# is retired in favor of storing the same text everywhere (see
# promote_verified_questions) rather than recomputing a letter to match.
#
# Skipped (left in original order) whenever the explanation text names a
# specific option by letter (e.g. "Distractor A") -- shuffling would make
# that reference point at the wrong option. Measured at ~2% of staged MCQs
# in a 50-question sample; skip counts are returned so real scope is visible
# rather than silently accepted.
# =========================================================================

LETTER_REFERENCE_PATTERN = re.compile(
    r"\b(option|choice|distractor|answer)\s+[A-D]\b"
    r"|\b[A-D]\s+(is|was|reflects|represents|correctly|incorrectly)\b",
    re.IGNORECASE
)


def _explanation_references_option_letter(explanation: Any) -> bool:
    """True if explanation text names a specific option by letter (A-D)."""
    if explanation is None:
        return False
    text = json.dumps(explanation) if isinstance(explanation, (dict, list)) else str(explanation)
    return bool(LETTER_REFERENCE_PATTERN.search(text))


def shuffle_mcq_options_if_safe(
    options: List[str],
    correct_answer_text: str,
    explanation: Any,
) -> Tuple[List[str], str, bool, Optional[str]]:
    """
    Attempts to shuffle an MCQ's option order. Returns
    (new_options, correct_answer_text, was_shuffled, skip_reason).

    correct_answer_text is returned unchanged in all cases -- it identifies
    the correct option by content, not position, so it never needs
    recomputing; only the options array order changes.

    skip_reason is None when shuffled; otherwise one of:
      - "not_enough_options": fewer than 2 options to shuffle
      - "answer_not_found_in_options": correct_answer_text isn't an exact
        match in options (can't safely confirm which one is correct)
      - "explanation_references_letter": explanation names a specific
        option by letter; shuffling could make that reference point at
        the wrong option
    """
    opts = list(options or [])

    if len(opts) < 2:
        return opts, correct_answer_text, False, "not_enough_options"

    if correct_answer_text not in opts:
        return opts, correct_answer_text, False, "answer_not_found_in_options"

    if _explanation_references_option_letter(explanation):
        return opts, correct_answer_text, False, "explanation_references_letter"

    shuffled = list(opts)
    random.shuffle(shuffled)
    return shuffled, correct_answer_text, True, None


def promote_verified_questions(
    question_ids: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Promotes verified and approved AI-generated questions from staged_questions into the production
    `questions` table. Applies Unicode->LaTeX normalization, delimiter checks, and backslash escaping.
    Uses Python-side JSONB filtering to safely check needs_human_review and promoted_to_production.
    """
    client_sb = get_supabase_client()

    # 1. Fetch questions from staged_questions
    if question_ids:
        res = client_sb.table("staged_questions").select("*").in_("id", question_ids).execute()
    else:
        # Query on top-level boolean column only; JSONB checks performed in Python
        res = client_sb.table("staged_questions").select("*").eq("verified", True).execute()

    rows = res.data or []

    # 2. Python-side filtering for human review and promotion status
    eligible_rows = []
    for r in rows:
        vdata = r.get("verification_data") or {}
        # Explicit guard: only verified=True questions can be promoted
        if r.get("verified") is not True:
            continue
        # Skip if flagged for human review
        if vdata.get("needs_human_review") is True:
            continue
        # Skip if already promoted (checked in verification_data and top-level column if present)
        if vdata.get("promoted_to_production") is True or r.get("promoted_to_production") is True:
            continue
        eligible_rows.append(r)

    if not eligible_rows:
        return {
            "status": "idle",
            "message": "No eligible verified questions found for promotion.",
            "total_evaluated": len(rows),
            "promoted_count": 0,
            "promoted_ids": [],
            "failures": []
        }

    print(f"[Promotion Engine] Promoting {len(eligible_rows)} verified questions to production 'questions' table...")

    promoted_records = []
    failures = []
    mcq_shuffle_stats = {"shuffled": 0, "skipped": 0, "skip_reasons": []}

    for r in eligible_rows:
        staged_id = str(r["id"])
        try:
            outer = r.get("question_data") or {}
            inner = outer.get("question_data") or {}
            raw_q_text = outer.get("question_text") or r.get("question_text") or ""
            raw_explanation = outer.get("explanation") if outer.get("explanation") is not None else r.get("explanation")
            raw_correct_ans = outer.get("correct_answer") or outer.get("answer_key") or inner.get("correct_answer") or r.get("correct_answer", "")
            raw_q_type = str(outer.get("question_type") or r.get("question_type") or "mcq").strip().lower()
            subtopic_id = outer.get("subtopic_id") or r.get("subtopic_id")
            session_id = r.get("session_id") or "ai_generated_batch"
            media_url = r.get("media_url") or outer.get("media_url") or outer.get("figure_url")
            sources = r.get("sources") or outer.get("sources") or []
            vdata = r.get("verification_data") or {
                "status": "passed",
                "derived_answer": raw_correct_ans,
                "remarks": "Verified valid."
            }

            # Step 1: Type-specific schema mapping for production mobile app
            if raw_q_type == "mcq":
                new_options, mcq_correct_text, was_shuffled, skip_reason = shuffle_mcq_options_if_safe(
                    options=inner.get("options", []),
                    correct_answer_text=inner.get("correct_answer", ""),
                    explanation=raw_explanation,
                )
                mapped_q_data = {
                    "options": new_options,
                    "correct_answer": mcq_correct_text
                }
                mcq_shuffle_stats["shuffled" if was_shuffled else "skipped"] += 1
                if skip_reason:
                    mcq_shuffle_stats["skip_reasons"].append({"staged_id": staged_id, "reason": skip_reason})
                # Consolidate the top-level correct_answer column onto the same text-matched
                # representation used here -- the letter/position-based value this field held
                # previously was unreliable even before shuffling (raw formulas and full
                # sentences were observed leaking through the LLM's raw answer field for some
                # questions), and text is what the documented question_data contract already
                # uses for every question type. This assumption (that nothing external reads
                # this column positionally) is not verified against Sadhana's own code, which
                # isn't in this repo -- flagged, not confirmed.
                raw_correct_ans = mcq_correct_text
            elif raw_q_type == "tof":
                mapped_q_data = {
                    "correct_answer": inner.get("correct_answer", "")
                }
            elif raw_q_type == "mtf":
                column_a = [
                    {**item, "id": str(item["id"])} if isinstance(item, dict) and "id" in item else item
                    for item in inner.get("left_column", [])
                ]
                column_b = [
                    {**item, "id": str(item["id"])} if isinstance(item, dict) and "id" in item else item
                    for item in inner.get("right_column", [])
                ]
                correct_pairs = inner.get("correct_pairs", [])
                correct_matches = {
                    str(p["left_id"]): str(p["right_id"])
                    for p in correct_pairs
                    if isinstance(p, dict) and p.get("left_id") is not None and p.get("right_id") is not None
                }
                mapped_q_data = {
                    "column_a": column_a,
                    "column_b": column_b,
                    "correct_matches": correct_matches,
                    "options": inner.get("options", []),
                    "correct_answer": inner.get("correct_answer", "")
                }
            else:
                print(f"[Promotion Engine] Warning: Question {staged_id} with type '{raw_q_type}' has no explicit mapping; passing inner question_data unchanged.")
                mapped_q_data = inner

            # Step a: Normalize LaTeX (Unicode -> LaTeX and math delimiters)
            norm_q_text = normalize_latex(raw_q_text)
            norm_q_data = normalize_latex(mapped_q_data)
            norm_explanation = normalize_latex(raw_explanation) if raw_explanation is not None else None
            norm_correct_ans = normalize_latex(raw_correct_ans)

            # Step b: Pass normalized LaTeX through directly without extra backslash doubling
            escaped_q_text = norm_q_text
            escaped_q_data = norm_q_data
            escaped_explanation = norm_explanation
            escaped_correct_ans = norm_correct_ans

            req_keywords = outer.get("required_keywords") or r.get("required_keywords") or []
            diff_level = outer.get("difficulty_level") if outer.get("difficulty_level") is not None else r.get("difficulty_level")
            if diff_level is None:
                diff_level = 3
            else:
                diff_level = int(diff_level)
            sec_label = outer.get("section_label") if outer.get("section_label") is not None else r.get("section_label")
            sec_index = outer.get("section_index") if outer.get("section_index") is not None else r.get("section_index")
            is_simulation_only = bool(outer.get("is_simulation_only") or r.get("is_simulation_only") or False)

            # Step c: Build production insert row from normalized+escaped local variables
            prod_row = {
                "question_text": escaped_q_text,
                "question_type": raw_q_type,
                "correct_answer": escaped_correct_ans,
                "question_data": escaped_q_data,
                "subtopic_id": str(subtopic_id) if subtopic_id else None,
                "batch": session_id,
                "media_url": media_url,
                "is_ai_generated": True,
                "is_simulation_only": is_simulation_only,
                "explanation": escaped_explanation,
                "verified": True,
                "verification_data": vdata,
                "sources": sources,
                "required_keywords": req_keywords,
                "difficulty_level": diff_level,
                "section_label": sec_label,
                "section_index": sec_index
            }

            # Step d: Insert into production 'questions' table
            ins_res = client_sb.table("questions").insert(prod_row).execute()
            if not ins_res.data:
                raise RuntimeError(f"Insert returned empty response for staged question {staged_id}")

            # Step e: ONLY on success, update staged_questions row with promotion status
            vdata["promoted_to_production"] = True
            vdata["promoted_at"] = datetime.utcnow().isoformat()

            client_sb.table("staged_questions").update({
                "verification_data": vdata
            }).eq("id", staged_id).execute()

            promoted_records.append({
                "id": staged_id,
                "production_id": ins_res.data[0].get("id") if ins_res.data else None,
                "question_text": norm_q_text[:80] + "..." if len(str(norm_q_text)) > 80 else norm_q_text
            })
            print(f"[Promotion Engine] Successfully promoted question {staged_id} to production.")

        except Exception as e:
            err_msg = str(e)
            print(f"[Promotion Engine] Failed to promote staged question {staged_id}: {err_msg}")
            failures.append({
                "id": staged_id,
                "error": err_msg
            })

    print(
        f"[Promotion Engine] MCQ option shuffling: {mcq_shuffle_stats['shuffled']} shuffled, "
        f"{mcq_shuffle_stats['skipped']} skipped (kept in original order)."
    )

    return {
        "status": "success",
        "total_evaluated": len(eligible_rows),
        "promoted_count": len(promoted_records),
        "promoted_questions": promoted_records,
        "failures": failures,
        "mcq_option_shuffle": mcq_shuffle_stats
    }


def batch_shuffle_staged_mcq_options(dry_run: bool = False) -> Dict[str, Any]:
    """
    One-time pass: shuffles option order for MCQ questions currently sitting in staged_questions
    that have not yet been promoted to production. Intended to be run once, directly -- not wired
    to a recurring endpoint or scheduled job.

    Unlike promote_verified_questions(), this does NOT consolidate the top-level correct_answer/
    answer_key onto text. staged_questions rows are still read by this app's own "Review & Format"
    tab (createQuestionCardHTML in app.js), which highlights the correct option by matching
    answer_key against each option's letter label -- confirmed directly in that code. So here the
    top-level {label, text} options array and the answer_key/correct_answer letter are both
    recomputed to stay internally consistent after the shuffle, rather than replaced with text.
    Only the separate, external-facing `questions` production table (via promote_verified_questions)
    switches that representation to text.

    dry_run=True computes and reports what would happen without writing anything.
    """
    client_sb = get_supabase_client()

    res = client_sb.table("staged_questions").select("*").execute()
    rows = res.data or []

    stats = {
        "total_staged": len(rows),
        "mcq_total": 0,
        "already_promoted_skipped": 0,
        "shuffled": 0,
        "skipped": 0,
        "skip_reasons": [],
        "updated_ids": [],
    }

    for r in rows:
        qd = r.get("question_data") or {}
        if str(qd.get("question_type") or "").strip().lower() != "mcq":
            continue
        stats["mcq_total"] += 1

        vdata = r.get("verification_data") or {}
        if vdata.get("promoted_to_production") is True:
            stats["already_promoted_skipped"] += 1
            continue

        inner = qd.get("question_data") or {}
        explanation = qd.get("explanation")

        new_options, correct_text, was_shuffled, skip_reason = shuffle_mcq_options_if_safe(
            options=inner.get("options", []),
            correct_answer_text=inner.get("correct_answer", ""),
            explanation=explanation,
        )

        if not was_shuffled:
            stats["skipped"] += 1
            if skip_reason:
                stats["skip_reasons"].append({"staged_id": str(r["id"]), "reason": skip_reason})
            continue

        stats["shuffled"] += 1

        # Recompute the letter matching the correct text's new position, keeping the top-level
        # {label, text} representation internally consistent for this app's own review UI.
        new_correct_idx = new_options.index(correct_text)
        new_letter = chr(65 + new_correct_idx)

        updated_qd = dict(qd)
        updated_qd["question_data"] = {**inner, "options": new_options, "correct_answer": correct_text}
        updated_qd["options"] = [{"label": chr(65 + i), "text": opt} for i, opt in enumerate(new_options)]
        updated_qd["correct_answer"] = new_letter
        updated_qd["answer_key"] = new_letter

        stats["updated_ids"].append(str(r["id"]))

        if not dry_run:
            client_sb.table("staged_questions").update({"question_data": updated_qd}).eq("id", r["id"]).execute()

    print(
        f"[Batch Shuffle] {stats['mcq_total']} MCQ staged question(s) found, "
        f"{stats['already_promoted_skipped']} already promoted (untouched), "
        f"{stats['shuffled']} shuffled, {stats['skipped']} skipped."
        + (" [DRY RUN -- nothing written]" if dry_run else "")
    )

    return stats

