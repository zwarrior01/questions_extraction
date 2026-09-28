"""
Shared plumbing for the Jev experiment on the video auto-ingest pipeline.

Nothing here writes to Supabase, to backend/cache, to the token log or to the local SQLite: production
functions from backend.services.video_auto_ingest are reused read-only, and the three that have side
effects or hide usage (LLM wrapper, embeddings, transcript fetch) are replaced by tracked copies.
Every paid call is recorded in out/ledger.json; a call that would push the total past BUDGET_USD aborts.
"""

import json
import os
import sys
import time
from typing import Any, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, "backend", ".env"))

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

VIDEO_ID = os.getenv("JEV_TEST_VIDEO", "HYQdPGN3ZXQ")
MUSE_MODEL = "muse-spark-1.3-contributor"   # production default for the "video" task
REASONING_EFFORT = "low"                    # production default (VIDEO_REASONING_EFFORT)
JEV_MODEL = "jev-1.13.0"                    # pinned version, not the moving jev-latest alias
PRICES = {"muse": (0.10, 0.20), "jev": (0.042, 0.0), "embed": (0.02, 0.0)}  # $ per 1M tokens (in, out)
BUDGET_USD = 0.09                           # hard stop below the user's $0.10


# ---------------------------------------------------------------------------
# spend ledger
# ---------------------------------------------------------------------------

LEDGER_PATH = os.path.join(OUT, "ledger.json")


def _ledger() -> List[Dict[str, Any]]:
    try:
        return json.load(open(LEDGER_PATH, encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def spent() -> float:
    return sum(e["usd"] for e in _ledger())


def record(kind: str, stage: str, tin: int, tout: int, seconds: float, run: str = "", **extra) -> float:
    usd = tin / 1e6 * PRICES[kind][0] + tout / 1e6 * PRICES[kind][1]
    rows = _ledger()
    rows.append({"t": time.strftime("%Y-%m-%d %H:%M:%S"), "kind": kind, "stage": stage, "run": run,
                 "in": tin, "out": tout, "usd": usd, "seconds": round(seconds, 2), **extra})
    json.dump(rows, open(LEDGER_PATH, "w", encoding="utf-8"), indent=0)
    return usd


def check_budget(expected_usd: float = 0.0) -> None:
    if spent() + expected_usd > BUDGET_USD:
        raise SystemExit(f"BUDGET STOP: spent ${spent():.4f}, next step needs ~${expected_usd:.4f}, cap ${BUDGET_USD}.")


# ---------------------------------------------------------------------------
# tracked model wrappers
# ---------------------------------------------------------------------------

class MuseLLM:
    """Same call as video_auto_ingest._LLM.ask (model, temperature 0, reasoning effort, 3 attempts), minus the
    production token log; usage goes to the ledger and every raw answer is kept for inspection."""

    def __init__(self, run: str):
        from backend.services.llm_providers import get_chat_client
        self.client = get_chat_client("meta")
        self.model = MUSE_MODEL
        self.run = run
        self.tokens: Dict[str, int] = {}
        self.calls: List[Dict[str, Any]] = []

    def ask(self, stage: str, system: str, user: str, retries: int = 3) -> str:
        check_budget(0.003)
        last = None
        for attempt in range(retries):
            try:
                t0 = time.perf_counter()
                r = self.client.chat.completions.create(
                    model=self.model, temperature=0, reasoning_effort=REASONING_EFFORT,
                    messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
                dt = time.perf_counter() - t0
                u = r.usage
                record("muse", stage, u.prompt_tokens, u.completion_tokens, dt, self.run)
                self.tokens[stage] = self.tokens.get(stage, 0) + int(u.total_tokens or 0)
                out = r.choices[0].message.content or ""
                self.calls.append({"stage": stage, "in": u.prompt_tokens, "out": u.completion_tokens,
                                   "seconds": round(dt, 2), "user": user, "answer": out})
                return out
            except Exception as e:  # same retry policy as production
                last = e
                if "quota" in str(e).lower() or "insufficient" in str(e).lower():
                    break
                time.sleep(2 * (attempt + 1))
        raise RuntimeError(f"{stage} failed: {last}")


class JevClient:
    def __init__(self, run: str):
        from typesafe_sdk import TypeSafeClient
        self.client = TypeSafeClient(api_key=os.environ["JEV_API_KEY"].strip(), model=JEV_MODEL, timeout=120.0)
        self.run = run
        self.calls: List[Dict[str, Any]] = []

    def ask(self, stage: str, state: Any, questions: Dict[str, Any]) -> Dict[str, Any]:
        check_budget(0.002)
        t0 = time.perf_counter()
        r = self.client.system_one(state=state, questions=questions)
        dt = time.perf_counter() - t0
        record("jev", stage, r.usage.input_tokens, r.usage.output_tokens, dt, self.run, questions=len(questions))
        self.calls.append({"stage": stage, "questions": len(questions), "in": r.usage.input_tokens,
                           "seconds": round(dt, 3), "model": r.model})
        return r.answers


def tracked_embed(texts: List[str], api_key: Optional[str] = None, batch_size: int = 50) -> List[List[float]]:
    """Drop-in for embedding_service.embed_texts (same model, same cleaning) that records usage."""
    from backend.services.embedding_service import get_openai_client, OPENAI_EMBEDDING_MODEL
    if not texts:
        return []
    check_budget(0.001)
    client = get_openai_client()
    out: List[List[float]] = []
    for i in range(0, len(texts), batch_size):
        chunk = [t.replace("\r\n", " ").replace("\n", " ").strip() or " " for t in texts[i:i + batch_size]]
        t0 = time.perf_counter()
        res = client.embeddings.create(model=OPENAI_EMBEDDING_MODEL, input=chunk)
        record("embed", "embed", res.usage.prompt_tokens, 0, time.perf_counter() - t0, CURRENT_RUN[0])
        out += [d.embedding for d in res.data]
    return out


CURRENT_RUN = [""]


def patch_embeddings() -> None:
    """Runtime-only patch (no file changes): production code calls embed_texts via a local import."""
    import backend.services.embedding_service as es
    es.embed_texts = tracked_embed


def save(name: str, obj: Any) -> str:
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    return path


def load(name: str) -> Any:
    return json.load(open(os.path.join(OUT, name), encoding="utf-8"))
