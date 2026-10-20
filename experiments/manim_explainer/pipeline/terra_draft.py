"""Ask Terra to draft a spec, check it, and send the errors back until it passes.

    python terra_draft.py jobs/foo.json            -> specs/<id>.json + logs/<id>.terra.json

A job file holds what the question bank would supply:
  {"id", "kind", "statement", "source_text", "answer_key": {...}, "answer_names": "...",
   "hint": optional extra instructions}
The answer key is never shown to the checker through Terra: it is passed to the checker separately.
"""
import json, os, re, sys, time, pathlib
from dotenv import load_dotenv
from openai import OpenAI
from check_spec import check
from preflight import preflight

HERE = pathlib.Path(__file__).resolve().parent
load_dotenv(os.path.expanduser("~/projects/questions_extraction/.env"))
MODEL = os.environ.get("SPEC_MODEL", "gpt-5.6-terra")
MAX_ROUNDS = 4


def extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?|```$", "", text, flags=re.M).strip()
    start, end = text.find("{"), text.rfind("}")
    return json.loads(text[start:end + 1])


def main(job_path):
    job = json.load(open(job_path))
    guide = (HERE / "SPEC_GUIDE.md").read_text()
    example = (HERE / "specs" / "deriv_kinematic_eqs.json").read_text()
    client = OpenAI()
    system = (guide + "\n\n## A complete, passing example (a derivation)\n" + example)
    user = (f"Write the spec for this {job['kind']}.\n\nid: {job['id']}\n\n"
            f"Question / topic:\n{job['statement']}\n\n"
            f"Textbook text it comes from:\n{job.get('source_text', '')}\n\n"
            f"Answers (use exactly these symbol names in `answers` and `knowns`): {job['answer_names']}\n"
            f"Answer key: {json.dumps(job['answer_key'])}\n\n{job.get('hint', '')}")
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    log = {"model": MODEL, "rounds": [], "usage": {"input": 0, "output": 0, "reasoning": 0}}
    spec, report = None, None
    for rnd in range(1, MAX_ROUNDS + 1):
        t0 = time.time()
        resp = client.chat.completions.create(model=MODEL, reasoning_effort="medium",
                                              max_completion_tokens=24000, messages=messages)
        text = resp.choices[0].message.content or ""
        u = resp.usage
        rs = getattr(getattr(u, "completion_tokens_details", None), "reasoning_tokens", 0) or 0
        log["usage"]["input"] += u.prompt_tokens
        log["usage"]["output"] += u.completion_tokens
        log["usage"]["reasoning"] += rs
        try:
            spec = extract_json(text)
            spec["id"] = job["id"]
            report = check(spec, job["answer_key"])
            if not report["errors"]:
                report["errors"] = preflight(spec)      # LaTeX must compile too
        except Exception as ex:
            report = {"errors": [f"output is not valid JSON: {ex}"], "warnings": [], "needs_review": []}
        log["rounds"].append({"round": rnd, "secs": round(time.time() - t0, 1),
                              "in": u.prompt_tokens, "out": u.completion_tokens, "reasoning": rs,
                              "errors": report["errors"], "warnings": report["warnings"]})
        print(f"round {rnd}: {len(report['errors'])} errors, {len(report['warnings'])} warnings, "
              f"{u.prompt_tokens}+{u.completion_tokens} tokens, {time.time() - t0:.0f}s")
        for e in report["errors"][:8]:
            print("   E", e)
        if not report["errors"]:
            break
        messages.append({"role": "assistant", "content": text})
        messages.append({"role": "user", "content":
                         "The checker found these errors. Return the COMPLETE corrected JSON only.\n- "
                         + "\n- ".join(report["errors"])
                         + ("\nWarnings (fix if easy):\n- " + "\n- ".join(report["warnings"][:10])
                            if report["warnings"] else "")})
    log["final"] = report
    log["passed"] = not report["errors"]
    (HERE / "logs").mkdir(exist_ok=True)
    json.dump(log, open(HERE / "logs" / f"{job['id']}.terra.json", "w"), indent=1)
    if spec is not None:
        json.dump(spec, open(HERE / "specs" / f"{job['id']}.json", "w"), indent=1, ensure_ascii=False)
    print(json.dumps({"passed": log["passed"], "usage": log["usage"],
                      "warnings": report["warnings"], "needs_review": report["needs_review"]}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
