"""Surface realisation: the LLM writes the words of the stem around a fixed Problem record.

The writer never sees the answer, the options or the solution. All numbers, formulas and units reach the stem through
slots that code fills, so the writer cannot change a value. What it can still get wrong (drop a slot, add a number,
reveal the tested rule, add a false physical claim, ask a different question) is what verify.py checks.
"""
import json
import re

import llm

WRITER = "muse-spark-1.3-contributor"  # the same model as v1/v2, so the comparison isolates the architecture

SYSTEM = """You write the question text (stem) of ONE multiple-choice physics question for Indian Class 11 students
preparing for NEET or JEE Main. Code has already fixed the physics, every number, the answer and the options. You only
write clear English around fixed pieces called slots.

Rules:
1. Insert every slot exactly once, written as {slot_name}. Slots already contain all numbers, symbols, formulas and
   units. Write NO digits, numbers, formulas, units or LaTeX yourself.
2. Make every item in must_state clear in your own words (unless it says a slot already states it).
3. Never reveal anything in must_not_state, even as a hint or a reminder: that is exactly what the question tests.
4. Do not add facts, instruments, assumptions or physics claims that are not in the slots or the situation.
5. End with one question sentence that asks for exactly: the "ask" field. Do not list options.
6. Keep it short (one to three sentences unless the slots need more). Plain, neutral English for a 16-year-old.
   No people's names, no story padding.
Return ONLY a JSON object: {"stem": "...", "scenario_words": ["3 to 5 nouns naming the situation"]}"""


def writer_payload(p, avoid=None):
    return {"situation": p["brief"]["situation"], "how_to_write": p["brief"]["write"],
            "slots": [{"name": f["slot"], "means": f["meaning"], "renders_as": f["tex"]} for f in p["facts"]],
            "ask": p["ask"],
            "must_state": [m["say"] for m in p["must_state"]],
            "must_not_state": [m["say"] for m in p["must_not_state"]],
            **({"previous_attempt_problems": avoid} if avoid else {})}


SLOT = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")


def fill(template, p):
    """Replace {slot} with the code-rendered text. Unknown slot names are left visible (caught by verify)."""
    facts = {f["slot"]: f["tex"] for f in p["facts"]}
    return SLOT.sub(lambda m: facts.get(m.group(1), m.group(0)), template)


def write(p, tag, avoid=None, temperature=0.7):
    out, raw = llm.call(WRITER, SYSTEM, json.dumps(writer_payload(p, avoid), ensure_ascii=False), f"write:{tag}", temperature=temperature)
    if not out or not isinstance(out.get("stem"), str):
        return None, raw
    tpl = out["stem"].strip()
    tpl = tpl[:1].upper() + tpl[1:]
    return {"template": tpl, "stem": fill(tpl, p), "scenario_words": out.get("scenario_words", [])}, raw
