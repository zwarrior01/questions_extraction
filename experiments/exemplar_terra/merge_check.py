"""Question numbers: Terra v2 (earliest page per number) vs ChatGPT. python merge_check.py <phys11 dir>"""
import json, sys, os
G = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__))
MAP = {"302": "units_and_measurement", "303": "motion_in_a_straight_line", "304": "motion_in_a_plane", "305": "laws_of_motion", "306": "work_energy_and_power", "307": "systems_of_particles_and_rotational_moti", "308": "gravitation", "309": "mechanical_properties_of_solids", "310": "mechanical_properties_of_fluids", "311": "thermal_properties_of_matter", "312": "thermodynamics", "313": "kinetic_theory", "314": "oscillations", "315": "waves"}
key = lambda s: int(str(s).split(".")[-1])
for k, d in MAP.items():
    g = {key(q["number"]) for q in json.load(open(f"{G}/keep{k}/questions.json"))["questions"]}
    t = {}
    for q in json.load(open(f"{H}/out/{d}/questions_v2.json"))["questions"]:
        try: t.setdefault(key(q["number"]), q)
        except Exception: pass
    allq = g | set(t); top = max(allq)
    print(f"keep{k} gpt {len(g)} (max {max(g)}) terra {len(t)} (max {max(t)})  only-gpt {sorted(g - set(t))}  only-terra {sorted(set(t) - g)}  missing-from-both {[i for i in range(1, top + 1) if i not in allq]}")
