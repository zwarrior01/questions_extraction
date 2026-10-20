#!/usr/bin/env python3
"""Correct false translated identities using cached per-card language evidence.

Offline migration for checkpoints made before per-card language detection. Stop
the crawler first. Dry-run by default; --apply journals full affected payloads,
merges proven English fallbacks and removes only the false local identities.
"""
import argparse
import gzip
import json
from pathlib import Path
from uuid import uuid4

import scraper as s


def repair(state, output, apply=False):
    store = s.Store(state / 'crawl.sqlite3')
    old = dict(store.db.execute("SELECT q.id,q.payload FROM questions q JOIN extracted_ids e ON q.id=e.record_id WHERE e.language!='en'"))
    decoded = {key: json.loads(value) for key, value in old.items()}
    urls = {u for row in decoded.values() for u in row['source_urls_json']}
    parsed, missing, actual_ids = {}, set(), set()
    native_keys = {(r['exam_group'], r['exam'], r['source_question_id']) for r in decoded.values()}
    for url in sorted(urls):
        cache = state / 'cache' / (s.sha(url) + '.html.gz')
        if not cache.exists():
            missing.add(url)
            continue
        rows = s.parse_page(gzip.decompress(cache.read_bytes()), url)[0]
        actual_ids.update(r['record_id'] for r in rows)
        # Keep only possible fallback payloads, rather than all repeated SVG
        # fragments from every translated response in memory.
        parsed[url] = [r for r in rows if r['language'] == 'en'
                       and (r['exam_group'], r['exam'], r['source_question_id']) in native_keys]
    changes, uncertain = [], []
    for record_id, row in decoded.items():
        if record_id in actual_ids:
            continue
        candidates = {r['record_id']: r for u in row['source_urls_json'] for r in parsed.get(u, [])
                      if r.get('source_question_id') == row['source_question_id']
                      and r['exam'] == row['exam'] and r['exam_group'] == row['exam_group'] and r['language'] == 'en'}
        if any(u in missing for u in row['source_urls_json']) or len(candidates) != 1:
            uncertain.append(record_id)
            continue
        replacement = next(iter(candidates.values()))
        existing = store.db.execute('SELECT payload FROM questions WHERE id=?', (replacement['record_id'],)).fetchone()
        changes.append({'false_record_id': record_id, 'before_payload': old[record_id],
                        'replacement': replacement, 'before_english_payload': existing[0] if existing else None})
    journal = state / 'language-fallback-repairs' / (s.now().replace(':', '-').replace('+', '_') + '-' + uuid4().hex + '.json')
    snapshot = {'at': s.now(), 'applied': False, 'changes': changes, 'uncertain_records': uncertain,
                'parser_sha256': s.sha(Path(s.__file__).read_text()),
                'reason': 'Page requests do not translate adjacent English-only cards without language selectors.'}
    s.atomic_json(journal, snapshot)
    if apply:
        if uncertain:
            store.db.close()
            raise RuntimeError('Missing or ambiguous cache evidence; no identities changed. See ' + str(journal))
        store.db.execute('BEGIN IMMEDIATE')
        for change in changes:
            current = store.db.execute('SELECT payload FROM questions WHERE id=?', (change['false_record_id'],)).fetchone()
            if not current or current[0] != change['before_payload']:
                store.db.rollback()
                raise RuntimeError('Checkpoint changed; no identities committed')
            store.add(change['replacement'])
            store.db.execute('DELETE FROM extracted_ids WHERE record_id=?', (change['false_record_id'],))
            store.db.execute('DELETE FROM questions WHERE id=?', (change['false_record_id'],))
        store.db.commit()
        snapshot['applied'] = True
        s.atomic_json(journal, snapshot)
        s.export(store, output)
    result = {'false_translated_records': len(changes), 'uncertain_records': uncertain,
              'applied': apply, 'journal': str(journal)}
    store.db.close()
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--state', type=Path, default=s.ROOT / 'work/examside/all')
    p.add_argument('--output', type=Path, default=s.ROOT / 'data/examside_questions.csv')
    p.add_argument('--apply', action='store_true')
    args = p.parse_args()
    print(json.dumps(repair(args.state, args.output, args.apply), indent=2))


if __name__ == '__main__':
    main()
