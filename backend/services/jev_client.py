"""
TypeSafe Jev (System One) client: typed decisions (choice / score / yes-no) with calibrated confidence.

Jev does not generate text and is not OpenAI-compatible, so it lives outside llm_providers. The key is read from
JEV_API_KEY (this project's name) or TYPESAFE_API_KEY (the SDK's default). The model is pinned (JEV_MODEL, default
jev-1.13.0) so a moving "jev-latest" alias cannot silently change decisions. Priced per input token only.
"""

import os
from types import SimpleNamespace
from typing import Any, Dict

DEFAULT_MODEL = "jev-1.13.0"
_client = None


def jev_api_key() -> str:
    return (os.getenv("JEV_API_KEY") or os.getenv("TYPESAFE_API_KEY") or "").strip().strip("'\"")


def jev_available() -> bool:
    return bool(jev_api_key())


def get_jev_client():
    """Shared TypeSafeClient (thread-safe httpx client underneath). Raises if no key is configured."""
    global _client
    if _client is None:
        from typesafe_sdk import TypeSafeClient
        key = jev_api_key()
        if not key:
            raise ValueError("JEV_API_KEY (or TYPESAFE_API_KEY) is not configured.")
        _client = TypeSafeClient(api_key=key, model=os.getenv("JEV_MODEL", DEFAULT_MODEL).strip(), timeout=60.0)
    return _client


def ask(state: Any, questions: Dict[str, Any], action: str = "Jev") -> Dict[str, Any]:
    """One System One request; logs input tokens (output is free) and returns the answers by question id."""
    r = get_jev_client().system_one(state=state, questions=questions)
    try:
        from backend.services.token_logger import log_token_usage
        usage = SimpleNamespace(prompt_tokens=r.usage.input_tokens, completion_tokens=r.usage.output_tokens,
                                total_tokens=r.usage.input_tokens + r.usage.output_tokens)
        log_token_usage(action=action, model_name=r.model, items_count=len(questions),
                        response_obj=SimpleNamespace(usage=usage))  # token_logger reads OpenAI-style usage
    except Exception:
        pass
    return r.answers

