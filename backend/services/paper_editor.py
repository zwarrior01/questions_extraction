"""
Editor stage (zero tokens): the checks a paper moderator does on a whole set, not one item.

- balance_answer_positions: the correct option is spread evenly over A-D across the set
  (the old bank had A 64%, D 0%). Distractors keep their relative order.
- fix_mtf_identity: a match-the-following key of 1-A, 2-B, 3-C, 4-D is a give-away; the
  right column is re-ordered so the key is a real permutation, and every place that names
  a right-column letter (pairs, options, key, explanation arrows) is relabelled.
- find_near_duplicates: character n-gram TF-IDF similarity against the set itself and any
  reference texts (e.g. the production bank).

All functions work on the stored question dict (``question_data`` column of staged_questions)
and return new dicts; callers decide what to persist.
"""

import copy
import json
import random
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

LETTERS = "ABCD"

# Explanation text that names an option by letter, number or position; moving options would make it wrong.
_OPTION_LETTER_REF = re.compile(
    r"\b(option|choice|distractor|answer|alternative)s?\s*\(?\s*([A-D]|[1-4]|i{1,3}|iv)\s*\)?(?![a-z0-9])"
    r"|\b[A-D]\s+(is|was|reflects|represents|correctly|incorrectly)\b"
    r"|\(\s*([A-D]|[1-4])\s*\)\s*(is|was|and|or)\b"
    r"|\b(first|second|third|fourth|last|1st|2nd|3rd|4th)\s+(option|choice|alternative)\b",
    re.IGNORECASE,
)


# An option that points at other options ("Both (a) and (b)", "All of the above") only makes sense in its printed order.
_OPTION_POINTS_AT_OPTIONS = re.compile(
    r"\b(all|none)\s+of\s+(the\s+)?(above|these)\b"
    r"|\(\s*[a-dA-D]\s*\)\s*(and|or|&|,)\s*\(\s*[a-dA-D]\s*\)"
    r"|\b(both|either|neither)\s+\(?[a-dA-D]\)?\s+(and|or|nor)\s+\(?[a-dA-D]\)?(?![a-z])",
    re.IGNORECASE,
)


def options_point_at_options(options: Sequence[Any]) -> bool:
    return any(_OPTION_POINTS_AT_OPTIONS.search(_text(o)) for o in options or [])


def _text(o: Any) -> str:
    return str(o.get("text", "") if isinstance(o, dict) else o)


def _map_strings(obj: Any, fn) -> Any:
    if isinstance(obj, str):
        return fn(obj)
    if isinstance(obj, list):
        return [_map_strings(x, fn) for x in obj]
    if isinstance(obj, dict):
        return {k: _map_strings(v, fn) for k, v in obj.items()}
    return obj


def _explanation_blob(q: Dict[str, Any]) -> str:
    parts: List[str] = []
    _map_strings(q.get("explanation"), lambda s: parts.append(s) or s)
    return "\n".join(parts)


def _mcq_parts(q: Dict[str, Any]) -> Tuple[List[str], str]:
    inner = q.get("question_data") if isinstance(q.get("question_data"), dict) else {}
    opts = [_text(o) for o in (inner.get("options") or [])]
    return opts, str(inner.get("correct_answer") or "")


def set_option_order(q: Dict[str, Any], new_options: List[str]) -> Dict[str, Any]:
    """Writes ``new_options`` into every representation the app reads (inner options, labelled options, letter key)."""
    q = copy.deepcopy(q)
    inner = dict(q.get("question_data") or {})
    key_text = str(inner.get("correct_answer") or "")
    inner["options"] = list(new_options)
    q["question_data"] = inner
    if q.get("question_type") == "mcq" or q.get("options"):
        q["options"] = [{"label": LETTERS[i], "text": t} for i, t in enumerate(new_options)]
    if key_text in new_options:
        letter = LETTERS[new_options.index(key_text)]
        for field in ("correct_answer", "answer_key"):
            cur = str(q.get(field) or "").strip()
            if (len(cur) == 1 and cur.upper() in LETTERS) or (field == "correct_answer" and q.get("question_type") == "mcq"):
                q[field] = letter
    return q


_AR_OPTION = re.compile(r"\b(both\s+)?A\s+(and\s+R\s+)?(is|are)\s+(true|false|correct|incorrect)\b|\bR\s+is\s+(the\s+)?(correct|not)", re.I)


def _is_assertion_reason(q: Dict[str, Any], opts: List[str]) -> bool:
    """Assertion-reason options have a fixed conventional order and must never move."""
    if str(q.get("format") or "") == "assertion_reason":
        return True
    return re.search(r"\bassertion\b", str(q.get("question_text") or ""), re.I) is not None \
        and sum(1 for o in opts if _AR_OPTION.search(o)) >= 3


def _movable(q: Dict[str, Any]) -> bool:
    opts, key = _mcq_parts(q)
    if len(opts) != 4 or key not in opts or len(set(opts)) != 4:
        return False
    if _is_assertion_reason(q, opts) or options_point_at_options(opts):
        return False
    return not _OPTION_LETTER_REF.search(_explanation_blob(q))


def balance_answer_positions(items: Sequence[Dict[str, Any]], seed: Optional[int] = None) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """
    Spreads the key evenly over A-D across the set with the FEWEST moves: only surplus items at
    over-used positions move, into under-used positions. Items that cannot be moved safely keep
    their order but still count toward the balance.
    """
    rng = random.Random(seed)
    out = [copy.deepcopy(q) for q in items]
    counts = {L: 0 for L in LETTERS}
    movable_at: Dict[str, List[int]] = {L: [] for L in LETTERS}
    for i, q in enumerate(out):
        if q.get("question_type") not in ("mcq", "mtf"):
            continue
        opts, key = _mcq_parts(q)
        if key not in opts or opts.index(key) >= 4:
            continue
        L = LETTERS[opts.index(key)]
        counts[L] += 1
        if _movable(q):
            movable_at[L].append(i)

    total = sum(counts.values())
    quota = {L: total // 4 + (1 if idx < total % 4 else 0) for idx, L in enumerate(rng.sample(LETTERS, 4))}
    pool: List[int] = []
    for L in LETTERS:
        surplus = counts[L] - quota[L]
        if surplus > 0:
            pool += rng.sample(movable_at[L], min(surplus, len(movable_at[L])))
    deficits: List[str] = []
    for L in LETTERS:
        deficits += [L] * max(0, quota[L] - counts[L])
    rng.shuffle(deficits)

    moved = 0
    for i, target in zip(pool, deficits):
        opts, key = _mcq_parts(out[i])
        others = [o for o in opts if o != key]
        t = LETTERS.index(target)
        out[i] = set_option_order(out[i], others[:t] + [key] + others[t:])
        moved += 1
    movable = [i for L in LETTERS for i in movable_at[L]]
    final = {L: 0 for L in LETTERS}
    for q in out:
        if q.get("question_type") in ("mcq", "mtf"):
            opts, key = _mcq_parts(q)
            if key in opts and opts.index(key) < 4:
                final[LETTERS[opts.index(key)]] += 1
    return out, {"moved": moved, "movable": len(movable), **{f"key_{L}": n for L, n in final.items()}}


# ---------------------------------------------------------------------------
# Match the following
# ---------------------------------------------------------------------------

_PAIR_RE = re.compile(r"(\d)\s*[-–]\s*([A-D])")
_ARROW_RE = re.compile(r"(\b\d\s*(?:\\to|\\rightarrow|\\longrightarrow|→|->|-|–)\s*\$?\s*)([A-D])\b"
                       r"(?!\s*(?:motion|plane|space|vector|collision|geometry|figure|view)\b)")
# Letter mentions we cannot safely relabel automatically.
_LOOSE_LETTER_RE = re.compile(r"(?:matches|match|with|column[- ]?ii|entry|row)\s*\(?\s*[A-D]\b|\(\s*[A-D]\s*\)", re.IGNORECASE)


def _is_identity(pairs: List[Dict[str, Any]]) -> bool:
    m = {str(p.get("left_id")): str(p.get("right_id")) for p in pairs or []}
    return len(m) == 4 and all(m.get(str(i + 1)) == LETTERS[i] for i in range(4))


def fix_mtf_identity(q: Dict[str, Any], seed: Optional[int] = None) -> Tuple[Dict[str, Any], Optional[str]]:
    """Returns (question, skip_reason). skip_reason is None when fixed or not needed."""
    inner = q.get("question_data") if isinstance(q.get("question_data"), dict) else {}
    pairs = inner.get("correct_pairs") or []
    right = inner.get("right_column") or []
    if q.get("question_type") != "mtf" or not _is_identity(pairs):
        return q, None
    if len(right) != 4:
        return q, "right_column_not_4"

    expl = _explanation_blob(q)
    stripped = _ARROW_RE.sub("", expl)
    if _LOOSE_LETTER_RE.search(stripped):
        return q, "explanation_names_letters"

    rng = random.Random(seed)
    while True:  # derangement: no right entry keeps its letter
        perm = rng.sample(range(4), 4)
        if all(perm[i] != i for i in range(4)):
            break
    # new position j shows old entry perm[j]; old letter -> new letter
    old_to_new = {LETTERS[perm[j]]: LETTERS[j] for j in range(4)}
    by_old = {str(r.get("id")): r for r in right}
    new_right = [{**by_old[LETTERS[perm[j]]], "id": LETTERS[j]} for j in range(4)]

    def relabel_pairs_str(s: str) -> str:
        return _PAIR_RE.sub(lambda m: f"{m.group(1)}-{old_to_new[m.group(2)]}", s)

    q = copy.deepcopy(q)
    inner = dict(q["question_data"])
    inner["right_column"] = new_right
    inner["correct_pairs"] = [{**p, "right_id": old_to_new[str(p.get("right_id"))]} for p in pairs]
    inner["options"] = [relabel_pairs_str(_text(o)) for o in inner.get("options") or []]
    inner["correct_answer"] = relabel_pairs_str(str(inner.get("correct_answer") or ""))
    q["question_data"] = inner
    if isinstance(q.get("correct_answer"), str) and _PAIR_RE.search(q["correct_answer"]):
        q["correct_answer"] = inner["correct_answer"]
    q["explanation"] = _map_strings(q.get("explanation"),
                                    lambda s: _ARROW_RE.sub(lambda m: m.group(1) + old_to_new[m.group(2)], s))
    return q, None


# ---------------------------------------------------------------------------
# Near-duplicates
# ---------------------------------------------------------------------------

def _norm_stem(q: Any) -> str:
    """Stem plus columns/options: MTF and statement items often share a generic stem."""
    if isinstance(q, str):
        s = q
    else:
        q = q or {}
        inner = q.get("question_data") if isinstance(q.get("question_data"), dict) else {}
        extra = [_text(x) for key in ("left_column", "right_column") for x in (inner.get(key) or [])]
        if q.get("question_type") == "mcq":
            extra += [_text(o) for o in inner.get("options") or []]
        s = " ".join([str(q.get("question_text") or "")] + extra)
    s = re.sub(r"\$|\\[a-zA-Z]+|[{}]", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def find_near_duplicates(
    items: Sequence[Dict[str, Any]],
    reference_texts: Sequence[Any] = (),  # strings or question dicts
    threshold: float = 0.85,
) -> List[Tuple[int, str, float]]:
    """
    Returns [(item_index, "item:<j>" | "ref:<k>", similarity)] for items that nearly copy an
    earlier item in the set or any reference text. The later item of a pair is the one reported.
    """
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    stems = [_norm_stem(q) for q in items]
    refs = [_norm_stem(t) for t in reference_texts]
    corpus = stems + refs
    if len([s for s in corpus if s]) < 2:
        return []
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=1).fit(corpus)
    A = vec.transform(stems)
    hits: List[Tuple[int, str, float]] = []
    seen = set()
    if len(stems) > 1:
        sims = cosine_similarity(A)
        for i in range(len(stems)):
            for j in range(i):
                if sims[i, j] >= threshold and stems[i] and i not in seen:
                    hits.append((i, f"item:{j}", float(sims[i, j])))
                    seen.add(i)
    if refs:
        R = vec.transform(refs)
        sims = cosine_similarity(A, R)
        for i in range(len(stems)):
            if i in seen or not stems[i]:
                continue
            k = int(sims[i].argmax())
            if sims[i, k] >= threshold:
                hits.append((i, f"ref:{k}", float(sims[i, k])))
                seen.add(i)
    return hits
