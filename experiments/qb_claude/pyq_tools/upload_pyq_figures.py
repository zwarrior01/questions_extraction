"""Upload PYQ figures to Supabase Storage (question-media/figures/<sha16>.png) and write figure_urls.json.

    python upload_pyq_figures.py <chapter-pyq-dir> <figures.json-like map> [--upload]

The map is {pyq_id: {"file": path relative to the pyq dir, "origin": "redrawn_with_figure_library" |
"cropped_from_official_paper", "spec": optional}}. Dry run by default. Re-running uploads nothing that exists.
"""
import hashlib, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
d, mp = sys.argv[1], json.load(open(sys.argv[2]))
plan = {}
for pid, f in mp.items():
    data = open(os.path.join(d, f["file"]), "rb").read()
    sha = hashlib.sha256(data).hexdigest()[:16]
    plan[pid] = {**f, "sha": sha, "path": f"figures/{sha}.png", "data": data}
if "--upload" not in sys.argv:
    for k, v in plan.items():
        print(k, v["origin"], v["file"], "->", "question-media/" + v["path"], len(v["data"]) // 1024, "KB")
    sys.exit(0)
from dotenv import load_dotenv
from supabase import create_client
for env in (os.path.join(ROOT, "backend", ".env"), os.path.join(ROOT, ".env")):
    load_dotenv(env)
store = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"]).storage.from_("question-media")
existing = {x["name"] for x in store.list("figures", {"limit": 10000})}
out = {}
for k, v in plan.items():
    if v["path"].split("/", 1)[1] not in existing:
        store.upload(v["path"], v["data"], {"content-type": "image/png", "upsert": "false"})
    out[k] = {"url": store.get_public_url(v["path"]).rstrip("?"), "storage_path": "question-media/" + v["path"],
              "sha": v["sha"], "origin": v["origin"], "file": v["file"], **({"spec": v["spec"]} if v.get("spec") else {})}
    print(k, out[k]["url"])
json.dump(out, open(os.path.join(d, "figure_urls.json"), "w"), indent=1)
