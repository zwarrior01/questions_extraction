"""Measurement ledger for the validation experiments (owner request, 2026-10-13).

(experiments/qb/usage/session_usage.py summarises a whole transcript by tool; this file measures per experiment phase.)

Three kinds of cost go into ledger/ledger.jsonl, never added together across kinds:
  ai_call       every model call made by experiment code (from v3/llm.py USAGE rows), priced from ledger/prices.json
  agent         Claude Code agent work (this session and any subagent), measured from the session transcript between
                phase markers, deduplicated by message id; tokens are exact, USD is API-equivalent at reported prices
  human         the owner's review minutes, imported from the review sheets' own timers

    python measure.py mark <experiment> <phase> start|end [note]
    python measure.py agent <experiment> <phase> [transcript.jsonl ...]   # sums agent tokens between the phase's markers
    python measure.py human <experiment> <results.json>                 # imports a review sheet's saved results
    python measure.py report                                            # totals per experiment and kind
"""
import glob
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).parent
LEDGER = HERE / "ledger" / "ledger.jsonl"
PRICES = json.loads((HERE / "ledger" / "prices.json").read_text())["models"]
SESSION_DIR = Path.home() / ".claude/projects/-home-san-projects-questions-extraction"


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def append(row):
    row.setdefault("ts", now())
    with LEDGER.open("a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def rows():
    return [json.loads(l) for l in LEDGER.read_text().splitlines() if l.strip()] if LEDGER.exists() else []


def price(model, tin, tout, cache_read=0, cache_write=0):
    p = PRICES.get(model)
    if not p:
        return None, "unpriced"
    usd = tin * p["in"] / 1e6 + tout * p["out"] / 1e6 + cache_read * p.get("cache_read", p["in"]) / 1e6 + cache_write * p.get("cache_write_1h", p["in"]) / 1e6
    return round(usd, 6), p["status"]


def log_ai_calls(experiment, phase, usage_rows):
    """usage_rows: v3/llm.py USAGE entries. One ledger row per call."""
    for u in usage_rows:
        usd, status = price(u["model"], u["in"], u["out"])
        append({"kind": "ai_call", "experiment": experiment, "phase": phase, "tag": u["tag"], "model": u["model"], "in": u["in"], "out": u["out"],
                "seconds": u["seconds"], "usd": usd, "price_status": status})


def _parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def agent_usage(start, end, transcripts):
    seen, tot = set(), {"turns": 0, "in": 0, "out": 0, "cache_read": 0, "cache_write": 0, "thinking": 0}
    models = set()
    for path in transcripts:
        for line in open(path):
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("type") != "assistant":
                continue
            m = d.get("message") or {}
            mid, u = m.get("id"), m.get("usage")
            if not u or mid in seen or not d.get("timestamp"):
                continue
            t = _parse_ts(d["timestamp"])
            if not (start <= t <= end):
                continue
            seen.add(mid)
            models.add(m.get("model"))
            tot["turns"] += 1
            tot["in"] += u.get("input_tokens", 0)
            tot["out"] += u.get("output_tokens", 0)
            tot["cache_read"] += u.get("cache_read_input_tokens", 0)
            tot["cache_write"] += u.get("cache_creation_input_tokens", 0)
            tot["thinking"] += (u.get("output_tokens_details") or {}).get("thinking_tokens", 0)
    return tot, sorted(m for m in models if m)


def cmd_mark(experiment, phase, edge, note=""):
    append({"kind": "marker", "experiment": experiment, "phase": phase, "edge": edge, "note": note})


def cmd_agent(experiment, phase, transcripts):
    marks = [r for r in rows() if r["kind"] == "marker" and r["experiment"] == experiment and r["phase"] == phase]
    st = [r for r in marks if r["edge"] == "start"]
    en = [r for r in marks if r["edge"] == "end"]
    if not st or not en:
        sys.exit(f"need start and end markers for {experiment}/{phase}")
    a, b = _parse_ts(st[0]["ts"]), _parse_ts(en[-1]["ts"])
    if not transcripts:
        transcripts = glob.glob(str(SESSION_DIR / "*.jsonl")) + glob.glob(str(SESSION_DIR / "*/subagents/*.jsonl"))
    tot, models = agent_usage(a, b, transcripts)
    model = models[0] if len(models) == 1 else "+".join(models)
    usd, status = price(models[0], tot["in"], tot["out"], tot["cache_read"], tot["cache_write"]) if len(models) == 1 else (None, "mixed models")
    append({"kind": "agent", "experiment": experiment, "phase": phase, "model": model, "wall_minutes": round((b - a).total_seconds() / 60, 1),
            **tot, "usd_api_equivalent": usd, "price_status": status})
    print(experiment, phase, tot, usd)


def cmd_human(experiment, results_path):
    res = json.loads(Path(results_path).read_text())
    secs = [it.get("active_seconds", 0) for it in res.get("items", [])]
    append({"kind": "human", "experiment": experiment, "phase": res.get("sheet", Path(results_path).stem), "items": len(secs),
            "active_minutes": round(sum(secs) / 60, 1), "median_seconds_per_item": sorted(secs)[len(secs) // 2] if secs else None,
            "source": str(results_path)})


def cmd_report():
    out = {}
    for r in rows():
        if r["kind"] == "marker":
            continue
        o = out.setdefault(r["experiment"], {}).setdefault(r["kind"], {"rows": 0})
        o["rows"] += 1
        for k in ("in", "out", "cache_read", "cache_write", "usd", "usd_api_equivalent", "active_minutes", "wall_minutes", "seconds"):
            if isinstance(r.get(k), (int, float)):
                o[k] = round(o.get(k, 0) + r[k], 6)
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    {"mark": lambda: cmd_mark(a[1], a[2], a[3], " ".join(a[4:])), "agent": lambda: cmd_agent(a[1], a[2], a[3:]),
     "human": lambda: cmd_human(a[1], a[2]), "report": cmd_report}[a[0]]()
