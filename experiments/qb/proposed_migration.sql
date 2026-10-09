-- PROPOSED, NOT APPLIED. Question-bank pilot tables (Phase B), kept out of backend/migrations on purpose so nothing
-- applies it by accident. Review before moving it there. The existing `questions` table is not touched.
--
-- What it stores (the local preview keeps the same shapes as JSON files and browser records):
--   qb_templates      a reusable template, one row per (id, version); content never changes once approved
--   qb_instances      one generated instance (the exact question, steps, hints and answer), pinned to its template version
--   qb_attempts       one row per student attempt on one instance: guided practice and fresh checks kept apart
--   qb_review_log     a person's decision on a template or instance, with the minutes it took
--   qb_authoring_log  what writing a template cost: model tokens and human minutes, recorded separately
-- Measures are never combined across units: authoring tokens (qb_authoring_log), runtime tokens per attempt
-- (qb_attempts.llm_tokens) and human review minutes (qb_review_log.minutes) stay in their own columns.
--
-- DEPENDS ON THE MAIN SERVER (not in this repository, not verified here):
--   D1  Student identity. The owner-only policy below assumes public.students.auth_id holds the Supabase Auth user id
--       (auth.uid()) of that student. The column exists (seen in the API schema) but how it is filled was not verified;
--       students.user_id is another candidate. Confirm before applying.
--   D2  Writing attempts. Attempts are written by the main server with the service role (no insert/update policy for
--       students), as notes_attempts is today through /api/v1/notes/attempt. The endpoint, its auth check and an
--       idempotent upsert on client_record_id do not exist yet.
--   D3  Turning the pilot on for a cohort. The notes page shows pilot blocks only when asked (?qb=1 in the preview).
--       In the app, the session the Flutter app posts to the page would carry a capability (e.g. 'qb_pilot'); the
--       main server or app decides who gets it.
--   D4  Publishing. Templates and instances move to 'approved' only through a reviewed, service-role script; there is
--       no student-facing write path.

create table if not exists public.qb_templates (
    id              text        not null check (id ~ '^[a-z0-9_.]+$'),
    version         integer     not null check (version > 0),
    status          text        not null default 'draft' check (status in ('draft', 'in_review', 'approved', 'retired')),
    kind            text        not null check (kind in ('numerical', 'concept_choice')),
    title           text        not null,
    skill_key       text        not null,
    chapter_id      uuid        references public.chapters(id) on delete restrict,
    subtopic_ids    uuid[]      not null default '{}',
    spec            jsonb       not null,           -- the template file exactly (schema qx-qb-template/v1)
    provenance      jsonb       not null,
    content_hash    text        not null,           -- sha256 of spec, so a reviewed version can be recognised
    reviewed_by     text,
    reviewed_at     timestamptz,
    created_at      timestamptz not null default now(),
    primary key (id, version),
    -- only original content: never derived from the question bank or from Exemplar text
    constraint qb_templates_original check (provenance->>'origin' = 'original'
        and (provenance->>'derived_from_bank')::boolean is false and (provenance->>'exemplar_text_used')::boolean is false),
    constraint qb_templates_reviewed check (status not in ('approved', 'retired') or (reviewed_by is not null and reviewed_at is not null))
);
create index if not exists qb_templates_skill on public.qb_templates (skill_key, status);

create table if not exists public.qb_instances (
    instance_key     text        primary key,       -- deterministic: '<template>@<version>:<variant>:<context>:s<seed>'
    template_id      text        not null,
    template_version integer     not null,
    variant          text        not null,
    context          text        not null,
    seed             integer     not null check (seed >= 0),
    status           text        not null default 'in_review' check (status in ('in_review', 'approved', 'rejected', 'retired')),
    kind             text        not null check (kind in ('numerical', 'concept_choice')),
    subtopic_id      uuid        references public.subtopics(id) on delete set null,
    payload          jsonb       not null,          -- the instance exactly as the student meets it (question, steps, answer)
    checks           jsonb       not null,          -- every automatic check with its result; all must pass to approve
    reference_ok     boolean     not null default false,   -- the independent reference (experiments/qb/reference.py) agreed
    engine           text        not null,          -- e.g. 'qb-core/1': regenerating with this engine must give payload
    content_hash     text        not null,
    created_at       timestamptz not null default now(),
    foreign key (template_id, template_version) references public.qb_templates (id, version) on delete restrict,
    unique (template_id, template_version, variant, context, seed),
    constraint qb_instances_checked check (status <> 'approved' or reference_ok)
);
create index if not exists qb_instances_served on public.qb_instances (template_id, template_version, variant) where status = 'approved';

-- an approved template's content and an approved instance's payload never change (a change is a new version);
-- an approved instance needs an approved template
create or replace function public.qb_guard() returns trigger language plpgsql as $$
begin
    if tg_table_name = 'qb_templates' and old.status = 'approved' and (new.spec is distinct from old.spec or new.version <> old.version) then
        raise exception 'qb_templates %@%: approved content is immutable; add a new version', old.id, old.version;
    end if;
    if tg_table_name = 'qb_instances' then
        if tg_op = 'UPDATE' and old.status = 'approved' and new.payload is distinct from old.payload then
            raise exception 'qb_instances %: an approved payload is immutable', old.instance_key;
        end if;
        if new.status = 'approved' and not exists (select 1 from public.qb_templates t
                where t.id = new.template_id and t.version = new.template_version and t.status = 'approved') then
            raise exception 'qb_instances %: its template version is not approved', new.instance_key;
        end if;
    end if;
    return new;
end $$;
drop trigger if exists qb_templates_guard on public.qb_templates;
create trigger qb_templates_guard before update on public.qb_templates for each row execute function public.qb_guard();
drop trigger if exists qb_instances_guard on public.qb_instances;
create trigger qb_instances_guard before insert or update on public.qb_instances for each row execute function public.qb_guard();

create table if not exists public.qb_attempts (
    id                    uuid        primary key default gen_random_uuid(),
    client_record_id      uuid        not null unique,      -- the browser record's id: re-sending it updates, never duplicates
    student_id            uuid        not null references public.students(id) on delete cascade,
    instance_key          text        not null references public.qb_instances(instance_key) on delete restrict,
    template_id           text        not null,
    template_version      integer     not null,
    kind                  text        not null check (kind in ('guided', 'check')),
    status                text        not null default 'in_progress' check (status in ('in_progress', 'completed', 'abandoned')),
    outcome               text        check (outcome in ('independent', 'hinted', 'worked',                       -- guided
                                                         'first_attempt_success', 'success_after_retry', 'success_with_help')),  -- check
    first_attempt_correct boolean,     -- check only: the first complete answer before any help; null = help came first
    help_requested        boolean     not null default false,
    steps_opened          boolean     not null default false,
    from_attempt          uuid        references public.qb_attempts(id) on delete set null,   -- the guided attempt a check followed
    close_parts           integer     not null default 0 check (close_parts >= 0),   -- guided: answers "close enough to continue" (practice tolerance)
    exact_independent_success boolean,  -- guided: completed with no hints, no worked steps and no close answers
    judge                 text        not null default 'qb-judge/2',
    parts                 jsonb       not null default '{}',   -- per part: misses, hints, worked, results [{outcome correct|close|retry, reason, pct}],
                                                               -- close, close_reason, chosen, slips, unrecognised inputs
    llm_calls             integer     not null default 0 check (llm_calls >= 0),
    llm_tokens            integer     not null default 0 check (llm_tokens >= 0),
    engine                text        not null,
    started_at            timestamptz not null,
    finished_at           timestamptz,
    foreign key (template_id, template_version) references public.qb_templates (id, version),
    constraint qb_attempts_kind_outcome check (
        (kind = 'guided' and first_attempt_correct is null and (outcome is null or outcome in ('independent', 'hinted', 'worked'))
            and (exact_independent_success is not true or (outcome = 'independent' and close_parts = 0)))
     or (kind = 'check' and (outcome is null or outcome in ('first_attempt_success', 'success_after_retry', 'success_with_help')))),
    constraint qb_attempts_check_no_close check (kind = 'guided' or close_parts = 0),   -- fresh questions have no practice tolerance
    constraint qb_attempts_first_success check (outcome is distinct from 'first_attempt_success' or first_attempt_correct is true),
    constraint qb_attempts_finished check ((status = 'completed') = (finished_at is not null))
);
create index if not exists qb_attempts_student on public.qb_attempts (student_id, started_at desc);
create index if not exists qb_attempts_instance on public.qb_attempts (instance_key, kind);
create index if not exists qb_attempts_template on public.qb_attempts (template_id, template_version, kind, outcome);

create table if not exists public.qb_review_log (
    id               uuid        primary key default gen_random_uuid(),
    template_id      text        not null,
    template_version integer     not null,
    instance_key     text        references public.qb_instances(instance_key) on delete cascade,   -- null: the template as a whole
    reviewer         text        not null,
    decision         text        not null check (decision in ('accept', 'change', 'reject')),
    minutes          numeric(6, 1) check (minutes >= 0),       -- human review time, in minutes only
    notes            text,
    created_at       timestamptz not null default now(),
    foreign key (template_id, template_version) references public.qb_templates (id, version)
);
create table if not exists public.qb_authoring_log (
    id               uuid        primary key default gen_random_uuid(),
    template_id      text        not null,
    template_version integer     not null,
    actor            text        not null check (actor in ('model', 'human')),
    model            text,                                    -- for actor 'model'
    input_tokens     integer     check (input_tokens >= 0),   -- model authoring tokens, kept apart from runtime tokens
    output_tokens    integer     check (output_tokens >= 0),
    minutes          numeric(6, 1) check (minutes >= 0),       -- human authoring time
    notes            text,
    created_at       timestamptz not null default now(),
    foreign key (template_id, template_version) references public.qb_templates (id, version),
    constraint qb_authoring_units check ((actor = 'model' and minutes is null) or (actor = 'human' and input_tokens is null and output_tokens is null))
);

-- ---------------------------------------------------------------- access control
-- Default: nobody but the service role (the backend / main server) reads or writes. Then, narrowly:
--   signed-in students read approved templates and instances (practice content; the answer is in the payload, as it
--   is in the notes' practice blocks today; not suitable for graded tests);
--   a signed-in student reads only their own attempts (D1); nobody writes from the client (D2);
--   the anon key reads nothing.
alter table public.qb_templates     enable row level security;
alter table public.qb_instances     enable row level security;
alter table public.qb_attempts      enable row level security;
alter table public.qb_review_log    enable row level security;
alter table public.qb_authoring_log enable row level security;
revoke all on public.qb_templates, public.qb_instances, public.qb_attempts, public.qb_review_log, public.qb_authoring_log from anon;
revoke insert, update, delete on public.qb_templates, public.qb_instances, public.qb_attempts, public.qb_review_log, public.qb_authoring_log from authenticated;
grant select on public.qb_templates, public.qb_instances, public.qb_attempts to authenticated;

drop policy if exists "approved templates are readable" on public.qb_templates;
create policy "approved templates are readable" on public.qb_templates
    for select to authenticated using (status = 'approved');

drop policy if exists "approved instances are readable" on public.qb_instances;
create policy "approved instances are readable" on public.qb_instances
    for select to authenticated using (status = 'approved');

drop policy if exists "students read their own attempts" on public.qb_attempts;
create policy "students read their own attempts" on public.qb_attempts
    for select to authenticated
    using (student_id in (select s.id from public.students s where s.auth_id = auth.uid()));   -- D1

-- qb_review_log and qb_authoring_log: no policy at all, so only the service role can read or write them.
