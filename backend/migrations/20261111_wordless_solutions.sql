-- Wordless solutions in question_solutions. Apply once in the Supabase SQL editor (owner approved 2026-11-14).
--
-- question_solutions already holds the worked solutions of the "Check solution" page (schema 3.x, built by solspec).
-- A question can have BOTH a worked solution and a wordless one, so rows get a kind, and "one published row per
-- question" becomes "one published row per question per kind". Existing rows become kind 'worked'; nothing else
-- about them changes, and the current API (which reads kind 'worked') keeps working.
--
-- A wordless row keeps three things:
--   plan    what the solving model wrote (wsp-1 JSON, 1-3 KB): the source of truth; pages are rebuilt from it when
--           the player, the law catalogue or the figure tools improve, with no new model call
--   spec    what the page plays (compiled from the plan by wsp.compile, 4-8 KB)
--   report  the checker's verdict: warnings, answers, chosen option, law matches, which model/prompt wrote it,
--           repair rounds, QA result
-- built_by names the engine and law-catalogue versions (hashes) the spec was compiled with.

alter table public.question_solutions
    add column if not exists kind   text  not null default 'worked' check (kind in ('worked', 'wordless')),
    add column if not exists plan   jsonb,
    add column if not exists report jsonb;

-- versions and the one-published rule are per kind
alter table public.question_solutions drop constraint if exists question_solutions_source_key_version_key;
create unique index if not exists question_solutions_key_kind_version
    on public.question_solutions (source_key, kind, version);
drop index if exists question_solutions_one_published;
create unique index if not exists question_solutions_one_published
    on public.question_solutions (source_key, kind) where status = 'published';
drop index if exists question_solutions_question;
create index if not exists question_solutions_question
    on public.question_solutions (question_id, kind) where status = 'published';

-- a wordless row must carry its plan
alter table public.question_solutions drop constraint if exists question_solutions_wordless_has_plan;
alter table public.question_solutions add constraint question_solutions_wordless_has_plan
    check (kind <> 'wordless' or plan is not null);

-- Reading stays as it is: anyone may read published rows (row-level security policy unchanged).
-- The app asks for one question's wordless spec:
--   select spec from question_solutions where question_id = $1 and kind = 'wordless' and status = 'published';
