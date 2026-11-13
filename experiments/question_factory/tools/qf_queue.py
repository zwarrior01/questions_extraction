"""Several chapters, one after another, unattended: ./qf.sh queue <slug> [<slug> ...] [--sets N]

Each chapter runs `qf auto` (writes, blind-solves, reviews, benchmarks against the owner's references, fixes). When a
plan's weekly allowance is used up the queue waits and tries again every hour until it refills; a chapter that stops
for another reason is reported and the queue moves on. Progress: ~/projects/qf_runs/logs/queue.log
"""
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.environ.get("QF_RUNS", os.path.expanduser("~/projects/qf_runs"))


def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M')}] {msg}"
    print(line, flush=True)
    with open(os.path.join(RUNS, "logs", "queue.log"), "a") as fh:
        fh.write(line + "\n")


def report(slug):
    p = os.path.join(RUNS, slug, "experiments", "question_factory", "chapters", slug, "AUTO_REPORT.md")
    return open(p).read() if os.path.exists(p) else ""


def main(argv):
    sets = argv[argv.index("--sets") + 1] if "--sets" in argv else None
    slugs = [a for a in argv if not a.startswith("--") and a != sets]
    os.makedirs(os.path.join(RUNS, "logs"), exist_ok=True)
    log(f"queue: {', '.join(slugs)}" + (f" (sets {sets})" if sets else ""))
    for slug in slugs:
        for attempt in range(48):
            log(f"{slug}: run {attempt + 1}")
            with open(os.path.join(RUNS, "logs", f"{slug}.console.log"), "a") as fh:
                subprocess.run(["./qf.sh", "auto", slug] + (["--sets", sets] if sets else []), cwd=HERE, stdout=fh, stderr=subprocess.STDOUT)
            if os.path.exists(os.path.join(RUNS, slug + ".lock")):
                try:
                    pid = int(open(os.path.join(RUNS, slug + ".lock")).read())
                    os.kill(pid, 0)
                    log(f"{slug}: another queue is working on it; next chapter")
                    break
                except (OSError, ValueError):
                    pass
            r = report(slug)
            head = re.search(r"\*\*([A-Z ]+)\*\*(.*)", r)
            status, why = (head.group(1), head.group(2)) if head else ("UNKNOWN", "")
            log(f"{slug}: {status}{why[:200]}")
            if status in ("READY", "NEEDS DECISION"):
                break
            if "weekly allowance" in why or "5-hour" in why or "limit" in why:
                log(f"{slug}: waiting for the allowance to refill (trying again in an hour)")
                time.sleep(3600)
                continue
            break                                   # stopped for another reason: reported; the next chapter goes on
    log("queue finished")


if __name__ == "__main__":
    main(sys.argv[1:])
