(function(){
  'use strict';
  const {source,lessons}=window.MLINE_DATA, T=window.MLineText, $=s=>document.querySelector(s);
  // Keep long equations locally scrollable rather than letting them widen a phone.
  const rich=s=>T.rich(s).replace(/<math /g,'<span class="math-wrap"><math ').replace(/<\/math>/g,'</math></span>');
  const text=T.esc, storageKey='mline-free-design-v1';
  let progress={reviewed:[],last:null}, current=null, revealed=false, selected=[], frame=0, playing=false, at=0, filter='all';
  try{const p=JSON.parse(localStorage.getItem(storageKey)||'{}');if(Array.isArray(p.reviewed))progress.reviewed=p.reviewed.filter(n=>lessons.some(l=>l.number===n));if(lessons.some(l=>l.number===p.last))progress.last=p.last;}catch(_){}
  function save(){try{localStorage.setItem(storageKey,JSON.stringify(progress));}catch(_){} }
  function stop(){cancelAnimationFrame(frame);playing=false;const b=$('#play');if(b){b.textContent='▶︎ Play';b.setAttribute('aria-pressed','false');}}
  const needsCheck=l=>l.status!=='solved';
  const status=l=>({held:'Source needed',conditional:'Conditional result',partial:'Part held',solved:'Worked solution'}[l.status]);
  const badge=l=>`<span class="badge${needsCheck(l)?' warn':''}">${status(l)}</span>`;
  function home(){
    current=null;stop();$('#bottom').hidden=true;document.title='Motion, understood · Straight Line';
    const n=lessons.filter(l=>!needsCheck(l)).length;
    $('#main').innerHTML=`<section class="home-hero"><div><p class="eyebrow">NCERT Exemplar · Class 11 Physics</p><h1>See the motion.<br><em>Understand<br>the maths.</em></h1><p class="lead">Motion in a Straight Line, one idea at a time. Make a prediction, move the clock, then follow the reasoning.</p><div class="home-actions"><a class="primary button-link" href="#3.5">Start with a round trip →</a>${progress.last?`<a href="#${progress.last}">Resume ${progress.last}</a>`:''}</div></div><div class="home-art"><svg viewBox="0 0 340 240" role="img" aria-label="A particle travels from 4 metres to 0 and back. Distance 8 metres; displacement zero."><path d="M45 158 H295" stroke="#a4b7a6" stroke-width="2"/><path d="M285 100 Q165 5 55 100" fill="none" stroke="#146857" stroke-width="3"/><path d="M55 118 Q165 213 285 118" fill="none" stroke="#3667a6" stroke-width="3"/><path d="m60 87 -5 13 15 -2 M270 115 l15 3 -5 13" fill="none" stroke="#146857" stroke-width="3"/><circle cx="285" cy="153" r="9" fill="#146857"/><g font-family="system-ui" font-size="14" fill="#243830"><text x="44" y="181">0</text><text x="273" y="181">4 m</text><text x="129" y="35">4 m out</text><text x="127" y="215">4 m back</text></g></svg><p>A round trip is more than zero.<br><strong>Distance ≠ displacement.</strong></p></div></section><div class="stats"><div><strong>26</strong><span>questions considered</span></div><div><strong>${n}</strong><span>worked without source holds</span></div><div><strong>${26-n}</strong><span>source or assumption checks</span></div><div><strong>${progress.reviewed.length}</strong><span>marked reviewed on this device</span></div></div><div class="section-head"><h2>Find the idea you need</h2><button class="quiet" id="all-questions">Browse in textbook order →</button></div><div class="topic-grid">${[
      ['01 / THE JOURNEY','Distance & displacement','Follow the path. Keep the endpoints.','3.5'],
      ['02 / THE CHANGE','Signs & turning points','Position, velocity and acceleration tell different stories.','3.9'],
      ['03 / THE CLOCK','Rates & averages','Add the right quantities before you divide.','3.4'],
      ['04 / THE PICTURE','Reading motion graphs','Height, slope and area each have a job.','3.22'],
      ['05 / THE COMPARISON','Relative motion','Two motions. One time. Subtract what is shared.','3.21'],
      ['06 / THE CHALLENGE','A repeated climb','Know when to stop a repeating process.','3.25']
    ].map(([n,t,d,id])=>`<a href="#${id}" class="topic-card"><span class="topic-num">${n}</span><h3>${t} ↗</h3><p>${d}</p></a>`).join('')}</div><p class="home-foot small">Everything runs locally, including the figures. No account, connection or timer needed. Your review marks stay in this browser when local storage is available. Questions with missing evidence stay visibly unkeyed.</p>`;
    $('#all-questions').onclick=openMap;
  }
  function question(id){
    stop();current=lessons.find(l=>l.number===id);if(!current){home();return;}
    const l=current,q=source.questions.find(q=>q.number===id);revealed=false;selected=[];at=0;progress.last=id;save();
    document.title=`${id} · ${l.title} · Motion, understood`;
    const multi=q.type==='mcq_multi', selectable=(q.type==='mcq'||multi)&&l.key.length>0;
    $('#main').innerHTML=`<div class="lesson-meta"><p class="eyebrow">${text(l.topic)} · ${id} / 3.26</p>${badge(l)}${progress.reviewed.includes(id)?'<span class="badge done">Reviewed</span>':''}</div><h1>${text(l.title)}</h1><p class="lesson-deck">${text(l.idea)}</p><section class="question" aria-labelledby="q-label"><h2 id="q-label">THE QUESTION · ${text(q.section)}${multi?' · choose all that apply':''}</h2><p class="source-text">${rich(q.text)}</p>${q.figure_note?`<p class="source-note"><strong>${text(q.figure_label||'Source figure')}:</strong> ${rich(q.figure_note)}${l.status==='held'?' The original image is not supplied.':''}</p>`:''}${q.options.length?`<div class="options" role="group" aria-label="${selectable?'Your answer choices':'Source choices'}">${q.options.map((o,i)=>selectable?`<button class="option" data-choice="${i}" aria-pressed="false"><span class="option-letter">${String.fromCharCode(97+i)}</span><span>${rich(o)}</span></button>`:`<div class="option"><span class="option-letter">${String.fromCharCode(97+i)}</span><span>${rich(o)}</span></div>`).join('')}</div>`:''}<p class="attempt-note">${selectable?'Make a choice, or go straight to the explanation. Nothing is timed or scored.':needsCheck(l)?'Read the source check before using a numerical or option answer.':'Pause here and try it on paper if you like.'}</p></section><aside class="think"><span class="spark" aria-hidden="true">?</span><p><strong>Before the working</strong>${text(l.prompt)}</p></aside>${l.hold?`<aside class="hold-note"><p class="eyebrow">Source check</p><p>${text(l.hold)}</p></aside>`:''}<div class="reveal-row"><button id="reveal" class="primary">${l.status==='held'?'Read what can be established':'Show the explanation'}</button><span class="small">Read at your pace. Keep every step.</span></div><section id="working" aria-label="Worked explanation" hidden></section>`;
    document.querySelectorAll('[data-choice]').forEach(b=>b.onclick=()=>{if(revealed)return;const i=+b.dataset.choice;selected=multi?(selected.includes(i)?selected.filter(n=>n!==i):[...selected,i]):[i];document.querySelectorAll('[data-choice]').forEach(c=>c.setAttribute('aria-pressed',String(selected.includes(+c.dataset.choice))));});
    $('#reveal').onclick=reveal;bottom();
  }
  function bottom(){
    const i=lessons.indexOf(current);$('#bottom').hidden=false;
    $('#bottom').innerHTML=`<button id="prev" aria-label="Previous question" ${i===0?'disabled':''}>← Prev</button><span class="position">${current.number}</span><button class="primary grow" id="bottom-action">${revealed?'Next question →':current.status==='held'?'Read source check':'Show explanation'}</button>${revealed?'':`<button id="skip-next" aria-label="Next question" ${i===25?'disabled':''}>Next →</button>`}`;
    $('#prev').onclick=()=>navigate(lessons[i-1].number);
    $('#bottom-action').onclick=()=>{if(!revealed){reveal();$('#working').scrollIntoView({block:'start'});}else if(i<25)navigate(lessons[i+1].number);else{location.hash='';}};
    if(revealed&&i===25)$('#bottom-action').textContent='Back to chapter';
    if($('#skip-next'))$('#skip-next').onclick=()=>navigate(lessons[i+1].number);
  }
  function reveal(){
    if(revealed)return;revealed=true;const l=current;$('#reveal').parentElement.hidden=true;
    document.querySelectorAll('[data-choice]').forEach(b=>{if(l.key.includes(+b.dataset.choice)){b.classList.add('correct');b.lastElementChild.insertAdjacentHTML('beforeend','<small class="choice-state">✓ Correct option</small>');}else if(selected.includes(+b.dataset.choice)){b.classList.add('chosen-wrong');b.lastElementChild.insertAdjacentHTML('beforeend','<small class="choice-state">Your choice</small>');}b.setAttribute('aria-disabled','true');});
    let feedback='';if(selected.length&&l.key.length){const right=selected.length===l.key.length&&selected.every(n=>l.key.includes(n));feedback=`<p class="feedback">${right?'Your choice matches. Follow the reasoning to make it reusable.':'Compare your choice with the reasoning below. The useful part is finding which idea changes it.'}</p>`;}
    const steps=l.steps.map(s=>`<section class="step"><h3>${text(s.title)}</h3><p>${rich(s.text)}</p></section>`).join('');
    const arithmetic=l.number==='3.5'?'4+4':l.number==='3.24'?'72/3.6':null;
    $('#working').innerHTML=`${feedback}<div class="answer${needsCheck(l)?' conditional':''}"><p class="eyebrow">${needsCheck(l)?'What we can conclude':'The result'}</p><p>${rich(l.answer)}</p></div>${l.caveat?`<p class="small caveat">${rich(l.caveat)}</p>`:''}<div class="explain-layout${l.visual?'':' no-visual'}">${l.visual?`<section class="visual" aria-label="Interactive motion illustration"><div class="visual-head"><p class="eyebrow">${text(window.MLineLab.modes[l.visual].title)}</p><span class="live">Explore</span></div><div class="figure-wrap" id="figure"></div><div class="scrub"><label for="clock"><span>${text(window.MLineLab.modes[l.visual].label)}</span><output id="clock-value" for="clock">0</output></label><input id="clock" type="range" min="0" max="${window.MLineLab.modes[l.visual].end}" step="any" value="0"><div class="scrub-row"><button id="play" aria-pressed="false">▶︎ Play</button><button id="reset">↺ Reset</button><button id="end">End</button></div></div><div class="readouts" id="readouts"></div><p id="visual-caption" class="visual-caption"></p></section>`:''}<div class="steps">${steps}</div></div>${arithmetic?`<details class="eq-box"><summary>Trace the arithmetic: ${text(arithmetic.replace('*',' × ').replace('/',' ÷ '))}</summary><div id="equation"></div><label class="small" for="eq-progress">Move from the expression to its simplified value</label><input id="eq-progress" type="range" min="0" max="1" step="0.01" value="0"></details>`:''}${l.why.length?`<details class="why"><summary>Check every option</summary><ul>${l.why.map(w=>`<li>${rich(w)}</li>`).join('')}</ul></details>`:''}<aside class="takeaway"><p class="eyebrow">Take this to the next question</p><p>${text(l.takeaway)}</p></aside>${l.check?`<section class="transfer"><p class="eyebrow">A small change. Same idea.</p><h3>${text(l.check.q)}</h3><div class="transfer-options" role="group" aria-label="Apply the idea">${l.check.options.map((o,i)=>`<button data-transfer="${i}" aria-pressed="false">${text(o)}</button>`).join('')}</div><p class="transfer-feedback" id="transfer-feedback" role="status"></p></section>`:''}<button id="review" class="review-button" aria-pressed="${progress.reviewed.includes(l.number)}">${progress.reviewed.includes(l.number)?'✓ Marked reviewed':'Mark this question reviewed'}</button><p class="small">This is your own review mark, not a correctness score.</p>`;
    $('#working').hidden=false;
    if(l.visual){renderClock();$('#clock').oninput=()=>{stop();at=+$('#clock').value;renderClock();};$('#play').onclick=play;$('#reset').onclick=()=>{stop();at=0;renderClock();};$('#end').onclick=()=>{stop();at=window.MLineLab.modes[l.visual].end;renderClock();};}
    if(arithmetic){const plan=window.QXEqMotion.plan(arithmetic);const draw=()=>{$('#equation').innerHTML=window.QXEqMotion.svg(plan,+$('#eq-progress').value*plan.moves.length);};$('#eq-progress').oninput=draw;draw();}
    document.querySelectorAll('[data-transfer]').forEach(b=>b.onclick=()=>{const n=+b.dataset.transfer;document.querySelectorAll('[data-transfer]').forEach(c=>c.setAttribute('aria-pressed',String(c===b)));$('#transfer-feedback').textContent=(n===l.check.correct?'Yes. ':'Try that idea again. ')+l.check.why;});
    $('#review').onclick=()=>{const checked=progress.reviewed.includes(l.number);progress.reviewed=checked?progress.reviewed.filter(n=>n!==l.number):[...progress.reviewed,l.number];save();$('#review').setAttribute('aria-pressed',String(!checked));$('#review').textContent=checked?'Mark this question reviewed':'✓ Marked reviewed';$('#notice').textContent=checked?'Review mark removed.':'Question marked reviewed on this device.';};
    bottom();
  }
  function renderClock(){
    const mode=current.visual, end=window.MLineLab.modes[mode].end;at=Math.max(0,Math.min(at,end));
    const st=window.MLineLab.state(mode,at);$('#figure').innerHTML=window.QXFigures.render('mline_lab',{mode,at},{id:'motion-'+current.number.replace('.','-')});
    $('#clock').value=at;$('#clock-value').textContent=at.toFixed(2);$('#clock').setAttribute('aria-valuetext',at.toFixed(2)+'; '+st.read.map(r=>r.join(': ')).join('; '));
    $('#readouts').innerHTML=st.read.map(([name,value])=>`<div class="readout"><small>${text(name)}</small><strong>${text(value)}</strong></div>`).join('');$('#visual-caption').textContent=st.say;
  }
  function play(){
    if(playing){stop();return;}
    const end=window.MLineLab.modes[current.visual].end;
    if(matchMedia('(prefers-reduced-motion: reduce)').matches){at=Math.min(end,at+end/8);renderClock();return;}
    if(at>=end)at=0;playing=true;$('#play').textContent='Ⅱ Pause';$('#play').setAttribute('aria-pressed','true');let last=performance.now();
    function tick(now){if(!playing)return;at+=(now-last)/1000*end/10;last=now;renderClock();if(at>=end){stop();return;}frame=requestAnimationFrame(tick);}frame=requestAnimationFrame(tick);
  }
  function navigate(id){location.hash=id;}
  function openMap(){filter='all';$('#search').value='';document.querySelectorAll('[data-filter]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.filter==='all')));renderMap();$('#chapter').showModal();$('#search').focus();}
  function renderMap(){const query=$('#search').value.toLowerCase().trim();const items=lessons.filter(l=>(filter==='all'||(filter==='review'?needsCheck(l):!needsCheck(l)))&&`${l.number} ${l.title} ${l.topic} ${l.idea}`.toLowerCase().includes(query));$('#map-count').textContent=`${items.length} question${items.length===1?'':'s'}`;$('#map-list').innerHTML=items.length?items.map(l=>`<a class="map-item${current===l?' active':''}" href="#${l.number}"${current===l?' aria-current="page"':''}><span class="num">${l.number}</span><span><strong>${text(l.title)}</strong><small>${status(l)}${progress.reviewed.includes(l.number)?' · Reviewed':''}</small></span></a>`).join(''):'<p>No matching questions. Try a number or a shorter word.</p>';$('#map-list').querySelectorAll('a').forEach(a=>a.onclick=()=>$('#chapter').close());}
  $('#browse').onclick=openMap;$('#close-map').onclick=()=>$('#chapter').close();$('#search').oninput=renderMap;document.querySelectorAll('[data-filter]').forEach(b=>b.onclick=()=>{filter=b.dataset.filter;document.querySelectorAll('[data-filter]').forEach(c=>c.setAttribute('aria-pressed',String(c===b)));renderMap();});
  $('#chapter').addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();$('#chapter').close();}});
  $('#chapter').addEventListener('close',()=>$('#browse').focus());
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  function route(){const id=location.hash.slice(1);if(lessons.some(l=>l.number===id))question(id);else home();window.scrollTo(0,0);$('#main').focus({preventScroll:true});}
  window.addEventListener('hashchange',route);route();
})();
