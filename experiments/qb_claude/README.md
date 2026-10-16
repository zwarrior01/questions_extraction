# Claude-authored question bank

Questions are written by Claude in session. Sources set which skills to test and how hard, never the wording. Each
batch then goes through four checks before it is used:

1. code recomputes every numerical and dimensional key (`check.py`, `check2.py`);
2. `similarity.py` compares each item with the source text (NCERT Exemplar now; PYQs once ingested). Source texts
   stay out of the repo;
3. a fresh agent solves the items blind from an answer-free packet;
4. the owner reviews a sheet (`build_review.py`), item by item.

`um/` is Units and Measurement: `plan.json` (topic plan and evidence), `questions.json` (first 20, um01-um20),
`items/` (60 topic items t1-t8), `figs.js` (figure specs drawn from each item's own numbers), `out/` (rendered
figures), `FIGURES.md` (figure register: originals in Storage vs crops from official papers), `pyq/` (past exam
questions, below). `build_review.py` builds the owner's review sheet (`review.html`, not committed: regenerate it).

`pyq_tools/` collects past-year questions (README there). `um/pyq/pyq.json` is the UM dataset: 86 questions
(JEE Main 16, JEE Advanced/IIT-JEE 43, NEET 27), kept apart from the production question bank until reviewed.

## Figures: recommended design

Store the recipe, publish an image, keep the app simple.

- **Source of truth**: `question_data.figure = {tool, params, lib_version, alt}` on the question row. A figure can
  then be corrected or restyled and re-rendered without touching the question.
- **Publish step** (`publish_figures.py`): validate the spec with `figures.js`, render SVG with node,
  resolve the CSS variables (as `um/shoot.py` does), rasterise to PNG at 1200 px wide, upload to Supabase Storage as
  `question-figures/<sha256>.png` (content-addressed, so a changed figure gets a new URL and caches never go stale),
  and write that URL into `media_url`.
- **App**: keeps `QuestionFigure(Image.network(media_url))`. Small changes only: read `alt` into the existing
  `Semantics` label, and later an "Explore" button on the solution screen that opens the live, interactive figure in
  the WebView the notes already use. Interactive figures stay out of the question itself: the tools can display
  the very reading the question asks for.
- **Why not SVG in the app**: the app has no SVG package; the library's SVG relies on CSS variables and classes that
  `flutter_svg` only partly supports, so each tool would need testing. PNG works with the current widget. Revisit
  SVG only if zoomed figures look soft.
- **Existing data to fix**: 49 UM-era rows have relative `media_url` values (`/static/figures/fig_...`) that
  `Image.network` cannot load, and 2 rows hot-link Wikimedia (needs attribution or re-hosting).

## Past-year questions (PYQs)

Collected with `pyq_tools/` from official sources only: the JEE Advanced archive (jeeadv.ac.in, 2007-2026) and
the JEE Main 2026 Session 2 shift papers and final key (jeemain.nta.nic.in). NEET booklets come from a
third-party archive because NTA does not publish them; answers from NTA keys: see `um/pyq/NEET_STATUS.md`.

Presenting PYQs is the owner's decision: the papers are the examining bodies' publications and their reuse terms
are not stated on these pages. Every record cites its paper and question number, and solutions are our own.
Nothing is published: each record has `review.publish = false` until the owner's review is done.
