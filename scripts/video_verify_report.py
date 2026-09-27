"""
Verification report: automatic pipeline vs the segments stored by Path 2, with an embedded player.

    python scripts/video_verify_report.py HYQdPGN3ZXQ tx76BJIqOd4
    -> backend/static/reports/video_verify.html   (open http://127.0.0.1:8000/static/reports/video_verify.html)

Nothing is written to Supabase. The pipeline's per-video describe cache is reused, so a re-run is cheap.
"""

import html
import json
import os
import sys
from difflib import SequenceMatcher

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np  # noqa: E402

from backend.services.supabase_service import get_supabase_client  # noqa: E402
from backend.services import video_auto_ingest as vai  # noqa: E402
from backend.services.embedding_service import embed_texts  # noqa: E402

MERGE = {  # custom (Path 2) topic -> the NCERT topic it duplicates (merge-aware comparison only)
    "introduction and mechanics foundations": "2.1 introduction",
    "distance and displacement": "2.1 introduction",
    "acceleration and calculus basics": "2.3 acceleration",
    "graphical analysis of motion": "2.3 acceleration",
    "introduction to units and measurements": "1.2 the international system of units",
    "accuracy, precision, and errors": "1.3 significant figures",
}
PALETTE = ["#6366F1", "#10B981", "#F59E0B", "#EF4444", "#06B6D4", "#A855F7", "#84CC16", "#EC4899", "#14B8A6", "#F97316",
           "#3B82F6", "#8B5CF6"]
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend", "static", "reports")


def canon(name):
    n = str(name or "").strip().lower()
    return MERGE.get(n, n)


def sec(ts):
    return vai.to_sec(ts) or 0


def overlap(a0, a1, b0, b1):
    return max(0, min(a1, b1) - max(a0, b0))


def analyse(yid):
    sb = get_supabase_client()
    vr = sb.table("video_resources").select("id,title").eq("youtube_video_id", yid).execute().data[0]
    gold = sorted(sb.table("video_subtopic_segments").select("*").eq("video_id", vr["id"]).execute().data,
                  key=lambda r: r["start_seconds"] or 0)
    chapter_id = sb.table("topics").select("chapter_id").eq("id", gold[0]["topic_id"]).execute().data[0]["chapter_id"]
    idx = vai.load_chapter_index(chapter_id)
    tname = idx["tname"]
    res = vai.run_video(yid, chapter_id, chapter_index=idx,
                        progress=lambda s, f: print(f"\r   {yid} {s} {f:4.0%}", end="", flush=True))
    print()
    rows = res["rows"]
    dur = res["duration_sec"]

    # ---- topic ranges
    new_ranges = [(r["topic_name"], sec(g["start"]), sec(g["end"]), g["role"]) for r in rows for g in r["ranges"]]
    topic_cmp = []
    for g in gold:
        t = tname.get(g["topic_id"], "?")
        g0, g1 = int(g["start_seconds"] or 0), int(g["end_seconds"] or 0)
        same = [x for x in new_ranges if canon(x[0]) == canon(t)]
        best = max(same, key=lambda x: overlap(g0, g1, x[1], x[2]), default=None)
        ov = overlap(g0, g1, best[1], best[2]) if best else 0
        union = (max(g1, best[2]) - min(g0, best[1])) if best else (g1 - g0)
        iou = ov / union if union else 0
        topic_cmp.append({"topic": t, "gold": (g0, g1), "new": (best[1], best[2]) if best and ov else None,
                          "new_topic": best[0] if best else None, "iou": iou,
                          "d_start": (best[1] - g0) if best and ov else None, "d_end": (best[2] - g1) if best and ov else None,
                          "status": "match" if iou >= 0.5 else ("partial" if ov else "missing")})

    # ---- subtopic segments (Path 2 labels are free text: compare by time overlap + label meaning)
    gold_subs = [(tname.get(g["topic_id"], "?"), d.get("label", ""), sec(d.get("start_timestamp")), sec(d.get("end_timestamp")),
                  d.get("type")) for g in gold for d in (g.get("topic_segments_detail") or [])]
    new_subs = [(r["topic_name"], s["label"], sec(s["start_timestamp"]), sec(s["end_timestamp"]), s["type"], s.get("needs_check"))
                for r in rows for s in r["segments"]]
    sub_cmp = []
    if gold_subs and new_subs:
        G = vai._unit(embed_texts([f"{a} > {b}" for a, b, *_ in gold_subs]))
        N = vai._unit(embed_texts([f"{a} > {b}" for a, b, *_ in new_subs]))
        S = G @ N.T
        for i, gs in enumerate(gold_subs):
            ov = [overlap(gs[2], gs[3], ns[2], ns[3]) for ns in new_subs]
            covering = [j for j, o in enumerate(ov) if o > 0]
            covered = sum(ov)
            best = max(covering, key=lambda j: ov[j], default=None)
            sub_cmp.append({"gold": gs, "covering": [new_subs[j] for j in covering], "best": new_subs[best] if best is not None else None,
                            "label_sim": float(S[i, best]) if best is not None else 0.0,
                            "time_cover": covered / max(1, gs[3] - gs[2])})

    # ---- 30-second agreement + disagreement stretches
    def gold_at(t):
        return next((tname.get(g["topic_id"]) for g in gold if (g["start_seconds"] or 0) <= t < (g["end_seconds"] or 0)), None)

    def new_at(t):
        return next((x[0] for x in new_ranges if x[1] <= t < x[2]), None)

    raw = merged = total = 0
    stretches, cur = [], None
    for t in range(0, dur, 30):
        g, n = gold_at(t), new_at(t)
        if g:
            total += 1
            raw += g == n
            merged += canon(g) == canon(n)
        bad = bool(g) and canon(g) != canon(n)
        if bad and cur and cur["gold"] == g and cur["new"] == n:
            cur["end"] = t + 30
        elif bad:
            cur = {"start": t, "end": t + 30, "gold": g, "new": n}
            stretches.append(cur)
        else:
            cur = None
    stretches = [s for s in stretches if s["end"] - s["start"] >= 60]
    return {"yid": yid, "title": vr["title"], "duration": dur, "gold": gold, "tname": tname, "rows": rows,
            "pieces": res["pieces"], "proposals": res["proposals"], "stats": res["stats"], "topic_cmp": topic_cmp,
            "sub_cmp": sub_cmp, "new_ranges": new_ranges,
            "agreement": {"raw": raw / max(1, total), "merged": merged / max(1, total), "samples": total},
            "stretches": stretches}


# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------

def e(s):
    return html.escape(str(s if s is not None else ""))


def ts_link(yid, t, label=None):
    return f'<a class="ts" href="#" data-yid="{yid}" data-t="{int(t)}">{e(label or vai.hms(t))}</a>'


def fmt_delta(d):
    if d is None:
        return "—"
    m = abs(d) / 60
    cls = "ok" if abs(d) <= 180 else ("warn" if abs(d) <= 600 else "bad")
    return f'<span class="d {cls}">{"+" if d > 0 else "−" if d < 0 else "±"}{m:.1f} min</span>'


def lane(yid, items, dur, color_of, label):
    bars = []
    for name, s0, s1, extra in items:
        left, width = 100 * s0 / dur, max(0.25, 100 * (s1 - s0) / dur)
        bars.append(f'<div class="bar" style="left:{left:.3f}%;width:{width:.3f}%;background:{color_of(name)}" '
                    f'title="{e(name)} {vai.hms(s0)}-{vai.hms(s1)} {e(extra)}" data-yid="{yid}" data-t="{int(s0)}"></div>')
    return f'<div class="lane"><span class="lane-label">{e(label)}</span><div class="track">{"".join(bars)}</div></div>'


def section(a):
    yid, dur = a["yid"], a["duration"]
    names = sorted({canon(a["tname"].get(g["topic_id"])) for g in a["gold"]} | {canon(x[0]) for x in a["new_ranges"]})
    color = {n: PALETTE[i % len(PALETTE)] for i, n in enumerate(names)}
    color_of = lambda n: color.get(canon(n), "#94A3B8")  # noqa: E731
    gold_items = [(a["tname"].get(g["topic_id"]), g["start_seconds"] or 0, g["end_seconds"] or 0, "") for g in a["gold"]]
    new_items = [(n, s0, s1, role) for n, s0, s1, role in a["new_ranges"]]
    legend = "".join(f'<span class="chip"><i style="background:{c}"></i>{e(n)}</span>' for n, c in color.items())
    ag, st = a["agreement"], a["stats"]
    tc = a["topic_cmp"]
    n_match = sum(1 for x in tc if x["status"] == "match")
    starts = [abs(x["d_start"]) for x in tc if x["d_start"] is not None]
    ends = [abs(x["d_end"]) for x in tc if x["d_end"] is not None]
    med = lambda v: f"{np.median(v) / 60:.1f} min" if v else "—"  # noqa: E731

    topic_rows = "".join(
        f'<tr class="{x["status"]}"><td>{e(x["topic"])}</td><td>{ts_link(yid, x["gold"][0])} – {ts_link(yid, x["gold"][1])}</td>'
        f'<td>{(ts_link(yid, x["new"][0]) + " – " + ts_link(yid, x["new"][1])) if x["new"] else "not found"}'
        f'{"<br><small>as " + e(x["new_topic"]) + "</small>" if x["new_topic"] and x["new_topic"] != x["topic"] else ""}</td>'
        f'<td>{fmt_delta(x["d_start"])}</td><td>{fmt_delta(x["d_end"])}</td><td>{x["iou"]:.0%}</td>'
        f'<td><span class="tag {x["status"]}">{x["status"]}</span></td></tr>' for x in tc)

    sub_rows = []
    for x in a["sub_cmp"]:
        gt, gl, g0, g1, gty = x["gold"]
        cov = "; ".join(f'{e(ns[1])} <small>({ts_link(yid, ns[2])}–{ts_link(yid, ns[3])}, {e(ns[4])})</small>' for ns in x["covering"][:4])
        sim = x["label_sim"]
        cls = "match" if sim >= 0.6 and x["time_cover"] >= 0.6 else ("partial" if x["time_cover"] > 0 else "missing")
        sub_rows.append(f'<tr class="{cls}"><td>{e(gt)} › <b>{e(gl)}</b> <small>({e(gty)})</small></td>'
                        f'<td>{ts_link(yid, g0)} – {ts_link(yid, g1)}</td><td>{cov or "—"}</td>'
                        f'<td>{x["time_cover"]:.0%}</td><td>{sim:.2f}</td></tr>')

    stretch_rows = "".join(
        f'<tr><td>{ts_link(yid, s["start"])} – {ts_link(yid, s["end"])}</td><td>{(s["end"] - s["start"]) / 60:.1f} min</td>'
        f'<td>{e(s["gold"])}</td><td>{e(s["new"] or "(no topic / off-topic)")}</td></tr>' for s in a["stretches"])

    piece_rows = []
    for p in a["pieces"]:
        ev ="".join(f'<li class="{"found" if q["found"] else "missing"}">{"✓" if q["found"] else "✗"} {e(q["quote"])}</li>'
                     for q in p.get("evidence") or [])
        match = p.get("_match_label", "")
        flag = '<span class="tag missing">needs check</span>' if p.get("needs_check") else (
            '<span class="tag partial">re-read</span>' if p.get("rechecked") else "")
        piece_rows.append(
            f'<tr class="{"flag" if p.get("needs_check") else ""}"><td>{ts_link(yid, p["start"])}<br><small>{vai.hms(p["end"])}</small></td>'
            f'<td><b>{e(p["type"])}</b>{"<br><small>" + e(", ".join(p["question_types"])) + "</small>" if p["question_types"] else ""}</td>'
            f'<td>{e(p["summary"])}<br><small class="kw">{e(", ".join(p["keywords"]))}</small></td>'
            f'<td><ul class="ev">{ev or "<li>—</li>"}</ul></td><td>{e(match)}<br><small>{e(p.get("method") or p.get("status") or "")}'
            f'{" · %.2f" % p["score"] if p.get("score") is not None else ""}</small> {flag}</td></tr>')

    questions = "".join(
        f'<tr><td>{ts_link(yid, p["start"])} – {ts_link(yid, p["end"])}</td><td>{(p["end"] - p["start"]) / 60:.1f} min</td>'
        f'<td>{e(p.get("title") or p["summary"])}</td><td>{e(", ".join(p["question_types"]))}</td><td>{e(p.get("_match_label", ""))}</td></tr>'
        for p in a["pieces"] if p["type"] == "practice_questions")
    props = "".join(f'<li><b>{"new subtopic" if p.get("parent_topic_id") else "NEW TOPIC"}</b>: {e(p["topic_name"])} › {e(p["subtopic_name"])} '
                    f'<small>({p["duration"] // 60} min, textbook support {p["book_support"]:.2f}, nearest existing: '
                    f'{e((p.get("nearest_existing") or {}).get("name"))} {((p.get("nearest_existing") or {}).get("similarity") or 0):.2f})</small></li>'
                    for p in a["proposals"])
    tokens = sum(st["llm_tokens"].values())
    return f"""
<section class="video" id="v-{yid}">
  <h2>{e(a["title"])}</h2>
  <div class="grid">
    <div class="player"><iframe id="player-{yid}" src="https://www.youtube-nocookie.com/embed/{yid}?rel=0" allow="autoplay; encrypted-media" allowfullscreen></iframe>
      <p class="hint">Click any timestamp or timeline bar to play that moment here.</p></div>
    <div class="kpis">
      <div class="kpi"><b>{ag["merged"]:.0%}</b><span>topic agreement (merge-aware)</span><small>raw {ag["raw"]:.0%} · {ag["samples"]} samples @30 s</small></div>
      <div class="kpi"><b>{n_match}/{len(tc)}</b><span>Path 2 topic rows matched (overlap ≥ 50%)</span><small>median start Δ {med(starts)} · end Δ {med(ends)}</small></div>
      <div class="kpi"><b>{st["needs_check"]}</b><span>pieces needing a check</span><small>{st["rechecked"]} re-read after failed quotes · {st["pieces"]} units from {st.get("parts", st["pieces"])} parts</small></div>
      <div class="kpi"><b>{tokens:,}</b><span>LLM tokens</span><small>{e(st["model"])} · {st["seconds"]} s</small></div>
    </div>
  </div>
  <h3>Timeline</h3>
  {lane(yid, gold_items, dur, color_of, "Path 2")}
  {lane(yid, new_items, dur, color_of, "New")}
  <div class="axis"><span>0:00</span><span>{vai.hms(dur / 2)}</span><span>{vai.hms(dur)}</span></div>
  <div class="legend">{legend}</div>
  <h3>Topic ranges <small>Δ = new minus Path 2; green ≤ 3 min, amber ≤ 10 min</small></h3>
  <table><tr><th>Path 2 topic</th><th>Path 2</th><th>New pipeline</th><th>Δ start</th><th>Δ end</th><th>Overlap</th><th></th></tr>{topic_rows}</table>
  <h3>Subtopic segments <small>Path 2 labels are free text: compared by time covered and label meaning</small></h3>
  <table><tr><th>Path 2 segment</th><th>Time</th><th>New segments covering it</th><th>Time covered</th><th>Label sim.</th></tr>{"".join(sub_rows)}</table>
  <h3>Where they disagree <small>stretches ≥ 1 min — play them to see who is right</small></h3>
  <table><tr><th>Time</th><th>Length</th><th>Path 2 says</th><th>New pipeline says</th></tr>{stretch_rows or "<tr><td colspan=4>none</td></tr>"}</table>
  <h3>Solved questions found <small>each is its own unit with its own timestamps</small></h3>
  <table><tr><th>Time</th><th>Length</th><th>Question</th><th>Kind</th><th>Filed under</th></tr>{questions or "<tr><td colspan=5>none</td></tr>"}</table>
  <h3>Discovered</h3><ul class="props">{props or "<li>nothing new</li>"}</ul>
  <details><summary><h3 style="display:inline">Every piece with its verbatim evidence ({len(a["pieces"])})</h3></summary>
  <table class="pieces"><tr><th>Time</th><th>Type</th><th>LLM summary / concepts</th><th>Quotes from the transcript (✓ = found in the captions)</th><th>Matched to</th></tr>{"".join(piece_rows)}</table>
  </details>
</section>"""


PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Video Ingest Check</title>
<style>
:root{--bg:#F8FAFC;--card:#FFFFFF;--text:#0F172A;--muted:#64748B;--border:#E2E8F0;--ok:#059669;--warn:#D97706;--bad:#DC2626}
@media (prefers-color-scheme:dark){:root{--bg:#0B1120;--card:#111827;--text:#E5E7EB;--muted:#94A3B8;--border:#1F2937;--ok:#34D399;--warn:#FBBF24;--bad:#F87171}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:14px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
main{max-width:1200px;margin:0 auto;padding:24px 16px}h1{font-size:22px;margin:0 0 4px}h2{font-size:18px;margin:32px 0 12px}
h3{font-size:14px;margin:22px 0 8px}h3 small,.hint,small{color:var(--muted);font-weight:400}p.lead{color:var(--muted);margin:0 0 8px}
.video{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:16px 18px;margin-top:20px}
.grid{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:16px}@media(max-width:800px){.grid{grid-template-columns:1fr}}
.player iframe{width:100%;aspect-ratio:16/9;border:0;border-radius:8px;background:#000}
.kpis{display:grid;grid-template-columns:1fr 1fr;gap:10px}.kpi{border:1px solid var(--border);border-radius:10px;padding:10px 12px}
.kpi b{font-size:22px;display:block}.kpi span{display:block;font-size:12px}.kpi small{font-size:11px}
.lane{display:flex;align-items:center;gap:8px;margin:4px 0}.lane-label{width:56px;font-size:12px;color:var(--muted)}
.track{position:relative;flex:1;height:22px;background:var(--bg);border:1px solid var(--border);border-radius:6px;overflow:hidden}
.bar{position:absolute;top:2px;bottom:2px;border-radius:3px;cursor:pointer;opacity:.9}.bar:hover{opacity:1;outline:2px solid var(--text)}
.axis{display:flex;justify-content:space-between;margin-left:64px;font-size:11px;color:var(--muted)}
.legend{display:flex;flex-wrap:wrap;gap:6px 12px;margin-top:6px}.chip{font-size:12px;display:inline-flex;align-items:center;gap:5px}
.chip i{width:10px;height:10px;border-radius:2px;display:inline-block}
table{width:100%;border-collapse:collapse;font-size:12.5px;display:block;overflow-x:auto}th,td{padding:6px 8px;border-bottom:1px solid var(--border);text-align:left;vertical-align:top}
th{color:var(--muted);font-weight:600;white-space:nowrap}tr.missing td:first-child{box-shadow:inset 3px 0 var(--bad)}tr.partial td:first-child{box-shadow:inset 3px 0 var(--warn)}
tr.match td:first-child{box-shadow:inset 3px 0 var(--ok)}tr.flag{background:color-mix(in srgb,var(--bad) 8%,transparent)}
.tag{font-size:11px;padding:1px 6px;border-radius:999px;border:1px solid}.tag.match{color:var(--ok)}.tag.partial{color:var(--warn)}.tag.missing{color:var(--bad)}
.d.ok{color:var(--ok)}.d.warn{color:var(--warn)}.d.bad{color:var(--bad)}a.ts{font-family:ui-monospace,Consolas,monospace;color:inherit;text-decoration:underline dotted}
ul.ev{margin:0;padding-left:0;list-style:none}ul.ev li.found{color:var(--ok)}ul.ev li.missing{color:var(--bad)}.kw{color:var(--muted)}
details summary{cursor:pointer;margin-top:18px}.props li{margin:4px 0}
</style></head><body><main>
<h1>Video ingest check</h1>
<p class="lead">New automatic pipeline vs the segments already stored through Path 2. Path 2 is not ground truth — where they disagree, play the moment and judge. Custom Path 2 topics are counted as the NCERT topic they duplicate ("merge-aware").</p>
__SECTIONS__
</main>
<script>
document.addEventListener('click', ev => {
  const el = ev.target.closest('[data-t]'); if (!el) return; ev.preventDefault();
  const f = document.getElementById('player-' + el.dataset.yid);
  f.src = `https://www.youtube-nocookie.com/embed/${el.dataset.yid}?start=${el.dataset.t}&autoplay=1&rel=0`;
  f.scrollIntoView({behavior: 'smooth', block: 'center'});
});
</script></body></html>"""


def main():
    analyses = []
    for yid in sys.argv[1:]:
        a = analyse(yid)
        for p in a["pieces"]:  # label each piece with where it landed
            p["_match_label"] = next((f'{r["topic_name"]} › {s["label"]}' for r in a["rows"] for s in r["segments"]
                                      if sec(s["start_timestamp"]) <= p["start"] < sec(s["end_timestamp"])), "(dropped / off-topic)")
        analyses.append(a)
        ag = a["agreement"]
        print(f"{yid}: agreement raw {ag['raw']:.0%} merge-aware {ag['merged']:.0%}; topic rows matched "
              f"{sum(1 for x in a['topic_cmp'] if x['status'] == 'match')}/{len(a['topic_cmp'])}; needs check {a['stats']['needs_check']}; "
              f"tokens {sum(a['stats']['llm_tokens'].values()):,}")
    os.makedirs(OUT_DIR, exist_ok=True)
    for a in analyses:  # keep the data too, so later runs can be compared with this one
        with open(os.path.join(OUT_DIR, f"video_verify_{a['yid']}.json"), "w", encoding="utf-8") as fh:
            json.dump({k: a[k] for k in ("yid", "rows", "pieces", "proposals", "stats", "agreement", "stretches")},
                      fh, ensure_ascii=False, default=str)
    path = os.path.join(OUT_DIR, "video_verify.html")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(PAGE.replace("__SECTIONS__", "".join(section(a) for a in analyses)))
    print("report:", path, "->  http://127.0.0.1:8000/static/reports/video_verify.html")


if __name__ == "__main__":
    main()
