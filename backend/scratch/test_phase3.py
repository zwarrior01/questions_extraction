import os
import json
from dotenv import load_dotenv

load_dotenv('backend/.env')

from backend.services.verification_batch_service import (
    build_verifier_system_prompt,
    clean_json_response,
    submit_verification_batch,
    poll_and_process_batches,
    process_corrections
)

print('=== 1. Testing System Prompt & Response Cleaning ===')
sys_prompt = build_verifier_system_prompt()
assert '<scratchpad>' in sys_prompt
assert 'verified' in sys_prompt
assert 'derived_answer' in sys_prompt
assert 'remarks' in sys_prompt
print('System Prompt assertions passed!')

sample_resp = '<scratchpad>Deriving from F=ma... Option A is correct.</scratchpad>\n```json\n{"verified": true, "derived_answer": "A", "remarks": "Mathematically sound."}\n```'
cleaned = clean_json_response(sample_resp)
print('Cleaned response:', cleaned)
parsed = json.loads(cleaned)
assert parsed['verified'] is True
assert parsed['derived_answer'] == 'A'
print('Cleaned response parsed successfully!')

print('\n=== 2. Testing submit_verification_batch (Idle Queue) ===')
sub_res = submit_verification_batch()
print('Submit batch result (when queue is empty):', sub_res)

print('\n=== 3. Testing poll_and_process_batches (Idle Queue) ===')
poll_res = poll_and_process_batches()
print('Poll batches result:', poll_res)

print('\n=== 4. Testing process_corrections (Idle Queue) ===')
corr_res = process_corrections()
print('Corrections result:', corr_res)

print('\nPhase 3 Verification Service tested successfully!')
