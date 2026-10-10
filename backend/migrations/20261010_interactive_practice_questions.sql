-- Separate, practice-only stored cases. Never rewrites public.questions or chapter_notes.
-- Run as the database owner in Supabase SQL Editor (or with a PostgreSQL connection).
begin;

create table if not exists public.interactive_practice_questions (
    id uuid primary key,
    chapter_id uuid not null references public.chapters(id) on delete restrict,
    subtopic_id uuid not null references public.subtopics(id) on delete restrict,
    blueprint_id text not null,
    blueprint_version integer not null check (blueprint_version > 0),
    case_id text not null,
    variant_id text not null,
    seed integer not null check (seed > 0),
    title text not null,
    question_text text not null,
    kind text not null check (kind in ('numerical', 'decision')),
    reasoning_stage integer not null check (reasoning_stage > 0),
    alignment text not null check (alignment in ('chapter_core', 'syllabus_extension')),
    schema_version integer not null default 1 check (schema_version in (1, 2)),
    status text not null default 'in_review'
        check (status in ('in_review', 'approved', 'retired')),
    payload jsonb not null check (
        jsonb_typeof(payload) = 'object'
        and payload ? 'instance' and payload ? 'snapshot'
        and jsonb_typeof(payload->'instance') = 'object'
        and jsonb_typeof(payload->'snapshot') = 'object'
    ),
    check (schema_version <> 2 or coalesce((
        payload->'instance'->>'schema' = 'qx-guided-plan/v2'
        and payload->'snapshot'->'family'->>'schema_version' = '2'
        and jsonb_typeof(payload->'instance'->'steps') = 'array'
    ), false)),
    source_chunk_ids uuid[] not null default '{}',
    provenance jsonb not null,
    checks jsonb not null,
    content_hash text not null check (content_hash ~ '^[0-9a-f]{64}$'),
    created_at timestamptz not null default now(),
    unique (chapter_id, blueprint_id, blueprint_version, case_id, variant_id)
);

create index if not exists interactive_practice_subtopic_status_idx
    on public.interactive_practice_questions (subtopic_id, status);
create index if not exists interactive_practice_chapter_status_idx
    on public.interactive_practice_questions (chapter_id, status);

-- Validate the hierarchy without altering any existing taxonomy table or constraint.
create or replace function public.check_interactive_practice_question()
returns trigger language plpgsql set search_path = public, pg_temp as $$
begin
    if tg_op = 'UPDATE' then
        if (to_jsonb(new) - 'status') is distinct from (to_jsonb(old) - 'status') then
            raise exception 'Stored practice content is immutable; insert a new version';
        end if;
        return new;
    end if;
    if not exists (
        select 1 from public.subtopics s join public.topics t on t.id = s.topic_id
        where s.id = new.subtopic_id and t.chapter_id = new.chapter_id
    ) then
        raise exception 'Practice subtopic must belong to the question chapter';
    end if;
    if exists (
        select 1 from unnest(new.source_chunk_ids) as ids(id)
        left join public.textbook_chunks c on c.id = ids.id
        where c.id is null or c.chapter_id <> new.chapter_id
    ) then
        raise exception 'Source chunks must exist in the question chapter';
    end if;
    -- Insert a new blueprint version when content/mapping changes. Status may change.
    return new;
end;
$$;
drop trigger if exists interactive_practice_question_guard
    on public.interactive_practice_questions;
create trigger interactive_practice_question_guard
    before insert or update on public.interactive_practice_questions
    for each row execute function public.check_interactive_practice_question();

alter table public.interactive_practice_questions enable row level security;
revoke all on public.interactive_practice_questions from anon, authenticated;
grant select on public.interactive_practice_questions to anon, authenticated;
grant select, insert, update, delete on public.interactive_practice_questions to service_role;
drop policy if exists approved_practice_read on public.interactive_practice_questions;
create policy approved_practice_read on public.interactive_practice_questions
    for select to anon, authenticated using (status = 'approved');

comment on table public.interactive_practice_questions is
    'Practice only: complete supplied JSON, linked to a primary subtopic. In-review rows are owner-preview only; browser answers are not secure exam keys.';
notify pgrst, 'reload schema';
commit;
