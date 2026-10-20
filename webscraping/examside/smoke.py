#!/usr/bin/env python3
"""Bounded live probes across observed layouts. Stops immediately on access denial.

Each probe has its own resumable state/output below work/, outside the main CSV.
Success proves only the sampled layouts, not full-site coverage.
"""
import argparse
import json
from pathlib import Path
import sys

import scraper
from validate_csv import audit

SAMPLES = {
    "jee-paper": "/past-years/year-wise/jee/jee-main/jee-main-2026-online-8th-april-evening-shift",
    "jee-chapter": "/past-years/jee/jee-main/physics/units-and-measurements",
    "neet-paper": "/past-years/year-wise/medical/neet/neet-2025",
    "gate-paper": "/past-years/year-wise/gate/gate-cse/gate-cse-2026-set-2",
    "ssc-chapter": "/past-years/ssc/ssc-cgl-tier-i/general-awareness/important-days",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pages", type=int, default=6, help="Maximum pages per probe")
    parser.add_argument("--state", type=Path, default=scraper.ROOT / "work/examside/smoke")
    parser.add_argument("--sample", action="append", choices=SAMPLES, help="Repeat to choose samples; default all five")
    args = parser.parse_args()
    reports = {}
    for name in args.sample or SAMPLES:
        folder = args.state / name
        output = folder / "sample.csv"
        code = scraper.main(["--seed", scraper.BASE + SAMPLES[name], "--state", str(folder),
                             "--output", str(output), "--max-pages", str(args.pages), "--attempts", "2"])
        crawl = json.loads(output.with_suffix(".report.json").read_text(encoding="utf-8"))
        reports[name] = {"crawl_exit_code": code, "crawl": crawl, "csv_audit": audit(output)}
        if crawl["status"] == "blocked":
            break
    scraper.atomic_json(args.state / "smoke.report.json", reports)
    print(json.dumps(reports, ensure_ascii=False, indent=2))
    return 0 if len(reports) == len(args.sample or SAMPLES) and all(
        r["csv_audit"]["valid"] and not r["crawl"]["pages"].get("failed", 0)
        and r["crawl"]["status"] != "blocked" for r in reports.values()) else 2


if __name__ == "__main__":
    sys.exit(main())
