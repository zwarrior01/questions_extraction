"""Summarise Claude Code token usage from a session transcript (JSONL), without printing any content.

    python3 experiments/qb/usage/session_usage.py <session.jsonl> > report.json

Measured: per API response, the usage block the transcript records (input, cache write, cache read, output tokens),
deduplicated by message id. Attributed: each response to the tool(s) it called, and each tool result's size in
characters (a proxy for the context it added; NOT a token count). Categories come from the tool name and, for Bash,
from simple command patterns."""
import json
import re
import sys
from collections import defaultdict


def bash_cat(cmd):
    c = cmd or ""
    rules = [("browser check", r"browser_check|guided_notes_check|peek\d?\.py|playwright"),
             ("tests", r"node --test|pytest|formula_check"),
             ("build / reference", r"build_pool\.js|reference\.py"),
             ("muse", r"muse_draft|\.muse\.|muse/"),
             ("git", r"^\s*(cd [^&]+&& )?git "),
             ("inspect pools / data (python -c, grep, sed)", r"python3? -c|grep|sed -n|head|cat |jq"),
             ("edit via script", r"python3 - <<|sed -i")]
    for name, rx in rules:
        if re.search(rx, c):
            return name
    return "other bash"


def main(path):
    per = {}                           # message id -> {"usage": ..., "cats": [...], "thinking_chars": n, "text_chars": n}
    order = []
    tool_of = {}                       # tool_use id -> category
    result_chars = defaultdict(int)
    result_count = defaultdict(int)
    user_turns, summaries = 0, 0
    for line in open(path, encoding="utf-8"):
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        m = e.get("message") or {}
        if e.get("type") == "user" and isinstance(m.get("content"), str):
            user_turns += 1
        if e.get("isCompactSummary"):
            summaries += 1
        content = m.get("content") if isinstance(m.get("content"), list) else []
        if e.get("type") == "assistant" and m.get("id"):
            r = per.get(m["id"])
            if r is None:
                r = per[m["id"]] = {"usage": None, "cats": []}
                order.append(m["id"])
            if m.get("usage"):
                r["usage"] = m["usage"]   # one response, recorded on each of its lines; keep one copy
            for b in content:
                if b.get("type") == "tool_use":
                    name = b.get("name")
                    cat = f"Bash: {bash_cat((b.get('input') or {}).get('command'))}" if name == "Bash" else name
                    tool_of[b.get("id")] = cat
                    r["cats"].append(cat)
        if e.get("type") == "user":
            for b in content:
                if b.get("type") == "tool_result":
                    c = b.get("content")
                    n = len(c) if isinstance(c, str) else sum(len(x.get("text", "")) for x in (c or []) if isinstance(x, dict))
                    cat = tool_of.get(b.get("tool_use_id"), "unknown")
                    result_chars[cat] += n
                    result_count[cat] += 1
    usage = []
    resp_cat = defaultdict(lambda: defaultdict(int))
    for mid in order:
        r = per[mid]
        if not r["usage"]:
            continue
        rec = {k: r["usage"].get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")}
        usage.append(rec)
        key = r["cats"][0] if r["cats"] else "final text reply (no tool call)"
        for k, v in rec.items():
            resp_cat[key][k] += v
        resp_cat[key]["responses"] += 1
    tot = {k: sum(r[k] for r in usage) for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")}
    ctx = [r["input_tokens"] + r["cache_creation_input_tokens"] + r["cache_read_input_tokens"] for r in usage]
    out = {"file": path.split("/")[-1], "api_responses": len(usage), "user_text_turns": user_turns, "compactions": summaries,
           "totals_measured": tot,
           "context_per_response_measured": {"min": min(ctx, default=0), "median": sorted(ctx)[len(ctx) // 2] if ctx else 0, "max": max(ctx, default=0)},
           "by_first_tool_of_response": {k: dict(v) for k, v in sorted(resp_cat.items(), key=lambda kv: -kv[1]["output_tokens"])},
           "tool_result_chars": {k: {"results": result_count[k], "chars": result_chars[k]} for k in sorted(result_chars, key=lambda k: -result_chars[k])}}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
