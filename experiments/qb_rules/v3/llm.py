"""One place for model calls in v3: provider routing, JSON parsing, usage and cost logging.

Prices are those recorded in this repository (backend/services/chunk_verification.py, exemplar_v2.py). DeepSeek and
Gemini prices are not recorded there, so their cost is left as None and only tokens are reported.
"""
import json
import re
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402

load_dotenv(ROOT / ".env")

PRICES = {"muse-spark-1.3-contributor": (0.10, 0.20), "gpt-6-luna": (0.10, 0.50)}  # USD per million tokens in/out
PROVIDER = {"muse": "meta", "deepseek": "deepseek", "gemini": "gemini", "gpt": "openai"}
USAGE = []
_lock = threading.Lock()


def provider_of(model):
    for k, v in PROVIDER.items():
        if model.startswith(k):
            return v
    raise ValueError(model)


def parse_json(text):
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    try:
        return json.loads(t)
    except Exception:
        m = re.search(r"\{.*\}", t, re.S)
        if m:
            s = m.group(0)
            try:
                return json.loads(s)
            except Exception:
                # LaTeX backslashes are the usual reason a model's JSON fails to parse
                return json.loads(re.sub(r'(?<!\\)\\(?![\\"/bfnrtu])', r"\\\\", s))
        raise


def call(model, system, user, tag, temperature=None, retries=2):
    from backend.services.llm_providers import get_chat_client, chat_json_kwargs
    prov = provider_of(model)
    kw = dict(chat_json_kwargs(prov))
    if temperature is not None and prov in ("meta", "deepseek", "gemini"):
        kw["temperature"] = temperature
    last = None
    for attempt in range(retries + 1):
        t0 = time.time()
        try:
            r = get_chat_client(prov).chat.completions.create(model=model, messages=[{"role": "system", "content": system}, {"role": "user", "content": user}], **kw)
        except Exception as e:  # transient provider errors: retry, then report
            last = e
            time.sleep(2 + 3 * attempt)
            continue
        u = r.usage
        p = PRICES.get(model)
        with _lock:
            USAGE.append({"tag": tag, "model": model, "seconds": round(time.time() - t0, 1), "in": u.prompt_tokens, "out": u.completion_tokens,
                          "usd": round(u.prompt_tokens * p[0] / 1e6 + u.completion_tokens * p[1] / 1e6, 6) if p else None})
        text = r.choices[0].message.content or ""
        try:
            return parse_json(text), text
        except Exception as e:
            last = e
    return None, f"ERROR: {last}"


def usage_summary(rows=None):
    rows = USAGE if rows is None else rows
    out = {}
    for r in rows:
        k = (r["tag"].split(":")[0], r["model"])
        o = out.setdefault(f"{k[0]}|{k[1]}", {"calls": 0, "in": 0, "out": 0, "usd": 0.0, "usd_known": True, "seconds": 0.0})
        o["calls"] += 1; o["in"] += r["in"]; o["out"] += r["out"]; o["seconds"] += r["seconds"]
        if r["usd"] is None:
            o["usd_known"] = False
        else:
            o["usd"] += r["usd"]
    return out
