"""Owner-facing comparison from actual old/new blueprint versions; no API calls."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3];BASE=ROOT/'frontend/notes/data/qb/case-pilot'
old={f['id']:f for fn in ['bank.json','core-bank.json'] for f in json.loads((BASE/fn).read_text())['families']}
new=json.loads((BASE/'redesign/phase1-bank.v2.json').read_text())
counts=[];options=[]
for f in new['families']:
 prev=old[f['id']]
 if f.get('kind')=='decision':
  for c in f['items']:
   before=next(x for x in prev['items'] if x['id']==c['id']);n=len(c['steps']);counts.append({'family':f['id'],'variant':c['id'],'old_version':prev['version'],'new_version':f['version'],'responses_before':len(before['steps']),'responses_after':n,'tabs_after':n,'tap_type_check_actions_before':2*len(before['steps']),'tap_type_check_actions_after':2*n})
   for s in c['steps']:
    prior=next(x for x in before['steps'] if x['id']==s['id']);removed=[x for x in prior['choices'] if x not in s['choices']];added=[{'option':x,'reason':s['reasons'][k]} for k,x in enumerate(s['choices']) if x not in prior['choices']]
    options.append({'family':f['id'],'case':c['id'],'step':s['id'],'removed_or_rephrased':removed,'replacement_options':added,'all_current_reasons':dict(zip(s['choices'],s['reasons']))})
 else:
  for v in f['variants']:
   prior=next(x for x in prev['variants'] if x['id']==v['id']);slots_old=len(prior['givens'])+len(prior['targets']);slots_new=len(v['givens'])+len(v['targets']);n=len(v['presentation']['steps']);formula=sum(bool(s.get('formula')) for s in v['presentation']['steps']);before_steps=len(prior['steps'])
   counts.append({'family':f['id'],'variant':v['id'],'old_version':prev['version'],'new_version':f['version'],'responses_before':slots_old+3*before_steps,'responses_after':slots_new+n+formula,'tabs_after':1+n,'tap_type_check_actions_before':slots_old+7*before_steps+1,'tap_type_check_actions_after':2*slots_new+3*n+formula+2})
   options.append({'family':f['id'],'variant':v['id'],'removed_actions':'All '+str(before_steps)+' separate substitution-choice questions; substituted values are shown only in worked steps.','remaining_formula_choices':[s['id'] for s in v['presentation']['steps'] if s.get('formula')]})
  for c in f['cases']:
   before=next(x for x in prev['cases'] if x['id']==c['id'])
   for v in f['variants']:
    options.append({'family':f['id'],'case':c['id'],'variant':v['id'],'old_final_options':before['options'][v['id']],'new_final_options':c['options'][v['id']]})
(HERE/'comparison.json').write_text(json.dumps({'action_definition':'Required responses count variable/value matches, relation choices and numeric answers. Gesture counts additionally count two taps per value/slot pair, a givens check, a numeric entry and check, and Next/Finish presses. Optional help/retries and page/question selection are excluded.','counts':counts,'option_edits':options},ensure_ascii=False,indent=2)+'\n')
rows=['| Family / variant | Required responses, before → after | Tap/type/check actions, before → after | Tabs after |','|---|---:|---:|---:|']
for r in counts:rows.append(f"| {r['family']} / {r['variant']} | {r['responses_before']} → {r['responses_after']} | {r['tap_type_check_actions_before']} → {r['tap_type_check_actions_after']} | {r['tabs_after']} |")
text='''# Phase 1: Guided Solve owner review

**Stop here for owner review.** Five new family versions, 22 questions (15 numerical, 7 decision), all `in_review`. No paid model API calls. The other 102 questions are unchanged and await Phase 2. No database migration, insert, approval, deploy or merge was performed.

## Try the page

From the repository root:

```sh
python3 -m http.server 8014 --bind 127.0.0.1 --directory frontend
```

Open **http://localhost:8014/notes/case-guided.html**. Pick a question and use **On your own** or **Dark theme**. Internet access to the existing KaTeX CDN is needed for normal maths rendering; tests used local KaTeX. This static preview does not call the database or a model. Earlier questions and saved attempts reopen at `http://localhost:8014/notes/llm-case-pilot.html`.

## What changed

- The card, tab, chips, help and answer layout reuse `solve-guided.css` (design A). Neither `solve-guided.js` nor its browser calculation chains are loaded.
- Givens use value cards and quantity slots: at most six slots, and only asked quantities get `?`. Cards show bare values so unique units cannot identify the answer; full units stay in the question and confirmed chips. Equal given values can use the same card. No invented distractor cards.
- Each numerical tab teaches one physics idea. Formula choice appears only where it teaches projection or the sign/factor in vertical displacement. Substitution choices are removed; every tab has a hint, worked reveal and **Use the worked value and go on**.
- Range now asks for time then range, showing component substitutions in the worked steps. Obstacle clearance has four tabs, with time and height as intermediates rather than extra requested answers.
- Question stems use real objects and KaTeX-formatted values/units. Given phrases are highlighted; only the asked phrase is underlined. Clearance uses `Δh`.
- Decision tabs have three or four plausible options and immediate one-line wrong-choice reasons. Zero velocity is retained **only at the highest point**, where it is a real misconception about the surviving horizontal component. “Every angle” and arbitrary clearance multipliers are removed.
- On your own shows neither tabs nor help before submission. No tolerance applies. Wrong attempts and first-attempt outcome are retained separately. New attempts preserve the exact plan and current progress in the browser.

## Measured interaction comparison

Required responses count matches, relation choices and numeric answers. Gesture totals also count two card/slot taps, Check, typing and Next/Finish. Optional hints/retries and choosing a question/mode are excluded. The new component exercise has one extra gesture because matching uses two taps; we are not claiming that every question has fewer clicks.

'''+ '\n'.join(rows)+'''

`comparison.json` contains every removed/rephrased decision option, new one-line reasons, old/new final numerical options and variant-by-variant counts. `option-changes.json` summarises editorial decisions.

## Before / after

Desktop and 390 px phone captures show the same initial question in each version. All images are in `screenshots/`; before captures use the unchanged legacy renderer.

'''
for fid in ['components','projectile','core_obstacle','core_motion_reasoning','core_feasibility']:
 text+=f"- **{fid}:** [before desktop](screenshots/{fid}-before-desktop.png) · [after desktop](screenshots/{fid}-after-desktop.png) · [before phone](screenshots/{fid}-before-phone.png) · [after phone](screenshots/{fid}-after-phone.png)\n"
text+='''
[Dark phone](screenshots/dark-after-phone.png) · [Dark desktop](screenshots/dark-after-desktop.png) · [Formula step on a dark phone](screenshots/components-solving-dark-phone.png).

## Data and compatibility

The bank `frontend/notes/data/qb/case-pilot/redesign/phase1-bank.v2.json` adds literal highlight phrases, a physics step plan, optional formula choices/reasons, per-case checked mistakes and step figures. It retains old mathematical trace fields for offline checking; those substitution-choice fields are never displayed. Existing banks/renderers are byte-identical to `2d00557`. New family versions are components v3, projectile v3, obstacle v3, motion reasoning v2 and feasibility v2.

`compile.js` now substitutes these five new versions in the dry-run package: 22 schema-v2 plans plus 102 unchanged schema-v1 plans, 124 total. `--legacy` still packages the original versions. IDs remain family/case/variant based with a new version; subtopic mappings do not change. The unapplied SQL accepts versions 1 and 2 and rejects incomplete v2 payloads. The new DB reader verifies snapshots, admits only permitted statuses, and displays only the 22 converted plans; it explicitly reports the 102 deferred questions. Missing tables stay visible errors. The static review page is the intended Phase 1 entry.

## Verification

See `CHECKS.json`, `validation.json` and `math-audit.json` for exact results. Independent Python recomputes numerical values and decision keys; `trace.py` checks 189 new mathematical traces and rejects wrong-method coincidences. The maths audit checks 252 new rendered expressions. Tests include deliberately altered data, wrong answers inside the 5% band, unit suffixes, wrong signs, near-zero safety, two misses followed by reveal, local progress reopening, all 22 guided flows, mixed DB delivery, and phone/dark layouts. Old relevant Python/Node/browser suites are also run. PostgreSQL/RLS is tested only in isolated PGlite; no live SQL is executed. Importer dry runs are compared byte for byte and by content hashes.

## Boundaries and next phase

Everything remains `in_review` and needs owner review. The 5% practice band is used only where declared in guided data. Browser storage is local practice history, not cross-device records. Answers are supplied to the browser, so this is practice delivery. No exam-difficulty or institute-equivalence claim is added.

**Phase 2 has not started.** After owner approval: convert the remaining families, reuse this contract/checker, then rerun the dry run. Live database loading, deployment and approval remain separate decisions.

**Muse:** 0 calls, 0 input tokens, 0 output tokens, $0.00. No other paid model API calls. Codex billing/usage cannot be measured here and is not reported as zero.
'''
(HERE/'README.md').write_text(text)
print(json.dumps({'comparisons':len(counts),'option_edit_records':len(options),'paid_calls':0}))
