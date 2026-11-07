# NCERT Class 11 Physics — Chapter 8: Mechanical Properties of Solids

**Status: all 13 PDF pages manually transcribed and 52 mapped original-source chunks committed. This is a first pass, not a certified byte-for-byte or character-level fidelity check.** Do not ingest without QA.

- Original PDF **uploaded by user**: `keph201.pdf`, 13 pages (printed pages 167–179)
- Supabase chapter ID `dc50d588-a261-4d0e-a68c-5cff99b7cd20`
- Branch `chatgpt/manual-ncert-phys11-audit-20261106`; **not merged**
- All pages: `pages/page_001.md` through `pages/page_013.md`, original text and LaTeX by visual reading, left column then right
- **52 mapped chunks** (`chunk_index` 0–51), 11 files under `chunks/`; actual chunks live in the nested files and are indexed by `chunks.json`
- All 6 preexisting topic IDs and 24 preexisting subtopic IDs in `taxonomy.json`; mapped by content rather than by page or neighboring heading alone
- Original `backend/services/terra_textbook.py` read, not run; Supabase `topics`, `subtopics`, `textbook_pages`, `textbook_chunks_terra`, `textbook_figures` examined only in read-only mode
- **No Supabase writes, new taxonomy, OCR, Python, extraction scripts, model/embedding APIs, figure crops or merge**

## Count and printed numbering report

| Item | Count | Printed sequence / status |
|---|---:|---|
| PDF pages | 13 | 1–13, printed 167–179, all transcribed |
| Numbered figures | 11 | Fig. 8.1–8.11; no numbered gaps |
| Numbered tables | 4 | Table 8.1–8.4; no gaps |
| Numbered equation **occurrences** | 16 | Labels (8.1)–(8.8), (8.10)–(8.16), with (8.12) twice |
| Distinct printed equation numbers | 15 | **(8.9) missing, (8.12) duplicated** |
| Printed worked examples | 5 | 8.1–8.5, with entire printed question + worked answer in same chunk |
| Exercises | 16 | 8.1–8.16, question text only, unsolved |
| Summary points | 5 | 1–5 |
| Points to ponder | 8 | 1–8 |

Figures are inventoried in `figures.json` with approx 0–1000 full-page bounding boxes and original captions when present; Fig. 8.5 and exercise diagrams 8.9–8.11 do not carry full printed descriptive captions. **No crops** were created. All 24 existing subtopics have represented source material in the mapped chunks. No substantial passage without a matching existing subtopic was confidently identified; `proposals.json` retains empty proposals and no new taxonomy rows were created. Summary, points to ponder and exercises have **null topic/subtopic** in the passage chunks; `items.json` separately maps example and exercise subjects.

## Printed-numbering gaps and apparent book errors (preserved, not corrected)

1. **(8.9) is absent** between equations (8.8) and (8.10). **(8.12) appears twice**, once in shearing stress (§8.5.2), again in bulk modulus (§8.5.3). Neither was renumbered.
2. Original examples and shear modulus text reference **Table 9.1 / Table 9.2** when local data appear in **Table 8.1 / 8.2**. Original Example 8.3 references **Eq. (9.8)** where Young modulus Eq. (8.8) appears, and §8.5.2 also references **Eq. (9.4)**.
3. Example 8.4 (PDF page 6, printed 172): question gives shearing force **9.0 × 10⁴ N**, but an answer line prints **9.4 × 10⁴ N**; the next computed stress corresponds to the former. Both values kept.
4. Example 8.4 refers to **Fig. 8.6** for shearing lead block even though **Fig. 8.5** is the nearby lead-block drawing, and Fig. 8.6 is the beam. The applications prose on printed 175 refers to **Fig. 8.9** for pillars but the picture is **Fig. 8.8**. These were not silently corrected.
5. Table 8.1 uses the word **“strenghs”**; Table 8.4 prints **“oppoiste”**, and point 1 in Points to ponder prints **“celing”**. Original spellings preserved.
6. Source has some **2025–26** reprint footers amid **2026–27**; running header/footer omitted from transcriptions as requested.
7. **PDF page 13 / printed 179**, after exercise 8.16, contains the isolated fragment **“carry one quarter of the load.”** This was preserved as `chunk_index:51` with null topic/subtopic and a special note; it was *not* assigned to an exercise or supplied with guessed missing context. It may reflect a source editing/layout anomaly.

## Unreadable items and quality constraints

- No numbered exercise, equation, worked-example label or figure label was unreadable in the visual pass.
- Complete source prose, tables and formulas are represented to the best of manual visual reading. **Line-by-line checking against every source glyph (particularly Tables 8.1/8.4 and equations) is still pending**; this report is not a zero-error certification. Where a future review encounters illegible source text, use `[UNREADABLE]` and do not guess.
- Figures have approximate source-page positions, not pixel-verified bounds. No figures cropped.
- The `~2500-character` chunk target is used where possible; indivisible worked examples remain whole even if longer, and length validation is pending because no scripts were used.

## Repository structure

- `pages/page_001.md` ... `page_013.md` — page-level transcriptions
- `chunks/` — actual 52 source-text chunk objects in 11 JSON files
- `chunks.json` — metadata index that points to actual files (its `chunks:[]` is an intentionally empty index placeholder)
- `taxonomy.json`, `figures.json`, `items.json`, `proposals.json`, `pages.json` — ID/position/count inventories
- `report.md` — current status, counts, gaps, errors and verification limitations

**Do not import into Supabase yet.** The requested full first-pass transcription is committed, but a final source-fidelity and chunk-size review is necessary before any production ingestion.
