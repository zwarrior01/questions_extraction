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

DEFAULT_VERIFIER_MODEL = os.getenv("VERIFIER_MODEL", "muse-spark-1.3-contributor")
from backend.services.model_registry import get_task_model  # noqa: E402

def get_gemini_client(api_key: Optional[str] = None):
    """Initializes and returns the Google GenAI client."""
    from google import genai
    key = api_key or os.getenv("GEMINI_API_KEY")
    if not key:
        raise ValueError("GEMINI_API_KEY is not configured in environment or request.")
    key = key.strip("'\" ")
    return genai.Client(api_key=key)


# ==============================================================================
# TOKEN-EFFICIENT VERIFIER DESIGN
# ------------------------------------------------------------------------------
# The previous verifier sent, for EVERY question, a ~1.4k-token system prompt
# glued into the user turn, the question as indent=2 JSON (options duplicated
# in two places, plus keywords/section metadata the verifier never needs), and
# asked for a free-form <scratchpad> derivation -- output tokens on top of the
# model's own internal thinking. Now:
#   1. Deterministic local checks (question_quality) run first; structurally
#      broken questions never reach Gemini.
#   2. VERIFIER_GROUP_SIZE questions share one request, so the compact system
#      instruction is paid once per group instead of once per question.
#   3. Questions are rendered as compact plain text (no JSON indentation, no
#      duplicated options, no metadata).
#   4. Output is schema-constrained JSON with a short verdict per question --
#      no written scratchpad; the model reasons internally (optionally capped
#      via VERIFIER_THINKING_LEVEL / VERIFIER_THINKING_BUDGET).
#   5. Real token usage from each batch is logged to the analytics table.
# ==============================================================================

VERIFIER_GROUP_SIZE = max(1, int(os.getenv("VERIFIER_GROUP_SIZE", "8")))
VERIFIER_EXPLANATION_CHARS = int(os.getenv("VERIFIER_EXPLANATION_CHARS", "1200"))
VERIFIER_MAX_FIX_WORDS = 10
FORMATTING_CATEGORIES = {"LATEX_ERROR", "LATEX", "FORMATTING", "FORMAT", "NOTATION"}
MAX_REGENERATION_ATTEMPTS = 2
OPTION_LETTERS = "ABCDEFGH"

VERDICT_RESPONSE_SCHEMA = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "id": {"type": "STRING"},
            "ok": {"type": "BOOLEAN"},
            "ans": {"type": "STRING"},
            "cat": {"type": "ARRAY", "items": {"type": "STRING"}},
            "fix": {"type": "STRING"},
            "lvl": {"type": "INTEGER"},
        },
        "required": ["id", "ok", "ans", "cat", "fix"],
    },
}


def build_verifier_system_prompt() -> str:
    """Compact auditor instruction, shared by every question in a request group."""
    return """You are the independent answer-key auditor for a NEET / JEE question bank.
For EACH question: first solve it yourself from first principles, then compare with the claimed answer.

Set ok=false only for real defects, using these codes in "cat":
- WRONG_ANSWER: your answer differs from the claim; an MCQ has zero or several correct options; for mcq_multi the claimed set is not exactly the correct set; a [fib] numerical blank is outside its tolerance.
- SCIENTIFIC_FLAW: incorrect science/maths, missing data, or unrealistic/out-of-syllabus assumptions.
- AMBIGUOUS_STEM: the stem cannot be answered uniquely.
- POOR_DISTRACTOR: an option is trivially eliminable (e.g. wrong units) or duplicates another.
- EXPLANATION: the explanation is wrong, contradicts the answer, or skips the decisive step.

Before you pass an item, try to DEFEND EACH WRONG OPTION as a careful student would: if one can be defended from the
textbook, or the stem leaves out a direction/orientation/condition the answer depends on (which way an incline faces,
pulley side, direction of acceleration), set ok=false with AMBIGUOUS_STEM and say what is missing.

IGNORE ALL FORMATTING: LaTeX, delimiters, unicode symbols, notation style and markdown are normalised by the app; never fail or comment on them.
If a question has a figure, you only see its description; do not fail it for missing visual details.
Never fail a question because options/columns are not repeated in the stem (they are stored separately), for style preferences, for tof/mtf/theory not being MCQs, or because a theory answer is conceptual rather than numeric.
"official key" means the answer came from the official NCERT key: still flag it if it is clearly wrong.

Also rate "lvl", the difficulty the item REALLY has (ignore any label): 1 recall of one NCERT fact; 2 one concept, one step;
3 NEET standard, two linked ideas or steps; 4 JEE Main, several concepts, 2-4 steps; 5 JEE Advanced, non-standard multi-step.

Be terse. Return a JSON array with one object per question, in the given order:
{"id": "<question id>", "ok": true|false, "ans": "<your answer, max 5 words>", "cat": [<codes, empty if ok>], "fix": "<empty if ok, else max 10 words, e.g. 'Correct answer is C, not B'>", "lvl": 1-5}"""


def clean_json_response(text: str) -> str:
    """Removes scratchpad, markdown fences, and isolates the JSON payload."""
    if "</scratchpad>" in text:
        text = text.split("</scratchpad>")[-1]
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\n?", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\n?```$", "", text)
    return text.strip()


def _one_line(text: Any, limit: int = 0) -> str:
    s = re.sub(r"\s+", " ", str(text or "")).strip()
    return (s[:limit] + "...") if limit and len(s) > limit else s


def _explanation_text(expl: Any) -> str:
    if isinstance(expl, dict):
        parts = [expl.get("summary") or ""]
        for step in expl.get("steps") or []:
            parts.append(step.get("text", "") if isinstance(step, dict) else str(step))
        if expl.get("common_mistake"):
            parts.append(f"Trap: {expl['common_mistake']}")
        return _one_line(" | ".join(p for p in parts if p), VERIFIER_EXPLANATION_CHARS)
    return _one_line(expl, VERIFIER_EXPLANATION_CHARS)


def render_question_for_verifier(q_data: Dict[str, Any], label: str) -> str:
    """Renders one staged question as compact plain text for the verifier."""
    q_type = str(q_data.get("question_type") or "mcq").lower()
    inner = q_data.get("question_data") if isinstance(q_data.get("question_data"), dict) else {}
    official = " (official key)" if q_data.get("official_answer") or q_data.get("source_kind") == "ncert_exemplar" else ""
    lines = [f"### {label} [{q_type}]", f"Stem: {_one_line(q_data.get('question_text'))}"]
    if q_data.get("has_figure") or q_data.get("figure_url"):
        lines.append(f"Figure: {_one_line(q_data.get('figure_description') or 'attached (not shown)', 200)}")

    if q_type in ("mcq", "mcq_multi"):
        options = [str(o) for o in inner.get("options") or []]
        for i, opt in enumerate(options[:len(OPTION_LETTERS)]):
            lines.append(f"{OPTION_LETTERS[i]}) {_one_line(opt)}")
        if q_type == "mcq":
            ans = inner.get("correct_answer", "")
            claimed = OPTION_LETTERS[options.index(ans)] if ans in options else _one_line(ans)
        else:
            claimed = ",".join(
                OPTION_LETTERS[options.index(a)] if a in options else _one_line(a)
                for a in inner.get("correct_answers") or []
            )
        lines.append(f"Claimed{official}: {claimed}")
    elif q_type == "mtf":
        left = "; ".join(f"{i.get('id')}. {_one_line(i.get('text'))}" for i in inner.get("left_column") or [] if isinstance(i, dict))
        right = "; ".join(f"{i.get('id')}. {_one_line(i.get('text'))}" for i in inner.get("right_column") or [] if isinstance(i, dict))
        lines.append(f"Column I: {left}")
        lines.append(f"Column II: {right}")
        if inner.get("options"):
            lines.append("Codes: " + " / ".join(_one_line(o) for o in inner["options"]))
        lines.append(f"Claimed{official}: {_one_line(inner.get('correct_answer'))}")
    elif q_type == "fib":
        for b in inner.get("blanks") or []:
            if isinstance(b, dict):
                tol = f" (tolerance {b['tolerance']})" if b.get("tolerance") not in (None, "") else ""
                lines.append(f"Blank [{b.get('id')}] claimed{official}: {_one_line(b.get('correct'))} {b.get('unit') or ''}{tol}".rstrip())
    else:
        label_name = "Model answer" if q_type == "theory" else "Claimed"
        lines.append(f"{label_name}{official}: {_one_line(inner.get('correct_answer') or q_data.get('correct_answer'), 900)}")

    lines.append(f"Explanation: {_explanation_text(q_data.get('explanation'))}")
    return "\n".join(lines)


def build_verifier_generation_config() -> Dict[str, Any]:
    config: Dict[str, Any] = {
        "temperature": 0,
        "responseMimeType": "application/json",
        "responseSchema": VERDICT_RESPONSE_SCHEMA,
    }
    # Optional hard ceiling on output tokens per grouped request (thinking tokens count
    # toward it on some models, so it is off by default to avoid truncated verdicts).
    max_out = os.getenv("VERIFIER_MAX_OUTPUT_TOKENS", "").strip()
    if max_out.isdigit():
        config["maxOutputTokens"] = int(max_out)
    level = os.getenv("VERIFIER_THINKING_LEVEL", "").strip()
    budget = os.getenv("VERIFIER_THINKING_BUDGET", "").strip()
    if level:
        config["thinkingConfig"] = {"thinkingLevel": level}
    elif budget.lstrip("-").isdigit():
        config["thinkingConfig"] = {"thinkingBudget": int(budget)}
    return config


def build_batch_request_lines(
    rows: List[Dict[str, Any]],
    group_size: int = VERIFIER_GROUP_SIZE,
) -> Tuple[List[str], Dict[str, List[str]]]:
    """
    Packs staged rows into grouped Gemini batch requests.
    Returns (jsonl_lines, groups) where groups maps each request key to the
    ordered staged-question ids it covers (label Qn <-> ids[n-1]).
    """
    system_prompt = build_verifier_system_prompt()
    gen_config = build_verifier_generation_config()
    lines: List[str] = []
    groups: Dict[str, List[str]] = {}

    for g_idx, start in enumerate(range(0, len(rows), group_size)):
        chunk = rows[start:start + group_size]
        key = f"g{g_idx}"
        ids = [str(r["id"]) for r in chunk]
        rendered = [
            render_question_for_verifier(r.get("question_data") or {}, f"Q{i + 1}")
            for i, r in enumerate(chunk)
        ]
        user_text = (
            f"Audit these {len(chunk)} questions independently. Use ids Q1..Q{len(chunk)}.\n\n"
            + "\n\n".join(rendered)
        )
        lines.append(json.dumps({
            "key": key,
            "request": {
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_text}]}],
                "generationConfig": gen_config,
            },
        }, ensure_ascii=False))
        groups[key] = ids
    return lines, groups


def parse_group_verdicts(raw_text: str, ids: List[str]) -> Dict[str, Dict[str, Any]]:
    """Maps a grouped verifier response back onto staged ids. Unknown/missing ids are omitted."""
    import json_repair

    cleaned = clean_json_response(raw_text or "")
    try:
        parsed: Any = json.loads(cleaned)
    except Exception:
        try:
            parsed = json_repair.repair_json(cleaned, return_objects=True)
        except Exception:
            parsed = None
    if isinstance(parsed, dict):
        parsed = parsed.get("results") or parsed.get("verdicts") or [parsed]
    if not isinstance(parsed, list):
        return {}

    verdicts: Dict[str, Dict[str, Any]] = {}
    for pos, item in enumerate(parsed):
        if not isinstance(item, dict):
            continue
        m = re.search(r"(\d+)", str(item.get("id") or ""))
        idx = int(m.group(1)) - 1 if m else pos
        if not 0 <= idx < len(ids) or ids[idx] in verdicts:
            continue
        ok = item.get("ok", item.get("verified"))
        cats = item.get("cat") or []
        if isinstance(cats, str):
            cats = [cats]
        categories = [str(c).strip("[] ").upper() for c in cats if str(c).strip()]
        passed = ok is True or str(ok).lower() == "true"
        substantive = [c for c in categories if c not in FORMATTING_CATEGORIES]
        if not passed and categories and not substantive:
            passed, categories = True, []  # formatting-only complaint: the app normalises LaTeX
        try:
            level = int(item.get("lvl") or 0)
        except (TypeError, ValueError):
            level = 0
        verdicts[ids[idx]] = {
            "level": level if 1 <= level <= 5 else None,
            "verified": passed,
            "derived_answer": _clip_words(item.get("ans") or item.get("derived_answer") or "", 6),
            "categories": substantive if not passed else [],
            "fix": _clip_words(item.get("fix") or item.get("remarks") or "", VERIFIER_MAX_FIX_WORDS),
        }
    return verdicts


def _clip_words(text: Any, limit: int) -> str:
    """Hard cap on verifier text in case the model ignores the word limit."""
    words = str(text or "").split()
    return " ".join(words[:limit]) + ("..." if len(words) > limit else "")


def format_verdict_remarks(verdict: Dict[str, Any]) -> str:
    if verdict.get("verified"):
        return "Verified."
    tags = " ".join(f"[{c}]" for c in verdict.get("categories") or []) or "[UNSPECIFIED]"
    fix = verdict.get("fix") or "Rejected."
    ans = verdict.get("derived_answer")
    return f"{tags} {fix}" + (f" (Ans: {ans})" if ans else "")


def _default_vdata() -> Dict[str, Any]:
    return {"remarks": None, "regeneration_attempts": 0, "needs_human_review": False, "history": []}


def apply_verification_result(
    vdata: Optional[Dict[str, Any]],
    passed: bool,
    remarks: str,
    derived_answer: str = "",
    source: str = "gemini",
) -> Dict[str, Any]:
    """
    Pure state transition for a verification outcome. Unlike the previous
    implementation, a pass no longer discards history/attempt counters.
    """
    vdata = dict(vdata or _default_vdata())
    history = list(vdata.get("history") or [])
    now = datetime.now().isoformat()

    if passed:
        vdata.update({
            "status": "passed",
            "derived_answer": derived_answer,
            "remarks": remarks,
            "needs_human_review": False,
        })
        history.append({"timestamp": now, "status": "passed", "source": source,
                        "derived_answer": derived_answer, "remarks": remarks})
        vdata["history"] = history
        return vdata

    attempts = int(vdata.get("regeneration_attempts", 0) or 0)
    vdata["status"] = "failed"
    if attempts >= MAX_REGENERATION_ATTEMPTS:
        vdata["needs_human_review"] = True
        return vdata
    attempts += 1
    vdata["regeneration_attempts"] = attempts
    vdata["remarks"] = remarks
    vdata["needs_human_review"] = attempts >= MAX_REGENERATION_ATTEMPTS
    history.append({"timestamp": now, "status": "failed", "source": source, "attempt": attempts,
                    "derived_answer": derived_answer, "remarks": remarks})
    vdata["history"] = history
    return vdata


def _chunked(items: List[Any], size: int = 100):
    for i in range(0, len(items), size):
        yield items[i:i + size]


def _fetch_rows_by_ids(client_sb, ids: List[str]) -> Dict[str, Dict[str, Any]]:
    rows: Dict[str, Dict[str, Any]] = {}
    for chunk in _chunked(ids):
        res = client_sb.table("staged_questions").select("*").in_("id", chunk).execute()
        for r in res.data or []:
            rows[str(r["id"])] = r
    return rows


def _save_verification(client_sb, row: Dict[str, Any], passed: Optional[bool], vdata: Dict[str, Any],
                       q_data: Optional[Dict[str, Any]] = None) -> None:
    q_data = dict(q_data if q_data is not None else (row.get("question_data") or {}))
    q_data["verified"] = passed
    q_data["verification_data"] = vdata
    client_sb.table("staged_questions").update({
        "verified": passed,
        "verification_data": vdata,
        "question_data": q_data,
        "verification_batch_id": None,
    }).eq("id", row["id"]).execute()


def _log_batch_usage(model_name: str, count: int, prompt: int, output: int, total: int) -> None:
    from types import SimpleNamespace
    from backend.services.token_logger import log_token_usage
    usage = SimpleNamespace(prompt_token_count=prompt, candidates_token_count=output,
                            total_token_count=total or prompt + output)
    log_token_usage(action=f"Batch Verification ({count} questions)", model_name=model_name,
                    items_count=count, response_obj=SimpleNamespace(usage_metadata=usage))


# ==============================================================================
# 1. SUBMIT VERIFICATION BATCH
# ------------------------------------------------------------------------------
# The verifier model can be any provider (Settings -> Models -> Verification):
#   gemini -> Gemini Batch API (async, ~50% cheaper)
#   openai -> OpenAI Batch API (async, ~50% cheaper; VERIFIER_OPENAI_BATCH=0 runs direct)
#   meta / deepseek -> grouped requests run now in a background worker
# All modes share the same local gate, grouping, prompt, verdict parsing and
# staged_sessions bookkeeping, so the Review page and poller treat them alike.
# ==============================================================================

VERIFIER_DIRECT_CONCURRENCY = max(1, int(os.getenv("VERIFIER_DIRECT_CONCURRENCY", "4")))
_DIRECT_JOBS: Dict[str, Any] = {}  # batch_id -> threading.Thread (direct mode, this process only)


def build_chat_requests(
    rows: List[Dict[str, Any]],
    provider: str,
    group_size: int = VERIFIER_GROUP_SIZE,
) -> Tuple[List[Tuple[str, List[Dict[str, str]]]], Dict[str, List[str]]]:
    """Same grouping as ``build_batch_request_lines`` but as OpenAI-style chat messages."""
    from backend.services.llm_providers import NO_JSON_MODE
    system_prompt = build_verifier_system_prompt()
    if provider not in NO_JSON_MODE:
        # JSON mode needs a top-level object; parse_group_verdicts unwraps "results".
        system_prompt += '\nWrap the array in an object: {"results": [...]}.'
    requests: List[Tuple[str, List[Dict[str, str]]]] = []
    groups: Dict[str, List[str]] = {}
    for g_idx, start in enumerate(range(0, len(rows), group_size)):
        chunk = rows[start:start + group_size]
        key = f"g{g_idx}"
        groups[key] = [str(r["id"]) for r in chunk]
        requests.append((key, [{"role": "system", "content": system_prompt},
                               {"role": "user", "content": _group_user_text(chunk)}]))
    return requests, groups


def _group_user_text(chunk: List[Dict[str, Any]]) -> str:
    rendered = [render_question_for_verifier(r.get("question_data") or {}, f"Q{i + 1}") for i, r in enumerate(chunk)]
    return f"Audit these {len(chunk)} questions independently. Use ids Q1..Q{len(chunk)}.\n\n" + "\n\n".join(rendered)


def _chat_create_kwargs(provider: str, model_name: str, messages: List[Dict[str, str]]) -> Dict[str, Any]:
    from backend.services.llm_providers import chat_json_kwargs
    kw: Dict[str, Any] = {"model": model_name, "messages": messages, **chat_json_kwargs(provider)}
    if provider != "openai":  # newer OpenAI reasoning models only accept the default temperature
        kw["temperature"] = 0
    return kw


def _lock_and_record(client_sb, batch_id: str, question_ids: List[str], session_data: Dict[str, Any]) -> None:
    for chunk in _chunked(question_ids):
        client_sb.table("staged_questions").update({"verification_batch_id": batch_id}).in_("id", chunk).execute()
    client_sb.table("staged_sessions").upsert({
        "session_id": f"batch_{batch_id.replace('/', '_')}",
        "session_data": {"batch_id": batch_id, "question_ids": question_ids,
                         "created_at": datetime.now().isoformat(), **session_data},
    }).execute()


def _submit_gemini(ready, model_name, api_key, group_size) -> Dict[str, Any]:
    client_genai = get_gemini_client(api_key)
    batch_lines, groups = build_batch_request_lines(ready, group_size)
    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False, encoding="utf-8") as f:
        for line in batch_lines:
            f.write(line + "\n")
        temp_file_path = f.name
    try:
        uploaded_file = client_genai.files.upload(file=temp_file_path, config={"mime_type": "text/plain"})
        candidates = [model_name, "gemini-3.6-flash", "gemini-2.5-flash"]
        seen = set()
        ordered = [c for c in candidates if c and not (c in seen or seen.add(c))]
        batch_job, used_model, last_err = None, model_name, None
        for candidate in ordered:
            try:
                batch_job = client_genai.batches.create(model=candidate, src=uploaded_file.name)
                used_model = candidate
                break
            except Exception as e:
                print(f"[Verification Batch] Model '{candidate}' batch creation failed: {e}")
                last_err = e
        if not batch_job:
            raise last_err or RuntimeError("All batch model candidates failed.")
        return {"batch_id": batch_job.name, "model_name": used_model, "groups": groups,
                "request_count": len(batch_lines), "status": "polling", "format": "grouped_v2",
                "file_name": uploaded_file.name}
    finally:
        try:
            os.remove(temp_file_path)
        except Exception:
            pass


def _submit_openai_batch(ready, model_name, api_key, group_size) -> Dict[str, Any]:
    from backend.services.llm_providers import get_chat_client
    client = get_chat_client("openai", api_key)
    requests, groups = build_chat_requests(ready, "openai", group_size)
    with tempfile.NamedTemporaryFile(mode="w", suffix=".jsonl", delete=False, encoding="utf-8") as f:
        for key, messages in requests:
            f.write(json.dumps({"custom_id": key, "method": "POST", "url": "/v1/chat/completions",
                                "body": _chat_create_kwargs("openai", model_name, messages)}, ensure_ascii=False) + "\n")
        temp_file_path = f.name
    try:
        with open(temp_file_path, "rb") as fh:
            uploaded = client.files.create(file=fh, purpose="batch")
        job = client.batches.create(input_file_id=uploaded.id, endpoint="/v1/chat/completions", completion_window="24h")
        return {"batch_id": job.id, "model_name": model_name, "groups": groups, "request_count": len(requests),
                "status": "polling", "format": "openai_batch_v1", "file_name": uploaded.id}
    finally:
        try:
            os.remove(temp_file_path)
        except Exception:
            pass


def _run_direct(batch_id: str, provider: str, model_name: str, requests, groups, api_key: Optional[str]) -> None:
    """Background worker for providers without a batch API: grouped calls with limited concurrency."""
    import time
    from concurrent.futures import ThreadPoolExecutor
    from backend.services.llm_providers import get_chat_client

    client_sb = get_supabase_client()
    sess_id = f"batch_{batch_id}"
    all_ids = [qid for ids in groups.values() for qid in ids]
    try:
        client = get_chat_client(provider, api_key)

        def one(item):
            key, messages = item
            last_err = None
            for attempt in range(3):
                try:
                    return key, client.chat.completions.create(**_chat_create_kwargs(provider, model_name, messages)), None
                except Exception as e:
                    last_err = e
                    if "quota" in str(e).lower() or "insufficient" in str(e).lower():
                        break
                    time.sleep(2 * (attempt + 1))
            print(f"[Verification Direct] {provider}:{model_name} group {key} failed: {str(last_err)[:160]}")
            return key, None, str(last_err)[:200]

        with ThreadPoolExecutor(max_workers=VERIFIER_DIRECT_CONCURRENCY) as ex:
            results = list(ex.map(one, requests))

        verdicts: Dict[str, Dict[str, Any]] = {}
        usage = {"prompt_tokens": 0, "output_tokens": 0, "total_tokens": 0}
        errors = []
        for key, resp, err in results:
            if resp is None:
                errors.append(err)
                continue
            u = getattr(resp, "usage", None)
            if u is not None:
                usage["prompt_tokens"] += int(getattr(u, "prompt_tokens", 0) or 0)
                usage["output_tokens"] += int(getattr(u, "completion_tokens", 0) or 0)
                usage["total_tokens"] += int(getattr(u, "total_tokens", 0) or 0)
            text = (resp.choices[0].message.content or "") if resp.choices else ""
            verdicts.update(parse_group_verdicts(text, groups[key]))

        stats = _apply_verdicts(client_sb, batch_id, all_ids, verdicts)
        if usage["prompt_tokens"] or usage["total_tokens"]:
            _log_batch_usage(model_name, len(all_ids), usage["prompt_tokens"], usage["output_tokens"], usage["total_tokens"])
        _finish_session(client_sb, sess_id, {
            "status": "completed", "passed_count": stats["passed"], "failed_count": stats["failed"],
            "released_count": stats["released"], "token_usage": usage,
            **({"error": f"{len(errors)} group(s) failed: {errors[0]}"} if errors else {}),
        })
        print(f"[Verification Direct] {batch_id} done: {stats['passed']} passed, {stats['failed']} failed, "
              f"{stats['released']} released, {usage['total_tokens']} tokens.")
    except Exception as e:
        print(f"[Verification Direct] {batch_id} crashed: {e}")
        client_sb.table("staged_questions").update({"verification_batch_id": None}).eq("verification_batch_id", batch_id).execute()
        _finish_session(client_sb, sess_id, {"status": "failed", "error": str(e)[:300]})
    finally:
        _DIRECT_JOBS.pop(batch_id, None)


def _finish_session(client_sb, sess_id: str, updates: Dict[str, Any]) -> None:
    res = client_sb.table("staged_sessions").select("*").eq("session_id", sess_id).execute()
    sdata = ((res.data or [{}])[0] or {}).get("session_data") or {}
    sdata.update({**updates, "completed_at": datetime.now().isoformat()})
    client_sb.table("staged_sessions").update({"session_data": sdata}).eq("session_id", sess_id).execute()


def submit_verification_batch(
    model_name: Optional[str] = None,
    api_key: Optional[str] = None,
    question_ids: Optional[List[str]] = None,
    session_id: Optional[str] = None,
    group_size: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Collects unverified, unlocked staged questions (optionally limited to
    ``question_ids`` or one ``session_id``), runs the free local quality gate,
    and sends the survivors to the configured verifier model in grouped requests.
    """
    import threading
    import uuid
    from backend.services.llm_providers import provider_for_model

    model_name = get_task_model("verification", model_name)
    provider = provider_for_model(model_name)
    client_sb = get_supabase_client()

    query = client_sb.table("staged_questions").select("*").is_("verified", "null").is_("verification_batch_id", "null")
    if session_id:
        query = query.eq("session_id", session_id)
    rows = query.execute().data or []
    if question_ids:
        wanted = {str(i) for i in question_ids}
        rows = [r for r in rows if str(r.get("id")) in wanted]
    rows = [r for r in rows if not (r.get("verification_data") or {}).get("needs_human_review")]

    if not rows:
        return {"status": "idle", "message": "No unverified questions pending batch submission.", "submitted_count": 0}

    # --- Local quality gate (0 tokens) ---
    from backend.services.question_quality import prepare_for_verification
    ready: List[Dict[str, Any]] = []
    lint_failed: List[Dict[str, Any]] = []
    repaired_count = 0
    for r in rows:
        q_data = r.get("question_data") or {}
        repaired, changes, issues = prepare_for_verification(q_data)
        if changes:
            repaired_count += 1
        if issues:
            remarks = "[LOCAL_CHECK] " + " ".join(issues)
            vdata = apply_verification_result(r.get("verification_data"), False, remarks, source="local_check")
            _save_verification(client_sb, r, False, vdata, repaired)
            lint_failed.append({"id": str(r["id"]), "issues": issues})
            continue
        if changes:
            client_sb.table("staged_questions").update({"question_data": repaired}).eq("id", r["id"]).execute()
        ready.append({**r, "question_data": repaired})

    print(f"[Verification Batch] {len(rows)} pending: {len(ready)} sent to {provider}:{model_name}, "
          f"{len(lint_failed)} failed local checks, {repaired_count} auto-repaired.")

    local = {"lint_failed_count": len(lint_failed), "lint_failed": lint_failed, "repaired_count": repaired_count}
    if not ready:
        return {"status": "local_only", "submitted_count": 0, **local,
                "message": f"All {len(lint_failed)} pending question(s) failed local checks; no tokens spent."}

    size = group_size or VERIFIER_GROUP_SIZE
    if provider == "gemini":
        job = _submit_gemini(ready, model_name, api_key, size)
    elif provider == "openai" and os.getenv("VERIFIER_OPENAI_BATCH", "1") != "0":
        job = _submit_openai_batch(ready, model_name, api_key, size)
    else:
        requests, groups = build_chat_requests(ready, provider, size)
        job = {"batch_id": f"direct-{uuid.uuid4().hex[:12]}", "model_name": model_name, "groups": groups,
               "request_count": len(requests), "status": "running", "format": "direct_v1", "_requests": requests}

    batch_id = job["batch_id"]
    groups = job["groups"]
    question_ids_sent = [qid for ids in groups.values() for qid in ids]
    requests = job.pop("_requests", None)
    _lock_and_record(client_sb, batch_id, question_ids_sent, {
        **{k: v for k, v in job.items() if k != "batch_id"},
        "provider": provider, "question_count": len(question_ids_sent),
    })
    print(f"[Verification Batch] {batch_id} on {provider}:{job['model_name']}: "
          f"{len(question_ids_sent)} questions in {job['request_count']} grouped requests.")

    if requests is not None:
        t = threading.Thread(target=_run_direct, name=f"verify-{batch_id}", daemon=True,
                             args=(batch_id, provider, model_name, requests, groups, api_key))
        _DIRECT_JOBS[batch_id] = t
        t.start()

    return {"status": "submitted", "batch_id": batch_id, "model_name": job["model_name"], "provider": provider,
            "mode": job["format"], "submitted_count": len(question_ids_sent), "request_count": job["request_count"],
            "question_ids": question_ids_sent, **local}


# ==============================================================================
# 2. POLL AND PROCESS BATCHES
# ==============================================================================

def _read_batch_output(client_genai, job) -> List[Dict[str, Any]]:
    output_file_name = None
    if getattr(job, "dest", None):
        output_file_name = getattr(job.dest, "file_name", None)
    if not output_file_name:
        output_file_name = getattr(job, "output_file", None)
    if not output_file_name:
        return []
    content = client_genai.files.download(file=output_file_name)
    text = content.decode("utf-8") if isinstance(content, bytes) else str(content)
    return _parse_jsonl(text)


def _parse_jsonl(text: str) -> List[Dict[str, Any]]:
    items = []
    for line in (text or "").strip().split("\n"):
        if line.strip():
            try:
                items.append(json.loads(line))
            except Exception as e:
                print(f"[Verification Polling] Error parsing result line: {e}")
    return items


def _response_text(resp: Dict[str, Any]) -> str:
    candidates = (resp or {}).get("candidates") or []
    if not candidates:
        return ""
    parts = (candidates[0].get("content") or {}).get("parts") or []
    # Skip thought-summary parts; the verdict is in the regular text parts.
    return "".join(p.get("text", "") for p in parts if isinstance(p, dict) and not p.get("thought"))


def record_key_verification(vdata: Dict[str, Any], q_data: Dict[str, Any], passed: bool, derived_answer: Any) -> None:
    """Stores (or clears) the evidence the publication gate and the database accept for this
    exact content: the auditor passed it and its own derived answer names the key."""
    from backend.services.blind_check import BLIND_TYPES, question_type, verification_record
    vdata.pop("key_verification", None)
    vdata.pop("key_review", None)
    if passed and question_type(q_data) in BLIND_TYPES:
        vdata["key_verification"] = verification_record(q_data, derived_answer)


def _apply_verdicts(client_sb, batch_id: str, all_ids: List[str], verdicts: Dict[str, Dict[str, Any]]) -> Dict[str, int]:
    """Writes verdicts to rows still locked by ``batch_id``; rows without a verdict are unlocked for retry."""
    stats = {"passed": 0, "failed": 0, "released": 0}
    rows = _fetch_rows_by_ids(client_sb, [str(i) for i in all_ids])
    for qid in all_ids:
        row = rows.get(str(qid))
        if not row or row.get("verification_batch_id") != batch_id:
            continue
        try:
            verdict = verdicts.get(str(qid))
            if verdict is None or (row.get("verification_data") or {}).get("needs_human_review"):
                client_sb.table("staged_questions").update({"verification_batch_id": None}).eq("id", qid).execute()
                stats["released"] += 1
                continue
            passed = verdict["verified"]
            vdata = apply_verification_result(row.get("verification_data"), passed,
                                              format_verdict_remarks(verdict), verdict["derived_answer"])
            q_data = apply_moderator_level(row.get("question_data") or {}, verdict.get("level"), vdata)
            record_key_verification(vdata, q_data, passed, verdict.get("derived_answer"))
            _save_verification(client_sb, row, passed, vdata, q_data)
            stats["passed" if passed else "failed"] += 1
        except Exception as item_err:
            print(f"[Verification Polling] Error applying verdict for {qid} (left locked for retry): {item_err}")
    return stats


LEVEL_RELABEL_GAP = int(os.getenv("VERIFIER_LEVEL_RELABEL_GAP", "2"))


def apply_moderator_level(q_data: Dict[str, Any], level: Optional[int], vdata: Dict[str, Any]) -> Dict[str, Any]:
    """Records the moderator's difficulty rating; relabels the item when it is off by >= LEVEL_RELABEL_GAP."""
    if not level:
        return q_data
    vdata["moderator_level"] = level
    try:
        declared = int(q_data.get("difficulty_level") or 0)
    except (TypeError, ValueError):
        declared = 0
    if declared and abs(declared - level) >= LEVEL_RELABEL_GAP:
        q_data = {**q_data, "difficulty_level": level, "declared_difficulty": declared}
        vdata["difficulty_relabelled"] = f"{declared}->{level}"
    return q_data


def process_batch_output(client_sb, batch_id: str, sdata: Dict[str, Any], items: List[Dict[str, Any]]) -> Dict[str, int]:
    """Applies Gemini batch output lines to staged_questions. Returns pass/fail/release counters + token usage."""
    groups: Dict[str, List[str]] = sdata.get("groups") or {}
    stats = {"passed": 0, "failed": 0, "released": 0, "prompt_tokens": 0, "output_tokens": 0, "total_tokens": 0}

    verdicts: Dict[str, Dict[str, Any]] = {}
    for item in items:
        key = str(item.get("key") or item.get("custom_id") or "")
        resp = item.get("response") or {}
        usage = resp.get("usageMetadata") or resp.get("usage_metadata") or {}
        stats["prompt_tokens"] += int(usage.get("promptTokenCount", 0) or 0)
        stats["output_tokens"] += int(usage.get("candidatesTokenCount", 0) or 0) + int(usage.get("thoughtsTokenCount", 0) or 0)
        stats["total_tokens"] += int(usage.get("totalTokenCount", 0) or 0)
        text = _response_text(resp)
        if key in groups:
            verdicts.update(parse_group_verdicts(text, groups[key]))
        elif key and text:
            # Legacy one-question-per-request batches submitted before the grouped format.
            legacy = parse_group_verdicts("[" + clean_json_response(text) + "]", [key])
            if key in legacy and not legacy[key]["fix"]:
                legacy[key]["fix"] = "Verifier rejected the question."
            verdicts.update(legacy)

    all_ids = sdata.get("question_ids") or [qid for ids in groups.values() for qid in ids]
    stats.update(_apply_verdicts(client_sb, batch_id, [str(i) for i in all_ids], verdicts))
    return stats


def process_openai_batch_output(client_sb, batch_id: str, sdata: Dict[str, Any], items: List[Dict[str, Any]]) -> Dict[str, int]:
    """Same as ``process_batch_output`` for OpenAI Batch API output lines."""
    groups: Dict[str, List[str]] = sdata.get("groups") or {}
    stats = {"passed": 0, "failed": 0, "released": 0, "prompt_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    verdicts: Dict[str, Dict[str, Any]] = {}
    for item in items:
        key = str(item.get("custom_id") or "")
        body = ((item.get("response") or {}).get("body")) or {}
        usage = body.get("usage") or {}
        stats["prompt_tokens"] += int(usage.get("prompt_tokens", 0) or 0)
        stats["output_tokens"] += int(usage.get("completion_tokens", 0) or 0)
        stats["total_tokens"] += int(usage.get("total_tokens", 0) or 0)
        choices = body.get("choices") or []
        text = ((choices[0].get("message") or {}).get("content") or "") if choices else ""
        if key in groups:
            verdicts.update(parse_group_verdicts(text, groups[key]))
    all_ids = sdata.get("question_ids") or [qid for ids in groups.values() for qid in ids]
    stats.update(_apply_verdicts(client_sb, batch_id, [str(i) for i in all_ids], verdicts))
    return stats


def _complete_session(client_sb, sess_id: str, sdata: Dict[str, Any], batch_id: str, stats: Dict[str, int]) -> Dict[str, Any]:
    if stats["total_tokens"] or stats["prompt_tokens"]:
        _log_batch_usage(sdata.get("model_name") or DEFAULT_VERIFIER_MODEL, int(sdata.get("question_count") or 0),
                         stats["prompt_tokens"], stats["output_tokens"], stats["total_tokens"])
    sdata.update({
        "status": "completed", "passed_count": stats["passed"], "failed_count": stats["failed"],
        "released_count": stats["released"],
        "token_usage": {k: stats[k] for k in ("prompt_tokens", "output_tokens", "total_tokens")},
        "completed_at": datetime.now().isoformat(),
    })
    client_sb.table("staged_sessions").update({"session_data": sdata}).eq("session_id", sess_id).execute()
    return {"batch_id": batch_id, "status": "completed", "passed": stats["passed"], "failed": stats["failed"],
            "released": stats["released"], "total_tokens": stats["total_tokens"]}


def _fail_session(client_sb, sess_id: str, sdata: Dict[str, Any], batch_id: str, err: str) -> Dict[str, Any]:
    client_sb.table("staged_questions").update({"verification_batch_id": None}).eq("verification_batch_id", batch_id).execute()
    sdata.update({"status": "failed", "error": err})
    client_sb.table("staged_sessions").update({"session_data": sdata}).eq("session_id", sess_id).execute()
    return {"batch_id": batch_id, "status": "failed", "error": err}


def poll_and_process_batches(api_key: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Polls active verification jobs from staged_sessions (Gemini / OpenAI batches and
    direct-mode workers), applies completed verdicts, releases locks for failed,
    expired or interrupted jobs, and logs the real token usage.
    """
    client_sb = get_supabase_client()
    sessions = client_sb.table("staged_sessions").select("*").execute().data or []
    active = [
        s for s in sessions
        if (s.get("session_data") or {}).get("status") in ("polling", "running") and (s.get("session_data") or {}).get("batch_id")
    ]
    if not active:
        return []

    clients: Dict[str, Any] = {}
    processed_results = []

    for s in active:
        sdata = s.get("session_data") or {}
        batch_id = sdata["batch_id"]
        sess_id = s["session_id"]
        provider = sdata.get("provider") or "gemini"
        try:
            if sdata.get("format") == "direct_v1":
                if batch_id in _DIRECT_JOBS:
                    processed_results.append({"batch_id": batch_id, "status": "in_progress", "state": "RUNNING"})
                else:  # worker died with the process (e.g. server reload): unlock so it can be resubmitted
                    processed_results.append(_fail_session(client_sb, sess_id, sdata, batch_id,
                                                           "Interrupted (server restarted); questions released."))
                continue

            if provider == "openai":
                from backend.services.llm_providers import get_chat_client
                client = clients.get("openai") or clients.setdefault("openai", get_chat_client("openai"))
                job = client.batches.retrieve(batch_id)
                state = str(job.status or "").lower()
                if state in ("completed", "expired", "cancelled") and job.output_file_id:
                    items = _parse_jsonl(client.files.content(job.output_file_id).text)
                    stats = process_openai_batch_output(client_sb, batch_id, sdata, items)
                    processed_results.append(_complete_session(client_sb, sess_id, sdata, batch_id, stats))
                elif state in ("failed", "expired", "cancelled", "completed"):
                    processed_results.append(_fail_session(client_sb, sess_id, sdata, batch_id,
                                                           f"OpenAI batch {state}: {getattr(job, 'errors', '') or ''}"[:300]))
                else:
                    processed_results.append({"batch_id": batch_id, "status": "in_progress", "state": state.upper()})
                continue

            client_genai = clients.get("gemini") or clients.setdefault("gemini", get_gemini_client(api_key))
            job = client_genai.batches.get(name=batch_id)
            state_str = str(job.state).upper()
            if "SUCCEEDED" in state_str:
                stats = process_batch_output(client_sb, batch_id, sdata, _read_batch_output(client_genai, job))
                processed_results.append(_complete_session(client_sb, sess_id, sdata, batch_id, stats))
            elif "FAILED" in state_str or "CANCELLED" in state_str or "EXPIRED" in state_str:
                err_msg = getattr(job, "error", None) or "Batch failed in Gemini API"
                processed_results.append(_fail_session(client_sb, sess_id, sdata, batch_id, str(err_msg)))
            else:
                processed_results.append({"batch_id": batch_id, "status": "in_progress", "state": state_str})
        except Exception as e:
            print(f"[Verification Polling] Error checking batch {batch_id}: {e}")
            processed_results.append({"batch_id": batch_id, "status": "error", "error": str(e)})

    return processed_results


# ==============================================================================
# 3. PROCESS CORRECTIONS
# ==============================================================================

def correct_single_staged_question(
    row: Dict[str, Any],
    fix_prompt: Optional[str] = None,
    model_name: Optional[str] = None,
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
            model_name=get_task_model("autofix", model_name),
            api_key=meta_api_key,
            chapter_id=q_data.get("chapter_id"),
            exam_target=q_data.get("exam_target")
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
    model_name: Optional[str] = None,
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
    model_name: Optional[str] = None,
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
    """True if explanation text names a specific option by letter (A-D), number or position."""
    if explanation is None:
        return False
    from backend.services.paper_editor import _OPTION_LETTER_REF, _explanation_blob
    text = _explanation_blob({"explanation": explanation})
    return bool(LETTER_REFERENCE_PATTERN.search(text) or _OPTION_LETTER_REF.search(text))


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

    from backend.services.paper_editor import options_point_at_options
    if options_point_at_options(opts):
        return opts, correct_answer_text, False, "options_reference_other_options"

    shuffled = list(opts)
    random.shuffle(shuffled)
    return shuffled, correct_answer_text, True, None


def _resolve_promotion_subtopics(
    outer: Dict[str, Any],
    catalog_cache: Dict[str, List[Dict[str, Any]]],
) -> Tuple[Optional[str], List[str]]:
    """
    Guarantees production rows never carry a fake/truncated subtopic id
    (e.g. 'custom_xyz' or a hallucinated UUID). Invalid ids are re-resolved
    against the question's chapter taxonomy, then lexically classified.
    """
    from backend.services.taxonomy_resolver import (
        is_uuid, load_chapter_catalog, resolve_subtopic_id, lexical_classify,
        question_text_for_matching, dedupe_ids,
    )
    raw = outer.get("subtopic_id")
    chapter_id = outer.get("chapter_id")
    ref = _taxonomy_index(catalog_cache)
    topic_id: Optional[str] = None

    # Older generations stored no chapter_id and sometimes put a TOPIC id (or an invented id) in
    # subtopic_id; infer the chapter/topic from that id or from the topic name the row carries.
    if not chapter_id:
        if str(raw) in ref["subtopics"]:
            chapter_id = ref["topic_chapter"].get(ref["subtopics"][str(raw)])
        elif str(raw) in ref["topic_chapter"]:
            topic_id = str(raw)
            chapter_id = ref["topic_chapter"][topic_id]
        else:
            for name in (outer.get("topic_name"), outer.get("subject"), outer.get("topic")):
                hit = ref["topic_by_name"].get(str(name or "").strip().lower())
                if hit:
                    topic_id, chapter_id = hit, ref["topic_chapter"][hit]
                    break
    elif str(raw) in ref["topic_chapter"]:
        topic_id = str(raw)

    catalog: List[Dict[str, Any]] = []
    if chapter_id:
        if chapter_id not in catalog_cache:
            catalog_cache[chapter_id] = load_chapter_catalog(chapter_id)
        catalog = catalog_cache[chapter_id]

    text = question_text_for_matching(outer)
    primary: Optional[str] = None
    if catalog:
        primary = resolve_subtopic_id(raw, catalog)
        in_topic = [c for c in catalog if topic_id and c.get("topic_id") == topic_id]
        if not primary and in_topic:  # the topic is known: best-matching subtopic inside it
            primary = lexical_classify(text, in_topic, min_score=0.0) or in_topic[0]["id"]
        if not primary:
            primary = lexical_classify(text, catalog)
    elif is_uuid(raw):
        primary = str(raw)

    # Final guard: never insert an id the subtopics table does not have (the FK would reject the row).
    if primary and ref["subtopics"] and str(primary) not in ref["subtopics"]:
        primary = None
    secondary = dedupe_ids(
        (resolve_subtopic_id(s, catalog) if catalog else s) for s in outer.get("secondary_subtopic_ids") or []
    )
    secondary = [s for s in secondary if s != primary and (not ref["subtopics"] or str(s) in ref["subtopics"])]
    return primary, secondary


def _taxonomy_index(cache: Dict[str, Any]) -> Dict[str, Any]:
    """subtopic id -> topic id, topic id -> chapter id, topic name -> topic id. One read per promotion run."""
    if "__index__" in cache:
        return cache["__index__"]
    index: Dict[str, Any] = {"subtopics": {}, "topic_chapter": {}, "topic_by_name": {}}
    try:
        sb = get_supabase_client()
        for t in sb.table("topics").select("id,name,chapter_id").execute().data or []:
            index["topic_chapter"][str(t["id"])] = t.get("chapter_id")
            index["topic_by_name"].setdefault(str(t.get("name") or "").strip().lower(), str(t["id"]))
        start = 0
        while True:
            chunk = sb.table("subtopics").select("id,topic_id").range(start, start + 999).execute().data or []
            for s in chunk:
                index["subtopics"][str(s["id"])] = str(s.get("topic_id") or "")
            if len(chunk) < 1000:
                break
            start += 1000
    except Exception as e:
        print(f"[Promotion Engine] taxonomy index unavailable: {e}")
    cache["__index__"] = index
    return index


def _link_question_subtopics(client_sb, question_id: Optional[str], subtopic_ids: List[Optional[str]]) -> None:
    """Populates the question_subtopics join table (primary + secondary). Non-fatal."""
    rows = [{"question_id": question_id, "subtopic_id": sid} for sid in dict.fromkeys(s for s in subtopic_ids if s)]
    if not question_id or not rows:
        return
    try:
        client_sb.table("question_subtopics").upsert(rows).execute()
    except Exception as e:
        print(f"[Promotion Engine] question_subtopics link skipped for {question_id}: {e}")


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
    catalog_cache: Dict[str, List[Dict[str, Any]]] = {}
    mcq_shuffle_stats = {"shuffled": 0, "skipped": 0, "skip_reasons": []}

    from backend.services.question_quality import lint_question
    from backend.services.blind_check import (promotion_block, db_content_sha256, BLIND_TYPES,
                                               has_valid_verification, has_key_review)
    needs_approval = []
    for r in eligible_rows:
        staged_id = str(r["id"])
        try:
            outer = r.get("question_data") or {}
            structural = [i for i in lint_question(outer) if i.startswith(("[STRUCTURE]", "[ANSWER_MISMATCH]", "[AMBIGUOUS_STEM]", "[MARKUP]"))]
            if structural:
                failures.append({"staged_id": staged_id, "error": "Not promoted: " + " ".join(structural)})
                continue
            blocked = promotion_block(outer, r.get("verification_data") or {})
            if blocked:
                failures.append({"staged_id": staged_id, "error": "Not promoted: " + blocked})
                continue
            inner = outer.get("question_data") or {}
            raw_q_text = outer.get("question_text") or r.get("question_text") or ""
            raw_explanation = outer.get("explanation") if outer.get("explanation") is not None else r.get("explanation")
            raw_correct_ans = outer.get("correct_answer") or outer.get("answer_key") or inner.get("correct_answer") or r.get("correct_answer", "")
            raw_q_type = str(outer.get("question_type") or r.get("question_type") or "mcq").strip().lower()
            subtopic_id, secondary_ids = _resolve_promotion_subtopics(outer, catalog_cache)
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
                if outer.get("editor_balanced"):
                    # the editor already balanced key positions across the generated set; a random
                    # re-shuffle here would undo that balance
                    new_options, mcq_correct_text, was_shuffled, skip_reason = (
                        list(inner.get("options", [])), inner.get("correct_answer", ""), False, "editor_balanced")
                else:
                    new_options, mcq_correct_text, was_shuffled, skip_reason = shuffle_mcq_options_if_safe(
                        options=inner.get("options", []),
                        correct_answer_text=inner.get("correct_answer", ""),
                        explanation=raw_explanation,
                    )
                # One answer text, declared as text so an option such as "4" is never read as a label.
                mapped_q_data = {
                    "options": new_options,
                    "correct_answer": mcq_correct_text,
                    "correct_answer_format": "text",
                    "top_level_correct_answer_format": "text",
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
            elif raw_q_type == "mcq_multi":
                mapped_q_data = {
                    "options": inner.get("options", []),
                    "correct_answers": inner.get("correct_answers", []),
                    "correct_answer": inner.get("correct_answer", "")
                }
                raw_correct_ans = mapped_q_data["correct_answer"]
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
            # Provenance travels with the production row because the staged row is deleted after promotion.
            vdata = {**vdata, "source_session_id": r.get("session_id"),
                     "source_question_number": r.get("question_number"),
                     "promoted_at": datetime.utcnow().isoformat()}
            # All NCERT Exemplar rows share batch='exemplar' so they are easy to find; the chapter session stays in
            # verification_data.source_session_id (used to skip already-promoted items on re-import).
            is_exemplar = str(session_id).startswith("exemplar_")
            if is_exemplar:
                vdata["source_kind"] = outer.get("source_kind") or "ncert_exemplar"
            prod_row = {
                "question_text": escaped_q_text,
                "question_type": raw_q_type,
                "correct_answer": escaped_correct_ans,
                "question_data": escaped_q_data,
                "subtopic_id": str(subtopic_id) if subtopic_id else None,
                "batch": "exemplar" if is_exemplar else session_id,
                "media_url": media_url,
                "is_ai_generated": outer.get("source_kind") != "ncert_exemplar",
                "is_simulation_only": is_simulation_only,
                # Explanations no longer go to questions.explanation (see supabase_service.insert_questions): the
                # explanation is the published solution in question_solutions; the draft stays as reference only.
                "explanation": None,
                "verified": True,
                "verification_data": {**vdata, "draft_explanation": escaped_explanation} if escaped_explanation else vdata,
                "sources": sources,
                "required_keywords": req_keywords,
                "difficulty_level": diff_level,
                "section_label": sec_label,
                "section_index": sec_index
            }

            # The blind solve (checked against the staged content by promotion_block) is tied to
            # the exact content published; the database accepts it only for that content.
            # Same for the existing auditor's verdict (key_verification) and the optional blind solve.
            content_sha = db_content_sha256(prod_row)
            kv = vdata.get("key_verification") if raw_q_type in BLIND_TYPES else None
            if isinstance(kv, dict) and has_valid_verification(outer, r.get("verification_data") or {}):
                vdata["key_verification"] = {**kv, "content_sha256": content_sha}
            else:
                vdata.pop("key_verification", None)
            blind = vdata.get("blind_check") if raw_q_type in BLIND_TYPES else None
            if isinstance(blind, dict):
                blind = vdata["blind_check"] = {**blind, "content_sha256": content_sha}
            review = vdata.get("key_review") if raw_q_type in BLIND_TYPES else None

            # Step d: the database's own publication check on the exact row (after LaTeX
            # normalisation), so a row the app cannot grade is never inserted.
            issues = publication_issues(client_sb, prod_row)
            if issues:
                failures.append({"staged_id": staged_id, "error": "Not promoted: " + ", ".join(issues)})
                continue
            ins_res = client_sb.table("questions").insert(prod_row).execute()
            if not ins_res.data:
                raise RuntimeError(f"Insert returned empty response for staged question {staged_id}")

            production_id = ins_res.data[0].get("id")
            _link_question_subtopics(client_sb, production_id, [subtopic_id] + secondary_ids)
            override = None
            if "key_verification" not in vdata:
                if isinstance(review, dict) and has_key_review(outer, r.get("verification_data") or {}):
                    override = (review.get("reviewer"), "reviewer accepted the key: " + (review.get("note") or ""))
                elif isinstance(blind, dict) and not blind.get("agrees"):
                    override = (blind.get("reviewer"), "blind solver disagreed; reviewer kept the key: " + (blind.get("reviewer_note") or ""))
            if override:
                # The database holds the row out of circulation until the reviewer's override
                # is recorded there, by name (server key only).
                try:
                    client_sb.rpc("approve_question_key", {
                        "p_question_id": production_id, "p_expected_revision": ins_res.data[0].get("revision") or 0,
                        "p_reviewer": override[0], "p_reason": override[1],
                    }).execute()
                except Exception as approve_err:
                    needs_approval.append({"staged_id": staged_id, "production_id": production_id,
                                           "error": f"published but held for review: {str(approve_err)[:160]}"})

            # Step e: ONLY on success, remove the row from staging (it now lives in `questions`).
            try:
                client_sb.table("staged_questions").delete().eq("id", staged_id).execute()
            except Exception as del_err:
                # Keep a promoted marker so a failed delete can never cause a double promotion.
                print(f"[Promotion Engine] Promoted {staged_id} but could not delete staged row: {del_err}")
                vdata["promoted_to_production"] = True
                client_sb.table("staged_questions").update({"verification_data": vdata}).eq("id", staged_id).execute()

            promoted_records.append({
                "id": staged_id,
                "production_id": production_id,
                "subtopic_id": subtopic_id,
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
        "needs_approval": needs_approval,
        "mcq_option_shuffle": mcq_shuffle_stats
    }


def publication_issues(client_sb, row: Dict[str, Any]) -> List[str]:
    """Issues SQL public.question_content_issues finds in a production row (empty = publishable).

    The same function guards every write to `questions` (SadhanaPath migration 20261019090000).
    Fails closed: if it cannot be reached, nothing is published."""
    try:
        res = client_sb.rpc("question_content_issues", {
            "p_question_type": row.get("question_type"), "p_question_text": row.get("question_text"),
            "p_correct_answer": row.get("correct_answer"), "p_correct_option_index": row.get("correct_option_index"),
            "p_options": row.get("options"), "p_question_data": row.get("question_data") or {},
        }).execute()
    except Exception as e:
        return [f"publication check unavailable ({str(e)[:120]}); apply migration 20261019090000 first"]
    data = res.data
    return [str(i) for i in data] if isinstance(data, list) else ([] if data is None else [str(data)])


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

