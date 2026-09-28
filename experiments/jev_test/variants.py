"""
Step 3: run the baseline and each Jev variant from the SAME snapshot (same captions, windows, Muse descriptions,
teaching units, chapter index, thresholds). Only the decision step under test changes.

    python experiments/jev_test/variants.py              # all runs
    python experiments/jev_test/variants.py B J1          # selected runs

Runs
  B    baseline: production match_pieces -> adjudicate (Muse) -> discover (Muse) -> consolidate
  B2   the baseline again: Muse's run-to-run noise floor (B vs B2 disagreement)
  J1   Jev replaces the Muse adjudicator: same unsure units, same top-5 candidates + NEW, one Choice per unit
  J2   Jev decides every unit: one Choice over ALL chapter subtopics + NEW (embedding accept step bypassed)
  J3   B's topic decisions unchanged; Jev moves each topic boundary to the caption line where the new topic starts

Outputs: out/runs/<run>/{units,windows,rows,calls}.json and out/runs/<run>/summary.json
"""

import copy
import json
import os
import re
import sys
import time

import numpy as np

from common import (OUT, JevClient, MuseLLM, CURRENT_RUN, patch_embeddings, save, load, spent, check_budget)

J3_MIN_CONFIDENCE = 0.5   # a boundary is moved only when Jev's choice has at least this confidence (fixed up front)
J3_SPAN_SEC = 90          # candidate caption lines: boundary +/- 90 s (half a window each side)


# ---------------------------------------------------------------------------
# snapshot
# ---------------------------------------------------------------------------

def load_snapshot():
    idx = load("snapshot/index.json")
    arr = np.load(os.path.join(OUT, "snapshot", "index_arrays.npz"))
    idx.update(S=arr["S"], C=arr["C"], chunk_sub=arr["chunk_sub"])
    return idx, load("snapshot/units.json"), load("snapshot/windows.json"), load("snapshot/captions.json"), load("snapshot/meta.json")


def sub_label(s):
    return f"{s['topic_name']} > {s['name']}" if s["name"] != s["topic_name"] else s["name"]


# ---------------------------------------------------------------------------
# Jev decision steps
# ---------------------------------------------------------------------------

def jev_choose(jev: JevClient, units, idx, which, candidates_of, stage):
    """One Choice per unit in ``which``; options = candidates_of(unit) subtopic indices + NEW."""
    from typesafe_sdk import Choice
    subs = idx["subs"]
    state = {"parts": {}}
    qs = {}
    for k in which:
        u = units[k]
        opts = {subs[j]["key"]: sub_label(subs[j]) for j in candidates_of(u)}
        opts["NEW"] = "None of these: the lecture part teaches a concept that is missing from this list"
        quotes = [e["quote"] for e in u.get("evidence") or [] if e.get("found")][:3]
        state["parts"][f"u{k}"] = {"kind": u["type"], "summary": u["summary"], "concepts": u["keywords"],
                                   "quotes_from_lecture": quotes}
        qs[f"u{k}"] = Choice(instructions=f"Which chapter subtopic does the lecture part `parts.u{k}` actually teach? "
                                          "Judge by what is taught, not by shared words.", criteria=opts)
    answers = {}
    keys = list(qs)
    for b in range(0, len(keys), 25):
        answers.update(jev.ask(stage, state, {q: qs[q] for q in keys[b:b + 25]}))
    by_key = {s["key"]: j for j, s in enumerate(subs)}
    for k in which:
        a = answers[f"u{k}"]
        u = units[k]
        u["jev"] = {"choice": a.choice, "confidence": round(a.confidence, 4),
                    "probabilities": {c: round(p, 4) for c, p in a.probabilities.items()}}
        if a.choice == "NEW":
            u["status"] = "new"
            u["decider"] = "jev: NEW"
            continue
        else:
            u.update(sub_idx=by_key[a.choice], status="matched", method="llm")  # 'llm' keeps production smoothing rules
            u["decider"] = "jev"


def refine_boundaries(jev: JevClient, units, captions, idx):
    """J3: for each change of topic between adjacent units, Jev picks the caption line where the new topic starts."""
    from typesafe_sdk import Choice
    from backend.services import video_auto_ingest as vai
    snippets = captions["snippets"]
    seq = sorted([u for u in units if u["type"] != "offtopic" and vai._entity(u, idx)], key=lambda u: u["start"])
    moves = []
    for a, b in zip(seq, seq[1:]):
        if vai._entity(a, idx)[0] == vai._entity(b, idx)[0] or b["start"] - a["end"] > 5:
            continue
        t = b["start"]
        lines = [s for s in snippets if t - J3_SPAN_SEC <= s["start"] < t + J3_SPAN_SEC]
        if len(lines) < 3:
            continue
        lines = lines[:200]
        tagged = "\n".join(f"L{i:03d}| [{vai.hms(s['start'])}] {s['text']}" for i, s in enumerate(lines))
        state = {"before": {"topic": vai._entity(a, idx)[1], "what_is_taught": a["summary"]},
                 "after": {"topic": vai._entity(b, idx)[1], "what_is_taught": b["summary"]},
                 "transcript_lines": tagged}
        q = {"start": Choice(instructions="In `transcript_lines` (a Hindi/Hinglish lecture), at which line does the "
                                          "teacher stop teaching `before` and begin teaching `after`?",
                             criteria={f"L{i:03d}": None for i in range(len(lines))})}
        ans = jev.ask("boundary", state, q)["start"]
        i = int(ans.choice[1:])
        new_t = int(lines[i]["start"])
        rec = {"before_unit": a["start"], "after_unit": b["start"], "old": t, "proposed": new_t,
               "confidence": round(ans.confidence, 4), "line": lines[i]["text"],
               "applied": ans.confidence >= J3_MIN_CONFIDENCE and a["start"] < new_t < b["end"]}
        if rec["applied"]:
            a["end"], b["start"] = new_t, new_t
            b["boundary_moved_from"] = t
        moves.append(rec)
    return moves


# ---------------------------------------------------------------------------
# one run
# ---------------------------------------------------------------------------

def run(name: str, idx, units0, windows, captions, meta):
    from backend.services import video_auto_ingest as vai
    CURRENT_RUN[0] = name
    units = copy.deepcopy(units0)
    muse, jev = MuseLLM(name), JevClient(name)
    t0 = time.perf_counter()
    timing = {}
    extra = {}

    if name == "J3":  # B's decisions, then boundary refinement only
        b_units = load("runs/B/units.json")
        for u, bu in zip(units, b_units):
            for k in ("sub_idx", "status", "method", "decider", "score", "margin", "book_support", "proposal_key"):
                if bu.get(k) is not None:
                    u[k] = bu[k]
            if bu.get("candidates_raw"):
                u["candidates"] = [tuple(c) for c in bu["candidates_raw"]]
            if bu.get("smoothed"):
                u["smoothed"] = True
        proposals = {p["key"]: p for p in load("runs/B/proposals.json")}
        for u in units:
            if u.get("status") == "proposed":
                u["proposal"] = proposals[u["proposal_key"]]
        t = time.perf_counter()
        extra["boundary_moves"] = refine_boundaries(jev, units, captions, idx)
        timing["boundary"] = time.perf_counter() - t
        props = list(proposals.values())
    else:
        t = time.perf_counter()
        P = vai.match_pieces(units, idx)
        timing["match"] = time.perf_counter() - t
        for u in units:
            if u.get("method") == "embedding":
                u["decider"] = "embedding"
        t = time.perf_counter()
        if name in ("B", "B2"):
            vai.adjudicate(units, idx, muse, P)
            for u in units:
                if u.get("method") in ("llm", "llm_block"):
                    u["decider"] = "muse"
                elif u.get("status") == "new":
                    u["decider"] = "muse: NEW"
                elif u.get("method") == "fallback" and "decider" not in u:
                    u["decider"] = "fallback (top embedding candidate, no LLM answer)"
        elif name == "J1":
            unsure = [k for k, u in enumerate(units) if u.get("status") == "unsure"]
            jev_choose(jev, units, idx, unsure, lambda u: [j for j, _ in u["candidates"]], "adjudicate")
        elif name == "J2":
            todo = [k for k, u in enumerate(units) if u["type"] != "offtopic" and u.get("status") != "skip"]
            for k in todo:
                units[k].pop("decider", None)
            jev_choose(jev, units, idx, todo, lambda u: range(len(idx["subs"])), "classify all")
        timing["decide"] = time.perf_counter() - t
        t = time.perf_counter()
        props = vai.discover(units, P, idx, muse)
        timing["discover"] = time.perf_counter() - t
        for u in units:
            if u.get("method") == "discovered_existing":
                u["decider"] = (u.get("decider") or "") + " -> discover mapped to existing"
            if u.get("method") == "fallback" and u.get("status") == "matched" and str(u.get("decider")).endswith("NEW"):
                u["decider"] = (u.get("decider") or "") + " -> folded (small discovery)"
        for i, p in enumerate(props):
            p["key"] = f"P{i}"
        for u in units:
            if u.get("status") == "proposed":
                u["proposal_key"] = u["proposal"]["key"]

    t = time.perf_counter()
    rows = vai.consolidate(units, idx, meta["duration_sec"])
    timing["consolidate"] = time.perf_counter() - t
    seconds = time.perf_counter() - t0

    subs = idx["subs"]
    out_units = []
    for k, u in enumerate(units):
        ent = vai._entity(u, idx) if u.get("status") in ("matched", "proposed") else None
        out_units.append({
            "unit": k, "start": u["start"], "end": u["end"], "start_hms": vai.hms(u["start"]), "end_hms": vai.hms(u["end"]),
            "type": u["type"], "kind": u["kind"], "summary": u["summary"], "keywords": u["keywords"],
            "evidence": u.get("evidence"), "needs_check": u.get("needs_check"),
            "candidates": [{"key": subs[j]["key"], "label": sub_label(subs[j]), "score": round(s, 4)} for j, s in u.get("candidates") or []],
            "score": u.get("score"), "margin": u.get("margin"), "status": u.get("status"), "method": u.get("method"),
            "decider": u.get("decider") or ("rule: offtopic, skipped" if u["type"] == "offtopic" else None),
            "jev": u.get("jev"), "smoothed": u.get("smoothed", False), "boundary_moved_from": u.get("boundary_moved_from"),
            "final_topic": ent[1] if ent else None, "final_subtopic": ent[3] if ent else None,
            "final_subtopic_key": subs[u["sub_idx"]]["key"] if u.get("status") == "matched" else None,
            "is_new": u.get("status") == "proposed",
            "sub_idx": u.get("sub_idx"), "proposal_key": u.get("proposal_key"),
            "candidates_raw": u.get("candidates"), "book_support": u.get("book_support"),
        })
    folder = f"runs/{name}"
    save(f"{folder}/units.json", out_units)
    save(f"{folder}/proposals.json", [{k: v for k, v in p.items() if k != "members"} for p in props])
    save(f"{folder}/rows.json", rows)
    save(f"{folder}/windows.json", [{
        "window": w["i"], "start": vai.hms(w["start"]), "end": vai.hms(w["end"]), "raw_text": w["text"],
        "units": [x for x in out_units if x["start"] < w["end"] and x["end"] > w["start"]]} for w in windows])
    save(f"{folder}/calls.json", {"muse": muse.calls, "jev": jev.calls, **extra})
    summary = {
        "run": name, "seconds_total": round(seconds, 2), "seconds_by_stage": {k: round(v, 2) for k, v in timing.items()},
        "muse_calls": len(muse.calls), "muse_in": sum(c["in"] for c in muse.calls), "muse_out": sum(c["out"] for c in muse.calls),
        "jev_calls": len(jev.calls), "jev_questions": sum(c["questions"] for c in jev.calls),
        "jev_in": sum(c["in"] for c in jev.calls),
        "deciders": {}, "rows": len(rows), "proposals": len(props),
    }
    for x in out_units:
        summary["deciders"][x["decider"] or "none"] = summary["deciders"].get(x["decider"] or "none", 0) + 1
    if extra.get("boundary_moves") is not None:
        bm = extra["boundary_moves"]
        summary["boundaries"] = {"considered": len(bm), "moved": sum(m["applied"] for m in bm),
                                 "median_shift_sec": float(np.median([abs(m["proposed"] - m["old"]) for m in bm if m["applied"]])) if any(m["applied"] for m in bm) else 0}
    save(f"{folder}/summary.json", summary)
    print(f"{name}: {summary['seconds_total']}s, muse {summary['muse_calls']} calls, jev {summary['jev_calls']} calls "
          f"({summary['jev_questions']} q), deciders {summary['deciders']}; spent ${spent():.4f}")
    return summary


def main():
    patch_embeddings()
    names = sys.argv[1:] or ["B", "B2", "J1", "J2", "J3"]
    idx, units, windows, captions, meta = load_snapshot()
    for n in names:
        check_budget(0.006)
        run(n, idx, units, windows, captions, meta)


if __name__ == "__main__":
    main()
