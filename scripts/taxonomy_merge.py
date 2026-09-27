"""
Merge duplicate topic sets created by Path 2 into the NCERT topics of a chapter.

    python scripts/taxonomy_merge.py "MOTION IN A STRAIGHT LINE" "Units and Measurement"          # plan only
    python scripts/taxonomy_merge.py "MOTION IN A STRAIGHT LINE" "Units and Measurement" --apply  # backup + apply

Rules (decided by meaning, text-embedding-3-small):
  * a custom subtopic that means the same as an NCERT subtopic (>= DUP_SUB) is a DUPLICATE: dropped, and
    everything that points at it is re-pointed to the NCERT subtopic
  * a custom subtopic with no twin but a clear NCERT home topic (>= HOME_TOPIC) MOVES under that topic
  * a custom topic whose subtopics all went away is removed; its video segments / chunks are re-pointed
    to the NCERT topic its content is closest to (videos are reprocessed afterwards anyway)
  * a custom topic with no NCERT home is KEPT as its own topic (optionally renamed)
NCERT topics are the ones whose name starts with a section number ("2.1 ...").
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8")

import numpy as np  # noqa: E402

from backend.services.supabase_service import get_supabase_client  # noqa: E402
from backend.services.embedding_service import embed_texts  # noqa: E402

REPLAN = False
DUP_SUB = 0.80
HOME_TOPIC = 0.50
RENAME = {"measuring instruments and conclusion": "Measuring Instruments (Vernier Callipers, Screw Gauge)"}
REFS = [  # (table, column) that can point at a topic / subtopic
    ("video_subtopic_segments", "topic_id"), ("video_subtopic_segments", "subtopic_id"),
    ("textbook_chunks", "topic_id"), ("textbook_chunks", "subtopic_id"),
    ("questions", "subtopic_id"), ("question_subtopics", "subtopic_id"),
    ("subtopic_match_candidates", "matched_topic_id"), ("subtopic_match_candidates", "matched_subtopic_id"),
    ("subtopic_match_candidates", "parent_topic_id"), ("subtopic_match_candidates", "resolved_entity_id"),
    ("topic_subtopic_embeddings", "topic_id"), ("topic_subtopic_embeddings", "subtopic_id"),
]


def unit(m):
    m = np.asarray(m, dtype=np.float32)
    return m / (np.linalg.norm(m, axis=1, keepdims=True) + 1e-9)


def refs(sb, ids):
    out = {}
    for table, col in REFS:
        for i in range(0, len(ids), 50):
            try:
                rows = sb.table(table).select("id," + col).in_(col, ids[i:i + 50]).execute().data or []
            except Exception:
                rows = []
            for r in rows:
                out.setdefault(r[col], []).append((table, col, r["id"]))
    return out


JUDGE_SYSTEM = """You clean a chapter's syllabus. The NCERT topics (numbered) are the reference. Some CUSTOM topics were
created later and may duplicate NCERT content. For EACH custom subtopic decide, from what its video segments
actually teach (descriptions given), exactly one action:
- "duplicate": it teaches the same thing as an existing NCERT subtopic -> give that S-key in "target".
- "move": it is a real concept missing from the NCERT subtopics but belongs under an NCERT topic -> T-key in "target".
- "keep": it belongs to no NCERT topic (e.g. JEE-only content absent from the NCERT chapter) -> "target": null.
Judge by content, not by wording. Return ONLY JSON: [{"s":"C1","action":"move","target":"T1","why":"<= 12 words"}]"""


def judge(ncert, n_subs, tname, custom, c_subs, descs):
    """LLM decision per custom subtopic from content; returns {custom_sub_id: (action, target, why)}."""
    import json_repair
    from backend.services.llm_providers import get_chat_client, provider_for_model
    from backend.services.model_registry import get_task_model
    model = get_task_model("taxonomy")
    client = get_chat_client(provider_for_model(model))
    t_keys = {f"T{i + 1}": t for i, t in enumerate(ncert)}
    s_keys = {f"S{i + 1}": s for i, s in enumerate(n_subs)}
    c_keys = {f"C{i + 1}": s for i, s in enumerate(c_subs)}
    lines = ["NCERT TOPICS:"]
    for tk, t in t_keys.items():
        lines.append(f"{tk} {t['name']}: " + "; ".join(f"{sk} {s['name']}" for sk, s in s_keys.items() if s["topic_id"] == t["id"]))
    lines.append("\nCUSTOM SUBTOPICS:")
    for ck, s in c_keys.items():
        d = " / ".join(descs.get(s["topic_id"], []))[:700]
        lines.append(f"{ck} {tname[s['topic_id']]} > {s['name']}\n   teaches: {d or '(no description)'}")
    r = client.chat.completions.create(model=model, temperature=0, messages=[
        {"role": "system", "content": JUDGE_SYSTEM}, {"role": "user", "content": "\n".join(lines)}])
    out = json_repair.repair_json(r.choices[0].message.content or "[]", return_objects=True)
    res = {}
    for x in out if isinstance(out, list) else []:
        if isinstance(x, dict) and x.get("s") in c_keys:
            tgt = str(x.get("target") or "").strip().upper()
            res[c_keys[x["s"]]["id"]] = (str(x.get("action") or "keep"), s_keys.get(tgt) or t_keys.get(tgt), str(x.get("why") or ""))
    return res, int(getattr(r.usage, "total_tokens", 0) or 0)


def plan_chapter(sb, name):
    ch = sb.table("chapters").select("id,name").ilike("name", name).execute().data[0]
    topics = sb.table("topics").select("id,name").eq("chapter_id", ch["id"]).execute().data
    subs = sb.table("subtopics").select("id,name,topic_id").in_("topic_id", [t["id"] for t in topics]).execute().data
    ncert = [t for t in topics if re.match(r"^\s*\d+(\.\d+)+", t["name"])]
    custom = [t for t in topics if t not in ncert]
    tname = {t["id"]: t["name"] for t in topics}
    n_subs = [s for s in subs if s["topic_id"] in {t["id"] for t in ncert}]
    c_subs = [s for s in subs if s["topic_id"] in {t["id"] for t in custom}]
    descs = {}
    for t in custom:  # what the custom topic's video segments actually teach
        rows = sb.table("video_subtopic_segments").select("description").eq("topic_id", t["id"]).execute().data or []
        descs[t["id"]] = [str(r.get("description") or "")[:350] for r in rows if r.get("description")]
    # decisions are saved with the plan, so --apply does exactly what was shown (an LLM may answer differently)
    plan_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups", f"taxonomy_merge_plan_{ch['id']}.json")
    by_id = {s["id"]: s for s in subs}
    saved = None
    if os.path.exists(plan_path) and not REPLAN:
        with open(plan_path, encoding="utf-8") as fh:
            saved = json.load(fh)
    if saved and set(saved) == {s["id"] for s in c_subs}:
        decisions = {sid: (a, by_id.get(tid) or next((t for t in topics if t["id"] == tid), None), why)
                     for sid, (a, tid, why) in saved.items()}
        tokens = 0
    else:
        decisions, tokens = judge(ncert, n_subs, tname, custom, c_subs, descs) if c_subs else ({}, 0)
        os.makedirs(os.path.dirname(plan_path), exist_ok=True)
        with open(plan_path, "w", encoding="utf-8") as fh:
            json.dump({sid: (a, (tgt or {}).get("id"), why) for sid, (a, tgt, why) in decisions.items()}, fh, ensure_ascii=False)

    # embedding similarity of the content, shown as supporting evidence
    content = lambda s: f"{s['name']}. " + " ".join(descs.get(s["topic_id"], []))[:800]  # noqa: E731
    NS = unit(embed_texts([f"{tname[s['topic_id']]} > {s['name']}" for s in n_subs]))
    NT = unit(embed_texts([t["name"] + ": " + "; ".join(s["name"] for s in n_subs if s["topic_id"] == t["id"]) for t in ncert]))
    CS = unit(embed_texts([content(s) for s in c_subs])) if c_subs else np.zeros((0, NS.shape[1]))
    ref = refs(sb, [t["id"] for t in custom] + [s["id"] for s in c_subs])

    steps = []
    for t in custom:
        its = [(k, s) for k, s in enumerate(c_subs) if s["topic_id"] == t["id"]]
        sub_steps = []
        for k, s in its:
            action, target, why = decisions.get(s["id"], ("keep", None, "no decision returned"))
            j, h = int((CS[k] @ NS.T).argmax()), int((CS[k] @ NT.T).argmax())
            ev = {"nearest_sub": n_subs[j]["name"], "nearest_sub_sim": float(CS[k] @ NS[j]),
                  "nearest_topic": ncert[h]["name"], "nearest_topic_sim": float(CS[k] @ NT[h])}
            if action == "duplicate" and target in n_subs:
                sub_steps.append({"action": "duplicate", "subtopic": s, "into": target, "why": why, **ev})
            elif action == "move" and target in ncert:
                sub_steps.append({"action": "move", "subtopic": s, "to_topic": target, "why": why, **ev})
            else:
                sub_steps.append({"action": "keep", "subtopic": s, "why": why, **ev})
        keep_topic = any(x["action"] == "keep" for x in sub_steps) or not sub_steps
        # a removed topic's own rows (video segments, chunks) go to where most of its subtopics went
        dest = [x.get("to_topic") or next((tt for tt in ncert if tt["id"] == x["into"]["topic_id"]), None)
                for x in sub_steps if x["action"] != "keep"]
        dest = [d for d in dest if d]
        home = max(dest, key=dest.count) if dest else None
        steps.append({"topic": t, "keep": keep_topic, "rename": RENAME.get(t["name"].lower()) if keep_topic else None,
                      "home": home, "subs": sub_steps, "refs": len(ref.get(t["id"], [])),
                      "sub_refs": {x["subtopic"]["id"]: len(ref.get(x["subtopic"]["id"], [])) for x in sub_steps}})
    print(f"[{ch['name']}] judge tokens: {tokens}")
    return ch, steps, ref


def show(ch, steps):
    print(f"\n=== {ch['name']}")
    for st in steps:
        t = st["topic"]
        if st.get("drop"):
            print(f"\n  CUSTOM TOPIC  {t['name']}   [{st['refs']} rows point at it]\n     -> DROP entirely "
                  f"(topic + {len(st['subs'])} subtopic(s); its video segments deleted with a backup, review items unlinked)")
            continue
        if st["keep"]:
            verdict = "KEEP as its own topic" + (f' -- renamed to "{st["rename"]}"' if st["rename"] else "")
        else:
            verdict = f"REMOVE -- its own rows move to '{st['home']['name'] if st['home'] else '?'}'"
        print(f"\n  CUSTOM TOPIC  {t['name']}   [{st['refs']} rows point at it]\n     -> {verdict}")
        for x in st["subs"]:
            sub, n = x["subtopic"], st["sub_refs"][x["subtopic"]["id"]]
            ev = f"(evidence: nearest NCERT subtopic '{x['nearest_sub']}' {x['nearest_sub_sim']:.2f}, topic '{x['nearest_topic']}' {x['nearest_topic_sim']:.2f})"
            if x["action"] == "duplicate":
                print(f"     '{sub['name']}' [{n} refs]: DUPLICATE of '{x['into']['name']}' -> dropped, refs re-pointed. {x['why']}\n        {ev}")
            elif x["action"] == "move":
                print(f"     '{sub['name']}' [{n} refs]: MOVE under '{x['to_topic']['name']}'. {x['why']}\n        {ev}")
            else:
                print(f"     '{sub['name']}' [{n} refs]: KEEP. {x['why']}\n        {ev}")


def apply(sb, ch, steps, ref, backup):
    for st in steps:
        t = st["topic"]
        if st.get("drop"):
            drop_topic(sb, st, ref, backup)
            continue
        for s in st["subs"]:
            sub = s["subtopic"]
            if s["action"] == "duplicate":
                for table, col, rid in ref.get(sub["id"], []):
                    backup.append({"table": table, "id": rid, "col": col, "old": sub["id"]})
                    if table == "topic_subtopic_embeddings":
                        sb.table(table).delete().eq("id", rid).execute()
                    else:
                        sb.table(table).update({col: s["into"]["id"]}).eq("id", rid).execute()
                backup.append({"table": "subtopics", "deleted": sub})
                sb.table("subtopics").delete().eq("id", sub["id"]).execute()
            elif s["action"] == "move":
                backup.append({"table": "subtopics", "id": sub["id"], "col": "topic_id", "old": sub["topic_id"]})
                sb.table("subtopics").update({"topic_id": s["to_topic"]["id"]}).eq("id", sub["id"]).execute()
                sb.table("topic_subtopic_embeddings").update({"topic_id": s["to_topic"]["id"]}).eq("subtopic_id", sub["id"]).execute()
        if st["keep"]:
            if st["rename"]:
                backup.append({"table": "topics", "id": t["id"], "col": "name", "old": t["name"]})
                sb.table("topics").update({"name": st["rename"]}).eq("id", t["id"]).execute()
            continue
        for table, col, rid in ref.get(t["id"], []):
            backup.append({"table": table, "id": rid, "col": col, "old": t["id"]})
            if table == "topic_subtopic_embeddings":
                sb.table(table).delete().eq("id", rid).execute()
            else:
                sb.table(table).update({col: st["home"]["id"]}).eq("id", rid).execute()
        backup.append({"table": "topics", "deleted": t})
        sb.table("topics").delete().eq("id", t["id"]).execute()


def override_moves(sb, ch, steps, moves):
    """Reviewer overrides like "Distance and Displacement=2.1 Introduction"; written back into the saved plan."""
    if not moves:
        return
    topics = sb.table("topics").select("id,name").eq("chapter_id", ch["id"]).execute().data
    plan_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups", f"taxonomy_merge_plan_{ch['id']}.json")
    with open(plan_path, encoding="utf-8") as fh:
        saved = json.load(fh)
    for m in moves:
        sub_name, _, topic_name = m.partition("=")
        target = next((t for t in topics if t["name"].strip().lower() == topic_name.strip().lower()), None)
        for st in steps:
            for x in st["subs"]:
                if x["subtopic"]["name"].strip().lower() == sub_name.strip().lower() and target:
                    x.update(action="move", to_topic=target, why="reviewer override")
                    saved[x["subtopic"]["id"]] = ["move", target["id"], "reviewer override"]
                    dest = [y.get("to_topic") for y in st["subs"] if y["action"] == "move"]
                    st["home"] = dest[0] if dest else st["home"]
    with open(plan_path, "w", encoding="utf-8") as fh:
        json.dump(saved, fh, ensure_ascii=False)


def mark_drops(steps, drop_names):
    """Topics the user wants gone entirely (e.g. a course intro that is mostly advertising)."""
    wanted = {d.strip().lower() for d in drop_names}
    for st in steps:
        if st["topic"]["name"].strip().lower() in wanted:
            st["drop"], st["keep"] = True, False


def drop_topic(sb, st, ref, backup):
    """Removes a topic and its subtopics. Video segments pointing at them are deleted (full rows backed up);
    review items and chunks lose the link; never touches questions."""
    t = st["topic"]
    ids = [t["id"]] + [x["subtopic"]["id"] for x in st["subs"]]
    if any(table in ("questions", "question_subtopics") for i in ids for table, _, _ in ref.get(i, [])):
        raise RuntimeError(f"'{t['name']}' has questions linked to it; re-link them before dropping.")
    for i in ids:
        for table, col, rid in ref.get(i, []):
            if table in ("video_subtopic_segments", "topic_subtopic_embeddings"):
                row = sb.table(table).select("*").eq("id", rid).execute().data
                if row:
                    backup.append({"table": table, "deleted_row": row[0]})
                    sb.table(table).delete().eq("id", rid).execute()
            else:
                backup.append({"table": table, "id": rid, "col": col, "old": i})
                sb.table(table).update({col: None}).eq("id", rid).execute()
    for x in st["subs"]:
        backup.append({"table": "subtopics", "deleted_row": x["subtopic"]})
        sb.table("subtopics").delete().eq("id", x["subtopic"]["id"]).execute()
    backup.append({"table": "topics", "deleted_row": t})
    sb.table("topics").delete().eq("id", t["id"]).execute()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("chapters", nargs="+")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--drop", action="append", default=[], help="custom topic to remove entirely (repeatable)")
    ap.add_argument("--replan", action="store_true", help="ask the model again instead of using the saved plan")
    ap.add_argument("--move", action="append", default=[],
                    help='override one decision: "custom subtopic name=NCERT topic name" (saved into the plan)')
    args = ap.parse_args()
    global REPLAN
    REPLAN = args.replan
    sb = get_supabase_client()
    plans = [plan_chapter(sb, c) for c in args.chapters]
    for ch, steps, _ in plans:
        mark_drops(steps, args.drop)
        override_moves(sb, ch, steps, args.move)
        show(ch, steps)
    if not args.apply:
        print("\n[PLAN ONLY -- nothing changed]")
        return
    backup = []
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups", f"taxonomy_merge_{datetime.now():%Y%m%d_%H%M%S}.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        for ch, steps, ref in plans:
            apply(sb, ch, steps, ref, backup)
    finally:
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(backup, fh, ensure_ascii=False, default=str)
        print(f"\nbackup of every change: {path}")


if __name__ == "__main__":
    main()
