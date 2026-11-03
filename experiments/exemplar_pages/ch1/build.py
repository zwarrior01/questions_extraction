"""Build one offline HTML file, including static accessible fallback content."""
import json,html
from pathlib import Path
P=Path(__file__).parent
d=json.loads((P/'questions.json').read_text());esc=lambda x:html.escape(str(x),quote=True)
def term(t):
 import re
 s=t['text'];m=re.fullmatch(r'(-?\d+)/(\d+)',s)
 body=(f'<span class="fraction"><span>{m[1]}</span><span class="sr-only">/</span><span>{m[2]}</span></span>' if m else esc(s))
 return f'<span class="term" data-token="{esc(t["id"])}">{body}</span>'
def flow(m):
 rows=[]
 for i,r in enumerate(m['rows']):
  rel=(r.get('relation','=') if i and m['kind']=='arithmetic' else '')
  rows.append(f'<div class="calcrow" data-row="{i}"><span class="relation" aria-hidden="true">{rel}</span><div class="terms">'+''.join(term(t) for t in r['tokens'])+'</div></div>')
 return '<div class="calculation" data-kind="'+m['kind']+'">'+''.join(rows)+'</div>'
nav='';last=None
for q in d['questions']:
 if q['section']!=last:
  if last:nav+='</div>'
  last=q['section'];nav+=f'<p class="jump-group">{esc(last)}</p><div class="jump-grid">'
 nav+=f'<a href="#q-{q["number"]}">{q["number"]}</a>'
nav+='</div>'
articles=[]
for q in d['questions']:
 a=f'<article class="question" id="q-{q["number"]}" aria-labelledby="title-{q["number"]}"><div class="question-head"><h2 id="title-{q["number"]}">{q["number"]}</h2><span class="section-label">{esc(q["section"])}</span></div><p class="question-text">{esc(q["question"])}</p>'
 if q['options']:
  a+='<ol class="options">'+''.join(f'<li><span class="option-letter">{chr(97+i)}</span><span>{esc(o)}</span></li>' for i,o in enumerate(q['options']))+'</ol>'
 a+=f'<div class="idea"><h3>The idea</h3><p>{esc(q["idea"])}</p></div><h3 class="worked-heading">Work it through</h3>'
 for s in q['steps']:
  a+='<div class="step">'
  if 'prose' in s:a+=f'<p>{esc(s["prose"])}</p>'
  if 'motion' in s:a+=flow(s['motion'])
  if 'figure' in s:a+='<div class="figure"><noscript>Figure available with JavaScript; the full explanation is in the text.</noscript></div>'
  a+='</div>'
 a+=f'<div class="answer"><h3>Answer</h3><p>{esc(q["answer"])}</p></div><a class="back" href="#contents">↑ Question list</a></article>'
 articles.append(a)
notes=''
for key,title in [('disagreements','Disagreements'),('caveats','Source notes & assumptions')]:
 notes+=f'<h3>{title}</h3><ul>'+''.join(f'<li><a href="#q-{n["question"]}">{n["question"]}</a> — {esc(n["text"])}</li>' for n in d[key])+'</ul>'
script='''
const chapter=JSON.parse(document.getElementById('chapter-data').textContent);
const flows=[];
chapter.questions.forEach(q=>{const article=document.getElementById('q-'+q.number);const sections=[...article.querySelectorAll('.step')];q.steps.forEach((s,i)=>{if(s.motion){const element=ChapterTools.calculationFlow(s.motion);element.id='flow-'+q.number+'-'+i;sections[i].querySelector('.calculation').replaceWith(element);flows.push({element,data:s.motion});}if(s.figure){const {tool,...data}=s.figure;sections[i].querySelector('.figure').append(ChapterTools[tool](data));}});});
const controller=ChapterTools.scrollLineage({flows:flows.map(f=>({elementId:f.element.id,data:f.data}))});
window.chapterQA={flows,controller};
const allButton=document.getElementById('all-lines');let showAll=false;
allButton.addEventListener('click',()=>{showAll=!showAll;controller.setAll(showAll);allButton.setAttribute('aria-pressed',String(showAll));allButton.textContent=showAll?'Use scroll motion':'Show all working';});
const reduced=matchMedia('(prefers-reduced-motion: reduce)');function motionPreference(){allButton.disabled=reduced.matches;allButton.textContent=reduced.matches?'All working shown · reduced motion':(showAll?'Use scroll motion':'Show all working');}reduced.addEventListener('change',motionPreference);motionPreference();
const theme=document.getElementById('theme');theme.addEventListener('click',()=>{const dark=document.body.dataset.theme?document.body.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;document.body.dataset.theme=dark?'light':'dark';theme.textContent=dark?'◐':'☀';theme.setAttribute('aria-label',dark?'Switch to dark theme':'Switch to light theme');});
document.getElementById('jump').addEventListener('change',e=>{if(e.target.value){location.hash=e.target.value;controller.refresh();}});
let progressPending=false;addEventListener('scroll',()=>{if(progressPending)return;progressPending=true;requestAnimationFrame(()=>{progressPending=false;const h=document.documentElement;document.documentElement.style.setProperty('--progress',(100*scrollY/(h.scrollHeight-innerHeight))+'%');});},{passive:true});
addEventListener('hashchange',()=>controller.refresh());
'''
out='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="light dark"><meta name="description" content="All 44 NCERT Exemplar Units and Measurement questions, with exact arithmetic and scroll-driven moving calculations."><title>Units and Measurement · All 44 exemplar questions</title><style>'''+(P/'styles.css').read_text()+'''</style></head><body><header class="topbar"><a class="brand" href="#top">PHYSICS<br>FIELDNOTES</a><label class="sr-only" for="jump">Jump to question</label><select id="jump"><option value="">Jump to question</option>'''+''.join(f'<option value="q-{q["number"]}">{q["number"]} · {esc(q["section"])}</option>' for q in d['questions'])+'''</select><button class="theme" id="theme" aria-label="Toggle light and dark theme">◐</button><div class="reading-progress"></div></header><main id="top"><section class="hero"><div class="eyebrow">Class 11 / NCERT Exemplar / Chapter 1</div><h1>Units and<br><em>Measurement.</em></h1><p class="intro">A careful measurement. A meaningful number.<br>Follow every question, one moving calculation at a time.</p><div class="meta"><div><strong>44</strong><span>Questions</span></div><div><strong>2.1–2.44</strong><span>Original numbering</span></div></div><div class="read-guide"><p>Scroll slowly through the working. Watch the numbers move into the next line, combine and settle. Scroll back to trace a step again.</p><p>The exemplar uses chapter-2 question numbers; this page keeps them for easy reference. Exact fractions retain guard digits until the final rounding.</p><button id="all-lines" class="quiet-button" aria-pressed="false">Show all working</button></div></section><details class="contents" id="contents" open><summary>Find a question</summary>'''+nav+'''</details>'''+''.join(articles)+'''<section class="notes" id="source-notes"><div class="eyebrow">Reading the source carefully</div><h2>Assumptions, out in the open.</h2>'''+notes+'''</section><footer>All 44 questions · MCQ I, MCQ II, very short, short and long answers.<br>Source: repository exemplar JSON and stored procedures. The complete page works offline.</footer></main><script id="chapter-data" type="application/json">'''+json.dumps(d,ensure_ascii=False).replace('</',r'<\/')+'''</script><script>'''+(P/'tools.js').read_text()+'''</script><script>'''+script+'''</script></body></html>'''
(P/'index.html').write_text(out)
print('Built',len(out.encode()),'bytes, fully inline')
