"""Shared machinery for v3 item models: candidate wrong answers, option selection under anti-cue constraints,
number formatting, and the Problem record every model returns.

The Problem record is the single source of truth. The LLM never sees or writes the answer or the options; it only
writes the stem around `facts`, and verification checks that the stem it wrote still encodes this record.
"""
import itertools
import math
import random
from decimal import Decimal, ROUND_HALF_EVEN
from fractions import Fraction as F


# ------------------------------------------------------------------ numbers
def sig(x, n=3):
    """Round to n significant figures (half-even; models avoid exact ties by construction)."""
    if x == 0:
        return Decimal(0)
    d = Decimal(str(x))
    return d.quantize(Decimal(1).scaleb(d.adjusted() - n + 1), rounding=ROUND_HALF_EVEN)


def num_tex(x, n=3, sci_from=1e4, sci_below=1e-2, force=None):
    """A number as LaTeX with n significant figures; scientific notation outside [sci_below, sci_from).
    force='sci' or 'plain' overrides, so that all options of one item share a notation (a mixed set is a cue)."""
    d = sig(x, n)
    if d == 0:
        return "0"
    a = abs(d)
    if force == "sci" or (force is None and (a >= Decimal(str(sci_from)) or a < Decimal(str(sci_below)))):
        e = d.adjusted()
        m = (d.scaleb(-e)).quantize(Decimal(1).scaleb(-(n - 1)))
        return f"{m}\\times 10^{{{e}}}"
    q = d.quantize(Decimal(1).scaleb(min(0, d.adjusted() - n + 1)))
    return f"{q}"


def notation_for(values, sci_from=1e4, sci_below=1e-2):
    """'sci' if any value needs scientific notation, else 'plain'."""
    return "sci" if any(abs(float(v)) >= sci_from or 0 < abs(float(v)) < sci_below for v in values) else "plain"


def frac_tex(x):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    s = "-" if x < 0 else ""
    return f"{s}\\tfrac{{{abs(x.numerator)}}}{{{x.denominator}}}"


# ------------------------------------------------------------------ candidates and options
def candidate(value, error_id, why, prior):
    """A wrong answer produced by a named error. prior: how common the error is (1 rare .. 3 very common)."""
    return {"value": value, "error_id": error_id, "why": why, "prior": prior}


def convergence_scores(tuples):
    """For tuple-valued options: how many component values each option shares with the other options.
    A key with the strictly highest score can be found by 'pick the component-wise majority' with no physics."""
    out = []
    for i, t in enumerate(tuples):
        s = 0
        for j, u in enumerate(tuples):
            if i != j:
                s += sum(1 for a, b in zip(t, u) if a == b)
        out.append(s)
    return out


def majority_tuple(tuples):
    """Component-wise majority; None where tied."""
    res = []
    for comp in zip(*tuples):
        counts = {}
        for c in comp:
            counts[c] = counts.get(c, 0) + 1
        top = max(counts.values())
        winners = [c for c, n in counts.items() if n == top]
        res.append(winners[0] if len(winners) == 1 else None)
    return tuple(res)


def choose_distractors(key, cands, rng, same, k=3, tuple_valued=False, extra_ok=None, require_any=None, balance_rank=None):
    """Pick k distractors from error-derived candidates.

    Constraints: distinct from the key and from each other under `same`; for tuple answers the key must not be the
    component-wise majority and must not have the unique highest convergence score; `extra_ok(key, chosen)` can add
    model-specific constraints. Among valid sets, prefer high prior and variety of error types. Returns None if no
    valid set exists (the model then resamples the problem instead of shipping a weak item).
    require_any: error ids (prefix match) of the rule's central misconception; at least one must be among the
    distractors, otherwise the item would not test the misconception it exists for.
    balance_rank: a function value -> number. The key's rank among the options (how many distractors are smaller) is
    drawn uniformly from the ranks this candidate pool can support, so that across a pool no positional strategy
    ('pick the largest', 'pick the second largest', 'pick the shortest') beats chance. Without it, 'maximum error'
    items always have the largest sensible value as the key.
    """
    pool = []
    for c in cands:
        if same(c["value"], key):
            continue
        if any(same(c["value"], p["value"]) for p in pool):
            continue
        pool.append(c)
    if len(pool) < k:
        return None
    groups = {}
    for combo in itertools.combinations(pool, k):
        vals = [c["value"] for c in combo]
        if any(same(a, b) for a, b in itertools.combinations(vals, 2)):
            continue
        if tuple_valued:
            allt = [tuple(key)] + [tuple(v) for v in vals]
            maj = majority_tuple(allt)
            if all(m is not None for m in maj) and maj == tuple(key):
                continue
            sc = convergence_scores(allt)
            if sc[0] == max(sc) and sc.count(sc[0]) == 1:
                continue
        if extra_ok and not extra_ok(key, combo):
            continue
        if require_any and not any(c["error_id"].split(":")[0] in require_any for c in combo):
            continue
        rank = 0
        if balance_rank:
            ks = balance_rank(key)
            vs = [balance_rank(c["value"]) for c in combo]
            if any(v == ks for v in vs):
                continue  # ties make the rank ambiguous
            rank = sum(1 for v in vs if v < ks)
        score = sum(c["prior"] for c in combo) + 0.5 * len({c["error_id"].split(":")[0] for c in combo}) + rng.random() * 0.01
        if rank not in groups or score > groups[rank][1]:
            groups[rank] = (combo, score)
    if not groups:
        return None
    rank = rng.choice(sorted(groups))
    return list(groups[rank][0])


def assemble_options(key_text, key_feedback, distractors, render, rng, order="shuffle", sort_key=None):
    """Options list [{text, is_key, error_id, why}] and the key index. Numeric options are sorted ascending (the usual
    exam layout), which spreads the key position; other options are shuffled."""
    opts = [{"text": key_text, "is_key": True, "error_id": None, "why": key_feedback, "_v": None}]
    for d in distractors:
        opts.append({"text": render(d["value"]), "is_key": False, "error_id": d["error_id"], "why": d["why"], "_v": d["value"]})
    if order == "sort" and sort_key:
        opts.sort(key=sort_key)
    else:
        rng.shuffle(opts)
    for o in opts:
        o.pop("_v", None)
    return opts, next(i for i, o in enumerate(opts) if o["is_key"])


def problem(model, variant, rule_ids, level, drivers, signature, facts, ask, ask_alternatives, must_state, must_not_state,
            options, key_index, steps, brief, explanation_summary, common_mistake):
    """The record every item model returns.

    facts: [{slot, tex, meaning}] values rendered by code; the stem must use every slot exactly once.
    ask: what the question asks, in plain words; ask_alternatives: plausible other asks (used by the round-trip check).
    must_state: conventions the stem must make explicit (each {id, say, any_of: [phrases]}).
    must_not_state: knowledge the item tests, which the stem must not reveal (each {id, say, patterns: [regex]}).
    steps: guided solution steps, each {say, answer_tex, value(optional), slips: [{value_tex, why}]}.
    """
    return {"model": model, "variant": variant, "rule_ids": rule_ids, "level_target": level, "difficulty_drivers": drivers,
            "signature": signature, "facts": facts, "ask": ask, "ask_alternatives": ask_alternatives,
            "must_state": must_state, "must_not_state": must_not_state, "options": options, "key_index": key_index,
            "steps": steps, "brief": brief, "explanation_summary": explanation_summary, "common_mistake": common_mistake}


def rng_for(seed):
    return random.Random(seed)


def rel_close(a, b, tol):
    return abs(a - b) <= tol * max(abs(a), abs(b), 1e-300)
