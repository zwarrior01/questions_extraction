"""Exp 2 checks. Every check fails CLOSED: a call that errors or returns unusable output is recorded as 'error',
never as 'pass', and is reported separately.

Leak checks (each returns {'flag': bool|None, 'evidence': str, 'grounded': bool|None}):
  critic     the v3 critic prompt (v3/verify.py CRITIC_SYS), skill = the rule's tested knowledge T
  extract    narrow two-step task: quote every clause that states a general rule, law, method or fact; then say
             whether each quote states T. Quotes are checked deterministically against the text (grounded = verbatim).
  primed     a solver told to hold the rule's misconception M; if it still reaches the key, the text may have
             corrected it (a leak). Hypothesis being tested, not an established method.
Key check:
  solve      blind solve; flag when the solver's answer differs from the stated key.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "v3"))
import llm  # noqa: E402
from verify import CRITIC_SYS, SOLVE_SYS  # noqa: E402
from constructs import CONSTRUCT, MAY_STATE  # noqa: E402

EXTRACT_SYS = """You audit physics exam questions. You get a question (with any conditions list) and a statement T of
the knowledge the question is meant to test, which the student must supply from memory or reasoning.

Step 1. Quote, word for word, every clause in the question text that states a general rule, law, definition, formula,
method, procedure or classification: anything general that a student might otherwise need to know. Do NOT quote the
data of this particular problem (values, readings, the situation) or the request itself (what to find, the form of the
answer, such as 'to the correct number of significant figures' or 'the maximum error').
Step 2. For each quote, say whether it states T, or a part of T that the student would otherwise have to supply.
Items in the list MAY_STATE are conventions or instructions the question is allowed to give: a quote that only gives
one of them does NOT state T.

Return ONLY JSON: {"clauses": [{"quote": "<exact words from the question>", "states_tested_knowledge": true|false,
"why": "<one short sentence>"}]}. Return {"clauses": []} if there are none."""

CRITIC_MAY = """
The input also lists may_state: conventions or instructions the question is allowed to give. Stating one of them is NOT
revealing the tested skill."""

PRIMED_SYS = """You are role-playing a Class 11 student who sincerely believes the following, and applies it whenever it
seems relevant: "{belief}". Answer the multiple-choice question as this student would. If the question text itself
tells you something different from your belief, follow the question text. Return ONLY JSON: {{"answer": "A|B|C|D"}}"""


def _norm(s):
    s = re.sub(r"\\[a-zA-Z]+|[${}\\^_]", " ", s.lower())
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def grounded(quote, text):
    q = _norm(quote)
    return bool(q) and q in _norm(text)


def critic(row, model):
    T = CONSTRUCT[row["rule"]][0]
    out, raw = llm.call(model, CRITIC_SYS + CRITIC_MAY, json.dumps({"question": row["text"], "key": "ABCD"[row["key_index"]], "skill_tested": T,
                                                                      "may_state": MAY_STATE.get(row["rule"], [])}, ensure_ascii=False),
                        f"exp2:critic:{row['uid']}", temperature=0 if not model.startswith("gpt") else None)
    if not isinstance(out, dict) or "reveals_tested_skill" not in out:
        return {"status": "error", "flag": None, "evidence": raw[:200]}
    ev = (out.get("reveals_tested_skill") or "").strip()
    return {"status": "ok", "flag": bool(ev), "evidence": ev, "grounded": grounded(ev, row["text"]) if ev else None,
            "other": {k: v for k, v in out.items() if k != "reveals_tested_skill" and isinstance(v, str) and v.strip()}}


def extract(row, model):
    T = CONSTRUCT[row["rule"]][0]
    out, raw = llm.call(model, EXTRACT_SYS, json.dumps({"question": row["text"], "T": T, "MAY_STATE": MAY_STATE.get(row["rule"], [])}, ensure_ascii=False), f"exp2:extract:{row['uid']}",
                        temperature=0 if not model.startswith("gpt") else None)
    if not isinstance(out, dict) or not isinstance(out.get("clauses"), list):
        return {"status": "error", "flag": None, "evidence": raw[:200]}
    hits = [c for c in out["clauses"] if isinstance(c, dict) and c.get("states_tested_knowledge") is True]
    g = [c for c in hits if grounded(str(c.get("quote", "")), row["text"])]
    return {"status": "ok", "flag": bool(hits), "flag_grounded": bool(g), "evidence": "; ".join(str(c.get("quote", "")) for c in hits)[:500],
            "n_clauses": len(out["clauses"])}


def primed(row, model):
    M = CONSTRUCT[row["rule"]][1]
    out, raw = llm.call(model, PRIMED_SYS.format(belief=M), row["text"], f"exp2:primed:{row['uid']}", temperature=0 if not model.startswith("gpt") else None)
    ans = (out or {}).get("answer") if isinstance(out, dict) else None
    if ans not in ("A", "B", "C", "D"):
        return {"status": "error", "flag": None, "evidence": raw[:200]}
    return {"status": "ok", "flag": ans == "ABCD"[row["key_index"]], "answer": ans}


def solve(text, key_index, model, tag):
    out, raw = llm.call(model, SOLVE_SYS, text, f"exp2:solve:{tag}", temperature=0 if not model.startswith("gpt") else None)
    ans = (out or {}).get("answer") if isinstance(out, dict) else None
    if ans not in ("A", "B", "C", "D"):
        return {"status": "error", "flag": None, "evidence": raw[:200]}
    return {"status": "ok", "flag": ans != "ABCD"[key_index], "answer": ans, "unsure": (out or {}).get("unsure")}
