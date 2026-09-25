"""
Cross-check staged_questions against the production `questions` table and clean up staging.

  python -m scripts.reconcile_staging            # report only, changes nothing
  python -m scripts.reconcile_staging --apply    # delete rows already in production,
                                                 # promote verified rows that are not, re-check

Run from the repo root with backend/.env configured (SUPABASE_URL, SUPABASE_ANON_KEY).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.staging_reconcile import format_report, reconcile_staging  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="actually delete/promote (default: dry run)")
    parser.add_argument("--json", metavar="PATH", help="also write the full per-row result to this file")
    args = parser.parse_args()

    result = reconcile_staging(apply=args.apply)
    print(format_report(result))
    if args.json:
        with open(args.json, "w") as f:
            json.dump(result, f, indent=2, default=str)
        print(f"\nFull per-row details written to {args.json}")


if __name__ == "__main__":
    main()
