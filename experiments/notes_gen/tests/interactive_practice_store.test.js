/* Real PostgreSQL semantics in PGlite; creates only an isolated test database. */
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {PGlite} = require(process.env.QB_PGLITE_DIR || '@electric-sql/pglite');
const root = path.resolve(__dirname, '../../..');
const prepared = process.env.QB_PRACTICE_READY;
if(!prepared)throw Error('Set QB_PRACTICE_READY to the dry-run output folder');
const rows = JSON.parse(fs.readFileSync(path.join(prepared, 'questions.json')));
const mapping = JSON.parse(fs.readFileSync(path.join(root, 'experiments/qb/practice_store/chapter3-links.json')));
const ddl = fs.readFileSync(path.join(root, 'backend/migrations/20261010_interactive_practice_questions.sql'), 'utf8');
test('migration, 124 complete rows, hierarchy, immutability, idempotency, and RLS', async()=>{
 const db = new PGlite();
 try{
  await db.exec(`create role anon; create role authenticated; create role service_role;
   create table chapters(id uuid primary key); create table topics(id uuid primary key,chapter_id uuid references chapters);
   create table subtopics(id uuid primary key,topic_id uuid references topics);
   create table textbook_chunks(id uuid primary key,chapter_id uuid references chapters);
   grant usage on schema public to anon,authenticated,service_role;`);
  await db.query('insert into chapters values ($1)',[mapping.chapter_id]);
  for(const id of new Set(mapping.subtopics.map(s=>s.topic_id)))await db.query('insert into topics values ($1,$2)',[id,mapping.chapter_id]);
  for(const s of mapping.subtopics)await db.query('insert into subtopics values ($1,$2)',[s.id,s.topic_id]);
  for(const id of new Set(rows.flatMap(r=>r.source_chunk_ids)))await db.query('insert into textbook_chunks values ($1,$2)',[id,mapping.chapter_id]);
  await db.exec(ddl);await db.exec(ddl);
  const insert=async data=>db.query(`insert into interactive_practice_questions
   select * from jsonb_populate_recordset(null::interactive_practice_questions,$1::jsonb)
   on conflict (id) do nothing`,[JSON.stringify(data.map(r=>({...r,created_at:'2026-10-10T00:00:00Z'})))]);
  assert.equal(rows.length,124);await insert(rows);await insert(rows);
  assert.equal((await db.query('select count(*)::int n from interactive_practice_questions')).rows[0].n,124);
  const restored=(await db.query('select id,payload,content_hash from interactive_practice_questions where id=$1',[rows[0].id])).rows[0];
  assert.deepEqual(restored.payload,rows[0].payload);assert.equal(restored.content_hash,rows[0].content_hash);
  if(rows.some(r=>r.schema_version===2)){
   const broken={...rows.find(r=>r.schema_version===2),id:'00000000-0000-4000-8000-000000000008',case_id:'broken-schema',payload:{instance:{},snapshot:{}}};
   await assert.rejects(()=>insert([broken]),/check constraint/);
  }
  await assert.rejects(()=>db.query("update interactive_practice_questions set payload='{}' where id=$1",[rows[0].id]));
  await assert.rejects(()=>db.query('update interactive_practice_questions set subtopic_id=$1 where id=$2',[mapping.subtopics.at(-1).id,rows[0].id]),/immutable/);
  const outside='00000000-0000-4000-8000-000000000001',foreignTopic='00000000-0000-4000-8000-000000000002',foreignSub='00000000-0000-4000-8000-000000000003';
  await db.query('insert into chapters values ($1)',[outside]);await db.query('insert into topics values ($1,$2)',[foreignTopic,outside]);await db.query('insert into subtopics values ($1,$2)',[foreignSub,foreignTopic]);
  await assert.rejects(()=>insert([{...rows[0],id:'00000000-0000-4000-8000-000000000004',subtopic_id:foreignSub}]),/must belong/);
  await assert.rejects(()=>insert([{...rows[0],id:'00000000-0000-4000-8000-000000000005',source_chunk_ids:['00000000-0000-4000-8000-000000000006']}]),/Source chunks/);
  await db.exec('set role anon');
  assert.equal((await db.query('select count(*)::int n from interactive_practice_questions')).rows[0].n,0);
  await assert.rejects(()=>insert(rows.slice(0,1)),/permission denied/);
  await assert.rejects(()=>db.exec("update interactive_practice_questions set status='approved'"),/permission denied/);
  await assert.rejects(()=>db.exec('delete from interactive_practice_questions'),/permission denied/);
  await db.exec('reset role');await db.query("update interactive_practice_questions set status='approved' where id=$1",[rows[0].id]);
  await db.exec('set role authenticated');
  assert.equal((await db.query('select count(*)::int n from interactive_practice_questions')).rows[0].n,1);
  await db.exec('reset role');
  // A later textbook re-extraction may replace citation ids; status changes still work.
  await db.exec('delete from textbook_chunks');await db.query("update interactive_practice_questions set status='retired' where id=$1",[rows[0].id]);
  assert.deepEqual((await db.query('select payload from interactive_practice_questions where id=$1',[rows[0].id])).rows[0].payload,rows[0].payload);
 }finally{await db.close();}
});

require(path.join(root, 'frontend/notes/figures.js'));
require(path.join(root, 'frontend/notes/llm-case-flow.js'));
require(path.join(root, 'frontend/notes/llm-case-store.js'));
require(path.join(root, 'frontend/notes/case-guided-data.js'));
require(path.join(root, 'frontend/notes/case-guided-store.js'));
const hasGuided=rows.some(r=>r.schema_version===2);
const decode=data=>hasGuided?globalThis.QXCaseGuidedStore.fromDatabase(data):globalThis.QXPracticeStore.fromDatabase(data);
const envelope=(questions=rows)=>({schema:'qx-interactive-practice/v1',source:'database',chapter_id:mapping.chapter_id,preview:true,count:questions.length,questions,subtopics:[]});
test('database plans reconstruct all saved questions without a physics engine',()=>{
 const result=decode(envelope());
 assert.equal(result.instances.length,hasGuided?22:124);if(hasGuided)assert.equal(result.legacy,102);else assert.equal(result.bank.families.length,22);
 assert.equal(typeof globalThis.QXMath,'undefined');
 assert.equal(result.instances[0].database_id,rows[0].id);
});
test('malformed, cross-chapter, stale and unapproved-public rows are rejected',()=>{
 const changed=structuredClone(rows.slice(0,1));changed[0].payload.instance.answer='wrong';
 assert.throws(()=>decode(envelope(changed)),/mismatch/);
 assert.throws(()=>decode({...envelope(rows.slice(0,1)),preview:false}),/status/);
 assert.throws(()=>decode(envelope([{...rows[0],chapter_id:'other'}])),/identity/);
 assert.throws(()=>decode(envelope([rows[0],rows[0]])),/identity/);
});
test('explicit DB errors stay errors; never silently fall back to fixtures',async()=>{
 await assert.rejects(()=>globalThis.QXPracticeStore.loadDatabase({chapterId:mapping.chapter_id,fetcher:async()=>({ok:false,json:async()=>({detail:'Practice table is not installed'})})}),/not installed/);
});
