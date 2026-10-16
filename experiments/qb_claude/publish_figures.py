"""Publish question figures as PNGs to Supabase Storage.

    python experiments/qb_claude/publish_figures.py um            # dry run: render, hash, list what would upload
    python experiments/qb_claude/publish_figures.py um --upload   # upload new PNGs, write um/figure_urls.json

Each figure in <chapter>/figs.js is rendered by <chapter>/render.js and <chapter>/shoot.py (run them first), then
stored as question-media/figures/<sha256 of the PNG, 16 hex>.png. The name comes from the image content, so a
redrawn figure gets a new URL (no stale caches) and re-running uploads nothing that already exists.
figure_urls.json maps each figure key to {url, storage_path, sha, question_ids, origin, spec}; the question rows take `media_url` from it and keep the
spec in `question_data.figure` so the figure can be redrawn later. This script never edits question rows.
Uploading needs SUPABASE_SERVICE_ROLE_KEY (backend/.env or .env).
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BUCKET, PREFIX = "question-media", "figures"


def main():
    chapter, upload = sys.argv[1], "--upload" in sys.argv
    cdir = os.path.join(HERE, chapter)
    specs = json.load(open(os.path.join(cdir, "figs_compute.json")))
    # which questions use each figure (questions.json and items/*.json carry a "figure" key)
    import glob
    used = {}
    qs = json.load(open(os.path.join(cdir, "questions.json")))["items"]
    qs += [q for f in sorted(glob.glob(os.path.join(cdir, "items", "*.json"))) for q in json.load(open(f))]
    for q in qs:
        if q.get("figure"):
            used.setdefault(q["figure"], []).append(q["id"])
    plan = {}
    for key, parts in specs.items():
        if key not in used:
            print(f"{key}: not used by any question, skipped")
            continue
        png = os.path.join(cdir, "out", key + ".png")
        data = open(png, "rb").read()
        sha = hashlib.sha256(data).hexdigest()[:16]
        plan[key] = {"path": f"{PREFIX}/{sha}.png", "sha": sha, "bytes": len(data), "file": png,
                     "question_ids": used[key], "origin": "original: drawn with the project figure library (figures.js) from the question's own numbers",
                     "spec": [{"tool": p["tool"], "params": p["params"]} for p in parts]}
    if not upload:
        for k, v in plan.items():
            print(f"{k:8} {v['bytes'] // 1024:4d} KB -> {BUCKET}/{v['path']}  questions: {', '.join(v['question_ids'])}")
        print(f"\n{len(plan)} figures; dry run, nothing uploaded (add --upload)")
        return
    from dotenv import load_dotenv
    from supabase import create_client
    for env in (os.path.join(ROOT, "backend", ".env"), os.path.join(ROOT, ".env")):
        load_dotenv(env)
    key = (os.getenv("SUPABASE_SERVICE_ROLE_KEY") or "").strip()
    if not key:
        sys.exit("SUPABASE_SERVICE_ROLE_KEY is not set: nothing uploaded")
    store = create_client(os.environ["SUPABASE_URL"], key).storage.from_(BUCKET)
    existing = {f["name"] for f in store.list(PREFIX, {"limit": 10000})}
    out = {}
    for k, v in plan.items():
        name = v["path"].split("/", 1)[1]
        if name not in existing:
            store.upload(v["path"], open(v["file"], "rb").read(), {"content-type": "image/png", "upsert": "false"})
        out[k] = {"url": store.get_public_url(v["path"]).rstrip("?"), "storage_path": f"{BUCKET}/{v['path']}",
                  "sha": v["sha"], "question_ids": v["question_ids"], "origin": v["origin"], "spec": v["spec"]}
        print(k, "uploaded" if name not in existing else "already there", out[k]["url"])
    json.dump(out, open(os.path.join(cdir, "figure_urls.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
