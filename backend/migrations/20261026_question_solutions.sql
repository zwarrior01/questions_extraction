-- Worked solutions for the "Check solution" page (frontend/solution/), one row per question per version.
-- NOT APPLIED YET. Same pattern as chapter_notes (20260930_chapter_notes.sql).
--
-- The solution is the BUILT spec (schema qx-solution 3.x) that experiments/solution_player/tools/solspec.py writes after
-- every check passes. It is separate from questions.explanation on purpose: different shape, written only by the build,
-- and the question pipeline's add_extra_escapes() (which doubles backslashes in explanation) must never touch it.
-- Nothing is ever deleted: a new build becomes a new version and the old published one is marked "superseded".

create table if not exists public.question_solutions (
    id              uuid primary key default gen_random_uuid(),
    source_key      text not null,                          -- the question's key in the source CSV, e.g. AAK_PHY_P03_CH09_SECA_Q003
    question_id     uuid references public.questions(id) on delete set null,   -- filled once the question is in the DB
    short_id        text not null,                          -- the spec's question_id, e.g. SECA_Q003
    version         integer not null default 1,
    status          text not null default 'draft'
                    check (status in ('draft', 'published', 'superseded')),
    schema_version  text not null,                          -- "3.0"; the page refuses a major version it does not know
    spec            jsonb not null,                         -- the built spec, exactly as the build writes it
    built_by        text,                                   -- e.g. solspec-3.0
    source_hash     text,                                   -- md5 of the authored spec it was built from
    created_at      timestamptz not null default now(),
    published_at    timestamptz,
    unique (source_key, version)
);

-- at most one published solution per question
create unique index if not exists question_solutions_one_published
    on public.question_solutions (source_key) where status = 'published';
create index if not exists question_solutions_question on public.question_solutions (question_id) where status = 'published';

-- like the notes: anyone may read published rows, writes go through the backend (service role).
-- The spec contains the answer. Tighten later (e.g. read only through the backend after the student has answered).
alter table public.question_solutions enable row level security;
drop policy if exists "published solutions are readable" on public.question_solutions;
create policy "published solutions are readable" on public.question_solutions
    for select to anon, authenticated using (status = 'published');
