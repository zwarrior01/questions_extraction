"""
Central model registry: which model runs each kind of work.

Before this, model names were hard-coded per function and repeated in ~8 UI
dropdowns. Now every task (generation, verification, extraction, ...) has one
entry here with a default and a fallback; the Settings page edits them and the
choice is persisted to ``model_settings.json`` (gitignored), so switching models
before a run is one click and applies everywhere that task is used.

Resolution order for a task's model: explicit per-request value -> saved
setting -> environment override (``<TASK>_MODEL``) -> built-in default.
"""

import json
import os
import threading
from typing import Any, Dict, List, Optional

_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETTINGS_PATH = os.getenv("MODEL_SETTINGS_PATH", os.path.join(_BACKEND_DIR, "model_settings.json"))
_lock = threading.Lock()

# Models offered in the UI per provider. Free-text model ids are still accepted, so a new
# provider release does not need a code change.
CATALOG: Dict[str, List[Dict[str, str]]] = {
    "meta": [
        {"id": "muse-spark-1.2-contributor", "label": "Muse Spark 1.2", "note": "Prompt caching (cheapest on repeat chapters)"},
        {"id": "muse-spark-1.3-contributor", "label": "Muse Spark 1.3", "note": "Newer, no prompt caching"},
    ],
    "gemini": [
        {"id": "gemini-3.6-flash", "label": "Gemini 3.6 Flash", "note": "Strong reasoning, batch verification"},
        {"id": "gemini-3.5-flash-lite", "label": "Gemini 3.5 Flash-Lite", "note": "Fast, cheap vision"},
        {"id": "gemini-2.5-flash", "label": "Gemini 2.5 Flash", "note": ""},
        {"id": "gemini-2.5-flash-lite", "label": "Gemini 2.5 Flash-Lite", "note": ""},
        {"id": "gemini-2.0-flash-lite", "label": "Gemini 2.0 Flash-Lite", "note": "Legacy"},
    ],
    "deepseek": [
        {"id": "deepseek-v4-pro", "label": "DeepSeek V4 Pro", "note": ""},
        {"id": "deepseek-v4-flash", "label": "DeepSeek V4 Flash", "note": "Cheap, strong at maths"},
    ],
    "openai": [
        {"id": "gpt-5-mini", "label": "GPT-5 mini", "note": "Batch API (50% off)"},
        {"id": "gpt-5-nano", "label": "GPT-5 nano", "note": "Cheapest OpenAI, Batch API"},
        {"id": "gpt-5.6-terra", "label": "GPT-5.6 Terra", "note": "Textbook pages (PDF + image), exact text; free offer"},
        {"id": "gpt-6-luna", "label": "GPT-6 Luna", "note": "$0.10/$0.50 per M (half via Batch API when fallback mode = batch); study-notes fallback"},
    ],
}

# task -> provider, default, fallback, what it is used for (shown in Settings).
TASKS: Dict[str, Dict[str, Any]] = {
    "generation": {"label": "Question generation", "group": "Create", "provider": "meta",
                   "default": "muse-spark-1.3-contributor", "fallback": "",
                   "help": "Writes new questions from the chapter textbook (Generate, Blueprint, YouTube)."},
    "planning": {"label": "Blueprint planning", "group": "Create", "provider": "meta",
                 "default": "muse-spark-1.3-contributor", "fallback": "",
                 "help": "Plans the topic x type x difficulty matrix before a large run."},
    "taxonomy": {"label": "Topic & subtopic extraction", "group": "Create", "provider": "meta",
                 "default": "muse-spark-1.3-contributor", "fallback": "",
                 "help": "Builds a chapter's topic/subtopic tree from its textbook."},
    "exemplar_convert": {"label": "Exemplar conversion & explanations", "group": "Create", "provider": "meta",
                         "default": "muse-spark-1.3-contributor", "fallback": "",
                         "help": "Turns exemplar items into app types and writes explanations to the official answer."},
    "autofix": {"label": "Auto-fix", "group": "Review", "provider": "meta",
                "default": "muse-spark-1.3-contributor", "fallback": "",
                "help": "Repairs questions that failed verification."},
    "classification": {"label": "Subtopic linking", "group": "Review", "provider": "meta",
                       "default": "muse-spark-1.3-contributor", "fallback": "",
                       "help": "Links questions to the right subtopic when lexical matching is unsure."},
    "verification": {"label": "Verification (independent solver)", "group": "Review", "provider": "meta",
                     "providers": ["meta", "deepseek", "openai", "gemini"],
                     "default": "muse-spark-1.3-contributor", "fallback": "", "env": "VERIFIER_MODEL",
                     "help": "Solves each question cold and checks the key. Any provider: Gemini/OpenAI use their "
                             "Batch API (50% off), Muse/DeepSeek run grouped calls right away."},
    "blind_verification": {"label": "Blind solve (publication gate)", "group": "Review", "provider": "deepseek",
                           "providers": ["meta", "deepseek", "openai", "gemini"],
                           "default": "deepseek-v4-flash", "fallback": "",
                           "help": "Solves each MCQ / true-false from the stem and shuffled options only, without the key or "
                                   "explanation. Publishing needs its answer to match the key (or a reviewer's decision). "
                                   "Pick a model other than Generation and Verification so the check is independent."},
    "extraction": {"label": "Paper extraction (Wizard)", "group": "Extract", "provider": "gemini",
                   "default": "gemini-3.5-flash-lite", "fallback": "gemini-2.5-flash-lite",
                   "help": "Reads scanned exam pages and answer keys."},
    "exemplar_text": {"label": "Exemplar text structuring", "group": "Extract", "provider": "meta",
                      "default": "muse-spark-1.3-contributor", "fallback": "",
                      "help": "Turns exemplar page text (PDF text layer or local OCR) into questions and printed answers."},
    "exemplar_read": {"label": "Exemplar figure boxes", "group": "Extract", "provider": "gemini",
                      "default": "gemini-3.5-flash-lite", "fallback": "gemini-2.5-flash-lite", "env": "EXEMPLAR_MODEL",
                      "help": "Only finds figure coordinates for cropping (and reads pages that have no text and fail OCR)."},
    "notes": {"label": "Study notes", "group": "Create", "provider": "meta",
              "providers": ["meta", "openai"],
              "default": "muse-spark-1.3-contributor", "fallback": "gpt-6-luna",
              "help": "Writes a topic's study notes from the NCERT section. The fallback runs when Muse fails or is "
                      "unavailable: in real time by default, or through the OpenAI Batch API (half price, slower) "
                      "when the fallback mode is set to batch."},
    "textbook_check": {"label": "Textbook chunk review", "group": "Sources", "provider": "meta",
                       "providers": ["meta", "openai"],
                       "default": "muse-spark-1.3-contributor", "fallback": "gpt-6-luna",
                       "help": "Reviews textbook chunks that the code or Jev flagged (unreadable, or filed under the "
                               "wrong section) and reviews each chapter's outline once. May only repair damage, never "
                               "reword; the fallback runs in real time, or through the OpenAI Batch API when the fallback "
                               "mode is set to batch."},
    "textbook_terra": {"label": "Textbook pages (Terra path)", "group": "Sources", "provider": "openai",
                       "default": "gpt-5.6-terra", "fallback": "",
                       "help": "Copies each textbook page exactly (PDF page + image), marks where topics and subtopics "
                               "start, finds missed subtopic starts and lists the figures (backend/services/terra_textbook.py)."},
    "taxonomy_review": {"label": "New topic/subtopic review", "group": "Sources", "provider": "meta",
                        "providers": ["meta", "openai"], "default": "muse-spark-1.3-contributor", "fallback": "",
                        "help": "Decides whether a topic or subtopic the book needs is really new, a duplicate of an "
                                "existing one, or too small; code checks every decision before anything is created."},
    "video": {"label": "Video topic detection", "group": "Sources", "provider": "meta",
              "default": "muse-spark-1.3-contributor", "fallback": "",
              "help": "Finds topic boundaries in lecture transcripts."},
}


def _read() -> Dict[str, Any]:
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _env_override(task: str) -> str:
    spec = TASKS.get(task, {})
    name = spec.get("env") or f"{task.upper()}_MODEL"
    return (os.getenv(name) or "").strip()


def get_task_model(task: str, explicit: Optional[str] = None) -> str:
    """Model to use for ``task``. A non-empty ``explicit`` value (per-request choice) always wins."""
    if explicit and str(explicit).strip() and str(explicit).strip().lower() not in ("auto", "default"):
        return str(explicit).strip()
    saved = (_read().get("tasks") or {}).get(task) or {}
    return saved.get("model") or _env_override(task) or TASKS.get(task, {}).get("default", "")


def get_task_fallback(task: str) -> str:
    saved = (_read().get("tasks") or {}).get(task) or {}
    if "fallback" in saved:
        return saved.get("fallback") or ""
    return TASKS.get(task, {}).get("fallback", "")


FALLBACK_MODES = ("realtime", "batch")


def get_fallback_mode() -> str:
    """How OpenAI fallback models run: "realtime" (default, answers right away) or "batch" (Batch API, half price,
    but results can take up to the batch window). Saved setting -> OPENAI_FALLBACK_MODE env -> "realtime"."""
    mode = (_read().get("fallback_mode") or os.getenv("OPENAI_FALLBACK_MODE") or "realtime").strip().lower()
    return mode if mode in FALLBACK_MODES else "realtime"


def set_fallback_mode(mode: str) -> Dict[str, Any]:
    mode = str(mode or "").strip().lower()
    if mode not in FALLBACK_MODES:
        raise ValueError(f"fallback_mode must be one of {FALLBACK_MODES}")
    with _lock:
        data = _read()
        data["fallback_mode"] = mode
        tmp = SETTINGS_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
        os.replace(tmp, SETTINGS_PATH)
    return get_settings()


def get_settings() -> Dict[str, Any]:
    """Everything the Settings page needs: catalog, tasks with their effective models."""
    tasks = []
    from backend.services.llm_providers import provider_for_model
    for key, spec in TASKS.items():
        model = get_task_model(key)
        providers = spec.get("providers") or [spec["provider"]]
        tasks.append({
            "task": key, "label": spec["label"], "group": spec["group"],
            "provider": provider_for_model(model) if len(providers) > 1 else spec["provider"], "providers": providers,
            "help": spec["help"], "default": spec["default"],
            "model": model, "fallback": get_task_fallback(key),
        })
    return {"catalog": CATALOG, "tasks": tasks, "fallback_mode": get_fallback_mode()}


def update_settings(changes: Dict[str, Dict[str, str]]) -> Dict[str, Any]:
    """Persist ``{task: {"model": ..., "fallback": ...}}``. Unknown tasks are rejected."""
    unknown = [t for t in changes if t not in TASKS]
    if unknown:
        raise ValueError(f"Unknown task(s): {', '.join(unknown)}")
    with _lock:
        data = _read()
        saved = data.setdefault("tasks", {})
        for task, vals in changes.items():
            entry = saved.setdefault(task, {})
            for field in ("model", "fallback"):
                if field in (vals or {}):
                    val = str(vals[field] or "").strip()
                    if field == "model" and not val:
                        entry.pop("model", None)  # empty model => back to default
                    else:
                        entry[field] = val
        tmp = SETTINGS_PATH + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2)
        os.replace(tmp, SETTINGS_PATH)
    return get_settings()


def reset_settings() -> Dict[str, Any]:
    with _lock:
        try:
            os.remove(SETTINGS_PATH)
        except FileNotFoundError:
            pass
    return get_settings()
