#!/usr/bin/env python3
"""Compare EVERY question in a cached raw paper index against extracted rows.

No network calls. This is a source-coverage comparison, not answer-key validation.
"""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import sqlite3
import sys

import scraper as s


def compare(state, paper):
    raw = gzip.decompress((state / 'cache' / (s.sha(paper) + '.html.gz')).read_bytes())
    _, links, _ = s.parse_page(raw, paper)
    expected = {c['_source_question_id']: c for c in links.values() if c.get('_source_question_id')}
    db = sqlite3.connect(state / 'crawl.sqlite3')
    rows = [json.loads(r[0]) for r in db.execute('SELECT payload FROM questions')]
    actual = {r.get('source_question_id'): r for r in rows if r['language'] == 'en'}
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    mismatches = [qid for qid in expected.keys() & actual.keys()
                  if expected[qid]['_preview_hash'] != actual[qid].get('_preview_hash')]
    pages = dict(db.execute('SELECT status,count(*) FROM pages GROUP BY status'))
    db.close()
    return {'paper_url': paper, 'expected_question_ids': len(expected), 'english_rows': len(actual),
            'all_language_rows': len(rows), 'language_counts': dict(Counter(r['language'] for r in rows)),
            'expected_subject_counts': dict(Counter(c.get('subject', '') for c in expected.values())),
            'missing_ids': missing, 'extra_ids': extra, 'stem_mismatches': mismatches,
            'answer_status_counts': dict(Counter(r['answer_status'] for r in rows)), 'pages': pages,
            'passed': bool(expected) and not (missing or extra or mismatches or any(pages.get(k, 0) for k in ('failed', 'pending', 'running'))),
            'method': 'All source IDs and normalized math/image-aware stems compared against cached raw HTML index; answer keys not independently verified.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--state', type=Path, required=True)
    p.add_argument('--paper', required=True)
    p.add_argument('--out', type=Path)
    args = p.parse_args()
    report = compare(args.state, args.paper)
    if args.out:
        s.atomic_json(args.out, report)
    print(json.dumps(report, indent=2))
    return 0 if report['passed'] else 2


if __name__ == '__main__':
    sys.exit(main())
