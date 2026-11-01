"""
Phase 2: Luna turns GPT's solution procedures into Solution Studio specs, then the code checks every spec.

  python experiments/exemplar_solutions/luna_arrange.py units_and_measurement 2.1 2.32   # these questions
  python experiments/exemplar_solutions/luna_arrange.py units_and_measurement            # every procedure without a spec yet
  python experiments/exemplar_solutions/luna_arrange.py units_and_measurement --redo     # every procedure, again
  python experiments/exemplar_solutions/luna_arrange.py --list-models                    # the model names this key can use
  options: --model NAME (default $LUNA_MODEL or gpt-5.6-luna), --tries N (default 2), --workers N (default 4), --dry (write the prompt, no call)

Input:  questions/<chapter>.json (the book), procedures/<chapter>/<number>.md (GPT, checked by check_procedures.js first)
Output: specs/<chapter>/<number>.json and specs/<chapter>/report.json. A spec that fails its checks is sent back to Luna once
with the problems; if it still fails it is kept, marked "needs review" in the report. Nothing is written to the database.
"""
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402
for env in (os.path.join(ROOT, ".env"), os.path.join(ROOT, "backend", ".env"),
            os.path.expanduser("~/projects/questions_extraction/.env")):   # this checkout is a worktree; the key lives in the main one
    if os.path.exists(env): load_dotenv(env)

CHAPTER_NAMES = {"units_and_measurement": ("Units and Measurement", "PHY11_UM")}
STUDIO = os.path.join(ROOT, "experiments", "solution_studio")


def arg(name, default=None):
    a = sys.argv
    return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default


MODEL = arg("--model", os.getenv("LUNA_MODEL", "gpt-5.6-luna"))
TRIES, WORKERS = int(arg("--tries", 2)), int(arg("--workers", 4))


def catalog_for(subjects=("Physics", "Maths", "Mathematics")):
    """Only the catalog sections Luna needs (the whole catalog is 200 KB)."""
    text = open(os.path.join(STUDIO, "TOOLS_CATALOG.md"), encoding="utf8").read()
    head, *parts = re.split(r"(?m)^## ", text)
    keep = [p for p in parts if p.split("\n", 1)[0].strip() in subjects]
    return head + "".join("## " + p for p in keep)


def system_prompt():
    read = lambda *p: open(os.path.join(*p), encoding="utf8").read()
    return "\n\n".join([
        read(HERE, "LUNA_RULES.md"),
        "# The studio's format and maths language (SPEC.md)\n\n" + read(STUDIO, "SPEC.md"),
        "# Finished, checked specs to copy the shape from (examples.js)\n\n```js\n" + read(ROOT, "frontend", "solution_v3", "examples.js") + "\n```",
        "# Tool catalog (Physics and Maths)\n\n" + catalog_for(),
    ])


def node(script, *args):
    r = subprocess.run(["node", os.path.join(HERE, script), *args], capture_output=True, text=True, cwd=ROOT)
    return r.returncode, r.stdout, r.stderr


def check(chapter, number):
    code, out, err = node("check_specs.js", chapter, number, "--json")
    try: return json.loads(out.strip().splitlines()[-1]).get(number, ["no result"])
    except Exception: return [f"the checker failed: {(err or out)[-400:]}"]


def ask(client, messages):
    t0 = time.time()
    for wait in (0, 1):   # a call that hangs (one took 10 minutes in the pilot) is cut at 3 minutes and tried once more
        try:
            resp = client.with_options(timeout=180).chat.completions.create(model=MODEL, messages=messages, response_format={"type": "json_object"})
            break
        except Exception as e:
            if wait or "timed out" not in str(e).lower() and "timeout" not in type(e).__name__.lower(): raise
    text = resp.choices[0].message.content or ""
    u = resp.usage
    return text, {"in": getattr(u, "prompt_tokens", 0), "out": getattr(u, "completion_tokens", 0), "s": round(time.time() - t0, 1)}


def arrange(client, chapter, q, system):
    name, prefix = CHAPTER_NAMES[chapter]
    number = q["number"]
    proc = open(os.path.join(HERE, "procedures", chapter, f"{number}.md"), encoding="utf8").read()
    spec_id = f"{prefix}_{number.replace('.', '_')}"
    user = (f"Chapter: {name}. Use id \"{spec_id}\".\n\nThe question from the book (JSON):\n```json\n{json.dumps(q, ensure_ascii=False, indent=1)}\n```\n\n"
            f"The teacher's solution procedure:\n```markdown\n{proc}\n```")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    out_path = os.path.join(HERE, "specs", chapter, f"{number}.json")
    usage, problems = [], ["not run"]
    for attempt in range(1, TRIES + 1):
        try: text, u = ask(client, messages)
        except Exception as e: problems = [f"model call failed: {e}"]; usage.append({"error": str(e)[:200]}); continue
        usage.append(u)
        try:
            spec = json.loads(text); spec = spec.get("spec", spec)
            spec["id"] = spec_id
        except Exception as e:
            problems = [f"the reply is not JSON: {e}"]
            messages += [{"role": "assistant", "content": text}, {"role": "user", "content": "That was not a JSON object. Reply with {\"spec\": {...}} only."}]
            continue
        with open(out_path, "w", encoding="utf8") as f: json.dump(spec, f, ensure_ascii=False, indent=1)
        problems = check(chapter, number)
        if not problems: break
        messages += [{"role": "assistant", "content": text},
                     {"role": "user", "content": "The checks found these problems. Fix them and reply with the whole corrected spec, {\"spec\": {...}}:\n- " + "\n- ".join(problems)}]
    status = "ok" if not problems else "needs review"
    print(f"{number}: {status} after {len(usage)} call(s){'' if not problems else ' -> ' + '; '.join(problems)[:300]}", flush=True)
    return number, {"status": status, "problems": problems, "calls": usage, "model": MODEL}


def main():
    if "--list-models" in sys.argv:
        from backend.services.llm_providers import get_chat_client
        ids = sorted(m.id for m in get_chat_client("openai").models.list().data)
        print("\n".join(i for i in ids if re.search(r"luna|terra|gpt-6|gpt-5\.6", i)) or "\n".join(ids)); return
    words = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and not (i > 1 and sys.argv[i - 1] in ("--model", "--tries", "--workers"))]
    if not words or words[0] not in CHAPTER_NAMES: print(__doc__); sys.exit(2)
    chapter, only = words[0], words[1:]
    questions = json.load(open(os.path.join(HERE, "questions", f"{chapter}.json"), encoding="utf8"))["questions"]
    have = lambda q, d, ext: os.path.exists(os.path.join(HERE, d, chapter, f"{q['number']}{ext}"))
    todo = [q for q in questions if have(q, "procedures", ".md") and (q["number"] in only if only else ("--redo" in sys.argv or not have(q, "specs", ".json")))]
    if not todo: print("nothing to do (no procedures, or every one already has a spec: use --redo)"); return
    # the procedures must pass their own check first: Luna only arranges, it must not inherit wrong maths
    code, out, _ = node("check_procedures.js", chapter, *[q["number"] for q in todo])
    bad = {l.split(":")[0] for l in out.splitlines() if "problem" in l and not l.startswith(" ") and "with problems" not in l}
    if bad: print(out); print(f"skipping {len(bad)} procedure(s) with problems: fix them first (check_procedures.js)")
    todo = [q for q in todo if q["number"] not in bad]
    os.makedirs(os.path.join(HERE, "specs", chapter), exist_ok=True)
    system = system_prompt()
    if "--dry" in sys.argv:
        p = os.path.join(HERE, "specs", chapter, "_prompt.md"); open(p, "w", encoding="utf8").write(system)
        print(f"system prompt: {len(system)} characters (about {len(system) // 4} tokens) -> {p}; {len(todo)} question(s) would be sent"); return
    from backend.services.llm_providers import get_chat_client
    client = get_chat_client("openai")
    print(f"{len(todo)} question(s) -> {MODEL}, {WORKERS} at a time", flush=True)
    with ThreadPoolExecutor(WORKERS) as ex:
        results = dict(ex.map(lambda q: arrange(client, chapter, q, system), todo))
    rp = os.path.join(HERE, "specs", chapter, "report.json")
    report = json.load(open(rp, encoding="utf8")) if os.path.exists(rp) else {}
    report.update(results)
    json.dump(dict(sorted(report.items(), key=lambda kv: [int(x) for x in kv[0].split(".")])), open(rp, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    tin = sum(c.get("in", 0) for r in results.values() for c in r["calls"]); tout = sum(c.get("out", 0) for r in results.values() for c in r["calls"])
    ok = sum(r["status"] == "ok" for r in results.values())
    print(f"\n{ok} of {len(results)} ok, {len(results) - ok} need review. Tokens: {tin} in, {tout} out. Report: {rp}")


if __name__ == "__main__":
    main()
