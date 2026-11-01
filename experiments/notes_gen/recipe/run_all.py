"""Expand many recipes in parallel and summarise.  python run_all.py <recipes dir> [workers]"""
import glob, json, os, sys, time, traceback
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import expand
from openai import OpenAI
files = sorted(glob.glob(os.path.join(sys.argv[1], "*.json")))
client = OpenAI()
def one(p):
    t = time.time()
    r = json.load(open(p, encoding="utf-8"))
    try:
        spec, meta = expand.build(r, client)
        os.makedirs(os.path.join(expand.HERE, "out"), exist_ok=True)
        json.dump(spec, open(os.path.join(expand.HERE, "out", r["qid"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return (r["qid"], "ok", round(time.time() - t), meta)
    except Exception as e:
        return (r["qid"], "FAIL", round(time.time() - t), str(e)[:700])
with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 4) as ex:
    res = list(ex.map(one, files))
for q, st, secs, m in res:
    print(q, st, secs, "s", json.dumps(m, ensure_ascii=False)[:500] if st != "ok" else json.dumps({"tries": m.get("tries"), "same": (m.get("answer_check") or {}).get("same")}))
print("USAGE", expand.USAGE, "ok", sum(r[1] == "ok" for r in res), "of", len(res))
