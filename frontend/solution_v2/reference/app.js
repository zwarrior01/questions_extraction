(function () {
  'use strict';
  const $ = s => document.querySelector(s), F = window.QXFigures;
  const paths = {
    book: 'M3 4q4-2 9 1q5-3 9-1v15q-4-2-9 1q-5-3-9-1ZM12 5v15M1 6v15q5-2 11 1q6-3 11-1V6',
    bookmark: 'M6 3h12v19l-6-4-6 4Z', more: 'M12 4h.01M12 12h.01M12 20h.01', back: 'M20 12H4m7-7-7 7 7 7', forward: 'M4 12h16m-7-7 7 7-7 7',
    cube: 'm12 2 10 5v10l-10 5-10-5V7Zm0 10 10-5M12 12 2 7m10 5v10', image: 'M3 3h18v18H3Zm0 13 6-6 4 4 3-3 5 5M16 7h.01',
    hand: 'M9 12V4a2 2 0 0 1 4 0v7l1-2h3l3 4-2 8H9l-5-7a2 2 0 0 1 3-2l2 2', info: 'M12 11v6m0-10h.01M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0',
    bulb: 'M9 18h6m-6 3h6M8 15a7 7 0 1 1 8 0l-1 3H9ZM12 1V0M3 4 1 2m20 2 2-2', clipboard: 'M8 4H4v18h16V4h-4M8 2h8v5H8Zm0 10h8m-8 5h8',
    target: 'M22 12a10 10 0 1 1-10-10m6 10a6 6 0 1 1-6-6m0 6 9-9m-4 0h4v4', play: 'm8 4 13 8-13 8Z', pause: 'M8 4v16M16 4v16',
    audio: 'M4 9h4l5-5v16l-5-5H4Zm12-2q5 5 0 10m3-13q8 8 0 16', close: 'm5 5 14 14M19 5 5 19', check: 'm5 12 5 5L20 7', replay: 'M4 10a8 8 0 1 1 1 8M4 3v7h7', up: 'M12 21V3m-6 6 6-6 6 6', arrow: 'M3 12h18m-6-6 6 6-6 6', calculator: 'M5 2h14v20H5Zm3 3h8v4H8Zm0 8h1m4 0h1m-6 4h1m4 0h1', rocket: 'M7 14 4 10l5-1q2-6 12-6 0 10-6 12l-1 5-4-3M6 18l-3 3m7-7 7-7'
  };
  const icon = name => `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${paths[name] || paths.clipboard}"/></svg>`;
  function icons(root = document) { root.querySelectorAll('[data-icon]').forEach(e => e.innerHTML = icon(e.dataset.icon)); }
  let step = 0, progress = 0, scale = 1, playing = false, frame = 0, speed = 1, focused = '';
  const titles = ['Identify the forces', 'Resolve the force', 'Normal reaction, friction & net force', 'Find the acceleration', 'The complete picture'];
  const durations = [8, 12, 16, 10, 8];
  const q = (key, text) => `<button class="quantity" data-link="${key}">${text}</button>`;
  const card = (title, content, kind = '', sym = 'clipboard') => `<section class="card ${kind}"><h2>${icon(sym)}${title}</h2>${content}</section>`;
  const eq = s => `<span class="equation">${s}</span>`;
  const row = (key, title, a, b, sym) => `<div class="calculation-row"><button class="calculation-label" data-link="${key}">${icon(sym)}${title}</button><div>${eq(a)}${eq(b)}</div></div>`;
  let maths = [];
  function content() {
    const k = scale;
    const given = `<div class="given-grid"><button class="given math" data-link="block">m = ${5*k} kg</button><button class="given math" data-link="F">F = ${20*k} N</button><button class="given math" data-link="angle">θ = 30°</button><button class="given math" data-link="f">μ = 0.2</button></div>`;
    const answer = `<div class="answer">${icon('check')}<div>Answer: 1.90 m/s² to the right<small>Rounded only at the final step</small></div></div>`;
    maths = [];
    if (step === 0) return card('Given', given + '<p class="find-line"><strong>Find</strong> the horizontal acceleration of the block.</p>') + card('What happens in this step?', `<p class="copy">Identify ${q('F', 'the applied force')}, ${q('N', 'normal reaction')}, ${q('mg', 'weight')} and ${q('f', 'friction')}. The upward pull means the normal reaction is less than the weight.</p>`, '', 'target');
    if (step === 1) {
      maths = [
        {tool:'formula_sub',params:{lhs:'Fₓ',title:'Horizontal component',tokens:['F','×','cosθ'],vars:[{sym:'F',val:String(20*k),c:0},{sym:'cosθ',val:'sqrt3/2',c:0}]}},
        {tool:'formula_sub',params:{lhs:'Fᵧ',title:'Vertical component',tokens:['F','×','sinθ'],vars:[{sym:'F',val:String(20*k),c:4},{sym:'sinθ',val:'1/2',c:4}]}}
      ];
      return card('Resolve the force', `<div class="formula-grid"><div><span class="equation small">F<sub>x</sub> = F cos θ</span><span class="equation small">= ${10*k}√3 N</span>${q('Fx', `≈ ${(10*k*Math.sqrt(3)).toFixed(2)} N`)}</div><div><span class="equation small">F<sub>y</sub> = F sin θ</span><span class="equation small">= ${20*k} × ½ N</span>${q('Fy', `= ${10*k} N`)}</div></div>` + toolDetails()) + card('Explanation', `<p class="copy">The applied force resolves into a ${q('Fx','horizontal component')} to the right and a ${q('Fy','vertical component')} upward. Only the horizontal component directly accelerates the block.</p>`, '', 'target');
    }
    if (step === 2) {
      maths = [
        {tool:'calc_lines', params:{lhs:'N',lines:[`${5*k}×9.8−${10*k}`,`${49*k}−${10*k}`,String(39*k)],unit:'N'}},
        {tool:'calc_lines', params:{lhs:'f',lines:[`0.2×${39*k}`,String(7.8*k)],unit:'N'}},
        {tool:'derive_steps', params:{lines:[{eq:'F_{net}=F_x-f'},{eq:`F_{net}=${10*k}\\sqrt{3}-${7.8*k}`,why:'keep the exact component'}]}}
      ];
      return card('Normal reaction, friction & net force', `<p class="copy">No vertical acceleration: the upward forces balance the weight.</p><div class="calculation-list">${row('N','Normal reaction','N = mg − F<sub>y</sub>',`N = ${49*k} − ${10*k} = ${39*k} N`,'up')}${row('f','Friction','f = μN',`f = 0.2 × ${39*k} = ${7.8*k} N`,'back')}${row('net','Net horizontal force','F<sub>net</sub> = F<sub>x</sub> − f',`= ${10*k}√3 − ${7.8*k} N`,'arrow')}</div>` + toolDetails()) + card('Key insight', `<p>The ${q('Fy','upward component')} reduces ${q('N','the normal reaction')}. Since friction depends on N, a smaller normal reaction makes ${q('f','friction smaller')}.</p>`, 'insight', 'bulb');
    }
    if (step === 3) {
      maths = [{tool:'derive_steps',params:{lines:[{eq:'a=\\frac{F_{net}}{m}'},{eq:`a=\\frac{${10*k}\\sqrt{3}-${7.8*k}}{${5*k}}`,why:'substitute without rounding'},{eq:'a=\\frac{50\\sqrt{3}-39}{25}',why:'exact acceleration in m/s²'}]}}];
      return card('Final acceleration', `<p class="copy">Divide the net horizontal force by the block’s mass.</p><div class="formula-grid"><div style="grid-column:1/-1">${eq(`a = (${10*k}√3 − ${7.8*k}) / ${5*k}`)}${eq('a = (50√3 − 39) / 25 m/s²')}${eq('a ≈ 1.90 m/s² →')}</div></div>` + toolDetails(), '', 'calculator') + answer + card('What we learned', '<ul class="takeaways"><li><strong>Resolve forces</strong> into horizontal and vertical components.</li><li><strong>Find the reduced normal reaction</strong> before calculating friction.</li><li><strong>Use the net force:</strong> a = (F<sub>x</sub> − μN) / m.</li></ul>', '', 'target');
    }
    return answer + card('Keep these three connections', '<ul class="takeaways"><li><strong>Vertical balance:</strong> N + F<sub>y</sub> = mg.</li><li><strong>Friction:</strong> f = μN, rather than μmg for an upward pull.</li><li><strong>Horizontal motion:</strong> F<sub>x</sub> − f = ma.</li></ul>', '', 'bulb') + '<div class="step-actions"><button id="replay">'+icon('replay')+'Replay animation</button><button id="similar" class="primary">'+icon('rocket')+'Try a similar question</button></div>';
  }
  function toolDetails() { return '<details class="tool-working"><summary>Watch the calculation</summary>'+maths.map((m,i)=>`<div class="tool-frame" data-tool-index="${i}"></div>`).join('')+'</details>'; }
  function stop() { cancelAnimationFrame(frame);playing=false;$('#play').innerHTML=icon('play');$('#play').setAttribute('aria-label','Play step animation');$('#play').setAttribute('aria-pressed','false'); }
  function cancelSpeech() { if ('speechSynthesis' in window) speechSynthesis.cancel();$('#narrate').innerHTML=icon('audio')+'Read aloud'; }
  function go(n) {
    stop();cancelSpeech();step=Math.max(0,Math.min(4,n));progress=0;focused='';
    $('#step-count').textContent=`${step+1} of 5`;
    $('#question-text').innerHTML=`A ${5*scale} kg block is pulled by a ${20*scale} N force at 30°. Find the acceleration if μ = 0.2.`;
    $('#segments').innerHTML=titles.map((t,i)=>`<button data-step="${i}" class="${i<=step?'done':''}" aria-label="Step ${i+1}: ${t}" ${i===step?'aria-current="step"':''}></button>`).join('');
    $('#steps').innerHTML=titles.map((t,i)=>`<button data-step="${i}" class="${i===step?'active':''}" aria-label="Step ${i+1}: ${t}" ${i===step?'aria-current="step"':''}>Step ${i+1}</button>`).join('');
    $('#working').innerHTML=content();$('#previous').disabled=step===0;$('#next').innerHTML=(step===4?'Restart': 'Next step')+icon(step===4?'replay':'forward');
    $('#figure-title').textContent=step>=3?'Figure: Forces on the block (final)':'Figure: Forces on the block';
    $('#playback-title').textContent=`Step ${step+1} · ${titles[step]}`;render();
  }
  function render() {
    $('#figure').innerHTML=F.render('reference_forces',{step,at:progress,scale},{id:'pulled-block'});
    const active = focused ? [focused] : progress>=.98?[]:step===1?(progress<.5?['F','Fx']:['Fy']):step===2?(progress<.33?['N','mg','Fy']:progress<.67?['f','N']:['net','F','f']):[];
    $('#figure').querySelectorAll('[data-force]').forEach(n=>{n.classList.toggle('muted',active.length>0&&!active.includes(n.dataset.force)&&n.dataset.force!=='block');n.classList.toggle('lit',active.includes(n.dataset.force));});
    document.querySelectorAll('[data-tool-index]').forEach(node=>{const i=+node.dataset.toolIndex,m=maths[i],end=F.families[m.tool].animate.end(m.params),local=Math.max(0,Math.min(1,progress*maths.length-i));node.innerHTML=F.render(m.tool,{...m.params,at:.6+(end-.6)*local},{id:'step-working-'+i}).replaceAll('#FFF8DC','#f1f6ff').replaceAll('#E6DDC3','#dce7f8');});
    $('#timeline').value=Math.round(progress*100);$('#time').textContent=`0:${String(Math.round(progress*durations[step])).padStart(2,'0')} / 0:${String(durations[step]).padStart(2,'0')}`;
  }
  function play() {
    if(playing){stop();return;}
    if(matchMedia('(prefers-reduced-motion: reduce)').matches){progress=Math.min(1,progress+.25);render();return;}
    if(progress>=1)progress=0;playing=true;$('#play').innerHTML=icon('pause');$('#play').setAttribute('aria-label','Pause step animation');$('#play').setAttribute('aria-pressed','true');let last=performance.now();
    const tick=now=>{if(!playing)return;progress=Math.min(1,progress+(now-last)*speed/(durations[step]*1000));last=now;render();if(progress===1){stop();return;}frame=requestAnimationFrame(tick);};frame=requestAnimationFrame(tick);
  }
  function highlight(key) {
    // Reveal component arrows before focusing them from a link in another scene.
    if((key==='Fx'||key==='Fy')&&step!==1)go(1);
    focused=key;progress=1;render();$('#status').textContent=({F:'Applied force',Fx:'Horizontal component',Fy:'Vertical component',N:'Normal reaction',mg:'Weight',f:'Kinetic friction',net:'Net horizontal force',block:'Mass of the block',angle:'Angle above the horizontal'})[key]+' highlighted.';
  }
  function visitForce(key) { const home={block:0,F:1,Fx:1,Fy:1,angle:1,N:2,mg:2,f:2,net:3};go(home[key]??step);highlight(key); }
  document.addEventListener('click',e=>{
    const nav=e.target.closest('[data-step]'),link=e.target.closest('[data-link]'),force=e.target.closest('[data-force]');
    if(nav)go(+nav.dataset.step);else if(link)highlight(link.dataset.link);else if(force)visitForce(force.dataset.force);
    if(e.target.closest('#replay')){go(0);play();}
    if(e.target.closest('#similar')){scale=scale===1?2:1;go(0);$('#status').textContent='New question: compare what happens when both mass and applied force double.';window.scrollTo({top:0,behavior:'smooth'});}
  });
  $('#figure').addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key)&&e.target.dataset.force){e.preventDefault();visitForce(e.target.dataset.force);}});
  $('#timeline').oninput=e=>{stop();progress=+e.target.value/100;render();};$('#play').onclick=play;
  $('#previous').onclick=()=>go(step-1);$('#next').onclick=()=>go(step===4?0:step+1);
  $('#speed').onclick=()=>{speed=speed===1?1.5:speed===1.5?2:1;$('#speed').textContent=speed+'×';};
  for(const name of ['formula','idea'])$('#'+name+'-toggle').onclick=()=>{const panel=$('#'+name+'-panel');panel.hidden=!panel.hidden;$('#'+name+'-toggle').setAttribute('aria-expanded',String(!panel.hidden));};
  $('#figure-toggle').onclick=()=>{const el=$('#figure-card');el.hidden=false;el.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth',block:'start'});};
  for(const name of ['more','figure-info'])$('#'+name).onclick=()=>{stop();$('#info').showModal();};$('#close-info').onclick=()=>$('#info').close();
  let saved=false;try{saved=localStorage.getItem('reference-force-saved')==='yes';}catch{}
  $('#save').setAttribute('aria-pressed',String(saved));$('#save').onclick=()=>{saved=!saved;$('#save').setAttribute('aria-pressed',String(saved));try{localStorage.setItem('reference-force-saved',saved?'yes':'no');}catch{}$('#status').textContent=saved?'Solution saved on this device.':'Solution removed from saved items.';};
  $('#narrate').onclick=()=>{
    if(!('speechSynthesis' in window)){ $('#status').textContent='Read aloud is unavailable in this browser.';return; }
    if(speechSynthesis.speaking){cancelSpeech();return;}
    const speech=new SpeechSynthesisUtterance(titles[step]+'. '+$('#working').innerText.replace(/Watch the calculation/g,''));speech.rate=speed;speech.onend=speech.onerror=()=>$('#narrate').innerHTML=icon('audio')+'Read aloud';speechSynthesis.speak(speech);$('#narrate').innerHTML=icon('pause')+'Stop reading';
  };
  document.addEventListener('visibilitychange',()=>{if(document.hidden){stop();cancelSpeech();}});
  window.addEventListener('pagehide',()=>{stop();cancelSpeech();});
  icons();go(0);
  window.ReferenceSolution={go,get state(){return {step,progress,scale,playing,speed};}};
})();
