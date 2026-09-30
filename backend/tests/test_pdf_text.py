import pytest

from backend.services.pdf_text import (PdfTextQualityError, _layout_text, repair_pages, repair_pdf_text,
                                       text_quality)

CHAR_W, SPACE_W, LINE_H = 6.0, 3.0, 12.0   # a word space is about a third of the font size, as in real PDFs


def _chars(text: str, x: float, top: float, size: float = 10.0, char_h: float = LINE_H):
    """Synthetic pdfium characters for one line of text starting at x (spaces become space_before flags)."""
    out, space = [], False
    for ch in text:
        if ch == " ":
            space = True
            x += SPACE_W
            continue
        out.append((ch, x, top, x + CHAR_W - 0.5, top + char_h, size, space))
        space = False
        x += CHAR_W
    return out


def _column(prefix: str, x: float, top: float, n: int):
    return [c for i in range(n) for c in _chars(f"{prefix} line {i:02d}", x, top + i * LINE_H * 1.2)]


def _symbol_font(s: str) -> str:
    """How the Gravitation PDF stores text: every character shifted into the U+F0xx private-use range."""
    return "".join(chr(0xF000 + ord(c)) for c in s)


def test_repair_recovers_symbol_font_text():
    fixed, n = repair_pdf_text(_symbol_font("7.1 INTRODUCTION"))
    assert fixed == "7.1 INTRODUCTION"
    assert n == len("7.1 INTRODUCTION")


def test_repair_maps_windows_1252_punctuation():
    fixed, _ = repair_pdf_text(_symbol_font("7.2 Kepler") + chr(0xF092) + _symbol_font("s laws"))
    assert fixed == "7.2 Kepler’s laws"


def test_repair_drops_bracket_pieces():
    # tall-bracket parts from symbol fonts (Gravitation F001-F00A, Work, Energy and Power F8EB-F8F8) are not text
    fixed, _ = repair_pdf_text("K" + chr(0xF001) + " = m" + chr(0xF8EB) + chr(0xF8F6) + " v")
    assert fixed == "K = m v"


def test_repair_leaves_normal_text_alone():
    assert repair_pdf_text("2.1 INTRODUCTION") == ("2.1 INTRODUCTION", 0)
    assert repair_pdf_text(None) == ("", 0)


def test_quality_ok_after_repair():
    pages, n = repair_pages([_symbol_font("Motion is change in position. " * 20), "Plain page text. " * 20])
    q = text_quality(pages)
    assert n > 0 and q["ok"] and q["unreadable_ratio"] == 0


def test_quality_flags_unreadable_pages():
    good = "Readable text on this page. " * 20
    bad = "" * 400   # private-use codes the repair cannot map
    q = text_quality([good, bad, good])
    assert not q["ok"]
    assert q["bad_pages"] == [2]
    with pytest.raises(PdfTextQualityError, match="not readable"):
        raise PdfTextQualityError(q, "Gravitation")


def test_quality_lists_near_empty_pages_without_failing():
    q = text_quality(["Readable text on this page. " * 20, "Fig. 7.1"])
    assert q["ok"] and q["empty_pages"] == [2]


def test_two_columns_read_left_column_first():
    # pypdf read Work, Energy and Power page 3 right column first ("5.3 WORK" before "5.2 NOTIONS…")
    chars = _column("left", 70, 100, 20) + _column("right", 330, 100, 20)
    lines = _layout_text(chars, 600).splitlines()
    assert lines[0] == "left line 00" and lines[19] == "left line 19" and lines[20] == "right line 00"


def test_single_column_page_reads_top_to_bottom():
    # words of different lengths per line, like real prose, so no accidental empty strip lines up down the page
    words = ["motion", "is", "change", "in", "position", "of", "an", "object", "with", "time", "velocity", "rate"]
    text = [" ".join(words[(i + k) % len(words)] for k in range(14)) for i in range(25)]
    chars = [c for i, t in enumerate(text) for c in _chars(t, 70, 100 + i * 15)]
    assert _layout_text(chars, 600).splitlines() == text


def test_full_width_heading_ends_the_columns_above_it():
    chars = (_column("top-left", 70, 100, 10) + _column("top-right", 330, 100, 10)
             + _chars("2.4 A HEADING THAT RUNS RIGHT ACROSS BOTH OF THE COLUMNS ON THE PAGE", 70, 250)
             + _column("low-left", 70, 280, 10) + _column("low-right", 330, 280, 10))
    lines = _layout_text(chars, 600).splitlines()
    head = lines.index("2.4 A HEADING THAT RUNS RIGHT ACROSS BOTH OF THE COLUMNS ON THE PAGE")
    assert lines[head - 1] == "top-right line 09" and lines[head + 1] == "low-left line 00"


def test_heading_number_in_a_bold_font_stays_with_its_title():
    # "3.4" (taller line box) + "ADDITION AND SUBTRACTION OF" in the right column must stay one line
    chars = _column("left", 70, 100, 20) + _column("right", 330, 100, 20)
    chars += _chars("3.4", 330, 398, size=11, char_h=14) + _chars("ADDITION AND SUBTRACTION OF", 352, 400)
    assert "3.4 ADDITION AND SUBTRACTION OF" in _layout_text(chars, 600).splitlines()


def test_quality_fails_on_no_text():
    assert not text_quality(["", ""])["ok"]
