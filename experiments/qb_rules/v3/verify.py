"""v3 verification. Three layers, each labelled with what it can and cannot establish.

1. Generic deterministic checks on ANY multiple-choice item (stem, options, key): option shape and length cues,
   component-wise majority (convergence) cue, the key printed in the stem. These run on v1/v2 items too.
2. Record checks for v3 items: every slot used once, nothing numeric or mathematical added by the writer, required
   conventions present, the tested knowledge absent (leak patterns written per item model).
3. Cross-vendor model checks: the 'ask' round trip (a different model reads only the stem and picks which of several
   questions it asks: catches a stem that asks the wrong thing), two blind solves, and an advisory critic.

The answer of a v3 item is computed by code, so a blind-solve disagreement means the TEXT misleads, not that the key is
wrong; it sends the item to review.
"""
import json
import random
import re
from collections import Counter

import llm

EXTRACTOR = "deepseek-v4-flash"
SOLVERS = ("deepseek-v4-flash", "gemini-3.6-flash")
CRITIC = "gemini-3.6-flash"


# ------------------------------------------------------------------ layer 1: generic checks on any MCQ
NUM = re.compile(r"-?\d+(?:\.\d+)?")


def shape(text):
    """Option text with numbers replaced, so '$4.5\\ cm$' and '$12.25\\ cm$' share a shape."""
    return NUM.sub("N", re.sub(r"\\tfrac\{(\d+)\}\{(\d+)\}", "N", text)).replace("-N", "N")


def numbers(text):
    t = re.sub(r"\\tfrac\{(-?\d+)\}\{(\d+)\}", lambda m: str(int(m.group(1)) / int(m.group(2))), text)
    t = re.sub(r"(-?\d+)\s*/\s*(\d+)", lambda m: str(int(m.group(1)) / int(m.group(2))), t)
    return tuple(float(x) for x in NUM.findall(t))


def generic_checks(stem, options, key_index):
    """Returns {check: (status, detail)} with status pass | flag."""
    out = {}
    texts = [o.strip() for o in options]
    out["G1_distinct_options"] = ("pass", "") if len(set(t.lower() for t in texts)) == len(texts) == 4 else ("flag", "options repeat or not four")
    shapes = [shape(t) for t in texts]
    dshapes = {s for i, s in enumerate(shapes) if i != key_index}
    if len(dshapes) == 1 and shapes[key_index] not in dshapes:
        out["G2_unique_form"] = ("flag", f"the three distractors share a form the key lacks ({shapes[key_index][:60]})")
    else:
        out["G2_unique_form"] = ("pass", "")
    lens = [len(re.sub(r"\s+", " ", t)) for t in texts]
    others = [l for i, l in enumerate(lens) if i != key_index]
    if lens[key_index] > 1.25 * max(others) and lens[key_index] - max(others) > 8:
        out["G3_longest_key"] = ("flag", f"key is much longer than every other option ({lens[key_index]} vs {max(others)} chars)")
    else:
        out["G3_longest_key"] = ("pass", "")
    nums = [numbers(t) for t in texts]
    if all(len(n) >= 2 and len(n) == len(nums[0]) for n in nums):
        maj = []
        for comp in zip(*nums):
            c = Counter(comp)
            top = c.most_common(1)[0]
            maj.append(top[0] if list(c.values()).count(top[1]) == 1 and top[1] >= 2 else None)
        agree = [sum(sum(1 for a, b in zip(n, m) if a == b) for j, m in enumerate(nums) if j != i) for i, n in enumerate(nums)]
        if all(m is not None for m in maj) and tuple(maj) == nums[key_index]:
            out["G4_convergence"] = ("flag", "the key equals the component-wise majority of the options")
        elif agree[key_index] == max(agree) and agree.count(max(agree)) == 1:
            out["G4_convergence"] = ("flag", "the key shares the most components with the other options")
        else:
            out["G4_convergence"] = ("pass", "")
    else:
        out["G4_convergence"] = ("pass", "not tuple-valued")
    kn = [x for x in nums[key_index] if abs(x) not in (0, 1, 2, 10)]
    stem_nums = set(numbers(stem))
    if kn and all(x in stem_nums for x in kn) and not all(any(x in stem_nums for x in n) for i, n in enumerate(nums) if i != key_index and n):
        out["G5_key_in_stem"] = ("flag", "the key's numbers appear in the stem but the distractors' do not")
    else:
        out["G5_key_in_stem"] = ("pass", "")
    outside = []
    for t in [stem] + texts:
        bare = re.sub(r"\$[^$]*\$", " ", t)
        hit = re.findall(r"\\[a-zA-Z]+|\\,|\^\{|_\{", bare)
        outside += hit
    out["G6_tex_outside_math"] = ("pass", "") if not outside else ("flag", f"TeX outside $...$ will render raw: {outside[:4]}")
    return out


# ------------------------------------------------------------------ layer 2: record checks (v3 items)
SLOT = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


def record_checks(p, realized):
    tpl = realized["template"]
    names = [f["slot"] for f in p["facts"]]
    used = SLOT.findall(tpl)
    out = {}
    miss = [n for n in names if used.count(n) != 1]
    unknown = [u for u in used if u not in names]
    out["R1_slots"] = ("pass", "") if not miss and not unknown else ("fail", f"slots not used exactly once: {miss}; unknown slots: {unknown}")
    bare = SLOT.sub(" ", tpl)
    stray = re.findall(r"\d", bare)
    latex = re.findall(r"\$|\\[a-zA-Z]+", bare)
    out["R2_writer_added_maths"] = ("pass", "") if not stray and not latex else ("fail", f"writer added digits {stray[:5]} or LaTeX {latex[:5]}")
    stem_l = realized["stem"].lower()
    missing = [m["say"] for m in p["must_state"] if m["any_of"] and not any(a.lower() in stem_l for a in m["any_of"])]
    out["R3_must_state"] = ("pass", "") if not missing else ("fail", f"not stated: {missing}")
    leaks = []
    for m in p["must_not_state"]:
        for pat in m["patterns"]:
            hit = re.search(pat, bare, re.I)
            if hit:
                leaks.append(f"{m['id']}: '{hit.group(0)}'")
    out["R4_no_leak"] = ("pass", "") if not leaks else ("fail", "reveals tested knowledge: " + "; ".join(leaks))
    out["R5_dollars"] = ("pass", "") if realized["stem"].count("$") % 2 == 0 else ("fail", "unbalanced $")
    return out


# ------------------------------------------------------------------ layer 3: cross-vendor model checks
ASK_SYS = """You read the text of a physics question (its options are not shown). Decide which ONE of the listed
requests the text actually asks the student to answer. Return ONLY JSON: {"choice": <number of the request>, "confident": true|false}"""
SOLVE_SYS = """Solve this multiple-choice physics question from first principles. Return ONLY JSON:
{"answer": "A|B|C|D", "unsure": true|false}"""
CRITIC_SYS = """You are a strict reviewer of exam questions for Indian Class 11 physics (NEET/JEE Main). You are given the
question, its options, the key, and the skill it is meant to test. Report only real defects. Asking for the answer in a
form (for example 'with the correct number of significant figures' or 'the maximum error') is NOT revealing the skill;
revealing means stating the rule, formula, method or fact the student is supposed to supply. Return ONLY JSON:
{"reveals_tested_skill": "" or "quote the words that tell the student the rule or method being tested",
 "false_or_inconsistent_physics": "" or "what is wrong",
 "ambiguity_changing_answer": "" or "the alternative reading and which option it gives",
 "unrealistic_values": "" or "which value and why"}"""


def letters(options):
    return "\n".join(f"{'ABCD'[i]}. {o}" for i, o in enumerate(options))


def ask_roundtrip(stem, ask, alternatives, tag, seed=0):
    reqs = [ask] + list(alternatives)
    order = list(range(len(reqs)))
    random.Random(seed).shuffle(order)
    listed = [reqs[i] for i in order]
    out, raw = llm.call(EXTRACTOR, ASK_SYS, json.dumps({"question_text": stem, "requests": {str(i + 1): r for i, r in enumerate(listed)}}, ensure_ascii=False), f"ask:{tag}", temperature=0)
    if not out:
        return ("flag", f"extractor reply unusable: {raw[:120]}")
    try:
        picked = listed[int(out.get("choice")) - 1]
    except Exception:
        return ("flag", f"extractor reply unusable: {out}")
    return ("pass", "") if picked == ask else ("fail", f"the stem reads as asking '{picked}', not '{ask}'")


def blind_solves(stem, options, key_index, tag):
    res = {}
    for m in SOLVERS:
        out, raw = llm.call(m, SOLVE_SYS, f"{stem}\n\n{letters(options)}", f"solve:{tag}", temperature=0)
        ans = (out or {}).get("answer")
        res[m] = {"answer": ans, "unsure": (out or {}).get("unsure"), "agrees": ans == "ABCD"[key_index]}
    return res


def critic(stem, options, key_index, skill, tag):
    out, raw = llm.call(CRITIC, CRITIC_SYS, json.dumps({"question": stem, "options": letters(options), "key": "ABCD"[key_index], "skill_tested": skill}, ensure_ascii=False),
                        f"critic:{tag}", temperature=0)
    if not out:
        return {"_error": raw[:200]}
    return {k: v for k, v in out.items() if isinstance(v, str) and v.strip()}


def decide(gen, rec, ask, solves, crit):
    """auto_pass only when every check passes and both independent solvers agree with the computed key."""
    hard = [k for k, (s, _) in rec.items() if s == "fail"] + (["V10_ask"] if ask[0] == "fail" else [])
    cues = [k for k, (s, _) in gen.items() if s == "flag"]
    disagree = [m for m, r in solves.items() if not r["agrees"]]
    critic_flags = [k for k in crit if not k.startswith("_")]
    if hard:
        status = "surface_fail"
    elif cues or disagree or ask[0] == "flag":
        status = "needs_review"
    elif critic_flags:
        status = "needs_review"
    else:
        status = "auto_pass"
    return {"status": status, "hard": hard, "cues": cues, "solver_disagree": disagree, "critic_flags": critic_flags}
