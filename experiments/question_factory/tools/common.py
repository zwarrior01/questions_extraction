"""Shared helpers for the question factory: paths, the project's database and model clients, JSON calls with a
usage ledger. Database access here is READ-ONLY; nothing in the pipeline writes to Supabase until the owner says so."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # experiments/question_factory
PROJ = os.path.expanduser("~/projects/questions_extraction")                  # .env lives in the main checkout
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, REPO)
try:                                          # keys for the API mode and the database; the Codex mode needs neither
    from dotenv import load_dotenv            # noqa: E402
    load_dotenv(os.path.join(PROJ, ".env"))
    load_dotenv(os.path.join(PROJ, "backend", ".env"))
    load_dotenv(os.path.join(REPO, ".env"))
except ImportError:
    pass

MODEL = os.environ.get("QF_MODEL", "gpt-5.6-luna")


BIOLOGY_UNITS = ("diversity in the living world", "structural organisation", "cell: structure", "cell structure",
                 "plant physiology", "human physiology", "reproduction", "genetics and evolution", "biology in human welfare",
                 "biotechnology", "ecology", "botany", "zoology", "biology")


def canonical_subject(s):
    """the database stores some chapters under a unit ("Chemistry 1", "DIVERSITY IN THE LIVING WORLD"): the subject proper"""
    t = (s or "").strip().lower()
    if "chem" in t:
        return "Chemistry"
    if "phys" in t and "physiology" not in t:
        return "Physics"
    if "math" in t:
        return "Mathematics"
    if any(t.startswith(u) or u in t for u in BIOLOGY_UNITS):
        return "Biology"
    return (s or "").strip().title()


REFS_LIB = os.environ.get("QF_REFS", os.path.expanduser("~/projects/qf_refs"))


def refs_library(slug):
    """the owner's private reference folder for a chapter (tools/refs_library.py), or None"""
    import glob as _g
    hit = _g.glob(os.path.join(REFS_LIB, "*", slug))
    return hit[0] if hit else None


def chapter_dir(slug):
    d = os.path.join(HERE, "chapters", slug)
    os.makedirs(d, exist_ok=True)
    return d


def db():
    from backend.services.supabase_service import get_supabase_client
    return get_supabase_client()


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1)


def load(path, default=None):
    return json.load(open(path)) if os.path.exists(path) else default


def parse_json(txt):
    t = (txt or "").strip()
    if not t.startswith("{"):
        a, b = t.find("{"), t.rfind("}")
        t = t[a:b + 1] if a >= 0 and b > a else t
    try:
        v = json.loads(t)
        return v if isinstance(v, dict) else None
    except Exception:
        return None


def ask_json(system, user, *, effort="medium", tag="call", ledger=None, max_tokens=32000):
    """one stateless model call that must answer with one JSON object -> (dict or None, raw text, usage)"""
    from backend.services.llm_providers import get_chat_client
    t0 = time.perf_counter()
    r = get_chat_client("openai").chat.completions.create(
        model=MODEL, reasoning_effort=effort, max_completion_tokens=max_tokens,
        response_format={"type": "json_object"},
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    txt = r.choices[0].message.content or ""
    u = {"tag": tag, "model": MODEL, "effort": effort, "in": r.usage.prompt_tokens, "out": r.usage.completion_tokens,
         "s": round(time.perf_counter() - t0, 1), "finish": r.choices[0].finish_reason, "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    if ledger:
        rows = load(ledger, [])
        rows.append(u)
        dump(ledger, rows)
    return parse_json(txt), txt, u
