"""Local stand-in for main_server's practice endpoints, on the JSON DB in local_db/ (no Supabase, stdlib only).

    python experiments/solve_db/server.py            # http://localhost:8016/notes/solve-practice.html

Static files come from frontend/. API (every response carries Server-Timing with the time spent):
    GET  /api/solve/methods                          method families: worked example + practice count
    GET  /api/solve/session?method=KEY               the worked example (with its stored flow) + practice question ids
    GET  /api/solve/question?id=ID                   one practice question: text and options only (no flow, no answer index)
    GET  /api/solve/flow?id=ID&student=S             its stored flow, only once the student has answered it (a flow
                                                     carries the answers: the numbers, or the theory verdicts)
    POST /api/solve/answer   {student, session, question_id, picked, mode, confidence}
                                                     graded HERE (as main_server will), attempt row appended
    GET  /api/solve/check?method=KEY&student=S&exclude=a,b[&like=SIGNATURE]
                                                     a sibling the student has not seen (same method, same signature first)
    POST /api/solve/flow     {student, session, question_id | example_key, mode, steps, first_try, asked}
    GET  /api/solve/progress?student=S               per-method summary of the attempts
"""
import json
import socket
import threading
import time
import uuid
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

HERE = Path(__file__).resolve().parent
DB = HERE / "local_db"
STATIC = HERE.parents[1] / "frontend"
PORT = 8016
LOCK = threading.Lock()
SERVED = ("checked", "checked_key_warning")   # rows a student may see; needs_review never is


_CACHE = {}


def load(name):
    """Read a table file, cached until the file changes (a rebuild or an appended attempt)."""
    path = DB / name
    mtime = path.stat().st_mtime_ns
    hit = _CACHE.get(name)
    if hit and hit[0] == mtime:
        return hit[1]
    data = json.loads(path.read_text(encoding="utf-8"))
    _CACHE[name] = (mtime, data)
    return data


def save(name, data):
    tmp = DB / (name + ".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(DB / name)
    # the next read hits the cache instead of re-reading a file just written (slow on Windows: it gets scanned)
    _CACHE[name] = ((DB / name).stat().st_mtime_ns, data)


def questions_by_id():
    return {r["question_id"]: r for r in load("question_solve.json") if r.get("status") in SERVED}


def kind_of(r):
    return (r.get("flow") or {}).get("kind") or "numerical"


def public_question(r):
    """What the app gets before answering: text and options. Never the key, and not the flow (its steps carry the answers)."""
    return {
        "question_id": r["question_id"], "problem_text": r["view"]["problem_text"], "options_text": r["view"]["options_text"],
        "method_key": r["method_key"], "signature": r["signature"], "kind": kind_of(r), "status": r["status"],
    }


def norm(text):
    return "".join(ch for ch in text.lower() if ch.isalnum())


def attempts_of(student):
    return [a for a in load("solve_attempts.json") if a.get("student") == student]


class Handler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"   # keep-alive: one connection for the whole session, like the app's client

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(STATIC), **kw)

    def log_message(self, fmt, *args):  # quieter: API lines only
        if "/api/" in (self.path or ""):
            super().log_message(fmt, *args)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_json(self, obj, t0, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        ms = (time.perf_counter() - t0) * 1000
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Server-Timing", f"app;dur={ms:.1f}")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if not url.path.startswith("/api/solve/"):
            return super().do_GET()
        t0 = time.perf_counter()
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        route = url.path[len("/api/solve/"):]
        try:
            if route == "methods":
                ex = load("note_examples.json")
                rows = questions_by_id().values()
                out = [{"method_key": e["method_key"], "example_key": e["example_key"], "title": e["title"], "level": e["level"],
                        "group": "Theory · Biology 11" if e["method_key"].startswith("theory:") else "Numericals · Physics 11",
                        "practice": sum(1 for r in rows if r["method_key"] == e["method_key"])} for e in ex if e["checks"]["ok"]]
                return self.send_json(out, t0)
            if route == "session":
                ex = next((e for e in load("note_examples.json") if e["method_key"] == q.get("method")), None)
                if not ex:
                    return self.send_json({"error": "no worked example for this method"}, t0, 404)
                rows = [r for r in questions_by_id().values() if r["method_key"] == ex["method_key"]]
                rows.sort(key=lambda r: (r["signature"] != ex["signature"], r["question_id"]))
                example = {k: ex[k] for k in ("example_key", "title", "level", "problem_text", "flow", "pattern", "key_move", "method_key", "signature")}
                example["given"] = ex["record"].get("given", [])
                example["kind"] = kind_of(ex)
                return self.send_json({"method_key": ex["method_key"], "example": example, "practice": [r["question_id"] for r in rows]}, t0)
            if route == "question":
                r = questions_by_id().get(q.get("id"))
                return self.send_json(public_question(r) if r else {"error": "not found"}, t0, 200 if r else 404)
            if route == "flow":
                r = questions_by_id().get(q.get("id"))
                if not r:
                    return self.send_json({"error": "not found"}, t0, 404)
                if not any(a.get("question_id") == r["question_id"] and a["mode"] in ("practice", "check") for a in attempts_of(q.get("student"))):
                    return self.send_json({"error": "answer the question first"}, t0, 403)
                return self.send_json({"question_id": r["question_id"], "kind": kind_of(r), "flow": r["flow"], "given": r["record"].get("given", [])}, t0)
            if route == "check":
                seen = {a.get("question_id") for a in attempts_of(q.get("student"))} | set(filter(None, q.get("exclude", "").split(",")))
                rows_all = questions_by_id()
                # a near-copy of a seen question is no check (production: the embedding duplicate groups)
                seen_text = {norm(rows_all[i]["view"]["problem_text"]) for i in seen if i in rows_all}
                pool = [r for r in rows_all.values() if r["method_key"] == q.get("method") and r["question_id"] not in seen
                        and norm(r["view"]["problem_text"]) not in seen_text]
                pool.sort(key=lambda r: (r["signature"] != q.get("like"), r["status"] != "checked", r["question_id"]))
                return self.send_json(public_question(pool[0]) if pool else {"none": True}, t0)
            if route == "progress":
                out = {}
                for a in attempts_of(q.get("student")):
                    m = out.setdefault(a.get("method_key") or "?", {"practice_right": 0, "practice_wrong": 0, "flows": 0, "checks_right": 0, "checks_wrong": 0})
                    if a["mode"] in ("practice", "check"):
                        key = ("checks_" if a["mode"] == "check" else "practice_") + ("right" if a.get("correct") else "wrong")
                        m[key] += 1
                    elif a["mode"] in ("flow", "example"):
                        m["flows"] += 1
                return self.send_json(out, t0)
            return self.send_json({"error": "unknown route"}, t0, 404)
        except Exception as e:  # noqa: BLE001 (local test server: report, don't crash)
            return self.send_json({"error": str(e)}, t0, 500)

    def do_POST(self):
        url = urlparse(self.path)
        t0 = time.perf_counter()
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        except json.JSONDecodeError:
            return self.send_json({"error": "bad json"}, t0, 400)
        route = url.path[len("/api/solve/"):]
        now = datetime.now(timezone.utc).isoformat()
        if route == "answer":
            r = questions_by_id().get(body.get("question_id"))
            if not r:
                return self.send_json({"error": "not found"}, t0, 404)
            picked = int(body.get("picked", -1))
            correct = picked == r["view"]["correct_index"]
            diag = next((d for d in r.get("option_diagnoses", []) if d["option"] == picked), {})
            row = {"id": str(uuid.uuid4()), "student": body.get("student"), "session": body.get("session"), "question_id": r["question_id"],
                   "method_key": r["method_key"], "mode": body.get("mode", "practice"), "picked": picked, "correct": correct,
                   "confidence": body.get("confidence"), "ms": body.get("ms"), "slip": None if correct else diag.get("why"),
                   "slip_move": None if correct else diag.get("move"), "created_at": now}
        elif route == "flow":
            row = {"id": str(uuid.uuid4()), "student": body.get("student"), "session": body.get("session"), "question_id": body.get("question_id"),
                   "example_key": body.get("example_key"), "method_key": body.get("method_key"), "mode": body.get("mode", "flow"),
                   "asked": body.get("asked"), "first_try": body.get("first_try"), "missed": body.get("missed", []), "created_at": now}
        else:
            return self.send_json({"error": "unknown route"}, t0, 404)
        with LOCK:
            rows = list(load("solve_attempts.json"))
            rows.append(row)
            save("solve_attempts.json", rows)
        out = dict(row)
        if route == "answer":
            r = questions_by_id()[body["question_id"]]
            out.update({"correct_index": r["view"]["correct_index"], "answer": r["answer"]["text"] if r.get("answer") else None})
        return self.send_json(out, t0)


class DualStack(ThreadingHTTPServer):
    """Listen on ::1: on Windows "localhost" tries ::1 first, and an IPv4-only server costs ~1 s per request."""
    address_family = socket.AF_INET6

    def server_bind(self):
        self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        super().server_bind()


if __name__ == "__main__":
    print(f"solve local DB server on http://localhost:{PORT}/notes/solve-practice.html (data: {DB})")
    DualStack(("::1", PORT), Handler).serve_forever()   # loopback only
