#!/usr/bin/env python3
"""Audit source-advertised native question/language pairs from cached responses.

Read-only and offline. SVG is removed only from a temporary metadata parsing view;
original responses and archived question/formula content remain untouched.
"""
import argparse
from collections import Counter
import gzip
import json
from pathlib import Path
import re
import sqlite3

from lxml import html
import scraper as s
from source_evidence import snapshots

SVG = re.compile(rb'<svg\b[^>]*>.*?</svg\s*>', re.I | re.S)


def declarations(body, url, context=None):
    doc = html.fromstring(SVG.sub(b'', body))
    exam = s.live_context(doc, url, context or {}).get('exam', '')
    entries = []
    for card in doc.xpath('//*[@data-question and @data-qid]'):
        languages = {}
        for anchor in s.class_nodes(card, 'lang-item'):
            value = dict(s.parse.parse_qsl(s.parse.urlsplit(anchor.get('href', '')).query)).get('lang')
            target = s.canonical(anchor.get('href', ''), url)
            if value and target:
                languages[value] = target
        entries.append((exam, card.get('data-qid'), languages or {'en': url}))
    return entries


def audit(state):
    db = sqlite3.connect('file:' + str((state / 'crawl.sqlite3').resolve()) + '?mode=ro', uri=True)
    db.execute('BEGIN')
    known = {(e, q, l) for q, l, e in db.execute('SELECT source_id,language,exam FROM extracted_ids')}
    proofs, focused = {}, {}
    missing_caches = []
    checked = cards = 0
    for url, context in db.execute("SELECT url,context FROM pages WHERE status='done' AND priority!=1"):
        cache = state / 'cache' / (s.sha(url) + '.html.gz')
        if not cache.exists():
            missing_caches.append(url)
            continue
        entries = declarations(gzip.decompress(cache.read_bytes()), url, json.loads(context))
        checked += 1; cards += len(entries)
        if entries:
            exam, source_id, _ = entries[0]
            parts = s.parse.urlsplit(url)
            query = [(k, v) for k, v in s.parse.parse_qsl(parts.query) if k != 'lang']
            base = s.parse.urlunsplit(parts._replace(query=s.parse.urlencode(query)))
            focused.setdefault((exam, source_id), base)
        for exam, source_id, languages in entries:
            for language in languages:
                proofs.setdefault((exam, source_id, language), {'source_url': url, 'literal_language_link': languages[language]})
    supplemental = 0
    for url, body, context in snapshots(state):
        entries = declarations(body, url, context)
        supplemental += 1
        for exam, source_id, languages in entries:
            for language in languages:
                proofs.setdefault((exam, source_id, language), {'source_url': url, 'literal_language_link': languages[language]})
    # Paper links carry the actual native ID; canonical references carry IDs
    # established by the archive. Prefer literal source links to constructing paths.
    for url, exam, source_id, context in db.execute('SELECT url,exam,question_id,context FROM question_refs'):
        native = json.loads(context).get('_source_question_id') or source_id
        if native:
            focused.setdefault((exam, native), url)
    missing = []
    for key in sorted(proofs.keys() - known):
        exam, source_id, language = key
        base = focused.get((exam, source_id))
        target = None
        if base:
            parts = s.parse.urlsplit(base)
            query = dict(s.parse.parse_qsl(parts.query)); query['lang'] = language
            target = s.canonical(s.parse.urlunsplit(parts._replace(query=s.parse.urlencode(sorted(query.items())))))
        if target is None:
            target = proofs[key]['literal_language_link']
        status = db.execute('SELECT status FROM pages WHERE url=?', (target,)).fetchone() if target else None
        missing.append({'exam': exam, 'source_question_id': source_id, 'language': language,
                        'advertised_on': proofs[key]['source_url'], 'focused_candidate_url': target,
                        'literal_language_link': proofs[key]['literal_language_link'],
                        'candidate_basis': 'focused native link' if base else 'literal source language link',
                        'candidate_page_status': status[0] if status else None})
    result = {'at': s.now(), 'question_responses_checked': checked, 'card_observations': cards,
              'distinct_advertised_question_language_pairs': len(proofs),
              'advertised_language_counts': dict(Counter(k[2] for k in proofs)),
              'missing_advertised_versions': missing, 'missing_response_caches': missing_caches,
              'passed': bool(checked) and not (missing or missing_caches),
              'supplemental_source_snapshots_checked': supplemental,
              'note': 'Source availability assertions, not independent translation or answer-key verification.'}
    db.close()
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--state', type=Path, default=s.ROOT / 'work/examside/all')
    p.add_argument('--report', type=Path, default=s.ROOT / 'data/examside_questions.languages.json')
    args = p.parse_args(); result = audit(args.state); s.atomic_json(args.report, result)
    print(json.dumps({k: len(v) if isinstance(v, list) else v for k, v in result.items()}, indent=2))
    return 0 if result['passed'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
