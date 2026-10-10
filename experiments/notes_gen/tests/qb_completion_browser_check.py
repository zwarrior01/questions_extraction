"""Whole-chapter practice interaction checks; local-only, no database or model calls.
QB_CHROMIUM_EXECUTABLE=/usr/bin/chromium python experiments/notes_gen/tests/qb_completion_browser_check.py
"""
import json
import unittest
from pathlib import Path
import qb_attempt_browser_check as common

class CompletionBrowserChecks(unittest.TestCase):
    setUpClass = classmethod(common.AttemptBrowserChecks.setUpClass.__func__)
    tearDownClass = classmethod(common.AttemptBrowserChecks.tearDownClass.__func__)
    setUp = common.AttemptBrowserChecks.setUp
    tearDown = common.AttemptBrowserChecks.tearDown
    open = common.AttemptBrowserChecks.open
    pick = common.AttemptBrowserChecks.pick
    fill_correct = common.AttemptBrowserChecks.fill_correct
    submit = common.AttemptBrowserChecks.submit
    record = common.AttemptBrowserChecks.record

    def test_every_new_variant_can_be_completed_independently(self):
        names = ('vec_basics','motion_statements','vec_products','disp_2d','graph_vyt','proj_synthesis','proj_incline','relative_frames','ucm_transfer')
        self.page.set_viewport_size({'width':390,'height':900})
        tested=0
        for name in names:
            rows=json.loads((common.POOLS/f'phys11.mip.{name}.v1.json').read_text())['instances']
            for variant in sorted(set(i['variant'] for i in rows)):
                with self.subTest(family=name,variant=variant):
                    inst=next(i for i in rows if i['variant']==variant)
                    self.open(inst);self.fill_correct(inst);self.submit()
                    rec=self.record();self.assertEqual(rec['status'],'completed',inst['id']);self.assertTrue(rec['first_attempt_correct'])
                    self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'),395)
                    tested+=1
        print(f'\nFresh completion verified: {tested} new variants',flush=True)

    def test_matching_requires_all_three_rows_and_has_no_choice_feedback_leak(self):
        inst=common.instance('phys11.mip.vec_products.v1.json','matching');self.open(inst)
        parts=common.answer_parts(inst)
        labels=self.page.locator('#qbp-act .qb-prompt').all_text_contents()
        self.assertEqual(len(set(labels)),3)
        self.assertTrue(all(p['prompt'] in labels for p in parts))
        for p in parts[:2]:self.pick(p,next(o for o in p['options'] if o.get('correct')))
        self.assertEqual(self.page.locator('#qbp-act .qb-opt.right, #qbp-act .qb-opt.wrong').count(),0)
        self.submit();self.assertIsNone(self.record()['first_attempt_correct']);self.assertNotEqual(self.record()['status'],'completed')
        p=parts[2];self.pick(p,next(o for o in p['options'] if o.get('correct')));self.submit();self.assertEqual(self.record()['status'],'completed')

    def test_written_explanation_is_saved_and_self_review_is_separate(self):
        inst=common.instance('phys11.mip.motion_statements.v1.json','assertion_reason');self.open(inst)
        self.page.locator('#qb-explanation').fill('Velocity changes direction even when its magnitude stays constant.')
        self.assertEqual(self.record()['reflection']['assessment'],'self_review_only');self.assertIsNone(self.record()['first_attempt_correct'])
        self.fill_correct(inst);self.submit();self.page.locator('[data-act="finish"]').click()
        self.assertGreater(self.page.locator('[data-reflection-point]').count(),0)
        self.page.locator('[data-reflection-point="0"]').check();before=self.record()
        self.assertEqual(before['reflection']['covered'],[0]);self.assertTrue(before['first_attempt_correct'])
        self.page.goto(self.base+'/notes/qb-pilot.html?r='+before['record_id']);self.page.wait_for_selector('[data-reflection-point="0"]');self.assertTrue(self.page.locator('[data-reflection-point="0"]').is_checked())

    def test_three_line_xy_error_question_opens_without_hidden_steps(self):
        inst=common.instance('phys11.mip.xy_const.v2.json','spot_error');self.open(inst)
        self.assertEqual(len(inst['worklines']),3);self.fill_correct(inst);self.submit();self.assertEqual(self.record()['status'],'completed')

    def test_whole_chapter_cards_and_recommendation_change_after_completion(self):
        for section in ('3.2','3.3','3.4','3.5','3.6','3.7','3.8','3.9','3.10'):
            self.page.goto(self.base+f'/notes/notes-qb.html?chapter=qb-0c443508&topic={section}&src=files&qb=1&student=')
            self.page.wait_for_selector('.qbn-card');self.assertLessEqual(self.page.locator('.qbn-card').count(),2)
        self.page.goto(self.base+'/notes/notes-qb.html?chapter=qb-0c443508&topic=3.8&src=files&qb=1&student=')
        self.page.wait_for_selector('.qbn-card');self.assertIn('suggested after',self.page.locator('.qbn-more').text_content())
        self.page.locator('[data-block="qb-xy"][data-qbn="guided"]').click()
        self.page.wait_for_selector('dialog.qbn-dialog[open] .gd-title')
        # Work through every current part, without requesting any help.
        for _ in range(20):
            if self.page.locator('dialog .gd-stepno').inner_text()=='Finished':break
            choice=self.page.locator('dialog .qb-opt:not(:disabled)').first
            if choice.count():
                pid=choice.get_attribute('data-pid');instid=self.record()['instance_id']
                inst=next(i for i in json.loads((common.POOLS/'phys11.mip.xy_const.v3.json').read_text())['instances'] if i['id']==instid)
                p=next(p for s in inst['steps'] for p in s['parts'] if p['id']==pid)
                if p['kind']=='choice':self.pick(p,next(o for o in p['options'] if o.get('correct')))
            num=self.page.locator('dialog form[data-pid] input:not(:disabled)').first
            if num.count():
                pid=num.evaluate("e=>e.closest('form').dataset.pid")
                instid=self.record()['instance_id'];inst=next(i for i in json.loads((common.POOLS/'phys11.mip.xy_const.v3.json').read_text())['instances'] if i['id']==instid)
                p=next(p for s in inst['steps'] for p in s['parts'] if p['id']==pid);num.fill(f"{p['value']:.2f}");num.press('Enter')
            nextbtn=self.page.locator('dialog [data-act="next"]')
            if nextbtn.count() and nextbtn.is_enabled():nextbtn.click()
        self.assertEqual(self.record()['status'],'completed');self.page.locator('dialog.qbn-dialog [data-qbn-close]').click()
        self.page.wait_for_function("document.querySelector('.qbn-more').textContent.includes('recommended next')")
        self.assertIn('recommended next',self.page.locator('.qbn-more').text_content())

if __name__=='__main__':unittest.main()
