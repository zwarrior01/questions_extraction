"""
One place that knows how to reach each LLM provider.

Every provider here exposes an OpenAI-compatible chat endpoint, so text tasks
(verification, auto-fix, ...) can run on any of them with the same code:

    provider = provider_for_model("deepseek-v4-flash")   # -> "deepseek"
    client = get_chat_client(provider)                  # openai.OpenAI instance

Gemini also stays reachable through its native SDK for the things only it does
here (page images + figure bounding boxes, Batch API, embeddings).
"""

import os
from typing import Any, Dict, Optional

# provider -> (api-key env var, base-url env var, default base url)
PROVIDERS: Dict[str, Dict[str, str]] = {
    "meta": {"key_env": "META_API_KEY", "url_env": "META_BASE_URL", "url": "https://api.meta.ai/v1"},
    "deepseek": {"key_env": "DEEPSEEK_API_KEY", "url_env": "DEEPSEEK_BASE_URL", "url": "https://api.deepseek.com"},
    "openai": {"key_env": "OPENAI_API_KEY", "url_env": "OPENAI_BASE_URL", "url": "https://api.openai.com/v1"},
    "gemini": {"key_env": "GEMINI_API_KEY", "url_env": "GEMINI_OPENAI_BASE_URL",
               "url": "https://generativelanguage.googleapis.com/v1beta/openai/"},
}

# Providers whose chat endpoint rejects ``response_format`` (Muse returns plain text JSON).
NO_JSON_MODE = {"meta"}


def provider_for_model(model: str) -> str:
    """Best-effort provider from a model id. Unknown ids fall back to the registry catalog, then Gemini."""
    m = (model or "").strip().lower()
    if m.startswith("muse") or m.startswith("llama"):
        return "meta"
    if m.startswith("deepseek"):
        return "deepseek"
    if m.startswith(("gpt", "o1", "o3", "o4", "chatgpt")):
        return "openai"
    if m.startswith("gemini") or m.startswith("models/gemini"):
        return "gemini"
    from backend.services.model_registry import CATALOG
    for provider, models in CATALOG.items():
        if any(x["id"].lower() == m for x in models):
            return provider
    return "gemini"


def api_key_for(provider: str, explicit: Optional[str] = None) -> str:
    key = (explicit or os.getenv(PROVIDERS[provider]["key_env"]) or "").strip("'\" ")
    if not key:
        raise ValueError(f"{PROVIDERS[provider]['key_env']} is not configured (needed for {provider} models).")
    return key


def get_chat_client(provider: str, api_key: Optional[str] = None):
    """OpenAI-compatible client for ``provider``."""
    from openai import OpenAI
    spec = PROVIDERS[provider]
    return OpenAI(api_key=api_key_for(provider, api_key), base_url=os.getenv(spec["url_env"]) or spec["url"])


def chat_json_kwargs(provider: str) -> Dict[str, Any]:
    """Extra create() kwargs asking for a JSON object where the provider supports it."""
    return {} if provider in NO_JSON_MODE else {"response_format": {"type": "json_object"}}
