#!/usr/bin/env python3
"""Prepare a review-only NCERT chapter 5 source pack. No LLM, DB, or notes.

Input original PDF stays outside Git. Full textbook text, crops, and page
previews go to a temporary output directory (e.g. private GitHub artifact).
Text is raw PDF extraction, NOT a verified transcription. In particular, the
PDF text layer can omit Lewis structures, tables, fractions and math symbols.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import fitz

BASE = Path(__file__).resolve().parent
HEAD = re.compile(r"^\s*(5\.(?:[1-7])(?:\.\d{1,2})?)(?:[ \t]+|$)([^\n]{0,110})")
REF = re.compile(r"\b(Fig\.?|Figure|Table)\s*(5\.\d{1,2})\b", re.I)
CAP = re.compile(r"^\s*(Fig\.?|Figure|Table)\s*(5\.\d{1,2})(?!\d)\b\s*[:.\-]?\s*(.{0,135})", re.I)
FILE_PDF = 24 * 1024 * 1024  # stop unexpectedly oversized downloads


def download(url: str, dest: Path) -> None:
    import requests
    headers = {"User-Agent": "Mozilla/5.0 (compatible; SadhanaPath-textbook-review/1.0)",
               "Accept": "application/pdf,*/*"}
    errors = []
    for retry in range(3):
        try:
            r = requests.get(url, headers=headers, timeout=(15, 90), stream=True)
            r.raise_for_status()
            with dest.open('wb') as f:
                size = 0
                for b in r.iter_content(1 << 17):
                    size += len(b)
                    if size > FILE_PDF:
                        raise ValueError('unexpectedly large chapter PDF')
                    f.write(b)
            with dest.open('rb') as f:
                if f.read(5) != b'%PDF-':
                    raise ValueError('download is HTML or another non-PDF file')
            return
        except Exception as e:
            dest.unlink(missing_ok=True)
            errors.append(f'{type(e).__name__}: {e}')
    raise RuntimeError('NCERT PDF download failed after three attempts: ' + ' | '.join(errors))


def block_data(page: fitz.Page) -> list[dict]:
    data = page.get_text('dict')
    result = []
    for b in data['blocks']:
        if b.get('type') != 0:
            continue
        lines = []
        for line in b['lines']:
            value = ''.join(s.get('text', '') for s in line['spans']).strip()
            if value:
                bbox = [round(v, 2) for v in line['bbox']]
                lines.append({'text': value, 'bbox': bbox,
                              'font_size': max((s['size'] for s in line['spans']), default=0)})
        if lines:
            result.append({'bbox': [round(v, 2) for v in b['bbox']], 'lines': lines})
    return result


def order_blocks(blocks: list[dict], width: float) -> tuple[list[dict], dict]:
    """Estimate left-column then right-column reading order; flag uncertainty.

    Raw positioned text stays in pages.json even when this estimate is wrong.
    Two-column pages with full-width blocks require human page-preview review.
    """
    # PyMuPDF may group lines from both columns into one text block.
    # Split into individual positioned lines before ordering.
    lines = [{'bbox': ln['bbox'], 'lines': [ln]} for b in blocks for ln in b['lines']]
    left = [b for b in lines if b['bbox'][0] < width * 0.46]
    right = [b for b in lines if b['bbox'][0] >= width * 0.46]
    two = len(left) >= 3 and len(right) >= 2
    def sort(bs):
        return sorted(bs, key=lambda b: (b['bbox'][1], b['bbox'][0]))
    if two:
        # Do not silently reorder wide items; mark them for human checking.
        wide = [b for b in lines if b['bbox'][2] - b['bbox'][0] > width * .64]
        result = sort(left) + sort(right)
    else:
        wide = []
        result = sort(lines)
    original = [b['bbox'] for b in lines]
    chosen = [b['bbox'] for b in result]
    return result, {'two_columns_detected': two,
                    'wide_blocks_on_two_column_page': len(wide),
                    'reading_order_changed': original != chosen,
                    'needs_reading_order_review': bool(two) or bool(wide)}


def pages_from_pdf(doc: fitz.Document, output: Path) -> list[dict]:
    pages = []
    previews = output / 'previews'
    previews.mkdir(exist_ok=True, parents=True)
    for i, page in enumerate(doc):
        blocks = block_data(page)
        ordered, order = order_blocks(blocks, page.rect.width)
        text = '\n'.join(line['text'] for b in ordered for line in b['lines'])
        all_lines = [line for b in blocks for line in b['lines']]
        # Preview every source page: confirms what the text layer actually missed.
        preview = previews / f'page_{i+1:02d}.png'
        page.get_pixmap(matrix=fitz.Matrix(1.2, 1.2), alpha=False).save(str(preview))
        pages.append({'page': i + 1, 'width': page.rect.width, 'height': page.rect.height,
                      'text': text, 'native_text': page.get_text('text', sort=False),
                      'blocks': blocks, 'lines': all_lines, 'order': order,
                      'source_preview': str(preview.relative_to(output)),
                      'raw_characters': len(text),
                      'flags': (['text-layer-short'] if len(text.strip()) < 140 else []) +
                               (['reading-order-review'] if order['needs_reading_order_review'] else [])})
    return pages


def locate_headings(pages: list[dict], expected: list[str]) -> tuple[list[dict], list[str]]:
    heads = []
    for page in pages:
        reading_order, _ = order_blocks(page['blocks'], page['width'])
        for b in reading_order:
            for line in b['lines']:
                m = HEAD.match(line['text'])
                if not m: continue
                number, trailing = m.groups()
                if len(trailing) > 110: continue
                # Require a plausible chapter heading rather than a math equation.
                if trailing and not re.search('[A-Za-z]', trailing): continue
                heads.append({'number': number, 'title_fragment': trailing.strip(),
                              'page': page['page'], 'bbox': line['bbox']})
    # Heading candidates already follow estimated left-column-first reading order.
    present = {h['number'] for h in heads}
    missing = [n for n in expected if n not in present]
    return heads, missing


def chunk_pages(pages: list[dict], heads: list[dict], max_chars: int = 2500) -> list[dict]:
    """Conservative section-bounded chunks, no claim of lossless structured formulas.

    Heading cut points are line-based. If heading detection is ambiguous, flag it
    instead of inventing a taxonomy. Text copied only from the PDF text layer.
    """
    top_heads = sorted({h['number'] for h in heads if h['number'].count('.') == 1}, key=lambda n: list(map(int, n.split('.'))))
    chunks = []
    current_section, current_sub = 'intro', None
    # Render selected text blocks line-by-line so every text line is retained.
    sections_seen = []
    for p in pages:
        order, _ = order_blocks(p['blocks'], p['width'])
        for b in order:
            for line in b['lines']:
                m = HEAD.match(line['text'])
                if m:
                    found = m.group(1)
                    if found.count('.') == 1 and found in top_heads:
                        current_section, current_sub = found, None
                        sections_seen.append(found)
                    elif found.count('.') == 2 and found.split('.')[0] == '5':
                        # Some numbered examples can look like subheads. Keep provisional.
                        current_sub = found
                if not chunks or chunks[-1]['section'] != current_section or chunks[-1]['subsection'] != current_sub or chunks[-1]['page_end'] != p['page']:
                    chunks.append({'section': current_section, 'subsection': current_sub,
                                   'page_start': p['page'], 'page_end': p['page'],
                                   'text_lines': [], 'page_line_positions': []})
                chunks[-1]['text_lines'].append(line['text'])
                chunks[-1]['page_line_positions'].append({'page': p['page'], 'bbox': line['bbox']})
    output = []
    for seg in chunks:
        lines = seg.pop('text_lines'); positions = seg.pop('page_line_positions')
        part, part_pos, length = [], [], 0
        def flush():
            if not part: return
            content = '\n'.join(part)
            refs = sorted({f'{m.group(1).lower().rstrip(".")} {m.group(2)}' for m in REF.finditer(content)})
            output.append({**seg, 'part': 0, 'text': content, 'char_count': len(content),
                           'source_positions': list(part_pos), 'references': refs,
                           'verification': 'needs_source_review',
                           'warnings': ['chemical_diagrams_and_formulas_require_visual_review']})
        for line, pos in zip(lines, positions):
            if part and length + len(line) + 1 > max_chars:
                flush(); part.clear(); part_pos.clear(); length = 0
            part.append(line); part_pos.append(pos); length += len(line) + 1
        flush()
    counters = Counter()
    for i, c in enumerate(output, 1):
        counters[(c['section'], c['subsection'])] += 1
        c['id'] = f'chem11-05-source-{i:04d}'
        c['part'] = counters[(c['section'], c['subsection'])]
        c['source_page_span'] = [c['page_start'], c['page_end']]
    return output


def figure_candidates(doc: fitz.Document, pages: list[dict], out: Path, kind: str = 'all') -> list[dict]:
    """Initial conservative rectangles, explicitly NOT approved textbook crops.

    Fig. captions are usually below pictures; table titles may be above or below.
    The suggested areas are intentionally generous and need coordinate review.
    """
    dest = out / 'candidate_crops'
    dest.mkdir(exist_ok=True, parents=True)
    candidates = []
    seen = set()
    for p in pages:
        w, h = p['width'], p['height']
        for line in p['lines']:
            text = line['text'].strip()
            m = CAP.match(text)
            if not m: continue
            family = 'table' if m.group(1).lower() == 'table' else 'figure'
            if kind != 'all' and kind != family: continue
            number = m.group(2)
            id_ = (family, number)
            # An in-paragraph mention like "Fig. 4.3 shows ..." is not a caption.
            if len(text) > 135 or id_ in seen: continue
            # Collect likely caption. We still flag this for reviewer verification.
            bbox = line['bbox']; cy = bbox[1]
            left_column = bbox[0] < w * .48
            right_column = bbox[0] >= w * .48
            x0 = 24 if left_column else w * .49
            x1 = w * .51 if left_column else w - 24
            spans_columns = bbox[2] - bbox[0] >= w * 0.42 or (bbox[0] < w * .4 and bbox[2] > w * .6)
            if not p['order']['two_columns_detected'] or spans_columns:
                x0, x1 = 24, w - 24
            # A 200-point rectangular candidate above caption; table region below.
            if family == 'figure':
                y0, y1 = max(20, cy - 230), min(h - 20, bbox[3] + 8)
            else:
                y0, y1 = max(20, cy - 25), min(h - 20, cy + 245)
            if y1 <= y0 or x1 <= x0: continue
            rect = fitz.Rect(x0, y0, x1, y1)
            target = dest / f'{family}_5_{number.split(".")[1]}_page_{p["page"]:02d}.png'
            doc[p['page'] - 1].get_pixmap(matrix=fitz.Matrix(2, 2), clip=rect, alpha=False).save(str(target))
            candidates.append({'label': f'{"Fig." if family=="figure" else "Table"} {number}',
                               'kind': family, 'page': p['page'], 'caption_text_layer': text,
                               'caption_bbox': bbox, 'suggested_crop_bbox': [round(z,2) for z in rect],
                               'candidate_png': str(target.relative_to(out)),
                               'approved': False,
                               'review': 'check entire drawing/table, all labels, adjacent text, caption placement; recrop manually'})
            seen.add(id_)
    return candidates


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pdf', type=Path, help='Original NCERT chapter PDF already downloaded')
    ap.add_argument('--url', help='Download official NCERT chapter PDF (only for runner with network)')
    ap.add_argument('--out', type=Path, required=True, help='Temporary untracked output directory')
    ap.add_argument('--config', type=Path, default=BASE / 'config' / 'chem11_ch5.json')
    args = ap.parse_args()
    if (args.pdf is None) == (args.url is None):
        ap.error('choose exactly one of --pdf or --url')
    cfg = json.loads(args.config.read_text(encoding='utf-8'))
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    original = args.pdf
    temporary = None
    if args.url:
        temporary = out / '_temporary_source.pdf'
        download(args.url, temporary)
        original = temporary
    try:
        with original.open('rb') as f:
            if f.read(5) != b'%PDF-': raise ValueError('source is not a PDF')
        sha = hashlib.sha256(original.read_bytes()).hexdigest()
        with fitz.open(str(original)) as doc:
            pages = pages_from_pdf(doc, out)
            heads, missing = locate_headings(pages, cfg['expected_sections'])
            chunks = chunk_pages(pages, heads)
            figures = figure_candidates(doc, pages, out)
        (out / 'pages.json').write_text(json.dumps(pages, indent=2, ensure_ascii=False), encoding='utf-8')
        (out / 'chunks.json').write_text(json.dumps(chunks, indent=2, ensure_ascii=False), encoding='utf-8')
        (out / 'heading_candidates.json').write_text(json.dumps(heads, indent=2, ensure_ascii=False), encoding='utf-8')
        (out / 'figure_candidates.json').write_text(json.dumps(figures, indent=2, ensure_ascii=False), encoding='utf-8')
        manifest = {**cfg, 'sha256': sha, 'page_count': len(pages), 'chunk_count': len(chunks),
                    'candidate_count': len(figures), 'missing_expected_sections': missing,
                    'validation': 'REVIEW REQUIRED: PDF text and crops are unverified',
                    'supabase_writes': 0, 'notes_generated': False, 'figure_tools_generated': False}
        (out / 'manifest.json').write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding='utf-8')
        report = ['# Chemistry 11 Chapter 5 — Source-preparation QA (NOT publication-approved)', '',
                  f'- Source: {cfg["textbook_url"]}', f'- PDF SHA-256: `{sha}`',
                  f'- Pages: {len(pages)} (expected {cfg["expected_pdf_pages"]})',
                  f'- Candidate section headings: {len(heads)}', f'- Raw text chunks: {len(chunks)}',
                  f'- Unapproved figure/table crop candidates: {len(figures)}',
                  f'- Missing top-level sections: {", ".join(missing) if missing else "none detected"}', '',
                  '## Mandatory human review',
                  '1. Check each page preview for column order and missing mathematical/chemical symbols.',
                  '2. Reconstruct Lewis structures, orbital/geometry figures and diagram-heavy tables FROM the page image; never invent bonds.',
                  '3. Verify every heading, subheading and chunk boundary; split all examples and exercises correctly.',
                  '4. Approve/recrop every figure and table manually; suggested rectangles are NOT reliable enough for publication.',
                  '5. Resolve ambiguous chemistry formulas, subscripts and charges before any Supabase import.', '']
        suspect = [p['page'] for p in pages if p['flags']]
        report.append(f'Pages flagged for text-layer/reading-order review: {suspect}')
        if len(pages) != cfg['expected_pdf_pages']:
            report.append('**BLOCKER:** The PDF page count differs from the audited chapter. Check the edition.')
        if missing: report.append('**BLOCKER:** Missing expected sections require manual mapping.')
        (out / 'QA_REPORT.md').write_text('\n'.join(report)+'\n', encoding='utf-8')
        print(f"SOURCE PREP: pages={len(pages)} chunks={len(chunks)} candidates={len(figures)} sha256={sha[:16]}...")
        print('RESULT: UNVERIFIED staging data. Review QA_REPORT.md before publishing or uploading.')
        return 0 if len(pages) == cfg['expected_pdf_pages'] and not missing else 2
    finally:
        if temporary: temporary.unlink(missing_ok=True)


if __name__ == '__main__':
    sys.exit(main())
