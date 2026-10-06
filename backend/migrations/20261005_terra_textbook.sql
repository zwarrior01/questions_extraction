-- Terra textbook path (main path while GPT Terra tokens are free; the classic textbook_chunks path is untouched).
-- Applied 2026-10-05 to project xuzzwexknlfkifsjkyyy (migration "terra_textbook").
-- Additive only: three new tables. Nothing existing is changed or deleted. Re-runs never delete: every run has its
-- own run_id and readers use the latest run of a chapter.

begin;

-- What Terra wrote for each page, with the @@T@@ / @@S@@ markers: kept so chunks can be re-cut after the offer ends.
create table if not exists public.textbook_pages (
    id            uuid primary key default gen_random_uuid(),
    chapter_id    uuid not null references public.chapters(id) on delete cascade,
    page          integer not null,                   -- page of the chapter PDF (1 = first page)
    run_id        text not null,
    text          text not null,                      -- exact transcription with marker lines
    figures       jsonb not null default '[]'::jsonb, -- figures Terra listed on this page
    model         text,
    check_status  text not null default 'ok',         -- ok | needs-review
    problems      jsonb not null default '[]'::jsonb, -- code gate findings (short page, refusal, bad marker)
    tokens        jsonb,
    created_at    timestamptz not null default now(),
    unique (chapter_id, page, run_id)
);

-- New topics/subtopics the book needs: proposed by Terra's NEW markers, decided by Muse, validated by code.
create table if not exists public.textbook_taxonomy_proposals (
    id              uuid primary key default gen_random_uuid(),
    chapter_id      uuid not null references public.chapters(id) on delete cascade,
    run_id          text not null,
    kind            text not null,                    -- topic | subtopic
    section_number  text,
    proposed_name   text not null,
    anchor_text     text,                             -- first words of the passage it starts at
    pages           integer[],
    chars           integer,
    decision        text,                             -- create | merge_existing | merge_proposal | reject
    final_name      text,
    merged_into     uuid,                             -- existing subtopic id when merged / rejected
    created_id      uuid,                             -- topic/subtopic id created for it
    reviewer        text,                             -- model that decided
    reason          text,
    status          text not null default 'pending',  -- pending | applied | invalid
    created_at      timestamptz not null default now()
);

-- One chunk per subtopic span (long spans split at paragraph ends), linked to topic/subtopic before cutting.
create table if not exists public.textbook_chunks_terra (
    id              uuid primary key default gen_random_uuid(),
    chapter_id      uuid not null references public.chapters(id) on delete cascade,
    run_id          text not null,
    chunk_index     integer not null,
    section_number  text,                             -- null for summary / exercises
    topic_id        uuid references public.topics(id) on delete set null,
    subtopic_id     uuid references public.subtopics(id) on delete set null,
    subtopic_key    text,                             -- marker key, e.g. "7.3-S2"
    proposal_id     uuid references public.textbook_taxonomy_proposals(id) on delete set null,
    page_start      integer not null,
    page_end        integer not null,
    chunk_text      text not null,
    formulas        jsonb,                            -- [{"latex", "number"}] copied by code from the LaTeX
    key_terms       text[],                           -- the book's bold words
    figures         text[],                           -- "Fig. 7.5" labels the text refers to (join textbook_figures)
    embedding       vector(1536),                     -- filled by a separate, approved step
    source_model    text,
    created_at      timestamptz not null default now(),
    unique (chapter_id, run_id, chunk_index)
);

create index if not exists textbook_pages_chapter_idx on public.textbook_pages (chapter_id, run_id, page);
create index if not exists textbook_chunks_terra_chapter_idx on public.textbook_chunks_terra (chapter_id, run_id, chunk_index);
create index if not exists textbook_taxonomy_proposals_chapter_idx on public.textbook_taxonomy_proposals (chapter_id, run_id);

alter table public.textbook_pages enable row level security;
alter table public.textbook_taxonomy_proposals enable row level security;
alter table public.textbook_chunks_terra enable row level security;
drop policy if exists "textbook pages are readable" on public.textbook_pages;
create policy "textbook pages are readable" on public.textbook_pages for select to anon, authenticated using (true);
drop policy if exists "taxonomy proposals are readable" on public.textbook_taxonomy_proposals;
create policy "taxonomy proposals are readable" on public.textbook_taxonomy_proposals for select to anon, authenticated using (true);
drop policy if exists "terra chunks are readable" on public.textbook_chunks_terra;
create policy "terra chunks are readable" on public.textbook_chunks_terra for select to anon, authenticated using (true);

commit;

-- Rollback (if ever needed):
-- drop table if exists public.textbook_chunks_terra; drop table if exists public.textbook_taxonomy_proposals;
-- drop table if exists public.textbook_pages;

-- 2026-10-05 (migration "terra_chunks_summary"): the one-line summary per chunk, as in textbook_chunks.
-- alter table public.textbook_chunks_terra add column if not exists summary text;
