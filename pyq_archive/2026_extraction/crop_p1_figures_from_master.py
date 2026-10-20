#!/usr/bin/env python3
"""Crop JEE Advanced 2026 Paper 1 diagrams using only reviewed bbox data from questions.csv.

This program NEVER extracts or edits question text. Crop regions are pixel coordinates
of 1.6x PyMuPDF renderings, reviewed against the GitHub Actions artifact.
It writes images into the existing flat 2026_extraction folder, then updates only
figure metadata and paper progress. A second independent QA pass is still required.
"""
import argparse
import csv
import io
from pathlib import Path
import re

import fitz
from PIL import Image

HERE = Path(__file__).resolve().parent
MASTER = HERE / "questions.csv"
TRACKER = HERE / "papers.csv"
PAPER_ID = "JEEADV-2026-P1"
EXPECTED = 20

def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)

def write_csv(path, fields, records):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pdf", type=Path, required=True)
    args = parser.parse_args()
    if not args.pdf.is_file():
        parser.error("Missing local temporary source PDF")
    qfields, questions = read_csv(MASTER)
    pfields, papers = read_csv(TRACKER)
    assert len([r for r in questions if r["paper_id"] == PAPER_ID]) == 48
    assert all(r["question_text"] for r in questions if r["paper_id"] == PAPER_ID)
    todo = [r for r in questions if r["paper_id"] == PAPER_ID and r["figure_crop_bbox"]]
    assert len(todo) == EXPECTED, f"Expected {EXPECTED} reviewed crops, found {len(todo)}"
    doc = fitz.open(args.pdf)
    assert len(doc) == 34, f"Unexpected page count: {len(doc)}"
    written = []
    try:
        for row in todo:
            name = row["figure_file_name"]
            if not re.fullmatch(r"jee_advanced_2026_p1_[pc][0-9]{2}_fig01\.png", name):
                raise ValueError(f"Unsafe or unexpected crop filename: {name}")
            dest = HERE / name
            if dest.exists():
                raise FileExistsError(f"Refusing to overwrite: {dest}")
            page_no = int(row["figure_page"])
            if page_no != int(row["source_pdf_page"]):
                raise ValueError(f"Page mismatch for {row['question_id']}")
            box = tuple(int(v) for v in row["figure_crop_bbox"].split(","))
            if len(box) != 4:
                raise ValueError(f"Bad bbox: {box}")
            page = doc[page_no - 1]
            pix = page.get_pixmap(matrix=fitz.Matrix(1.6, 1.6), alpha=False)
            image = Image.open(io.BytesIO(pix.tobytes("png")))
            x0, y0, x1, y1 = box
            if not (0 <= x0 < x1 <= image.width and 0 <= y0 < y1 <= image.height):
                raise ValueError(f"Out-of-bounds crop {row['question_id']}: {box}")
            cropped = image.crop(box)
            if cropped.width < 80 or cropped.height < 80:
                raise ValueError(f"Too-small crop for {row['question_id']}")
            cropped.save(dest, optimize=True)
            written.append(dest)
            row["figure_status"] = "cropped_pending_independent_second_pass"
            row["figure_review_status"] = "visual_contact_sheet_preview_passed"
            row["extraction_issue"] = ""
        pilot = next(r for r in papers if r["paper_id"] == PAPER_ID)
        pilot["full_text_extracted"] = "48"
        pilot["figures_cropped"] = str(len(written))
        pilot["status"] = "all_48_transcribed_20_figures_cropped_second_pass_pending"
        write_csv(MASTER, qfields, questions)
        write_csv(TRACKER, pfields, papers)
        print(f"Cropped {len(written)} figures; transcribed 48 questions; QA pending")
    except Exception:
        for dest in written:
            dest.unlink(missing_ok=True)
        raise
    finally:
        doc.close()

if __name__ == "__main__":
    main()
