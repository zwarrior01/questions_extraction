"""
Local review page for the Jev experiment: play the lecture, see every run's topic timeline under the video,
click any segment or timestamp to jump there, and label the ground truth while watching.

    python experiments/jev_test/review_server.py        # http://localhost:8765

Stand-alone (standard library only), separate from the production FastAPI app. Reads out/ (read-only) and writes
exactly one file: ground_truth_template.csv, when you press Save. "Score now" runs score.py in-process.
"""

import csv
import io
import json
import os
import sys
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import score  # noqa: E402
from common import load  # noqa: E402

PORT = int(os.getenv("JEV_REVIEW_PORT", "8765"))
RUNS = ["B", "B2", "J1", "J2", "J3"]
RUN_INFO = {"B": "Baseline: embeddings + Muse", "B2": "Baseline again (Muse noise)", "J1": "Jev replaces Muse adjudicator",
            "J2": "Jev over all 22 subtopics", "J3": "Baseline + Jev boundaries"}


def data():
    meta, idx, cap = load("snapshot/meta.json"), load("snapshot/index.json"), load("snapshot/captions.json")
    runs = {}
    for r in RUNS:
        rows = load(f"runs/{r}/rows.json")
        segs = [{"topic": row["topic_name"], "subtopic": s["label"], "role": s["role"], "type": s["type"],
                 "start": score.to_sec(s["start_timestamp"]), "end": score.to_sec(s["end_timestamp"]),
                 "new": bool(s.get("new_subtopic"))} for row in rows for s in row["segments"]]
        units = [{k: u.get(k) for k in ("unit", "start", "end", "type", "summary", "keywords", "decider", "final_topic",
                                         "final_subtopic", "is_new", "score", "boundary_moved_from")}
                 | {"jev_conf": (u.get("jev") or {}).get("confidence"), "candidates": (u.get("candidates") or [])[:3],
                    "quotes": [e["quote"] for e in (u.get("evidence") or []) if e.get("found")][:2]}
                 for u in load(f"runs/{r}/units.json")]
        runs[r] = {"label": RUN_INFO[r], "segments": sorted(segs, key=lambda s: s["start"]), "units": units}
    return {
        "video_id": meta["video_id"], "duration": meta["duration_sec"],
        "taxonomy": [{"topic": s["topic_name"], "subtopic": s["name"]} for s in idx["subs"]],
        "merge": score.MERGE, "runs": runs,
        "boundaries": load("runs/J3/calls.json").get("boundary_moves") or [],
        "captions": [[round(s["start"], 1), s["text"]] for s in cap["snippets"]],
        "gt": read_gt(),
    }


def read_gt():
    if not os.path.exists(score.GT_PATH):
        return []
    with open(score.GT_PATH, encoding="utf-8-sig") as f:
        return [{k: (r.get(k) or "").strip() for k in ("topic", "subtopic", "start", "end", "notes")} for r in csv.DictReader(f)]


def write_gt(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["topic", "subtopic", "start", "end", "notes"], lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: str(r.get(k) or "").strip() for k in ("topic", "subtopic", "start", "end", "notes")})
    tmp = score.GT_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write(buf.getvalue())
    os.replace(tmp, score.GT_PATH)


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        raw = body if isinstance(body, bytes) else (json.dumps(body, ensure_ascii=False) if ctype == "application/json" else body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(HERE, "review.html"), "rb") as f:
                return self._send(200, f.read(), "text/html")
        if self.path == "/api/data":
            return self._send(200, data())
        self._send(404, {"error": "not found"})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        if self.path == "/api/gt":
            write_gt(body.get("rows") or [])
            return self._send(200, {"saved": len(body.get("rows") or []), "path": score.GT_PATH})
        if self.path == "/api/score":
            has_gt = score.score_once()
            res = json.load(open(os.path.join(score.OUT, "scores.json"), encoding="utf-8"))
            if not has_gt:
                return self._send(200, {"ground_truth": False})
            keep = ("topic_accuracy_taught_seconds", "topic_accuracy_all_seconds", "topic_accuracy_as_staged_main_range_only",
                    "coverage_of_taught_seconds", "subtopic_accuracy_where_labelled", "unit_accuracy", "gt_segments",
                    "matched_segments_iou50", "missing_segments", "wrong_segments", "start_error_sec_median",
                    "end_error_sec_median", "jev_calibration")
            return self._send(200, {"ground_truth": True, "scores": {
                mode: {r: {k: m.get(k) for k in keep} for r, m in runs.items()} for mode, runs in res["ground_truth"].items()}})
        self._send(404, {"error": "not found"})


if __name__ == "__main__":
    print(f"Jev review page: http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
