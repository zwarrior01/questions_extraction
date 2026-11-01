/* Reviewable additions. No existing family or arithmetic implementation is changed. */
(function(root){
'use strict';
const F=root.QXFigures,E=F.esc, modes=['vectors','match','range','compare','scalar','projectile','bomb','rain','incline','run'];
F.register('v2_diagram',{
 title:'A quantity-linked physics scene',subjects:['Physics'],use_when:'Short visual scenes with stable quantity IDs, symbolic geometry and reversible phase.',
 params:{mode:{type:'string',required:true},quantities:{type:'array',required:true},pose:{type:'number'},at:{type:'number'},reveal:{type:'boolean'},showVectors:{type:'boolean'}},parts:'quantity-<id>, context',example:{mode:'vectors',quantities:[{id:'A',color:'#2F5BB7'},{id:'B',color:'#9B5D12'},{id:'theta',color:'#7546B8'}]},
 validate(p){return !modes.includes(p.mode)?['Unknown scene mode']:!Array.isArray(p.quantities)||!p.quantities.length||p.quantities.some(q=>!q||!/^[A-Za-z][A-Za-z0-9_]*$/.test(q.id)||!/^#[0-9a-fA-F]{6}$/.test(q.color))?['quantities need safe IDs and hex colours']:p.pose!=null&&(!Number.isFinite(p.pose)||(p.mode==='match'&&(p.pose<0||p.pose>180)))?['invalid pose']:p.at!=null&&(!Number.isFinite(p.at)||p.at<0||p.at>1)?['at must be 0..1']:[];},animate:{param:'at',end:()=>1},
 render(p,id,label){
  const colors=Object.fromEntries(p.quantities.map(q=>[q.id,q.color])), col=k=>colors[k]||'#607086'; let b=''; const t=p.at??1;
  const text=(x,y,s,c='#24354c')=>`<text x="${x}" y="${y}" fill="${c}" font-size="15" font-weight="600">${E(s)}</text>`;
  const line=(a,z,c='#b9c6d7',dash=false)=>`<path d="M${a} L${z}" fill="none" stroke="${c}" stroke-width="2"${dash?' stroke-dasharray="5 5"':''}/>`;
  const part=(q,s)=>`<g data-figpart="${E(id)}:quantity-${E(q)}" data-quantity="${E(q)}">${s}</g>`;
  const arrow=(q,x,y,dx,dy,lab,tx,ty)=>{const ang=Math.atan2(dy,dx),ex=x+dx,ey=y+dy;return part(q,line([x,y],[ex,ey],col(q))+`<path d="M${ex-9*Math.cos(ang-.4)},${ey-9*Math.sin(ang-.4)} L${ex},${ey} L${ex-9*Math.cos(ang+.4)},${ey-9*Math.sin(ang+.4)}" fill="none" stroke="${col(q)}" stroke-width="3"/>`+text(tx??ex+8,ty??ey-7,lab||q,col(q)));};
  const curve=(q,points)=>part(q,`<path d="M${points.map(a=>a.join(',')).join(' L')}" fill="none" stroke="${col(q)}" stroke-width="3"/>`);
  const arc=(q,x,y,r,a,z,lab,lx=x+r+9,ly=y-12)=>{const rad=a=>a*Math.PI/180;return part(q,`<path d="M${x+r*Math.cos(rad(a))},${y-r*Math.sin(rad(a))} A${r},${r} 0 ${z-a>180?1:0} 0 ${x+r*Math.cos(rad(z))},${y-r*Math.sin(rad(z))}" fill="none" stroke="${col(q)}" stroke-width="2"/>`+text(lx,ly,lab,col(q)));};
  if(p.mode==='vectors'||p.mode==='match'){
   const match=p.mode==='match',angle=match?(p.pose??90):-45,ox=match?195:105,oy=130;
   b+=line([25,oy],[365,oy])+line([ox,215],[ox,25]);
   b+=arrow('A',ox,oy,match?64:90,match?0:-90,'A',match?ox+50:ox+95,match?oy-15:oy-95);
   const r=match?128:90*Math.SQRT2,a=angle*Math.PI/180;
   b+=arrow('B',ox,oy,r*Math.cos(a),-r*Math.sin(a),'B',Math.min(360,ox+r*Math.cos(a)+8),Math.max(22,oy-r*Math.sin(a)+22));
   b+=arc('theta',ox,oy,36,match?0:-45,match?Math.max(.1,angle):45,p.reveal?'90°':'θ',match?ox+15:150,match?oy+65:118);
  } else if(p.mode==='range'||p.mode==='compare'){
   b+=line([30,200],[370,200]); const compare=p.mode==='compare';
   const angles=compare?[60,30]:[15,45],keys=compare?['first','second']:['R1','R2'];
   angles.forEach((a,i)=>{const r=a*Math.PI/180,R=Math.sin(2*r),H=Math.sin(r)**2/2;
    const pts=Array.from({length:61},(_,j)=>{const s=j/60;return [35+320*R*s,200-320*H*4*s*(1-s)];});b+=curve(keys[i],pts);b+=part(keys[i],text(i?265:46,i?40:68,compare?(i?'30°':'60°'):(i?'45°':'15°'),col(keys[i])));});
   if(compare)b+=arrow('g',350,70,0,50,'g',364,101);else b+=arrow('u',35,200,64,-36,'u',88,151);
   b+=text(36,224,compare?'60° / 30° counterexample':'Same speed · normalized geometry');
  } else if(p.mode==='scalar'){
   const turn=(p.pose===3?50:0)*t,rad=turn*Math.PI/180;
   b+=part('axes',line([95,170],[95+90*Math.cos(rad),170-90*Math.sin(rad)],col('axes'))+line([95,170],[95-90*Math.sin(rad),170-90*Math.cos(rad)],col('axes'))+text(32,222,'Rotate coordinates',col('axes')));
   const v=p.pose===0?20+Math.round(20*t):p.pose===1?-2:20;
   b+=part('scalar',`<rect x="215" y="65" width="140" height="105" rx="16" fill="#edf3ff"/>`+text(234,96,p.pose===1?'Charge':'Temperature',col('scalar'))+text(245,135,p.pose===1?'−2 C':v+' °C',col('scalar')));
   if(p.pose===2)b+=part('scalar',text(207,204,'Nearby point: 30 °C',col('scalar')));
  } else if(p.mode==='projectile'){
   const pts=Array.from({length:81},(_,i)=>{let x=i/80;return[35+315*x,200-145*4*x*(1-x)];});b+=curve('v',pts)+line([25,200],[374,200]);
   [.2,.5,.8].forEach((s,i)=>{const x=35+315*s,y=200-580*s*(1-s);b+=text(x-9,y-22,['A','B','C'][i]);if(p.showVectors!==false&&i===(p.pose??0)){b+=arrow('v',x,y,52,-52*580*(1-2*s)/315,'v',x+55,y-12);b+=arrow('g',x,y,0,48,'g',x-20,y+48);b+=`<circle cx="${x}" cy="${y}" r="5" fill="#24354c"/>`;}});
  } else if(p.mode==='bomb'){
   const height=270*1500/Math.sqrt(600000000/49), y0=205-height, angle=Math.atan(height/270)*180/Math.PI;
   b+=line([25,205],[375,205]);b+=part('h',line([55,y0],[55,205],col('h'),true)+text(26,154,'h',col('h')));
   b+=arrow('u',55,y0,100,0,'u',115,y0-14);b+=arrow('g',357,61,0,55,'g',371,96);
   b+=part('x',line([55,222],[325,222],col('x'))+text(186,240,'x',col('x')));
   b+=part('phi',line([55,y0],[325,205],col('phi'),true));b+=arc('phi',55,y0,46,-angle,0,'φ');
   b+=curve('t',Array.from({length:61},(_,i)=>[55+270*i/60,y0+height*(i/60)**2]));
   b+=part('t',`<circle cx="${55+270*t}" cy="${y0+height*t*t}" r="6" fill="${col('t')}"/>`)+text(285,193,'Target');
  } else if(p.mode==='rain'){
   b+=line([40,90],[370,90])+text(313,75,'North →');
   const pose=p.pose??0,bike=pose===0?80:160;
   b+=arrow('bike',170,90,bike,0,'bike',pose===0?218:299,113);
   b+=arrow('rain',170,90,80,80,'rain',263,192);
   b+=arrow('N',170,212,80,0,'v_N',193,235);b+=arrow('D',90,90,0,80,'v_D',51,148);
   b+=part('angle',line([170,90],[170+(pose===0?0:pose===2?80:-80),170],col('angle'),true)+text(pose===2?203:126,160,pose===0?'vertical':'45°',col('angle')));
  } else if(p.mode==='incline'){
   const a=19*Math.PI/180,theta=65*Math.PI/180,A=280*Math.tan(theta),B=A-280*Math.tan(a);
   b+=line([35,210],[365,210-330*Math.tan(a)]);b+=curve('L',Array.from({length:61},(_,i)=>{const s=i/60;return[35+280*s,210-A*s+B*s*s];}));
   b+=arrow('u',35,210,115*Math.cos(theta),-115*Math.sin(theta),'u',64,98);b+=arrow('g',270,36,0,56,'g',282,63);
   b+=arc('alpha',35,210,55,0,19,'α',87,236);b+=arc('beta',35,210,95,19,65,'β',130,153);
   b+=part('L',line([55,226],[330,133],col('L'))+text(201,196,'L',col('L')));
   b+=part('T',`<circle cx="${35+280*t}" cy="${210-A*t+B*t*t}" r="6" fill="${col('T')}"/>`);
  } else if(p.mode==='run'){
   b+=line([35,205],[375,205]);b+=arrow('u',55,195,78,0,'u',91,219);b+=arrow('v0',133,195,85,-125,'v₀',227,68);
   b+=arrow('vx',55,195,163,0,'vₓ',189,219);b+=arrow('vy',218,195,0,-125,'vᵧ',230,144);
   b+=part('phi',line([55,195],[218,70],col('phi'),true))+arc('phi',55,195,40,0,37,'φ');
   b+=part('T',text(292,72,'T',col('T')));b+=part('R',line([260,195],[370,195],col('R'))+text(302,220,'R',col('R')));
  }
  // Every quantity has a stable target, even if its geometry is absent in this pose.
  b+=p.quantities.map(q=>part(q.id,'')).join('');
  return `<svg xmlns="http://www.w3.org/2000/svg" data-fig="${E(id)}" viewBox="0 0 400 250" role="img" aria-label="${E(label)}" style="font-family:system-ui,sans-serif"><g data-figpart="${E(id)}:context">${b}</g></svg>`;
 }
});
F.register('v2_atan',{
 title:'Read a non-special inverse tangent',subjects:['Physics'],use_when:'An explicitly approximate angle whose run is carried as an exact squared rational.',
 params:{rise:{type:'number',required:true},runSquared:{type:'string',required:true},at:{type:'number'}},parts:'ratio, angle, result',example:{rise:1500,runSquared:'600000000/49'},
 validate(p){const m=/^(\d+)\/(\d+)$/.exec(p.runSquared||'');return !m||+m[1]<=0||+m[2]<=0||!Number.isFinite(+m[1]/+m[2])||+m[1]/+m[2]<=0||!Number.isFinite(p.rise)||p.rise<=0?['positive rise and positive rational runSquared required']:p.at!=null&&(!Number.isFinite(p.at)||p.at<0||p.at>4)?['at must be 0..4']:[];},
 compute(p){const[n,d]=p.runSquared.split('/').map(Number),run=Math.sqrt(n/d);return{run,angle:Math.atan2(p.rise,run)*180/Math.PI};},animate:{param:'at',end:()=>4},
 render(p,id,label){const r=this.compute(p),t=Math.min(1,(p.at??4)/4),angle=r.angle*t,rad=angle*Math.PI/180;
 return `<svg data-fig="${E(id)}" viewBox="0 0 400 260" role="img" aria-label="${E(label)}" style="font-family:system-ui"><g data-figpart="${E(id)}:ratio"><text x="24" y="32" font-size="18">tan φ = h / x</text><text x="24" y="61" font-size="15">Keep x² = ${E(p.runSquared)} m²</text></g><g data-figpart="${E(id)}:angle"><path d="M40 90 H345 M40 90 L${40+120*Math.cos(rad)} ${90+120*Math.sin(rad)}" stroke="#12717E" stroke-width="3" fill="none"/></g><g data-figpart="${E(id)}:result" opacity="${t}"><text x="24" y="244" font-size="22" fill="#12717E">φ ≈ ${r.angle.toFixed(2)}° below horizontal</text></g></svg>`;}
});
})(typeof window!=='undefined'?window:globalThis);
