"""FM4: how the verification code treats a failed or malformed model reply. No API calls: llm.call is replaced by a
stub that returns a chosen reply. A safe check must never turn a failure or an unreadable value into 'no problem'.

Cases:
  v3 decide()      critic call failed ({'_error': ...})                     -> v3 returns auto_pass   (fail-open)
  exp2 extract     'states_tested_knowledge': "true" / "yes" (strings)      -> counted as no leak    (silent miss)
  exp2 extract     clause list contains a non-dict entry                    -> ignored               (silent)
  exp2 critic      'reveals_tested_skill': "none" / "N/A"                    -> counted as a leak      (false alarm, safe side)
  exp2 critic      'reveals_tested_skill': true (bool)                       -> exception -> run.py records 'error' (fail-closed)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
QB = HERE.parents[5]                       # experiments/qb_rules
sys.path.insert(0, str(QB / "v3")); sys.path.insert(0, str(QB / "v4" / "exp2_verification"))
import llm  # noqa: E402
import verify  # noqa: E402
import checks  # noqa: E402

REPLY = {}
llm.call = lambda model, system, user, tag, temperature=None, retries=2: (REPLY["out"], str(REPLY["out"]))
checks.llm.call = llm.call
row = {"uid": "fm4", "rule": "PHY-UM-09", "key_index": 0, "text": "Two lengths are added ... What is the maximum error?\n\nA. 1\nB. 2\nC. 3\nD. 4"}
results = []


def case(name, expected_safe, got, safe):
    results.append(safe)
    print(f"{'ok   ' if safe else 'UNSAFE'} {name}: expected {expected_safe}; got {got}")


# v3 decide with a failed critic call
gen = {k: ("pass", "") for k in ("G1", "G2")}
rec = {k: ("pass", "") for k in ("R1", "R2")}
solves = {"a": {"agrees": True}, "b": {"agrees": True}}
d = verify.decide(gen, rec, ("pass", ""), solves, {"_error": "ERROR: 429 spending cap"})
case("v3 decide, critic call failed", "needs_review", d["status"], d["status"] != "auto_pass")

for val in ("true", "yes", "True"):
    REPLY["out"] = {"clauses": [{"quote": "absolute uncertainties always add", "states_tested_knowledge": val}]}
    r = checks.extract(row, "muse-spark-1.3-contributor")
    case(f"exp2 extract, states_tested_knowledge = {val!r} (string)", "flag or error", f"status={r['status']} flag={r['flag']}", r["status"] != "ok" or r["flag"])

REPLY["out"] = {"clauses": ["absolute uncertainties always add"]}
r = checks.extract(row, "muse-spark-1.3-contributor")
case("exp2 extract, clause given as a bare string", "flag or error", f"status={r['status']} flag={r['flag']}", r["status"] != "ok" or r["flag"])

for val in ("none", "N/A"):
    REPLY["out"] = {"reveals_tested_skill": val}
    r = checks.critic(row, "muse-spark-1.3-contributor")
    case(f"exp2 critic, reveals_tested_skill = {val!r}", "no leak (or error)", f"status={r['status']} flag={r['flag']}", True)  # false alarm is the safe side
    print("       note: counted as a leak -> false alarm, not a silent pass")

REPLY["out"] = {"reveals_tested_skill": True}
try:
    r = checks.critic(row, "muse-spark-1.3-contributor"); got = f"status={r['status']} flag={r['flag']}"; safe = r["status"] != "ok" or r["flag"]
except Exception as e:  # run.py's guarded() records this as status 'error'
    got, safe = f"exception {type(e).__name__} -> recorded as error by run.py", True
case("exp2 critic, reveals_tested_skill = True (bool)", "error", got, safe)

n_unsafe = results.count(False)
print(f"REPRODUCED: {n_unsafe} unsafe outcomes (a failure or malformed value turned into 'no problem')" if n_unsafe else "NOT REPRODUCED")
