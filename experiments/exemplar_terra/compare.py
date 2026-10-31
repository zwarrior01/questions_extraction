"""Terra's questions vs ChatGPT's (phys11 branch): per chapter, which questions differ and on which page.
python experiments/exemplar_terra/compare.py <dir with keepNNN/questions.json>"""
import json, glob, os, re, sys, difflib, collections
HERE = os.path.dirname(os.path.abspath(__file__))
G = sys.argv[1]
norm = lambda s: re.sub(r"[^a-z0-9]+", "", (s or "").lower().replace("\\text", "").replace("\\mathrm", ""))
MAP = {"302": "units_and_measurement", "303": "motion_in_a_straight_line", "304": "motion_in_a_plane", "305": "laws_of_motion", "306": "work_energy_and_power", "307": "systems_of_particles_and_rotational_moti", "308": "gravitation", "309": "mechanical_properties_of_solids", "310": "mechanical_properties_of_fluids", "311": "thermal_properties_of_matter", "312": "thermodynamics", "313": "kinetic_theory", "314": "oscillations", "315": "waves"}
report, total = {}, collections.Counter()
for k, d in MAP.items():
    g = json.load(open(f"{G}/keep{k}/questions.json"))["questions"]
    t = json.load(open(f"{HERE}/out/{d}/questions.json"))["questions"]
    # Terra's numbers arrive as numbers (4.10 -> 4.1), so questions are matched by position in the book instead
    tl = []
    for q in t:
        if q.get("continued") and tl:
            tl[-1]["text"] = (tl[-1].get("text") or "") + " " + (q.get("text") or ""); tl[-1]["options"] = (tl[-1].get("options") or []) + (q.get("options") or []); continue
        tl.append(dict(q))
    tm = {i + 1: q for i, q in enumerate(tl)}
    rows = []
    for q in g:
        n = int(str(q["number"]).split(".")[-1]) if False else g.index(q) + 1; o = tm.get(n)
        if not o: rows.append((q["number"], q["page"], "missing in Terra", 0)); continue
        gt = norm(q["text"] + "".join(q.get("options") or [])); tt = norm((o.get("text") or "") + "".join(o.get("options") or []))
        r = difflib.SequenceMatcher(None, gt, tt).ratio()
        nopt = (len(q.get("options") or []), len(o.get("options") or []))
        why = []
        if r < 0.97: why.append(f"text {r:.2f}")
        if nopt[0] != nopt[1]: why.append(f"options {nopt[0]} vs {nopt[1]}")
        if bool(q.get("has_figure")) != bool(o.get("has_figure")): why.append(f"figure {q.get('has_figure')} vs {o.get('has_figure')}")
        if why: rows.append((q["number"], q["page"], "; ".join(why), r))
    extra = [n for n in tm if n > len(g)]
    report[k] = {"gpt": len(g), "terra": len(tm), "differ": rows, "terra_only": extra}
    total["differ"] += len(rows); total["all"] += len(g)
    print(f"keep{k} {d[:24]:24} gpt {len(g):3} terra {len(tm):3} differ {len(rows):3} terra-only {extra}")
print(dict(total))
json.dump(report, open(f"{HERE}/compare_report.json", "w"), indent=1, ensure_ascii=False)
