"""Build a chapter's PYQ dataset from the agents' raw outputs, with full metadata. Nothing here touches the DB.

    python assemble.py <chapter-pyq-dir>

<chapter-pyq-dir> (e.g. experiments/qb_claude/um/pyq) holds:
  config.json      chapter, its DB topics and subtopics, and subtopic rules (see um/pyq/config.json)
  sources.json     {"jee_main": {shift: {paper_url, key_url, date, session, shift}}, "jee_advanced": {"<year>_<paper>": url}}
  raw/jm_*.json    classify-JEE-Main agent outputs (prompts/1_classify_jee_main.md); only this chapter's items are used
  raw/ja_*.json    transcribe-pages agent outputs (prompts/2_transcribe_pages.md)
  raw/solve2_*.json second solves (prompts/3_second_solve.md) for questions without an official key
  topic_map.json   optional {question_id: topic key} overrides (when the agents did not assign a topic)
  figures.json     {question_id: {file, origin, page, box}} for figures cropped from the papers
  review_notes.json optional {question_id: note} for questions a reviewer must decide on (e.g. borderline scope)
Writes pyq.json (one record per question) and prints a summary.

Every record starts at review.status = "pending_review" and review.publish = false. Flags say why a question
needs more than a routine look: an answer we derived (no official key), a convention-dependent answer, a figure
cropped from an official paper (reuse rights), or a reviewer note.
"""
import glob
import json
import os
import re
import sys

LETTERS = "ABCDE"
MONTHS = {m: f"{i:02d}" for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def load(path, default=None):
    return json.load(open(path)) if os.path.exists(path) else default


def subtopic_for(cfg, topic, text):
    t = cfg["topics"][topic]
    for rx, name in t.get("subtopic_rules", []):
        if re.search(rx, text, re.I):
            return {"id": t["subtopics"][name], "name": name, "basis": f"rule /{rx}/"}
    name = t["default_subtopic"]
    return {"id": t["subtopics"][name], "name": name, "basis": "topic default"}


def main():
    d = sys.argv[1]
    cfg, src = load(os.path.join(d, "config.json")), load(os.path.join(d, "sources.json"))
    topic_map = load(os.path.join(d, "topic_map.json"), {})
    figures = load(os.path.join(d, "figures.json"), {})
    notes = load(os.path.join(d, "review_notes.json"), {})
    second = {s["ref"]: s for f in glob.glob(os.path.join(d, "raw", "solve2_*.json")) for s in load(f)}
    out = []

    def record(qid, source, topic, q, stem, options, qtype, answer):
        text = f"{q.get('skill', '')} {stem}"
        flags = []
        if answer["status"] == "independently_derived":
            flags.append("answer_independently_derived: no official key; matching solves are a screen, not "
                         "validation; needs a subject-expert check")
        if answer.get("convention_note"):
            flags.append("convention_or_method_note: read answer.convention_note")
        if any(str(s.get("check", "")).startswith("disagree") for s in answer["solves"]):
            flags.append("solver_disagrees_with_official_key")
        fig = figures.get(qid)
        if fig and fig.get("origin") == "cropped_from_official_paper":
            flags.append("figure_cropped_from_official_paper: check reuse rights or redraw with the figure tools")
        if qid in notes:
            flags.append("reviewer_decision_needed: " + notes[qid])
        out.append({
            "id": qid,
            "chapter": {"id": cfg["chapter_id"], "name": cfg["chapter"], "ncert": cfg["ncert_code"]},
            "topic": {"key": topic, "db_topic_id": cfg["topics"][topic]["db_topic_id"],
                      "name": cfg["topics"][topic]["db_topic_name"]},
            "subtopic": subtopic_for(cfg, topic, text),
            "secondary_chapter": q.get("secondary") or q.get("secondary_chapter"),
            "skill": q.get("skill"),
            "source": source,
            "qtype": qtype, "stem": stem, "options": options,
            "figure": fig, "figure_note": q.get("figure"),
            "answer": answer,
            "review": {"status": "pending_review", "publish": False, "flags": flags},
        })

    # JEE Main: keys come from the NTA final key, matched by question and option IDs (jm_crops.py)
    for f in sorted(glob.glob(os.path.join(d, "raw", "jm_*.json"))):
        for q in load(f):
            if not str(q.get("primary", "")).startswith(cfg["ncert_code"]):
                continue
            m = re.search(r"\((\d+) (\w+), shift (\d)\) Q(\d+)", q["ref"])
            day, mon, sh, qno = m.groups()
            code = f"{MONTHS[mon[:3]]}{int(day):02d}s{sh}"
            s = src["jee_main"][code]
            qid = f"pyq-jm-{s['year']}-{code}-{int(qno):02d}"
            mcq = q["type"] == "MCQ"
            key = q.get("official_key_option_index") if mcq else q.get("official_key_value")
            ans = {"value": LETTERS[key] if mcq and key is not None else key,
                   "status": "official" if key is not None else "missing",
                   "official_source": "NTA final answer key, matched by question ID and option ID",
                   "official_key_raw": key, "convention_note": None,
                   "solves": [{"by": "agent (classifier)", "check": q.get("key_check")}]}
            source = {"exam": "JEE Main", "year": s["year"], "session": s["session"], "date": s["date"],
                      "shift": s["shift"], "question_number": int(qno), "paper_url": s["paper_url"],
                      "key_url": s["key_url"], "obtained_from": "official (jeemain.nta.nic.in)"}
            record(qid, source, q.get("topic") or topic_map[qid], q, q["stem"], q["options"],
                   "single correct" if mcq else "numerical", ans)

    # JEE Advanced / IIT-JEE: keys printed in the paper or in the official key PDF, else ours
    for f in sorted(glob.glob(os.path.join(d, "raw", "ja_*.json"))):
        for q in load(f):
            y, p, n = int(q["year"]), int(q["paper"]), int(q["qno"])
            qid = f"pyq-ja-{y}-{p}-{n:02d}"
            off = q.get("official_key")
            s2 = second.get(q["ref"])
            solves = [{"by": "agent (transcriber)", "answer": q.get("our_answer"), "check": q.get("key_check")}]
            if s2:
                solves.append({"by": s2.get("by", "agent (independent second solve)"), "answer": s2.get("answer"),
                               "transcription_issues": s2.get("transcription_issues")})
            ans = {"value": q.get("our_answer"),
                   "status": "official" if off else "independently_derived",
                   "official_source": off if off else None,
                   "convention_note": q.get("convention_note") or (s2 or {}).get("convention_note") or None,
                   "solves": solves}
            source = {"exam": "JEE Advanced" if y >= 2013 else "IIT-JEE", "year": y, "paper": p,
                      "question_number": n, "paper_url": src["jee_advanced"][f"{y}_{p}"],
                      "obtained_from": "official (jeeadv.ac.in archive)"}
            record(qid, source, q.get("topic") or topic_map[qid], q, q["stem"], q["options"], q["qtype"], ans)

    # NEET (UG): NTA publishes keys but not papers, so booklets come from elsewhere (sources.json "neet" says
    # where); the official answer is looked up in the NTA key for the booklet's code (neet_keys.py output).
    for f in sorted(glob.glob(os.path.join(d, "raw", "neet_*.json"))):
        for q in load(f):
            s = src["neet"][q["booklet"]]
            code, n = str(q["booklet_code"]), int(q["qno"])
            keys = load(os.path.join(d, s["key_json"]), {}) if s.get("key_json") else {}
            off = (keys.get(code) or {}).get(str(n))
            qid = f"pyq-neet-{int(q['year'])}-{code}-{n:03d}"
            s2 = second.get(q["ref"])
            solves = [{"by": "agent (transcriber)", "answer": q.get("our_answer")}]
            if s2:
                solves.append({"by": s2.get("by", "agent (independent second solve)"), "answer": s2.get("answer"),
                               "transcription_issues": s2.get("transcription_issues")})
            if off is not None:
                agree = str(q.get("our_answer")) in str(off).split(",")
                solves[0]["check"] = "agree" if agree else f"disagree: official {off}"
            ans = {"value": off if off is not None else q.get("our_answer"),
                   "status": s.get("key_status", "official") if off is not None else "independently_derived",
                   "official_source": f"{s['key_name']}, booklet code {code}, Q{n}" if off is not None else None,
                   "convention_note": q.get("convention_note") or None, "solves": solves}
            source = {"exam": "NEET (UG)", "year": int(q["year"]), "exam_date": q.get("exam_date"),
                      "booklet_code": code, "question_number": n, "paper_url": s["paper_url"],
                      "key_url": s.get("key_url"), "obtained_from": s["obtained_from"]}
            record(qid, source, q.get("topic") or topic_map[qid], q, q["stem"], q["options"], q.get("qtype", "single correct"), ans)
            out[-1]["review"]["flags"].append("paper_from_third_party_archive: compare the transcription with another "
                                              "copy of the booklet before use")
            if ans["status"] == "provisional":
                out[-1]["review"]["flags"].append("answer_from_provisional_key: no final key published for this booklet")

    out.sort(key=lambda r: (r["topic"]["key"], r["source"]["exam"], r["source"]["year"], r["id"]))
    json.dump(out, open(os.path.join(d, "pyq.json"), "w"), indent=1, ensure_ascii=False)
    from collections import Counter
    print(len(out), "questions")
    print("by exam:", dict(Counter(r["source"]["exam"] for r in out)))
    print("by topic:", dict(Counter(r["topic"]["key"] for r in out)))
    print("answers:", dict(Counter(r["answer"]["status"] for r in out)))
    print("flags:", dict(Counter(f.split(":")[0] for r in out for f in r["review"]["flags"])))


if __name__ == "__main__":
    main()
