"""
Question-quality evaluation: baseline prompt (commit 2f961f5) vs the current item-writing engine.

    python scripts/eval_generation_quality.py                 # both arms
    AB_ARMS=new AB_OUT=run2.json python scripts/eval_generation_quality.py
    python scripts/eval_generation_quality.py --report run2.json [more.json ...]

Generator defaults to Muse (muse-spark-1.2-contributor via META_API_KEY / META_BASE_URL); the
independent solver and blind judge default to Gemini. Override per role:
    AB_GEN_PROVIDER=meta|gemini|deepseek   AB_GEN_MODEL=...
    AB_SOLVER_PROVIDER=...                 AB_SOLVER_MODEL=...
    AB_JUDGE_PROVIDER=...                  AB_JUDGE_MODEL=...
A preflight call per role runs first, and the run stops on a spend-cap error instead of retrying.
Cost: ~18 generator calls, ~55 solver and ~55 judge calls. Results land in eval_runs/.

Same NCERT chapter text (Class 11 Physics Ch.4 Laws of Motion, real PDF in backend/data),
same generator model, same requests. Then:
  * independent solver (stronger model, key hidden) -> answer-key correctness
  * blind judge (different strong model, condition hidden, order shuffled) -> exam-grade rating
"""
import importlib.util
import json
import os
import random
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCR = os.path.join(ROOT, "eval_runs")  # gitignored output folder
os.makedirs(SCR, exist_ok=True)
sys.path.insert(0, ROOT)
os.chdir(ROOT)

from dotenv import dotenv_values
from openai import OpenAI
import pdfplumber

# Each role picks a provider: meta (Muse, the production generator), gemini or deepseek.
GEN_PROVIDER = os.getenv("AB_GEN_PROVIDER", "meta")
SOLVER_PROVIDER = os.getenv("AB_SOLVER_PROVIDER", "gemini")
JUDGE_PROVIDER = os.getenv("AB_JUDGE_PROVIDER", "gemini")
_DEFAULT_MODEL = {"meta": "muse-spark-1.2-contributor", "gemini": "gemini-3.6-flash", "deepseek": "deepseek-v4-pro"}
GEN_MODEL = os.getenv("AB_GEN_MODEL", _DEFAULT_MODEL[GEN_PROVIDER])
SOLVER_MODEL = os.getenv("AB_SOLVER_MODEL", _DEFAULT_MODEL[SOLVER_PROVIDER])
JUDGE_MODEL = os.getenv("AB_JUDGE_MODEL", "gemini-3.1-pro-preview" if JUDGE_PROVIDER == "gemini" else _DEFAULT_MODEL[JUDGE_PROVIDER])

env = dotenv_values("backend/.env")
_PROVIDERS = {
    "meta": ("META_API_KEY", env.get("META_BASE_URL") or os.getenv("META_BASE_URL") or "https://api.meta.ai/v1"),
    "gemini": ("GEMINI_API_KEY", "https://generativelanguage.googleapis.com/v1beta/openai/"),
    "deepseek": ("DEEPSEEK_API_KEY", "https://api.deepseek.com"),
}


def _client(provider):
    key_name, base = _PROVIDERS[provider]
    key = (env.get(key_name) or os.getenv(key_name) or "").strip("'\" ")
    return OpenAI(api_key=key, base_url=base, timeout=300, max_retries=2)


gen_client, solver_client, judge_client = _client(GEN_PROVIDER), _client(SOLVER_PROVIDER), _client(JUDGE_PROVIDER)
CLIENT_FOR_MODEL = {GEN_MODEL: gen_client, SOLVER_MODEL: solver_client, JUDGE_MODEL: judge_client}
PROVIDER_FOR_MODEL = {GEN_MODEL: GEN_PROVIDER, SOLVER_MODEL: SOLVER_PROVIDER, JUDGE_MODEL: JUDGE_PROVIDER}


def preflight():
    """One tiny call per role; stop before spending anything if a provider is unreachable or capped."""
    ok = True
    for role, model in (("generator", GEN_MODEL), ("solver", SOLVER_MODEL), ("judge", JUDGE_MODEL)):
        try:
            CLIENT_FOR_MODEL[model].chat.completions.create(
                model=model, messages=[{"role": "user", "content": "Reply with: ok"}], max_tokens=5)
            print(f"preflight {role:9s} {PROVIDER_FOR_MODEL[model]}:{model} ok")
        except Exception as e:
            ok = False
            print(f"preflight {role:9s} {PROVIDER_FOR_MODEL[model]}:{model} FAILED: {str(e)[:160]}")
    if not ok:
        sys.exit("Aborting before any test spend. Fix access/quota or choose another provider (AB_*_PROVIDER).")

usage = {"old": {"calls": 0, "in": 0, "out": 0, "upgrade_calls": 0}, "new": {"calls": 0, "in": 0, "out": 0, "upgrade_calls": 0}}
lock = threading.Lock()


class Recorder:
    """OpenAI-client stand-in that records token usage per condition."""
    def __init__(self, cond):
        self.cond = cond
        self.chat = self
        self.completions = self

    def create(self, **kw):
        kw["model"] = GEN_MODEL  # generator is fixed for both arms
        resp = gen_client.chat.completions.create(**kw)
        u = getattr(resp, "usage", None)
        with lock:
            d = usage[self.cond]
            d["calls"] += 1
            d["in"] += getattr(u, "prompt_tokens", 0) or 0
            d["out"] += getattr(u, "completion_tokens", 0) or 0
            if any(m.get("role") == "assistant" for m in kw.get("messages", [])):
                d["upgrade_calls"] += 1
        return resp


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------- arms ----------------
os.system(f"git show 2f961f5:backend/services/llm_generation_service.py > {SCR}/old_gen.py")  # baseline
old = load_module("old_gen", f"{SCR}/old_gen.py")
from backend.services import llm_generation_service as new  # noqa: E402

for mod, cond in ((old, "old"), (new, "new")):
    mod.get_meta_client = (lambda c: (lambda api_key=None: Recorder(c)))(cond)
    mod.log_token_usage = lambda **k: None

# ---------------- source text ----------------
from backend.services.chapter_sources import select_relevant_context  # noqa: E402
with pdfplumber.open("backend/data/1cdcyO85kMy-UUzJzE5LzwaB66XiufFRN.pdf") as pdf:
    CHAPTER = "\n".join((p.extract_text() or "") for p in pdf.pages)

JOBS = [
    ("Newton's second law and momentum", "mcq", 3, 3),
    ("Impulse", "mcq", 3, 3),
    ("Conservation of momentum", "mcq", 4, 3),
    ("Equilibrium of a particle", "mcq", 3, 3),
    ("Friction", "mcq", 4, 3),
    ("Circular motion", "mcq", 4, 3),
    ("Solving problems in mechanics connected bodies", "mcq", 4, 3),
    ("", "mixed", 3, 6),
]


def sources_for(focus):
    text = select_relevant_context(CHAPTER, [focus] if focus else None, budget_chars=12000)
    return [{"type": "textbook", "title": "NCERT Physics XI Ch.4 Laws of Motion", "content": text}]


def run_arm(cond, mod, job):
    focus, qtype, diff, n = job
    kwargs = dict(topic_name="Laws of Motion", subtopic_name=focus, subject="Physics",
                  direct_sources=sources_for(focus), num_questions=n, question_type=qtype,
                  difficulty_level=diff, exam_target="neet" if diff == 3 else "jee_main", model_name=GEN_MODEL)
    for attempt in range(3):
        try:
            qs = mod.generate_questions(**kwargs)
            for q in qs:
                q["_cond"], q["_req_diff"], q["_focus"] = cond, diff, focus or "chapter (mixed)"
            return qs
        except Exception as e:
            print(f"[{cond}] {focus} attempt {attempt + 1} failed: {e}")
            time.sleep(5)
    return []


def as_text(q):
    qd = q.get("question_data") or {}
    lines = [q["question_text"]]
    if q["question_type"] == "mtf":
        lines.append("Column I: " + "; ".join(f"{i.get('id')}. {i.get('text')}" for i in qd.get("left_column") or []))
        lines.append("Column II: " + "; ".join(f"{i.get('id')}. {i.get('text')}" for i in qd.get("right_column") or []))
    for j, o in enumerate(qd.get("options") or []):
        lines.append(f"({chr(65 + j)}) {o}")
    return "\n".join(lines)


def key_letter(q):
    qd = q.get("question_data") or {}
    opts = qd.get("options") or []
    key = str(qd.get("correct_answer") or "").strip()
    norm = lambda s: re.sub(r"\s+", "", str(s)).lower()
    for j, o in enumerate(opts):
        if norm(o) == norm(key):
            return chr(65 + j)
    if len(key) == 1 and key.upper() in "ABCD":
        return key.upper()
    return None


def ask_json(model, prompt, retries=8):
    for a in range(retries):
        try:
            extra = {} if PROVIDER_FOR_MODEL.get(model) == "meta" else {"response_format": {"type": "json_object"}}
            r = CLIENT_FOR_MODEL[model].chat.completions.create(
                model=model, messages=[{"role": "user", "content": prompt}], **extra)
            import json_repair
            return json_repair.repair_json(r.choices[0].message.content or "{}", return_objects=True)
        except Exception as e:
            print(f"[{model}] retry {a + 1}: {str(e)[:80]}")
            if "spending cap" in str(e) or "insufficient" in str(e).lower():
                sys.exit(f"{model}: quota/spend cap reached -- stopping. {str(e)[:120]}")
            time.sleep(20 if "429" in str(e) else 4)
    return {}


def solve(q):
    t = q["question_type"]
    if t in ("mcq", "mtf") and (q.get("question_data") or {}).get("options"):
        r = ask_json(SOLVER_MODEL, "Solve this NEET/JEE physics question from scratch. Think carefully. "
                     'Return JSON {"choice": "A"|"B"|"C"|"D", "ambiguous": true|false} where ambiguous means '
                     "zero or more than one option is defensibly correct.\n\n" + as_text(q))
        q["_solver_choice"] = str(r.get("choice", "")).strip().upper()[:1]
        q["_key"] = key_letter(q)
        q["_key_ok"] = q["_solver_choice"] == q["_key"]
        q["_ambiguous"] = bool(r.get("ambiguous"))
    elif t == "tof":
        r = ask_json(SOLVER_MODEL, 'Is this physics statement true or false? Return JSON {"answer": "True"|"False"}.\n\n' + q["question_text"])
        q["_key"] = str((q.get("question_data") or {}).get("correct_answer", "")).strip().capitalize()
        q["_solver_choice"] = str(r.get("answer", "")).strip().capitalize()
        q["_key_ok"] = q["_solver_choice"] == q["_key"]
    return q


JUDGE_RUBRIC = """You are a senior NEET/JEE physics paper-setter reviewing items for a question bank.
Rate the item below on its own merits.
- level: cognitive demand 1-5. 1 = recall of a textbook statement/definition/unit; 2 = single-step
  application; 3 = typical NEET item; 4 = typical JEE Main item; 5 = JEE Advanced item.
- distractors: 1-5 quality of wrong options (5 = each models a realistic student error; 1 = obviously
  wrong/absurd). Use null if the item has no options.
- exam_worthy: would you accept this item into a real NEET/JEE mock paper as is? true/false
- generic: true if it reads like a generic textbook exercise / trivia rather than an exam item.
- flaws: up to 3 short strings (ambiguity, wrong key, give-away, out of syllabus, clue in stem, ...).
Return JSON {"level": int, "distractors": int|null, "exam_worthy": bool, "generic": bool, "flaws": [str]}.

ITEM (type: %s, stated answer: %s):
%s"""


def judge(q):
    qd = q.get("question_data") or {}
    r = ask_json(JUDGE_MODEL, JUDGE_RUBRIC % (q["question_type"], qd.get("correct_answer", ""), as_text(q)))
    q["_judge"] = r if isinstance(r, dict) else {}
    return q


def main():
    preflight()
    t0 = time.time()
    arms = [a for a in (("old", old), ("new", new)) if a[0] in os.getenv("AB_ARMS", "old,new")]
    tasks = [(c, m, j) for j in JOBS for c, m in arms]
    with ThreadPoolExecutor(6) as ex:
        results = list(ex.map(lambda a: run_arm(*a), tasks))
    qs = [q for r in results for q in r]
    print(f"generated {len(qs)} questions in {time.time() - t0:.0f}s")
    random.seed(7)
    random.shuffle(qs)  # blind: judge/solver see a shuffled mix, no condition label
    with ThreadPoolExecutor(8) as ex:
        qs = list(ex.map(solve, qs))
    with ThreadPoolExecutor(3) as ex:
        qs = list(ex.map(judge, qs))
    json.dump({"usage": usage, "questions": qs, "models": [GEN_MODEL, SOLVER_MODEL, JUDGE_MODEL]},
              open(f"{SCR}/{os.getenv('AB_OUT', 'ab_results.json')}", "w"), indent=1, default=str)
    print("done", time.time() - t0)


def report(files):
    import statistics as st
    from collections import Counter
    pct = lambda a, b: f"{100 * a / b:.0f}%" if b else "-"
    print("arm | n | judged | level | <=L2 | req3 | req4 | worthy | generic | key_ok | tokens in/out")
    for f in files:
        R = json.load(open(os.path.join(SCR, f)))
        for cond in ("old", "new"):
            Q = [q for q in R["questions"] if q["_cond"] == cond]
            if not Q:
                continue
            J = [q["_judge"] for q in Q if (q.get("_judge") or {}).get("level")]
            lv = [j["level"] for j in J]
            by = lambda d: [q["_judge"]["level"] for q in Q if q["_req_diff"] == d and (q.get("_judge") or {}).get("level")]
            sol = [q for q in Q if "_key_ok" in q]
            u = R["usage"][cond]
            m = lambda xs: f"{st.mean(xs):.2f}" if xs else "-"
            print(f"{f}:{cond} | {len(Q)} | {len(J)} | {m(lv)} | {pct(sum(l <= 2 for l in lv), len(lv))} | {m(by(3))} | {m(by(4))} | "
                  f"{pct(sum(bool(j.get('exam_worthy')) for j in J), len(J))} | {pct(sum(bool(j.get('generic')) for j in J), len(J))} | "
                  f"{pct(sum(q['_key_ok'] for q in sol), len(sol))} | {u['in'] / 1000:.1f}k/{u['out'] / 1000:.1f}k")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--report":
        report(sys.argv[2:] or ["ab_results.json"])
    else:
        main()
