#!/usr/bin/env python3
"""ExamSIDE public HTML crawler. No accounts, LLMs, API keys or paid services.

Run from any directory: python webscraping/examside/scraper.py --help
The parser deliberately reports unknown layouts/answers instead of inventing data.
"""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
import csv
from datetime import datetime, timezone
import gzip
import hashlib
import json
import logging
from pathlib import Path
import re
import sqlite3
import sys
import time
import unicodedata
import threading
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from urllib import error, parse, request, robotparser

from lxml import etree, html

BASE = "https://questions.examside.com"
HOST = "questions.examside.com"
ROOT = Path(__file__).resolve().parents[2]
USER_AGENT = "ExamSIDEArchive/1.0 (public PYQ research; sequential, resumable)"
FIELDS = [
    "record_id", "exam_group", "exam", "subject", "chapter", "paper", "year",
    "language", "question_type", "question_number", "question_text", "question_html",
    "options_json", "option_a", "option_b", "option_c", "option_d",
    "answer_json", "answer_status", "answer_source", "explanation_text",
    "explanation_html", "question_latex_json", "explanation_latex_json",
    "image_urls_json", "source_urls_json", "contexts_json", "quality_flags_json",
    "content_sha256", "scraped_at",
    "source_question_id", "svg_definitions_html", "answer_html",
]
TYPE_RE = re.compile(r"(?:MCQ\s*\((?:Single|Multiple) Correct Answer\)|Numerical(?:\s+Answer(?:\s+Type)?)?|Integer(?:\s+Answer(?:\s+Type)?)?|Subjective)", re.I)
LABEL_RE = re.compile(r"^[\(\[]?([A-Ha-h1-8])[\)\].:]?$")
QUESTION_ROUTE = re.compile(r"^/past-years/[^/]+/question/[^/]+$")
LOG = logging.getLogger("examside")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def dumps(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def clean(value):
    return re.sub(r"\s+", " ", value or "").strip()


def sha(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def canonical(url, base=BASE):
    """Only crawl the supplied host. Keep language/page/filter query parameters."""
    p = parse.urlsplit(parse.urljoin(base, url))
    if p.scheme not in ("http", "https") or p.hostname != HOST or p.username or p.port not in (None, 80, 443):
        return None
    path = re.sub(r"/+", "/", p.path).rstrip("/") or "/"
    if path != "/" and not path.startswith("/past-years/"):
        return None
    query = [(k, v) for k, v in parse.parse_qsl(p.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in ("fbclid", "gclid")
             and not (k == 'lang' and v == 'en')]
    return parse.urlunsplit(("https", HOST, path, parse.urlencode(sorted(query)), ""))


def route_context(url):
    parts = parse.urlsplit(url).path.strip("/").split("/")
    ctx = {}
    if len(parts) < 3 or parts[0] != "past-years":
        return ctx
    paperwise = parts[1] == "year-wise"
    start = 2 if paperwise else 1
    if len(parts) > start + 1 and parts[start + 1] != "question":
        ctx.update(exam_group=parts[start], exam=parts[start + 1])
        if paperwise and len(parts) > start + 2:
            ctx["paper"] = parts[start + 2].replace("-", " ")
        elif not paperwise:
            if len(parts) > start + 2:
                ctx["subject"] = parts[start + 2].replace("-", " ")
            if len(parts) > start + 3:
                ctx["chapter"] = parts[start + 3].replace("-", " ")
    return ctx


def markup(node):
    return html.tostring(node, encoding="unicode", with_tail=False)


def text(node, *, script_markers=True):
    """Human text with one LaTeX representation per equation, not KaTeX duplicates."""
    clone = deepcopy(node)
    for item in clone.xpath('.//*[local-name()="mjx-container"]'):
        replacement = html.Element("span")
        replacement.text = "$" + math_text(item) + "$"
        replacement.tail = item.tail
        item.getparent().replace(item, replacement)
    for item in clone.xpath(".//script|.//style|.//noscript|.//template"):
        item.drop_tree()
    candidates = clone.xpath('.//*[contains(concat(" ",normalize-space(@class)," ")," katex ") or local-name()="math"]')
    for item in candidates:
        if item.getparent() is None or not any(a is clone for a in item.iterancestors()):
            continue
        annotations = item.xpath('.//*[local-name()="annotation" and @encoding="application/x-tex"]')
        if annotations:
            replacement = html.Element("span")
            replacement.text = "$" + clean(annotations[0].text_content()) + "$"
            replacement.tail = item.tail
            item.getparent().replace(item, replacement)
    for img in clone.xpath(".//img"):
        img.tail = " [image: " + (img.get("alt") or img.get("src") or "diagram") + "] " + (img.tail or "")
    if script_markers:
        for item in clone.xpath('.//sup|.//sub'):
            replacement = html.Element('span')
            replacement.text = ('^' if item.tag == 'sup' else '_') + '(' + item.text_content() + ')'
            replacement.tail = item.tail
            item.getparent().replace(item, replacement)
    for br in clone.xpath(".//br"):
        br.tail = "\n" + (br.tail or "")
    for block in clone.xpath(".//p|.//div|.//td|.//th|.//tr|.//li"):
        block.tail = " " + (block.tail or "")
    return clean(clone.text_content())


def math_text(node):
    """Readable rendering of the server's semantic SVG tree, not original TeX.

    Lossless SVG plus referenced glyph definitions is exported separately. This
    helper must not pretend that a reconstructed expression is original LaTeX.
    """
    if node.tag == "use" and node.get("data-c"):
        try:
            return unicodedata.normalize("NFKC", chr(int(node.get("data-c"), 16)))
        except ValueError:
            return "[unknown glyph]"
    if node.tag in ("defs", "path"):
        return ""
    children = [math_text(c) for c in node]
    children = [v for v in children if v]
    kind = node.get("data-mml-node", "")
    if len(children) >= 2 and kind in ("msup", "msub", "mfrac", "mroot"):
        a, b = children[:2]
        return {"msup": f"({a})^({b})", "msub": f"({a})_({b})",
                "mfrac": f"({a})/({b})", "mroot": f"root[{b}]({a})"}[kind]
    if kind == "msubsup" and len(children) == 3:
        return f"({children[0]})_({children[1]})^({children[2]})"
    if kind == "msqrt":
        return "sqrt(" + "".join(children).lstrip('√') + ")"
    return (node.text or "") + "".join(children)


def class_nodes(node, name):
    return node.xpath('.//*[contains(concat(" ",normalize-space(@class)," ")," ' + name + ' ")]')


def first_class(node, name):
    values = class_nodes(node, name)
    return values[0] if values else None


def rendered_fingerprint(node):
    # This representation is version-stable across readable exponent formatting.
    return sha(dumps([text(node, script_markers=False), sorted(node.xpath('.//img/@src|.//img/@data-src'))]))


def live_context(doc, url, incoming):
    ctx = dict(incoming or {})
    path = parse.urlsplit(url).path
    if '/year-wise/' in path:
        ctx.pop('chapter', None)
        ctx.pop('subject', None)
    elif not QUESTION_ROUTE.match(path):
        ctx.pop('paper', None)
    ctx.update(route_context(url))
    for script in doc.xpath('//script[@type="application/ld+json"]'):
        try:
            data = json.loads(script.text or "null")
        except ValueError:
            continue
        if not isinstance(data, dict) or data.get("@type") != "BreadcrumbList":
            continue
        for item in data.get("itemListElement", []):
            target = item.get("item", "")
            route = route_context(target)
            ctx.update(route)
    return {k: v for k, v in ctx.items() if not k.startswith("_")}


def live_links(doc, url, incoming=None):
    """Navigation with per-question index provenance, not sidebar guesses."""
    ctx = live_context(doc, url, incoming)
    area = doc.xpath('//main')
    area = area[0] if area else doc
    links = {}
    language = dict(parse.parse_qsl(parse.urlsplit(url).query)).get('lang', 'en')
    cards = doc.xpath('//*[@data-question and @data-qid]')
    # A carried locale can become unavailable after a chapter/paper boundary.
    # Follow the literal Next link then, rather than creating unsupported locale
    # URLs indefinitely. All actual per-card language links are still followed.
    preserve_language = not cards or any(
        dict(parse.parse_qsl(parse.urlsplit(a.get('href', '')).query)).get('lang') == language
        for card in cards for a in class_nodes(card, 'lang-item'))
    for a in area.xpath('.//a[@href]'):
        if 'lang-item' not in a.get('class', '').split() and 'next' not in a.get('rel', '').split() and any(
                n.tag in ('aside', 'nav', 'header', 'footer') or n.get('id') == 'side-bar'
                for n in a.iterancestors()):
            continue
        target = canonical(a.get('href'), url)
        if target is None or target == canonical(url):
            continue
        # Next links on translated pages omit the language parameter on the site.
        if 'next' in a.get('rel', '').split() and language != 'en' and preserve_language:
            parts = parse.urlsplit(target)
            query = dict(parse.parse_qsl(parts.query)); query['lang'] = language
            target = parse.urlunsplit(parts._replace(query=parse.urlencode(sorted(query.items()))))
        context = dict(ctx)
        if 'next' in a.get('rel', '').split() or 'lang-item' in a.get('class', '').split():
            context['_frontier'] = True
        preview = first_class(a, 'preview-body')
        if preview is not None:
            context['_preview_hash'] = rendered_fingerprint(preview)
            context['_listing_url'] = url
            index_node = first_class(a, 'preview-index')
            if index_node is not None and text(index_node) == '1':
                context['_frontier'] = True
            meta = first_class(a, 'preview-meta')
            if meta is not None:
                context['paper'] = text(meta)
            section = next((p for p in a.iterancestors() if p.tag == 'section'), None)
            if section is not None:
                if 'yp-group' in section.get('class', '').split():
                    heads = section.xpath('.//h2')
                    if heads:
                        context['subject'] = re.sub(r'\s+\d+\s+questions?$', '', text(heads[0]), flags=re.I)
                    context['_source_question_id'] = parse.urlsplit(target).path.rsplit('/', 1)[-1]
        links[target] = context
    # A language switch applies to every advertised card on the page, not only
    # the focused card. Keep these obligations even when its first ID is known.
    for card in cards:
        for anchor in class_nodes(card, 'lang-item'):
            target = canonical(anchor.get('href', ''), url)
            if target not in links:
                continue
            target_language = dict(parse.parse_qsl(parse.urlsplit(target).query)).get('lang', 'en')
            links[target].setdefault('_required_native_versions', []).append({
                'exam': ctx.get('exam', ''), 'source_id': card.get('data-qid'), 'language': target_language})
            links[target]['_language_proof_sources'] = [url]
    return links


def parse_live_cards(doc, url, incoming):
    ctx = live_context(doc, url, incoming)
    cards = doc.xpath('//*[@data-question and @data-qid]')
    links = live_links(doc, url, incoming)
    glyphs = {n.get('id'): n for n in doc.xpath('//*[local-name()="defs"]//*[@id]')}
    rows = []
    subjects = {}
    for sidebar in doc.xpath('//*[@id="side-bar"]'):
        subject = ''
        for item in sidebar:
            if 'q-nav-group' in item.get('class', '').split():
                subject = clean(item[0].text_content()) if len(item) else ''
            elif item.tag == 'a' and 'q-nav-item' in item.get('class', '').split():
                subjects[parse.urlsplit(item.get('href', '')).path.rsplit('/', 1)[-1]] = subject
    query = dict(parse.parse_qsl(parse.urlsplit(url).query))
    for card in cards:
        qctx = dict(ctx)
        if card.get('data-qid') in subjects:
            qctx['subject'] = subjects[card.get('data-qid')]
        stem = first_class(card, 'q-body')
        if stem is None:
            raise ValueError('Live card has no q-body: ' + card.get('data-qid'))
        paper = first_class(card, 'q-paper')
        if paper is not None:
            qctx['paper'] = text(paper)
        kindnode = first_class(card, 'q-chip-type')
        kind = text(kindnode) if kindnode is not None else card.get('data-type', 'unknown')
        # Adjacent cards without translations stay English even on ?lang=bn/hi.
        # The actual per-card selector is authoritative, not the page request.
        language = 'en'
        active = class_nodes(card, 'lang-item-active')
        if active:
            language = dict(parse.parse_qsl(parse.urlsplit(active[0].get('href', '')).query)).get('lang', language)
        elif query.get('lang', 'en') != 'en':
            qctx['requested_language'] = query['lang']
        options = []
        for i, element in enumerate(card.xpath('.//*[@data-option]')):
            label = first_class(element, 'option-badge')
            content = first_class(element, 'option-content')
            if content is None:
                raise ValueError('Missing live option content')
            options.append({'label': text(label) if label is not None else chr(65 + i),
                            'text': text(content), 'html': markup(content)})
        solution, answer_node = None, None
        result = first_class(card, 'q-result')
        if result is not None:
            for section in result.xpath('./section'):
                heading = first_class(section, 'q-section-title')
                prose = first_class(section, 'q-prose')
                if heading is not None and text(heading).lower() == 'explanation':
                    solution = prose
                elif heading is not None and text(heading).lower() == 'answer':
                    answer_node = prose
        etext = text(solution) if solution is not None else ''
        answer, status, origin = extract_answer(options, card, etext)
        if answer_node is not None:
            value = re.sub(r'^Correct answer is\s*', '', text(answer_node), flags=re.I).strip()
            if value and not options:
                answer, status, origin = value, 'explicit', 'source Answer section'
        if card.get('data-type') == 'mcqm' and origin == 'written explanation option key':
            answer, status, origin = None, 'unresolved', ''
        flags = []
        if status == 'unresolved':
            flags.append('unresolved_answer')
        if card.get('data-type') in ('mcq', 'mcqm') and len(options) < 2:
            flags.append('missing_options')
        if not text(stem) and not stem.xpath('.//img|.//*[local-name()="svg"]'):
            flags.append('missing_question')
        if stem.xpath('.//img') and not stem.xpath('.//*[local-name()="svg" or local-name()="math"]'):
            bare = deepcopy(stem)
            for image in bare.xpath('.//img'):
                image.drop_tree()
            if not clean(bare.text_content()):
                flags.append('image_only_question')
        for field in ('exam', 'paper', 'subject', 'chapter'):
            if not qctx.get(field):
                flags.append('missing_' + field)
        used = set(v.lstrip('#') for v in card.xpath('.//*[local-name()="use"]/@*[name()="xlink:href" or name()="href"]') if v.startswith('#'))
        missing = used - set(glyphs)
        if missing:
            flags.append('missing_svg_glyph_definitions')
        definitions = '<svg xmlns="http://www.w3.org/2000/svg" style="display:none"><defs>' + ''.join(markup(glyphs[v]) for v in sorted(used & set(glyphs))) + '</defs></svg>' if used else ''
        qtext = text(stem)
        fingerprint = sha(dumps([qtext, [(o['label'], o['text']) for o in options],
                                 sorted(stem.xpath('.//img/@src|.//img/@data-src'))]))
        source_id = card.get('data-qid')
        numbernode = first_class(card, 'q-index')
        number = text(numbernode) if numbernode is not None else ''
        images = card.xpath('.//img/@src|.//img/@data-src|.//*[local-name()="image"]/@*[name()="href" or name()="xlink:href"]')
        identity = [qctx.get('exam_group', ''), qctx.get('exam', ''), source_id, language]
        rows.append({
            'record_id': sha(dumps(identity)), 'source_question_id': source_id,
            **{field: qctx.get(field, '') for field in ('exam_group', 'exam', 'subject', 'chapter', 'paper')},
            'year': next(iter(re.findall(r'\b(?:19|20)\d{2}\b', qctx.get('paper', ''))), ''),
            'language': language, 'question_type': kind, 'question_number': number,
            'question_text': qtext, 'question_html': markup(stem), 'options_json': options,
            **{'option_' + chr(97 + i): options[i]['text'] if i < len(options) else '' for i in range(4)},
            'answer_json': answer, 'answer_status': status, 'answer_source': origin,
            'answer_html': markup(answer_node) if answer_node is not None else '',
            'explanation_text': etext, 'explanation_html': markup(solution) if solution is not None else '',
            'question_latex_json': latex(stem), 'explanation_latex_json': latex(solution) if solution is not None else [],
            'svg_definitions_html': definitions,
            'image_urls_json': sorted(set(parse.urljoin(url, s) for s in images)),
            'source_urls_json': [url], 'contexts_json': [dict(qctx, source_url=url, question_number=number)],
            'quality_flags_json': flags, 'content_sha256': fingerprint, 'scraped_at': now(),
            '_preview_hash': rendered_fingerprint(stem),
        })
    return rows, links, {'cards': len(cards), 'parsed': len(rows), 'detail': True,
                        'listed_question_counts': [], 'title': ''.join(doc.xpath('//title/text()')),
                        'preview_hashes': {r['record_id']: rendered_fingerprint(first_class(c, 'q-body')) for r, c in zip(rows, cards)}}


def latex(node):
    return sorted(set(clean(a.text_content()) for a in node.xpath(
        './/*[local-name()="annotation" and @encoding="application/x-tex"]')))


def fragment_between(root, start, stop):
    """Copy a DOM range by preorder positions; preserve tables, math and images."""
    nodes = list(root.iter())
    positions = {n: i for i, n in enumerate(nodes)}
    bounds = {}
    for n in reversed(nodes):
        bounds[n] = max([positions[n]] + [bounds[c] for c in n])
    output = html.Element("div")

    def copy_part(n):
        lo, hi = positions[n], bounds[n]
        if lo >= stop or hi < start:
            return None
        result = etree.Element(n.tag, dict(n.attrib)) if isinstance(n.tag, str) else None
        if result is None:
            return None
        if start <= lo < stop:
            result.text = n.text
        for child in n:
            part = copy_part(child)
            if part is not None:
                result.append(part)
            if start <= bounds[child] < stop and child.tail:
                if len(result):
                    result[-1].tail = (result[-1].tail or "") + child.tail
                else:
                    result.text = (result.text or "") + child.tail
        return result

    part = copy_part(root)
    if part is not None:
        output.append(part)
    return output


def option_nodes(card):
    """Use semantic option attributes, or isolated labels plus answer UI markers.

    A/B/C/D inside match tables are not options. The literal word 'Correct'
    appears in EVERY option on the live site and must never be used as a key.
    """
    explicit = card.xpath('.//*[@data-option or @data-option-id or @role="radio" or @role="checkbox"]')
    if explicit:
        return [n for n in explicit if not any(a in explicit for a in n.iterancestors())]
    found = []
    for label in card.iter():
        if not isinstance(label.tag, str) or len(label) or not LABEL_RE.fullmatch(clean(label.text)):
            continue
        parent = label.getparent()
        while parent is not None and parent is not card:
            content = clean(parent.text_content())
            if content.count("Your answer") > 1:
                break
            if content.count("Your answer") == 1:
                found.append(parent)
                break
            parent = parent.getparent()
    return list(dict.fromkeys(found))


def explanation_cards(doc):
    headings = [n for n in doc.xpath("//h2|//h3|//h4|//summary")
                if clean(n.text_content()).lower() in ("explanation", "solution")]
    cards = []
    for heading in headings:
        candidate = None
        for parent in heading.iterancestors():
            if parent.tag in ("body", "html", "main"):
                break
            count = sum(h is parent or parent in h.iterancestors() for h in headings)
            if count != 1:
                break
            # A card has its own type/answer controls, unlike the solution-only div.
            if TYPE_RE.search(clean(parent.text_content())) and (
                "Check answer" in parent.text_content() or option_nodes(parent)
                or parent.xpath('.//input[@type="number" or @inputmode="decimal"]')
            ):
                candidate = parent
                break
        if candidate is not None:
            cards.append((candidate, heading))
    return cards


def extract_answer(options, card, explanation):
    """Only explicit machine attributes or an unambiguous written option key.

    Do not guess numeric answers from numbers in the explanation, or interpret
    CSS colors / hidden generic 'Correct' badges as answer keys.
    """
    labels = [o["label"] for o in options]
    marked = []
    for opt, element in zip(options, option_nodes(card)):
        if any((n.get("data-correct") or "").lower() == "true"
               or (n.get("data-is-correct") or "").lower() == "true" for n in element.iter()):
            marked.append(opt["label"])
    if marked:
        return marked, "explicit", "data-correct attribute"
    exact = card.xpath('.//*[@data-correct-answer]')
    if card.get("data-correct-answer") is not None:
        exact = [card] + exact
    if exact:
        values = list(dict.fromkeys(n.get("data-correct-answer") for n in exact))
        if len(values) == 1:
            return values[0], "explicit", "data-correct-answer attribute"
    # A numerical RESULT is not an option number. In particular Answer: 4.73
    # and Answer: (3, 6) must not become options D and C. Digits require an
    # explicit option/choice label; standalone answer keys accept letters only.
    token = r"[\(\[]?([A-Ha-h1-8])[\)\]]?(?!\w)"
    patterns = [
        r"(?:correct\s+(?:option|choice)(?:\s+is)?|correct\s+answer(?:\s+is)?\s+option\s+|(?:option|choice)\s*[:=])\s*[:=]?\s*(?:option\s+)?" + token,
        r"(?:correct\s+answer(?:\s+is)?|answer\s*[:=])\s*[:=]?\s*(?:option\s+)?[\(\[]?([A-Ha-h])[\)\]]?(?!\w)",
        r"(?:answer|उत्तर)\s*(?::|=|\bis\b)[^;\n]{0,200}?\(\s*(?:option|विकल्प)\s+([A-Ha-h1-8])\s*\)",
        r"सही\s+विकल्प\s*(?:है|हैं)?\s*[:=–-]?\s*" + token,
        r"सही\s+उत्तर\s*(?:है|हैं)?\s*[:=–-]?\s*[\(\[]([A-Ha-h])[\)\]]",
    ]
    statements = []
    for pattern_index, pattern in enumerate(patterns):
        for match in re.finditer(pattern, explanation, re.I):
            label = match.group(1)
            following = explanation[match.end():]
            if pattern_index in (1, 4) and re.match(r'\s*(?:and\b|&|और|एवं|तथा|,\s*[\(\[]?[A-H1-8])|\s+[A-Za-z]', following, re.I):
                # Bare answer content like "A and C Only" or "a battery"
                # does not identify an option. Explicit Option/Choice keys
                # are handled by the other patterns.
                continue
            if label.isdigit() and re.match(r'[.,:]\s*\d', following) and not match.group(0).rstrip().endswith((')', ']')):
                continue
            statements.append(label)
    if len(set(s.upper() for s in statements)) == 1 and statements:
        label = statements[0].upper()
        if label not in labels and label.isdigit() and 0 < int(label) <= len(labels):
            label = labels[int(label) - 1]
        if label in labels:
            return [label], "explicit", "written explanation option key"
    return None, "unresolved", ""


def parse_page(payload, url, incoming=None):
    doc = html.fromstring(payload, parser=html.HTMLParser(encoding="utf-8"), base_url=url)
    if doc.xpath('//*[@data-question and @data-qid]'):
        return parse_live_cards(doc, url, incoming)
    live_index = bool(class_nodes(doc, 'preview-row') or class_nodes(doc, 'exam-card'))
    enriched_links = live_links(doc, url, incoming) if live_index else None
    for item in doc.xpath("//script|//style|//noscript|//template"):
        item.drop_tree()
    page_ctx = dict(incoming or {})
    page_ctx.update(route_context(url))
    # Incoming paper provenance must not leak into chapter pages or vice versa.
    path = parse.urlsplit(url).path
    if "/year-wise/" not in path and not QUESTION_ROUTE.match(path):
        page_ctx.pop("paper", None)
    if "/year-wise/" in path:
        page_ctx.pop("chapter", None)
        page_ctx.pop("subject", None)
    titles = doc.xpath("//title/text()")
    title_parts = [clean(x) for x in (titles[0] if titles else "").split("|")]
    if QUESTION_ROUTE.match(path) and len(title_parts) >= 4:
        page_ctx.update(paper=title_parts[0],
                        chapter=re.sub(r"\s+Question\s+\d+.*$", "", title_parts[1]),
                        subject=title_parts[2])
    main = doc.xpath("//main")
    area = deepcopy(main[0] if main else doc)
    for item in area.xpath(".//nav|.//header|.//footer|.//aside"):
        item.drop_tree()
    links = {}
    for anchor in area.xpath(".//a[@href]"):
        target = canonical(anchor.get("href"), url)
        if target and target != canonical(url):
            links[target] = dict(page_ctx)
    rows = []
    cards = explanation_cards(area)
    for index, (card, heading) in enumerate(cards):
        nodes = list(card.iter())
        positions = {n: i for i, n in enumerate(nodes)}
        heading_end = max(positions[n] for n in heading.iter()) + 1
        explanation = fragment_between(card, heading_end, len(nodes))
        # Remove a following PDF/promotion block if it was included by an outer wrapper.
        for n in list(explanation.xpath('.//nav|.//aside|.//button|.//a')):
            if n.tag != "a" or re.search(r"Download|PDF|Previous|Next", clean(n.text_content()), re.I):
                n.drop_tree()
        opts = option_nodes(card)
        types = [n for n in nodes if isinstance(n.tag, str) and not len(n)
                 and TYPE_RE.search(clean(n.text))]
        if not types:
            # A type can be split over child spans; take the smallest matching element.
            types = [n for n in nodes if isinstance(n.tag, str) and TYPE_RE.search(clean(n.text_content()))
                     and not any(TYPE_RE.search(clean(c.text_content())) for c in n)]
        if not types:
            continue
        type_node = types[0]
        kind = TYPE_RE.search(clean(type_node.text_content())).group(0)
        start = max(positions[n] for n in type_node.iter()) + 1
        # Language controls and score badges sit between the type and question.
        for n in nodes[start:positions[heading]]:
            if n.tag == "a" and clean(n.text_content()) in ("English", "Hindi", "हिन्दी"):
                start = max(positions[c] for c in n.iter()) + 1
        stop = min((positions[n] for n in opts), default=positions[heading])
        for n in nodes[start:stop]:
            if n.tag in ("button", "input") and (n.tag == "input" or "Check answer" in n.text_content()):
                stop = positions[n]
                break
        question = fragment_between(card, start, stop)
        options = []
        for i, element in enumerate(opts):
            opt = deepcopy(element)
            label = opt.get("data-option")
            labels = [n for n in opt.iter() if isinstance(n.tag, str) and not len(n)
                      and LABEL_RE.fullmatch(clean(n.text))]
            if labels:
                label = LABEL_RE.fullmatch(clean(labels[0].text)).group(1).upper()
                labels[0].text = ""
            label = label or chr(65 + i)
            for n in list(opt.iter()):
                if isinstance(n.tag, str) and not len(n) and clean(n.text) in ("Correct", "Your answer", "Correct Your answer"):
                    n.text = ""
            options.append({"label": label, "text": text(opt), "html": markup(opt)})
        ctx = dict(page_ctx)
        before_type = fragment_between(card, 0, positions[type_node])
        metadata = [clean(s) for s in before_type.itertext() if clean(s)]
        number = next((s for s in metadata if s.isdigit()), "")
        paper = next((s for s in reversed(metadata) if re.search(r"\b(?:19|20)\d{2}\b", s)), "")
        if paper:
            ctx["paper"] = paper
        if not ctx.get("paper") and "/year-wise/" in path:
            h1 = area.xpath(".//h1")
            if h1:
                ctx["paper"] = text(h1[0])
        qtext, etext = text(question), text(explanation)
        language = dict(parse.parse_qsl(parse.urlsplit(url).query)).get("lang") or dict(parse.parse_qsl(parse.urlsplit(url).query)).get("language")
        if not language:
            # Prefer content script to the presence of language toggle links.
            language = "hi" if len(re.findall(r"[\u0900-\u097f]", qtext)) > 8 else "en"
        answer, answer_status, answer_source = extract_answer(options, card, etext)
        flags = []
        images = sorted(set(parse.urljoin(url, src) for src in card.xpath(".//img/@src|.//img/@data-src")))
        if not qtext and not question.xpath(".//img|.//*[local-name()='math']"):
            flags.append("missing_question")
        if "MCQ" in kind.upper() and len(options) < 2:
            flags.append("missing_options")
        if answer_status == "unresolved":
            flags.append("unresolved_answer")
        if "Multiple" in kind and answer_source == "written explanation option key":
            # One letter in a multi-select explanation does not prove the full key.
            answer, answer_status, answer_source = None, "unresolved", ""
            flags.append("multiple_answer_requires_explicit_key")
        for field in ("exam", "paper", "subject", "chapter"):
            if not ctx.get(field):
                flags.append("missing_" + field)
        fingerprint = sha(dumps([qtext, [(o["label"], o["text"]) for o in options],
                                 sorted(set(parse.urljoin(url, s) for s in question.xpath(".//img/@src|.//img/@data-src")))]))
        # Chapter and paper numbering differ. Match on content within the same paper,
        # without erasing distinct appearances in other exams or years.
        identity = [ctx.get("exam", ""), clean(ctx.get("paper", "")).lower(), language, fingerprint]
        if not ctx.get("paper") or not ctx.get("exam"):
            identity.extend([url, index])
        rows.append({
            "record_id": sha(dumps(identity)), "exam_group": ctx.get("exam_group", ""),
            "exam": ctx.get("exam", ""), "subject": ctx.get("subject", ""),
            "chapter": ctx.get("chapter", ""), "paper": ctx.get("paper", ""),
            "year": next(iter(re.findall(r"\b(?:19|20)\d{2}\b", ctx.get("paper", ""))), ""),
            "language": language, "question_type": kind, "question_number": number,
            "question_text": qtext, "question_html": markup(question),
            "options_json": options, **{"option_" + chr(97 + i): options[i]["text"] if i < len(options) else "" for i in range(4)},
            "answer_json": answer, "answer_status": answer_status, "answer_source": answer_source,
            "explanation_text": etext, "explanation_html": markup(explanation),
            "question_latex_json": latex(question), "explanation_latex_json": latex(explanation),
            "image_urls_json": images, "source_urls_json": [url],
            "contexts_json": [dict(ctx, source_url=url, question_number=number)],
            "quality_flags_json": sorted(set(flags)), "content_sha256": fingerprint, "scraped_at": now(),
        })
    headings_text = " ".join(clean(n.text_content()) for n in area.xpath(".//h1|.//h2"))
    expected = [int(v) for v in re.findall(r"\b(\d+)\s+[Qq]uestions?\b", headings_text)]
    detail = bool(QUESTION_ROUTE.match(path) or ("/year-wise/" in path and len(path.strip("/").split("/")) >= 6))
    return rows, enriched_links if enriched_links is not None else links, {"cards": len(cards), "parsed": len(rows), "detail": detail,
                         "listed_question_counts": expected, "title": titles[0] if titles else ""}


class Store:
    def __init__(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS pages (
                url TEXT PRIMARY KEY, context TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
                error TEXT, diagnostics TEXT, updated TEXT);
            CREATE TABLE IF NOT EXISTS questions (id TEXT PRIMARY KEY, payload TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS question_refs (
                url TEXT, listing_url TEXT, exam TEXT, paper TEXT, preview_hash TEXT,
                question_id TEXT, context TEXT, PRIMARY KEY(url,listing_url));
            CREATE INDEX IF NOT EXISTS refs_hash ON question_refs(exam,paper,preview_hash);
            CREATE INDEX IF NOT EXISTS refs_qid ON question_refs(question_id);
            CREATE TABLE IF NOT EXISTS extracted_ids (
                source_id TEXT, language TEXT, record_id TEXT, exam TEXT, paper TEXT, preview_hash TEXT,
                PRIMARY KEY(record_id));
            CREATE INDEX IF NOT EXISTS extracted_match ON extracted_ids(exam,paper,preview_hash);
            CREATE INDEX IF NOT EXISTS extracted_qid ON extracted_ids(source_id,language);
        """)
        if 'priority' not in {r[1] for r in self.db.execute('PRAGMA table_info(pages)')}:
            self.db.execute('ALTER TABLE pages ADD COLUMN priority INTEGER NOT NULL DEFAULT 5')
        self.db.execute('CREATE INDEX IF NOT EXISTS page_queue ON pages(status,priority)')

    def enqueue(self, url, context):
        parts = parse.urlsplit(url).path.strip('/').split('/')
        language = dict(parse.parse_qsl(parse.urlsplit(url).query)).get('lang', 'en')
        detail = bool(QUESTION_ROUTE.match(parse.urlsplit(url).path) or ('year-wise' in parts and len(parts) >= 6))
        priority = (2 if context.get('_frontier') else 10) if detail else 1
        self.db.execute("INSERT OR IGNORE INTO pages(url,context,priority) VALUES (?,?,?)", (url, dumps(context), priority))
        if priority == 2:
            self.db.execute('UPDATE pages SET priority=min(priority,2) WHERE url=?', (url,))
        if context.get('_required_native_versions'):
            saved = self.db.execute('SELECT context FROM pages WHERE url=?', (url,)).fetchone()
            merged = json.loads(saved[0])
            merged['_required_native_versions'] = [json.loads(v) for v in sorted({dumps(v) for v in merged.get('_required_native_versions', []) + context['_required_native_versions']})]
            merged['_language_proof_sources'] = sorted(set(merged.get('_language_proof_sources', []) + context.get('_language_proof_sources', [])))
            self.db.execute('UPDATE pages SET context=? WHERE url=?', (dumps(merged), url))
            if not self.required_versions_present(merged):
                self.db.execute("UPDATE pages SET status='pending',diagnostics=NULL,priority=min(priority,2) WHERE url=? AND status='covered'", (url,))
        if detail:
            query = dict(parse.parse_qsl(parse.urlsplit(url).query))
            language = query.get('lang', 'en')
            source_id = parts[-1] if 'year-wise' in parts else ''
            if not source_id:
                base = parse.urlunsplit(parse.urlsplit(url)._replace(query=''))
                reference = self.db.execute('SELECT question_id FROM question_refs WHERE url=? AND question_id!=? LIMIT 1', (base, '')).fetchone()
                source_id = reference[0] if reference else ''
            if source_id and language == 'en':
                exam = route_context(url).get('exam') or context.get('exam', '')
                match = self.db.execute('SELECT record_id FROM extracted_ids WHERE source_id=? AND language=? AND exam=? LIMIT 1', (source_id, language, exam)).fetchone()
                if match:
                    self.cover_page(url, {'covered_by_record': match[0]})
        if context.get('_preview_hash'):
            self.db.execute('INSERT OR IGNORE INTO question_refs VALUES (?,?,?,?,?,?,?)',
                            (url, context['_listing_url'], context.get('exam', ''), clean(context.get('paper', '')).lower(),
                             context['_preview_hash'], context.get('_source_question_id', ''), dumps(context)))
            if language != 'en':
                # This response can contain several translated adjacent cards.
                # Knowing only one source ID does not establish page coverage.
                return
            ambiguous = self.ambiguous_references(context.get('exam', ''), clean(context.get('paper', '')).lower(), context['_preview_hash'])
            if ambiguous:
                self.retract_ambiguous(ambiguous)
                if QUESTION_ROUTE.match(parse.urlsplit(url).path):
                    return
            matches = self.db.execute('SELECT record_id FROM extracted_ids WHERE language=? AND exam=? AND (source_id=? OR (?=\'\' AND paper=? AND preview_hash=?))',
                                      ('en', context.get('exam', ''), context.get('_source_question_id', ''), context.get('_source_question_id', ''), clean(context.get('paper', '')).lower(), context['_preview_hash'])).fetchall()
            for match in matches:
                record = self.db.execute('SELECT payload FROM questions WHERE id=?', (match[0],)).fetchone()
                row = json.loads(record[0]); self.enrich(row, context)
                self.db.execute('UPDATE questions SET payload=? WHERE id=?', (dumps(row), row['record_id']))
                self.cover_page(url, {'covered_by_record': row['record_id'], 'listing_url': context['_listing_url']})

    def required_versions_present(self, context):
        return all(self.db.execute('SELECT 1 FROM extracted_ids e JOIN questions q ON q.id=e.record_id WHERE e.exam=? AND e.source_id=? AND e.language=? LIMIT 1',
                                   (item['exam'], item['source_id'], item['language'])).fetchone()
                   for item in context.get('_required_native_versions', []))

    def cover_page(self, url, diagnostics):
        page = self.db.execute('SELECT context,status FROM pages WHERE url=?', (url,)).fetchone()
        if not page or page['status'] != 'pending' or not self.required_versions_present(json.loads(page['context'])):
            return
        self.db.execute("UPDATE pages SET status='covered',diagnostics=? WHERE url=? AND status='pending'", (dumps(diagnostics), url))

    def ambiguous_references(self, exam, paper, fingerprint):
        aliases = [r[0] for r in self.db.execute("SELECT DISTINCT url FROM question_refs WHERE exam=? AND paper=? AND preview_hash=? AND url LIKE '%/question/%'", (exam, paper, fingerprint))]
        ids = self.db.execute("SELECT count(DISTINCT source_id) FROM extracted_ids WHERE exam=? AND paper=? AND preview_hash=? AND language='en'", (exam, paper, fingerprint)).fetchone()[0]
        return aliases if len(aliases) > 1 or ids > 1 else []

    def retract_ambiguous(self, aliases):
        for alias in aliases:
            # Include translated URLs, but never turn an actually fetched/done
            # response back into a speculative coverage claim.
            self.db.execute("UPDATE pages SET status='pending',diagnostics=NULL WHERE (url=? OR substr(url,1,?)=?) AND status='covered'", (alias, len(alias) + 1, alias + '?'))
            self.db.execute("UPDATE question_refs SET question_id='' WHERE url=?", (alias,))

    def enrich(self, row, context):
        for field in ('subject', 'chapter'):
            row[field] = row.get(field) or context.get(field, '')
        provenance = {k: v for k, v in context.items() if not k.startswith('_')}
        provenance.update(listing_url=context.get('_listing_url', ''), source_question_id=row.get('source_question_id', ''))
        row['contexts_json'] = [json.loads(v) for v in sorted({dumps(v) for v in row['contexts_json'] + [provenance]})]
        row['quality_flags_json'] = [f for f in row['quality_flags_json'] if not (f.startswith('missing_') and row.get(f[8:]))]

    def add(self, row):
        if row.get('source_question_id'):
            self.db.execute('INSERT OR REPLACE INTO extracted_ids VALUES (?,?,?,?,?,?)',
                            (row['source_question_id'], row['language'], row['record_id'], row['exam'], clean(row['paper']).lower(), row.get('_preview_hash', '')))
            ambiguous = self.ambiguous_references(row['exam'], clean(row['paper']).lower(), row.get('_preview_hash', ''))
            self.retract_ambiguous(ambiguous)
            refs = self.db.execute('SELECT url,context FROM question_refs WHERE exam=? AND (question_id=? OR (question_id=\'\' AND paper=? AND preview_hash=?))',
                                   (row['exam'], row['source_question_id'], clean(row['paper']).lower(), row.get('_preview_hash', ''))).fetchall()
            for ref in refs:
                if ref['url'] in ambiguous:
                    continue
                self.enrich(row, json.loads(ref['context']))
                self.db.execute('UPDATE question_refs SET question_id=? WHERE url=?', (row['source_question_id'], ref['url']))
                target = ref['url']
                target_language = dict(parse.parse_qsl(parse.urlsplit(target).query)).get('lang', 'en')
                if row['language'] == target_language == 'en':
                    self.cover_page(target, {'covered_by_record': row['record_id']})
        existing = self.db.execute("SELECT payload FROM questions WHERE id=?", (row["record_id"],)).fetchone()
        if existing:
            old = json.loads(existing[0])
            row["quality_flags_json"] = sorted(set(old["quality_flags_json"] + row["quality_flags_json"]))
            for field in ("source_urls_json", "contexts_json", "image_urls_json"):
                row[field] = [json.loads(v) for v in sorted({dumps(v) for v in old[field] + row[field]})]
            for field in ("subject", "chapter", "exam_group"):
                row[field] = row[field] or old[field]
            if old["answer_status"] == "explicit" and row["answer_status"] != "explicit":
                for field in ("answer_json", "answer_status", "answer_source"):
                    row[field] = old[field]
            elif old["answer_status"] == row["answer_status"] == "explicit" and old["answer_json"] != row["answer_json"]:
                row["answer_status"] = "conflict"
                row["quality_flags_json"].append("conflicting_answer_keys")
            if old["answer_status"] == "conflict":
                row["answer_status"] = "conflict"
            row["quality_flags_json"] = [v for v in row["quality_flags_json"]
                                         if not (v.startswith("missing_") and row.get(v[8:]))
                                         and not (v == "unresolved_answer" and row["answer_status"] == "explicit")]
        self.db.execute("INSERT OR REPLACE INTO questions VALUES (?,?)", (row["record_id"], dumps(row)))

    def status(self):
        return dict(self.db.execute("SELECT status,COUNT(*) FROM pages GROUP BY status").fetchall())


class Blocked(RuntimeError):
    pass


class Fetcher:
    def __init__(self, cache, delay=1.5, attempts=4, timeout=40):
        self.cache, self.delay, self.attempts, self.timeout = cache, delay, attempts, timeout
        self.cache.mkdir(parents=True, exist_ok=True)
        self.last = 0.0
        self.rate_lock = threading.Lock()
        self.robots = None
        self.opener = request.build_opener(SameHostRedirect())

    def raw(self, url):
        for attempt in range(self.attempts):
            with self.rate_lock:
                slot = max(time.monotonic(), self.last + self.delay)
                self.last = slot
            time.sleep(max(0.0, slot - time.monotonic()))
            try:
                req = request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,text/plain;q=0.9"})
                with self.opener.open(req, timeout=self.timeout) as response:
                    payload = response.read(30_000_001)
                    if len(payload) > 30_000_000:
                        raise ValueError("Response exceeds the 30 MB safety bound")
                    return payload
            except error.HTTPError as exc:
                if exc.code in (401, 403):
                    raise Blocked(f"HTTP {exc.code}: access denied for {url}; no access-control bypass attempted") from exc
                if exc.code not in (429, 500, 502, 503, 504):
                    raise
                retry = exc.headers.get("Retry-After", "")
                if retry.isdigit() and int(retry) > 60:
                    raise Blocked(f"Server requests a {retry}s pause; resume later") from exc
                if attempt + 1 == self.attempts:
                    raise
                time.sleep(min(60, max(float(retry) if retry.isdigit() else 0, 2 ** (attempt + 1))))
            except (error.URLError, TimeoutError) as exc:
                if "403" in str(exc) or "denied" in str(exc).lower():
                    raise Blocked(f"Environment/network access denied for {url}: {getattr(exc, 'reason', exc)}") from exc
                if attempt + 1 == self.attempts:
                    raise
                time.sleep(min(30, 2 ** (attempt + 1)))
        raise RuntimeError("Request failed")

    def load_robots(self):
        url = BASE + "/robots.txt"
        try:
            body = self.raw(url).decode("utf-8", errors="replace")
        except error.HTTPError as exc:
            if exc.code not in (404, 410):
                raise
            body = "User-agent: *\nDisallow:\n"
        if re.search(r"<!doctype\s+html|<html|cf-chl-", body, re.I):
            raise Blocked("robots.txt returned an HTML page/challenge; refusing to assume crawling is allowed")
        self.robots = robotparser.RobotFileParser(url)
        self.robots.parse(body.splitlines())
        delay = self.robots.crawl_delay(USER_AGENT) or self.robots.crawl_delay("*")
        if delay:
            self.delay = max(self.delay, float(delay))
        return body

    def get(self, url):
        if self.robots is None:
            raise RuntimeError("robots.txt must be checked before crawling")
        if not self.robots.can_fetch(USER_AGENT, url):
            raise Blocked("robots.txt disallows " + url)
        path = self.cache / (sha(url) + ".html.gz")
        if path.exists():
            return gzip.decompress(path.read_bytes())
        body = self.raw(url)
        lowered = body[:200_000].lower()
        if any(x in lowered for x in (b"<title>just a moment", b"cf-chl-", b"<title>access denied")):
            raise Blocked("Access challenge received for " + url)
        temp = path.with_suffix(".tmp")
        temp.write_bytes(gzip.compress(body))
        temp.replace(path)
        return body


class SameHostRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = parse.urlsplit(newurl)
        if parsed.scheme != "https" or parsed.hostname != HOST:
            raise Blocked("Refusing cross-host or insecure redirect: " + newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def allowed(url, context, seeds, exams):
    ctx = route_context(url)
    if exams and (ctx.get("exam") or context.get("exam")) not in exams:
        return False
    if not seeds:
        return True
    target_path = parse.urlsplit(url).path.rstrip("/")
    if any(target_path == parse.urlsplit(seed).path.rstrip("/")
           or target_path.startswith(parse.urlsplit(seed).path.rstrip("/") + "/") for seed in seeds):
        return True
    # A paper/chapter may link to the alternate canonical question route.
    return bool(QUESTION_ROUTE.match(parse.urlsplit(url).path) and context.get("exam"))


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def export(store, output):
    count = store.db.execute('SELECT COUNT(*) FROM questions').fetchone()[0]
    statuses = store.status()
    flags, exams, answers = Counter(), Counter(), Counter()
    state = "empty" if not count else "complete_discovery" if sum(statuses.get(s, 0) for s in ('pending', 'failed', 'running')) == 0 else "partial"
    saved = store.db.execute("SELECT value FROM metadata WHERE key='last_run'").fetchone()
    last_run = json.loads(saved[0]) if saved else {}
    if last_run.get("blocked"):
        state = "blocked"
    elif last_run.get("interrupted"):
        state = "partial"
    # A failed / empty crawl must never replace an existing populated archive.
    updated = bool(count or not output.exists())
    if updated:
        output.parent.mkdir(parents=True, exist_ok=True)
        tmp = output.with_suffix(output.suffix + ".tmp")
        if output.resolve().parent == ROOT / 'data':
            # Keep multi-gigabyte staging files out of the production data folder.
            tmp = ROOT / 'work/examside/exports' / (sha(str(output.resolve())) + '.csv.tmp')
            tmp.parent.mkdir(parents=True, exist_ok=True)
        with tmp.open("w", encoding="utf-8-sig", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader()
            # Sort only small keys/IDs, not all raw HTML payloads in Python RAM.
            order = ','.join("lower(coalesce(json_extract(payload,'$." + k + "'),''))" for k in
                             ('exam_group', 'exam', 'subject', 'chapter', 'year', 'paper', 'language', 'record_id'))
            for item in store.db.execute('SELECT id FROM questions ORDER BY ' + order):
                row = json.loads(store.db.execute('SELECT payload FROM questions WHERE id=?', (item[0],)).fetchone()[0])
                flags.update(row['quality_flags_json']); exams[row['exam']] += 1; answers[row['answer_status']] += 1
                writer.writerow({k: dumps(row.get(k, [])) if k.endswith("_json") else row.get(k, "") for k in FIELDS})
        tmp.replace(output)
    report = {
        "generated_at": now(), "status": state, "rows": count, "pages": statuses,
        "exam_counts": dict(exams), "answer_status_counts": dict(answers),
        "quality_flags": dict(flags), "last_run": last_run, 'csv_updated': updated,
        "coverage_note": "Queue exhaustion must be compared with the saved sitemap/index manifests; unresolved source keys remain provisional.",
        "failed_pages": [dict(r) for r in store.db.execute("SELECT url,error FROM pages WHERE status='failed' ORDER BY url")],
    }
    atomic_json(output.with_suffix(".report.json"), report)
    return report


def run(args):
    state = args.state.resolve()
    state.mkdir(parents=True, exist_ok=True)
    store = Store(state / "crawl.sqlite3")
    seeds = [canonical(s) for s in args.seed]
    if any(s is None for s in seeds):
        raise ValueError("Every seed must be a public questions.examside.com /past-years/ URL")
    config = {"seeds": seeds, "exams": sorted(args.exam)}
    previous = store.db.execute("SELECT value FROM metadata WHERE key='scope'").fetchone()
    if previous and json.loads(previous[0]) != config:
        raise ValueError("This state directory belongs to a different scope. Use a separate --state directory.")
    store.db.execute("INSERT OR REPLACE INTO metadata VALUES ('scope',?)", (dumps(config),))
    if args.retry_failed:
        store.db.execute("UPDATE pages SET status='pending', error=NULL WHERE status='failed'")
    for url in seeds or [BASE + "/"]:
        store.enqueue(url, route_context(url))
    store.db.commit()
    fetcher = Fetcher(state / "cache", delay=args.delay, attempts=args.attempts, timeout=args.timeout)
    processed = 0
    run_info = {"started_at": now(), "scope": config, "blocked": False}
    interrupted = False
    try:
        (state / "robots.txt").write_text(fetcher.load_robots(), encoding="utf-8")
        while args.max_pages is None or processed < args.max_pages:
            page = store.db.execute("SELECT * FROM pages WHERE status='pending' ORDER BY rowid LIMIT 1").fetchone()
            if page is None:
                break
            url = page["url"]
            try:
                body = fetcher.get(url)
                rows, links, diag = parse_page(body, url, json.loads(page["context"]))
                for target, context in links.items():
                    if allowed(target, context, seeds, args.exam):
                        store.enqueue(target, context)
                if (diag["detail"] and not rows) or diag["cards"] != len(rows):
                    raise ValueError("Unrecognized question layout; raw HTML cached, no silent success: " + dumps(diag))
                for row in rows:
                    store.add(row)
                broken = [row["record_id"] for row in rows
                          if {"missing_question", "missing_options"} & set(row["quality_flags_json"])]
                if broken:
                    raise ValueError("Structurally incomplete questions retained with quality flags: " + dumps(broken))
                store.db.execute("UPDATE pages SET status='done',error=NULL,diagnostics=?,updated=? WHERE url=?", (dumps(diag), now(), url))
                LOG.info("page=%d rows=%d pending=%d %s", processed + 1, len(rows), store.status().get("pending", 0), url)
            except Blocked:
                raise
            except (error.URLError, ValueError, etree.LxmlError, OSError) as exc:
                store.db.execute("UPDATE pages SET status='failed',error=?,updated=? WHERE url=?", (str(exc), now(), url))
                LOG.error("FAILED %s: %s", url, exc)
            store.db.commit()
            processed += 1
            if processed % args.checkpoint_every == 0:
                export(store, args.output)
    except Blocked as exc:
        run_info.update(blocked=True, error=str(exc))
        LOG.error("STOPPED: %s", exc)
    except (error.URLError, OSError) as exc:
        run_info.update(blocked=True, error=str(exc))
        LOG.error("NETWORK FAILURE: %s", exc)
    except KeyboardInterrupt:
        interrupted = True
        LOG.warning("Interrupted. Committed pages are saved; repeat the command to resume.")
    finally:
        run_info.update(finished_at=now(), processed_pages=processed, interrupted=interrupted)
        store.db.execute("INSERT OR REPLACE INTO metadata VALUES ('last_run',?)", (dumps(run_info),))
        store.db.commit()
        report = export(store, args.output)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        store.db.close()
    return 130 if interrupted else 2 if report["status"] in ("empty", "partial", "blocked") or report["pages"].get("failed") else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", nargs="?", choices=("crawl", "export", "status", "parse-file"), default="crawl")
    parser.add_argument("--seed", action="append", default=[], help="Repeat for specific chapter/paper roots; default discovers all exams")
    parser.add_argument("--exam", action="append", default=[], help="Exact exam URL slug, e.g. jee-main, neet, gate-cse; repeatable")
    parser.add_argument("--output", type=Path, default=ROOT / "data/examside_questions.csv")
    parser.add_argument("--state", type=Path, default=ROOT / "work/examside/all", help="Persistent queue, cache and checkpoint directory")
    parser.add_argument("--max-pages", type=int, help="Per-run page budget; omit for entire queue")
    parser.add_argument("--delay", type=float, default=1.5, help="Minimum seconds between HTTP requests (at least 1)")
    parser.add_argument("--attempts", type=int, default=4)
    parser.add_argument("--timeout", type=float, default=40)
    parser.add_argument("--checkpoint-every", type=int, default=20)
    parser.add_argument("--retry-failed", action="store_true")
    parser.add_argument("--html", type=Path, help="Saved HTML to inspect with parse-file")
    parser.add_argument("--url", help="Original URL of saved HTML")
    args = parser.parse_args(argv)
    if args.delay < 1 or args.attempts < 1 or args.timeout <= 0 or args.checkpoint_every < 1 or (args.max_pages is not None and args.max_pages < 1):
        parser.error("Use delay >= 1 and positive attempts, timeout, checkpoint-every and max-pages")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if args.command == "parse-file":
        if not args.html or not args.url or not canonical(args.url):
            parser.error("parse-file needs --html and a valid --url")
        rows, links, diagnostics = parse_page(args.html.read_bytes(), args.url)
        print(json.dumps({"rows": rows, "links": links, "diagnostics": diagnostics}, ensure_ascii=False, indent=2))
        return 0 if rows else 2
    if args.command in ("status", "export"):
        dbpath = args.state / "crawl.sqlite3"
        if not dbpath.exists():
            parser.error("No checkpoint exists at " + str(dbpath))
        store = Store(dbpath)
        if args.command == "export":
            report = export(store, args.output)
        else:
            report = {"pages": store.status(), "questions": store.db.execute("SELECT COUNT(*) FROM questions").fetchone()[0],
                      "last_run": [dict(r) for r in store.db.execute("SELECT * FROM metadata WHERE key IN ('last_run','scope')")]}
        print(json.dumps(report, ensure_ascii=False, indent=2))
        store.db.close()
        return 0
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
