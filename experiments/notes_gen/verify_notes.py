"""
Checks a study note against its NCERT source section, chunk by chunk (no database writes).

    python experiments/notes_gen/verify_notes.py claude muse nano nano-med

Three checks per note version:
  1. keywords (code): does each must-have term from the source appear in the note?
  2. coverage (Jev): for every source statement, is it covered / partly / missing / contradicted in the note?
  3. fidelity (Jev): for every note block, does the source support it / go beyond it / contradict it?
Confidence below 0.7 = "needs a human look". Results go to frontend/notes/data/verify/<tag>.verify.json (the notes
page shows them in reviewer view) and a summary line per version to experiments/notes_gen/verify_runs.json.
"""

import json
import os
import re
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402

load_dotenv(os.path.join(ROOT, "backend", ".env"))

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "frontend", "notes", "data")
OUT = os.path.join(DATA, "verify")
JEV_MODEL = os.getenv("JEV_MODEL", "jev-1.13.0")
JEV_PRICE = 0.042  # $ per 1M input tokens, output free
UNSURE = 0.7

# Must-have terms of NCERT 2.3 (regex, case-insensitive). In production these would be extracted once per
# section (questions.keywords is empty for this topic).
KEYWORDS = {
    "acceleration": r"accelerat", "rate of change of velocity": r"rate of change of velocity|velocity changes",
    "with time (not distance)": r"with time|per unit time", "Galileo": r"galileo", "free fall": r"free[- ]?fall|falling",
    "average acceleration": r"average acceleration", "instantaneous acceleration": r"instantaneous acceleration",
    "Δv/Δt": r"\\Delta v|Δv", "SI unit m s⁻²": r"m\\?,?\s*s\^\{?-2|m/s\^?2|m\s*s⁻²|ms\^\{-2\}|metre per second squared",
    "slope of chord / straight line": r"chord|straight line (connecting|joining)",
    "slope of tangent": r"tangent", "limit Δt → 0": r"\\lim|limit", "dv/dt": r"dv\}?\{?\\?,?dt|dv/dt|\\frac\{dv\}\{dt\}",
    "change in speed or direction or both": r"direction", "positive / negative / zero": r"negative",
    "x–t curves upward / downward / straight": r"curv", "constant acceleration": r"constant acceleration|uniform acceleration",
    "v = v0 + at": r"v_0\s*\+\s*a\s*t|v_0 \+ at|v = u \+ at|v_0 \+ a t|v=v_0\+at",
    "area under v–t = displacement": r"area", "rectangle u × T": r"rectangle|u\s*\\times\s*T|uT",
    "graphs smooth, no abrupt change (kinks)": r"kink|smooth|abrupt|suddenly",
}


def flatten(b: dict) -> str:
    """The student-visible text of one block, as plain-ish text."""
    t = b.get("type")
    parts = []
    if t == "definition":
        parts = [b.get("term", ""), b.get("text", ""), b.get("latex", ""), b.get("own_words", "")]
    elif t == "formula":
        parts = [b.get("name", ""), b.get("latex", ""), b.get("note", "")] + [f"{s}: {m}" for s, m in b.get("where") or []]
    elif t == "example":
        parts = [b.get("problem", "")] + [st if isinstance(st, str) else " ".join([st.get("say") or ""] + list(st.get("math") or []))
                                          for st in b.get("steps") or []] + [b.get("answer", "")]
    elif t == "topper":
        parts = [b.get("prompt", ""), b.get("topper", ""), b.get("why", "")]
    elif t == "figure":
        parts = [b.get("caption", "")]
    elif t == "list":
        parts = [b.get("title", "")] + [x.get("text", "") + " " + " ".join(x.get("sub") or []) if isinstance(x, dict) else str(x)
                                        for x in b.get("items") or []]
    elif t == "table":
        parts = [b.get("title", ""), " | ".join(b.get("columns") or [])] + [" | ".join(map(str, r)) for r in b.get("rows") or []] + [b.get("caption", "")]
    elif t == "derivation":
        parts = [b.get("title", ""), b.get("given", "")] + [f"{s.get('latex', '')} ({s.get('why', '')})" for s in b.get("steps") or []] + [b.get("result", "")]
    elif t == "check":
        parts = [q.get("q", "") + " " + " / ".join(q.get("options") or []) + " — " + q.get("why", "") for q in b.get("questions") or []]
    else:
        parts = [b.get("text", "")]
    txt = " ".join(p for p in parts if p)
    txt = re.sub(r"\{\{[\w-]+\.[\w-]+\|(.+?)\}\}", r"\1", txt)
    return re.sub(r"==|__|\*\*", "", txt).strip()


def blocks_of(note: dict):
    for b in note.get("intro") or []:
        yield "intro", b
    for s in note.get("subtopics") or []:
        for b in s.get("blocks") or []:
            yield s.get("key"), b


def source_statements(text: str):
    """Split the PDF text into readable statements; drop page furniture and garbled formula fragments."""
    text = re.sub(r"Reprint \d{4}-\d{2}|PHYSICS\s*\d+|MOTION IN A STRAIGHT LINE \d+", " ", text)
    text = re.sub(r"\s+", " ", text)
    sents = re.split(r"(?<=[.!?])\s+(?=[A-Z(])", text)
    out = []
    for s in sents:
        s = s.strip()
        words = re.findall(r"[A-Za-z]{3,}", s)
        if len(words) < 6:
            continue
        out.append(s[:600])
    return out


class Jev:
    def __init__(self):
        from typesafe_sdk import TypeSafeClient
        self.client = TypeSafeClient(api_key=(os.getenv("JEV_API_KEY") or os.getenv("TYPESAFE_API_KEY")).strip(),
                                     model=JEV_MODEL, timeout=180.0)
        self.usage = []

    def ask(self, stage, state, questions, per_request=40):
        answers, keys = {}, list(questions)
        for i in range(0, len(keys), per_request):
            chunk = {k: questions[k] for k in keys[i:i + per_request]}
            t0 = time.perf_counter()
            r = self.client.system_one(state=state, questions=chunk)
            self.usage.append({"stage": stage, "questions": len(chunk), "input_tokens": r.usage.input_tokens,
                               "seconds": round(time.perf_counter() - t0, 2)})
            answers.update(r.answers)
        return answers


def verify(tag: str, jev: Jev, statements):
    from typesafe_sdk import Choice
    note = json.load(open(os.path.join(DATA, f"phy11-ch2-acceleration.{tag}.note.json"), encoding="utf-8"))
    blocks = [(sub, b) for sub, b in blocks_of(note)]
    note_text = {b["id"]: flatten(b) for _, b in blocks if b.get("id")}
    joined = "\n".join(note_text.values())

    # 1. keywords, in code
    kw = {name: bool(re.search(rx, joined, re.I)) for name, rx in KEYWORDS.items()}

    # 2. coverage: every source statement against the whole note
    cov_q = {f"s{i:02d}": Choice(
        instructions=f"The study note (`note`) was written from a textbook section. How does the note deal with "
                     f"textbook statement `statements.s{i:02d}`?",
        criteria={"covered": "The note states or clearly explains the same idea correctly",
                  "partly": "The note touches the idea but leaves out an important part of it",
                  "missing": "The note does not mention this idea at all",
                  "contradicted": "The note says something that disagrees with this statement"})
        for i in range(len(statements))}
    t0 = time.perf_counter()
    cov = jev.ask(f"{tag} coverage", {"note": note_text, "statements": {f"s{i:02d}": s for i, s in enumerate(statements)}}, cov_q)

    # 3. fidelity: every note block against the source section
    src = " ".join(statements)
    fid_ids = [bid for bid, t in note_text.items() if len(t) > 12]
    fid_q = {bid: Choice(
        instructions=f"A study note was written from `textbook` for Class 11 students. How does `textbook` relate to "
                     f"note block `blocks.{bid}`? Judge the physics claims, not the writing style.",
        criteria={"supported": "The textbook states it or it follows directly from what the textbook says",
                  "beyond": "It goes beyond the textbook (extra examples, exam tips, standard physics) without "
                            "disagreeing with it",
                  "contradicted": "It disagrees with the textbook or states wrong physics"})
        for bid in fid_ids}
    fid = jev.ask(f"{tag} fidelity", {"textbook": src, "blocks": {b: note_text[b] for b in fid_ids}}, fid_q)
    secs = round(time.perf_counter() - t0, 1)

    result = {
        "tag": tag, "model": JEV_MODEL,
        "keywords": kw,
        "coverage": {k: {"statement": statements[int(k[1:])], "verdict": a.choice, "confidence": round(a.confidence, 3),
                         "p": {o: round(v, 3) for o, v in a.probabilities.items()}} for k, a in cov.items()},
        "blocks": {k: {"verdict": a.choice, "confidence": round(a.confidence, 3),
                       "p": {o: round(v, 3) for o, v in a.probabilities.items()}} for k, a in fid.items()},
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"{tag}.verify.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=1)

    cv = [c["verdict"] for c in result["coverage"].values()]
    bv = [b["verdict"] for b in result["blocks"].values()]
    unsure = sum(1 for x in list(result["coverage"].values()) + list(result["blocks"].values()) if x["confidence"] < UNSURE)
    summary = {"tag": tag, "keywords_found": f"{sum(kw.values())}/{len(kw)}",
               "keywords_missing": [k for k, v in kw.items() if not v],
               "coverage": {v: cv.count(v) for v in ("covered", "partly", "missing", "contradicted")},
               "blocks": {v: bv.count(v) for v in ("supported", "beyond", "contradicted")},
               "contradicted_blocks": [k for k, b in result["blocks"].items() if b["verdict"] == "contradicted"],
               "unsure": unsure, "seconds": secs}
    return summary


if __name__ == "__main__":
    tags = sys.argv[1:] or ["claude", "muse", "nano", "nano-med"]
    statements = source_statements(open(os.path.join(HERE, "source_2_3.txt"), encoding="utf-8").read())
    print(f"{len(statements)} source statements")
    jev = Jev()
    runs = []
    for tag in tags:
        start = len(jev.usage)
        s = verify(tag, jev, statements)
        u = jev.usage[start:]
        s["jev_input_tokens"] = sum(x["input_tokens"] for x in u)
        s["jev_usd"] = round(s["jev_input_tokens"] / 1e6 * JEV_PRICE, 6)
        runs.append(s)
        print(json.dumps(s, ensure_ascii=False))
    path = os.path.join(HERE, "verify_runs.json")
    old = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(old + runs, fh, ensure_ascii=False, indent=1)
