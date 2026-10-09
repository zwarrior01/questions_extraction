-- DRAFT, NOT APPLIED. Proposed access-rule fix for public.notes_attempts (and the same pattern for
-- public.notes_tutor_threads). Separate from the pilot migration on purpose. Do not apply until steps 0 and 1 are done.
--
-- WHAT WAS DEMONSTRATED (2026-10-09, with the public anon key only, which the app ships):
--   HEAD /rest/v1/notes_attempts?select=id  with "Prefer: count=exact"  ->  200, Content-Range 0-77/78
--   So an anonymous request is allowed to SELECT all 78 rows of notes_attempts. Only the count was requested; no row,
--   student id or answer was retrieved. The API schema served to anon also lists insert/update/delete for this table;
--   those reflect table grants and were NOT tested (no write was attempted). The table's columns (from the same schema)
--   include student_id, first_answer, latest_answer and the feedback fields.
--   Not checked: notes_tutor_threads, submissions, submission_answers, students and the other student tables, or the
--   rpc functions the anon schema lists (it includes exec_read_only_sql, which deserves its own review).
--
-- CURRENT AUTHENTICATION MODEL, as far as this repository shows it:
--   * The Flutter app embeds the notes page and posts it a session: {supabaseUrl, anonKey, accessToken?, studentId,
--     studentName?, apiBase} (frontend/notes/notes.js, onSession, ~line 1773).
--   * Graded answers and the student's records go through the MAIN SERVER: POST /api/v1/notes/attempt and
--     GET /api/v1/notes/records with "Authorization: Bearer <accessToken>" (notes.js ~486-511). The page does not read
--     notes_attempts from Supabase directly.
--   * The page reads submissions, submission_answers, students and questions DIRECTLY from Supabase, with
--     "Bearer <accessToken || anonKey>" (notes.js fetchLive, ~1799): when no accessToken is posted, these reads use the
--     public anon key filtered only by studentId. The same exposure class likely applies to those tables (not tested).
--   * public.students has auth_id and user_id (both uuid); which one holds auth.uid() is not visible here.
--   * The main server's code (its key, its auth checks) is not in this repository.
--
-- STEP 0 (owner, Supabase SQL editor; read-only queries, no change):
--   select policyname, roles, cmd, qual, with_check from pg_policies where schemaname = 'public' and tablename in ('notes_attempts', 'notes_tutor_threads');
--   select grantee, privilege_type from information_schema.role_table_grants where table_schema = 'public' and table_name = 'notes_attempts';
--   select count(*) filter (where auth_id is not null) as with_auth_id, count(*) filter (where user_id is not null) as with_user_id, count(*) from public.students;
--   -- and confirm one known student's auth_id equals their auth.users id
--
-- STEP 1 (main server, not verifiable here):
--   * Confirm the main server reads and writes notes_attempts with the SERVICE ROLE key (which bypasses RLS). If it uses
--     the anon key or the student's JWT, this fix would break /api/v1/notes/attempt and /records: change that first.
--   * Confirm the app posts accessToken (a Supabase Auth JWT) to the notes page, or that the page never needs to read
--     notes_attempts directly (true in this repository today).
--
-- STEP 2 (the change; run in one transaction after steps 0 and 1):
begin;

-- remove whatever policy currently lets anon read the table (names come from step 0; examples only)
-- drop policy if exists "<name from step 0>" on public.notes_attempts;

alter table public.notes_attempts enable row level security;
revoke all on public.notes_attempts from anon;
revoke insert, update, delete on public.notes_attempts from authenticated;   -- writes only through the main server (service role)
grant select on public.notes_attempts to authenticated;

drop policy if exists "students read their own notes attempts" on public.notes_attempts;
create policy "students read their own notes attempts" on public.notes_attempts
    for select to authenticated
    using (student_id in (select s.id from public.students s where s.auth_id = auth.uid()));   -- auth_id: confirm in step 0

-- the same for the tutor chats, if step 0 shows the same exposure
-- alter table public.notes_tutor_threads enable row level security;
-- revoke all on public.notes_tutor_threads from anon;
-- create policy "students read their own tutor threads" on public.notes_tutor_threads for select to authenticated
--     using (student_id in (select s.id from public.students s where s.auth_id = auth.uid()));

commit;

-- STEP 3 (verify, with the anon key only, again counting and never fetching rows):
--   HEAD /rest/v1/notes_attempts?select=id  Prefer: count=exact   ->  expect 0 rows (Content-Range */0) or 401/403
--   and in the app: a signed-in student still sees their own record under each notes question.
--
-- ROLLBACK (if the app breaks): re-create the policy text saved from step 0 and re-grant what step 0 listed.
