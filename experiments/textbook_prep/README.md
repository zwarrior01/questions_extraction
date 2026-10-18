# Git-based NCERT source preparation — Class 11 Chemistry 1, Unit 4

This prepares material for the coding agent **up to extraction / chunk candidates / image crops**. It does not create notes, SVG figure tools, curriculum records or Supabase writes. Raw NCERT transcription is **not verified merely because the script ran**.

## Where it runs

A private GitHub Actions runner obtains the official chapter PDF and saves the output as a **7-day review artifact**. The original PDF is temporary and is deleted by the script; it is **never committed to Git**. This repository's visibility must remain private before running the workflow, because generated outputs include copyright-protected text and images. Do not commit those artifacts to Git, either.

Action: `.github/workflows/chem11-ch4-source-prep.yml` (push to the feature branch, or manual dispatch once the workflow is on the default branch). On completion, open **Actions > Chemistry 11 Chapter 4 source prep > latest run > Artifacts > chem11-ch4-review**.

Manual run with a PDF already on a permitted processing machine:

```bash
pip install 'pymupdf>=1.24,<2' 'requests>=2.31,<3'
python experiments/textbook_prep/chem11_ch4.py --pdf /path/to/kech104.pdf --out /tmp/chem11-ch4-review
```

Networked run:

```bash
python experiments/textbook_prep/chem11_ch4.py --url https://ncert.nic.in/textbook/pdf/kech104.pdf --out /tmp/chem11-ch4-review
```

Run tests (synthetic PDF only, no NCERT source in Git):

```bash
python -m unittest discover -s experiments/textbook_prep -p 'test_*.py' -v
```

## Produced review artifacts (not automatically approved)

- `manifest.json` — chapter id, source URL, PDF SHA256, counts, QA status.
- `pages.json` — PDF text layer AND native text, exact line bounding boxes, column-order flags, preview locations.
- `heading_candidates.json` — detected headings/subheadings, bounding boxes, page references.
- `chunks.json` — provisional section/subsection and page/line positions, unverified text and reference tags.
- `figure_candidates.json` and `candidate_crops/*.png` — caption-matched rectangular candidates, **never approved automatically**.
- `previews/*.png` — all source pages for review, needed particularly for equations, orbital diagrams and Lewis structures.
- `QA_REPORT.md` — mandatory review checklist and identified blockers.

**Review gates**: original-page comparison and full text/order QA; fill or recrop missing visuals; verify table numbers and rows; resolve uncertain molecular geometry and notation; add final subtopic IDs/anchors; obtain coding-agent approval. Supabase import belongs to a later, separately approved phase.

The heuristic extractor deliberately does **not** promise high-fidelity chemistry equations or precise auto-crops. It provides a reproducible, inspectable staging package so the coding agent can correct those items using the original page previews.
