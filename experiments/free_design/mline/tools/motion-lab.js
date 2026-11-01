/* A pure, deterministic QXFigures tool. Numerical sampling is for drawing;
   exact derivations and source assumptions remain in the authored lesson. */
(function(root) {
  'use strict';
  const F = root.QXFigures;
  const esc = F.esc, C = {ink:'#243830', teal:'#146857', blue:'#3667a6', rust:'#ae482d', muted:'#69766e', grid:'#d9dfd7'};
  const clamp = (n,lo,hi)=>Math.max(lo,Math.min(hi,n));
  const fmt = n => Math.abs(n)<0.0005 ? '0' : Number(n.toFixed(3)).toString();
  const climb = t => 3*t*t-2*t*t*t/3;
  const arrival = (()=>{let lo=0,hi=3; for(let i=0;i<60;i++){let m=(lo+hi)/2;if(climb(m)<6.5)lo=m;else hi=m;}return 18+(lo+hi)/2;})();
  const modes = {
    turn:{end:4,label:'Time (s)',title:'One journey, two measures'},
    pause:{end:4*Math.PI,label:'Time (normalized)',title:'Zero velocity without reversal'},
    spring:{end:2*Math.PI,label:'Phase ωt (rad)',title:'Displacement, velocity, acceleration'},
    train:{end:20,label:'Time (s)',title:'The same ball in two frames'},
    linear:{end:1,label:'Horizontal position (schematic)',title:'A positive slope'},
    pulse:{end:3,label:'Contact sequence (schematic)',title:'A positive acceleration pulse'},
    bounces:{end:3.38,label:'Time (illustrative scale)',title:'Free flight and impacts'},
    signs:{end:2,label:'Time (s)',title:'Moving left, slowing down'},
    decay:{end:5,label:'Normalized time γt',title:'Approaching the limiting position'},
    jump:{end:3/Math.sqrt(5),label:'Time (s)',title:'A shared clock for x and y'},
    relative:{end:1.5,label:'Time (s)',title:'The separation closes uniformly'},
    vx:{end:1,label:'Normalized position x/x₀',title:'From v–x to a–x'},
    brake:{end:5,label:'Time since truck brakes (s)',title:'Watch the gap, not the final positions'},
    monkey:{end:arrival,label:'Time (s)',title:'First arrival at 20 metres'}
  };
  function state(mode, at=0) {
    const t=clamp(at,0,modes[mode].end), out={t, plots:[], tracks:[], read:[], events:[]};
    const plot=(title, f, yrange, opts={})=>out.plots.push({title, f, yrange, xr:[0,modes[mode].end], xlabel:'t', color:C.teal, ...opts});
    const track=(label,x,min,max,marks=[])=>out.tracks.push({label,x,min,max,marks});
    const read=(a,b)=>out.read.push([a,b]);
    if(mode==='turn'){
      const x=(t-2)**2, d=t<=2?4-x:4+x;
      track('Position on the line (m)',x,0,4,[[0,'0'],[2,'2'],[4,'4']]);
      plot('Position x (m)',s=>(s-2)**2,[0,4],{ticks:[0,2,4]});
      read('Distance',fmt(d)+' m');read('Displacement',fmt(x-4)+' m');
      out.say=t<2?'Moving toward x = 0. Distance grows.':t===2?'At the turn: v = 0. The direction changes next.':'Moving back toward x = 4. Distance keeps growing.';
    } else if(mode==='pause') {
      plot('Position x (normalized)',s=>s-Math.sin(s),[0,4*Math.PI],{yticks:[0,4*Math.PI],ytickLabels:['0','4π'],ticks:[0,2*Math.PI,4*Math.PI],tickLabels:['0','2π','4π']});
      plot('Velocity v (normalized)',s=>1-Math.cos(s),[0,2],{color:C.blue,ticks:[0,2*Math.PI,4*Math.PI],tickLabels:['0','2π','4π']});
      read('Velocity',fmt(1-Math.cos(t)));read('Direction', 'Never backward');out.say='At 2π and 4π the curve flattens, but position never decreases.';
    } else if(mode==='spring') {
      track('Displacement x/A',Math.cos(t),-1,1,[[-1,'−A'],[0,'0'],[1,'+A']]);
      plot('x/A (teal), v/(Aω) (blue)',Math.cos,[-1,1],{also:[{f:s=>-Math.sin(s),color:C.blue}],ticks:[0,Math.PI,2*Math.PI],tickLabels:['0','π','2π']});
      read('Speed / Aω',fmt(Math.abs(Math.sin(t))));read('Acceleration / Aω²',fmt(-Math.cos(t)));out.say='The velocity is zero at each end; acceleration points back toward the centre.';
    } else if(mode==='train') {
      const x=t<=10?t:20-t, vg=t<10?11:9;
      track('Ball in the train (m)',x,0,10,[[0,'0'],[5,'5'],[10,'10']]);
      plot('Ground velocity (m/s)',s=>s<10?11:9,[0,12],{segments:[[[0,11],[10,11]],[[10,9],[20,9]]],ticks:[0,10,20]});
      read('Train-frame velocity',t===10||t===20?'Impact':(t<10?'+1':'−1')+' m/s');
      read('Ground-frame velocity',t===10||t===20?'Impact':`+${vg} m/s`);
      out.say='Both ground velocities are positive. Jumps occur at wall collisions; velocity at an ideal impact is not assigned.';
    } else if(mode==='linear') {
      plot('A against B — schematic',s=>.2+.6*s,[0,1],{xlabel:'B',ticks:[],yticks:[],current:false});
      read('Slope','Positive');read('Shape','Straight line');out.say='The line may describe x versus t or v versus t. The axis meaning decides which.';
    } else if(mode==='pulse') {
      plot('Acceleration (backward positive)',s=>s>1&&s<1.4?Math.sin((s-1)*Math.PI/.4):0,[0,1.2],{ticks:[],yticks:[],xlabel:'time →'});
      read('Before / after','a = 0');read('During contact','Positive pulse');out.say='Pulse shape and width are illustrative. Its area is the positive change in velocity.';
    } else if(mode==='bounces') {
      const segs=[{start:0,end:1,v:0,h:1},{start:1,end:2.4,v:1.4,h:0},{start:2.4,end:3.38,v:.98,h:0}];
      const phase=segs.find(s=>t<s.end)||segs[2];
      const v=phase.v-2*(t-phase.start), impact=[1,2.4,3.38].some(x=>Math.abs(t-x)<1e-8);
      plot('Velocity — jumps at impacts',()=>0,[-2.2,1.6],{segments:segs.map(s=>[[s.start,s.v],[s.end,s.v-2*(s.end-s.start)]]),ticks:[],point:[t,v],current:!impact,xlabel:'time →'});
      plot('Acceleration — spikes are impulses',()=>-1,[-1.4,1.4],{ticks:[],yticks:[-1,0],ytickLabels:['−g','0'],spikes:[1,2.4,3.38],current:!impact,xlabel:'time →'});
      read('Between impacts','a = −g');read('At impacts','Positive Δv');out.say='The −g baseline is real. The arrows mark impulses; their drawn height is not a finite acceleration value.';
    } else if(mode==='signs') {
      track('Position (m)',10-4*t+t*t,0,10,[[0,'0'],[5,'5'],[10,'10']]);
      plot('Velocity (m/s)',s=>-4+2*s,[-4,0],{ticks:[0,1,2],color:C.blue});
      read('Velocity',fmt(-4+2*t)+' m/s');read('Acceleration','+2 m/s²');out.say='Until t = 2 s, x > 0, v < 0 and a > 0. At the end it momentarily stops.';
    } else if(mode==='decay') {
      plot('Position x/x₀',s=>1-Math.exp(-s),[0,1],{ticks:[0,2.5,5],xlabel:'γt',limit:1});
      plot('v/(x₀γ) (blue), a/(x₀γ²) (red)',s=>Math.exp(-s),[-1,1],{color:C.blue,also:[{f:s=>-Math.exp(-s),color:C.rust}],ticks:[0,2.5,5],xlabel:'γt'});
      read('Position / x₀',fmt(1-Math.exp(-t)));read('Remaining fraction',fmt(Math.exp(-t)));out.say='Conditional on γ > 0. The finite display window is not the end of the motion.';
    } else if(mode==='jump') {
      plot('Flight to the lower roof (m)',x=>-5*(x/9)**2,[-10,1],{xr:[0,14],point:[9*t,-5*t*t],xlabel:'x (m)',ticks:[0,10,14],yticks:[-9,0],segments:null,domain:[0,27/Math.sqrt(5)],roof:true});
      read('Horizontal travel',fmt(9*t)+' m');read('Vertical drop',fmt(5*t*t)+' m');out.say='The roof starts at x = 10 m and lies 9 m below launch. Landing requires the roof to extend to the path.';
    } else if(mode==='relative') {
      plot('Signed separation y₁ − y₂ (m)',s=>45-40*s,[-15,45],{ticks:[0,.75,1.5]});
      read('Relative speed','40 m/s');read('Separation',fmt(45-40*t)+' m');out.say='They meet at 1.125 s. Beyond that, this plot assumes they pass through without collision.';
    } else if(mode==='vx') {
      plot('v/v₀ against x/x₀',s=>1-s,[0,1],{xlabel:'x/x₀',ticks:[0,.5,1]});
      plot('a/(v₀²/x₀) against x/x₀',s=>s-1,[-1,0],{color:C.rust,xlabel:'x/x₀',ticks:[0,.5,1]});
      read('Velocity / v₀',fmt(1-t));read('Acceleration / (v₀²/x₀)',fmt(t-1));out.say='This slider moves along position, not time. The endpoint x/x₀ = 1 is a limiting position.';
    } else if(mode==='brake') {
      const truck=s=>s<5?20*s-2*s*s:50;
      const car=s=>s<.5?20*s:s<3.5?20*s-10/3*(s-.5)**2:40;
      plot('Bumper gap with initial 1.25 m',s=>1.25+truck(s)-car(s),[0,12],{ticks:[0,1.25,3.5,5],yticks:[0,6,12]});
      plot('Car (blue), truck (red): m/s',s=>s<.5?20:Math.max(0,20-20/3*(s-.5)),[0,20],{color:C.blue,also:[{f:s=>Math.max(0,20-4*s),color:C.rust}],ticks:[0,1.25,3.5,5]});
      read('Gap',fmt(1.25+truck(t)-car(t))+' m');read('Closest approach','t = 1.25 s');out.say='Uniform-braking model only. At the limiting gap the bumpers touch once, then separate.';
    } else if(mode==='monkey') {
      const height=s=>{const n=Math.floor(s/6),u=s-6*n;return 4.5*n+(u<=3?climb(u):9+(u-3)**3/3-1.5*(u-3)**2);};
      plot('Height above the start (m)',height,[0,22],{ticks:[0,6,12,18],yticks:[0,10,20],limit:20});
      const u=t%6, v=u<3?6*u-2*u*u:-(u-3)*(6-u);
      read('Height',fmt(height(t))+' m');read('Velocity',fmt(v)+' m/s');out.say=t>=arrival-1e-6?'First arrival: stop the model here. There is no subsequent slip.':'Each climb gains 9 m; each full slip loses 4.5 m. Watch the peaks as well as the cycle ends.';
    }
    return out;
  }
  function render(p,id,label){
    const s=state(p.mode,p.at||0), rows=[]; let y=12;
    const group=(part,body)=>`<g data-figpart="${esc(id)}:${part}">${body}</g>`;
    const text=(x,y,value,o={})=>`<text x="${x}" y="${y}" fill="${o.color||C.ink}" font-size="${o.size||13}" text-anchor="${o.anchor||'start'}"${o.width?` textLength="${o.width}" lengthAdjust="spacingAndGlyphs"`:''}>${esc(value)}</text>`;
    const line=(x1,y1,x2,y2,color=C.grid,extra='')=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${color}" ${extra}/>`;
    s.tracks.forEach(tr=>{
      rows.push(group('scene',text(18,y+14,tr.label)+line(30,y+48,330,y+48,C.muted,'stroke-width="2"')+
        tr.marks.map(([n,l])=>{const x=30+300*(n-tr.min)/(tr.max-tr.min);return line(x,y+43,x,y+53,C.muted)+text(x,y+70,l,{anchor:'middle'});}).join('')+
        `<circle cx="${30+300*(tr.x-tr.min)/(tr.max-tr.min)}" cy="${y+41}" r="7" fill="${C.teal}"/>`));y+=92;
    });
    s.plots.forEach(q=>{
      const top=y+30, bottom=y+147, left=44,right=330;
      const X=x=>left+(x-q.xr[0])/(q.xr[1]-q.xr[0])*(right-left);
      const Y=v=>bottom-(v-q.yrange[0])/(q.yrange[1]-q.yrange[0])*(bottom-top);
      const ticks=q.ticks||[q.xr[0],(q.xr[0]+q.xr[1])/2,q.xr[1]], yt=q.yticks||[q.yrange[0],q.yrange[1]];
      let axes=text(18,y+13,q.title,{size:13});
      yt.forEach((v,i)=>axes+=line(left,Y(v),right,Y(v))+text(36,Y(v)+4,q.ytickLabels?.[i]||fmt(v),{anchor:'end',size:12}));
      axes+=line(left,top,left,bottom,C.muted)+line(left,bottom,right,bottom,C.muted);
      ticks.forEach((v,i)=>axes+=text(X(v),bottom+20,q.tickLabels?.[i]||fmt(v),{anchor:'middle',size:12}));
      axes+=text(right,bottom+40,q.xlabel,{anchor:'end',size:12,color:C.muted});
      if(q.yrange[0]<0&&q.yrange[1]>0)axes+=line(left,Y(0),right,Y(0),C.muted);
      rows.push(group('axes',axes));
      if(q.limit!==undefined)rows.push(group('limits',line(left,Y(q.limit),right,Y(q.limit),C.rust,'stroke-dasharray="5 4" stroke-width="1.5"')));
      let curves='';
      const path=(pts,color)=>`<path d="${pts.map(([x,v],i)=>(i?'L':'M')+X(x).toFixed(2)+','+Y(v).toFixed(2)).join(' ')}" fill="none" stroke="${color}" stroke-width="2.6" stroke-linecap="round"/>`;
      if(q.segments)q.segments.forEach(seg=>curves+=path(seg,q.color));
      else [{f:q.f,color:q.color},...(q.also||[])].forEach(c=>{
        const [a,b]=q.domain||q.xr;curves+=path(Array.from({length:161},(_,i)=>{const x=a+(b-a)*i/160;return [x,c.f(x)];}),c.color);
      });
      if(q.roof)curves+=line(X(10),Y(-9),right,Y(-9),C.rust,'stroke-width="5"')+line(X(10),Y(-9),X(10),bottom,C.rust,'stroke-width="3"');
      (q.spikes||[]).forEach(x=>curves+=line(X(x),Y(-1),X(x),Y(1.1),C.rust,'stroke-width="2"')+`<path d="M${X(x)-4},${Y(.85)} L${X(x)},${Y(1.1)} L${X(x)+4},${Y(.85)}" fill="none" stroke="${C.rust}" stroke-width="2"/>`);
      rows.push(group('curves',curves));
      if(q.current!==false){const [px,pv]=q.point||[s.t,q.f(s.t)];
        rows.push(group('cursor',line(X(px),top,X(px),bottom,C.muted,'stroke-dasharray="3 4"')+`<circle cx="${X(px)}" cy="${Y(pv)}" r="5" fill="${q.color}" stroke="white" stroke-width="2"/>`));
        (q.also||[]).forEach(c=>rows.push(group('cursor',`<circle cx="${X(s.t)}" cy="${Y(c.f(s.t))}" r="5" fill="${c.color}" stroke="white" stroke-width="2"/>`)));
      }
      y+=204;
    });
    rows.push(group('cursor',''));
    return `<svg data-fig="${esc(id)}" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 ${y}" role="img" aria-label="${esc(label||modes[p.mode].title)}" style="font-family:system-ui,sans-serif">${rows.join('')}</svg>`;
  }
  F.register('mline_lab',{
    title:'One clock: motion, graph and readout',use_when:'Compare displacement, velocity and acceleration, or two motions sharing a clock.',subjects:['Physics'],
    params:{mode:{type:'string',required:true,enum:Object.keys(modes)},at:{type:'number',min:0}},
    parts:'axes, scene, curves, cursor, limits',example:{mode:'turn',at:2},
    validate(p){if(!modes[p.mode])return ['Unknown motion mode'];if(p.at!==undefined&&(!Number.isFinite(p.at)||p.at<0||p.at>modes[p.mode].end+1e-8))return ['at must be a finite time inside this model'];return [];},
    animate:{param:'at',end:p=>modes[p.mode].end},compute:p=>state(p.mode,p.at||0),render
  });
  root.MLineLab={modes,state,arrival};
  if(typeof module!=='undefined')module.exports=root.MLineLab;
})(typeof window!=='undefined'?window:globalThis);
