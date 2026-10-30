"""Write all three Real Numbers notes. No model calls, database writes, or deployment.

Run from the repository root:
    python experiments/notes_gen/claude_notes/math10_ch1/run.py
    python experiments/notes_gen/claude_notes/check_chapter.py cfdcaeb3-6a9e-47f8-a52b-060540f3fa68 --fix
"""
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(ROOT/'experiments/notes_gen'))

import build
import notes_core as core
from t11 import NOTE as INTRODUCTION
from t12 import NOTE as ARITHMETIC
from t13 import NOTE as IRRATIONALS

out=ROOT/build.OUT
out.mkdir(parents=True,exist_ok=True)
for note in [INTRODUCTION,ARITHMETIC,IRRATIONALS]:
    note=core.balance_answers(note)
    path=out/(note['topic']['number']+'.note.json')
    path.write_text(json.dumps(note,ensure_ascii=False,indent=1),encoding='utf-8')
    print(path.relative_to(ROOT))
