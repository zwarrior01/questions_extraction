"""Re-run the program's checks on items already written (after a checker fix), with no model call.

  python tools/recheck.py <slug> [levels...]
"""
import glob
import json
import os
import sys

from common import chapter_dir, dump
from generate import check_item, figures

slug = sys.argv[1]
only = set(sys.argv[2:])
d = chapter_dir(slug)
for f in sorted(glob.glob(f"{d}/items/*.json")):
    lv = json.load(open(f))
    if only and lv["level"] not in only:
        continue
    items = {r["variant"]: r["item"] for r in lv["items"] if r.get("item")}
    verdict = figures(items)
    for r in lv["items"]:
        if r.get("item"):
            r["problems"], r["solved"] = check_item(r["item"], r["variant"], verdict)
    dump(f, lv)
    print(lv["level"], [(r["variant"], r["problems"]) for r in lv["items"] if r["problems"]] or "all pass")
