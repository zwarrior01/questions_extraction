-- Question patterns as a tree: model (A) > level (A1) > variant (A1.2), per chapter. Questions link to variants.
-- NOT APPLIED YET: run it once in the Supabase SQL editor (it is one transaction: all or nothing).
--
-- problem_patterns
--   kind         'model' | 'level' | 'variant'
--   parent_id    the real link (a variant's level, a level's model); code is only a label and may be renamed
--   chapter_id   the chapter the pattern belongs to (subtopic_id becomes optional: a model often spans a chapter)
--   status       'draft' | 'active' | 'retired'
--   replaced_by  set when a pattern is retired because its meaning changed: a new pattern takes its place
--   Rule: an active pattern's meaning is never edited. Name, code and wording fixes are fine; kind, parent and
--   chapter are frozen once active (enforced). A new meaning = a new pattern, the old one retired with replaced_by.
--
-- question_pattern_map (a question may test several variants)
--   role         'primary' (at most one current per question) | 'secondary'
--   valid_from / valid_to   links are never deleted: relinking closes the old link (valid_to = now()), so an
--                answer given last month is read against the links valid when it was given
--   Only variants can be linked.
--
-- The 62 trial patterns and their 369 ai_suggested links are removed, except the patterns that the two sealed
-- prediction runs point to (assignment_prediction_pattern_links): those are kept as 'retired' so the runs stay intact.

begin;

-- 1. the trial data -------------------------------------------------------------------------------------------
delete from public.question_pattern_map;
delete from public.problem_patterns p
 where not exists (select 1 from public.assignment_prediction_pattern_links l where l.pattern_id = p.id);

-- 2. problem_patterns -----------------------------------------------------------------------------------------
alter table public.problem_patterns
    add column if not exists kind text,
    add column if not exists parent_id uuid references public.problem_patterns(id) on delete restrict,
    add column if not exists chapter_id uuid references public.chapters(id) on delete restrict,
    add column if not exists replaced_by uuid references public.problem_patterns(id) on delete set null,
    add column if not exists sort_order integer not null default 0,
    add column if not exists updated_at timestamptz not null default now();
alter table public.problem_patterns alter column subtopic_id drop not null;

do $$
declare c text;
begin   -- old checks on status and old unique constraints on code (names unknown): replaced below
    for c in select conname from pg_constraint
              where conrelid = 'public.problem_patterns'::regclass
                and ((contype = 'c' and pg_get_constraintdef(oid) ilike '%status%') or contype = 'u')
    loop
        execute format('alter table public.problem_patterns drop constraint %I', c);
    end loop;
end $$;
update public.problem_patterns set status = 'retired';   -- the trial patterns kept for the prediction runs

alter table public.problem_patterns
    add constraint problem_patterns_status check (status in ('draft', 'active', 'retired')),
    add constraint problem_patterns_kind check (kind in ('model', 'level', 'variant')),
    add constraint problem_patterns_complete check (status = 'retired' or (kind is not null and chapter_id is not null)),
    add constraint problem_patterns_not_self check (parent_id <> id and replaced_by <> id);

create unique index if not exists problem_patterns_code_per_chapter
    on public.problem_patterns (chapter_id, code) where status <> 'retired';
create index if not exists problem_patterns_parent on public.problem_patterns (parent_id);
create index if not exists problem_patterns_chapter on public.problem_patterns (chapter_id, kind);

create or replace function public.problem_patterns_guard() returns trigger language plpgsql as $$
declare p public.problem_patterns;
begin
    if tg_op = 'UPDATE' and old.status = 'active'
       and (new.kind is distinct from old.kind or new.parent_id is distinct from old.parent_id
            or new.chapter_id is distinct from old.chapter_id) then
        raise exception 'pattern % is active: its kind, parent and chapter cannot change (retire it and add a new one)', old.code;
    end if;
    if new.kind is null then
        return new;   -- a retired trial pattern
    end if;
    if new.kind = 'model' then
        if new.parent_id is not null then
            raise exception 'model % cannot have a parent', new.code;
        end if;
    else
        select * into p from public.problem_patterns where id = new.parent_id;
        if p.id is null then
            raise exception '% % needs a parent', new.kind, new.code;
        end if;
        if p.kind is distinct from (case new.kind when 'level' then 'model' else 'level' end) then
            raise exception '% % must sit under a %, not a %', new.kind, new.code,
                case new.kind when 'level' then 'model' else 'level' end, coalesce(p.kind, 'retired pattern');
        end if;
        if p.chapter_id is distinct from new.chapter_id then
            raise exception '% % is not in the same chapter as its parent %', new.kind, new.code, p.code;
        end if;
    end if;
    new.updated_at := now();
    return new;
end $$;

drop trigger if exists problem_patterns_guard on public.problem_patterns;
create trigger problem_patterns_guard before insert or update on public.problem_patterns
    for each row execute function public.problem_patterns_guard();

-- 3. question_pattern_map -------------------------------------------------------------------------------------
alter table public.question_pattern_map drop constraint if exists question_pattern_map_pkey;
alter table public.question_pattern_map
    add column if not exists id uuid not null default gen_random_uuid(),
    add column if not exists role text not null default 'primary',
    add column if not exists valid_from timestamptz not null default now(),
    add column if not exists valid_to timestamptz;
alter table public.question_pattern_map add primary key (id);

do $$
declare c text;
begin   -- old checks on mapping_source / review_status: replaced below
    for c in select conname from pg_constraint
              where conrelid = 'public.question_pattern_map'::regclass and contype = 'c'
    loop
        execute format('alter table public.question_pattern_map drop constraint %I', c);
    end loop;
end $$;

alter table public.question_pattern_map
    add constraint question_pattern_map_role check (role in ('primary', 'secondary')),
    add constraint question_pattern_map_source check (mapping_source in ('owner', 'manual', 'ai_suggested')),
    add constraint question_pattern_map_review check (review_status in ('pending', 'approved', 'rejected')),
    add constraint question_pattern_map_period check (valid_to is null or valid_to > valid_from);

create unique index if not exists question_pattern_map_current
    on public.question_pattern_map (question_id, pattern_id) where valid_to is null;
create unique index if not exists question_pattern_map_one_primary
    on public.question_pattern_map (question_id) where role = 'primary' and valid_to is null;
create index if not exists question_pattern_map_pattern on public.question_pattern_map (pattern_id, valid_from);

create or replace function public.question_pattern_map_guard() returns trigger language plpgsql as $$
declare k text; s text;
begin
    if new.valid_to is not null then
        return new;   -- closing a link is always allowed
    end if;
    select kind, status into k, s from public.problem_patterns where id = new.pattern_id;
    if k is distinct from 'variant' then
        raise exception 'questions link to variants only (pattern % is a %)', new.pattern_id, coalesce(k, 'retired pattern');
    end if;
    if s = 'retired' then
        raise exception 'pattern % is retired: link its replacement', new.pattern_id;
    end if;
    return new;
end $$;

drop trigger if exists question_pattern_map_guard on public.question_pattern_map;
create trigger question_pattern_map_guard before insert or update on public.question_pattern_map
    for each row execute function public.question_pattern_map_guard();

comment on column public.problem_patterns.parent_id is 'The real link: a variant''s level, a level''s model. code is a label only.';
comment on column public.question_pattern_map.valid_to is 'Null = current. Links are closed, never deleted, so old answers keep their meaning.';

commit;
