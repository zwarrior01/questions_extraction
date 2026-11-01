"""Regenerate the answer ledger from the same authored content as the page."""
import runpy
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ns=runpy.run_path(str(ROOT/'tools/author_content.py'))
lessons=ns['L']
lines=['# Motion in a Straight Line — independent answer ledger', '',
       'All 26 supplied questions are covered. No answer key, API or database was consulted. Original question text and options are retained verbatim in the page bundle.', '',
       '**Disposition:** 19 worked entries; 4 fully held (3.1, 3.2, 3.8, 3.12); 2 conditional results (3.18, 3.24); 1 partial hold (3.23(e)). A conditional calculation is not an unconditional source answer.', '',
       '**Conventions:** option letters are (a), (b), … in the supplied order. Multi-select answers list every selected letter. Plots labelled schematic or normalized do not supply new physical data. Approximate numbers are marked as such.', '',
       '| Question | Answer / disposition | One-line idea | Tool or figure |', '| --- | --- | --- | --- |']
for l in lessons:
    tool='`mline_lab`, mode `'+l['visual']+'`' if l['visual'] else 'Native MathML + written reasoning'
    if l['number'] in ['3.5','3.24']:tool+='; shared `QXEqMotion` arithmetic'
    answer=l['answer']
    if l['number']=='3.23':answer='(a) 100√2 m/s = 360√2 km/h; (b) ≈4.74 × 10⁻³ kg m/s; (c) ≈2.83 × 10⁻⁵ s; (d) ≈168 N; (e) ≈5.3 × 10⁴ N only for simultaneous contact of one estimated layer; mean force held.'
    row=[l['number'],answer,l['idea'],tool]
    lines.append('| '+' | '.join(x.replace('|',r'\|').replace('\n',' ') for x in row)+' |')
lines+=['','## Holds and source-sensitive interpretations','']
for l in lessons:
    if l['hold']:lines.append(f"- **{l['number']}:** {l['hold']}")
lines+=['- **3.19, not silently corrected:** the source says 18 **m/h**. The literal answer is 72000/1501 km travelled and +36/1501 km displacement. If a source correction changes it to 18 km/h, the answer changes to 28.8 km and +14.4 km. Both are explicitly distinguished.',
        '- **3.25:** average velocity is measured from the original start. At open-interval boundaries, acceleration has one-sided limits, not an assigned derivative. The arrival is during the fourth climb, at 19.9587470834 s = 3.3264578472 six-second cycles.',
        '- **3.26:** g is left symbolic. The positive gap is first-ball height minus second-ball height; g = 10 m/s² is an explicitly optional numerical example.', '', '## Derivations', '']
for l in lessons:
    lines += [f"### {l['number']} — {l['title']}", '', '**Result:** '+l['answer'], '', '**Idea:** '+l['idea'], '']
    if l['caveat']:lines+=['**Model / source note:** '+l['caveat'],'']
    for step in l['steps']:lines+=['**'+step['title']+'.** '+step['text'],'']
    if l['why']:lines+=['**Option check:**','']+['- '+w for w in l['why']]+['']
    lines+=['**Carry forward:** '+l['takeaway'],'']
lines+=['Testability: Node content/SVG checks, Python exact-physics checks, and Chromium/Playwright browser checks were run; direct file:// navigation was blocked by managed browser policy, so browser checks used only a loopback static server. Safari, Firefox, physical phones, screen readers, and real weak-connection performance were not tested.','']
(ROOT/'ANSWERS.md').write_text('\n'.join(lines))
