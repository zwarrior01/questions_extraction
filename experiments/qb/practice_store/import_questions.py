"""Prepare/insert the existing original chapter trial; no generation, embeddings or publishing.

python experiments/qb/practice_store/import_questions.py --output /tmp/practice-ready
python experiments/qb/practice_store/import_questions.py --output /tmp/practice-ready --apply
"""
import argparse
import hashlib
import importlib.util
import json
import subprocess
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from backend.services import interactive_practice_store as store


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()


def independent_checks():
    base = ROOT / 'experiments/qb/case_authoring'
    sys.path.insert(0, str(base))
    result = {}
    for name, module_path, bank_path in [
        ('bank.json', base / 'check.py', base / 'bank.reviewed.json'),
        ('core-bank.json', base / 'core/check.py', base / 'core/bank.json'),
    ]:
        spec = importlib.util.spec_from_file_location('practice_reference_' + name.replace('.', '_'), module_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        bank = json.loads(bank_path.read_text())
        frontend = json.loads((ROOT / 'frontend/notes/data/qb/case-pilot' / name).read_text())
        if bank != frontend:
            raise ValueError('Frontend and checked authoring bank differ: ' + name)
        report = module.check(bank)
        if report['errors']:
            raise ValueError('Independent check failed: ' + '; '.join(report['errors'][:5]))
        result[name] = {'source_bank_hash': digest(bank), 'independent_check': report}
    guided_path = HERE / 'redesign/check.py'
    spec = importlib.util.spec_from_file_location('guided_practice_reference', guided_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for filename in ['phase1-bank.v2.json', 'phase1-bank.v3.json']:
        bank = json.loads((ROOT / 'frontend/notes/data/qb/case-pilot/redesign' / filename).read_text())
        report = module.check(bank)
        if report['errors']:
            raise ValueError('Guided independent check failed: ' + '; '.join(report['errors'][:5]))
        result['redesign/' + filename] = {'source_bank_hash': digest(bank), 'independent_check': report}
    return result


def prepare(compiled, mapping, topics, subtopics, chunks, reports):
    chapter_id = mapping['chapter_id']
    parents = {r['id']: r for r in topics if r['chapter_id'] == chapter_id}
    live = {r['id']: r for r in subtopics}
    pending = []
    for proposed in mapping['new_subtopics']:
        # Reuse an already-created matching label; never create a parallel duplicate.
        matches = [s for s in live.values() if s['topic_id'] == proposed['topic_id'] and s['name'].strip().casefold() == proposed['name'].casefold()]
        if len(matches) > 1:
            raise ValueError('Ambiguous subtopic label: ' + proposed['name'])
        if not matches:
            if proposed['id'] in live:
                raise ValueError('Subtopic identifier collision')
            live[proposed['id']] = proposed
            pending.append(proposed)
    registry = {}
    for target in mapping['subtopics']:
        matches = [s for s in live.values() if s['topic_id'] == target['topic_id'] and s['name'].strip().casefold() == target['name'].casefold()]
        if len(matches) != 1 or target['topic_id'] not in parents:
            raise ValueError('Missing/ambiguous chapter mapping: ' + target['name'])
        registry[target['key']] = matches[0]
    rows = []
    for supplied in compiled:
        instance, snapshot = supplied['instance'], supplied['snapshot']
        family, case, variant = snapshot['family'], snapshot['case'], snapshot['variant']
        binding = mapping['families'].get(family['id'])
        if not binding:
            raise ValueError('Unmapped question family: ' + family['id'])
        skill = binding['items'].get(case['id'], binding['variants'].get(variant, binding['default']))
        target = registry[skill]
        extension = family['id'] in mapping['extensions']
        # Source links are citations, not a claim that every source equation has been verified.
        relevant = [] if extension else [c for c in chunks if c['chapter_id'] == chapter_id and
            (c.get('subtopic_id') == target['id'] or c.get('topic_id') == target['topic_id'])]
        source_ids = sorted(c['id'] for c in relevant)
        fingerprints = {c['id']: hashlib.sha256(c['chunk_text'].encode()).hexdigest() for c in relevant}
        question_id = str(uuid.uuid5(uuid.NAMESPACE_URL, 'qx-interactive:' + chapter_id + ':' + instance['id']))
        row = {
            'id': question_id, 'chapter_id': chapter_id, 'subtopic_id': target['id'],
            'blueprint_id': family['id'], 'blueprint_version': family['version'],
            'case_id': case['id'], 'variant_id': variant, 'seed': snapshot['seed'],
            'title': family['title'], 'question_text': instance['problem'],
            'kind': instance['kind'], 'reasoning_stage': family['stage'],
            'alignment': 'syllabus_extension' if extension else 'chapter_core',
            'schema_version': family.get('schema_version', 1), 'status': 'in_review',
            'payload': {'instance': instance, 'snapshot': snapshot}, 'source_chunk_ids': source_ids,
            'provenance': {**family.get('provenance', {}), 'packaged_from': supplied['source_file'],
                'source_use': 'Metadata links and hashes only; no textbook text added to the question',
                'primary_skill': target['name'], 'mapping_review': 'author-mapped; owner review pending'},
            'checks': {**reports[supplied['source_file']], 'source_chunk_hashes': fingerprints,
                'runtime_model_calls': 0, 'human_approval': 'pending'},
        }
        row['content_hash'] = digest({k: v for k, v in row.items() if k != 'status'})
        rows.append(row)
    if len({r['id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate practice identifiers')
    return rows, pending


def insert_missing(rows, *, read=store.rows, write=store.request):
    if not rows:
        return {'inserted': 0, 'already_present': 0}
    chapters = {r['chapter_id'] for r in rows}
    if len(chapters) != 1:
        raise ValueError('Import one chapter at a time')
    filters = {'chapter_id': 'eq.' + next(iter(chapters))}
    existing = {r['id']: r for r in read(store.TABLE, 'id,content_hash', filters=filters, service=True)}
    for row in rows:
        if row['id'] in existing and row['content_hash'] != existing[row['id']]['content_hash']:
            raise ValueError('Existing immutable content differs. Create a new blueprint version: ' + row['blueprint_id'])
    missing = [r for r in rows if r['id'] not in existing]
    for start in range(0, len(missing), 25):
        write(store.TABLE, params={'on_conflict': 'id'}, body=missing[start:start + 25], service=True,
              prefer='resolution=ignore-duplicates,return=minimal')
    stored = {r['id']: r['content_hash'] for r in read(store.TABLE, 'id,content_hash', filters=filters, service=True)}
    if any(stored.get(r['id']) != r['content_hash'] for r in rows):
        raise ValueError('Read-back verification failed; rerun the idempotent importer')
    return {'inserted': len(missing), 'already_present': len(rows) - len(missing), 'read_back_verified': len(rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--apply', action='store_true', help='Insert only missing educational rows; never approve/delete/update')
    args = parser.parse_args()
    mapping = json.loads((HERE / 'chapter3-links.json').read_text())
    reports = independent_checks()
    compiled = json.loads(subprocess.check_output(['node', str(HERE / 'compile.js')], text=True))
    topics = store.rows('topics', 'id,chapter_id,name', filters={'chapter_id': 'eq.' + mapping['chapter_id']})
    ids = ','.join(t['id'] for t in topics)
    subs = store.rows('subtopics', 'id,topic_id,name,section_number,source', filters={'topic_id': 'in.(' + ids + ')'})
    chunks = store.rows('textbook_chunks', 'id,chapter_id,topic_id,subtopic_id,chunk_text', filters={'chapter_id': 'eq.' + mapping['chapter_id']})
    questions, pending = prepare(compiled, mapping, topics, subs, chunks, reports)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'questions.json').write_text(json.dumps(questions, ensure_ascii=False, indent=2) + '\n')
    (args.output / 'new-subtopics.json').write_text(json.dumps(pending, indent=2) + '\n')
    summary = {
        'chapter': mapping['chapter_name'], 'questions': len(questions),
        'numerical': sum(r['kind'] == 'numerical' for r in questions),
        'decision': sum(r['kind'] == 'decision' for r in questions),
        'families': len({r['blueprint_id'] for r in questions}),
        'primary_subtopics': len({r['subtopic_id'] for r in questions}),
        'new_subtopics': len(pending), 'status': 'in_review', 'paid_model_calls': 0,
        'billing_tokens': 'unavailable for Codex; no new Muse calls', 'database_applied': False,
    }
    if args.apply:
        # Check that migration exists BEFORE adding the two missing taxonomy labels.
        store.rows(store.TABLE, 'id', filters={'chapter_id': 'eq.' + mapping['chapter_id']}, service=True)
        if pending:
            store.request('subtopics', params={'on_conflict': 'id'}, body=pending, service=True,
                          prefer='resolution=ignore-duplicates,return=minimal')
        summary.update(insert_missing(questions))
        summary['database_applied'] = True
    (args.output / 'import-report.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary))


if __name__ == '__main__':
    try:
        main()
    except (store.PracticeStoreUnavailable, ValueError) as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(1)
