"""
Repair and quality-check text extracted from textbook PDFs.

Some NCERT PDFs (e.g. Physics Class 11 Gravitation) embed fonts whose letters are stored as private-use
symbol codes (U+F020–U+F0FF, i.e. ASCII + 0xF000). pypdf returns them as-is, so a heading like
"7.1 INTRODUCTION" comes out as unreadable symbols. Shifting them back recovers the text exactly.

Every pipeline that reads a textbook PDF should call ``repair_pdf_text`` on each page and refuse to store
chunks when ``text_quality`` says the result is still not readable.
"""

import re
from typing import Dict, List, Tuple

SYMBOL_FONT = re.compile("[\uf020-\uf0ff]")
# parts of tall brackets and braces in equations, drawn from symbol fonts (F000-F01F; Adobe Symbol F8E5-F8FE)
BRACKET_PIECES = re.compile("[\uf000-\uf01f\uf8e5-\uf8fe]")
# anything a reader cannot use: other private-use code points and the replacement character
UNREADABLE = re.compile("[\ue000-\uf8ff\ufffd]")
MAX_UNREADABLE_RATIO = 0.02      # whole chapter
PAGE_UNREADABLE_RATIO = 0.20     # a page above this is listed as a bad page
MIN_PAGE_CHARS = 200             # a page with less text is probably a scanned image or a full-page figure


def _unshift(code: int) -> str:
    # 0x80–0x9F in these fonts are Windows-1252 punctuation (’ “ ” – …)
    return bytes([code]).decode("cp1252", errors="replace") if 0x80 <= code <= 0x9F else chr(code)


def repair_pdf_text(text: str) -> Tuple[str, int]:
    """Returns (repaired text, number of characters repaired). Bracket pieces (U+F000–F01F) are dropped."""
    text = BRACKET_PIECES.sub("", text or "")
    n = len(SYMBOL_FONT.findall(text))
    if not n:
        return text, 0
    return SYMBOL_FONT.sub(lambda m: _unshift(ord(m.group(0)) - 0xF000), text), n


def repair_pages(pages: List[str]) -> Tuple[List[str], int]:
    out, total = [], 0
    for p in pages:
        fixed, n = repair_pdf_text(p)
        out.append(fixed)
        total += n
    return out, total


def text_quality(pages: List[str]) -> Dict:
    """Readability of already-repaired pages. ``ok`` is False when the chapter should not be chunked or used."""
    chars = sum(len(p) for p in pages)
    bad = sum(len(UNREADABLE.findall(p)) for p in pages)
    bad_pages = [i + 1 for i, p in enumerate(pages) if p and len(UNREADABLE.findall(p)) / len(p) > PAGE_UNREADABLE_RATIO]
    empty_pages = [i + 1 for i, p in enumerate(pages) if len((p or "").strip()) < MIN_PAGE_CHARS]
    ratio = bad / chars if chars else 1.0
    problems = []
    if not chars:
        problems.append("the PDF has no extractable text")
    elif ratio > MAX_UNREADABLE_RATIO:
        problems.append(f"{ratio:.0%} of the text is unreadable (pages {bad_pages})")
    elif bad_pages:
        problems.append(f"pages {bad_pages} are mostly unreadable")
    return {"ok": not problems, "chars": chars, "unreadable_ratio": round(ratio, 4), "bad_pages": bad_pages,
            "empty_pages": empty_pages, "problems": problems}


def _page_chars(page) -> Tuple[list, int]:
    """([(ch, x0, top, x1, bottom, size, space_before)], symbol-font chars repaired) for the visible characters of
    a pdfium page, top-down coordinates. space_before: the PDF (or pdfium) put a space right before this character.
    Symbol-font codes are repaired here, before the space test, because their space is U+F020, not " "."""
    import pypdfium2.raw as pdfium_c
    height = page.get_height()
    tp = page.get_textpage()
    out, space, repaired = [], False, 0
    try:
        for k in range(tp.count_chars()):
            code = pdfium_c.FPDFText_GetUnicode(tp.raw, k)
            if 0xF000 <= code < 0xF020 or 0xF8E5 <= code <= 0xF8FE:   # pieces of tall brackets/braces, not text
                continue
            if 0xF020 <= code <= 0xF0FF:
                ch, repaired = _unshift(code - 0xF000), repaired + 1
            else:
                ch = chr(code)
            if not ch.strip():
                space = True
                continue
            # the font's box, not the ink: "y", "." and "T" share one line, and letters of fonts with narrow ink
            # boxes (the Gravitation symbol font) do not look like separate words
            x0, y0, x1, y1 = tp.get_charbox(k, loose=True)
            size = pdfium_c.FPDFText_GetFontSize(tp.raw, k)
            if not size or size < 4:   # some PDFs set size 1 and scale the text matrix (Gravitation)
                size = y1 - y0
            out.append((ch, x0, height - y1, x1, height - y0, size, space))
            space = False
    finally:
        tp.close()
    return out, repaired


def _covers(ln, x: float) -> bool:
    return any(c[1] - 1 <= x <= c[3] + 1 for c in ln["chars"])


def _gutter(lines, width: float):
    """x of the empty vertical strip between two text columns, or None for a single-column page.
    Counts, for each x between 20% and 80% of the page width, how many text lines have a character over it: the
    gutter is the widest run that (almost) no line crosses, with text on both sides of it. That covers physics
    two-column pages (gap near the middle) and biology side columns (contents box at ~25% of the width)."""
    if sum(len(ln["chars"]) for ln in lines) < 200 or len(lines) < 10:
        return None
    w = int(width)
    cover = [0] * (w + 2)
    for ln in lines:
        hit = set()
        for c in ln["chars"]:
            hit.update(range(max(0, int(c[1])), min(w + 1, int(c[3]) + 1)))
        for x in hit:
            cover[x] += 1
    tol = max(1, len(lines) * 0.08)   # full-width headings, captions and page headers may cross it
    best, start = (0, None), None
    for x in range(int(w * 0.2), int(w * 0.8) + 1):
        if cover[x] <= tol:
            start = x if start is None else start
            if x - start + 1 > best[0]:
                best = (x - start + 1, (start + x) / 2)
        else:
            start = None
    if best[0] < 5:
        return None
    g = best[1]
    # real columns: lines with text that stops before the gap, and lines with text that starts after a break at it.
    # (a ragged right edge of single-column text also leaves an "empty" strip, but nothing starts after it)
    left = right = 0
    for ln in lines:
        cs = ln["chars"]
        i = next((k for k, c in enumerate(cs) if c[1] >= g), None)
        broken = i is None or i == 0 or cs[i][1] - cs[i - 1][3] >= max(8, cs[i][5] or 10)
        if broken and (i if i is not None else len(cs)) >= 3:
            left += 1
        if i is not None and broken and len(cs) - i >= 3:
            right += 1
    return g if left >= 3 and right >= 3 else None


def _text(cs) -> str:
    """Characters of one line, left to right, with the PDF's spaces (plus a space for a clear gap)."""
    out, prev = [], None
    for c in cs:
        if prev is not None and (c[6] or c[1] - prev[3] > 0.33 * (c[5] or 10)):
            out.append(" ")
        out.append(c[0])
        prev = c
    return "".join(out)


def _lines(chars):
    """Group characters into lines by vertical overlap (the best-overlapping recent line wins), so a bold "3.4"
    and its title in another font (different line boxes) stay on one line, while a subscript below does not."""
    lines = []
    for c in sorted(chars, key=lambda c: ((c[2] + c[4]) / 2, c[1])):
        best, best_ratio = None, 0.5
        for ln in lines[-4:]:
            top, bot = ln["core"]
            ratio = (min(bot, c[4]) - max(top, c[2])) / max(0.1, min(bot - top, c[4] - c[2]))
            if ratio >= best_ratio:
                best, best_ratio = ln, ratio
        if best is not None:
            best["chars"].append(c)
        else:
            lines.append({"core": (c[2], c[4]), "chars": [c]})
    lines.sort(key=lambda ln: min(c[2] for c in ln["chars"]))
    return [{"top": min(c[2] for c in ln["chars"]), "chars": sorted(ln["chars"], key=lambda c: c[1])} for ln in lines]


def _split(line, g: float):
    """(left chars, right chars, is_full_width) for one line on a two-column page. A line is full width only when
    its text runs across the column gap without a break (a heading or caption); a sidebar line and a body line
    that merely touch the gap at the same height are two separate lines."""
    cs = line["chars"]
    if cs[-1][3] <= g + 2 or cs[0][1] >= g - 2:   # the whole line is in one column ("3.4 ADDITION AND…")
        return (cs, [], False) if cs[-1][3] <= g + 2 else ([], cs, False)
    # a column break is at least a font size wide; a word space is a third of that
    gaps = [(b[1] - a[3], (a[3] + b[1]) / 2) for a, b in zip(cs, cs[1:])
            if b[1] - a[3] >= max(8, b[5] or 10) and a[3] <= g + 15 and b[1] >= g - 15]
    if gaps:
        cut = min(gaps, key=lambda x: abs(x[1] - g))[1]
        return [c for c in cs if c[3] <= cut], [c for c in cs if c[3] > cut], False
    if any(c[1] < g < c[3] for c in cs) and cs[0][1] < g < cs[-1][3]:
        return [], [], True
    return [c for c in cs if (c[1] + c[3]) / 2 < g], [c for c in cs if (c[1] + c[3]) / 2 >= g], False


def _layout_text(chars, width: float, fallback_gutter: float = None) -> str:
    """Reading order for NCERT layouts: left column, then right column; a full-width line (heading, wide figure
    caption, page header) ends the column pair above it. Single-column pages read top to bottom as usual.
    fallback_gutter: the chapter's usual column gap, used on a page where no gap stands out (a big figure, a side
    box) as long as hardly any line of this page runs across it."""
    rough = _lines(chars)
    g = _gutter(rough, width)
    if g is None and fallback_gutter and len(rough) >= 10 and \
            sum(_covers(ln, fallback_gutter) for ln in rough) <= 0.25 * len(rough):
        g = fallback_gutter
    if g is None:
        return "\n".join(_text(ln["chars"]) for ln in rough)
    left, right, full = [], [], []
    for ln in rough:
        lc, rc, is_full = _split(ln, g)
        if is_full:
            full.append(ln)
        left += lc
        right += rc
    # regroup inside each column: lines of the two columns at almost the same height must not borrow characters
    left, right = _lines(left), _lines(right)
    out, lo = [], float("-inf")
    for hi, ln in [(f["top"], f) for f in full] + [(float("inf"), None)]:
        out += [_text(x["chars"]) for x in left if lo <= x["top"] < hi]
        out += [_text(x["chars"]) for x in right if lo <= x["top"] < hi]
        if ln is not None:
            out.append(_text(ln["chars"]))
        lo = hi
    return "\n".join(out)


def _page_text(page, fallback_gutter: float = None) -> str:
    chars, _ = _page_chars(page)
    return _layout_text(chars, page.get_width(), fallback_gutter)


def extract_pages(pdf_bytes: bytes) -> Tuple[List[str], int]:
    """Column-aware, repaired text per page. Returns (pages, symbol-font characters repaired).
    pypdf reads some two-column pages right column first (Work, Energy and Power: '5.3 WORK' before
    '5.2 NOTIONS OF WORK…'), which files text under the wrong topic."""
    import statistics
    import pypdfium2
    doc = pypdfium2.PdfDocument(pdf_bytes)
    try:
        pages = [(_page_chars(doc[i]), doc[i].get_width()) for i in range(len(doc))]
    finally:
        doc.close()
    found = [g for g in (_gutter(_lines(cs), w) for (cs, _), w in pages) if g]
    usual = statistics.median(found) if len(found) >= 3 else None
    texts = [_layout_text(cs, w, usual) for (cs, _), w in pages]
    texts, extra = repair_pages(texts)
    return texts, sum(n for (_, n), _ in pages) + extra


class PdfTextQualityError(RuntimeError):
    """Raised instead of storing chunks built from unreadable text."""

    def __init__(self, quality: Dict, source: str = ""):
        self.quality = quality
        super().__init__(f"Textbook text is not readable{f' ({source})' if source else ''}: " + "; ".join(quality["problems"]))
