# PYQ Workflow and review gates

| Stage | Input | Output | Minimum gate |
|---|---|---|---|
| 0. Discover | official archives and provider listings | `sources.json` records | exact source origin, exam, year, URL provenance |
| 1. Resolve | institute landing pages or missing PDF link | per-session paper and key links | confirm actual paper versus reconstructed/mock content |
| 2. Acquire | authorized direct PDF link | local PDF, SHA256 and size | permission check, HTTP response, PDF integrity, manual page inspection |
| 3. Extract | inspected PDF | staged questions, answers, diagrams, page positions | no missing columns/formulas/figures, full question/options |
| 4. Verify | staged questions and original final answer keys | verified answer and explanation evidence | match exam date, shift, language, paper, booklet, official final key |
| 5. Map | verified questions | chapter/subtopic, pattern/difficulty and duplicate mapping | compare existing questions; review ambiguous taxonomy |
| 6. Propose import | validated staging | dry-run import + rollback plan | explicit human approval required for any DB write |

## Source record semantics

- `origin=exam_authority`: a candidate official paper or final answer-key document. Even `candidate_pdf_unchecked` is NOT validated.
- `origin=education_provider`: an institute/year website **landing page**, NOT a captured paper; `document_url` intentionally null.
- `role=excluded_practice_material` / `link_status=excluded_not_pyq`: sample or model papers, deliberately excluded from actual PYQ counts.
- `identity` contains date/session/shift/paper/language/booklet/question_number. Unknown is null; do not invent.
- `qa.downloaded`, `sha256`, `pdf_checked`, `key_matched`, `questions_extracted`, `rights`: evidence and permissions. Unknown counts remain null, never 0.
- `provenance`: exact original CSV row; never erase it on follow-up.
- `id`: stable source lead identifier, **not question ID**. Do not deduplicate questions by this ID or by paper-year alone.

## Guardrails

Maintain original exam set and final-key version, especially NEET 2026 re-exam versus previous paper. Coaching solutions can corroborate but not replace official keys. Do not copy copyrighted coaching explanations into the paid app without permission. Treat website downloadability separately from redistribution authorization. For large archives use approved object storage or Git LFS, not ordinary Git binary commits. No CI downloads, Supabase writes, deployments, PR merges or service changes from this archive.
