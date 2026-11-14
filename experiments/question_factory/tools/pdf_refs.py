"""Reference questions from a PDF (Aakash modules, PYQ papers) into rows the question factory reads.

Digital pages: pdftotext gives the text for free; a model only rebuilds the rows (sub/superscripts, options, key).
Scanned pages: the page images go to a model that reads them. Each page is read once; the rows are kept.

  python tools/pdf_refs.py <pdf> --pages 31-64 --mode digital|scan --engine luna|gemini --out rows.json [--scan-dir d]

Every row is checked by code (a real question, 4 options, a key 1-4, no placeholder words); rows that fail are kept
with their problems listed, so the pages to redo are known. The references stay outside git (copyright).
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import auto  # noqa: E402

PER_CALL = 3          # pages whose questions one call writes; the next page goes along to finish a cut question

SCHEMA = {"type": "object", "properties": {"rows": {"type": "array", "items": {"type": "object", "properties": {
    "page": {"type": "integer"}, "section": {"type": "string"}, "no": {"type": "string"},
    "question": {"type": "string"}, "options": {"type": "array", "items": {"type": "string"}},
    "answer": {"type": "string"}, "has_figure": {"type": "boolean"}, "figure": {"type": "string"}},
    "required": ["page", "section", "no", "question", "options", "answer", "has_figure", "figure"],
    "additionalProperties": False}}}, "required": ["rows"], "additionalProperties": False}

TASK = """You are copying exam questions out of pages of a chemistry/physics/biology question book (with solutions).
{source}
Write one row for every question that STARTS on pages {pages} (the page {extra} is there only to finish a question cut
at the end of the last page; do not write rows for questions that start on it).

For each question:
- page: the page it starts on; section: the section heading it is under (e.g. "SECTION - A"); no: its number as printed.
- question: the stem exactly as printed, in plain Unicode: superscripts and subscripts as Unicode (⁷⁶₃₂Ge, M²⁺, 10⁻³⁴,
  H₂O), Greek letters, × and −; fractions as a/b. Do not include the options or the solution.
- options: the four options' text exactly, without "(1)" etc. If it is not a 4-option question (assertion-reason with
  options, matching lists, integer answer), still give its options as printed, or [] for an integer-answer question.
- answer: the option number given by "Sol. Answer (n)" (just "2"), or the printed answer for an integer question.
- has_figure / figure: true only when the question itself or its options show a diagram, graph or picture that a student
  sees in the question paper (a short description of it, "" if none). A diagram in the solution ("Sol.") does NOT count.
Copy only what is printed: never invent or complete text you cannot read; write "[unreadable]" for any part you cannot
read. Skip solutions, headers, footers and watermarks.
"""


def pages_of(spec):
    a, b = spec.split("-")
    return list(range(int(a), int(b) + 1))


def usage(engine):
    u = auto.codex_usage() if engine == "luna" else auto.agy_usage()
    return {k: u[k][0] for k in ("5h", "week")} if u and "week" in u else {}


def call_luna(prompt, images, room):
    schema = os.path.join(room, "schema.json")
    json.dump(SCHEMA, open(schema, "w"))
    last = os.path.join(room, "last.json")
    cmd = ["codex", "exec", "--skip-git-repo-check", "-C", room, "-s", "read-only", "-c", 'forced_login_method="chatgpt"',
           "-m", "gpt-6-luna", "-c", 'model_reasoning_effort="low"', "--output-schema", schema, "--json", "-o", last]
    for im in images:
        cmd += ["-i", im]
    p = subprocess.run(cmd + ["-"], input=prompt, capture_output=True, text=True, timeout=1800, env=auto.clean_env())
    ev = os.path.join(room, "events.jsonl")
    open(ev, "w").write(p.stdout)
    tok = auto.codex_tokens(ev)
    try:
        return json.load(open(last)).get("rows", []), tok
    except (OSError, ValueError):
        return [], tok


def call_gemini(prompt, images, room):
    for im in images:
        shutil.copy2(im, room)
    names = [os.path.basename(i) for i in images]
    if names:
        prompt += ("\nThe pages are the image files " + ", ".join(names) + " in this folder. Open each with the read_file tool "
                   "(only that tool: do not run commands or scripts) and read it yourself.\n")
    settings = json.dumps({"permissions": {"allow": [f"read_file({room})"]}})
    schema = os.path.join(room, "schema.json")
    json.dump(SCHEMA, open(schema, "w"))
    # structured output (--json-schema) keeps agy from opening the image files: the JSON comes back in the reply text
    prompt += ("\nReply with only a JSON object {\"rows\": [...]}, each row with the keys page (number), section, no, question, "
               "options (list), answer, has_figure (true/false), figure.\n")
    p = subprocess.run(["agy", "--model", os.environ.get("QF_GEMINI_EXTRACT", "gemini-3.8-flash-low"), "--settings", settings,
                        "--output-format", "json", "-p", prompt],
                       capture_output=True, text=True, timeout=1800, cwd=room, env=auto.clean_env())
    for line in p.stdout.splitlines()[::-1]:
        if line.startswith("{"):
            try:
                j = json.loads(line)
            except ValueError:
                continue
            txt = j.get("response") or ""
            m = re.search(r"\{[\s\S]*\}", txt)
            try:
                return (json.loads(m.group(0)).get("rows", []) if m else []), j.get("usage") or {}
            except ValueError:
                return [], dict(j.get("usage") or {}, error="reply was not JSON")
    return [], {"error": (p.stdout + p.stderr)[-300:]}


PLACEHOLDER = re.compile(r"synthetic|placeholder|unspecified|lorem|\[unreadable\]", re.I)


def check(r):
    bad = []
    q = r.get("question", "")
    if len(q.split()) < 3:
        bad.append("question too short")
    if PLACEHOLDER.search(q + " ".join(r.get("options", []))):
        bad.append("placeholder or unreadable text")
    ops = r.get("options", [])
    if ops and len(ops) != 4:
        bad.append(f"{len(ops)} options")
    if ops and any(not o.strip() for o in ops):
        bad.append("empty option")
    if ops and not re.fullmatch(r"[1-4]", (r.get("answer") or "").strip()):
        bad.append("no key 1-4")
    return bad


def main():
    a = sys.argv[1:]
    pdf, pages, mode, engine, out = a[0], pages_of(a[a.index("--pages") + 1]), a[a.index("--mode") + 1], a[a.index("--engine") + 1], a[a.index("--out") + 1]
    scan_dir = a[a.index("--scan-dir") + 1] if "--scan-dir" in a else None
    room = os.path.join(auto.RUNS, "pdf_refs", f"{mode}-{engine}")
    shutil.rmtree(room, ignore_errors=True)
    os.makedirs(room)
    before, t0, rows, spent = usage(engine), time.time(), [], []
    for i in range(0, len(pages), PER_CALL):
        chunk, extra = pages[i:i + PER_CALL], pages[i + PER_CALL] if i + PER_CALL < len(pages) else None
        want = chunk + ([extra] if extra else [])
        if mode == "digital":
            text = "\n".join(f"===== page {p} =====\n" + subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), "-layout", pdf, "-"],
                             capture_output=True, text=True).stdout for p in want)
            source = "The pages' text, taken from the PDF (sub/superscripts come out on separate lines: rebuild them):\n" + text
            images = []
        else:
            source = "The pages are scanned images (photocopies)."
            images = [os.path.join(scan_dir, f"s-{p:03d}.jpg") for p in want]
        prompt = TASK.format(source=source, pages=", ".join(map(str, chunk)), extra=extra or "(none)")
        if not os.environ.get("QF_NO_GATE"):          # default: wait for the 5-hour allowance like every other run
            auto.gate("codex" if engine == "luna" else "gemini")
        for _ in (1, 2):                              # an empty reply (a failed call) is asked once more
            got, tok = (call_luna if engine == "luna" else call_gemini)(prompt, images, room)
            if got:
                break
        got = [r for r in got if r.get("page") in chunk]
        rows += got
        spent.append({"pages": chunk, "rows": len(got), "tokens": tok})
        print(f"pages {chunk[0]}-{chunk[-1]}: {len(got)} rows", flush=True)
    after = usage(engine)
    for r in rows:
        r["problems"] = check(r)
    res = {"pdf": os.path.basename(pdf), "mode": mode, "engine": engine, "minutes": round((time.time() - t0) / 60, 1),
           "usage_before": before, "usage_after": after, "calls": spent, "rows": rows}
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
    ok = sum(1 for r in rows if not r["problems"])
    print(f"{out}: {len(rows)} rows, {ok} pass the checks; usage {before} -> {after}; {res['minutes']} min")


if __name__ == "__main__":
    main()
