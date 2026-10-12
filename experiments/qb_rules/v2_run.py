"""v2 pipeline: generator (spec-carrying), deterministic gates, fresh-context LLM judges, report data.

    python v2_run.py retro            # v1 originals + edits through the v2 gates (deterministic) and judges (edited)
    python v2_run.py regen            # UM-16, UM-19 with the stronger brief
    python v2_run.py fresh            # a new batch of 10, same rule distribution, v1 scenarios banned
Terra: MODELS['terra'] unchanged (needs OPENAI_API_KEY); nothing here requires it.
"""
import json, re, sys, time, hashlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
HERE = Path(__file__).parent; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(HERE)); sys.path.insert(0, str(ROOT / "experiments" / "qb"))
from dotenv import load_dotenv; load_dotenv(ROOT / ".env")
import v2_lib as L, v1_specs as V1
from muse_draft import parse_json

OUT = HERE / "out"; MODEL = "muse-spark-1.3-contributor"; PIN, POUT = 0.10, 0.20
RULES = {r["rule_id"]: r for r in json.loads((HERE / "rules/physics_rules.json").read_text())["rules"]}
ORDER = ["PHY-UM-01", "PHY-UM-05", "PHY-UM-02", "PHY-UM-03", "PHY-UM-06", "PHY-UM-12", "PHY-UM-09", "PHY-UM-10", "PHY-UM-19", "PHY-UM-16"]
V1_SCENARIO = {
 "PHY-UM-01": "choose which of four sets contains only SI base quantities (names vs units vs mixed); teacher asks",
 "PHY-UM-05": "four lab-notebook values: 0.006030 g balance mass, 20 pencils counted, 6000 kg, 5.010e2 s",
 "PHY-UM-02": "pairs: specific heat vs latent heat, power vs work, impulse vs force, pressure vs momentum per area per time",
 "PHY-UM-03": "density of titanium-alloy powder 4.80e3 kg/m3 in shop units (20 cm, 50 g)",
 "PHY-UM-06": "two copper wire diameters 6.245 and 6.285 rounded half-to-even to three significant figures",
 "PHY-UM-12": "number of rice grains in a 150 kg sack, grain mass 0.022 g",
 "PHY-UM-09": "two ribbons joined with an overlap measured with a metre scale, L1+L2-Lo",
 "PHY-UM-10": "density of a recycled-plastic slab rho = m/(l b t) with worst-case errors",
 "PHY-UM-19": "spring period 2*pi*sqrt(m/k) vs 4*sqrt(m/k); syringe pressure vs energy density",
 "PHY-UM-16": "breakup speed of a water jet from surface tension, density and nozzle radius",
}
BAN_NOUNS = {  # scenario nouns of the v1 items (generic technical words deliberately excluded)
 "PHY-UM-01": ["teacher"], "PHY-UM-05": ["notebook", "pencils", "pencil"], "PHY-UM-02": [], "PHY-UM-03": ["titanium", "powder", "storekeeper", "shop"],
 "PHY-UM-06": ["copper", "wires", "wire"], "PHY-UM-12": ["rice", "grains", "grain", "sack", "basmati", "mess"], "PHY-UM-09": ["ribbon", "ribbons", "streamer", "decoration"],
 "PHY-UM-10": ["plastic", "slab", "recycled"], "PHY-UM-19": ["spring", "syringe", "block"], "PHY-UM-16": ["jet", "nozzle", "breakup", "water"]}
QNAMES = sorted(L.QTY)
KIND_DOC = {
 "classify": '{"kind":"classify","target":"base_quantity","option_items":[[4 names],[4 names],[4 names],[4 names]]} names only from: base quantities (length, mass, time, electric current, thermodynamic temperature, amount of substance, luminous intensity), base units (metre, kilogram, second, ampere, kelvin, mole, candela), derived quantities (velocity, speed, acceleration, force, momentum, energy, work, power, pressure, density, area, volume, frequency, torque, electric charge), derived units (newton, joule, watt, pascal, hertz, coulomb). The options must differ in category pattern; the question may also ask for the odd one out, but then "target" and option_items must still let a solver mark exactly one option valid.',
 "dim_equal_choice": '{"kind":"dim_equal_choice","option_pairs":[[exprA,exprB] x4]} where expr is {"<quantity name>": exponent}; quantity names only from: ' + ", ".join(QNAMES) + ". Exactly one pair has equal dimensions.",
 "unit_scale": '{"kind":"unit_scale","value":"<decimal string, e.g. 4.8e3>","dims":{"M":exp,"L":exp,"T":exp},"new_units":{"M":"<SI size of new mass unit in kg>","L":"<size in m>","T":"<size in s>"},"option_values":[4 numbers: value in the new system]}',
 "sig_figs": '{"kind":"sig_figs","items":[{"label":"P","literal":"0.0120"} or {"label":"Q","exact":true}],"option_values":[4 lists, one entry per item: an integer or "exact"]}; the stem must state the convention for trailing zeros of integers.',
 "round_rule": '{"kind":"round_rule","values":["decimal strings"],"sig_figs":n,"rule":"half_even"|"half_up","option_values":[4 lists of decimal strings]}; at least one value must be an exact tie so the stated rule matters.',
 "order_of_magnitude": '{"kind":"order_of_magnitude","expr":"<arithmetic with + - * / ** and numbers>","threshold":5,"option_values":[4 integer exponents]}; the stem states the threshold rule.',
 "abs_uncertainty": '{"kind":"abs_uncertainty","terms":[{"value":x,"unc":u,"sign":1|-1}],"option_values":[[value,uncertainty] x4]}',
 "frac_error": '{"kind":"frac_error","measured":[{"name":"s","value":"decimal string","unc":"decimal string"}],"exponents":{"s":exp},"option_values":[[value,abs_error] x4]}; the result is a product of powers of the measured quantities.',
 "power_law": '{"kind":"power_law","target":"<quantity name>","factors":["<quantity name>",...],"option_values":[4 exponent lists aligned with factors]}; quantity names only from: ' + ", ".join(QNAMES) + ". Options MUST be 4 DIFFERENT exponent sets.",
 "assertion_reason": '{"kind":"assertion_reason","assertion":{"truth":bool,"atoms":[{"type":"dim_equal","a":{name:exp},"b":{name:exp},"expected":bool}|{"type":"dim_homogeneous","terms":[{name:exp},...],"expected":bool}]},"reason":{same shape},"relation_R_explains_A":bool,"shared_quantities":[names both statements are about],"bridge":"the single logical step that takes R to A (empty only if R does not explain A)"}; quantity names only from the vocabulary: ' + ", ".join(QNAMES),
}
RULE_KIND = {"PHY-UM-01": "classify", "PHY-UM-02": "dim_equal_choice", "PHY-UM-03": "unit_scale", "PHY-UM-05": "sig_figs", "PHY-UM-06": "round_rule",
             "PHY-UM-12": "order_of_magnitude", "PHY-UM-09": "abs_uncertainty", "PHY-UM-10": "frac_error", "PHY-UM-16": "power_law", "PHY-UM-19": "assertion_reason"}
AR_EXTRA = """Assertion-reason requirements: decide the relation FIRST (R explains A / both true but R does not explain A / A true R false / A false R true).
Assertion and Reason must be about the SAME system or the SAME quantities (list them in shared_quantities). If R is meant to explain A, R must be a general
principle whose single application gives A (record that step in "bridge"). If R is not meant to explain A, R must be a true statement that visibly
does not bear on why A holds, yet is about the same quantities. Each of A and R must be checkable with dimension atoms. No unrelated second scenario.
Use the standard four options in the standard order."""
SYSTEM_V2 = """You write ONE original Class 11 physics question for NEET/JEE Main preparation from an abstract design RULE.
Hard requirements:
1. SKILL: the question must be impossible to answer correctly without performing the rule's micro-skill. Write "skill_trace" (the steps a solver must perform)
   and "shortcut_check" (the shortcut a student could try and why this item blocks it). Options that are identical in the quantity being tested do not test it.
2. DISTRACTORS: each wrong option must come from a named, plausible mistake. "distractor_table" gives for EVERY option: option letter, is_correct,
   error_or_reasoning, and how_value_arises (the exact wrong computation or inference that yields that option). No option may be sillier than the others;
   no option may be the only one with extra words or a different form.
3. ORIGINALITY: new physical situation, new quantities, new construct, not a re-numbered version of anything in "avoid". Changing numbers is not variation.
4. REALISM: measured values must be possible readings of the stated instrument (multiples of its least count, inside its range), and magnitudes must be physically sensible. Put each measurement in spec.measurements as {"name","value","unit","instrument":"metre_scale|vernier_caliper|screw_gauge|digital_balance|stopwatch","unc","kind":"measured"|"derived"} and tag implausible-risk magnitudes in spec.plausibility as {"what":"solid_density_kg_m3|rice_grain_mass_g|wire_diameter_mm|bulk_food_mass_kg|pendulum_period_s|human_height_m|rod_length_cm|plate_thickness_mm|liquid_density_kg_m3","value":number} (omit when none applies).
5. CONVENTIONS: every convention the answer depends on (rounding, trailing zeros, error rule, thresholds) is stated in the stem or assumptions.
6. SPEC: the "spec" object must follow the schema given, be consistent with the stem and options, and be sufficient for independent code to recompute the answer.
Return ONLY one JSON object with keys: rule_id, section_number, question_type, stem, options (4), correct_index, answer_text, assumptions (list),
solution_steps (list), distractor_table (list of 4), skill_trace (list), shortcut_check, misconception_tag, difficulty_self_rating (1-5),
scenario_tags (3-6 nouns for the situation), spec, calc ([] allowed), figure_needed (false). Maths in $...$ LaTeX. No commentary, no code fences."""

_usage = []
def llm(system, user, temperature=0.0, tag=""):
    from backend.services.llm_providers import get_chat_client
    c = get_chat_client("meta"); t0 = time.time()
    r = c.chat.completions.create(model=MODEL, temperature=temperature,
                                  messages=[{"role": "system", "content": system}, {"role": "user", "content": user}])
    u = r.usage
    _usage.append({"tag": tag, "seconds": round(time.time() - t0, 1), "prompt_tokens": u.prompt_tokens, "completion_tokens": u.completion_tokens,
                   "cost_usd": round(u.prompt_tokens * PIN / 1e6 + u.completion_tokens * POUT / 1e6, 6)})
    text = r.choices[0].message.content or ""
    try: return parse_json(text), text
    except Exception: return None, text

def gen_user(rid, extra_brief=None):
    r = RULES[rid]
    keep = ("rule_id", "topic", "micro_skill", "difficulty_target", "reasoning_pattern", "misconception", "representation", "construction_instructions",
            "distractor_logic", "verification_method", "answer_uniqueness", "variation_dimensions")
    ctx = json.loads((OUT / "UM.context.json").read_text())
    pay = {"rule": {k: r[k] for k in keep}, "spec_schema_for_this_rule": KIND_DOC[RULE_KIND[rid]],
           "avoid": {"previous_scenario_and_construct": V1_SCENARIO[rid]}, "chapter_outline": ctx}
    if rid == "PHY-UM-19": pay["assertion_reason_requirements"] = AR_EXTRA
    if extra_brief: pay["revision_brief"] = extra_brief
    return json.dumps(pay, ensure_ascii=False)

BRIEF2 = {"PHY-UM-19": "Two earlier attempts failed. (1) Assertion and Reason were about unrelated systems. (2) The Assertion was false in a way a student could see by recalling a familiar formula (l = r*theta) with no dimensional reasoning, and one wrong option (A true, R false) was implausible. Design so that no recalled physical formula decides the answer: the discriminating step must be the logic of dimensional analysis itself (what dimensional homogeneity can and cannot establish). Use the relation 'both true and R is the correct explanation' OR 'both true and R is NOT the explanation', and make every wrong option a realistic logical slip (for example taking a true supporting fact for the explanation, or believing a dimensionally valid relation is physically complete). Same quantities in A and R."}
BRIEFS = {
 "PHY-UM-16": "A previous attempt failed because all four options had the same exponents and differed only in the dimensionless constant, so the exponent system was never needed. Here, the four options must be four DIFFERENT exponent sets that each come from a plausible slip while solving the linear system (a sign slip, a mis-assigned dimension of one factor, dropping one variable, forgetting a base dimension). The correct set must need all three base-dimension equations. Choose a different dependent quantity and different factors.",
 "PHY-UM-19": "A previous attempt failed because Assertion and Reason were about two unrelated systems, so 'R is not the explanation' was arguable. Here, both statements must be about the same quantities; design the logical relation first and make the correct option follow from a single checkable bridging step. Prefer a relation whose truth is unambiguous (R explains A, or A true and R clearly false).",
}

# ------------------------------------------------------------------ gates
def mask(t): return re.sub(r"\d+(\.\d+)?", "N", re.sub(r"\$[^$]*\$", " ", t.lower()))
def tfidf_max(text, corpus):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    if not corpus: return 0.0
    vec = TfidfVectorizer(ngram_range=(1, 2), stop_words="english").fit(corpus + [text])
    return float(cosine_similarity(vec.transform([text]), vec.transform(corpus)).max())
def construct_key(sp):
    k = sp["kind"]
    g = {"sig_figs": lambda: sorted(i.get("literal", "exact") for i in sp["items"]), "round_rule": lambda: sp["values"],
         "unit_scale": lambda: [sp["value"], sp["dims"], sp["new_units"]], "abs_uncertainty": lambda: [t["value"] for t in sp["terms"]],
         "frac_error": lambda: [m["value"] for m in sp["measured"]], "order_of_magnitude": lambda: sp["expr"],
         "power_law": lambda: [sp["target"], sorted(sp["factors"])], "classify": lambda: sorted(sorted(o) for o in sp["option_items"]),
         "dim_equal_choice": lambda: sp["option_pairs"], "assertion_reason": lambda: sorted(sp.get("shared_quantities", []))}
    return json.dumps(g[k](), sort_keys=True, default=str)
def pattern_sig(sp):
    k = sp["kind"]
    g = {"sig_figs": lambda: [("exact" if i.get("exact") else ("sci" if "e" in i["literal"].lower() else "lead0" if i["literal"].startswith("0.") else "int0" if i["literal"].endswith("0") and "." not in i["literal"] else "dec")) for i in sp["items"]],
         "round_rule": lambda: [sp["sig_figs"], sp["rule"], len(sp["values"])], "unit_scale": lambda: sorted(sp["dims"].items()),
         "abs_uncertainty": lambda: [t["sign"] for t in sp["terms"]], "frac_error": lambda: sorted(sp["exponents"].values()),
         "order_of_magnitude": lambda: re.sub(r"[\d.]+", "N", sp["expr"]), "power_law": lambda: len(sp["factors"]),
         "classify": lambda: sp["target"], "dim_equal_choice": lambda: len(sp["option_pairs"]),
         "assertion_reason": lambda: [sp["assertion"]["truth"], sp["reason"]["truth"], sp["relation_R_explains_A"]]}
    return json.dumps(g[k](), default=str)

def det_gates(rid, d, prev=None, bank=(), siblings=()):
    """Deterministic gates. Returns {gate: {status: pass|fail|review|na, trust, detail}}."""
    G = {}
    def put(g, s, detail, trust="deterministic"): G[g] = {"status": s, "trust": trust, "detail": detail}
    sp = d.get("spec") or {}
    need = ("stem", "options", "correct_index", "solution_steps", "assumptions")
    ok = all(k in d for k in need) and len(d.get("options", [])) == 4 and isinstance(d.get("correct_index"), int) and 0 <= d["correct_index"] <= 3
    put("G01_schema", "pass" if ok else "fail", "required keys, 4 options, valid key")
    if not ok or not sp.get("kind"):
        put("G03_independent_answer", "fail", "no usable spec"); return G
    txt = [d["stem"]] + d["options"]
    opts = [o.strip().lower() for o in d["options"]]
    put("G02_options", "pass" if len(set(opts)) == 4 and all("TODO" not in t and t.strip() for t in txt) and all(t.count("$") % 2 == 0 for t in txt) else "fail", "distinct, non-empty, balanced $")
    # independent answer
    try:
        res = L.SOLVERS[sp["kind"]](sp)
        okc, det = L.compare(sp, res, d["correct_index"])
        put("G03_independent_answer", "pass" if okc else "fail", det + " (spec-based solver, not the model's calc)")
    except Exception as e:
        put("G03_independent_answer", "fail", f"solver could not run: {type(e).__name__}: {e}"); return G
    # option text matches spec option values (numbers)
    if sp.get("option_values") and sp["kind"] in ("unit_scale", "abs_uncertainty", "frac_error", "order_of_magnitude", "round_rule"):
        bad = []
        for i, ov in enumerate(sp["option_values"]):
            nums = []
            def flat(x):
                if isinstance(x, (list, tuple)): [flat(y) for y in x]
                else: nums.append(x)
            flat(ov)
            text_nums = {float(n) for n in re.findall(r"\d+(?:\.\d+)?", d["options"][i].replace(",", ""))}
            for n in nums:
                try: fv = float(n)
                except Exception: continue
                if sp["kind"] == "unit_scale":
                    if not any(abs(t - fv / 10 ** int(f"{fv:e}".split("e")[1]) ) < 0.006 * max(1, abs(t)) or abs(t - fv) < 0.006 * abs(fv) for t in text_nums): bad.append((i, n))
                elif sp["kind"] == "order_of_magnitude":
                    if not any(abs(t - fv) < 1e-9 for t in text_nums): bad.append((i, n))
                elif not any(abs(t - fv) < 1e-9 * max(1, abs(fv)) or abs(t - fv) <= 0.0051 for t in text_nums): bad.append((i, n))
        put("G03b_spec_matches_option_text", "pass" if not bad else "fail", f"option numbers not found in option text: {bad}" if bad else "every spec option value appears in its option text")
    # givens appear in stem
    if sp["kind"] in ("abs_uncertainty", "frac_error", "unit_scale", "order_of_magnitude", "round_rule", "sig_figs"):
        vals = []
        if sp["kind"] == "abs_uncertainty": vals = [t["value"] for t in sp["terms"]] + [t["unc"] for t in sp["terms"]]
        elif sp["kind"] == "frac_error": vals = [m["value"] for m in sp["measured"]] + [m["unc"] for m in sp["measured"]]
        elif sp["kind"] == "unit_scale": vals = [sp["value"]]
        elif sp["kind"] == "order_of_magnitude": vals = [x for x in re.findall(r"\d+(?:\.\d+)?", sp["expr"]) if not re.fullmatch(r"10*", x)]
        elif sp["kind"] == "round_rule": vals = sp["values"]
        elif sp["kind"] == "sig_figs": vals = [i["literal"] for i in sp["items"] if not i.get("exact")]
        st = d["stem"].replace(",", "").replace("\\,", "").replace("{", "").replace("}", "")
        miss = []
        for x in vals:
            xs = str(x)
            cands = {xs, str(float(xs)).rstrip("0").rstrip(".")} if re.fullmatch(r"[\d.]+", xs) else {xs}
            if "e" in xs.lower(): m, e = xs.lower().split("e"); cands |= {f"{m}\\times 10^{int(e)}", f"{m} \\times 10^{int(e)}", f"{m}\\times10^{int(e)}", f"{float(m)}\\times 10^{int(e)}"}
            if not any(c in st or c.replace(" ", "") in st.replace(" ", "") for c in cands): miss.append(xs)
        # kg/g/etc conversions legitimately restate; only report, as review
        put("G04_givens_in_stem", "pass" if not miss else "review", f"values not found verbatim in stem: {miss}" if miss else "all spec givens appear in the stem")
    # skill alignment (deterministic proxy)
    sk = res.get("skill_problems", [])
    put("G05_skill_alignment_det", "pass" if not sk else "fail", "; ".join(sk) or "solver-side proxy: the structure forces the intended operation")
    # distractors: structural
    dt = d.get("distractor_table")
    if dt is None: put("G06_distractors_struct", "review", "no distractor_table in this draft (v1 format)")
    else:
        wrong = [x for x in dt if not x.get("is_correct")]
        thin = [x.get("option") for x in wrong if len(str(x.get("how_value_arises", ""))) < 12]
        put("G06_distractors_struct", "pass" if len(dt) == 4 and len(wrong) == 3 and not thin else "fail", f"missing derivations for {thin}" if thin else "each wrong option has a named error and a derivation")
    # difficulty
    okd, det = L.difficulty(V1_SPEC_LEVEL(rid), res["ops"]); put("G07_difficulty_band_det", "pass" if okd else "review", det)
    # ambiguity: convention statement + alternative conventions
    alltext = (d["stem"] + " " + " ".join(d["assumptions"])).lower()
    kw = L.CONVENTION_WORDS.get(sp["kind"], [])
    miss_kw = [w for w in kw if w not in alltext] if kw else []
    amb = []
    if kw and len(miss_kw) == len(kw): amb.append(f"no convention wording found ({kw})")
    for name, alt in (res.get("alt") or {}).items():
        try:
            if sp["kind"] in ("abs_uncertainty", "frac_error"):
                ov = sp["option_values"]
                hits = [i for i, o in enumerate(ov) if L.close(alt[1], o[1], 0.03) and i != d["correct_index"]]
            elif sp["kind"] == "sig_figs": hits = [i for i, o in enumerate(sp["option_values"]) if [str(x) for x in o] == [str(x) for x in alt] and i != d["correct_index"]]
            elif sp["kind"] == "round_rule": hits = [i for i, o in enumerate(sp["option_values"]) if [Decimal_(x) for x in o] == [Decimal_(x) for x in alt] and i != d["correct_index"]]
            elif sp["kind"] == "order_of_magnitude": hits = [i for i, o in enumerate(sp["option_values"]) if int(o) == int(alt) and i != d["correct_index"]]
            else: hits = []
            if hits and res.get("value") != alt: amb.append(f"alternative convention '{name}' selects option(s) {hits}: the stated convention is what makes the key unique")
        except Exception: pass
    if sp["kind"] == "frac_error":
        pct = res["meta"]["corner_vs_first_order_pct"]
        if pct > 1.0: amb.append(f"exact worst-case (corner search) differs from first-order rule by {pct}%: rounding of the error may differ between methods; the stem must name the first-order rule")
    put("G08_ambiguity_det", "pass" if not amb else "review", "; ".join(amb) or "convention stated; no alternative convention produces another listed option")
    # realism
    rp = L.realism(sp); rv_only = rp and all(x.startswith("REVIEW:") for x in rp)
    put("G10_realism", "pass" if not rp else ("review" if rv_only else "fail"), "; ".join(rp) or ("measurements and magnitudes consistent" if (sp.get("measurements") or sp.get("plausibility")) else "no measurements declared"))
    # originality (structural + lexical)
    org = []
    if prev:
        psp = prev["spec"]
        if construct_key(sp) == construct_key(psp): org.append("same construct as the earlier item")
        if pattern_sig(sp) == pattern_sig(psp): org.append("structural twin of the earlier item (same pattern signature)")
        ban = set(BAN_NOUNS[rid])
        tags = {t.lower() for t in d.get("scenario_tags", [])} | set(re.findall(r"[a-z]{4,}", d["stem"].lower()))
        hit = sorted(ban & tags)
        if hit: org.append(f"reuses earlier scenario words {hit}")
        a = set(L.numbers_in(prev["stem"])); b = set(L.numbers_in(d["stem"]))
        if a and len(a & b) / len(a | b) > 0.5: org.append("more than half of the numbers are reused from the earlier item")
    tf = tfidf_max(mask(d["stem"] + " " + " ".join(d["options"])), [mask(b) for b in bank] + [mask(s) for s in siblings])
    if tf > 0.6: org.append(f"lexical-structural similarity {tf:.2f} to a bank/sibling question")
    put("G09_originality_struct", "pass" if not org else ("review" if all("structural twin" in o for o in org) else "fail"),
        "; ".join(org) or f"construct, pattern, scenario and numbers differ; max masked tf-idf {tf:.2f}")
    G["_solver"] = {"ops": res["ops"], "value": str(res.get("value"))}
    return G

import decimal
def Decimal_(x): return decimal.Decimal(str(x))
def V1_SPEC_LEVEL(rid): return V1.RULE_LEVEL[rid]

JUDGE_SYS = """You are a strict, adversarial physics question reviewer for Indian Class 11 NEET/JEE content. You are given one draft question,
its answer key, and the design rule it must satisfy. Do NOT trust the key: solve it yourself first. Return ONLY one JSON object:
{"my_answer":"A|B|C|D","key_agrees":bool,
 "skill_required":bool,"skill_note":"does a student need the rule's micro-skill? name any shortcut that skips it",
 "distractors":[{"option":"A","error_that_produces_it":"...","plausibility":0|1|2,"cue_leak":bool}] (wrong options only),
 "ambiguities":["any alternative reading, missing convention or unstated assumption that changes the answer"],
 "alternative_correct_option":null|"A"|"B"|"C"|"D"|"none",
 "physics_errors":["any false physics, impossible or unrealistic values, internally inconsistent assumptions"],
 "same_scenario_or_numbers_as_previous":null|bool (only if a previous item is given: true ONLY if it reuses the same physical situation, same objects or the same numbers/structure; two questions that test the same skill in different situations are NOT the same),
 "difficulty_estimate":"L1|L2|L3|L4|L5","difficulty_note":"..."}"""
BLIND_SYS = """Solve this multiple-choice physics question carefully from first principles. Return ONLY JSON: {"answer":"A|B|C|D","working":"brief","unsure":bool}."""

def llm_judges(rid, d, prev_stem=None):
    key = "ABCD"[d["correct_index"]]
    opts = "\n".join(f"{'ABCD'[i]}. {o}" for i, o in enumerate(d["options"]))
    blind, braw = llm(BLIND_SYS, f"{d['stem']}\n{opts}\nAssumptions stated: {json.dumps(d['assumptions'])}", 0.0, f"blind:{rid}")
    r = RULES[rid]
    rv, rraw = llm(JUDGE_SYS, json.dumps({"rule": {k: r[k] for k in ("micro_skill", "reasoning_pattern", "misconception", "difficulty_target", "distractor_logic")},
        "question": {"stem": d["stem"], "options": opts, "assumptions": d["assumptions"]}, "answer_key": key,
        "previous_item_stem_for_originality_check": prev_stem}, ensure_ascii=False), 0.0, f"review:{rid}")
    G = {}
    G["G11_blind_solve_llm"] = {"status": "na" if not blind else "pass" if blind.get("answer") == key else "fail", "trust": "llm",
                                "detail": f"blind answer {blind.get('answer') if blind else None}, key {key}, unsure={blind.get('unsure') if blind else None}"}
    if rv:
        G["G05b_skill_alignment_llm"] = {"status": "pass" if rv.get("skill_required") else "fail", "trust": "llm", "detail": rv.get("skill_note", "")}
        dis = rv.get("distractors", [])
        lowp = [x.get("option") for x in dis if x.get("plausibility", 2) == 0]; cue = [x.get("option") for x in dis if x.get("cue_leak")]
        G["G06b_distractors_llm"] = {"status": "fail" if lowp else "review" if cue else "pass", "trust": "llm",
                                     "detail": f"implausible {lowp}; cue leaks {cue}; " + "; ".join(f"{x.get('option')}: {x.get('error_that_produces_it')}" for x in dis)[:600]}
        alt = rv.get("alternative_correct_option"); amb = rv.get("ambiguities") or []
        agrees = rv.get("key_agrees") is True and rv.get("my_answer") == key
        bad_alt = alt in ("A", "B", "C", "D") and alt != key or (alt == "none" and not agrees)
        G["G08b_ambiguity_llm"] = {"status": "fail" if bad_alt or not agrees else "review" if amb else "pass", "trust": "llm",
                                   "detail": f"alternative correct option: {alt}; " + "; ".join(amb)[:600]}
        pe = rv.get("physics_errors") or []
        G["G12_physics_validity_llm"] = {"status": "fail" if pe else "pass", "trust": "llm", "detail": "; ".join(pe)[:600] or "none reported"}
        G["G07b_difficulty_llm"] = {"status": "pass" if abs(int(str(rv.get("difficulty_estimate", "L3"))[1]) - int(r["difficulty_target"][1])) <= 1 else "review", "trust": "llm",
                                    "detail": f"estimate {rv.get('difficulty_estimate')} vs target {r['difficulty_target']}: {rv.get('difficulty_note', '')}"[:400]}
        if prev_stem and rv.get("same_scenario_or_numbers_as_previous") is True:
            G["G09b_originality_llm"] = {"status": "fail", "trust": "llm", "detail": "reviewer: reuses the earlier situation, objects or numbers"}
        elif prev_stem:
            G["G09b_originality_llm"] = {"status": "pass", "trust": "llm", "detail": "reviewer: different construct"}
    else:
        G["G05b_skill_alignment_llm"] = {"status": "na", "trust": "llm", "detail": "reviewer reply unparsable"}
    return G, {"blind": blind, "review": rv}

def summarize(G):
    hard = ["G01_schema", "G02_options", "G03_independent_answer", "G03b_spec_matches_option_text", "G05_skill_alignment_det", "G10_realism", "G06_distractors_struct"]
    det_fail = [g for g in hard if G.get(g, {}).get("status") == "fail"]
    llm_fail = [g for g, x in G.items() if isinstance(x, dict) and x.get("trust") == "llm" and x.get("status") == "fail"]
    review = [g for g, x in G.items() if isinstance(x, dict) and x.get("status") == "review"]
    indep = G.get("G03_independent_answer", {}).get("status") == "pass" and G.get("G11_blind_solve_llm", {}).get("status") == "pass"
    return {"automated_hard_fail": det_fail, "llm_fail": llm_fail, "review_flags": review, "independently_checked_answer": indep,
            "ready_for_human_review": not det_fail and not llm_fail}

def bank_text(): return json.loads((OUT / "UM.bank_text.json").read_text())

def save(name, obj): (OUT / name).write_text(json.dumps(obj, indent=1, ensure_ascii=False, default=str))

def run_retro():
    d1 = json.loads((OUT / "v1_baseline/UM.muse.drafts.json").read_text())
    orig = {x["rule_id"]: x["draft"] for x in d1["drafts"]}
    bank = bank_text(); res = {"original": {}, "edited": {}}
    edits = {}
    for rid in ORDER:
        o = dict(orig[rid]); o["spec"] = V1.SPEC[rid]; o["spec"].setdefault("kind", RULE_KIND[rid])
        e = V1.edited(rid, orig[rid])
        edits[rid] = None if e is None else {"original": orig[rid], "edited": e[0], "spec": e[1], "change_log": e[2]}
        res["original"][rid] = det_gates(rid, o, None, bank)
    save("UM.v1_edited.json", {"note": "Four small edits applied to v1 drafts; originals untouched in v1_baseline/", "edited_by": "Claude", "items": edits})
    # edited (+ unchanged others) -> v2 deterministic + LLM judges
    work = []
    for rid in ORDER:
        if edits[rid]:
            d = dict(edits[rid]["edited"]); d["spec"] = edits[rid]["spec"]
        else:
            d = dict(orig[rid]); d["spec"] = V1.SPEC[rid]
        d["spec"].setdefault("kind", RULE_KIND[rid]); work.append((rid, d))
    def one(a):
        rid, d = a
        G = det_gates(rid, d, None, bank); J, raw = llm_judges(rid, d)
        G.update(J); return rid, G, raw
    with ThreadPoolExecutor(4) as ex:
        for rid, G, raw in ex.map(one, work): res["edited"][rid] = {"gates": G, "summary": summarize(G), "llm_raw": raw}
    res["usage"] = _usage
    save("UM.v1_retro_report.json", res)
    for rid in ORDER: print(rid, "orig:", [g for g, x in res["original"][rid].items() if isinstance(x, dict) and x.get("status") == "fail"], "| edited:", res["edited"][rid]["summary"])

def run_gen(rids, tag, brief=False, parallel=4):
    tag_is_regen2 = tag == "regen2"
    d1 = json.loads((OUT / "v1_baseline/UM.muse.drafts.json").read_text())
    prev = {x["rule_id"]: dict(x["draft"], spec=V1.SPEC[x["rule_id"]]) for x in d1["drafts"]}
    for p in prev.values(): p["spec"].setdefault("kind", "")
    for rid in rids: prev[rid]["spec"]["kind"] = RULE_KIND[rid]
    bank = bank_text()
    def one(rid):
        user = gen_user(rid, (BRIEF2 if tag_is_regen2 else BRIEFS).get(rid) if brief else None)
        dr, raw = llm(SYSTEM_V2, user, 0.5, f"gen:{rid}")
        if dr is None: return rid, None, raw, None
        if not dr.get("spec"): return rid, dr, raw, None
        dr["spec"].setdefault("kind", RULE_KIND[rid])
        sib = []
        G = det_gates(rid, dr, prev[rid], bank, sib)
        J, jraw = llm_judges(rid, dr, prev[rid]["stem"]); G.update(J)
        return rid, dr, raw, (G, jraw)
    out = {"model": MODEL, "temperature": 0.5, "generator_prompt": SYSTEM_V2, "created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "items": {}}
    with ThreadPoolExecutor(parallel) as ex:
        for rid, dr, raw, gj in ex.map(one, rids):
            item = {"rule_id": rid, "draft": dr, "raw": None if dr else raw[:3000], "status": "draft_unreviewed"}
            if gj: item["gates"], item["llm_raw"] = gj; item["summary"] = summarize(gj[0])
            out["items"][rid] = item
            print(rid, "parsed" if dr else "PARSE FAIL", item.get("summary"), flush=True)
    out["usage"] = _usage
    save(f"UM.v2.{tag}.json", out)


def run_round2():
    rep = json.loads((OUT / "UM.v1_edited.json").read_text()); d1 = json.loads((OUT / "v1_baseline/UM.muse.drafts.json").read_text())
    orig = {x["rule_id"]: x["draft"] for x in d1["drafts"]}; bank = bank_text(); out = {"note": "gate-driven edits, separate from the four requested", "items": {}}
    for rid in ("PHY-UM-10", "PHY-UM-09"):
        base = rep["items"].get(rid)
        d = dict(base["edited"]) if base else dict(orig[rid]); sp = base["spec"] if base else V1.SPEC[rid]
        e, sp2, log = V1.round2(rid, d, sp); e["spec"] = sp2
        sp2.setdefault("kind", RULE_KIND[rid])
        G = det_gates(rid, e, None, bank); J, raw = llm_judges(rid, e); G.update(J)
        out["items"][rid] = {"draft": e, "change_log": log, "gates": G, "summary": summarize(G), "llm_raw": raw}
        print(rid, summarize(G))
    out["usage"] = _usage; save("UM.v1_round2.json", out)


def run_rejudge():
    """Gate definitions were corrected after the first v2 run (see report): recompute every gate on the SAVED drafts."""
    for f in ("regen", "fresh"):
        data = json.loads((OUT / f"UM.v2.{f}.json").read_text()); d1 = json.loads((OUT / "v1_baseline/UM.muse.drafts.json").read_text())
        prev = {x["rule_id"]: dict(x["draft"], spec=dict(V1.SPEC[x["rule_id"]], kind=RULE_KIND[x["rule_id"]])) for x in d1["drafts"]}
        bank = bank_text()
        def one(rid):
            it = data["items"][rid]; d = it["draft"]
            if not d: return rid, None
            G = det_gates(rid, d, prev[rid], bank); J, raw = llm_judges(rid, d, prev[rid]["stem"]); G.update(J)
            return rid, (G, raw)
        with ThreadPoolExecutor(4) as ex:
            for rid, gj in ex.map(one, list(data["items"])):
                if gj: data["items"][rid]["gates_v2b"], data["items"][rid]["llm_raw_v2b"] = gj; data["items"][rid]["summary_v2b"] = summarize(gj[0])
        data["usage_rejudge"] = list(_usage); (OUT / f"UM.v2.{f}.json").write_text(json.dumps(data, indent=1, ensure_ascii=False, default=str))
        print(f, {k: v.get("summary_v2b") for k, v in data["items"].items()})

def _dispatch():
    m = sys.argv[1]
    if m == "retro": run_retro()
    elif m == "rejudge": run_rejudge()
    elif m == "regen2": run_gen(["PHY-UM-19"], "regen2", brief=True)
    elif m == "regen": run_gen(["PHY-UM-16", "PHY-UM-19"], "regen", brief=True)
    elif m == "fresh": run_gen(ORDER, "fresh")


if __name__ == "__main__":
    _dispatch()
