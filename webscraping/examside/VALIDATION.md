# Inspection and validation record

## Manual browser inspection

Inspected on 20 October 2026 using the available browser reader, which exposes
page text and links but not raw HTML. These observations informed the crawler's
route handling and semantic parser. They do not validate its raw HTML selectors.

| Case | Observed structure |
| --- | --- |
| [Homepage](https://questions.examside.com/) | Multiple exam families, plus CBSE; separate chapter-wise and paper-wise entry links |
| [JEE Main paper index](https://questions.examside.com/past-years/year-wise/jee/jee-main) | Years and dated paper links |
| [JEE Main sample paper](https://questions.examside.com/past-years/year-wise/jee/jee-main/jee-main-2026-online-8th-april-evening-shift) | Subject sections listing 25 Chemistry, 25 Mathematics, 25 Physics questions |
| [JEE Main paper practice page](https://questions.examside.com/past-years/year-wise/jee/jee-main/jee-main-2026-online-8th-april-evening-shift/mnsik6vv) | Multiple adjacent question cards, English/Hindi links, answer controls, separate explanation headings and Next navigation |
| [JEE Physics chapter index](https://questions.examside.com/past-years/jee/jee-main/physics) | Chapter links grouped under units such as Mechanics and Electricity |
| [Units & Measurements](https://questions.examside.com/past-years/jee/jee-main/physics/units-and-measurements) | Type groups, paper metadata, historical counts/weightage tables, question links using a different `/question/` route |
| [JEE chapter question](https://questions.examside.com/past-years/jee/question/pa-new-unit--alpha--of-length-is-chosen-such-that-it-jee-main-physics-units-and-measurements-bmoapcrwhuqsejpo) | Several adjacent cards; title contains chapter/subject; sidebar links group Numerical/single-correct/multiple-correct types |
| [NEET sample paper](https://questions.examside.com/past-years/year-wise/medical/neet/neet-2025) | Paper overview, subject question links and language availability |
| [GATE CSE sample paper](https://questions.examside.com/past-years/year-wise/gate/gate-cse/gate-cse-2026-set-2) | 55 GATE CSE and 10 General Aptitude questions, including numerical and multiple-correct wording |
| [GATE practice page](https://questions.examside.com/past-years/year-wise/gate/gate-cse/gate-cse-2026-set-2/mmz0zl84) | Alternate year-wise practice route with a short question identifier |
| [SSC Important Days](https://questions.examside.com/past-years/ssc/ssc-cgl-tier-i/general-awareness/important-days) | Small chapter listing with paper/shift metadata |
| [SSC question](https://questions.examside.com/past-years/ssc/question/in-which-year-did-narendra-modi-propose-to-celebrate-a-day-f-ssc-cgl-tier-i-general-awareness-widjns0dtviagzms) | Numeric option labels, adjacent cards and bilingual links |

The browser's plain text dropped formulas from several questions. It also exposed
the words “Correct Your answer” for every option, including incorrect options.
These are why plain text alone is unsuitable for building a reliable archive.
Question bodies were not manually copied into the production CSV.

## Executed checks

- `python -m unittest discover -s webscraping/examside/tests -v`: synthetic parser,
  persistence and error-path tests; **23 tests passed**. Fixtures are explicitly
  marked synthetic.
- `python -m py_compile webscraping/examside/scraper.py`: syntax check.
- `python webscraping/examside/scraper.py crawl --max-pages 3 --attempts 1 --timeout 20`:
  stopped at the robots request with `Tunnel connection failed: 403 Forbidden`.
  The report correctly records `status: blocked`, zero rows and one pending root.
- Rechecked network access after the user reported unrestricted permissions.
  The attached environment still reported a restricted domain list, and a real
  HTTPS request still received the proxy's `403`.
- `python webscraping/examside/smoke.py --pages 3`: first probe stopped at the
  same proxy denial; its report is in `work/examside/smoke/smoke.report.json`.
- `python webscraping/examside/validate_csv.py`: returned exit code 2, correctly
  rejecting the header-only CSV as an incomplete extraction.

## Remaining live acceptance checks

1. Verify that the running environment can GET `https://questions.examside.com/robots.txt`
   and ordinary pages through its configured proxy.
2. Run `smoke.py`. Inspect the cached HTML if any representative layout produces
   zero cards, missing options, mixed question/explanation text or absent metadata.
3. Manually compare the entire 75-question JEE sample paper, 65-question GATE sample
   paper and the full NEET sample paper against CSV rows, accounting for language
   versions. Compare a chapter and paper view of the same question to confirm
   merged provenance. Test at least one numeric and multiple-correct source key.
4. Resolve or explicitly retain reported missing answer keys. The current parser
   supports explicit DOM answer attributes and unambiguous written single-option
   keys; other embedded JavaScript answer formats may need a site-specific adapter.
5. Run all-exam discovery, retry failed pages and audit the final CSV. Compare
   discovered paper/question totals per exam against the site's listings.

There is currently **no evidence of a completed full-site extraction**, and the
code must not be described as live verified until those checks pass.
