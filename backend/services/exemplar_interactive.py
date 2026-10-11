"""Third Exemplar pipeline: local staging only; no database writes or promotion.

The setup phase runs smoke/inspect only. author is explicitly opt-in and consumes
an already transcribed source bundle. PDF extraction is a later phase, not hidden
inside this module. Existing Exemplar import services are never called.
"""
import argparse
import copy
import hashlib
import json
import math
import time
from pathlib import Path
from uuid import UUID

CHAPTER_ID = '22a92853-a286-4b55-bbe4-5af14603ecc7'
MODEL = 'muse-spark-1.3-contributor'
ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / 'experiments/qb/exemplar_interactive/smoke-source.json'
CONTRACT = ROOT / 'experiments/qb/exemplar_interactive/muse-contract.md'
SCHEMA = 'qx-exemplar-interactive-stage/v1'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n')


def private_output(path):
    path = Path(path).resolve()
    # Source text and model drafts must not accidentally become publicly served files.
    if path.is_relative_to(ROOT):
        raise ValueError('Use a private output directory outside the Git repository')
    if path.exists() and any(path.iterdir()):
        raise ValueError('Output directory is not empty; choose a new run directory')
    path.mkdir(parents=True, exist_ok=True)
    return path


def validate_source(bundle):
    UUID(bundle['chapter_id'])
    if not bundle.get('chapter_title') or not bundle.get('questions'):
        raise ValueError('Chapter title and transcribed questions are required')
    if bundle.get('source_kind') not in ('original_smoke', 'ncert_exemplar'):
        raise ValueError('Unsupported source kind')
    ids = set()
    for q in bundle['questions']:
        if not q.get('id') or q['id'] in ids:
            raise ValueError('Missing or duplicate source question ID')
        ids.add(q['id'])
        if not q.get('number') or not q.get('text') or not isinstance(q.get('page'), int) or q['page'] < 1:
            raise ValueError('Question number, text and PDF page required')
        if q.get('kind') not in ('single', 'multiple', 'subjective'):
            raise ValueError('Unknown source question kind')
        options = q.get('options')
        if not isinstance(options, list) or (q['kind'] != 'subjective' and len(options) < 3):
            raise ValueError('Invalid source options')
        if not isinstance(q.get('has_figure'), bool):
            raise ValueError('Source must declare whether it has a figure')
        key = q.get('official_answer')
        if key is not None:
            if not key.get('source_page') or not key.get('text'):
                raise ValueError('Official answer needs its own page and text')
            indices = key.get('correct_indices')
            if q['kind'] != 'subjective' and (not isinstance(indices, list) or not indices or
                    any(type(i) is not int or i < 0 or i >= len(options) for i in indices)):
                raise ValueError('Official answer indices do not match original options')
            if q['kind'] == 'single' and len(indices) != 1:
                raise ValueError('Single-correct source has several official answers')
    return bundle


def _validate_plan(plan):
    """Presentation checks, not a claim of physics correctness or copyright clearance."""
    errors = []
    serialized = json.dumps(plan, ensure_ascii=False)
    if any(token in serialized for token in ('\\\\href', '\\\\url', '\\\\includegraphics', '\\\\htmlStyle', '\\\\htmlData', '\\\\htmlId', '\\\\htmlClass')):
        raise ValueError('Unsupported interactive markup in supplied data')
    def need(condition, message):
        if not condition:
            errors.append(message)
    def texts(values):
        return isinstance(values, list) and bool(values) and all(isinstance(v, str) and v.strip() for v in values)
    def choices(obj):
        opts, keys, reasons = obj.get('choices', []), obj.get('correct_indices', []), obj.get('reasons', [])
        need(texts(opts) and 3 <= len(opts) <= 4 and len(set(opts)) == len(opts), '3–4 distinct MCQ options required')
        need(isinstance(keys, list) and bool(keys) and len(set(keys)) == len(keys) and all(type(k) is int and 0 <= k < len(opts) for k in keys), 'Invalid MCQ answer indices')
        need(texts(reasons) and len(reasons) == len(opts), 'Every option needs a short reason')
    need(plan.get('schema') == 'qx-guided-plan/v2', 'Wrong renderer schema')
    need(bool(plan.get('id')) and bool(plan.get('title')), 'Plan ID/title required')
    need(type(plan.get('template_version')) is int and plan['template_version'] > 0, 'Version required')
    need(type(plan.get('seed')) is int, 'Seed required')
    need(plan.get('kind') in ('numerical', 'decision'), 'Unsupported interaction')
    question = plan.get('question', {})
    need(isinstance(question, dict) and bool(question.get('stem')), 'Question stem required')
    steps = plan.get('steps', [])
    need(isinstance(steps, list) and 1 <= len(steps) <= 3, 'Use 1–3 solving steps')
    givens, asked = plan.get('givens', []), plan.get('asked', [])
    need(isinstance(givens, list) and isinstance(asked, list), 'Quantity arrays required')
    if plan.get('kind') == 'numerical':
        need(1 <= len(asked) <= 3 and len(givens) + len(asked) <= 6, 'At most six matching slots and three asked quantities')
        for g in givens:
            need(all(k in g for k in ('id', 'label', 'name', 'unit', 'value', 'card', 'phrase', 'display')), 'Incomplete given')
            need(type(g.get('value')) in (int, float) and math.isfinite(g['value']), 'Finite supplied given required')
            need(bool(g.get('phrase')) and g.get('phrase', '') in question.get('stem', ''), 'Given highlight missing from stem')
        highlights = question.get('highlights', [])
        need(isinstance(highlights, list) and len(highlights) == len(givens), 'Highlight every given')
        for h in highlights:
            need(h.get('phrase') in question.get('stem', '') and h.get('id') in [g.get('id') for g in givens], 'Invalid highlight')
        slots = [q.get('id') for q in givens + asked]
        need(len(slots) == len(set(slots)), 'Quantity slots must be distinct')
        choices(plan.get('independent', {}))
        need(len(plan.get('independent', {}).get('correct_indices', [])) == 1, 'Numerical final MCQ must be single-correct')
    else:
        need(not givens and not asked, 'Decision plans do not have numeric matching slots')
    ids = []
    for step in steps:
        ids.append(step.get('id'))
        need(bool(step.get('title')) and bool(step.get('prompt')), 'Step title/prompt required')
        need(texts(step.get('hints')) and texts(step.get('worked')), 'Every step needs hints and worked reveal')
        need(isinstance(step.get('figures'), list), 'Figure array required')
        # Real diagram transcription/parameter checking belongs to the next phase.
        need(not step.get('figures'), 'Figures pending: do not silently publish unreviewed diagram parameters')
        if plan.get('kind') == 'numerical':
            need(step.get('type') == 'numeric', 'Numerical plans use numeric steps')
            need(all(k in step for k in ('target', 'label', 'unit', 'expected', 'grading', 'mistakes', 'formula')), 'Incomplete numeric step')
            expected = step.get('expected')
            need(type(expected) in (int, float) and math.isfinite(expected), 'Finite supplied expected value required')
            grade = step.get('grading', {})
            need(type(grade.get('dp')) is int and 0 <= grade['dp'] <= 6, 'Decimal-place rule required')
            percent = grade.get('practice_percent', 0)
            need(type(percent) in (int, float) and 0 <= percent <= 5, 'Practice tolerance must be 0–5%')
            if percent and isinstance(expected, (int, float)) and abs(expected) < 1e-6:
                need(grade.get('practice_percent') == 0, 'Turn percentage tolerance off near zero')
            formula = step.get('formula')
            if formula is not None:
                need(texts(formula.get('choices')) and len(formula['choices']) == 3 and
                     type(formula.get('answer')) is int and 0 <= formula['answer'] < 3 and
                     texts(formula.get('reasons')) and len(formula['reasons']) == 3, 'Invalid formula choice')
            need(isinstance(step.get('mistakes'), list), 'Mistake array required')
            for mistake in step.get('mistakes', []):
                value = mistake.get('value')
                need(type(value) in (int, float) and math.isfinite(value) and bool(mistake.get('reason')) and bool(mistake.get('working')), 'Incomplete named mistake')
                if type(value) in (int, float) and type(expected) in (int, float):
                    need(round(value, grade.get('dp', 2)) != round(expected, grade.get('dp', 2)), 'Wrong method coincides with correct answer')
        else:
            need(step.get('type') == 'decision', 'Decision step required')
            choices(step)
            need(type(step.get('multi')) is bool, 'Declare single/multiple selection')
            if not step.get('multi'):
                need(len(step.get('correct_indices', [])) == 1, 'Single-select step has several correct answers')
    need(all(ids) and len(ids) == len(set(ids)), 'Step IDs must be distinct')
    if plan.get('kind') == 'numerical':
        for a in asked:
            s = next((s for s in steps if s.get('target') == a.get('id')), {})
            need(all(k in a for k in ('id', 'label', 'name', 'unit', 'expected', 'grading')) and
                 s.get('expected') == a.get('expected') and s.get('unit') == a.get('unit'), 'Asked value must match its solving step')
    need(isinstance(plan.get('answer'), str) and bool(plan['answer']), 'Final answer summary required')
    need('{{' not in json.dumps(plan), 'Unfilled placeholder')
    if errors:
        raise ValueError('; '.join(sorted(set(errors))))
    return plan


def validate_plan(plan):
    try:
        if not isinstance(plan, dict):
            raise ValueError('Plan must be an object')
        return _validate_plan(plan)
    except (AttributeError, TypeError, KeyError, OverflowError) as error:
        raise ValueError('Malformed renderer plan: ' + type(error).__name__) from None


def stage_question(bundle, q, draft):
    if q['has_figure']:
        return {'source_id': q['id'], 'status': 'deferred', 'reason': 'source_figure_needs_review'}
    if draft.get('deferred'):
        return {'source_id': q['id'], 'status': 'deferred', 'reason': draft.get('reason', 'conversion_not_suitable')}
    plan = copy.deepcopy(draft['plan'])
    plan.update(id='exemplar-interactive:' + bundle['chapter_id'] + ':' + q['id'] + '@1',
                chapter_title=bundle['chapter_title'], template_version=1)
    validate_plan(plan)
    # Original MCQs are preserved; answer key indices refer only to original options.
    if q['kind'] != 'subjective':
        mcq = plan['independent'] if plan['kind'] == 'numerical' else plan['steps'][-1]
        if mcq['choices'] != q['options']:
            raise ValueError('Native MCQ options/order must be preserved in this first pipeline')
        key = q.get('official_answer')
        if key and mcq['correct_indices'] != key['correct_indices']:
            raise ValueError('Model answer conflicts with the official key')
        if q['text'] != plan['question']['stem'] + (' ' + plan['question'].get('ask', '') if plan['question'].get('ask') else ''):
            raise ValueError('Native MCQ wording must be preserved exactly')
    plan['id'] += ':' + digest(plan)[:12]
    return {'source_id': q['id'], 'status': 'in_review', 'permission_status': 'pending',
            'origin': 'subjective_to_mcq' if q['kind'] == 'subjective' else 'original_mcq',
            'answer_basis': ('synthetic_fixture_key' if bundle['source_kind'] == 'original_smoke' else 'official_key') if q.get('official_answer') else 'model_only_needs_review',
            'checks': {'structure': 'passed', 'physics': 'not_independently_verified',
                       'official_key_match': 'passed' if q.get('official_answer') and q['kind'] != 'subjective' else 'not_applicable'},
            'source_hash': digest(q), 'source': copy.deepcopy(q), 'plan': plan, 'content_hash': digest(plan)}


class MuseContributor:
    def __init__(self, output, max_calls):
        self.output, self.max_calls, self.calls = output, max_calls, []
        from dotenv import load_dotenv
        load_dotenv(ROOT / '.env')
        from backend.services.llm_providers import get_chat_client
        self.client = get_chat_client('meta').with_options(max_retries=0, timeout=120)

    def draft(self, request):
        if len(self.calls) >= self.max_calls:
            raise ValueError('Muse call budget exhausted')
        row = {'model': MODEL, 'status': 'started', 'input_tokens': None, 'output_tokens': None, 'cost_usd': None}
        self.calls.append(row)
        started = time.monotonic()
        try:
            response = self.client.chat.completions.create(model=MODEL, messages=[
                {'role': 'system', 'content': CONTRACT.read_text()},
                {'role': 'user', 'content': json.dumps(request, ensure_ascii=False)}], max_tokens=6500)
            u = response.usage
            if u:
                row.update(input_tokens=u.prompt_tokens, output_tokens=u.completion_tokens,
                           cost_usd=(u.prompt_tokens * .1 + u.completion_tokens * .2) / 1_000_000)
            if response.choices[0].finish_reason == 'length':
                raise ValueError('Muse output truncated; draft rejected, no automatic retry')
            raw = response.choices[0].message.content or ''
            (self.output / ('muse-response-' + str(len(self.calls)) + '.txt')).write_text(raw)
            if raw.strip().startswith('```'):
                raw = '\n'.join(raw.strip().splitlines()[1:-1])
            parsed = json.loads(raw)
            row['status'] = 'received'
            return parsed
        except Exception as error:
            # No exception string: provider errors can include keys or request bodies.
            row.update(status='failed', error_type=type(error).__name__)
            raise ValueError('Muse call failed; inspect private usage log, no automatic retry') from None
        finally:
            row['seconds'] = round(time.monotonic() - started, 3)
            write_json(self.output / 'usage.json', {'calls': self.calls, 'rates_per_million': {'input': .1, 'output': .2}})


def build(bundle, contributor, output):
    validate_source(bundle)
    entries = []
    for q in bundle['questions']:
        if q['has_figure']:
            entries.append({'source_id': q['id'], 'status': 'deferred', 'reason': 'source_figure_needs_review'})
            continue
        try:
            draft = contributor.draft({'chapter_title': bundle['chapter_title'], 'source': q,
                                       'example_plan': json.loads((ROOT / 'experiments/qb/exemplar_interactive/example-plan.json').read_text())})
            entries.append(stage_question(bundle, q, draft))
        except (ValueError, KeyError, TypeError, OverflowError, AttributeError) as e:
            entries.append({'source_id': q['id'], 'status': 'rejected', 'reason': str(e)[:1000]})
        write_json(output / 'stage.json', {'schema': SCHEMA, 'chapter_id': bundle['chapter_id'],
                   'chapter_title': bundle['chapter_title'], 'source_kind': bundle['source_kind'],
                   'status': 'in_review', 'entries': entries})
    summary = {'source_count': len(bundle['questions']), 'processed': len(entries),
               **{s: sum(e['status'] == s for e in entries) for s in ('in_review', 'deferred', 'rejected')},
               'paid_calls': len(getattr(contributor, 'calls', [])), 'database_writes': 0}
    write_json(output / 'summary.json', summary)
    return summary


class SmokeContributor:
    """Recorded, original responses. Exercises the same staging path as Muse, offline."""
    def __init__(self):
        self.drafts = json.loads((ROOT / 'experiments/qb/exemplar_interactive/smoke-drafts.json').read_text())
    def draft(self, request):
        return copy.deepcopy(self.drafts[request['source']['id']])


def inspect_chapter(chapter_id):
    from backend.services.interactive_practice_store import rows
    from dotenv import load_dotenv
    load_dotenv(ROOT / '.env')
    items = rows('chapters', 'id,name,subject_id,sequence_order,exemplar_questions,exemplar_answers',
                 filters={'id': 'eq.' + str(UUID(chapter_id))})
    if len(items) != 1:
        raise ValueError('Chapter not found or not visible')
    c = items[0]
    return {'chapter_id': c['id'], 'chapter_title': c['name'],
            'question_pdf_available': bool(c.get('exemplar_questions')),
            'answer_pdf_available': bool(c.get('exemplar_answers')),
            'ready_for_extraction': bool(c.get('exemplar_questions')),
            'missing': [k for k in ('exemplar_questions', 'exemplar_answers') if not c.get(k)],
            'paid_calls': 0, 'database_writes': 0}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    smoke = sub.add_parser('smoke'); smoke.add_argument('--output', required=True)
    inspect = sub.add_parser('inspect'); inspect.add_argument('--chapter', default=CHAPTER_ID)
    author = sub.add_parser('author'); author.add_argument('--source', required=True); author.add_argument('--output', required=True)
    author.add_argument('--run-paid-muse', action='store_true'); author.add_argument('--max-calls', type=int, default=1)
    args = p.parse_args()
    if args.command == 'inspect':
        result = inspect_chapter(args.chapter)
    elif args.command == 'smoke':
        result = build(json.loads(DEMO.read_text()), SmokeContributor(), private_output(args.output))
        write_json(Path(args.output) / 'usage.json', {'calls': [], 'cost_usd': 0, 'mode': 'offline_fixture'})
    else:
        bundle = validate_source(json.loads(Path(args.source).read_text()))
        if bundle['chapter_id'] != CHAPTER_ID:
            p.error('Setup pilot is restricted to Units and Measurement')
        if not args.run_paid_muse:
            p.error('Authoring makes paid calls; explicitly add --run-paid-muse after owner review')
        if not 1 <= args.max_calls <= 100:
            p.error('--max-calls must be 1–100')
        result = build(bundle, MuseContributor(private_output(args.output), args.max_calls), Path(args.output))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
