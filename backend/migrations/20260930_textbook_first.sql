-- Textbook-first topics and verified, enriched textbook chunks.
-- Applied 2026-09-30 to project xuzzwexknlfkifsjkyyy (migration "textbook_first_topics_and_chunk_enrichment").
-- Additive only: new nullable columns / columns with defaults; no rows are deleted or renamed.
-- Draft subtopics are NOT stored here (the Sadhana app reads these tables directly); proposals stay in
-- experiments/notes_gen/outlines/*.proposals.json until approved, then approved rows are inserted.

begin;

-- topics: which NCERT section a topic is, and whether the current book still has it
alter table public.topics
    add column if not exists section_number text,                 -- "7.3" (null for custom topics)
    add column if not exists in_syllabus boolean not null default true,  -- false: listed but no text (2.5 Relative velocity)
    add column if not exists source text not null default 'manual';     -- textbook | manual | video

-- backfill section_number from names like "7.3 Universal law of gravitation"
update public.topics
   set section_number = substring(name from '^\s*(\d{1,2}\.\d{1,2})\s')
 where section_number is null
   and name ~ '^\s*\d{1,2}\.\d{1,2}\s';

-- subtopics: where the subtopic starts in the section (checked by code), and who made it
alter table public.subtopics
    add column if not exists anchor_text text,                    -- first words of the paragraph where it begins
    add column if not exists source text not null default 'manual';     -- textbook | model-approved | manual | video

-- textbook_chunks: section by position, review result, and enrichment written next to the exact text
alter table public.textbook_chunks
    add column if not exists section_number text,                 -- "7.3"; null for summary / exercises
    add column if not exists check_status text,                   -- ok | repaired | reordered
    add column if not exists repaired_by text,                    -- model that repaired extraction damage (null: untouched)
    add column if not exists formulas jsonb,                      -- [{"latex": "...", "meaning": "..."}], checked against the text
    add column if not exists key_terms text[],
    add column if not exists summary text,                        -- one line: what the chunk teaches
    add column if not exists figures text[],                      -- figures the chunk refers to, e.g. {"Fig. 7.5"}
    add column if not exists enriched_by text;                    -- model that wrote formulas / key_terms / summary

commit;

-- Rollback (if ever needed):
-- alter table public.textbook_chunks drop column if exists section_number, drop column if exists check_status,
--   drop column if exists repaired_by, drop column if exists formulas, drop column if exists key_terms,
--   drop column if exists summary, drop column if exists figures, drop column if exists enriched_by;
-- alter table public.subtopics drop column if exists anchor_text, drop column if exists source;
-- alter table public.topics drop column if exists section_number, drop column if exists in_syllabus, drop column if exists source;
