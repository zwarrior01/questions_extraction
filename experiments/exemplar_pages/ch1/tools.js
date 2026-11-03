/* Plain JSON -> independent SVG/DOM tools. No question text or external libraries. */
'use strict';
const ChapterTools = (() => {
  const clamp = n => Math.max(0, Math.min(1,n));
  const el = (tag,cls,text) => {const e=document.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e;};
  const NS='http://www.w3.org/2000/svg';
  function svgNode(tag,attrs={},text){const n=document.createElementNS(NS,tag);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);if(text!==undefined)n.textContent=text;return n;}
  function svgCanvas({label,width=340,height=220}){const s=svgNode('svg',{viewBox:`0 0 ${width} ${height}`,role:'img','aria-label':label});s.append(svgNode('title',{},label));return s;}
  function line(s,x1,y1,x2,y2,attrs={}){s.append(svgNode('line',{x1,y1,x2,y2,stroke:'currentColor','stroke-width':1.5,...attrs}));}
  function label(s,x,y,text,attrs={}){s.append(svgNode('text',{x,y,fill:'currentColor','font-size':13,...attrs},text));}
  function significantDigits({value,significant}){
    const w=340,s=svgCanvas({label:`Significant digits of ${value}: ${significant.map(i=>value[i]).join(', ')}`,height:115});
    [...value].forEach((v,i)=>{const x=31+i*39,on=significant.includes(i);s.append(svgNode('rect',{x:x-14,y:24,width:31,height:43,rx:8,fill:on?'var(--wash)':'none'}));label(s,x+1,54,v,{'text-anchor':'middle','font-size':29,fill:on?'var(--accent)':'var(--muted)'});if(on)line(s,x-9,75,x+12,75,{stroke:'var(--accent)','stroke-width':3});});
    label(s,170,105,'Four measured digits',{'text-anchor':'middle'});return s;
  }
  function measuredRectangle({length,breadth,error}){
    const s=svgCanvas({label:`Rectangle ${length} by ${breadth} cm, uncertainty ${error} cm on each side`,height:230}),w=245,h=w*breadth/length,x=47,y=37;
    s.append(svgNode('rect',{x,y,width:w,height:h,fill:'var(--wash)',stroke:'var(--accent)','stroke-width':2}));
    s.append(svgNode('rect',{x:x+w-5,y,width:10,height:h,fill:'var(--accent)',opacity:.25}));s.append(svgNode('rect',{x,y:y+h-5,width:w,height:10,fill:'var(--accent)',opacity:.25}));
    label(s,x+w/2,23,`${length} cm`,{'text-anchor':'middle'});label(s,21,y+h/2,`${breadth} cm`,{transform:`rotate(-90 21 ${y+h/2})`,'text-anchor':'middle'});label(s,170,220,`Edge uncertainty ±${error} cm (enlarged)`,{'text-anchor':'middle','font-size':12});return s;
  }
  function angularSize({nearLabel,farLabel,ratio}){
    const s=svgCanvas({label:ratio===1?'Earth diameter subtends an angle at the Moon; schematic':'Equal angular diameters: farther discs need proportionally larger diameters',height:235});
    if(ratio===1){line(s,290,117,56,70);line(s,290,117,56,164);s.append(svgNode('circle',{cx:56,cy:117,r:47,fill:'var(--wash)',stroke:'var(--accent)'}));line(s,56,70,56,164,{stroke:'var(--accent)'});label(s,15,35,nearLabel);label(s,202,151,farLabel);label(s,123,105,'distance 60R');label(s,241,119,'θ');}
    else {const ox=22,oy=115,dx=95,r=24,far=dx*ratio;line(s,ox,oy,ox+far,oy-r*ratio);line(s,ox,oy,ox+far,oy+r*ratio);line(s,ox+dx,oy-r,ox+dx,oy+r,{stroke:'var(--accent)','stroke-width':7});line(s,ox+far,oy-r*ratio,ox+far,oy+r*ratio,{stroke:'var(--accent)','stroke-width':7});label(s,13,138,'Eye');label(s,82,72,nearLabel);label(s,248,39,farLabel);label(s,55,109,'θ');line(s,22,195,117,195);line(s,22,213,ox+far,213);label(s,65,189,'dₘ');label(s,185,209,'dₛ');}
    label(s,170,232,'Schematic; not an astronomical scale drawing',{'text-anchor':'middle','font-size':10});return s;
  }
  function vernierScale({main,vernier,count}){
    const s=svgCanvas({label:`${count} vernier divisions span ${(count-1)*main} mm. Main division ${main} mm; vernier division ${vernier} mm. Enlarged first ten intervals.`,height:210});
    const scale=54,x=24;line(s,x,70,x+10*main*scale,70);line(s,x,121,x+10*vernier*scale,121,{stroke:'var(--accent)'});
    for(let i=0;i<=10;i++){line(s,x+i*main*scale,50,x+i*main*scale,70);line(s,x+i*vernier*scale,121,x+i*vernier*scale,141,{stroke:'var(--accent)'});if(i%2===0){label(s,x+i*main*scale,44,String(i*main),{'text-anchor':'middle'});label(s,x+i*vernier*scale,160,String(i),{'text-anchor':'middle'});}}
    label(s,24,20,'Main scale / mm');label(s,24,184,'Vernier division index');label(s,24,205,`${count} vernier = ${count-1} main divisions`,{'font-size':12});return s;
  }
  function arcSector({radius,angle,radiusLabel,angleLabel,arcLabel}){
    const s=svgCanvas({label:`Circular sector, radius ${radiusLabel}, angle ${angleLabel}, arc ${arcLabel}`,height:235}),cx=50,cy=181,r=232,t=angle*Math.PI/180,x=cx+r*Math.cos(t),y=cy-r*Math.sin(t);
    s.append(svgNode('path',{d:`M ${cx} ${cy} L ${cx+r} ${cy} A ${r} ${r} 0 0 0 ${x} ${y} Z`,fill:'var(--wash)',stroke:'currentColor'}));
    s.append(svgNode('path',{d:`M ${cx+r} ${cy} A ${r} ${r} 0 0 0 ${x} ${y}`,fill:'none',stroke:'var(--accent)','stroke-width':5}));
    s.append(svgNode('path',{d:`M ${cx+57} ${cy} A 57 57 0 0 0 ${cx+57*Math.cos(t)} ${cy-57*Math.sin(t)}`,fill:'none',stroke:'var(--accent)'}));
    label(s,145,205,radiusLabel);label(s,111,164,angleLabel);label(s,294,121,arcLabel,{'font-size':22,fill:'var(--accent)'});label(s,33,199,'O');return s;
  }
  function solidAngle({areaLabel,distanceLabel}){
    const s=svgCanvas({label:`Small patch viewed normally: ${areaLabel}, ${distanceLabel}; schematic`,height:215});
    const corners=[[248,45],[300,66],[300,158],[248,137]];corners.forEach(([x,y])=>line(s,35,111,x,y,{opacity:.5}));s.append(svgNode('polygon',{points:corners.map(x=>x.join(',')).join(' '),fill:'var(--wash)',stroke:'var(--accent)','stroke-width':2}));line(s,35,111,274,102,{'stroke-dasharray':'5 5'});label(s,228,28,areaLabel);label(s,112,138,distanceLabel);label(s,60,101,'Ω');label(s,19,132,'O');label(s,65,199,'Normal view · small-area approximation',{'font-size':12});return s;
  }
  function orbitDiagram({planetRadius,orbitRadius}){
    const s=svgCanvas({label:'Planet radius R and circular orbital radius r both measured from the centre. Surface gravity g points inward.',height:255}),cx=170,cy=125;
    s.append(svgNode('circle',{cx,cy,r:orbitRadius,fill:'none',stroke:'currentColor','stroke-dasharray':'4 5'}));s.append(svgNode('circle',{cx,cy,r:planetRadius,fill:'var(--wash)',stroke:'var(--accent)'}));line(s,cx,cy,cx+orbitRadius,cy);line(s,cx,cy,cx-planetRadius*.707,cy-planetRadius*.707,{stroke:'var(--accent)'});s.append(svgNode('circle',{cx:cx+orbitRadius,cy,r:6,fill:'var(--accent)'}));label(s,142,107,'R');label(s,231,116,'r');label(s,172,153,'M');line(s,170,86,170,107,{stroke:'var(--accent)','stroke-width':2});s.append(svgNode('path',{d:'M 166 102 L 170 109 L 174 102',fill:'none',stroke:'var(--accent)'}));label(s,181,92,'g');label(s,117,244,'Orbital period T');return s;
  }
  function dilutionDiagram({stages}){
    const s=svgCanvas({label:stages.map(x=>`${x.label}: acid fraction ${x.fraction}`).join('; '),height:195});
    stages.forEach((d,i)=>{const x=47+i*174;s.append(svgNode('path',{d:`M ${x} 35 V 125 Q ${x} 137 ${x+12} 137 H ${x+56} Q ${x+68} 137 ${x+68} 125 V 35`,fill:'none',stroke:'currentColor','stroke-width':2}));s.append(svgNode('rect',{x:x+2,y:68,width:64,height:66,fill:'var(--wash)'}));label(s,x+34,99,d.fraction,{'text-anchor':'middle',fill:'var(--accent)','font-size':21});label(s,x+34,160,d.label,{'text-anchor':'middle'});label(s,x+34,180,'acid volume fraction',{'text-anchor':'middle','font-size':10});});line(s,127,83,207,83);s.append(svgNode('path',{d:'M 200 78 L 207 83 L 200 88',fill:'none',stroke:'currentColor'}));label(s,167,54,'1 mL → 20 mL',{'text-anchor':'middle','font-size':10});return s;
  }
  /* digitsRoll is purely presentational. Its accessible sibling always contains the true value. */
  function digitsRoll({text}){
    const fraction=text.match(/^(-?\d+)\/(\d+)$/);if(fraction){const f=el('span','digit-roll fraction-roll');f.setAttribute('aria-hidden','true');f.append(digitsRoll({text:fraction[1]}),digitsRoll({text:fraction[2]}));return f;}
    const box=el('span','digit-roll');box.setAttribute('aria-hidden','true');
    for(const ch of text){const cell=el('span','digit-cell');if(/\d/.test(ch)){const strip=el('span','digit-strip');[String((+ch+8)%10),String((+ch+9)%10),ch].forEach(v=>strip.append(el('span','',v)));cell.append(strip);}else cell.textContent=ch;box.append(cell);}return box;
  }
  function mathToken(text){const m=text.match(/^(-?\d+)\/(\d+)$/);if(!m)return document.createTextNode(text);const f=el('span','fraction');f.append(el('span','',m[1]),el('span','sr-only','/'),el('span','',m[2]));return f;}
  function calculationFlow({rows,kind='arithmetic'}){
    const box=el('div','calculation');box.dataset.kind=kind;
    rows.forEach((r,i)=>{const row=el('div','calcrow');row.dataset.row=i;const eq=el('span','relation',i&&kind==='arithmetic'?(r.relation||'='):'');eq.setAttribute('aria-hidden','true');row.append(eq);const terms=el('div','terms');r.tokens.forEach(t=>{const term=el('span','term');term.append(mathToken(t.text));term.dataset.token=t.id;terms.append(term);});row.append(terms);box.append(row);});
    return box;
  }
  /* One scroll controller, reversible positions, no timers or animation queues. */
  function scrollLineage({flows,showAll=false}){
    const reduced=matchMedia('(prefers-reduced-motion: reduce)');let all=showAll,queued=false;
    const states=flows.map(({elementId,data})=>{const element=document.getElementById(elementId);return {element,data,rows:[...element.querySelectorAll('.calcrow')],overlay:null,last:[]};});
    const active=new Set(states);const io=new IntersectionObserver(entries=>{for(const e of entries){const s=states.find(s=>s.element===e.target);if(e.isIntersecting)active.add(s);else active.delete(s);}schedule();},{rootMargin:'1000px'});states.forEach(s=>io.observe(s.element));
    function clearOverlay(s){if(s.overlay){s.overlay.remove();s.overlay=null;}}
    function update(){queued=false;document.documentElement.classList.toggle('all-lines',all||reduced.matches);
      for(const s of states){if(!active.has(s)&&!all&&!reduced.matches)continue;clearOverlay(s);
        const bounds=s.element.getBoundingClientRect();const base={left:bounds.left+s.element.clientLeft,top:bounds.top+s.element.clientTop,bottom:bounds.bottom};if(!all&&!reduced.matches&&(base.bottom < -1000||base.top > innerHeight+1000))continue;s.rows.forEach(r=>r.querySelectorAll('.term').forEach(t=>t.classList.remove('cancelled')));
        for(let i=0;i<s.rows.length;i++){
          const row=s.rows[i],rect=row.getBoundingClientRect();let p=(all||reduced.matches||i===0)?1:clamp((innerHeight*.80-rect.top)/150);p=p>.995?1:p<.005?0:p;row.dataset.progress=p.toFixed(5);row.style.setProperty('--reveal',p===1?1:0);row.querySelector('.relation').style.opacity=p>.65?1:0;
          const targets=[...row.querySelectorAll('.term')];targets.forEach(t=>{t.style.opacity=p===1?'1':'0';});
          if(p===0||p===1||i===0)continue;
          if(!s.overlay){s.overlay=el('div','motion-overlay');s.overlay.setAttribute('aria-hidden','true');s.element.append(s.overlay);}
          const prev=s.rows[i-1],prevMap=new Map([...prev.querySelectorAll('.term')].map(t=>[t.dataset.token,t]));
          const rowData=s.data.rows[i];
          const used=new Set();
          rowData.tokens.forEach((t,j)=>{
            const target=targets[j],to=target.getBoundingClientRect(),parents=t.from.map(id=>prevMap.get(id)).filter(Boolean);parents.forEach(e=>used.add(e.dataset.token));
            const identical=parents.length===1&&parents[0].textContent===t.text;
            if(!parents.length){target.style.opacity=String(clamp((p-.60)/.4));return;}
            for(const parent of parents){const from=parent.getBoundingClientRect(),travel=clamp(p/.78),ease=travel*travel*(3-2*travel),ghost=el('span','flying-term');ghost.append(mathToken(parent.textContent));const x0=from.left-base.left+from.width/2,x1=to.left-base.left+to.width/2,y0=from.top-base.top,y1=to.top-base.top;
              ghost.style.left=`${x0+(x1-x0)*ease}px`;ghost.style.top=`${y0+(y1-y0)*ease}px`;ghost.style.fontSize=getComputedStyle(parent).fontSize;ghost.style.opacity=String(identical?1:1-clamp((p-.65)/.16));ghost.dataset.row=i;ghost.dataset.source=parent.dataset.token;ghost.dataset.target=t.id;ghost.dataset.destinationX=x1;ghost.dataset.destinationY=y1;s.overlay.append(ghost);
            }
            if(identical){if(p>.9)target.style.opacity='1';}
            else if(/\d/.test(t.text)&&p>.65){const roll=digitsRoll({text:t.text});roll.style.left=`${to.left-base.left}px`;roll.style.top=`${to.top-base.top}px`;roll.style.fontSize=getComputedStyle(target).fontSize;roll.style.opacity=String(clamp((p-.65)/.1));roll.querySelectorAll('.digit-strip').forEach(e=>e.style.transform=`translateY(${-2*clamp((p-.65)/.35)}em)`);s.overlay.append(roll);}
            else target.style.opacity=String(clamp((p-.65)/.35));
          });
          if(s.data.kind==='symbolic')for(const [id,t] of prevMap){if(!used.has(id)&&/[A-Za-zα-ωΑ-Ω]/.test(t.textContent)&&p>.2)t.classList.add('cancelled');}
          // Cancellation to unity is a symbolic operation, not a disappearance.
          if(s.data.kind==='symbolic'&&rowData.tokens.some(t=>t.text==='1')){for(const [id,t] of prevMap){if(/[MLT]/.test(t.textContent)&&p>.25)t.classList.add('cancelled');}}
        }
      }
    }
    function schedule(){if(!queued){queued=true;requestAnimationFrame(update);}}
    addEventListener('scroll',schedule,{passive:true});addEventListener('resize',schedule);reduced.addEventListener('change',()=>{states.forEach(s=>active.add(s));schedule();});
    const ro=new ResizeObserver(schedule);states.forEach(s=>ro.observe(s.element));update();
    const output=el('div','motion-controller');output.hidden=true;return Object.assign(output,{setAll(v){all=v;states.forEach(s=>active.add(s));schedule();},refresh(){states.forEach(s=>active.add(s));update();},destroy(){io.disconnect();ro.disconnect();removeEventListener('scroll',schedule);removeEventListener('resize',schedule);states.forEach(clearOverlay);}});
  }
  return {svgCanvas,significantDigits,measuredRectangle,angularSize,vernierScale,arcSector,solidAngle,orbitDiagram,dilutionDiagram,digitsRoll,calculationFlow,scrollLineage};
})();
