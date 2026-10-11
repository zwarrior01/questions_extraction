"""Offline setup checks; no paid client or database is used."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from types import SimpleNamespace
from backend.services import exemplar_interactive as pipeline

class PipelineChecks(unittest.TestCase):
    def setUp(self):
        self.bundle = json.loads(pipeline.DEMO.read_text())
        self.drafts = pipeline.SmokeContributor()
    def test_smoke_accounting_and_repeatable_hashes(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for folder in (a,b):
                result = pipeline.build(self.bundle, self.drafts, Path(folder))
                self.assertEqual(result, {'source_count':3,'processed':3,'in_review':3,'deferred':0,'rejected':0,'paid_calls':0,'database_writes':0})
            self.assertEqual((Path(a)/'stage.json').read_bytes(), (Path(b)/'stage.json').read_bytes())
            entries = json.loads((Path(a)/'stage.json').read_text())['entries']
            self.assertTrue(all(e['permission_status']=='pending' and e['checks']['physics']=='not_independently_verified' for e in entries))
            self.assertEqual(entries[1]['answer_basis'],'model_only_needs_review')
            self.assertEqual(entries[1]['origin'],'subjective_to_mcq')
    def test_official_answer_conflict_is_rejected(self):
        draft = self.drafts.draft({'source':self.bundle['questions'][0]})
        draft['plan']['independent']['correct_indices']=[0]
        with self.assertRaisesRegex(ValueError,'conflicts'):
            pipeline.stage_question(self.bundle,self.bundle['questions'][0],draft)
    def test_source_wording_options_and_key_not_overwritten(self):
        q=self.bundle['questions'][0]
        original=copy.deepcopy(q)
        draft=self.drafts.draft({'source':q});draft['plan']['independent']['choices'].reverse()
        with self.assertRaisesRegex(ValueError,'preserved'):
            pipeline.stage_question(self.bundle,q,draft)
        self.assertEqual(q,original)
        draft=self.drafts.draft({'source':q});draft['plan']['question']['stem'] += ' Rewritten original'
        with self.assertRaisesRegex(ValueError,'wording'):
            pipeline.stage_question(self.bundle,q,draft)
    def test_missing_key_does_not_invent_official_answer(self):
        q=self.bundle['questions'][0];q['official_answer']=None
        e=pipeline.stage_question(self.bundle,q,self.drafts.draft({'source':q}))
        self.assertEqual(e['answer_basis'],'model_only_needs_review')
        self.assertIsNone(e['source']['official_answer'])
    def test_figure_deferred_without_muse_call(self):
        q=self.bundle['questions'][0];q['has_figure']=True
        class NoCalls:
            def draft(self,request):raise AssertionError('must not call')
        self.bundle['questions']=[q]
        with tempfile.TemporaryDirectory() as path:
            result=pipeline.build(self.bundle,NoCalls(),Path(path))
        self.assertEqual(result['deferred'],1)
    def test_missing_reveal_coincident_mistake_and_near_zero_rejected(self):
        plan=self.drafts.draft({'source':self.bundle['questions'][0]})['plan']
        for change in ('worked','mistake','zero'):
            broken=copy.deepcopy(plan);s=broken['steps'][-1]
            if change=='worked':s['worked']=[]
            elif change=='mistake':s['mistakes'][0]['value']=s['expected']
            else:s['expected']=0;s['grading']['practice_percent']=5
            with self.subTest(change=change),self.assertRaises(ValueError):pipeline.validate_plan(broken)
    def test_multiple_correct_is_preserved(self):
        q=self.bundle['questions'][2];q['kind']='multiple';q['official_answer']['correct_indices']=[0,2]
        d=self.drafts.draft({'source':q});d['plan']['steps'][0].update(multi=True,correct_indices=[0,2])
        self.assertEqual(pipeline.stage_question(self.bundle,q,d)['plan']['steps'][0]['correct_indices'],[0,2])
    def test_malformed_payload_fails_cleanly(self):
        for value in (None, [], {'question':[]}, self.drafts.drafts['smoke-1']['plan'] | {'steps':[None]}):
            with self.subTest(value=type(value)),self.assertRaises(ValueError):pipeline.validate_plan(value)
    def test_duplicate_source_id_and_bad_key_rejected(self):
        b=copy.deepcopy(self.bundle);b['questions'].append(b['questions'][0])
        with self.assertRaisesRegex(ValueError,'duplicate'):pipeline.validate_source(b)
        self.bundle['questions'][0]['official_answer']['correct_indices']=[99]
        with self.assertRaisesRegex(ValueError,'indices'):pipeline.validate_source(self.bundle)
    def test_inspect_reads_only_chapter_metadata(self):
        chapter={'id':pipeline.CHAPTER_ID,'name':'Units and Measurement','exemplar_questions':None,'exemplar_answers':None}
        with patch('backend.services.interactive_practice_store.rows',return_value=[chapter]) as read:
            report=pipeline.inspect_chapter(pipeline.CHAPTER_ID)
        self.assertFalse(report['ready_for_extraction']);self.assertEqual(report['database_writes'],0)
        self.assertEqual(read.call_args.args[0],'chapters')
    def test_muse_adapter_logs_cost_and_has_no_sdk_retries(self):
        response=SimpleNamespace(usage=SimpleNamespace(prompt_tokens=1000,completion_tokens=2000),
            choices=[SimpleNamespace(finish_reason='stop',message=SimpleNamespace(content='{"deferred":true,"reason":"test"}'))])
        client=MagicMock();client.with_options.return_value=client
        client.chat.completions.create.return_value=response
        with tempfile.TemporaryDirectory() as folder,patch('backend.services.llm_providers.get_chat_client',return_value=client):
            contributor=pipeline.MuseContributor(Path(folder),1)
            self.assertTrue(contributor.draft({})['deferred'])
            log=json.loads((Path(folder)/'usage.json').read_text())
            self.assertAlmostEqual(log['calls'][0]['cost_usd'],.0005)
            with self.assertRaisesRegex(ValueError,'budget'):contributor.draft({})
        client.with_options.assert_called_once_with(max_retries=0,timeout=120)
        self.assertEqual(client.chat.completions.create.call_count,1)
    def test_paid_flag_is_required_before_client_creation(self):
        with patch('sys.stderr'),patch('sys.argv',['pipeline','author','--source',str(pipeline.DEMO),'--output','/tmp/not-created']),patch.object(pipeline,'MuseContributor') as muse:
            with self.assertRaises(SystemExit):pipeline.main()
        muse.assert_not_called()
    def test_public_fixture_contains_only_original_plans_and_matches_builder(self):
        fixture=json.loads((pipeline.ROOT/'frontend/notes/data/exemplar-interactive/smoke.v1.json').read_text())
        expected=[pipeline.stage_question(self.bundle,q,self.drafts.draft({'source':q}))['plan'] for q in self.bundle['questions']]
        self.assertEqual(fixture['plans'],expected)
        self.assertNotIn('source',fixture)
        self.assertIn('Not extracted',fixture['notice'])
    def test_private_outputs_cannot_be_public_or_overwritten(self):
        with self.assertRaisesRegex(ValueError,'private'):pipeline.private_output(pipeline.ROOT/'frontend/new-stage')
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/'existing.json').write_text('{}')
            with self.assertRaisesRegex(ValueError,'not empty'):pipeline.private_output(d)

if __name__=='__main__':unittest.main()
