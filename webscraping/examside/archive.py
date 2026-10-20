#!/usr/bin/env python3
"""Supervise the existing scraper with sitemap evidence and bounded I/O workers.

Only public HTML/XML, lxml and Python standard-library tools. All parsing,
checkpoint records, CSV export, robots checks and retries reuse scraper.py.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
import json
import gzip
import logging
from pathlib import Path
import re
import sys
from urllib import error, parse

from lxml import etree
import scraper as s


def bootstrap(fetcher, store, state, exams):
    saved = store.db.execute("SELECT value FROM metadata WHERE key='sitemap_manifest'").fetchone()
    if saved and json.loads(saved[0]).get('complete'):
        return json.loads(saved[0])
    root = s.BASE + '/sitemap/sitemap.xml'
    manifest = {'root': root, 'sitemaps': {}, 'errors': [], 'complete': False}
    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    xml = etree.fromstring(fetcher.get(root), parser=parser)
    maps = xml.xpath('//*[local-name()="loc"]/text()')
    assert 0 < len(maps) <= 500
    for url in maps:
        assert url.startswith(s.BASE + '/sitemap/')
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = {pool.submit(fetcher.get, url): url for url in maps}
        for future in futures:
            url = futures[future]
            body = future.result()  # An access denial is never treated as an empty sitemap.
            xml = etree.fromstring(body, parser=parser)
            urls = xml.xpath('//*[local-name()="loc"]/text()')
            kept = []
            for target in urls:
                target = s.canonical(target)
                if target is None:
                    manifest['errors'].append({'sitemap': url, 'error': 'Off-scope sitemap entry'})
                    continue
                if s.allowed(target, s.route_context(target), [], exams) or s.QUESTION_ROUTE.match(parse.urlsplit(target).path):
                    # A canonical question route lacks its exam slug; the actual
                    # all-exam pass reads its breadcrumb before recording metadata.
                    store.enqueue(target, s.route_context(target))
                    kept.append(target)
            manifest['sitemaps'][url] = {'listed_urls': len(urls), 'queued_urls': len(kept), 'sha256': s.sha(body.decode('utf-8'))}
            store.db.commit()
            logging.info('SITEMAP %d/%d entries=%d %s', len(manifest['sitemaps']), len(maps), len(urls), url)
    manifest['complete'] = not manifest['errors'] and len(manifest['sitemaps']) == len(maps)
    manifest['listed_urls'] = sum(v['listed_urls'] for v in manifest['sitemaps'].values())
    store.db.execute("INSERT OR REPLACE INTO metadata VALUES('sitemap_manifest',?)", (s.dumps(manifest),))
    store.db.commit()
    s.atomic_json(state / 'sitemap-manifest.json', manifest)
    return manifest


def finish_page(store, fetcher, page, body, seeds, exams):
    url = page['url']
    rows, links, diag = s.parse_page(body, url, json.loads(page['context']))
    for target, context in links.items():
        if s.allowed(target, context, seeds, exams):
            store.enqueue(target, context)
    if (diag['detail'] and not rows) or diag['cards'] != len(rows):
        raise ValueError('Unrecognized layout: ' + s.dumps(diag))
    for row in rows:
        store.add(row)
    if any({'missing_question', 'missing_options'} & set(row['quality_flags_json']) for row in rows):
        raise ValueError('Structurally incomplete cards retained for review')
    store.db.execute("UPDATE pages SET status='done',error=NULL,diagnostics=?,updated=? WHERE url=?", (s.dumps(diag), s.now(), url))
    return len(rows)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--state', type=Path, default=s.ROOT / 'work/examside/all')
    p.add_argument('--output', type=Path, default=s.ROOT / 'data/examside_questions.csv')
    p.add_argument('--seed', action='append', default=[])
    p.add_argument('--delay', type=float, default=1.5, help='Global seconds between requests across all workers; robots delays take precedence')
    p.add_argument('--workers', type=int, default=2, choices=[1, 2, 3, 4])
    p.add_argument('--checkpoint-every', type=int, default=1000, help='CSV export interval; SQLite commits every completed page')
    p.add_argument('--max-pages', type=int)
    p.add_argument('--attempts', type=int, default=4)
    p.add_argument('--timeout', type=float, default=40)
    p.add_argument('--retry-failed', action='store_true')
    p.add_argument('--export-only', action='store_true')
    p.add_argument('--replay-cache', action='store_true', help='Reparse already fetched source responses offline after a parser correction; never fetch missing caches')
    args = p.parse_args(argv)
    if args.delay < .25 or args.attempts < 1 or args.checkpoint_every < 1:
        p.error('Use delay >= .25 and positive attempt/checkpoint counts')
    args.state.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    store = s.Store(args.state / 'crawl.sqlite3')
    if args.replay_cache:
        urls = {r[0] for r in store.db.execute("SELECT url FROM pages WHERE status='done'")}
        for payload, in store.db.execute('SELECT payload FROM questions'):
            urls.update(json.loads(payload)['source_urls_json'])
        replayed, missing = 0, []
        for url in sorted(urls):
            cache = args.state / 'cache' / (s.sha(url) + '.html.gz')
            if not cache.exists():
                missing.append(url); continue
            rows, _, _ = s.parse_page(gzip.decompress(cache.read_bytes()), url)
            for row in rows:
                store.add(row)
            replayed += 1
            if replayed % 100 == 0:
                store.db.commit()
        proof = {'replayed_pages': replayed, 'missing_caches': missing,
                 'parser_sha256': s.sha(Path(s.__file__).read_text()), 'at': s.now()}
        store.db.execute("INSERT OR REPLACE INTO metadata VALUES('last_replay',?)", (s.dumps(proof),))
        store.db.commit()
        s.export(store, args.output)
        print(json.dumps(proof, indent=2)); store.db.close()
        return 2 if missing else 0
    if args.export_only:
        print(json.dumps(s.export(store, args.output), indent=2)); store.db.close(); return 0
    seeds = [s.canonical(url) for url in args.seed]
    assert all(seeds)
    scope = {'seeds': seeds, 'exams': []}
    previous = store.db.execute("SELECT value FROM metadata WHERE key='scope'").fetchone()
    if previous and json.loads(previous[0]) != scope:
        p.error('Checkpoint scope differs; use another state directory')
    store.db.execute("INSERT OR REPLACE INTO metadata VALUES('scope',?)", (s.dumps(scope),))
    store.db.execute("UPDATE pages SET status='pending' WHERE status='running'")
    if args.retry_failed:
        store.db.execute("UPDATE pages SET status='pending',error=NULL WHERE status='failed'")
    for url in seeds or [s.BASE + '/']:
        store.enqueue(url, s.route_context(url))
    store.db.commit()
    fetcher = s.Fetcher(args.state / 'cache', args.delay, args.attempts, args.timeout)
    run_info = {'started_at': s.now(), 'scope': scope, 'blocked': False, 'interrupted': False,
                'runner': 'archive.py', 'workers': args.workers, 'global_request_delay': args.delay,
                'parser_sha256': s.sha(Path(s.__file__).read_text()),
                'runner_sha256': s.sha(Path(__file__).read_text())}
    processed = 0
    pool = ThreadPoolExecutor(max_workers=args.workers)
    pending = {}
    try:
        (args.state / 'robots.txt').write_text(fetcher.load_robots(), encoding='utf-8')
        if not seeds:
            bootstrap(fetcher, store, args.state, [])
        store.db.execute("INSERT OR REPLACE INTO metadata VALUES('last_run',?)", (s.dumps(run_info),))
        store.db.commit()
        while True:
            while len(pending) < args.workers and (args.max_pages is None or processed + len(pending) < args.max_pages):
                page = store.db.execute("SELECT * FROM pages WHERE status='pending' ORDER BY priority,rowid LIMIT 1").fetchone()
                if page is None:
                    break
                store.db.execute("UPDATE pages SET status='running' WHERE url=?", (page['url'],))
                store.db.commit()
                pending[pool.submit(fetcher.get, page['url'])] = page
            if not pending:
                break
            finished, _ = wait(pending, timeout=1, return_when=FIRST_COMPLETED)
            for future in finished:
                page = pending.pop(future)
                try:
                    count = finish_page(store, fetcher, page, future.result(), seeds, [])
                    logging.info('PAGE %d rows=%d %s', processed + 1, count, page['url'])
                except s.Blocked:
                    raise
                except (error.URLError, ValueError, etree.LxmlError, OSError) as exc:
                    store.db.execute("UPDATE pages SET status='failed',error=?,updated=? WHERE url=?", (str(exc), s.now(), page['url']))
                    logging.error('FAILED %s %s', page['url'], exc)
                store.db.commit()
                processed += 1
                if processed % args.checkpoint_every == 0:
                    run_info.update(processed_pages=processed, updated_at=s.now())
                    store.db.execute("INSERT OR REPLACE INTO metadata VALUES('last_run',?)", (s.dumps(run_info),))
                    store.db.commit()
                    report = s.export(store, args.output)
                    logging.info('CHECKPOINT rows=%d pages=%s', report['rows'], report['pages'])
    except KeyboardInterrupt:
        run_info['interrupted'] = True
    except (s.Blocked, error.URLError, OSError) as exc:
        run_info.update(blocked=True, error=str(exc))
        logging.error('STOPPED %s', exc)
    finally:
        for future in pending:
            future.cancel()
        pool.shutdown(wait=True, cancel_futures=True)
        store.db.execute("UPDATE pages SET status='pending' WHERE status='running'")
        store.db.commit()
        final_status = store.status()
        # Metadata agreement among retrieved native-ID siblings is independent
        # of inaccessible URLs. Failed pages still keep the export partial.
        if not run_info['blocked'] and not run_info['interrupted'] and not any(final_status.get(k, 0) for k in ('pending', 'running')):
            from finalize_metadata import finalize
            run_info['metadata_finalization'] = finalize(store, args.state, apply=True)
        run_info.update(finished_at=s.now(), processed_pages=processed)
        store.db.execute("INSERT OR REPLACE INTO metadata VALUES('last_run',?)", (s.dumps(run_info),))
        store.db.commit()
        report = s.export(store, args.output)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        store.db.close()
    return 130 if run_info['interrupted'] else 0 if report['status'] == 'complete_discovery' else 2


if __name__ == '__main__':
    sys.exit(main())
