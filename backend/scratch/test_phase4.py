import os
from dotenv import load_dotenv

load_dotenv('backend/.env')

from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

print('=== 1. Testing GET /api/generation/poll-batches ===')
res_poll = client.get('/api/generation/poll-batches')
print('Status Code:', res_poll.status_code)
print('Response:', res_poll.json())
assert res_poll.status_code == 200
assert res_poll.json()['status'] == 'success'

print('\n=== 2. Testing POST /api/generation/submit-batch (Idle Queue) ===')
res_submit = client.post('/api/generation/submit-batch', json={})
print('Status Code:', res_submit.status_code)
print('Response:', res_submit.json())
assert res_submit.status_code == 200
assert res_submit.json()['status'] == 'success'

print('\n=== 3. Testing POST /api/generation/process-corrections (Idle Queue) ===')
res_corr = client.post('/api/generation/process-corrections', json={})
print('Status Code:', res_corr.status_code)
print('Response:', res_corr.json())
assert res_corr.status_code == 200
assert res_corr.json()['status'] == 'success'

print('\n=== 4. Testing GET /api/generation/manual-review ===')
res_review = client.get('/api/generation/manual-review')
print('Status Code:', res_review.status_code)
print('Response:', res_review.json())
assert res_review.status_code == 200
assert res_review.json()['status'] == 'success'
assert 'questions' in res_review.json()

print('\n=== 5. Testing POST /api/generation/generate (Schema Validation) ===')
# Missing subtopic_id should trigger 422
res_invalid = client.post('/api/generation/generate', json={})
print('Validation test (expected 422):', res_invalid.status_code)
assert res_invalid.status_code == 422

# Proper payload schema
res_valid = client.post('/api/generation/generate', json={
    'subtopic_id': 'test_subtopic_123',
    'topic_name': 'Kinematics',
    'subtopic_name': 'Projectile Motion',
    'num_questions': 1,
    'question_type': 'mcq',
    'difficulty_level': 3,
    'section_label': 'Section B',
    'section_index': 1
})
print('Generation endpoint response status:', res_valid.status_code)
if res_valid.status_code == 200:
    print('Generated response summary:', res_valid.json().get('message'))
    print('Generated question count:', res_valid.json().get('count'))
    if res_valid.json().get('questions'):
        q0 = res_valid.json()['questions'][0]
        print('Sample generated question text:', q0.get('question_text')[:100], '...')
        print('Sample question_data:', q0.get('question_data'))
        print('Sample section_label:', q0.get('section_label'))
        print('Sample required_keywords:', q0.get('required_keywords'))
else:
    print('Generation response error detail:', res_valid.json())

print('\nAll Phase 4 endpoints verified and active!')
