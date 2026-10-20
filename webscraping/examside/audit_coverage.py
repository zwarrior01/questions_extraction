#!/usr/bin/env python3
"""Independently compare the final checkpoint to published sitemaps and indexes.

Read-only, offline, no credentials or network calls. Queue exhaustion alone is
insufficient: official URLs, all indexed English question IDs/stems, exam coverage
and the exported row count are checked separately.
"""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import re
import sqlite3
import sys
from urllib.parse import urlsplit, parse_qsl

from lxml import etree, html
import scraper as s
from source_evidence import snapshots


def covered_identity(db, url, exam, fingerprint, paper):
    """Resolve a retained record only with unique exact stem/paper/exam evidence."""
    page = db.execute('SELECT status,diagnostics FROM pages WHERE url=?', (url,)).fetchone()
    if not page or page[0] != 'covered':
        return ''
    record = json.loads(page[1] or '{}').get('covered_by_record')
    matches = db.execute("SELECT e.source_id,e.record_id FROM extracted_ids e JOIN questions q ON q.id=e.record_id WHERE e.exam=? AND e.language='en' AND e.paper=? AND e.preview_hash=?", (exam, s.clean(paper).lower(), fingerprint)).fetchall()
    return matches[0][0] if len(matches) == 1 and matches[0][1] == record else ''


def audit_indexes(db, state, pages):
    """Check raw listing counts independently of the crawler's link extraction."""
    checked = sections = previews = 0
    count_mismatches, missing_refs, missing_caches = [], [], []
    pagination = set()
    refs = defaultdict(set)
    for target, listing in db.execute('SELECT url,listing_url FROM question_refs'):
        refs[listing].add(target)
    for url, in db.execute("SELECT url FROM pages WHERE priority=1 AND status='done'"):
        cache = state / 'cache' / (s.sha(url) + '.html.gz')
        if not cache.exists():
            missing_caches.append(url)
            continue
        doc = html.fromstring(gzip.decompress(cache.read_bytes()))
        checked += 1
        groups = doc.xpath('//main//section[contains(concat(" ",normalize-space(@class)," ")," cp-group ") or contains(concat(" ",normalize-space(@class)," ")," yp-group ")]')
        for group in groups:
            title = ' '.join(group.xpath('./h2//text()'))
            match = re.search(r'(\d+)\s+questions?\s*$', title, re.I)
            anchors = group.xpath('.//a[.//*[contains(concat(" ",normalize-space(@class)," ")," preview-body ")]]')
            sections += 1
            previews += len(anchors)
            if not match or int(match[1]) != len(anchors):
                count_mismatches.append({'url': url, 'heading': s.clean(title), 'preview_cards': len(anchors)})
            for anchor in anchors:
                target = s.canonical(anchor.get('href', ''), url)
                if not target or target not in refs[url]:
                    missing_refs.append({'listing_url': url, 'target': target})
        for anchor in doc.xpath('//main//a[@href]'):
            target = s.canonical(anchor.get('href'), url)
            if target and {'page', 'offset', 'cursor'} & dict(parse_qsl(urlsplit(target).query)).keys():
                pagination.add(target)
    return {'raw_index_pages_checked': checked, 'raw_index_sections_checked': sections,
            'raw_index_preview_cards': previews, 'raw_index_count_mismatches': count_mismatches,
            'raw_index_missing_references': missing_refs, 'raw_index_missing_caches': missing_caches,
            'index_pagination_urls': sorted(pagination),
            'uncovered_index_pagination_urls': sorted(u for u in pagination if pages.get(u) not in ('done', 'covered'))}


def audit_translated_pages(db, state, known):
    """Check every translated response against its actual per-card selectors."""
    expected, missing, missing_caches = set(), [], []
    cards, checked = Counter(), 0
    for url, context in db.execute("SELECT url,context FROM pages WHERE status='done'"):
        if dict(parse_qsl(urlsplit(url).query)).get('lang', 'en') == 'en':
            continue
        cache = state / 'cache' / (s.sha(url) + '.html.gz')
        if not cache.exists():
            missing_caches.append(url)
            continue
        doc = html.fromstring(gzip.decompress(cache.read_bytes()))
        checked += 1
        exam = s.live_context(doc, url, json.loads(context)).get('exam', '')
        for card in doc.xpath('//*[@data-question and @data-qid]'):
            active = card.xpath('.//a[contains(concat(" ",normalize-space(@class)," ")," lang-item-active ")]/@href')
            language = dict(parse_qsl(urlsplit(active[0]).query)).get('lang', 'en') if active else 'en'
            key = (exam, card.get('data-qid'), language)
            expected.add(key); cards[language] += 1
            if key not in known:
                missing.append({'source_url': url, 'exam': exam, 'source_question_id': key[1], 'language': language})
    supplemental = 0
    for url, body, context in snapshots(state):
        doc = html.fromstring(body)
        exam = s.live_context(doc, url, context).get('exam', '')
        supplemental += 1
        for card in doc.xpath('//*[@data-question and @data-qid]'):
            active = card.xpath('.//a[contains(concat(" ",normalize-space(@class)," ")," lang-item-active ")]/@href')
            language = dict(parse_qsl(urlsplit(active[0]).query)).get('lang', 'en') if active else 'en'
            key = (exam, card.get('data-qid'), language)
            expected.add(key)
            if key not in known:
                missing.append({'source_url': url, 'exam': exam, 'source_question_id': key[1], 'language': language})
    unsupported = sorted(key for key in known - expected if key[2] != 'en')
    return {'translated_responses_checked': checked, 'translated_response_cards_by_language': dict(cards),
            'distinct_translated_source_identities': sum(k[2] != 'en' for k in expected),
            'translated_cards_missing_records': missing, 'translated_response_missing_caches': missing_caches,
            'unsupported_translated_identities': unsupported,
            'supplemental_source_snapshots_checked': supplemental}


def audit(state, output):
    db = sqlite3.connect('file:' + str((state / 'crawl.sqlite3').resolve()) + '?mode=ro', uri=True)
    db.execute('BEGIN')
    scope = json.loads(db.execute("SELECT value FROM metadata WHERE key='scope'").fetchone()[0])
    if scope.get('seeds') or scope.get('exams'):
        raise ValueError('This is the all-site audit; use compare_paper.py for scoped samples')
    pages = {url: status for url, status in db.execute('SELECT url,status FROM pages')}
    statuses = dict(Counter(pages.values()))
    indexes = audit_indexes(db, state, pages)
    official = set()
    declared_exams = set()
    manifest = json.loads(db.execute("SELECT value FROM metadata WHERE key='sitemap_manifest'").fetchone()[0])
    for url in manifest['sitemaps']:
        cache = state / 'cache' / (s.sha(url) + '.html.gz')
        root = etree.fromstring(gzip.decompress(cache.read_bytes()), parser=etree.XMLParser(resolve_entities=False, no_network=True))
        for value in root.xpath('//*[local-name()="loc"]/text()'):
            canonical = s.canonical(value)
            if canonical:
                official.add(canonical)
                if url.endswith('/exams.xml'):
                    exam = s.route_context(canonical).get('exam')
                    if exam:
                        declared_exams.add(exam)
    uncovered_official = sorted(u for u in official if pages.get(u) not in ('done', 'covered'))
    translated = {url: status for url, status in pages.items() if dict(parse_qsl(urlsplit(url).query)).get('lang', 'en') != 'en'}
    translated_unfetched = sorted(url for url, status in translated.items() if status != 'done')
    actual = {}
    all_identities = set()
    languages, exams = Counter(), Counter()
    for source, language, exam, fingerprint in db.execute('SELECT source_id,language,exam,preview_hash FROM extracted_ids'):
        all_identities.add((exam, source, language))
        languages[language] += 1; exams[exam] += 1
        if language == 'en':
            actual[(exam, source)] = fingerprint
    missing, mismatches = [], []
    comprehension_matches = 0
    expected_ids = defaultdict(set)
    papers = defaultdict(set)
    native_appearances = defaultdict(set)
    for url, listing, exam, fingerprint, question_id, context in db.execute('SELECT url,listing_url,exam,preview_hash,question_id,context FROM question_refs'):
        language = dict(parse_qsl(urlsplit(listing).query)).get('lang', 'en')
        if language != 'en':
            continue
        ctx = json.loads(context)
        native = ctx.get('_source_question_id')
        if native:
            question_id = native  # Do not trust an inferred ID over the actual paper URL.
            paper_path = urlsplit(url).path.rsplit('/', 1)[0]
            papers[(exam, paper_path)].add(question_id)
            native_appearances[(exam, question_id)].add(paper_path)
        elif not question_id and pages.get(url) == 'done':
            # Ambiguous identical stems were fetched explicitly; read the actual
            # focused card ID rather than inventing an identity from text.
            cache = state / 'cache' / (s.sha(url) + '.html.gz')
            if cache.exists():
                doc = html.fromstring(gzip.decompress(cache.read_bytes()))
                ids = doc.xpath('//*[@data-question and @data-qid]/@data-qid')
                question_id = ids[0] if ids else ''
        if not question_id:
            question_id = covered_identity(db, url, exam, fingerprint, ctx.get('paper', ''))
        if question_id:
            expected_ids[exam].add(question_id)
        if not question_id or (exam, question_id) not in actual:
            missing.append({'url': url, 'listing_url': listing, 'source_id': question_id, 'exam': exam})
        elif actual[(exam, question_id)] != fingerprint:
            # Index previews omit the shared passage, whereas q-body correctly
            # includes it. Verify the subquestion separately without discarding
            # any passage or figure from the exported archive.
            payload = db.execute("SELECT q.payload FROM questions q JOIN extracted_ids e ON q.id=e.record_id WHERE e.source_id=? AND e.exam=? AND e.language='en'", (question_id, exam)).fetchone()
            body = html.fromstring(json.loads(payload[0])['question_html'])
            asides = s.class_nodes(body, 'q-aside')
            for aside in asides:
                aside.drop_tree()
            if asides and s.rendered_fingerprint(body) == fingerprint:
                comprehension_matches += 1
            else:
                mismatches.append({'url': url, 'listing_url': listing, 'source_id': question_id, 'exam': exam})
    shared_ids = [{'exam': k[0], 'source_id': k[1], 'papers': sorted(v)}
                  for k, v in native_appearances.items() if len(v) > 1]
    question_rows = db.execute('SELECT count(*) FROM questions').fetchone()[0]
    duplicate_identities = [list(row) for row in db.execute('SELECT exam,source_id,language,count(*) FROM extracted_ids GROUP BY exam,source_id,language HAVING count(*)>1')]
    exported = json.loads(output.with_suffix('.report.json').read_text())
    distinct_questions = {(exam, source) for exam, source, language in all_identities}
    evidence = {'at': s.now(), 'question_rows': question_rows, 'source_id_language_rows': sum(languages.values()),
                'distinct_source_questions': len(distinct_questions),
                'distinct_source_questions_by_exam': dict(Counter(exam for exam, source in distinct_questions)),
                'unique_native_identities': len(all_identities), 'duplicate_native_identities': duplicate_identities,
                'language_counts': dict(languages), 'declared_exams': sorted(declared_exams),
                'exam_rows': dict(exams), 'exams_missing_rows': sorted(declared_exams - set(exams)),
                'published_sitemap_entries': manifest['listed_urls'], 'unique_sitemap_urls': len(official),
                'uncovered_sitemap_urls': uncovered_official, 'pages': statuses,
                'translated_page_urls': len(translated), 'translated_urls_not_fetched': translated_unfetched,
                'indexed_papers': len(papers), 'indexed_english_ids_by_exam': {k: len(v) for k, v in expected_ids.items()},
                'missing_index_references': missing, 'index_stem_mismatches': mismatches,
                'verified_subquestions_with_shared_passages': comprehension_matches,
                'source_ids_reused_across_distinct_papers': shared_ids,
                'exported_csv_rows': exported['rows'], 'export_matches_checkpoint_count': exported['rows'] == question_rows,
                'answer_status_counts': exported.get('answer_status_counts', {}),
                'quality_flags': exported.get('quality_flags', {}),
                'note': 'Source-reference coverage audit only; explicit answers remain source assertions, not independently verified solutions.'}
    evidence.update(indexes)
    translations = audit_translated_pages(db, state, all_identities)
    evidence.update(translations)
    evidence['coverage_verified'] = bool(question_rows and manifest['complete']) and not (
        uncovered_official or translated_unfetched or missing or mismatches or shared_ids or evidence['exams_missing_rows']
        or duplicate_identities or len(all_identities) != question_rows or sum(languages.values()) != question_rows
        or not evidence['export_matches_checkpoint_count']
        or any(statuses.get(k, 0) for k in ('pending', 'running', 'failed'))
        or any(indexes[k] for k in ('raw_index_count_mismatches', 'raw_index_missing_references',
                                   'raw_index_missing_caches', 'uncovered_index_pagination_urls'))
        or any(translations[k] for k in ('translated_cards_missing_records', 'translated_response_missing_caches',
                                        'unsupported_translated_identities')))
    db.close()
    return evidence


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--state', type=Path, default=s.ROOT / 'work/examside/all')
    p.add_argument('--csv', type=Path, default=s.ROOT / 'data/examside_questions.csv')
    p.add_argument('--report', type=Path, default=s.ROOT / 'data/examside_questions.coverage.json')
    args = p.parse_args()
    report = audit(args.state, args.csv)
    s.atomic_json(args.report, report)
    summary = {k: v for k, v in report.items() if not isinstance(v, list)}
    summary.update({k + '_count': len(v) for k, v in report.items() if isinstance(v, list)})
    print(json.dumps(summary, indent=2))
    return 0 if report['coverage_verified'] else 2


if __name__ == '__main__':
    sys.exit(main())
