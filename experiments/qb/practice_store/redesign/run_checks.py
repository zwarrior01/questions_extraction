"""Bounded checks; detailed stdout/stderr kept in scratch, summaries only."""
import json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
LOGS=Path(os.environ.get('QB_GUIDED_LOGS','/tmp/qx-guided-checks'));LOGS.mkdir(parents=True,exist_ok=True)
commands={
 'python_existing':[sys.executable,'experiments/notes_gen/tests/test_llm_case_authoring.py'],
 'python_core':[sys.executable,'experiments/notes_gen/tests/test_llm_case_core.py'],
 'python_store':[sys.executable,'experiments/notes_gen/tests/test_interactive_practice_store.py'],
 'python_guided':[sys.executable,'experiments/notes_gen/tests/test_case_guided.py'],
 'node_existing':['node','experiments/notes_gen/tests/llm_case_flow.test.js'],
 'node_core':['node','experiments/notes_gen/tests/llm_case_core.test.js'],
 'node_guided':['node','experiments/notes_gen/tests/case_guided.test.js'],
 'check_existing':[sys.executable,'experiments/qb/case_authoring/check.py'],
 'check_core':[sys.executable,'experiments/qb/case_authoring/core/check.py'],
 'check_guided':[sys.executable,'experiments/qb/practice_store/redesign/check.py'],
 'math_existing':['node','experiments/qb/case_authoring/audit_math.js','bank.reviewed.json',str(LOGS/'math-existing.json')],
 'math_core':['node','experiments/qb/case_authoring/audit_math.js','core/bank.json',str(LOGS/'math-core.json')],
 'math_guided':['node','experiments/qb/case_authoring/audit_math.js','../../../frontend/notes/data/qb/case-pilot/redesign/phase1-bank.v2.json','../practice_store/redesign/math-audit.json'],
}
results={}
for name,cmd in commands.items():
 with (LOGS/(name+'.log')).open('w') as out:run=subprocess.run(cmd,cwd=ROOT,stdout=out,stderr=subprocess.STDOUT)
 results[name]=run.returncode
 print(name+': '+('PASS' if run.returncode==0 else 'FAIL'),flush=True)
(LOGS/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
raise SystemExit(any(results.values()))
