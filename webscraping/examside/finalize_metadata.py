#!/usr/bin/env python3
"""Fill blank subject/chapter metadata from the same native question in another language.

Offline and dry-run by default. Stop the crawler before --apply. Only unanimous,
nonempty sibling values for the same exam and native ID are used. Full affected
payloads and donor IDs are journaled before guarded transactional updates.
"""
import argparse
import json
from pathlib import Path
from uuid import uuid4

import scraper as s


def finalize(store, state, apply=False):
    updates, changes = [], []
    candidates = store.db.execute("SELECT q.id,q.payload,e.exam,e.source_id FROM questions q JOIN extracted_ids e ON q.id=e.record_id WHERE instr(q.payload,'\"missing_chapter\"')>0 OR instr(q.payload,'\"missing_subject\"')>0").fetchall()
    for record_id, payload, exam, source in candidates:
        row = json.loads(payload)
        siblings = [(rid, json.loads(body)) for rid, body in store.db.execute('SELECT q.id,q.payload FROM extracted_ids e JOIN questions q ON q.id=e.record_id WHERE e.exam=? AND e.source_id=? AND e.record_id!=?', (exam, source, record_id))]
        inherited = {}
        for field in ('subject', 'chapter'):
            if row.get(field):
                continue
            values = {r[field] for _, r in siblings if r.get(field)}
            if len(values) == 1:
                value = next(iter(values)); row[field] = value
                inherited[field] = {'value': value, 'donor_record_ids': sorted(rid for rid, r in siblings if r.get(field) == value)}
        if not inherited:
            continue
        row['quality_flags_json'] = sorted(f for f in row['quality_flags_json'] if not (f.startswith('missing_') and row.get(f[8:])))
        provenance = {'metadata_inherited_for_native_id': source, 'exam': exam, 'fields': inherited}
        row['contexts_json'] = [json.loads(v) for v in sorted({s.dumps(v) for v in row['contexts_json'] + [provenance]})]
        after = s.dumps(row)
        changes.append({'record_id': record_id, 'before_payload': payload, 'after_payload': after, 'fields': inherited})
        updates.append((after, record_id, payload))
    journal = state / 'metadata-enrichment' / (s.now().replace(':', '-').replace('+', '_') + '-' + uuid4().hex + '.json')
    snapshot = {'at': s.now(), 'applied': False, 'changes': changes}
    s.atomic_json(journal, snapshot)
    if apply:
        store.db.execute('BEGIN IMMEDIATE')
        for after, record_id, before in updates:
            cursor = store.db.execute('UPDATE questions SET payload=? WHERE id=? AND payload=?', (after, record_id, before))
            if cursor.rowcount != 1:
                store.db.rollback()
                raise RuntimeError('Checkpoint changed; no metadata updates committed')
        store.db.commit()
        snapshot['applied'] = True
        s.atomic_json(journal, snapshot)
    return {'enriched_records': len(updates), 'applied': apply, 'journal': str(journal)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--state', type=Path, default=s.ROOT / 'work/examside/all')
    p.add_argument('--output', type=Path, default=s.ROOT / 'data/examside_questions.csv')
    p.add_argument('--apply', action='store_true')
    args = p.parse_args(); store = s.Store(args.state / 'crawl.sqlite3')
    result = finalize(store, args.state, args.apply)
    if args.apply:
        s.export(store, args.output)
    store.db.close(); print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
