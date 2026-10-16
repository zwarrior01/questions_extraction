# PYQ tools: collect past-year exam questions for a chapter

Collects a chapter's questions from official JEE papers, attaches official keys where they exist, and builds a
dataset with full metadata for review. It never writes to the database or the app. The first run (Units and
Measurement, 2026-10-16) produced `../um/pyq/pyq.json`: 59 questions.

## What it handles

| Source | Format | How keys are attached |
|---|---|---|
| JEE Main (jeemain.nta.nic.in, "Question Papers" menu) | image PDFs with a text layer of question and option IDs only | NTA final answer key, matched by question ID and option ID (`jm_keys.py`, `jm_crops.py`) |
| JEE Advanced 2014 onward (jeeadv.ac.in archive) | text PDFs (some years have answers printed in them) | printed answers, or the year's key PDF on the home page |
| IIT-JEE / JEE Advanced scans (2007-2013, 2015, 2016, 2019) | scanned PDFs | OCR to find pages; most of these papers print "ANSWER: X" under each question |
| NEET UG | NTA publishes keys but not papers; booklets from a third-party archive (docs.aglasem.com) | NTA final or provisional key by booklet code (`neet_keys.py`), checked by the alignment test below |

## Setup

The core scripts run in the project venv (`pypdfium2`, `Pillow`). OCR is only for scans and needs its own venv:

    python3 -m venv <ocr-venv> && <ocr-venv>/bin/pip install -r requirements.txt
    # if cv2 fails with "libGL.so.1": pip uninstall -y opencv-python && pip install opencv-python-headless

Keep downloaded papers and page images in a work folder outside the repo (e.g. your scratch dir): they are large
and regenerable. Only the dataset, raw agent outputs and figure crops go into the repo.

## Steps for a new chapter

Below, `W` is the work folder, `C` the chapter's dataset folder (e.g. `experiments/qb_claude/<chapter>/pyq`), and
`PY` the project venv's python. Run Python with `-I` when reading downloaded files.

1. **Fetch papers** (once; shared by all chapters):

       PY -I fetch_sources.py jee-advanced $W        # all archive years + current year's papers and keys
       PY -I fetch_sources.py jee-main $W            # current shift papers + final answer keys

   `W/sources.json` maps every file to its URL. Copy the entries you use into `C/sources.json`
   (format in `assemble.py`).

2. **JEE Main** (once per paper set; the classification serves every chapter):

       PY -I jm_keys.py $W/pdf/<final key>.pdf $W/jm/keys.json
       PY -I jm_crops.py $W/pdf/<shift>.pdf $W/jm/keys.json <shift-code> $W/jm/crops   # per shift; physics = Q26-50

   Check the printout: every question should have a key, except ones NTA dropped. Then give
   `prompts/1_classify_jee_main.md` to agents, about 75 crops each (write a manifest per agent). The output tags
   all physics questions by chapter; this chapter's items come back transcribed, solved and checked against the
   official key. Save the outputs as `C/raw/jm_class_*.json`. Earlier classifications can be reused: filter by
   `primary`, and transcribe only the new chapter's items.

3. **JEE Advanced / IIT-JEE**:

       PY -I pdf_text.py $W/pdf $W/text.json --glob 'ja_*.pdf'          # marks scans
       <ocr-venv>/bin/python -I ocr_scans.py $W/text.json $W/pdf $W/ocr.json   # scans only; about 1 h for 20 papers
       PY -I find_pages.py keywords/<chapter>.txt $W/pdf $W/pages_<chapter> $W/text.json $W/ocr.json

   Write `keywords/<chapter>.txt` first: broad on purpose (a false hit costs a glance, a miss costs a question).
   Give `prompts/2_transcribe_pages.md` to an agent with the page folder; save as `C/raw/ja_*.json`.

4. **Second solve** for every question without an official key: build a packet with no answers and give
   `prompts/3_second_solve.md` to a fresh agent; save as `C/raw/solve2_*.json`. Two matching solves are a screen,
   not validation: `assemble.py` still flags these answers for expert review.

4b. **NEET**: download the booklets (record the archive URL in `C/sources.json` under `neet`, with
   `obtained_from`), run `pdf_text.py`, `ocr_scans.py` and `find_pages.py` as for JEE Advanced, and render each
   booklet's first two pages so the agent can read the booklet code. Parse NTA keys with
   `PY -I neet_keys.py <key.pdf> <keys.json>` (scanned keys: read them by hand into the same JSON shape).
   Give `prompts/2_transcribe_pages.md` adapted for NEET (answers as option numbers 1-4, booklet code, no key).

4c. **Key alignment check** (every keyed paper, required): an answer key can belong to another booklet code, or
   the numbering can be off by one. (1) Compare every transcribed question's own solution with the key; any
   disagreement is investigated, not overwritten. (2) Have an agent solve about 8 other questions spread through
   the paper without the key, compare with the key for the identified code, and also against the numbering
   shifted by one: expect 8/8 against a few. Save the comparison in `C/raw/alignment_*.json` (assemble ignores
   it) and record the result in the chapter's notes. JEE Main needs only (1): its keys match by question ID.

5. **Figures**: crop each question's figure from its page (`crop_figure.py <page.png> x0 y0 x1 y1 <out>`; look
   at the result) into `C/figures/`, and list it in `C/figures.json` with `origin: cropped_from_official_paper`.
   Tables are written into the stem instead.

6. **Assemble**: write `C/config.json` (the chapter's DB topics, subtopic IDs and subtopic rules; copy
   `../um/pyq/config.json`), optional `C/topic_map.json` and `C/review_notes.json`, then

       python assemble.py $C

7. **Spot-check** a few transcriptions against the page images yourself before review: the agents have been
   accurate so far, but that is a sample, not a guarantee.

## The dataset record (`pyq.json`)

    id                  pyq-jm-<year>-<shift>-<qno> | pyq-ja-<year>-<paper>-<qno>
    chapter             {id, name, ncert}
    topic, subtopic     DB topic and subtopic (subtopic by rule from config.json; `basis` says which rule)
    secondary_chapter   the chapter the setting comes from, if different
    source              exam, year, session/date/shift or paper, question_number, paper_url, key_url, obtained_from
    qtype, stem, options, figure (+ origin), figure_note
    answer              value; status "official", "provisional" or "independently_derived"; official_source; convention_note;
                        solves (who solved it and whether they agreed)
    review              status "pending_review", publish false, flags

Flags: `paper_from_third_party_archive` (NEET), `answer_from_provisional_key`, `answer_independently_derived` (no official key: needs an expert), `convention_or_method_note`,
`solver_disagrees_with_official_key`, `figure_cropped_from_official_paper` (reuse rights, or redraw),
`reviewer_decision_needed` (from review_notes.json, e.g. borderline scope).

## Rules

- Official sources only for papers and keys. If a paper is only available elsewhere, record where it came from
  in `source.obtained_from` and still take the answer from the official key.
- Never copy coaching-institute solutions or explanations; write our own.
- The dataset stays out of the production question bank and the app until it has been reviewed.

## Loading into the questions table (done for UM on 2026-10-16)

    python upload_pyq_figures.py <C> <C>/figure_map.json [--upload]       # figures -> question-media/figures/
    python load_pyq.py <C> <C>/load_selection.json <C>/explanations.json <C>/figure_urls.json            # dry run
    python load_pyq.py <C> ... --insert          # writes <C>/loaded_manifest.json (row IDs)
    python load_pyq.py <C> --rollback            # deletes exactly the rows in the manifest

`load_selection.json` lists the questions with the verified option index; `explanations.json` holds the checked
four-part explanations and keywords (written by agents, checked by a third, all answers re-solved);
`load_overrides.json` records answer overrides (e.g. a wrong provisional key). Question text starts with
"[exam year (date, shift), Q.n]"; batch is pyq_<exam>_<year>; questions without an official final key or with a
blocking review flag are inserted with verified = false and verification_data.needs_human_review = true.
Inserted rows are live to students immediately (the app selects by subtopic only).
