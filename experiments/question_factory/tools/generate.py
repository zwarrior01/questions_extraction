"""Step C: write the MCQs, one per variant, level by level (Luna). The writer sees the variant descriptions, the
textbook chunks and the chapter's figure tools; it never sees the reference questions (so it cannot copy them).

  python tools/generate.py <slug> [--levels A1,B2] [--effort medium] [--workers 6]
      -> chapters/<slug>/items/<level>.json   (one file per level; a level already written is skipped)
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

from common import REPO, ask_json, chapter_dir, dump, load

# the wordless solver: the repository's copy (experiments/wordless); QF_WSP points elsewhere if needed
WSP = os.environ.get("QF_WSP") or os.path.join(REPO, "experiments", "wordless")
sys.path.insert(0, WSP)
from wsp.cli import check as wsp_check                   # noqa: E402

KIT = open(os.path.join(WSP, "prompt", "SOLVER_PROMPT.md")).read()
PLAN_FORMAT = KIT[KIT.index("## The plan"):KIT.index("### figure")] + KIT[KIT.index("### Example: example-mcq-height"):KIT.index("### Example: example-press")]
CHECK_NODE = os.path.join(REPO, "experiments", "solution_player", "tools", "check_node.js")
# "both (a) and (b)" is banned; "Both A and R are true" (assertion-reason) is not
BANNED = re.compile(r"none of (these|the above)|all of (these|the above)|both (?:\([a-d1-4]\)|options?\s*[a-d1-4]|[a-d1-4]\)) and", re.I)

SYSTEM = r"""You write multiple-choice practice questions (one correct option of four) for Indian Class 11-12 students
preparing for CBSE, JEE Main and NEET. Each question must read like a professionally edited exam question.

You get one LEVEL of a chapter's question plan: its variants (each a form of question, with a difficulty 1-5, a
nature, common mistakes and the textbook passages it rests on). Write exactly ONE question per variant.

Writing rules
- The question tests exactly the variant's form at its difficulty (1 one-step recall/plug-in, 3 typical JEE Main /
  NEET, 5 JEE Advanced-level combination). Difficulty comes from the physics, not from ugly numbers or tricky wording.
- Original: invent your own situation and numbers. Never reproduce a textbook example or a known exam question.
- Physics only from the textbook passages and standard Class 11-12 physics: never invent a model, a "scale
  estimate" or a formula the student has not learnt. Every condition the answer depends on is stated (e.g. say
  whether a factor of safety is taken on the yield strength or on the breaking stress).
- Facts and formulas must agree with the textbook passages given. Use realistic material values (e.g. steel
  Y = 2.0 × 10¹¹ N m⁻², copper 1.1 × 10¹¹ N m⁻², g = 9.8 m s⁻² or 10 m s⁻² when the question says so).
- Every number the solution needs is in the question (or is a constant the question names). Units always given.
- No give-aways: the stem must not state the answer, the key relation that answers a concept question, or a
  word that only fits the correct option.
- Four options, same kind and units, one clearly correct. Wrong options come from real mistakes (use the
  variant's common mistakes: forgot to square, used diameter for radius, wrong power of ten, swapped ratio ...).
  Never "none of these", "all of the above" or "both (a) and (b)".
- Text format: plain Unicode text for the stem, numbers and units: "2.0 × 10¹¹ N m⁻²", "Δl", "ρ", "θ", "r²",
  "1.5 mm". Do NOT use LaTeX in the stem of a numerical question. Options: plain Unicode too ("4.9 × 10⁻⁴ m");
  LaTeX between $...$ only when an option is a formula that Unicode cannot write cleanly (e.g. "$\dfrac{Fl}{2AY}$").
  Numerical options: at most 3 significant figures, as in the book ("8.49 × 10⁴ Pa", "0.130 m", "9.38 m s⁻¹"), and
  numbers below 0.001 or of 10⁵ and above in × 10ⁿ form; angles as a multiple of π or in degrees when that is exact.
- Exam style (NEET, JEE Main, JEE Advanced, as the chapter's real questions in refs/ show). A benchmark against real
  papers found these give a generated question away; avoid every one:
  * assumptions real papers leave implicit: state at most one ("Take g = 10 m s⁻²", "neglect air resistance"), never a
    list ("neglect viscosity, contraction and motion of the free surface"); ideal conditions are understood;
  * a long stem or a story: say what is given and what is asked, as briefly as the real questions do;
  * words outside the NCERT book and Indian exam papers: no engineering, undergraduate or foreign-curriculum terms
    ("testing jig", "sharp-edged outlet", "static pressure", "dynamic similitude"), no AP-style "a student argues";
  * school-worksheet level: every question needs at least one step of competitive-exam reasoning; no one-line
    formula drills, no formula given in the stem unless real papers give it;
  * absurd or comical wrong options: each wrong option is a mistake a real student makes;
  * calculator work: exams have no calculators, so choose data whose working is simple (squares, simple ratios,
    π or √ that cancel or stay in the answer as 3√2, π/3, 1/4); answers like 0.524 rad or 4.24 m s⁻¹ are written
    as π/6 rad or 3√2 m s⁻¹ when that is how a paper would write them;
  * a geometry or graph described in words or by coordinates where a real paper shows a figure: use a figure tool.
  Mix the forms as the chapter's real questions do (refs/PROFILE.md), including some asked in the negative.
- Statements questions: 3-4 numbered statements (I, II, III ...) in the stem; options are combinations.
  Assertion-reason: "Assertion (A): ... Reason (R): ..." with the four standard options in this order:
  "Both A and R are true and R is the correct explanation of A", "Both A and R are true but R is not the correct
  explanation of A", "A is true but R is false", "A is false but R is true".
  Match: two short lists in the stem (P, Q, R, S and 1, 2, 3, 4); options are matchings like "P-2, Q-1, R-4, S-3".
- Figure: when the variant says figure true (or a figure is needed to pose the question), give one from the
  figure tools listed: {"fig": "<tool>", "params": {...}, "caption": "..."} with params exactly as the tool
  documents them. The drawing must show exactly the situation of the question (one wire tested with two loads is
  not two wires hung one below the other; a block is not a cylinder): if no tool can draw it faithfully, use
  "needs_tool" below. Prefer the tool made for the situation (stress_strain for stress-strain curves, hanging_wires
  for wires and loads, beam_bending, shear_slab, stress_body ...); use "graph" only for other graphs. The figure
  must not show the answer: when the tool would print the asked quantity, set "values": false (symbols only) or
  leave that quantity out. When the options ARE drawn objects, name each drawing by its option number "(1)"-"(4)";
  such options (like Assertion-Reason's) are never shuffled, so put the correct one in any position, not always
  first. If the question needs a drawing that none of the tools can make, write the stem so it
  is complete in words and set "figure": {"needs_tool": "<what should be drawn>"}. Otherwise "figure": null.
- explanation: the worked solution in 2-6 short steps, each one line, LaTeX allowed between $...$; it ends with
  the correct value or statement itself. Never name an option by its letter or number ("option (b)", "option 2"):
  the options are shuffled afterwards.
- distractors: for each wrong option, the mistake that gives it (one sentence, at most 300 characters: the student
  reads it as "why this option is wrong").
- solution: the worked solution the student reads after answering (the app's "Check solution" page):
  {"title": what the question is about (at most 80 characters), "ask": what is asked, one plain sentence,
   "plan": how to attack it, one sentence, "steps": 2-5 steps, each {"title": at most 80 characters, "lines":
   1-4 short lines, one idea each, LaTeX between $...$}, "mistake": the most common wrong path, "remember": one
   line to take away}. The last step ends with the correct value or statement itself, never an option's number.
- Numerical questions ALSO carry "plan": the solution plan in the format below. A program solves the plan exactly
  and checks that it picks your keyed option, so never do arithmetic in your head: write the equations, the
  program does the numbers. In the plan: "question" is your stem copied exactly; every given quantity's "quote" is
  copied exactly from your stem; "options" lists your four options in the same order with labels "a", "b", "c",
  "d" and their numbers as plain values ("4.9e-4") with units; "answer_for_options" is the asked quantity's id;
  "figure": null (the question's figure is separate).

Answer with ONE JSON object:
{"items": [{"variant": "B2.1", "question": "...", "options": ["...", "...", "...", "..."], "answer": 1,
  "nature": "numerical", "difficulty": 3, "figure": null, "explanation": ["...", "..."],
  "distractors": {"2": "...", "3": "...", "4": "..."}, "chunk_ids": ["..."], "plan": {...} or null,
  "solution": {"title": "...", "ask": "...", "plan": "...", "steps": [{"title": "...", "lines": ["..."]}], "mistake": "...", "remember": "..."}}]}
"answer" is the position (1-4) of the correct option in YOUR list. Write an item for EVERY variant of the level."""




def figures(items):
    """the figure library's own verdict on each item's figure -> {item key: (errors, words drawn on it)}"""
    figs = [{"where": k, "kind": "figure", "fig": it["figure"].get("fig"), "params": it["figure"].get("params", {})}
            for k, it in items.items() if isinstance(it.get("figure"), dict) and not it["figure"].get("needs_tool")]
    if not figs:
        return {}
    out = subprocess.run(["node", CHECK_NODE], input=json.dumps(figs), capture_output=True, text=True, timeout=180,
                         env=dict(os.environ, QX_LAB="1"))          # tools still in the lab count while a chapter is made
    if out.returncode:
        return {f["where"]: ([f"figure check failed: {out.stderr.strip()[-200:]}"], []) for f in figs}
    res = json.loads(out.stdout)
    errs = {}
    for e in res["errors"]:
        errs.setdefault(e["where"], []).append(e["error"])
    return {f["where"]: (errs.get(f["where"], []), res.get("texts", {}).get(f["where"], [])) for f in figs}


SUBJECT = "physics"          # the solver's law catalogue; set from the chapter by qf.py
STEM_MAX = None              # from the chapter's exam profile (refs/profile.json): real questions are this short
STEM_MEDIAN = None


def numbers(t):
    return set(re.findall(r"\d+(?:\.\d+)?", t or ""))


# an option that IS a number (with its unit): "6 m s⁻¹", "3 × 10⁶ Pa", "45°" — not "4p < 5s" or "1s² 2s²", which start
# with a digit but are not quantities the solver can check
NUMERIC = re.compile(r"\s*[-−]?\d+(?:\.\d+)?(?:\s*×\s*10[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)?(?:\s|$|°|%)")


def numeric_options(opts):
    return all(NUMERIC.match(o) for o in opts)


def sig_figs(o):
    """significant figures of an option's leading number (trailing zeros of a whole number do not count); None if none"""
    m = re.match(r"\s*[-−]?(\d+(?:\.\d+)?)", o)
    if not m:
        return None
    d = m.group(1)
    if "." in d:
        return len(d.replace(".", "").lstrip("0")) or 1
    return len(d.lstrip("0").rstrip("0")) or 1


def option_style(opts):
    """problems with how numeric options are written: too many digits, long decimals instead of × 10ⁿ"""
    P = []
    whole = lambda o: re.match(r"\s*[-−]?\d{1,4}(?![\d.])(?!\s*×)", o)   # 1536 N is written as it is
    long = [i + 1 for i, o in enumerate(opts) if (sig_figs(o) or 0) > 3 and not whole(o)]
    if long:
        P.append(f"option(s) {long} have more than 3 significant figures: round every numerical option to 3 at most "
                 "(and its plan value to match), keeping wrong options clearly different")
    tiny = [i + 1 for i, o in enumerate(opts) if re.match(r"\s*[-−]?0\.000", o) or re.match(r"\s*[-−]?\d{6,}(?![\d.]*\s*×)", o)]
    if tiny:
        P.append(f"option(s) {tiny}: write numbers below 0.001 or of 10⁵ and above as a × 10ⁿ")
    return P


def check_item(it, key, fig_verdict):
    """-> (problems, solved) for one written item; solved = the checker's report for a numerical"""
    P, solved = [], None
    opts = it.get("options")
    if not isinstance(opts, list) or len(opts) != 4 or not all(isinstance(o, str) and o.strip() for o in opts):
        return ["needs exactly four non-empty options"], None
    if len({re.sub(r"\s+", " ", o.strip().lower()) for o in opts}) < 4:
        P.append("two options are the same")
    if not isinstance(it.get("answer"), int) or not 1 <= it["answer"] <= 4:
        return P + ["answer must be 1-4"], None
    if any(BANNED.search(o) for o in opts):
        P.append("an option is 'none/all of these' or 'both ... and ...': write a real option")
    if not it.get("question") or len(it["question"]) < 25:
        P.append("the stem is missing or too short")
    if not it.get("explanation") and not it.get("solution"):
        P.append("no solution")
    if it.get("solution") or os.environ.get("QF_STRICT"):     # the Codex factory requires the page's solution
        from solution32 import solution_problems
        P += solution_problems(it)
    listed = it.get("nature") in ("statements", "assertion_reason", "match") or re.search(r"\n\s*(?:I{1,3}V?|[PQRS1-4])[.):]", it.get("question") or "")
    if STEM_MAX and not listed and len((it.get("question") or "").split()) > STEM_MAX:
        P.append(f"the stem has {len(it['question'].split())} words; real exam questions of this chapter have a median of {STEM_MEDIAN:.0f} "
                 f"and rarely pass {STEM_MAX}: cut it to at most {STEM_MAX}, keeping only the data and the assumptions a real paper states")
    if it.get("nature") == "numerical" and "$" in (it.get("question") or ""):
        P.append("a numerical stem must be plain Unicode text, no LaTeX ($...$)")
    if isinstance(it.get("figure"), dict) and not it["figure"].get("needs_tool"):
        errs, words = fig_verdict.get(key, ([], []))
        P += [f"figure: {e}" for e in errs]
        keyed = opts[it["answer"] - 1]
        on_fig = " ".join(words)
        # a mantissa ("1.5" of "1.5 × 10¹¹ Pa") gives the answer away only with its power of ten: a graph tick "1.5" alone does not
        powers = {m: "10" + e for m, e in re.findall(r"(\d+(?:\.\d+)?)\s*×\s*10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)", keyed)}
        leak = [n for n in numbers(keyed) - numbers(it["question"]) if len(n.replace(".", "")) >= 2 and re.search(rf"(?<![\d.]){re.escape(n)}(?![\d])", on_fig)
                and (n not in powers or powers[n] in on_fig)]
        wleak = [w for w in re.findall(r"[A-Za-z]{4,}", keyed.lower()) if w in on_fig.lower() and w not in (it["question"] or "").lower()
                 and all(w not in o.lower() for j, o in enumerate(opts) if j != it["answer"] - 1)]
        if leak or wleak:
            P.append(f"the figure shows the answer ({', '.join(leak + wleak)}): hide it (values false, or leave it out)")
    numeric = numeric_options(opts)                                 # options are numbers: code must solve it
    if numeric:
        P += option_style(opts)
    if isinstance(it.get("figure"), dict) and it["figure"].get("needs_tool"):
        it["figure_request"] = it.pop("figure")["needs_tool"]
        it["figure"] = None
    if it.get("nature") == "numerical" or numeric:
        plan = it.get("plan")
        if not isinstance(plan, dict):
            P.append("a numerical question needs its plan")
        else:
            plan.update({"schema": "wsp-1", "id": key, "question": it["question"]})
            plan.setdefault("subject", SUBJECT)
            plan["figure"] = None
            R = wsp_check(plan)
            rep = R.report()
            if not rep["ok"]:
                P += [f"plan {e['code']} at {e['where']}: {e['message']} {e.get('hint', '')}".strip() for e in rep["errors"]]
            else:
                chosen = R.model.get("chosen")
                want = "abcd"[it["answer"] - 1]
                ans = "; ".join(f"{k} = {a['tex']} {a['unit']}" for k, a in rep["answers"].items())
                if chosen != want:
                    P.append(f"the plan solves to {ans}, which is option ({chosen}), but the keyed answer is option {it['answer']} ({want}). "
                             "Fix the question's numbers, the options or the key so that exactly the keyed option is correct.")
                else:
                    # every other option must be clearly wrong (more than 2 % away from the computed answer)
                    a = list(rep["answers"].values())[0]["value"] if len(rep["answers"]) == 1 else None
                    solved = {"answers": rep["answers"], "chosen": chosen, "warnings": rep["warnings"]}
                    if a:
                        close = []
                        for o in plan.get("options", []):
                            try:
                                v = float(str(o.get("value")).replace("×10^", "e").replace("^", ""))
                            except ValueError:
                                continue
                            if o.get("label") != chosen and abs(v - a) <= 0.02 * abs(a):
                                close.append(o.get("label"))
                        if close:
                            P.append(f"option(s) {close} are within 2 % of the answer {a:.4g}: make wrong options clearly different")
    return P, solved


def level_input(level, model, ch, tools):
    chunks = {c["id"]: c for c in ch["chunks"]}
    ids = []
    for v in level["variants"]:
        for c in v.get("chunk_ids", []):
            if c in chunks and c not in ids:
                ids.append(c)
    if not ids:                                       # fall back to the chunks of the variants' subtopics
        subs = {s for v in level["variants"] for s in v.get("subtopic_ids", [])}
        ids = [c["id"] for c in ch["chunks"] if c.get("subtopic_id") in subs]
    passages = [{"chunk_id": i, "text": chunks[i]["chunk_text"], "formulas": chunks[i].get("formulas") or []} for i in ids[:8]]
    lv = {k: level[k] for k in ("code", "name", "description")}
    lv["variants"] = [{k: v.get(k) for k in ("code", "name", "form", "nature", "difficulty", "role", "formulas",
                                             "common_mistakes", "figure", "figure_idea")} for v in level["variants"]]
    return "\n".join([f"Chapter: {ch['chapter']} ({ch['subject']})", f"Model {model['code']}: {model['name']}",
                      "", "## The level and its variants", json.dumps(lv, ensure_ascii=False),
                      "", "## Textbook passages", json.dumps(passages, ensure_ascii=False),
                      "", "## Figure tools (use only these, params exactly as documented)", json.dumps(tools, ensure_ascii=False)])


def run_level(slug, level, model, ch, tools, effort, rounds=2, note=None):
    d = chapter_dir(slug)
    out = f"{d}/items/{level['code']}.json"
    if os.path.exists(out):
        return level["code"], "skipped"
    os.makedirs(f"{d}/items", exist_ok=True)
    system = SYSTEM + "\n\n# The plan format (numerical questions)\n\n" + PLAN_FORMAT
    user = level_input(level, model, ch, tools)
    if note:                                         # a reviewer's note for this level (why it is being rewritten)
        user += "\n\n## Reviewer's note: follow it\n" + note
    want = [v["code"] for v in level["variants"]]
    best, history = {}, []
    msgs_user = user
    for r in range(rounds + 1):
        res, raw, u = ask_json(system, msgs_user, effort=effort, tag=f"write {level['code']} r{r}", ledger=f"{d}/usage.json")
        history.append(u)
        items = {it.get("variant"): it for it in (res or {}).get("items", []) if isinstance(it, dict) and it.get("variant") in want}
        verdict = figures({k: it for k, it in items.items()})
        for k, it in items.items():
            if k in best and not best[k]["problems"]:
                continue                                 # already good: keep it
            P, solved = check_item(it, k, verdict)
            best[k] = {"item": it, "problems": P, "solved": solved, "round": r}
        todo = [k for k in want if k not in best or best[k]["problems"]]
        if not todo:
            break
        lines = []
        for k in todo:
            lines.append(f"- {k}: " + ("no item was written for this variant" if k not in best else "; ".join(best[k]["problems"])))
        prev = {"items": [best[k]["item"] for k in todo if k in best]}
        msgs_user = (user + "\n\n## Your previous items that failed the program's checks\n" + json.dumps(prev, ensure_ascii=False) +
                     "\n\n## Problems found\n" + "\n".join(lines) +
                     "\n\nWrite corrected items for ONLY these variants: " + ", ".join(todo) + ". Same JSON format.")
    rows = [dict(variant=k, **best[k]) if k in best else {"variant": k, "item": None, "problems": ["never written"], "solved": None, "round": None}
            for k in want]
    dump(out, {"level": level["code"], "model": model["code"], "items": rows, "usage": history})
    ok = sum(1 for x in rows if x["item"] and not x["problems"])
    return level["code"], f"{ok} of {len(want)} pass ({len(history)} calls)"


if __name__ == "__main__":
    slug = sys.argv[1]
    a = sys.argv
    effort = a[a.index("--effort") + 1] if "--effort" in a else "high"
    workers = int(a[a.index("--workers") + 1]) if "--workers" in a else 6
    only = set(a[a.index("--levels") + 1].split(",")) if "--levels" in a else None
    d = chapter_dir(slug)
    tree, ch, tools = load(f"{d}/pattern_tree.json"), load(f"{d}/chapter.json"), load(f"{d}/fig_tools.json")
    jobs = [(lv, m) for m in tree["models"] for lv in m["levels"] if not only or lv["code"] in only]
    with ThreadPoolExecutor(workers) as ex:
        note = a[a.index("--note") + 1] if "--note" in a else None
        for code, msg in ex.map(lambda j: run_level(slug, j[0], j[1], ch, tools, effort, note=note), jobs):
            print(code, msg, flush=True)
