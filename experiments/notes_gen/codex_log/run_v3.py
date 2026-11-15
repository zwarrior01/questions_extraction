"""Spec v3 notes, cheaply: Terra plans each topic like a teacher, Luna writes it, Terra reviews, Luna fixes.
Claude wrote the model note (claude_notes/phy11_ch6/t67.py) and the spec (note_spec_v3.md) and reviews the screenshots.

    python run_v3.py 6.9 [6.8 ...]      (no git, no DB: Claude commits after looking at the result)
"""
import json
import os
import re
import subprocess
import sys
import time

W = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CH = "947d3c10-b14d-41c0-a23c-59db601bf2be"
NG = os.path.join(W, "experiments", "notes_gen")
SRC = os.path.join(NG, "claude_notes", "sources", CH)
OUT = os.path.join(W, "frontend", "notes", "data", "chapters", CH)
V3 = os.path.join(NG, "codex_log", "phy11_ch6_v3")
PY = "/home/san/projects/questions_extraction/.venv/bin/python"
LOG = os.path.expanduser("~/projects/qf_runs/logs/notes_v3.log")
EV = os.path.expanduser("~/projects/qf_runs/logs/notes_v3")
os.makedirs(EV, exist_ok=True)
os.makedirs(V3, exist_ok=True)
sys.path.insert(0, os.path.expanduser("~/projects/qe_factory/experiments/question_factory/tools"))
import auto  # noqa: E402

LUNA, TERRA = ("gpt-6-luna", "high"), ("gpt-6.1-terra", "high")
TERRA_REVIEW = ("gpt-6.1-terra", "medium")
rel = lambda p: os.path.relpath(p, W)


def log(m):
    line = f"[{time.strftime('%Y-%m-%d %H:%M')}] {m}"
    print(line, flush=True)
    open(LOG, "a").write(line + "\n")


def codex(prompt, tag, who, hours=3):
    model, effort = who
    auto.gate("codex")
    ev = os.path.join(EV, f"{time.strftime('%m%d-%H%M')}-{tag}.jsonl")
    last = ev.replace(".jsonl", ".last.md")
    cmd = ["codex", "exec", "--skip-git-repo-check", "-C", W, "-s", "workspace-write", "-c", 'forced_login_method="chatgpt"',
           "-m", model, "-c", f'model_reasoning_effort="{effort}"', "--json", "-o", last, "-"]
    log(f"codex {tag}: started ({model}, {effort})")
    t0 = time.time()
    with open(ev, "w") as fh:
        try:
            subprocess.run(cmd, input=prompt, stdout=fh, stderr=subprocess.STDOUT, text=True, timeout=hours * 3600, env=auto.clean_env())
        except subprocess.TimeoutExpired:
            log(f"codex {tag}: timed out")
    msg = open(last).read().strip().replace("\n", " ")[:300] if os.path.exists(last) else ""
    log(f"codex {tag}: finished in {round((time.time() - t0) / 60)} min, tokens {auto.codex_tokens(ev)}; {msg}")


def check(num):
    p = subprocess.run([PY, os.path.join(NG, "claude_notes", "check_chapter.py"), CH, "--fix"], cwd=W, capture_output=True, text=True, timeout=1800)
    out = p.stdout + p.stderr
    m = re.search(rf"^{re.escape(num)} .*?problems: (none|\d+)(.*?)(?=^\d+\.\d+ |\Z)", out, re.S | re.M)
    if not m:
        return -1, out[-1500:]
    return (0 if m.group(1) == "none" else int(m.group(1))), m.group(0)[:3000]


COMMON = """Repository: this working tree. Do not run git. No model APIs, no database writes. Do not edit figure code
(frontend/notes/*.js) or shared code (build.py, check_chapter.py, notes_core.py); if a tool is missing, write the need
in experiments/notes_gen/FIGURE_REQUESTS.md. Read in full first: experiments/notes_gen/note_spec_v3.md, then the model
note experiments/notes_gen/claude_notes/phy11_ch6/t67.py (how a v3 note is written and built), then
experiments/notes_gen/note_spec_v2.md (technical rules only)."""

PLAN = COMMON + """

You are the TEACHER who plans one topic; another writer will build the note from your plan, so be concrete.
Topic {num}. Textbook source: `{src}` (source_text, subtopics with their keys/ids, figures with fig_id/tool/params/parts).
The old v2 note for comparison (what NOT to do: a compressed textbook): `{note}`.
Tools: read the header and the relevant tools of frontend/notes/figures-phys.js (params, controls, parts) before you plan a
figure, lab or contrast scene. Use only tools and parameters that exist.

Write the plan to `{plan}` (Markdown) with:
1. The story: one situation with fixed numbers used through the topic; the colour of each quantity.
2. The teaching order of the subtopics (keys exactly as given) and why.
3. For each subtopic, in order, the blocks to write, each with its exact content: the picture/contrast that opens it
   (and the predict question), the definition (book wording), formulas with every symbol, the why, the story numbers
   put in (worked out: give every number), the lab (tool, params, presets with values, which readout matters) or the
   textbook figure (fig_id, which parts the text links), cards (each line), traps (the real wrong answer and the fix),
   worked examples (book's own, with "Which rule?", steps with every number, the check), faded / spot_mistake data,
   the check (2 MCQs: question, 4 options, answer, why each wrong option is a real mistake; explain prompt + key points),
   hard words to explain in plain words.
4. A coverage list: every fact, equation, example and figure of the source_text, and where the plan teaches it.
5. Tool wishes (only if no existing tool can show something important): what it must show.
Recompute every number you give. Write only the plan file."""

WRITE = COMMON + """

You are the WRITER. Build topic {num} exactly from the teacher's plan `{plan}` (the plan decides the content and order;
spec v3 and t67.py decide how blocks are written). Textbook source: `{src}`.
Write the builder module `experiments/notes_gen/claude_notes/phy11_ch6/{mod}.py` (replace the old one; keep its
`NOTE = note(...)` export so run.py picks it up; import the helpers from build.py as t67.py does; AUTHOR for this
module: {{"kind": "llm", "model": "gpt-6-luna", "mode": "written in session", "spec": "v3 (teacher), Terra plan"}}).
Then run `{py} experiments/notes_gen/claude_notes/phy11_ch6/run.py` and
`{py} experiments/notes_gen/claude_notes/check_chapter.py {ch} --fix`, and fix your module until topic {num} shows
`problems: none`. Every textbook figure of the topic is placed with fig_id/tool/params copied exactly. Recompute every
number. When done, reply with one line: blocks written and the checker result."""

REVIEW = COMMON + """

You are the REVIEWER (the teacher who wrote the plan). Review topic {num}: the note `{note}` (built from
`experiments/notes_gen/claude_notes/phy11_ch6/{mod}.py`), the plan `{plan}`, the textbook source `{src}`.
List every real problem (not taste):
- physics: a wrong statement, formula, sign, unit, direction; NUMBER: recompute every calculation, option and readout;
- coverage: a fact, equation, example or figure of the source missing; something the plan asked for missing;
- method: a subtopic without picture-first, the why, numbers in, a trap, or a check that tests understanding; a worked
  example without "Which rule?" or a check; no story; a contrast/cards/lab that the plan asked for missing or wrong;
- language: a hard word not explained, a sentence an average Class 11 student would not follow, filler;
  also pedantic caveats no student would ask about (ask to DELETE them, never to add caveats), anything said twice,
  a duplicated table;
- tools: a figure/lab whose params or presets do not show what the text says.
Write `{out}` as JSON {{"topic": "{num}", "problems": [{{"where": "<block id>", "kind": "physics|number|coverage|method|language|tools",
"what": "<one sentence>", "fix": "<exactly what to write instead>"}}]}} (empty list if the note is right). Write only that file."""

FIX = COMMON + """

You are the WRITER. The reviewer found these problems in topic {num} (`{out}`):
{items}
Fix each one in `experiments/notes_gen/claude_notes/phy11_ch6/{mod}.py` (plan: `{plan}`), rerun run.py and
check_chapter.py --fix until topic {num} shows `problems: none`. Reply with one line per problem: fixed / not fixed and why."""


def topic(num):
    src = os.path.join(SRC, f"{num}.json")
    note = os.path.join(OUT, f"{num}.note.json")
    mod = "t" + num.replace(".", "")
    plan = os.path.join(V3, f"plan_{num}.md")
    a = dict(num=num, src=rel(src), note=rel(note), mod=mod, plan=rel(plan), py=PY, ch=CH)
    if not os.path.exists(plan):
        codex(PLAN.format(**a), f"plan-{num}", TERRA)
    if not os.path.exists(plan):
        log(f"{num}: STOPPED, no plan")
        return
    codex(WRITE.format(**a), f"write-{num}", LUNA)
    n, out = check(num)
    log(f"{num}: after writing, checker {n}")
    for rnd in (1, 2):
        rv = os.path.join(V3, f"review_{num}_r{rnd}.json")
        codex(REVIEW.format(out=rel(rv), **a), f"review-{num}-r{rnd}", TERRA_REVIEW)
        try:
            pr = json.load(open(rv)).get("problems", [])
        except (OSError, ValueError):
            log(f"{num}: review {rnd} unreadable")
            break
        log(f"{num}: review {rnd}: {len(pr)} problems")
        if not pr:
            break
        items = "\n".join(f"- [{p.get('kind')}] {p.get('where')}: {p.get('what')} Fix: {p.get('fix')}" for p in pr)
        codex(FIX.format(out=rel(rv), items=items, **a), f"fix-{num}-r{rnd}", LUNA)
    n, out = check(num)
    if n != 0:   # a last fix only for what the checker still reports
        codex(FIX.format(out="the checker", items=out, **a), f"fix-{num}-checker", LUNA)
        n, out = check(num)
    log(f"{num}: DONE, checker {n}" + ("" if n == 0 else "\n" + out))


def claude_review(num, items_file):
    """Claude's own review of a finished topic: Luna fixes the listed items, then the checker."""
    mod, plan = "t" + num.replace(".", ""), os.path.join(V3, f"plan_{num}.md")
    a = dict(num=num, mod=mod, plan=rel(plan), out=rel(items_file), items=open(items_file).read())
    codex(FIX.format(**a), f"fix-{num}-claude", LUNA)
    n, out = check(num)
    log(f"{num}: after Claude's review, checker {n}" + ("" if n == 0 else "\n" + out))


if __name__ == "__main__":
    if sys.argv[1] == "--claude-review":
        claude_review(sys.argv[2], sys.argv[3])
        sys.exit()
    for num in sys.argv[1:]:
        topic(num)
    log("queue finished")
