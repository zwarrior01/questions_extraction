-- PROPOSED — NOT APPLIED. "Solve it" flows + practice attempts (tested locally as JSON in experiments/solve_db/local_db/).
-- Kept out of backend/migrations on purpose so nothing applies it by accident. Review before moving it there.
--
-- Mapping from the local JSON DB:
--   local_db/question_solve.json  → public.question_solve   (one row per bank question that has a flow)
--   local_db/solve_attempts.json  → public.solve_attempts   (written by main_server with the service role)
--   local_db/note_examples.json   → no table: the worked example's `solve` object goes inside its example block in
--                                   chapter_notes.content ({record, flow, method_key, signature}); notes are JSON already.
--
-- Numericals and theory share both tables. `kind` says which walk draws the flow:
--   numerical         record = givens + phrases + find; flow = engine-built moves (numbers, unit cancelling, slips)
--   assertion_reason  record = A, R, a_true, r_true, explains, why{a, r, link}
--   statements        record = statements[{text, verdict, why, fix}]          ("how many of the following …")
--   eliminate         record = members[{name, text, verdict, why, fix}]        ("which statements", "which items")
--                     or columns{left, right} + key{a: 'iv'} + notes           ("match the columns")
--   pick_one          record = judged[{verdict, why, fix}] per option          ("which statement is (in)correct")
-- Options and their order always come from the questions row; code reads them and derives the answer from the
-- verdicts, so a wrong verdict or a stale key shows up as a failed check instead of a wrong lesson.

create table if not exists public.question_solve (
    question_id        uuid primary key references public.questions(id) on delete cascade,
    version            integer     not null default 1,
    status             text        not null default 'draft'
                       check (status in ('draft', 'needs_review', 'checked', 'checked_key_warning', 'published')),
    kind               text        not null default 'numerical'
                       check (kind in ('numerical', 'assertion_reason', 'statements', 'eliminate', 'pick_one', 'chain')),
    record             jsonb       not null,   -- what the model wrote: values + the phrase each comes from; source of truth
    flow               jsonb       not null,   -- what the app renders; rebuilt from record when the templates change.
                                               -- Carries the answers, so main_server sends it only after the student answers
    method_key         text        not null,   -- the procedure siblings share: 'eq3>eq3', 'combine>sim(eq2+eq2)',
                                               -- 'theory:assertion_reason', 'theory:match', 'theory:pick_one', ...
    signature          text        not null,   -- numericals: with the unknowns, 'eq3:a>eq3:s'; theory: method@subtopic_id,
                                               -- so a check question comes from the same subtopic first
    shortest_signature text,                   -- the route-finder's shortest chain, when the record pins a longer one
    answer             jsonb,                  -- numerical: engine answer {text, value, unit}; theory: {text} of the derived option
    correct_index      integer,                -- option the ENGINE matched; graded against this, never sent to the client
    correct_text       text,                   -- the same option's text: survives an option reorder (letters went stale on 2026-09-26)
    option_diagnoses   jsonb,                  -- per option: {option, text, right, why, move}: the slip that produces it
                                               -- (theory: the step that fails, e.g. "Both are true; the slip is the because step")
    checks             jsonb,                  -- key check, letter-column disagreement, build errors
    model              text,
    built_with         text,
    created_at         timestamptz not null default now(),
    updated_at         timestamptz not null default now()
);
create index if not exists question_solve_method_idx on public.question_solve (method_key, signature)
    where status in ('checked', 'checked_key_warning', 'published');
-- correct_index must not reach students: no anon/authenticated policy; main_server reads with the service role
alter table public.question_solve enable row level security;

create table if not exists public.solve_attempts (
    id           uuid primary key default gen_random_uuid(),
    student_id   uuid        not null,
    session_id   text,
    question_id  uuid references public.questions(id) on delete set null,
    example_key  text,                          -- a worked example in chapter_notes (no question row)
    method_key   text,
    mode         text        not null check (mode in ('example', 'practice', 'flow', 'check')),
    picked       integer,                       -- practice / check: option picked
    correct      boolean,
    confidence   text check (confidence in ('guess', 'fair', 'sure')),
    ms           integer,
    slip         text,                          -- why the picked option is wrong (numerical: the engine slip that gives it)
    slip_move    text,                          -- the step it belongs to (units, relation, given, gate_r, link, members, ...)
    asked        integer,                       -- example / flow: decisions asked
    first_try    integer,                       -- ... right first time
    missed       jsonb,                         -- ... which moves were missed
    created_at   timestamptz not null default now()
);
create index if not exists solve_attempts_student_method_idx on public.solve_attempts (student_id, method_key, created_at desc);
alter table public.solve_attempts enable row level security;   -- written and read by main_server (service role)
