"""Rulebook pilot: draft ORIGINAL questions from abstract rules + our own chapter chunk summaries (staging files only).

    python experiments/qb_rules/pilot_gen.py UM muse     # → out/UM.muse.drafts.json
    python experiments/qb_rules/pilot_gen.py UM terra    # needs OPENAI_API_KEY (not set on the VPS 2026-10-12)

Inputs to the model: the abstract rule fields, section titles + summaries + key terms of our NCERT chunks.
Never sent: chunk full text, Exemplar text, any publisher question, any database question, student data.
"""
import json, sys, time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from dotenv import load_dotenv  # noqa: E402
load_dotenv(ROOT / ".env")

CHAPTERS = {"UM": "22a92853-a286-4b55-bbe4-5af14603ecc7", "SL": "f4639796-d4a8-49ff-b761-032cde9d4ee2",
            "MP": "0c443508-6b4d-40ed-9b39-957189f55164"}
# Pilot batch picks (rulebook "Pilot Batches" spread). P01: 6 L1-L2, 3 L3, 1 L4; >=5 micro-skills; 1 A-R.
PICKS = {
    "UM": ["PHY-UM-01", "PHY-UM-05", "PHY-UM-02", "PHY-UM-03", "PHY-UM-06", "PHY-UM-12",
           "PHY-UM-09", "PHY-UM-10", "PHY-UM-19", "PHY-UM-16"],
    "SL": ["PHY-SL-02", "PHY-SL-03", "PHY-SL-04", "PHY-SL-05", "PHY-SL-12", "PHY-SL-18",
           "PHY-SL-07", "PHY-SL-11", "PHY-SL-20", "PHY-SL-14"],
    "MP": ["PHY-MP-02", "PHY-MP-22", "PHY-MP-03", "PHY-MP-14", "PHY-MP-23", "PHY-MP-26",
           "PHY-MP-09", "PHY-MP-17", "PHY-MP-24", "PHY-MP-18"],
}
MODELS = {"muse": ("meta", "muse-spark-1.3-contributor", (0.10, 0.20)),
          "terra": ("openai", "gpt-5.6-terra", (None, None))}

SYSTEM = """You write ONE original physics question for Indian Class 11 students preparing for NEET/JEE Main.
You get an abstract design RULE and a short outline of the chapter. Design the question yourself from first-principles
physics; do not reproduce any textbook, exam or website question. Rules:
1. Exactly one option is correct under the assumptions you state. Four options (A-D) unless the rule says assertion-reason.
2. Every wrong option comes from the rule's named misconception (or a close variant) and is plainly false. Say which.
3. State every needed constant, convention and rounding rule in "assumptions".
4. The numbers must be your own and the situation must be new (not a number-swap of a textbook example).
5. Maths in $...$ LaTeX. Plain English for a 16-year-old.
6. "calc" is a list of arithmetic checks so code can verify you: each {"expr": "<python arithmetic using + - * / ** sqrt log10 and numbers>", "expected": <number>, "tol": <relative tolerance>}.
   Use [] only for purely conceptual questions. For dimension questions, put exponent arithmetic in calc where possible.
7. Return ONLY one JSON object with keys:
 "rule_id","section_number","question_type"("single_correct_mcq"|"numerical"|"assertion_reason"),"stem","options"(list of 4 strings; for assertion_reason the standard 4 options),
 "correct_index"(0-3),"answer_text","assumptions"(list),"solution_steps"(list of strings),"distractor_rationales"(list of 4: why each option is right/wrong and the misconception),
 "misconception_tag","difficulty_self_rating"(1-5),"calc"(list),"figure_needed"(false unless the rule needs a diagram; then "figure_spec": a short description).
No commentary, no code fences."""

def context(chapter):
    cache = HERE / "out" / f"{chapter}.context.json"
    if cache.exists():
        return json.loads(cache.read_text())
    from backend.services.supabase_service import get_supabase_client
    rows = get_supabase_client().table("textbook_chunks").select("section_number,summary,key_terms").eq("chapter_id", CHAPTERS[chapter]).execute().data
    seen, out = set(), []
    for r in sorted(rows, key=lambda r: [int(p) if p.isdigit() else 0 for p in str(r["section_number"] or "0").split(".")]):
        k = (r["section_number"], r["summary"])
        if k in seen: continue
        seen.add(k)
        out.append({"section": r["section_number"], "summary": r["summary"], "terms": (r["key_terms"] or [])[:6]})
    cache.write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out

def main(chapter, who):
    from backend.services.llm_providers import get_chat_client
    sys.path.insert(0, str(ROOT / "experiments" / "qb"))
    from muse_draft import parse_json  # bounded JSON repair already used by the earlier pilot
    provider, model, (pin, pout) = MODELS[who]
    rules = {r["rule_id"]: r for r in json.loads((HERE / "rules/physics_rules.json").read_text())["rules"]}
    ctx = context(chapter)
    client = get_chat_client(provider)
    drafts, calls = [], []
    for rid in PICKS[chapter]:
        r = rules[rid]
        keep = ("rule_id", "topic", "micro_skill", "difficulty_target", "reasoning_pattern", "misconception", "representation",
                "construction_instructions", "distractor_logic", "verification_method", "answer_uniqueness", "variation_dimensions")
        user = json.dumps({"rule": {k: r[k] for k in keep}, "chapter": r["chapter"], "chapter_outline": ctx}, ensure_ascii=False)
        t0 = time.time()
        kw = {"temperature": 0.5} if provider == "meta" else {"reasoning_effort": "medium"}
        resp = client.chat.completions.create(model=model, messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}], **kw)
        secs = time.time() - t0
        text = resp.choices[0].message.content or ""
        u = resp.usage
        try: d, err = parse_json(text), None
        except Exception as e: d, err = None, str(e)[:120]
        calls.append({"rule_id": rid, "seconds": round(secs, 1), "prompt_tokens": u.prompt_tokens, "completion_tokens": u.completion_tokens,
                      "cost_usd": round(u.prompt_tokens * pin / 1e6 + u.completion_tokens * pout / 1e6, 6) if pin else None, "parse_error": err})
        drafts.append({"rule_id": rid, "model": model, "provider": who, "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                       "draft": d, "raw": None if d else text[:2000], "status": "draft_unreviewed"})
        print(rid, "ok" if d else "PARSE FAIL", f"{secs:.0f}s", flush=True)
    (HERE / "out" / f"{chapter}.{who}.drafts.json").write_text(json.dumps({"chapter": chapter, "model": model, "calls": calls, "drafts": drafts}, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
