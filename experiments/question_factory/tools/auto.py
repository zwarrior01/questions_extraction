"""qf auto: one chapter end to end, with no API and nobody in the loop.

  ./qf.sh auto <slug> [--rounds 3] [--sets N]   run (or resume) the chapter until it is reviewed and clean;
                                       --sets N: N questions per variant (sets 2..N reuse the pattern map)
  ./qf.sh auto <slug> --next           only say what the next step would be
  ./qf.sh auto usage                   the 5-hour and weekly allowances of both plans

Codex (the ChatGPT plan, `codex exec`) writes the chapter, blind-solves it in a folder that holds no keys, and fixes
what is found. Gemini (the Google AI Pro plan, `agy`) reviews every new or changed question with its figure, in
place of the owner's ChatGPT paste. Between them this program runs the factory's own checks (check level, finalize,
blind check, render, export), commits and pushes every step to the chapter's branch, waits when a plan's 5-hour
allowance is nearly used, stops when a weekly one is, and writes chapters/<slug>/AUTO_REPORT.md.

Neither tool can bill an API: API keys are removed from their environment and Codex is held to the ChatGPT login.
Loading into Supabase stays the owner's step; new figure tools stay in the lab until Claude reviews and promotes
them; a question Codex and the reviewer keep disagreeing on is left for Claude and the owner (a "dispute").

The run has its own git worktree, ~/projects/qf_runs/<slug> (QF_RUNS), on the chapter's branch codex/qf-<slug>-<date>
(an existing one is reused and merged with claude/question-factory first). Every step is decided from the chapter's
files, so running it again resumes where it stopped.
"""
import csv
import datetime as dt
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import REPO, dump, load      # noqa: E402

RUNS = os.environ.get("QF_RUNS", os.path.expanduser("~/projects/qf_runs"))
BASE = os.environ.get("QF_BASE", "claude/question-factory")
CODEX_MODEL = os.environ.get("QF_CODEX_MODEL", "gpt-6.1-sol")
CODEX_EFFORT = os.environ.get("QF_CODEX_EFFORT", "high")
# who does what: the strongest settings write; fixes are targeted edits; the blind solver is a different model, so its
# check is independent of the writer's habits
def _role(name, model, effort):
    e = name.upper().replace("-", "_")
    return os.environ.get(f"QF_{e}_MODEL", model), os.environ.get(f"QF_{e}_EFFORT", effort)


# model and effort per kind of work (override any with QF_<ROLE>_MODEL / QF_<ROLE>_EFFORT). The writing sessions use
# 85-90 % of Codex's tokens. Per 5-hour window the plan gives roughly Sol 15-160 messages, Terra 35-285, Luna 350-3000:
# Sol only where the work is designed or judged, Terra where it follows a finished plan, Luna for checking.
ROLES = {"make": _role("make", CODEX_MODEL, CODEX_EFFORT),          # designs the pattern map and writes set 1
         "make-extend": _role("extend", CODEX_MODEL, "high"),       # designs new variants for uncovered exam questions
         "more": _role("more", "gpt-6.1-terra", "high"),           # a new set on a finished map, with the benchmark lessons
         "fix": _role("fix", "gpt-6.1-terra", "medium"),           # corrects what Gemini's review flagged
         "fix-realism": _role("fix_realism", CODEX_MODEL, "high"),  # rewrites low-realism questions in exam style (few)
         "blind": _role("blind", "gpt-6-luna", "high")}            # solves the questions blind, a check (numericals also go through the checker)
# when a cheaper model does not deliver on a chapter, that kind of work moves up for the rest of the chapter
ESCALATE = {"more": (CODEX_MODEL, "high"), "fix": (CODEX_MODEL, "medium"), "blind": ("gpt-6.1-terra", "medium")}
ESC = set()         # kinds of work moved up in the chapter being run (state.json "escalated")
GEMINI_MODEL = os.environ.get("QF_GEMINI_MODEL", "gemini-3.8-flash-high")       # the review: is each question correct
GEMINI_JUDGE = os.environ.get("QF_GEMINI_JUDGE", "gemini-3.8-flash-high")       # realism 1-5 against real questions: kept on
#                                     one setting, so scores stay comparable across sets and chapters (the escalation uses them)
GEMINI_SPOT = os.environ.get("QF_GEMINI_SPOT", "gemini-3.8-flash-medium")       # the blind test: real or generated?
GEMINI_LIGHT = os.environ.get("QF_GEMINI_LIGHT", "gemini-3.8-flash-low")        # sorting real questions into the map
PARALLEL = int(os.environ.get("QF_PARALLEL", "4"))                                # Gemini calls at once
FIVE_H_MAX = 85                          # % of a 5-hour allowance used: wait for its reset
# % of the weekly allowance at which a run stops. Codex runs to the end: the owner resets its allowance when it is used up
WEEK_MAX = {"codex": int(os.environ.get("QF_CODEX_WEEK_MAX", "99")), "gemini": int(os.environ.get("QF_GEMINI_WEEK_MAX", "90"))}
BATCH = 6                                # questions per Gemini call
NOKEYS = ("OPENAI_API_KEY", "OPENAI_BASE_URL", "GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_GENAI_USE_VERTEXAI",
          "GOOGLE_APPLICATION_CREDENTIALS", "ANTHROPIC_API_KEY")
OWN = ["experiments/question_factory/chapters/{slug}", "frontend/notes/figures-lab.js", "experiments/figkit/briefs",
       "experiments/figkit/reviews"]     # what a run may change (CODEX_FACTORY.md, Rules)


class Stop(Exception):
    pass


def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


def when(ts):
    return dt.datetime.fromtimestamp(ts).strftime("%a %d %b %H:%M") if ts else "?"


LOG = None
CUR_SLUG = ""
SPENT = []          # one entry per Codex session or Gemini call: minutes, tokens, allowances after it


def spend(tool, tag, t0, tokens):
    u = codex_usage() if tool == "codex" else agy_usage()
    SPENT.append({"time": now(), "tool": tool, "tag": tag, "minutes": round((time.time() - t0) / 60, 1), "tokens": tokens,
                  "5h_used": u["5h"][0] if u and "5h" in u else None, "week_used": u["week"][0] if u and "week" in u else None})


def codex_tokens(events):
    """input / cached / output tokens of a codex exec run, from its --json events"""
    tot = {"input": 0, "cached": 0, "output": 0}
    for line in open(events, errors="ignore"):
        if '"usage"' not in line:
            continue
        try:
            j = json.loads(line)
        except ValueError:
            continue
        if j.get("type") == "turn.completed" and isinstance(j.get("usage"), dict):
            u = j["usage"]
            tot["input"] += u.get("input_tokens", 0)
            tot["cached"] += u.get("cached_input_tokens", 0)
            tot["output"] += u.get("output_tokens", 0)
    return tot


def log(msg):
    line = f"[{now()}] {msg}"
    print(line, flush=True)
    if LOG:
        with open(LOG, "a") as fh:
            fh.write(line + "\n")


def clean_env():
    return {k: v for k, v in os.environ.items() if k not in NOKEYS}


def sh(cmd, cwd, timeout=None, check=False):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if check and p.returncode:
        raise Stop(f"`{' '.join(cmd)}` failed: {(p.stderr or p.stdout).strip()[-600:]}")
    return p


def git(args, cwd, check=True):
    return sh(["git"] + args, cwd, check=check).stdout.strip()


def fingerprint(question, options, answer):          # as export_intake.fingerprint
    return hashlib.sha256(json.dumps([question.strip(), [o.strip() for o in options], int(answer)], ensure_ascii=False).encode()).hexdigest()[:16]


def tg(x):
    """a question's own name: its variant, or <variant>-s<k> in a later set (bank entries and export rows alike)"""
    return x.get("tag") or x.get("variant")


def rows(path):
    return list(csv.DictReader(open(path, newline="", encoding="utf-8-sig"))) if os.path.exists(path) else []


def whole(item):
    """a question with everything a fix may change: explanation, reasons, solution, figure"""
    return hashlib.sha256(json.dumps({k: item.get(k) for k in ("question", "options", "answer", "distractors", "explanation",
                                                                "solution", "figure")}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def row_print(r):
    try:
        return fingerprint(r["question"], [r.get(f"option_{i}", "") for i in range(1, 5)], r["answer"])
    except (KeyError, ValueError):
        return None


# ---------------------------------------------------------------- the two plans' allowances
def _find(o, key):
    if isinstance(o, dict):
        if key in o:
            return o[key]
        for v in o.values():
            r = _find(v, key)
            if r is not None:
                return r
    elif isinstance(o, list):
        for v in o:
            r = _find(v, key)
            if r is not None:
                return r
    return None


def codex_usage():
    """{"5h": (used %, reset time), "week": (...)} from the newest session Codex wrote (a window already reset counts 0)"""
    files = sorted(glob.glob(os.path.expanduser("~/.codex/sessions/**/*.jsonl"), recursive=True), key=os.path.getmtime)[-4:]
    rl = None
    for f in files:
        for line in open(f, errors="ignore"):
            if '"rate_limits"' in line:
                try:
                    r = _find(json.loads(line), "rate_limits")
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("primary"):
                    rl = r
    if not rl:
        return None
    out = {}
    for k, name in (("primary", "5h"), ("secondary", "week")):
        w = rl.get(k) or {}
        reset = w.get("resets_at") or 0
        out[name] = (w.get("used_percent", 0) if reset > time.time() else 0, reset)
    return out


def agy_usage():
    """the Gemini models' allowance, from `agy -p /usage` (Gemini and the Claude/GPT models are counted apart)"""
    try:
        p = subprocess.run(["agy", "-p", "/usage"], capture_output=True, text=True, timeout=90, env=clean_env(), cwd=RUNS)
    except (OSError, subprocess.TimeoutExpired):
        return None
    out = {}
    for line in p.stdout.splitlines():
        m = re.match(r"Gemini Models\s+(Five Hour|Weekly) Limit Remaining\s+(\d+)%\s+(\S+)", line)
        if m:
            reset = dt.datetime.fromisoformat(m.group(3).replace("Z", "+00:00")).timestamp()
            out["5h" if m.group(1) == "Five Hour" else "week"] = (100 - int(m.group(2)), reset)
    return out or None


def usage_line():
    c, g = codex_usage(), agy_usage()
    f = lambda u, k: f"{u[k][0]:.0f}% (resets {when(u[k][1])})" if u and k in u else "?"
    return f"Codex 5h {f(c, '5h')}, week {f(c, 'week')}; Gemini 5h {f(g, '5h')}, week {f(g, 'week')}"


def gate(tool):
    """wait while the plan's 5-hour allowance is nearly used; stop when its weekly one is"""
    while True:
        u = codex_usage() if tool == "codex" else agy_usage()
        if not u or "week" not in u:
            return
        if u["week"][0] >= WEEK_MAX.get(tool, 90):
            raise Stop(f"{tool}: the weekly allowance is {u['week'][0]:.0f}% used (resets {when(u['week'][1])}); run again after that")
        if u["5h"][0] < FIVE_H_MAX:
            return
        log(f"{tool}: the 5-hour allowance is {u['5h'][0]:.0f}% used; waiting until {when(u['5h'][1])}")
        time.sleep(max(120, u["5h"][1] - time.time() + 120))


# ---------------------------------------------------------------- the agents
def codex(prompt, cwd, tag, logdir, hours):
    gate("codex")
    kind = tag if tag in ROLES else tag.split("-")[0]
    model, effort = ESCALATE[kind] if kind in ESC and kind in ESCALATE else ROLES.get(kind, (CODEX_MODEL, CODEX_EFFORT))
    stamp = dt.datetime.now().strftime("%m%d-%H%M")
    events, last = f"{logdir}/{stamp}-{tag}.jsonl", f"{logdir}/{stamp}-{tag}.last.md"
    cmd = ["codex", "exec", "--skip-git-repo-check", "-C", cwd, "-s", "workspace-write",
           "-c", "sandbox_workspace_write.network_access=true", "-c", 'forced_login_method="chatgpt"',
           "-m", model, "-c", f'model_reasoning_effort="{effort}"', "-c", 'web_search="live"',
           "--json", "-o", last, "-"]
    for attempt in (1, 2):
        log(f"codex {tag}: started ({model}, {effort}); events in {events}")
        t0 = time.time()
        with open(events, "a") as fh:
            try:
                p = subprocess.run(cmd, input=prompt, stdout=fh, stderr=subprocess.STDOUT, text=True, timeout=hours * 3600, env=clean_env())
                rc = p.returncode
            except subprocess.TimeoutExpired:
                rc = "timeout"
        msg = open(last).read().strip() if os.path.exists(last) else ""
        spend("codex", f"{tag} [{model} {effort}]", t0, codex_tokens(events))
        if rc == 0:
            log(f"codex {tag}: finished. " + msg[:400].replace("\n", " "))
            return msg
        tail = open(events, errors="ignore").read()[-3000:]
        if "bwrap" in tail and ("uid map" in tail or "Permission denied" in tail):
            raise Stop("Codex's sandbox (bubblewrap) cannot start on this server: AppArmor blocks it. The owner's one-time fix is in "
                       "experiments/question_factory/README.md (Automatic runs).")
        if attempt == 1 and re.search(r"usage limit|rate limit|too many requests", tail, re.I):
            log(f"codex {tag}: stopped by the plan's limit; waiting, then trying again")
            time.sleep(300)
            gate("codex")
            continue
        raise Stop(f"codex {tag} ended with {rc}: {tail[-500:]}")
    raise Stop(f"codex {tag}: stopped twice by the plan's limit")


REVIEW_SCHEMA = {"type": "object", "required": ["rows"], "properties": {"rows": {"type": "array", "items": {
    "type": "object", "required": ["id", "my_answer", "verdict", "feedback", "figure_feedback"],
    "properties": {"id": {"type": "string"}, "my_answer": {"type": "integer"},
                   "verdict": {"type": "string", "enum": ["ok", "fix", "drop"]},
                   "feedback": {"type": "string"}, "figure_feedback": {"type": "string"}}}}}}

REVIEW_TASK = """You are a senior {subject} teacher checking practice multiple-choice questions (Class 11-12: CBSE, JEE Main,
NEET) before students see them. Do not run commands and do not edit files. A question with a figure names its image in
"figure": open it from {folder} with your file-reading tool and look at it.

For EVERY question below:
1. Solve it yourself first, without looking at "answer", and put your option (1-4) in my_answer.
2. Check that:
   - the question is correct, complete and unambiguous: every number and every assumption it needs is stated;
   - exactly one option is correct, and it is "answer";
   - each wrong option is wrong for a real reason ("wrong_options" says which mistake gives it);
   - the explanation is correct and leads to the answer;
   - numbers are written as a textbook would (at most 3 significant figures; × 10ⁿ for very large or small values);
   - the figure shows the question's situation, agrees with the text, is readable and does not give the answer away;
   - it reads as an original question, not one copied from a book or a coaching site.
3. verdict: "ok" when nothing a student or a teacher would object to; "fix" for a real problem; "drop" when the
   question is not worth fixing. A style preference that changes neither correctness nor clarity is not a fix.
4. feedback: for fix or drop, exactly what is wrong and how to fix it (values, wording); for ok, empty or one short note.
   figure_feedback: only when the figure is wrong or unclear: what to change.

Questions (JSON):
{questions}
"""


def gemini_review(batch, subject, folder, logdir):
    """one call for a few questions -> {id: {verdict, feedback, figure_feedback, my_answer}}"""
    gate("gemini")
    schema = os.path.join(folder, "schema.json")
    dump(schema, REVIEW_SCHEMA)
    prompt = REVIEW_TASK.format(subject=subject, folder=folder, questions=json.dumps(batch, ensure_ascii=False, indent=1))
    settings = json.dumps({"permissions": {"allow": [f"read_file({folder})"]}})
    want = {q["id"] for q in batch}
    for attempt in (1, 2):
        t0 = time.time()
        try:
            p = subprocess.run(["agy", "--model", GEMINI_MODEL, "--settings", settings, "--output-format", "json", "--json-schema", schema,
                                "-p", prompt], capture_output=True, text=True, timeout=900, cwd=folder, env=clean_env())
            out = p.stdout
        except subprocess.TimeoutExpired:
            out = ""
        with open(f"{logdir}/gemini.jsonl", "a") as fh:
            fh.write(json.dumps({"time": now(), "ids": sorted(want), "out": out[-20000:]}, ensure_ascii=False) + "\n")
        res, tok = None, {}
        for line in out.splitlines()[::-1]:
            if line.startswith("{"):
                try:
                    j = json.loads(line)
                    res, tok = (j.get("structured_output") or {}).get("rows"), j.get("usage") or {}
                    break
                except ValueError:
                    continue
        spend("gemini", f"review {len(want)}", t0, {"input": tok.get("input_tokens", 0), "cached": tok.get("cache_read_tokens", 0),
                                                     "output": tok.get("output_tokens", 0) + tok.get("thinking_tokens", 0)})
        got = {r["id"]: r for r in res or [] if isinstance(r, dict) and r.get("id") in want}
        if set(got) == want:
            return got
        log(f"gemini: answered {len(got)} of {len(want)} questions (attempt {attempt})")
    return got


# ---------------------------------------------------------------- the chapter's branch and worktree
def branch_for(slug):
    git(["fetch", "-q", "origin"], REPO)
    heads = git(["for-each-ref", "--sort=-committerdate", "--format=%(refname:short)", f"refs/remotes/origin/codex/qf-{slug}-20*"], REPO).split()
    return (heads[0].split("/", 1)[1], True) if heads else (f"codex/qf-{slug}-{dt.date.today().isoformat()}", False)


def worktree(slug):
    wt = os.path.join(RUNS, slug)
    if os.path.exists(wt):
        br = git(["rev-parse", "--abbrev-ref", "HEAD"], wt)
        git(["fetch", "-q", "origin"], wt)
        if git(["ls-remote", "--heads", "origin", br], wt):
            sh(["git", "merge", "-q", "--ff-only", f"origin/{br}"], wt)
    else:
        br, remote = branch_for(slug)
        os.makedirs(RUNS, exist_ok=True)
        if remote:
            git(["worktree", "add", "-q", "-B", br, wt, f"origin/{br}"], REPO)
        else:
            git(["worktree", "add", "-q", "-b", br, wt, f"origin/{BASE}"], REPO)
    m = sh(["git", "merge", "-q", "--no-edit", f"origin/{BASE}"], wt)
    if m.returncode:
        sh(["git", "merge", "--abort"], wt)
        raise Stop(f"the branch {br} does not merge cleanly with {BASE}: {(m.stdout + m.stderr).strip()[-400:]}")
    return wt, br


def keep_to_own_area(wt, slug, logdir):
    """a session may change only the chapter, the lab's tools and figkit's briefs/reviews: anything else is undone"""
    own = [p.format(slug=slug) for p in OWN]
    stray = []
    for line in sh(["git", "status", "--porcelain"], wt).stdout.splitlines():   # not stripped: the first column matters
        path = line[3:].split(" -> ")[-1].strip('"')
        if not any(path == o or path.startswith(o.rstrip("/") + "/") for o in own):
            stray.append((line[:2], path))
    if stray:
        with open(f"{logdir}/stray.diff", "a") as fh:
            fh.write(git(["diff", "--", *[p for _, p in stray]], wt, check=False) + "\n")
        for st, p in stray:
            if st.strip() != "??":
                sh(["git", "checkout", "--", p], wt)
        log("outside the run's area (undone; untracked files left, diff in stray.diff): " + ", ".join(p for _, p in stray))
    return stray


def commit(wt, br, slug, msg):
    paths = [p.format(slug=slug) for p in OWN if os.path.exists(os.path.join(wt, p.format(slug=slug)))]
    sh(["git", "add", "-A", "--", *paths], wt, check=True)
    if git(["diff", "--cached", "--name-only"], wt):
        git(["commit", "-q", "-m", f"qf auto ({slug}): {msg}"], wt)
    p = sh(["git", "push", "-q", "-u", "origin", br], wt)
    if p.returncode:
        log(f"push failed (the next step tries again): {p.stderr.strip()[-200:]}")


# ---------------------------------------------------------------- where the chapter is
class Chapter:
    def __init__(self, wt, slug):
        self.wt, self.slug = wt, slug
        self.F = os.path.join(wt, "experiments", "question_factory")
        self.d = os.path.join(self.F, "chapters", slug)
        self.auto = os.path.join(self.d, "auto")

    def qf(self, *args, timeout=3600):
        p = sh(["./qf.sh", *args], self.F, timeout=timeout)
        return p.returncode, (p.stdout + p.stderr).strip()

    def status(self):
        rc, out = self.qf("status", self.slug)
        try:
            return json.loads(out.split("\nnext:")[0][out.index("{"):])
        except ValueError:
            return {}

    def bank(self):
        return load(f"{self.d}/bank.json") or []

    def chapter(self):
        return load(f"{self.d}/chapter.json") or load(os.path.join(self.F, "db", "chapters", self.slug + ".json")) or {}

    def written(self):
        """map passes, every level passes, no drawing waits, and the bank is current and clean (the program's own runs)"""
        s = self.status()
        waiting1 = s.get("figs_waiting", 0) - sum(x.get("figs_waiting", 0) for x in (s.get("sets") or {}).values())
        if not (s.get("started") and s.get("map") and s.get("levels_total") and s["levels_pass"] == s["levels_total"] == s["levels"]
                and not waiting1):
            return False, s
        return self.finalize() == 0, s

    def recheck(self):
        rc, out = self.qf("check", "level", self.slug, "all", timeout=7200)
        return rc == 0, out

    def finalize(self):
        rc, out = self.qf("finalize", self.slug, timeout=3600)
        m = re.search(r"(\d+) items; (\d+) fail", out)
        return int(m.group(2)) if m else 999

    def export_current(self):
        prints = load(f"{self.d}/export/fingerprints.json") or {}
        bank = self.bank()
        exported = load(f"{self.auto}/exported_whole.json")       # explanations, reasons and solutions as last exported
        return bool(bank) and os.path.exists(f"{self.d}/export/questions.csv") and \
            prints == {b["id"]: fingerprint(b["item"]["question"], b["item"]["options"], b["item"]["answer"]) for b in bank} and \
            (exported is None or exported == {b["id"]: whole(b["item"]) for b in bank})

    def verified(self):
        """the review as it stands: {id: row} of export/questions.verified.csv whose question is unchanged since"""
        prints = load(f"{self.d}/export/fingerprints.json") or {}
        return {r["id"]: r for r in rows(f"{self.d}/export/questions.verified.csv")
                if (r.get("verdict") or "").strip() and prints.get(r["id"]) == row_print(r)}

    def to_review(self):
        v = self.verified()
        return [r for r in rows(f"{self.d}/export/questions.csv") if r["id"] not in v and (r.get("verdict") or "").strip().lower() != "ok"]

    def to_fix(self):
        return [r for r in self.verified().values() if r["verdict"].strip().lower() in ("fix", "drop")]

    def lab_tools(self):
        return sorted({r["figure_tool"].split(" ")[0] for r in rows(f"{self.d}/export/questions.csv") if "waiting for review" in (r.get("figure_tool") or "")})


# ---------------------------------------------------------------- the steps
MAKE = """You are making the chapter `{slug}` of the question factory in this repository, unattended: never stop to ask a
question; decide, and write the decision in NOTES.md. Do not run git (no commit, no push): the program that started you
commits each step and handles the branch. Ignore "commit" and "push" wherever the handbooks say them.

1. Read `experiments/question_factory/CODEX_FACTORY.md` completely, then `experiments/figkit/FIGKIT.md`.
2. From `experiments/question_factory/`, `./qf.sh status {slug}` says where the chapter is. Do steps 1-6 of
   CODEX_FACTORY.md from there (the slug is `{slug}`). Step 2: after `./qf.sh start`, `chapters/{slug}/refs/` usually
   already holds the owner's reference questions (PYQ sheets with the owner's own models, and Aakash) and PROFILE.md:
   build the map on them, place each in a variant, and match their style and difficulty mix. Search the web only for
   kinds of question they lack. If the chapter has no textbook passages, write from the syllabus, the references and
   standard NCERT content of the class, and say so in NOTES.md.
3. You are done when `./qf.sh check level {slug} all` passes, `./qf.sh figures {slug}` says 0 questions wait, and
   `./qf.sh finalize {slug}` reports 0 fail. Do not run the blind pack, render or export: the program does them.
4. Write `experiments/question_factory/chapters/{slug}/NOTES.md`: what you did, anything you are unsure of, factory issues.
{again}"""

FIX = """You are fixing questions of the chapter `{slug}` of the question factory, unattended: never stop to ask. Do not run
git: the program that started you commits. Read `experiments/question_factory/CODEX_FACTORY.md` (its rules apply).

Questions to fix ({why}):
{items}

Each line names the question, the drafts file that holds it (in `experiments/question_factory/chapters/{slug}/drafts/`)
and its variant: edit that variant's item in that file. Rewrite the question, options, key, figure or solution as
needed; a numerical's plan changes with its numbers. "drop" means: write a new question of the same variant.
If you are certain a point is wrong (the question is right as it is), leave that question unchanged and add
{{"<question>": "<why the question is right>"}} to `experiments/question_factory/chapters/{slug}/auto/disputes.json`
(create it if needed; keep earlier entries).
Then, from `experiments/question_factory/`: `./qf.sh check level {slug} <level> [--set k]` (as each line says) for every
file you changed until it passes, and `./qf.sh finalize {slug}` (0 fail). Do not run the blind pack, render or export. Add a short entry to
`chapters/{slug}/NOTES.md`."""

BLIND = """# Blind solve: {n} questions

You are a careful teacher solving {n} multiple-choice questions you have never seen. Everything you need is in this
folder: `pack.json` (the questions; a figure is given as the data it is drawn from) and `SOLVER_PROMPT.md`. Do not
look for these questions anywhere else on this computer (other folders hold the keys). Work unattended: never ask.

Write `answers.json` here: one entry per question id.
- "numeric": true (the options are numbers): {{"plan": {{...}}}}, a solution plan in the format of `SOLVER_PROMPT.md`
  (read it first). Never calculate: the program solves your plan and picks the option. Copy the question text exactly
  into the plan's "question"; "options" lists the four options with labels "a"-"d" in order.
- otherwise: {{"answer": <1-4>, "reason": "<one sentence>", "doubt": "<empty, or what is ambiguous or wrong>"}}

Check your plans with `{py} check_plans.py`: it says, for each numeric question, whether your plan solves and which
option it picks (it does not know the keys). Fix every plan that does not solve. Then stop.
"""

CHECK_PLANS = """import json, sys
sys.path.insert(0, {tools!r})
from generate import wsp_check
pack = json.load(open("pack.json"))
ans = json.load(open("answers.json"))
for p in pack:
    a = ans.get(p["id"])
    if not a:
        print(p["id"], "no answer yet")
    elif p["numeric"]:
        plan = dict(a.get("plan") or {{}}, question=p["question"], id=p["id"], schema="wsp-1")
        plan.setdefault("subject", {subject!r})
        plan["figure"] = None
        R = wsp_check(plan)
        rep = R.report()
        if not rep["ok"]:
            print(p["id"], "does not solve:", "; ".join(e["code"] + " at " + e["where"] + ": " + e["message"] + " " + e.get("hint", "") for e in rep["errors"]))
        else:
            print(p["id"], "solves to option", R.model.get("chosen"))
    else:
        print(p["id"], "answer", a.get("answer"))
"""


def step_blind(ch, logdir):
    rc, out = ch.qf("blind", "pack", ch.slug)
    pack = load(f"{ch.d}/blind/pack.json") or []
    if "already has an agreeing" in out or not pack:
        return "nothing to solve"
    room = os.path.join(RUNS, ch.slug + ".blind")             # a folder with no keys in it
    shutil.rmtree(room, ignore_errors=True)
    os.makedirs(room)
    shutil.copy2(f"{ch.d}/blind/pack.json", room)
    shutil.copy2(os.path.join(ch.wt, "experiments", "wordless", "prompt", "SOLVER_PROMPT.md"), room)
    py = os.path.join(ch.F, ".venv", "bin", "python")
    open(f"{room}/check_plans.py", "w").write(CHECK_PLANS.format(tools=os.path.join(ch.F, "tools"), subject=(ch.chapter().get("subject") or "physics").lower()))
    open(f"{room}/BLIND.md", "w").write(BLIND.format(n=len(pack), py=py))
    dump(f"{room}/answers.json", {})
    codex("Read BLIND.md in this folder and do exactly what it says.", room, "blind", logdir, hours=3)
    ans = load(f"{room}/answers.json") or {}
    dump(f"{ch.d}/blind/answers.json", ans)
    rc, out = ch.qf("blind", "check", ch.slug)
    m = re.search(r"(\d+) agree, (\d+) disagree, (\d+) not answered", out)
    return (f"{m.group(1)} agree, {m.group(2)} disagree, {m.group(3)} not answered" if m else out[-300:])


def step_review(ch, todo, logdir):
    ex = os.path.join(ch.d, "export")
    folder = os.path.join(RUNS, ch.slug + ".review")
    shutil.rmtree(folder, ignore_errors=True)
    os.makedirs(folder)
    qs = []
    for r in todo:
        fig = None
        if r.get("figure_png") and os.path.exists(os.path.join(ex, r["figure_png"])):
            fig = os.path.basename(r["figure_png"])
            shutil.copy2(os.path.join(ex, r["figure_png"]), os.path.join(folder, fig))
        qs.append({"id": r["id"], "variant": tg(r), "variant_name": r.get("variant_name", ""), "question": r["question"],
                   "options": {str(i): r[f"option_{i}"] for i in range(1, 5)}, "answer": r["answer"],
                   "explanation": r.get("explanation", ""), "checked_working": r.get("checked_working", ""),
                   "wrong_options": r.get("wrong_options", ""), "figure": fig})
    subject = ch.chapter().get("subject", "physics")
    got = {}
    for i in range(0, len(qs), BATCH):
        got.update(gemini_review(qs[i:i + BATCH], subject, folder, logdir))
    # the review file: every exported row, with this review's verdicts and the earlier unchanged ones
    prev = ch.verified()
    allrows = rows(f"{ex}/questions.csv")
    for r in allrows:
        g = got.get(r["id"])
        if g:
            fb = g["feedback"].strip()
            v = g["verdict"]
            if str(g.get("my_answer")) != str(r["answer"]).strip() and v == "ok":
                v, fb = "fix", (f"The reviewer's own solution gave option {g.get('my_answer')}, not the key. Check the question; if the key "
                                f"is right, make the question clear enough that no careful solver gets another option. " + fb).strip()
            r["verdict"], r["feedback"], r["figure_feedback"] = v, fb, g["figure_feedback"].strip()
        elif r["id"] in prev:
            for k in ("verdict", "feedback", "figure_feedback"):
                r[k] = prev[r["id"]].get(k, "")
    with open(f"{ex}/questions.verified.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(allrows[0]))
        w.writeheader()
        w.writerows(allrows)
    n = {k: sum(1 for g in got.values() if g["verdict"] == k) for k in ("ok", "fix", "drop")}
    return f"Gemini reviewed {len(got)} of {len(todo)}: {n['ok']} ok, {n['fix']} fix, {n['drop']} drop"


def step_fix(ch, items, why, logdir, tag="fix"):
    where = {tg(b): (b["level"], b.get("set", 1), b["variant"]) for b in ch.bank()}
    def line(t, fb):
        L, k, v = where.get(t, (t.rsplit(".", 1)[0], 1, t))
        f, chk = (f"{L}.json", "") if k == 1 else (f"{L}-s{k}.json", f" --set {k}")
        return f"- {t} (drafts/{f}, variant {v}; check with `./qf.sh check level {ch.slug} {L}{chk}`): {fb}"
    codex(FIX.format(slug=ch.slug, why=why, items="\n".join(line(t, fb) for t, fb in items)), ch.wt, tag, logdir, hours=4)


MORE = """You are adding set {k} to the chapter `{slug}` of the question factory, unattended: never stop to ask; decide, and
write the decision in NOTES.md. Do not run git: the program that started you commits.
The chapter already has its pattern map and the questions of sets 1-{prev}. A new set gives every variant ONE MORE question,
of the same form, difficulty and role, but a different situation, different numbers and different mistakes, so a
student who solved the earlier sets still learns from it. Do not change the map or any earlier set.

1. Read `experiments/question_factory/CODEX_FACTORY.md` (its rules apply) and, if a figure tool is missing,
   `experiments/figkit/FIGKIT.md`. No new web search is needed: the references were used to build the map.
2. From `experiments/question_factory/`, for EVERY level L of `chapters/{slug}/pattern_tree.json`:
   `./qf.sh prompt level {slug} L --set {k}`, read `chapters/{slug}/prompts/level_L-s{k}.md` (it lists the earlier
   questions of each variant), write `chapters/{slug}/drafts/L-s{k}.json`, then `./qf.sh check level {slug} L --set {k}`
   until it passes. The check also refuses a question too close to an earlier one.
3. `./qf.sh figures {slug}` must say 0 questions wait (reuse a tool, or make one with figkit), then
   `./qf.sh finalize {slug}` must report 0 fail. Do not run the blind pack, render or export.
4. Add a short entry for set {k} to `chapters/{slug}/NOTES.md`.
{again}"""


EXTEND = """You are extending the pattern map of the chapter `{slug}` of the question factory, unattended: never stop to
ask; decide, and write the decision in NOTES.md. Do not run git: the program that started you commits.

Real exam questions of this chapter (the owner's PYQs and Aakash, in `chapters/{slug}/refs/`) were sorted into the map's
variants. These kinds of question have NO variant ({n} questions):
{kinds}

1. Read `experiments/question_factory/CODEX_FACTORY.md` (its rules apply).
2. Group these kinds into new variants, each a real kind of exam question of this chapter (skip the unreadable ones and
   kinds that belong to another chapter). Add them to `chapters/{slug}/pattern_tree.json`: into an existing model and
   level where they fit (next free variant code), or as a new level of a fitting model (next free level code). Never
   change, renumber or remove an existing model, level or variant: questions of them are already in use. Give each new
   variant "extension": "exam" and, where the textbook passages do not cover it, a note "beyond the textbook passages"
   in its description. Then `./qf.sh check map {slug}` until 0 problems.
3. For each new variant write its question (set 1) by adding an item to that level's `drafts/<L>.json` (keep the
   existing items as they are), then `./qf.sh check level {slug} <L>` until it passes. Use standard NCERT/exam physics,
   chemistry or biology for these; keep the exam style of refs/PROFILE.md.
4. `./qf.sh figures {slug}` must say 0 wait, and `./qf.sh finalize {slug}` 0 fail. Do not run the blind pack, render or
   export. Add an entry to NOTES.md: the new variants and why.
"""


def set_written(ch, k):
    s = ch.status()
    st = (s.get("sets") or {}).get(str(k)) or (s.get("sets") or {}).get(k) or {}
    return bool(st) and st.get("levels") == st.get("levels_pass") == s.get("levels_total") and not st.get("figs_waiting")


def decide(ch, st):
    """the next step, from the chapter's files"""
    ok, s = ch.written()
    if not ok:
        return "make", s
    bank = ch.bank()
    fresh = [b for b in bank if not b.get("blind")]
    if fresh:
        return "blind", [tg(b) for b in fresh]
    disputed = st.setdefault("disputed", {})
    dis = [b for b in bank if not b["blind"].get("agrees") and tg(b) not in disputed and tg(b) not in st.get("resolved", {})]
    if dis:
        return "fix-blind", dis
    if not ch.export_current():
        return "export", None
    todo = ch.to_review()
    if todo:
        return "review", todo
    fix = [r for r in ch.to_fix() if tg(r) not in disputed]
    if fix:
        return "fix-review", fix
    from common import refs_library
    lib = refs_library(ch.slug)
    bench = load(f"{ch.auto}/benchmark.json") or {}
    judged = {r["id"] for r in bench.get("judge", [])}
    if lib and any(tg(b) not in judged for b in ch.bank()):
        return "benchmark", lib
    cov = load(f"{ch.auto}/coverage_refs.json") or []
    none = [r for r in cov if r.get("fit") == "none" and not re.search(r"corrupt|unreadable|garbled", r.get("kind", ""), re.I)]
    if lib and cov and not st.get("extended") and len(none) >= max(5, 0.08 * len(cov)):
        return "extend", none
    done_sets = set(st.get("realism_sets", [1] if st.get("realism_rounds") else []))
    low = [r for r in bench.get("judge", []) if r.get("realism", 5) <= 2 and r["id"] not in st.get("realism_fixed", [])
           and set_of(r["id"]) not in done_sets]
    if low:
        return "fix-realism", low
    # more questions for the same map, one set at a time, after the earlier ones are reviewed and benchmarked, so a
    # new set is written with what the benchmark found
    for k in range(2, st.get("sets_wanted", 1) + 1):
        if not set_written(ch, k):
            return "more", k
    return "done", None


def escalate(st, kind, why):
    """move a kind of work to the stronger model for the rest of this chapter, and remember it across chapters"""
    if kind in ESC or kind not in ESCALATE:
        return
    ESC.add(kind)
    st.setdefault("escalated", {})[kind] = why
    log(f"escalated {kind} to {ESCALATE[kind][0]} {ESCALATE[kind][1]}: {why}")
    with open(os.path.join(RUNS, "escalations.log"), "a") as fh:
        fh.write(f"[{now()}] {CUR_SLUG} {kind}: {why}\n")


def escalated_elsewhere(kind):
    """a kind of work that had to be moved up in 2 or more chapters starts on the stronger model"""
    p = os.path.join(RUNS, "escalations.log")
    if not os.path.exists(p):
        return False
    return len({l.split("] ", 1)[1].split(" ")[0] for l in open(p) if f" {kind}: " in l and l.startswith("[")}) >= 2


def set_of(tag):
    m = re.search(r"-s(\d+)$", tag or "")
    return int(m.group(1)) if m else 1


def realism_by_set(bench):
    by = {}
    for r in bench.get("judge", []):
        by.setdefault(set_of(r["id"]), []).append(r["realism"])
    return {k: sum(v) / len(v) for k, v in by.items() if v}


def locked(slug):
    """one run per chapter at a time (two queues may meet): True when another live run holds the chapter"""
    lk = os.path.join(RUNS, slug + ".lock")
    if os.path.exists(lk):
        try:
            os.kill(int(open(lk).read().strip()), 0)
            return True
        except (OSError, ValueError):
            pass
    os.makedirs(RUNS, exist_ok=True)
    open(lk, "w").write(str(os.getpid()))
    return False


def run(slug, max_rounds=3, sets=None):
    global LOG, CUR_SLUG
    CUR_SLUG = slug
    if locked(slug):
        print(f"{slug}: another run is working on it; skipped")
        return "busy"
    wt, br = worktree(slug)
    ch = Chapter(wt, slug)
    logdir = os.path.join(RUNS, "logs", slug)
    os.makedirs(logdir, exist_ok=True)
    os.makedirs(ch.auto, exist_ok=True)
    LOG = os.path.join(logdir, "run.log")
    st = load(f"{ch.auto}/state.json") or {"started": now(), "steps": [], "make_tries": 0, "fix_rounds": 0, "disputed": {}}
    st.setdefault("usage_start", usage_line())
    ESC.clear()
    ESC.update(st.get("escalated", {}))
    for kind in ESCALATE:
        if kind not in ESC and escalated_elsewhere(kind):
            escalate(st, kind, "moved up in 2 or more earlier chapters")
    if sets:
        st["sets_wanted"] = max(sets, st.get("sets_wanted", 1))
    log(f"{slug}: branch {br}, folder {wt}. {usage_line()}")
    commit(wt, br, slug, "bring the branch up to date")
    status, why = "running", ""
    try:
        for _ in range(60):
            step, info = decide(ch, st)
            log(f"next step: {step}")
            if step != "blind":
                st["blind_streak"] = 0
            if step == "make":
                if st["make_tries"] >= 3:
                    raise Stop(f"the chapter is still not complete after 3 writing sessions: {json.dumps(info)}")
                st["make_tries"] += 1
                again = "" if st["make_tries"] == 1 else "\nA previous session stopped before the end: continue from `./qf.sh status`.\n"
                codex(MAKE.format(slug=slug, again=again), wt, "make", logdir, hours=8)
                keep_to_own_area(wt, slug, logdir)
                passed, out = ch.recheck()
                res = f"writing session {st['make_tries']}: levels {'pass' if passed else 'do not all pass yet'}"
            elif step == "more":
                k = info
                tries = st.setdefault("more_tries", {})
                tries[str(k)] = tries.get(str(k), 0) + 1
                # a big chapter takes several sessions: stop only when two sessions in a row wrote nothing (or 15 in all)
                if st.setdefault("more_idle", {}).get(str(k), 0) >= 2 or tries[str(k)] > 15:
                    raise Stop(f"set {k} is still not complete after {tries[str(k)] - 1} writing sessions")
                again = "" if tries[str(k)] == 1 else "\nA previous session stopped before the end: continue where the checks say.\n"
                # only when the cheaper model wrote the previous session of this set (a set written before the model split,
                # or new variants added by the extension since, is not its failure)
                # a cheaper-model session that stopped early but wrote questions continues on the same model (Terra's set 2
                # of Thermal: 3 of 20 levels, realism 4.08); only a session that wrote nothing moves the work up
                if (tries[str(k)] > 1 and st.get("more_progress", {}).get(str(k)) == 0
                        and st.get("set_writer", {}).get(str(k)) == list(ROLES["more"]) != list(ESCALATE["more"])):
                    escalate(st, "more", f"a session on set {k} wrote no questions")
                lessons = ""
                if os.path.exists(f"{ch.auto}/BENCHMARK.md"):
                    lessons = ("\nWhat the benchmark against the chapter's real exam questions found in the earlier sets "
                               f"(`chapters/{slug}/auto/BENCHMARK.md`): read it and write this set so these tells do not recur.\n"
                               + "\n".join(l for l in open(f"{ch.auto}/BENCHMARK.md").read().splitlines()
                                           if l.startswith("- ") and ("realism" in l or "(" in l))[:40 * 120] + "\n")
                st.setdefault("set_writer", {})[str(k)] = list(ESCALATE["more"] if "more" in ESC else ROLES["more"])
                n_before = sum(1 for b in ch.bank() if b.get("set", 1) == k)
                codex(MORE.format(slug=slug, k=k, prev=k - 1, again=again) + lessons, wt, f"more-s{k}", logdir, hours=8)
                keep_to_own_area(wt, slug, logdir)
                passed, out = ch.recheck()
                ch.finalize()
                st.setdefault("more_progress", {})[str(k)] = sum(1 for b in ch.bank() if b.get("set", 1) == k) - n_before
                st.setdefault("more_idle", {})[str(k)] = 0 if st["more_progress"][str(k)] else st["more_idle"].get(str(k), 0) + 1
                res = (f"set {k}, writing session {tries[str(k)]}: " + ("written and checked" if set_written(ch, k) else "not complete yet")
                       + f" (+{st['more_progress'][str(k)]} questions)")
                st["fix_rounds"] = 0          # the new set's questions get their own fix rounds
            elif step == "blind":
                st["blind_streak"] = st.get("blind_streak", 0) + 1
                if st["blind_streak"] > 3:
                    raise Stop(f"3 blind sessions left questions unanswered: {info}")
                res = "blind solve: " + step_blind(ch, logdir)
                m = re.search(r"(\d+) agree, (\d+) disagree, (\d+) not answered", res)
                if m and "blind" not in ESC:
                    a, d_, n_ = map(int, m.groups())
                    if d_ + n_ >= max(3, 0.10 * (a + d_ + n_)):
                        escalate(st, "blind", f"{d_} disagreed and {n_} unanswered of {a + d_ + n_}; solved again")
                        res += " | again with the stronger model: " + step_blind(ch, logdir)
            elif step in ("fix-blind", "fix-review"):
                if st["fix_rounds"] >= max_rounds:
                    raise Stop(f"{max_rounds} fix rounds done and questions still need fixing")
                st["fix_rounds"] += 1
                if step == "fix-blind":
                    items = [(tg(b), "a blind solver (no key) got a different answer"
                              + (f" (option {b['blind'].get('answer')})" if b["blind"].get("answer") else "")
                              + (f"; its doubt: {b['blind']['doubt']}" if b["blind"].get("doubt") else "")
                              + (f"; its plan did not solve: {b['blind']['why'][:300]}" if b["blind"].get("why") else "")
                              + ". Make the question unambiguous, or correct its key.") for b in info]
                    before = {tg(b): whole(b["item"]) for b in info}
                    why = "the blind solve disagreed"
                else:
                    items = [(tg(r), f"[{r['verdict']}] {r['feedback']}" + (f" Figure: {r['figure_feedback']}" if r.get("figure_feedback") else ""))
                             for r in info]
                    bank_now = {tg(b): b for b in ch.bank()}
                    before = {tg(r): whole(bank_now[tg(r)]["item"]) for r in info if tg(r) in bank_now}
                    why = "the reviewer's verdicts"
                again_q = [t for t, _ in items if t in st.get("fix_seen", [])]
                if again_q:
                    escalate(st, "fix", f"{len(again_q)} questions needed fixing again ({', '.join(again_q[:5])})")
                st["fix_seen"] = sorted(set(st.get("fix_seen", [])) | {t for t, _ in items})
                step_fix(ch, items, why, logdir)
                keep_to_own_area(wt, slug, logdir)
                passed, out = ch.recheck()
                ch.finalize()
                bank_after = {tg(b): b for b in ch.bank()}
                after = {t: whole(b["item"]) for t, b in bank_after.items()}
                disputes = load(f"{ch.auto}/disputes.json") or {}
                recheck = []
                for v in before:
                    if after.get(v) == before[v]:            # left wholly unchanged: Codex disputes the point; Claude and the owner decide
                        st["disputed"][v] = disputes.get(v, "left unchanged without a reason")
                    elif v in bank_after:                    # changed only in its explanation, reasons, solution or figure:
                        recheck.append(bank_after[v]["id"])  # the question reads the same, so the reviewer looks again
                if recheck:
                    vp = f"{ch.d}/export/questions.verified.csv"
                    vr = rows(vp)
                    for r in vr:
                        if r["id"] in recheck:
                            r["verdict"] = ""
                    if vr:
                        with open(vp, "w", newline="", encoding="utf-8") as fh:
                            w = csv.DictWriter(fh, fieldnames=list(vr[0]))
                            w.writeheader()
                            w.writerows(vr)
                res = f"fix round {st['fix_rounds']} ({why}): {len(items)} questions; unchanged (disputed): {[v for v in before if v in st['disputed']]}"
            elif step == "benchmark":
                d = ch.d
                for tool in ("coverage", "benchmark"):
                    t0 = time.time()
                    args = ([ch.slug, info, "--dir", d] if tool == "coverage" else [d, info, "--sets", ",".join(str(k) for k in sorted({b.get("set", 1) for b in ch.bank()}))])
                    p = subprocess.run([os.path.join(ch.F, ".venv", "bin", "python"), os.path.join(ch.F, "tools", f"{tool}.py"), *args],
                                       capture_output=True, text=True, cwd=ch.F, timeout=4 * 3600, env=clean_env())
                    if p.returncode:
                        raise Stop(f"{tool} failed: {(p.stdout + p.stderr)[-400:]}")
                    if time.time() - t0 > 20:          # it made calls (not already done)
                        spend("gemini", f"{tool} [{GEMINI_LIGHT if tool == 'coverage' else GEMINI_JUDGE + ' / ' + GEMINI_SPOT}]", t0, {})
                b = load(f"{ch.auto}/benchmark.json") or {}
                J = b.get("judge", [])
                res = (f"benchmark: realism {sum(r['realism'] for r in J) / max(1, len(J)):.2f} average over {len(J)}; "
                       f"{sum(1 for r in J if r['realism'] <= 2)} at 2 or below")
                bys = realism_by_set(b)
                if len(bys) > 1:
                    res += " | by set: " + ", ".join(f"set {k} {v:.2f}" for k, v in sorted(bys.items()))
                    # only a set the cheaper model wrote counts (sets written before the model split do not)
                    worse = [k for k, v in bys.items() if k > 1 and v < bys.get(1, 0) - 0.3
                             and st.get("set_writer", {}).get(str(k)) == list(ROLES["more"]) != list(ESCALATE["more"])]
                    if worse:
                        escalate(st, "more", f"set {worse[0]} realism {bys[worse[0]]:.2f} against set 1 {bys[1]:.2f}")
            elif step == "extend":
                st["extended"] = True
                kinds = sorted({r["kind"].strip().rstrip(".") for r in info})
                codex(EXTEND.format(slug=slug, n=len(info), kinds="\n".join(f"- {k}" for k in kinds)), wt, "make-extend", logdir, hours=6)
                keep_to_own_area(wt, slug, logdir)
                ch.recheck()
                ch.finalize()
                for f in ("coverage_refs.json",):                     # the map changed: sort the references again
                    p = f"{ch.auto}/{f}"
                    if os.path.exists(p):
                        os.remove(p)
                res = f"map extended for {len(info)} uncovered real questions ({len(kinds)} kinds)"
                st["fix_rounds"] = 0          # the new variants' questions get their own fix rounds
            elif step == "fix-realism":
                st["realism_rounds"] = st.get("realism_rounds", 0) + 1
                st["realism_sets"] = sorted(set(st.get("realism_sets", [])) | {set_of(r["id"]) for r in info})
                items = [(r["id"], "[realism] A NEET/JEE paper setter compared this with real exam questions of its kind and rated it "
                          f"{r['realism']}/5: {r['note']} Tells: {'; '.join(r.get('tells', []))}. Rewrite it in real exam style "
                          "(see refs/PROFILE.md and the real questions in refs/), keeping its variant, skill and difficulty.") for r in info]
                step_fix(ch, items, "they read unlike real exam questions", logdir, tag="fix-realism")
                keep_to_own_area(wt, slug, logdir)
                ch.recheck()
                ch.finalize()
                st.setdefault("realism_fixed", []).extend(r["id"] for r in info)
                b = load(f"{ch.auto}/benchmark.json") or {}
                b["judge"] = [r for r in b.get("judge", []) if r["id"] not in {x["id"] for x in info}]   # judged again after the rewrite
                dump(f"{ch.auto}/benchmark.json", b)
                res = f"realism round: {len(info)} questions rewritten in exam style"
            elif step == "export":
                rc1, o1 = ch.qf("render", slug, timeout=3600)
                rc2, o2 = ch.qf("export", slug, timeout=3600)
                # building the wordless solutions adds the chapter's symbols to the shared colour memory; the built
                # solutions already carry their colours, so the shared file is put back (no clashes between chapter branches)
                sh(["git", "checkout", "--", "experiments/wordless/chapters"], wt)
                if rc2:
                    raise Stop("export failed: " + o2[-500:])
                dump(f"{ch.auto}/exported_whole.json", {b["id"]: whole(b["item"]) for b in ch.bank()})
                res = "render + export: " + " | ".join(l for l in (o1 + "\n" + o2).splitlines() if re.search(r"drawn|keep their|solutions|does not draw", l))[:400]
            elif step == "review":
                res = step_review(ch, info, logdir)
                left = ch.to_review()
                if left and len(left) == len(info):
                    raise Stop("Gemini returned no verdicts (see gemini.jsonl in the log folder)")
            else:
                # a question Codex kept against the blind solver (or an earlier review) that Gemini's review of the same,
                # unchanged question passes is settled: two of three solvers agree with the key
                ok = {tg(r) for r in ch.verified().values() if (r.get("verdict") or "").strip().lower() == "ok"}
                for v in [v for v in st["disputed"] if v in ok]:
                    st.setdefault("resolved", {})[v] = "Gemini's review passed the key Codex kept: " + st["disputed"].pop(v)
                    log(f"dispute {v} resolved: Gemini's review agrees with the key")
                status = "needs decision" if st["disputed"] else "ready"
                break
            st["steps"].append({"time": now(), "step": step, "result": res})
            st.setdefault("spent", []).extend(SPENT)
            SPENT.clear()
            log(res)
            dump(f"{ch.auto}/state.json", st)
            commit(wt, br, slug, res[:120])
        else:
            raise Stop("too many steps")
    except Stop as e:
        status, why = "stopped", str(e)
        log(f"STOPPED: {why}")
    st.setdefault("spent", []).extend(SPENT)
    SPENT.clear()
    st["usage_end"] = usage_line()
    dump(f"{ch.auto}/state.json", st)
    report(ch, br, st, status, why)
    if os.path.exists(f"{ch.d}/export/questions.csv"):   # the owner's review sheet (Accept column), also uploaded to Drive
        sh([os.path.join(ch.F, ".venv", "bin", "python"), os.path.join(ch.F, "tools", "sheet_export.py"), ch.d], ch.F)
    commit(wt, br, slug, f"run {status}")
    log(f"{status}. Report: {ch.d}/AUTO_REPORT.md")
    return status


def report(ch, br, st, status, why):
    bank = ch.bank()
    ver = rows(f"{ch.d}/export/questions.verified.csv")
    cnt = {k: sum(1 for r in ver if (r.get("verdict") or "").strip().lower() == k) for k in ("ok", "fix", "drop")}
    agree = sum(1 for b in bank if (b.get("blind") or {}).get("agrees"))
    lab = ch.lab_tools()
    L = [f"# Automatic run: {ch.chapter().get('chapter', ch.slug)}", "",
         f"**{status.upper()}**" + (f": {why}" if why else ""), "",
         f"- branch `{br}`, updated {now()}",
         f"- {len(bank)} questions; blind solve agrees on {agree}; review: {cnt['ok']} ok, {cnt['fix']} fix, {cnt['drop']} drop",
         f"- questions per variant (sets): {max([b.get('set', 1) for b in bank] or [1])}; fix rounds: {st.get('fix_rounds', 0)}; writing sessions: {st.get('make_tries', 0)}",
         f"- new figure tools waiting for Claude's review and promotion: {', '.join(lab) if lab else 'none'}",
         f"- allowances at the start: {st.get('usage_start', '?')}",
         f"- allowances now: {st.get('usage_end', '?')}", ""]
    if st.get("resolved"):
        L += ["## Disputes settled", ""] + [f"- **{v}**: {why}" for v, why in st["resolved"].items()] + [""]
    if st.get("disputed"):
        L += ["## Disputed (Codex left these unchanged; Claude and the owner decide)", ""]
        for v, reason in st["disputed"].items():
            r = next((x for x in ver if tg(x) == v), {})
            L.append(f"- **{v}**: reviewer: {r.get('feedback', '') or '(blind solve disagreed)'} — Codex: {reason}")
        L.append("")
    bad = [r for r in ver if (r.get("verdict") or "").strip().lower() in ("fix", "drop") and tg(r) not in st.get("disputed", {})]
    if bad:
        L += ["## Still marked fix or drop", ""] + [f"- **{tg(r)}** [{r['verdict']}]: {r['feedback']}" for r in bad] + [""]
    L += ["## Steps", "", "| time | step | result |", "|---|---|---|"]
    L += [f"| {s['time']} | {s['step']} | {s['result'].replace('|', '/')} |" for s in st.get("steps", [])]
    sp = st.get("spent", [])
    if sp:
        k = lambda n: f"{n / 1000:.0f}k" if n >= 1000 else str(n)
        L += ["", "## Usage (every session)", "", "| time | tool | session | minutes | input (cached) | output | 5h used after | week used after |",
              "|---|---|---|---|---|---|---|---|"]
        L += [f"| {s['time']} | {s['tool']} | {s['tag']} | {s['minutes']} | {k(s['tokens'].get('input', 0))} ({k(s['tokens'].get('cached', 0))}) | "
              f"{k(s['tokens'].get('output', 0))} | {s['5h_used']} % | {s['week_used']} % |" for s in sp]
        for tool in ("codex", "gemini"):
            t = [s for s in sp if s["tool"] == tool]
            if t:
                L.append(f"\n**{tool}**: {len(t)} sessions, {sum(s['minutes'] for s in t):.0f} minutes, "
                         f"{k(sum(s['tokens'].get('input', 0) for s in t))} input ({k(sum(s['tokens'].get('cached', 0) for s in t))} cached), "
                         f"{k(sum(s['tokens'].get('output', 0) for s in t))} output")
    L += ["", "## Next", "",
          "1. Claude checks the chapter (one question per model, every new figure tool) and promotes the lab tools.",
          f"2. The owner: `./qf.sh load {ch.slug} --batch <name> --prefix ABCD` (a dry run), then `--commit`."]
    open(f"{ch.d}/AUTO_REPORT.md", "w").write("\n".join(L) + "\n")


def main(argv):
    if not argv:
        sys.exit(__doc__)
    if argv[0] == "usage":
        print(usage_line())
        return
    slug = argv[0]
    if "--next" in argv:
        wt = os.path.join(RUNS, slug)
        if not os.path.exists(wt):
            print(f"no run folder yet: the first step makes {wt} and starts the writing session")
            return
        ch = Chapter(wt, slug)
        step, info = decide(ch, load(f"{ch.auto}/state.json") or {})
        print(step, json.dumps(info if not isinstance(info, list) or not info or not isinstance(info[0], dict)
                                else [tg(x) for x in info], ensure_ascii=False)[:600])
        return
    rounds = int(argv[argv.index("--rounds") + 1]) if "--rounds" in argv else 3
    sets = int(argv[argv.index("--sets") + 1]) if "--sets" in argv else None
    sys.exit(0 if run(slug, rounds, sets) in ("ready", "needs decision") else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
