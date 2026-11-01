/* A scene has one reversible clock. Navigation never mutates an old figure spec. */
(function(){
'use strict';
const F=window.QXFigures,T=window.V2Text,$=s=>document.querySelector(s),E=F.esc;
const {lessons,coverage}=window.SOLUTION_V2;
let lesson,index=0,progress=0,focused='',raf=0,playing=false;
const current=()=>lesson.scenes[index];
const qty=id=>lesson.quantities.find(q=>q.id===id);
function rich(s){return E(s).replace(/\{([A-Za-z0-9_]+)\|([^}]+)\}/g,(_,id,label)=>{const q=qty(id);return `<button class="quantity" data-link="${id}" style="--q:${q.color}">${label}</button>`;});}
function mathText(s){return T.rich(s).replace(/<math /g,'<span class="formula-slot"><math ').replace(/<\/math>/g,'</math></span>');}
function stop(){cancelAnimationFrame(raf);playing=false;$('#play').textContent='▶︎ Play transition';$('#play').setAttribute('aria-pressed','false');}
/* Scroll drives the lesson: the figure and the scene pin together, and each scene owns L pixels of scroll.
   The first 70% of those pixels play its transition (progress 0 to 1), the rest holds the finished scene before the next one. */
const L=380,HOLD=.7;
const trackTop=()=>$('#track').getBoundingClientRect().top+scrollY;
const sceneY=n=>trackTop()+n*L+2;
function sizeTrack(){$('#track').style.height=(lesson.scenes.length*L+innerHeight)+'px';}
function setPos(i,p){const moved=i!==index;if(moved){stop();index=i;focused='';}progress=p;if(moved)renderScene();else renderFrame();}
let ticking=false;
function onScroll(){if(ticking)return;ticking=true;requestAnimationFrame(()=>{ticking=false;const u=Math.max(0,(scrollY-trackTop())/L),n=lesson.scenes.length,i=Math.min(n-1,Math.floor(u)),p=Math.min(1,Math.max(0,(u-i)/HOLD));
 if(i!==index||Math.abs(p-progress)>.004)setPos(i,Math.round(p*1000)/1000);});}
function go(n){n=Math.max(0,Math.min(lesson.scenes.length-1,n));const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
 scrollTo({top:sceneY(n),behavior:reduce||Math.abs(n-index)>1?'auto':'smooth'});}
function load(){stop();lesson=lessons.find(l=>l.id===location.hash.slice(1))||lessons[0];index=0;progress=0;focused='';
 document.title=lesson.title+' · Solution v2';$('#title').textContent=lesson.title;$('#meta').textContent=`Physics 11 · Exemplar ${lesson.question.number} · ${lesson.family}`;
 $('#source').innerHTML=mathText(lesson.question.text)+(lesson.question.options?.length?'<ol type="a">'+lesson.question.options.map(o=>'<li>'+mathText(o)+'</li>').join('')+'</ol>':'');
 $('#question').open=false;$('#model').textContent=lesson.note;$('#ledger').parentElement.querySelector('.model-note')?.remove();if(lesson.note)$('#ledger').insertAdjacentHTML('beforebegin','<p class="model-note"><strong>Assumptions.</strong> '+E(lesson.note)+'</p>');sizeTrack();
 $('#legend').innerHTML=lesson.quantities.map(q=>`<button class="quantity" data-link="${q.id}" style="--q:${q.color}" aria-label="Highlight ${E(q.label)}">${E(q.label)}</button>`).join('');
 $('#stages').innerHTML=lesson.scenes.map((s,i)=>`<button data-scene="${i}" aria-label="Scene ${i+1}: ${E(s.title)}">${i+1} ${E(s.phase)}</button>`).join('');
 $('#stages').querySelectorAll('button').forEach(b=>b.onclick=()=>go(+b.dataset.scene));
 $('#ledger').innerHTML=lesson.scenes.map((s,i)=>`<li><button data-ledger="${i}">${E(s.title)}</button>${s.lines.map(l=>'<p>'+rich(l)+'</p>').join('')}${s.math?`<div class="ledger-math" data-ledger-math="${i}"></div>`:''}</li>`).join('');
 $('#ledger').querySelectorAll('[data-ledger-math]').forEach(node=>{const i=+node.dataset.ledgerMath,s=lesson.scenes[i],m=s.math;renderMath(m,node,s,F.families[m.tool].animate.end(m.params),'ledger-math-'+i);});
 $('#ledger').querySelectorAll('[data-ledger]').forEach(b=>b.onclick=()=>{go(+b.dataset.ledger);$('#scene').scrollIntoView({block:'start'});});
 renderScene();window.scrollTo(0,0);
}
function renderScene(){const s=current();$('#pin').classList.toggle('compact',!!s.math);$('#phase').textContent=s.phase;$('#scene-title').textContent=s.title;$('#lines').innerHTML=s.lines.map(l=>'<p>'+rich(l)+'</p>').join('');
 $('#counter').textContent=`${index+1} / ${lesson.scenes.length}`;
 $('#stages').querySelectorAll('button').forEach((b,i)=>{b.setAttribute('aria-current',i===index?'step':'false');});
 const active=$('#stages [aria-current=step]');$('#stages').scrollLeft=Math.max(0,active.offsetLeft-$('#stages').offsetLeft-15);
 $('#prev').disabled=index===0;$('#next').textContent=index===lesson.scenes.length-1?'Next example →':'Next scene →';
 $('#endnext').hidden=index!==lesson.scenes.length-1;
 $('#claim').innerHTML=s.claim?`<div class="claim"><strong>${E(s.claim.label)}</strong><span class="verdict pending">Test the claim →</span></div>`:'';
 $('#matching').innerHTML=s.match?`<div class="match-pair"><strong>Column I (${s.match.left})</strong><span id="match-result">θ = ?</span></div>`:'';
 $('#status').textContent='';renderFrame();
}
function toolTime(m){const end=F.families[m.tool].animate.end(m.params),start=m.tool==='formula_sub'?.8:['derive_steps','calc_lines'].includes(m.tool)?.5:0;return start+(end-start)*progress;}
function renderMath(m,host=$('#math'),s=current(),at=m?toolTime(m):0,id='calculation'){if(!m){host.innerHTML='';return;}
 let svg=F.render(m.tool,{...m.params,at},{id});
 // Bind the existing substitution palette to quantity identity, not to a global result colour.
 const palette=['#2F5BB7','#B7791F','#7C3AED','#C2402F','#1E7B4E'];
 if(m.bindings){svg=svg.replace(/#(?:2F5BB7|B7791F|7C3AED|C2402F|1E7B4E)/g,c=>{const k=String(palette.indexOf(c));return m.bindings[k]?`__COLOR_${k}__`:c;});for(const[k,q]of Object.entries(m.bindings))svg=svg.replaceAll(`__COLOR_${k}__`,qty(q).color);}
 if(!m.bindings&&m.tool!=='derive_steps'&&s.focus.length===1){const color=qty(s.focus[0]).color;svg=svg.replace(/#(?:2F5BB7|B7791F|7C3AED|C2402F|1E7B4E)/g,()=>color);}
 host.innerHTML=svg;
 // Derivation highlights encode change in the library. Here symbols encode quantity;
 // neutral operators keep change-colour from acquiring a second physical meaning.
 host.querySelectorAll('text').forEach(node=>{
   const token=node.textContent.trim().replace(/\s*=\s*$/, '');let q=lesson.quantities.find(q=>q.label===token||q.id===token);
   if(!q&&m.bindings){q=Object.entries(m.bindings).map(([,id])=>qty(id)).find(q=>node.getAttribute('style')?.includes(q.color)||node.getAttribute('fill')===q.color);}
   if(!q&&!m.bindings&&m.tool!=='derive_steps'&&s.focus.length===1&&/^[≈−+\d.(√]/.test(token))q=qty(s.focus[0]);
   if(q){node.setAttribute('data-q',q.id);node.style.fill=q.color;}
   else if(m.tool==='derive_steps')node.style.fill='#33465f';
 });
}
function renderFrame(){const s=current();
 $('#diagram').innerHTML=F.render('v2_diagram',{mode:lesson.diagram,quantities:lesson.quantities,pose:s.pose,reveal:s.reveal,showVectors:index>=2,at:progress},{id:'scene-diagram',label:lesson.title+' — '+s.title});
 const seen=new Set();$('#diagram').querySelectorAll('[data-quantity]').forEach(g=>{if(!g.children.length)return;const id=g.dataset.quantity;g.querySelectorAll('path').forEach(path=>{const hit=path.cloneNode();hit.setAttribute('stroke','transparent');hit.setAttribute('stroke-width','24');hit.setAttribute('fill','none');hit.setAttribute('pointer-events','stroke');hit.setAttribute('aria-hidden','true');g.prepend(hit);});if(!seen.has(id)){g.setAttribute('role','button');g.setAttribute('tabindex','0');g.setAttribute('aria-label','Go to '+qty(id).label+' working');seen.add(id);}});
 renderMath(s.math);$('#scrub').value=Math.round(progress*100);$('#progress').textContent=Math.round(progress*100)+'%';$('#scrub-label').textContent=s.math?'Formula / calculation transition':'Visual explanation progress';
 if(s.claim){const done=progress>=.65,box=$('#claim .claim'),v=$('#claim .verdict');box.className='claim'+(done?(s.claim.verdict?' good':' bad'):'');v.className='verdict'+(done?'':' pending');v.textContent=done?(s.claim.verdict?'✓ Necessarily true':'× Not necessarily true'):'Test the claim →';}
 if(s.match)$('#match-result').textContent=progress>=.8?`(${s.match.right}) · ${s.match.angle}°`:'θ = ?';
 highlight();
}
function highlight(){let active=focused?[focused]:current().focus;
 if(!focused&&current().math?.bindings){const ids=Object.values(current().math.bindings);active=[ids[Math.min(ids.length-1,Math.floor(progress*ids.length))]];}
 document.querySelectorAll('#diagram [data-quantity]').forEach(g=>{const on=active.includes(g.dataset.quantity);g.classList.toggle('lit',on);g.classList.toggle('dim',!on);});
 document.querySelectorAll('[data-link]').forEach(b=>b.classList.toggle('selected',active.includes(b.dataset.link)));
 $('#math').querySelectorAll('[data-q]').forEach(n=>n.classList.toggle('focused',active.includes(n.dataset.q)));
}
function link(id,reverse){if(reverse){const q=qty(id);go(q.home);}focused=id;highlight();$('#status').textContent=`${qty(id).label} highlighted${reverse?' · '+current().title:''}.`;}
function play(){if(playing){stop();return;}if(matchMedia('(prefers-reduced-motion: reduce)').matches){progress=Math.min(1,progress+.2);renderFrame();return;}if(progress>=1)progress=0;playing=true;$('#play').textContent='Ⅱ Pause';$('#play').setAttribute('aria-pressed','true');let last=performance.now();
 const duration=current().math?Math.max(3,F.families[current().math.tool].animate.end(current().math.params)):3;
 const tick=now=>{if(!playing)return;progress=Math.min(1,progress+(now-last)/(1000*duration));last=now;renderFrame();if(progress===1){stop();return;}raf=requestAnimationFrame(tick);};raf=requestAnimationFrame(tick);
}
$('#scrub').oninput=e=>{stop();progress=+e.target.value/100;renderFrame();};$('#play').onclick=play;$('#finish').onclick=()=>{stop();progress=1;renderFrame();};$('#prev').onclick=()=>go(index-1);$('#endnext').onclick=()=>{location.hash=lessons[(lessons.indexOf(lesson)+1)%lessons.length].id;};$('#next').onclick=()=>{if(index<lesson.scenes.length-1)go(index+1);else location.hash=lessons[(lessons.indexOf(lesson)+1)%lessons.length].id;};
document.addEventListener('click',e=>{const text=e.target.closest('[data-link]'),fig=e.target.closest('#diagram [data-quantity]'),math=e.target.closest('#math [data-q]');if(text)link(text.dataset.link,false);else if(fig)link(fig.dataset.quantity,true);else if(math)link(math.dataset.q,false);});
$('#diagram').addEventListener('keydown',e=>{if((e.key==='Enter'||e.key===' ')&&e.target.dataset.quantity){e.preventDefault();link(e.target.dataset.quantity,true);}});
$('#example-list').innerHTML=lessons.map(l=>`<a href="#${l.id}"><small>${E(l.family)} · ${l.question.number}</small>${E(l.title)}</a>`).join('');
$('#coverage').innerHTML=coverage.map(c=>`<p><strong>${c.number}</strong> · ${E(c.flow)}${c.needsFigure?' · inspect source figure':''}${c.sample?' · authored':' · routing only'}</p>`).join('');
$('#browse').onclick=()=>{$('#examples').showModal();stop();};$('#close').onclick=()=>$('#examples').close();$('#examples').addEventListener('close',()=>$('#browse').focus());$('#example-list').onclick=e=>{if(e.target.closest('a'))$('#examples').close();};
window.addEventListener('hashchange',load);addEventListener('scroll',onScroll,{passive:true});addEventListener('resize',()=>{sizeTrack();onScroll();});document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
window.V2Player={go,load,get state(){return{lesson:lesson.id,index,progress,focused,playing};}};load();
})();
