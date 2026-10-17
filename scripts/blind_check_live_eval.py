"""Runs the blind check against a REAL AI provider on original synthetic questions.

No database is used: questions live in memory and every network host other than the
provider's is refused. Covers intentionally wrong keys, numeric options, LaTeX (valid and
broken), true/false, a question with no correct option, a key edited after the solve, and
the same question under different option shuffles.

    python scripts/blind_check_live_eval.py --env-file /path/to/.env [--model deepseek-v4-flash] [--out report.json]

The env file only needs the provider key (e.g. DEEPSEEK_API_KEY); nothing is printed from it.
Exit status 0 only when every wrong key was held and nothing broken would be published.
"""
import argparse
import json
import os
import socket
import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.update({"SUPABASE_URL": "http://127.0.0.1:9", "SUPABASE_ANON_KEY": "offline", "SUPABASE_SERVICE_ROLE_KEY": "offline"})


def mcq(text, options, key):
    return {"question_type": "mcq", "question_text": text, "question_data": {"options": options, "correct_answer": key}}


def tof(text, key):
    return {"question_type": "tof", "question_text": text, "question_data": {"correct_answer": key}}


# (name, question, key_is_correct). Written for this evaluation; not from any book or paper.
QUESTIONS = [
    ("accel_latex_ok", mcq("A cart starts from rest and reaches $20\\ \\text{m s}^{-1}$ in $5\\ \\text{s}$ with uniform acceleration. Its acceleration is",
                           ["$5\\ \\text{m s}^{-2}$", "$4\\ \\text{m s}^{-2}$", "$2\\ \\text{m s}^{-2}$", "$100\\ \\text{m s}^{-2}$"], "$4\\ \\text{m s}^{-2}$"), True),
    ("ph_numeric_wrong", mcq("What is the pH of a $0.001\\ \\text{M}$ HCl solution at $25^\\circ\\text{C}$?", ["1", "2", "3", "11"], "11"), False),
    ("methane_numeric_ok", mcq("How many moles of $\\mathrm{O_2}$ are needed to burn 2 mol of $\\mathrm{CH_4}$ completely?", ["1", "2", "3", "4"], "4"), True),
    ("integral_latex_wrong", mcq("The value of $\\int_0^1 2x\\,dx$ is", ["$0$", "$1$", "$2$", "$\\frac{1}{2}$"], "$2$"), False),
    ("organelle_ok", mcq("Which organelle is the main site of aerobic respiration in a eukaryotic cell?",
                         ["Ribosome", "Mitochondrion", "Golgi apparatus", "Lysosome"], "Mitochondrion"), True),
    ("chromosomes_wrong", mcq("How many chromosomes does a normal human somatic cell contain?", ["23", "44", "46", "48"], "23"), False),
    ("parallel_ok", mcq("Resistors of $6\\,\\Omega$ and $3\\,\\Omega$ are connected in parallel. The equivalent resistance is",
                        ["$9\\,\\Omega$", "$2\\,\\Omega$", "$4.5\\,\\Omega$", "$18\\,\\Omega$"], "$2\\,\\Omega$"), True),
    ("kinetic_close_wrong", mcq("A 2 kg ball moves at 3 m/s. Its kinetic energy is", ["3 J", "6 J", "9 J", "18 J"], "6 J"), False),
    ("co2_moles_ok", mcq("How many moles are there in 44 g of $\\mathrm{CO_2}$?", ["0.5", "1", "2", "44"], "1"), True),
    ("charge_unit_tof_ok", tof("The SI unit of electric charge is the coulomb.", "True"), True),
    ("sound_tof_wrong", tof("Sound travels faster in air than in steel.", "True"), False),
    ("no_correct_option", mcq("What is $7 \\times 8$?", ["54", "58", "63", "64"], "54"), False),
    # Broken LaTeX: the solver may still answer, but the publication gate must refuse it.
    ("broken_brace", mcq("The derivative of $x^3$ with respect to $x$ is", ["$3x^2$", "$x^2$", "$3x$", "$\\frac{x^4}{4$"], "$3x^2$"), True),
    ("tab_corrupted_text", mcq("A runner covers 100 m in 10 s. The average speed is",
                               ["$10\text{ m/s}$", "$1\\text{ m/s}$", "$100\\text{ m/s}$", "$0.1\\text{ m/s}$"], "$10\text{ m/s}$"), True),
]


class Store:
    """The two calls run_blind_check makes on staged_questions, in memory."""

    def __init__(self, rows):
        self.rows = {r["id"]: r for r in rows}

    def table(self, name):
        assert name == "staged_questions", name
        store = self

        class Q:
            def select(self, *a): return self
            def in_(self, col, ids): self.ids = ids; return self
            def update(self, payload): self.payload = payload; return self
            def eq(self, col, value): self.ids = [value]; return self
            def execute(self):
                if hasattr(self, "payload"):
                    for i in self.ids:
                        store.rows[i].update(json.loads(json.dumps(self.payload)))
                return type("R", (), {"data": [json.loads(json.dumps(store.rows[i])) for i in self.ids if i in store.rows]})()
        return Q()


def only_provider_network(base_url):
    allowed = (urlparse(base_url).hostname or "").lower()
    real = socket.getaddrinfo

    def guarded(host, *a, **k):
        h = (host.decode() if isinstance(host, bytes) else str(host)).lower()
        if h != allowed:
            raise OSError(f"blocked: only {allowed} may be contacted")
        return real(host, *a, **k)
    socket.getaddrinfo = guarded


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--env-file", default=str(Path(__file__).resolve().parents[1] / "backend" / ".env"))
    ap.add_argument("--model", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    from dotenv import dotenv_values
    for k, v in dotenv_values(args.env_file).items():
        if k.endswith("_API_KEY") and v:
            os.environ.setdefault(k, v)

    from backend.services import blind_check as bc
    from backend.services.llm_providers import PROVIDERS, provider_for_model
    from backend.services.model_registry import get_task_model
    from backend.services.question_quality import lint_question
    model = get_task_model("blind_verification", args.model)
    spec = PROVIDERS[provider_for_model(model)]
    only_provider_network(os.getenv(spec["url_env"]) or spec["url"])

    # Every question twice, under two ids, so the solver sees two different option orders.
    rows, meta = [], {}
    for n, (name, q, key_ok) in enumerate(QUESTIONS):
        for copy_no in (1, 2):
            sid = f"{n:08x}-0000-4000-8000-{copy_no:012x}"
            rows.append({"id": sid, "verified": True, "question_data": json.loads(json.dumps(q)), "verification_data": {}})
            meta[sid] = (name, key_ok, copy_no)
    store = Store(rows)
    stats = bc.run_blind_check(list(store.rows), model=model, group_size=7, client_sb=store)

    report, problems = [], []
    for name, q, key_ok in QUESTIONS:
        runs = [r for sid, r in store.rows.items() if meta[sid][0] == name]
        checks = [r["verification_data"].get("blind_check") or {} for r in runs]
        orders = [bc.render(r["question_data"], "Q", r["id"])[1] for r in runs]
        lint = [i for i in lint_question(q) if i.startswith(("[STRUCTURE]", "[MARKUP]"))]
        publishable = [not lint and bc.promotion_block(r["question_data"], r["verification_data"]) is None for r in runs]
        entry = {"question": name, "key": bc.key_text(q), "key_is_correct": key_ok,
                 "solver_answers": [c.get("answer") for c in checks], "agrees": [c.get("agrees") for c in checks],
                 "why": [c.get("why") for c in checks if c.get("why")], "option_orders": orders,
                 "lint": lint, "would_publish": publishable}
        if not key_ok and any(publishable):
            problems.append(f"{name}: a wrong key would be published")
        if lint and any(publishable):
            problems.append(f"{name}: broken markup would be published")
        if len({c.get("answer") for c in checks}) > 1:
            entry["note"] = "different answers under different option orders"
        report.append(entry)

    # An edit after the solve: the stored result no longer applies.
    first = next(iter(store.rows.values()))
    edited = json.loads(json.dumps(first["question_data"]))
    edited["question_data"]["correct_answer"] = edited["question_data"]["options"][0]
    edit_block = bc.promotion_block(edited, first["verification_data"])
    if not edit_block or "changed after the blind solve" not in edit_block:
        problems.append("an edited key kept its blind check")

    correct = [e for e in report if e["key_is_correct"] and not e["lint"]]
    summary = {
        "model": model, "provider_calls": stats,
        "wrong_keys_held": sum(1 for e in report if not e["key_is_correct"] and not any(e["would_publish"])),
        "wrong_keys": sum(1 for e in report if not e["key_is_correct"]),
        "correct_keys_confirmed_both_orders": sum(1 for e in correct if all(e["agrees"])),
        "correct_keys": len(correct),
        "broken_markup_blocked": sum(1 for e in report if e["lint"] and not any(e["would_publish"])),
        "broken_markup": sum(1 for e in report if e["lint"]),
        "edit_after_solve": edit_block,
        "problems": problems,
    }
    print(f"{'question':24} {'key ok':6} {'solver (order 1 / order 2)':44} publish")
    for e in report:
        answers = " / ".join(str(a) for a in e["solver_answers"])
        print(f"{e['question']:24} {str(e['key_is_correct']):6} {answers[:44]:44} {e['would_publish']}{'  lint: ' + '; '.join(e['lint'])[:60] if e['lint'] else ''}")
    print(json.dumps(summary, indent=1))
    if args.out:
        Path(args.out).write_text(json.dumps({"summary": summary, "questions": report}, indent=1, ensure_ascii=False))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
