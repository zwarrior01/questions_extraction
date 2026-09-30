-- Study notes storage: one row per topic per version; the note itself is JSON (schema qx-notes/v1).
-- Applied 2026-09-30 to project xuzzwexknlfkifsjkyyy (migration "chapter_notes").
-- Base notes only (the same for every student); the personal layer is computed when the page opens.
-- Nothing is ever deleted: a new generation becomes a new version and the old one is marked "superseded".

create table if not exists public.chapter_notes (
    id              uuid primary key default gen_random_uuid(),
    chapter_id      uuid not null references public.chapters(id) on delete cascade,
    topic_id        uuid references public.topics(id) on delete set null,   -- null until the section has a DB topic
    section_number  text not null,                          -- "2.4"
    title           text not null,                          -- "Kinematic equations for uniformly accelerated motion"
    version         integer not null default 1,
    status          text not null default 'draft'
                    check (status in ('draft', 'published', 'superseded')),
    content         jsonb not null,                         -- the note (qx-notes/v1)
    subtopics       jsonb,                                  -- [{id, key, name}] in textbook order, for the topic bar / personal layer
    verification    jsonb,                                  -- Jev coverage summary and remaining problems
    model           text,                                   -- who wrote it, e.g. muse-spark-1.3-contributor
    cost_usd        numeric(10, 6),
    source_hash     text,                                   -- md5 of the textbook section text it was written from
    created_at      timestamptz not null default now(),
    published_at    timestamptz,
    unique (chapter_id, section_number, version)
);

-- at most one published note per topic
create unique index if not exists chapter_notes_one_published
    on public.chapter_notes (chapter_id, section_number) where status = 'published';
create index if not exists chapter_notes_chapter on public.chapter_notes (chapter_id, status);

-- students (anon / signed-in) may read published notes only; writes go through the backend (service role)
alter table public.chapter_notes enable row level security;
drop policy if exists "published notes are readable" on public.chapter_notes;
create policy "published notes are readable" on public.chapter_notes
    for select to anon, authenticated using (status = 'published');
