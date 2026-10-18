"""
Publication gate for answer keys.

The gate trusts, in this order, evidence the pipeline itself wrote for the CURRENT content:

  1. ``verification_data.key_verification``: the existing answer-key auditor
     (verification_batch_service) passed the question AND the answer it derived on its own
     names the same option as the key. Stored by ``verification_record`` when the verdict is
     applied, with the content fingerprint it was solved for. No extra model is called.
  2. ``verification_data.key_review``: a named reviewer accepted the key (reason required).
  3. ``verification_data.blind_check``: the optional independent blind solve below, kept for
     anyone who still runs it. It is no longer required.

Missing, failed, stale (content edited after the verdict) or key-contradicting evidence blocks
publication. The rest of this docstring describes the optional blind solve.

Independent blind solve:

The audit verifier (verification_batch_service) is shown the claimed key and the
explanation, so a wrong key can anchor it. Before an auto-graded question (MCQ or
true/false) is published, a second model solves it from the stem and options
alone, with the options in a shuffled order and no labels from the source, and
its answer is compared with the key here, locally. The result is stored in
``verification_data.blind_check``:

    {"key": <key text when solved>, "answer": <option text the solver chose, or None>,
     "agrees": bool, "why": <solver note when it did not pick exactly one option>,
     "solver": <model>, "at": <iso time>}

``promotion_block`` refuses to publish unless the solver agreed with the CURRENT
key, or a named reviewer explicitly overrode the disagreement. Any edit to the
stem, options or key drops the result, so it is solved again.

The database (SadhanaPath migration 20261020090000) enforces the same rule on the
published row: a blind check counts only with the ``content_sha256`` of the content
it confirmed (``db_content_sha256``), and a reviewer override counts only when it is
recorded through the ``approve_question_key`` RPC.
"""

import hashlib
import json
import random
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

BLIND_TYPES = {"mcq", "tof"}
LETTERS = "ABCDEFGH"

SYSTEM_PROMPT = """You solve NEET / JEE questions. You are not shown any answer key.
Solve each question yourself from first principles before choosing.
For a multiple-choice question answer with the letter of the one correct option.
For a true/false statement answer "True" or "False".
Answer "none" if no option is correct, more than one is, or the question cannot be answered from what is given
(for example it depends on a figure you cannot see); then say why in at most 12 words.
Return JSON only: {"results": [{"id": "Q1", "answer": "B", "why": ""}, ...]}"""


def _norm(text: Any) -> str:
    return " ".join(str(text or "").split())


def _inner(q: Dict[str, Any]) -> Dict[str, Any]:
    inner = q.get("question_data")
    return inner if isinstance(inner, dict) else {}


def question_type(q: Dict[str, Any]) -> str:
    return str(q.get("question_type") or "mcq").strip().lower()


def key_text(q: Dict[str, Any]) -> str:
    """The key promotion will publish: the option text (MCQ) or True/False."""
    inner = _inner(q)
    if question_type(q) == "tof":
        return {"true": "True", "false": "False"}.get(_norm(inner.get("correct_answer") or q.get("correct_answer")).lower(), "")
    return _norm(inner.get("correct_answer"))


def _options(q: Dict[str, Any]) -> List[str]:
    return [str(o) for o in _inner(q).get("options") or []]


def _order(staged_id: str, n: int) -> List[int]:
    """A fixed shuffle per question (reproducible), independent of the stored order."""
    seed = int(hashlib.sha256(f"blind:{staged_id}".encode()).hexdigest()[:12], 16)
    order = list(range(n))
    random.Random(seed).shuffle(order)
    return order


def render(q: Dict[str, Any], label: str, staged_id: str) -> Tuple[str, List[int]]:
    """Stem, figure description and shuffled options only: no key, explanation, source or difficulty."""
    lines = [f"### {label} [{question_type(q)}]", f"Question: {_norm(q.get('question_text'))}"]
    if q.get("has_figure") or q.get("figure_url") or q.get("media_url"):
        lines.append(f"Figure: {_norm(q.get('figure_description')) or 'not available'}")
    order: List[int] = []
    if question_type(q) == "mcq":
        options = _options(q)
        order = _order(staged_id, len(options))
        for pos, i in enumerate(order[:len(LETTERS)]):
            lines.append(f"{LETTERS[pos]}) {_norm(options[i])}")
    return "\n".join(lines), order


def build_requests(rows: List[Dict[str, Any]], group_size: int = 8):
    """[(group_key, messages)], {group_key: [(staged_id, order)]} for rows needing a blind solve."""
    requests, groups = [], {}
    for g, start in enumerate(range(0, len(rows), group_size)):
        chunk = rows[start:start + group_size]
        rendered, meta = [], []
        for i, r in enumerate(chunk):
            text, order = render(r.get("question_data") or {}, f"Q{i + 1}", str(r["id"]))
            rendered.append(text)
            meta.append((str(r["id"]), order))
        key = f"b{g}"
        groups[key] = meta
        requests.append((key, [{"role": "system", "content": SYSTEM_PROMPT},
                               {"role": "user", "content": f"Solve these {len(chunk)} questions. Use ids Q1..Q{len(chunk)}.\n\n"
                                                           + "\n\n".join(rendered)}]))
    return requests, groups


def parse_answers(raw_text: str) -> Dict[int, Dict[str, str]]:
    """{position (0-based): {"answer", "why"}} from a solver reply; unreadable items are omitted."""
    import json_repair
    text = (raw_text or "").strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        parsed: Any = json.loads(text)
    except Exception:
        try:
            parsed = json_repair.repair_json(text, return_objects=True)
        except Exception:
            parsed = None
    if isinstance(parsed, dict):
        parsed = parsed.get("results") or [parsed]
    out: Dict[int, Dict[str, str]] = {}
    for pos, item in enumerate(parsed if isinstance(parsed, list) else []):
        if not isinstance(item, dict):
            continue
        m = re.search(r"(\d+)", str(item.get("id") or ""))
        idx = int(m.group(1)) - 1 if m else pos
        out.setdefault(idx, {"answer": _norm(item.get("answer")), "why": _norm(item.get("why"))[:120]})
    return out


def judge(q: Dict[str, Any], order: List[int], answer: str, why: str = "", solver: str = "") -> Dict[str, Any]:
    """Compares the solver's answer with the key. Abstentions and unreadable answers never agree."""
    chosen: Optional[str] = None
    if question_type(q) == "tof":
        chosen = {"true": "True", "false": "False"}.get(answer.strip().lower())
    else:
        m = re.fullmatch(r"\(?\s*([A-Ha-h])\s*\)?\.?", answer.strip())
        options = _options(q)
        if m and LETTERS.index(m.group(1).upper()) < len(order):
            chosen = options[order[LETTERS.index(m.group(1).upper())]]
    key = key_text(q)
    return {"key": key, "answer": chosen, "agrees": bool(chosen) and bool(key) and _norm(chosen) == key,
            "why": why if not chosen else "", "solver": solver, "at": datetime.utcnow().isoformat(),
            "fingerprint": content_fingerprint(q)}


_LETTER_ANSWER = re.compile(r"^\(?([A-Ha-h])(?:\)|[.:]|$)")


def derived_matches_key(q: Dict[str, Any], derived: Any) -> bool:
    """True when the answer the auditor derived names the option (or True/False) that is the key.

    The auditor sees the options in their stored order, labelled A, B, ...; its ``ans`` is that
    letter (optionally followed by text) or the option text. Anything unreadable is a mismatch.
    """
    key, derived = key_text(q), _norm(derived)
    if not key or not derived:
        return False
    if question_type(q) == "tof":
        return derived.lower().strip(". ") == key.lower()
    options = [_norm(o) for o in _options(q)]
    if derived in options:                       # option text beats letter parsing ("A force ...")
        return derived == key
    m = _LETTER_ANSWER.match(derived)
    if m and LETTERS.index(m.group(1).upper()) < len(options):
        return options[LETTERS.index(m.group(1).upper())] == key
    return False


def verification_record(q: Dict[str, Any], derived: Any, source: str = "verification_pipeline") -> Dict[str, Any]:
    """Evidence stored when the existing auditor passes a question: bound to the exact content."""
    return {"passed": True, "derived_answer": _norm(derived), "derived_matches_key": derived_matches_key(q, derived),
            "key": key_text(q), "source": source, "at": datetime.utcnow().isoformat(),
            "fingerprint": content_fingerprint(q)}


def has_valid_verification(q: Dict[str, Any], vdata: Dict[str, Any]) -> bool:
    kv = (vdata or {}).get("key_verification")
    return (isinstance(kv, dict) and kv.get("passed") is True and bool(key_text(q))
            and kv.get("fingerprint") == content_fingerprint(q)
            and derived_matches_key(q, kv.get("derived_answer")))


def has_key_review(q: Dict[str, Any], vdata: Dict[str, Any]) -> bool:
    kr = (vdata or {}).get("key_review")
    return (isinstance(kr, dict) and bool(kr.get("reviewer")) and bool(kr.get("approved_at"))
            and bool(key_text(q)) and kr.get("fingerprint") == content_fingerprint(q))


def promotion_block(q: Dict[str, Any], vdata: Dict[str, Any]) -> Optional[str]:
    """Why this question may not be published yet, or None. Only MCQ and true/false are gated."""
    if question_type(q) not in BLIND_TYPES:
        return None
    vdata = vdata or {}
    if not key_text(q):
        return "no answer key"
    if has_valid_verification(q, vdata) or has_key_review(q, vdata):
        return None
    kv, check = vdata.get("key_verification"), vdata.get("blind_check")
    if not isinstance(check, dict):
        if isinstance(kv, dict) and kv.get("fingerprint") != content_fingerprint(q):
            return "the question or its key changed after verification (verify again)"
        if isinstance(kv, dict):
            return (f"verification derived {kv.get('derived_answer')!r}, the key is {key_text(q)!r}: a reviewer must decide")
        return "not verified for this answer key (run verification, or a reviewer must decide)"
    if check.get("fingerprint") != content_fingerprint(q):
        return "the question or its key changed after the blind solve (run Blind check again)"
    if check.get("agrees") or (check.get("reviewer_approved_at") and check.get("reviewer")):
        return None
    if check.get("answer"):
        return f"blind solver chose {check['answer']!r}, the key is {check.get('key')!r}: a reviewer must decide"
    return f"blind solver could not pick one option ({check.get('why') or 'no reason given'}): a reviewer must decide"


def content_fingerprint(q: Dict[str, Any]) -> str:
    """What a blind solve depends on; when it changes the stored result no longer applies."""
    return json.dumps([_norm(q.get("question_text")), [_norm(o) for o in _options(q)], key_text(q),
                       _norm(q.get("figure_description"))], ensure_ascii=False)


def fingerprint_text(text: Any) -> str:
    """As SQL public.fingerprint_text: ASCII whitespace runs become one space, trimmed."""
    return re.sub(r"[ \t\n\r\f\v]+", " ", "" if text is None else str(text)).strip(" ")


def db_content_sha256(row: Dict[str, Any]) -> str:
    """As SQL public.question_content_sha256 for a production row: stem, the SET of options
    (order-free) and the key. A blind check stored with this hash confirms exactly this content."""
    qtype = str(row.get("question_type") or "").strip().lower()
    data = row.get("question_data") if isinstance(row.get("question_data"), dict) else {}
    options = data.get("options") if isinstance(data.get("options"), list) else []
    opts = sorted(fingerprint_text(o if isinstance(o, str) else json.dumps(o)) for o in options)
    key = data.get("correct_answer") if data.get("correct_answer") is not None else row.get("correct_answer")
    key = fingerprint_text(key)
    if qtype in ("tof", "true_false", "truefalse"):
        key = key.lower()
    payload = fingerprint_text(row.get("question_text")) + "\x1f" + "\x1e".join(opts) + "\x1f" + key
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def run_blind_check(question_ids: List[str], model: Optional[str] = None, group_size: int = 8,
                    client=None, client_sb=None) -> Dict[str, Any]:
    """Solves the selected staged questions blind and stores the result on each. Synchronous.

    The solver defaults to the 'blind_verification' model, which should differ from the
    'generation' and 'verification' models so the check is independent of both.
    """
    from backend.services.model_registry import get_task_model
    from backend.services.llm_providers import get_chat_client, provider_for_model, chat_json_kwargs
    from backend.services.supabase_service import get_supabase_client

    client_sb = client_sb or get_supabase_client()
    model = get_task_model("blind_verification", model)
    provider = provider_for_model(model)
    rows = client_sb.table("staged_questions").select("*").in_("id", question_ids).execute().data or []
    rows = [r for r in rows if question_type(r.get("question_data") or {}) in BLIND_TYPES]
    requests, groups = build_requests(rows, group_size)
    client = client or get_chat_client(provider)
    by_id = {str(r["id"]): r for r in rows}
    stats = {"solved": 0, "agree": 0, "disagree": 0, "abstained": 0, "failed_groups": 0, "skipped_types": len(question_ids) - len(rows)}
    for key, messages in requests:
        kwargs = {"model": model, "messages": messages, **chat_json_kwargs(provider)}
        if provider != "openai":
            kwargs["temperature"] = 0
        try:
            resp = client.chat.completions.create(**kwargs)
            answers = parse_answers((resp.choices[0].message.content or "") if resp.choices else "")
        except Exception as e:
            print(f"[Blind check] {model} group {key} failed: {str(e)[:160]}")
            stats["failed_groups"] += 1
            continue
        for pos, (staged_id, order) in enumerate(groups[key]):
            row = by_id[staged_id]
            q = row.get("question_data") or {}
            got = answers.get(pos, {"answer": "", "why": "no answer returned"})
            result = judge(q, order, got["answer"], got["why"], model)
            vdata = dict(row.get("verification_data") or {})
            vdata["blind_check"] = result
            update: Dict[str, Any] = {"verification_data": vdata}
            stats["solved"] += 1
            if result["agrees"]:
                stats["agree"] += 1
            else:
                stats["abstained" if not result["answer"] else "disagree"] += 1
                vdata["needs_human_review"] = True
                vdata["remarks"] = "[BLIND_CHECK] " + (promotion_block(q, vdata) or "")
                update["verified"] = False
            client_sb.table("staged_questions").update(update).eq("id", staged_id).execute()
    return {"model": model, **stats}
