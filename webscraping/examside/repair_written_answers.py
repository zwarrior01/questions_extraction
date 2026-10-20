#!/usr/bin/env python3
"""Recompute derived MCQ explanation keys after a parser correction, offline.

Stop the checkpoint writer first. Default is a dry run. --apply saves a guarded
before/after journal and changes only derived answer fields in the LOCAL SQLite
checkpoint, then exports the CSV. Source question/options/explanation are untouched.
"""
import argparse
import json
from pathlib import Path
import re
import sys

from lxml import html
import scraper as s


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--state', type=Path, default=s.ROOT / 'work/examside/all')
    p.add_argument('--output', type=Path, default=s.ROOT / 'data/examside_questions.csv')
    p.add_argument('--apply', action='store_true')
    args = p.parse_args()
    store = s.Store(args.state / 'crawl.sqlite3')
    fields = ('answer_json', 'answer_status', 'answer_source', 'quality_flags_json')
    updates, journal = [], []
    for record_id, payload in store.db.execute('SELECT id,payload FROM questions'):
        row = json.loads(payload)
        if row['answer_status'] == 'conflict' or row['answer_source'] not in ('', 'written explanation option key'):
            continue
        if 'MCQ' not in row['question_type'].upper():
            continue
        before = {k: row[k] for k in fields}
        answer, status, source = s.extract_answer(row['options_json'], html.Element('div'), row['explanation_text'])
        if re.search('Multiple|More.*One', row['question_type'], re.I):
            answer, status, source = None, 'unresolved', ''
        row.update(answer_json=answer, answer_status=status, answer_source=source)
        row['quality_flags_json'] = sorted(set(f for f in row['quality_flags_json'] if f != 'unresolved_answer') | ({'unresolved_answer'} if status == 'unresolved' else set()))
        after = {k: row[k] for k in fields}
        # Flag order is immaterial; source rows can accumulate the same flags
        # in a different order when chapter/paper versions are merged.
        comparable_before = dict(before, quality_flags_json=sorted(set(before['quality_flags_json'])))
        if comparable_before == after:
            continue
        journal.append({'record_id': record_id, 'source_question_id': row.get('source_question_id'),
                        'exam': row['exam'], 'before': before, 'after': after,
                        'source_urls': row['source_urls_json'], 'source_conclusion': row['explanation_text'][-1500:]})
        updates.append((s.dumps(row), record_id, payload))
    folder = args.state / 'written-answer-repairs'
    folder.mkdir(exist_ok=True)
    name = s.now().replace(':', '-').replace('+', '_')
    destination = folder / (name + '.json')
    s.atomic_json(destination, {'at': s.now(), 'applied': False, 'parser_sha256': s.sha(Path(s.__file__).read_text()), 'changes': journal})
    if args.apply:
        store.db.execute('BEGIN IMMEDIATE')
        for payload, record_id, old in updates:
            cursor = store.db.execute('UPDATE questions SET payload=? WHERE id=? AND payload=?', (payload, record_id, old))
            if cursor.rowcount != 1:
                store.db.rollback()
                raise RuntimeError('Checkpoint changed after dry plan; no changes committed')
        store.db.commit()
        s.atomic_json(destination, {'at': s.now(), 'applied': True, 'parser_sha256': s.sha(Path(s.__file__).read_text()), 'changes': journal})
        s.export(store, args.output)
    print(json.dumps({'derived_answers_changed': len(updates), 'applied': args.apply, 'journal': str(destination)}, indent=2))
    store.db.close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
