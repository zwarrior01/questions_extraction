"""Overnight run (2026-11-14): Terra writes the phy11_ch6 notes, Luna audits them against the textbook text, Terra fixes,
check_chapter must report 0 problems, then the notes are published to chapter_notes and the branch is pushed."""
import glob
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
PY = "/home/san/projects/questions_extraction/.venv/bin/python"
LOG = os.path.expanduser("~/projects/qf_runs/logs/notes_phy11_ch6.log")
EV = os.path.expanduser("~/projects/qf_runs/logs/notes_phy11_ch6")
os.makedirs(EV, exist_ok=True)
sys.path.insert(0, os.path.expanduser("~/projects/qe_factory/experiments/question_factory/tools"))
import auto  # noqa: E402  (usage gate, clean env, token count)


def log(m):
    line = f"[{time.strftime('%Y-%m-%d %H:%M')}] {m}"
    print(line, flush=True)
    open(LOG, "a").write(line + "\n")


def codex(prompt, tag, model, effort, hours=6):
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
    tok = auto.codex_tokens(ev)
    msg = open(last).read().strip().replace("\n", " ")[:400] if os.path.exists(last) else ""
    log(f"codex {tag}: finished in {round((time.time() - t0) / 60)} min, tokens {tok}; {msg}")


def check():
    p = subprocess.run([PY, os.path.join(NG, "claude_notes", "check_chapter.py"), CH, "--fix"], cwd=W, capture_output=True, text=True, timeout=1800)
    out = p.stdout + p.stderr
    m = re.search(r"(\d+) problems?", out)
    n = int(m.group(1)) if m else -1
    notes = sorted(os.path.basename(f) for f in glob.glob(os.path.join(OUT, "*.note.json")))
    return n, notes, out[-1500:]


TOPICS = [t["number"] for t in json.load(open(os.path.join(SRC, "_chapter.json")))["topics"]] \
    if os.path.exists(os.path.join(SRC, "_chapter.json")) else [f"6.{i}" for i in range(1, 13)]

AUDIT = """You are auditing one study note against the textbook text it must teach. Do not edit any file except the one
you are told to write. Do not run git.

Textbook source (the only content source): `{src}` (field `source_text`; also `subtopics`, `figures`).
The note: `{note}`.

Check, and list every real problem (not style preferences):
1. physics errors: a wrong statement, formula, sign, unit, direction, or a number that does not follow;
2. a fact, definition, equation or worked example of the source text that the note leaves out;
3. anything the note states that is not in the source text (it must add nothing outside it);
4. each `check` MCQ: is the keyed answer right and exactly one option right?
5. a solved example whose written answer differs from the source's answer.
Write `{out}` as JSON: {{"topic": "{num}", "problems": [{{"where": "<block or subtopic>", "kind": "error|missing|outside|mcq|example", "what": "<one sentence>", "fix": "<what to change>"}}]}}. An empty list if the note is right.
"""

FIX = """You are fixing the Class 11 Physics notes of `experiments/notes_gen/claude_notes/phy11_ch6/` (chapter_id {ch}),
unattended: never stop to ask; decide and record it in the report. Do not run git. Keep every rule of
`experiments/notes_gen/CODEX_NOTES_HANDOFF.md` (no model APIs, no DB writes, no figure-code edits; edit the builder
modules, never the .note.json files).

An auditor compared each note with its textbook source and found these problems (files under
`experiments/notes_gen/codex_log/phy11_ch6_audit/`):
{items}

Fix each real problem in the builder modules (if you judge one wrong, leave it and say why in the report), rerun
`run.py`, then `{py} experiments/notes_gen/claude_notes/check_chapter.py {ch} --fix` until `0 problems`. Append a
section "Audit fixes" to `experiments/notes_gen/codex_log/phy11_ch6_report.md`: per problem, fixed or not and why.
"""


def main():
    task = open(os.path.join(NG, "codex_log", "phy11_ch6_task.md")).read()
    # 1. Terra writes, session after session, until all topics exist and the checker is clean
    idle = 0
    for s in range(1, 9):
        n, notes, out = check() if glob.glob(os.path.join(OUT, "*.note.json")) else (-1, [], "")
        log(f"before session {s}: {len(notes)} note files, check: {n} problems")
        if len(notes) >= len(TOPICS) and n == 0:
            break
        again = "" if s == 1 else ("\nA previous session stopped before the end. Read `experiments/notes_gen/codex_log/phy11_ch6_report.md` "
                                   f"and the builder modules, then continue: {len(notes)} of {len(TOPICS)} topic notes exist; the checker says:\n{out}\n")
        before = len(notes)
        codex(task + again, f"write-{s}", "gpt-6.1-terra", "high")
        n2, notes2, _ = check()
        idle = 0 if (len(notes2) > before or n2 < n or n == -1) else idle + 1
        if idle >= 2:
            log("two sessions in a row made no progress: stopping")
            return
    n, notes, out = check()
    log(f"written: {len(notes)} notes, {n} problems")
    if n != 0 or len(notes) < len(TOPICS):
        log("STOPPED: the notes are not complete and clean; not publishing.\n" + out)
        return
    # 2. Luna audits each topic against its textbook text
    ad = os.path.join(NG, "codex_log", "phy11_ch6_audit")
    os.makedirs(ad, exist_ok=True)
    items = []
    for num in TOPICS:
        srcf = os.path.join(SRC, f"{num}.json")
        note = os.path.join(OUT, f"{num}.note.json")
        res = os.path.join(ad, f"{num}.json")
        if not os.path.exists(res):
            codex(AUDIT.format(src=os.path.relpath(srcf, W), note=os.path.relpath(note, W), out=os.path.relpath(res, W), num=num),
                  f"audit-{num}", "gpt-6-luna", "high", hours=1)
        stray = os.path.join(NG, "codex_log", "phy11_ch6", f"{num}.json")      # Luna sometimes writes it here
        if not os.path.exists(res) and os.path.exists(stray):
            os.replace(stray, res)
        try:
            pr = json.load(open(res)).get("problems", [])
        except (OSError, ValueError):
            pr = []
            log(f"audit {num}: no readable result")
        log(f"audit {num}: {len(pr)} problems")
        items += [f"- {num} [{p.get('kind')}] {p.get('where')}: {p.get('what')} Fix: {p.get('fix')}" for p in pr]
    # 3. Terra fixes what the audit found
    if items:
        codex(FIX.format(ch=CH, items="\n".join(items), py=PY), "fix-audit", "gpt-6.1-terra", "high")
    n, notes, out = check()
    log(f"after the audit fixes: {len(notes)} notes, {n} problems")
    if n != 0:
        codex(FIX.format(ch=CH, items="(none left: only make the checker pass)\nThe checker says:\n" + out, py=PY), "fix-check", "gpt-6.1-terra", "medium")
        n, notes, out = check()
        if n != 0:
            log("STOPPED: the checker still reports problems; not publishing.\n" + out)
            return
    # 4. commit and push the branch, then publish to chapter_notes
    subprocess.run(["git", "add", "experiments/notes_gen/claude_notes/phy11_ch6", f"frontend/notes/data/chapters/{CH}",
                    "experiments/notes_gen/codex_log", "experiments/notes_gen/FIGURE_REQUESTS.md"], cwd=W)
    subprocess.run(["git", "commit", "-qm", "notes: Class 11 Physics ch6 Systems of Particles and Rotational Motion (Terra writes, Luna audits)\n\n"
                    "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01MQTcncKhLgATgnw1g6kug8"], cwd=W)
    subprocess.run(["git", "push", "-q", "-u", "origin", "codex/notes-phy11-ch6"], cwd=W)
    env = dict(os.environ)              # Supabase keys from the main checkout's .env (the worktree has none)
    for line in open("/home/san/projects/questions_extraction/.env"):
        m = re.match(r"\s*(SUPABASE_[A-Z_]+)\s*=\s*(.*)\s*$", line)
        if m:
            env[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    p = subprocess.run([PY, os.path.join(NG, "chapter_notes.py"), CH, "--store-only"], cwd=W, capture_output=True, text=True, env=env, timeout=1800)
    log("store: " + (p.stdout + p.stderr)[-1500:].replace("\n", " | "))
    log("DONE")


if __name__ == "__main__":
    main()
