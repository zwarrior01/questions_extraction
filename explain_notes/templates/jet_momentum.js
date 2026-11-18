function jet_momentum(p, labels, x) {
  const v0=num(p.jet_speed ?? 4,x), v=Number.isFinite(v0)?Math.max(0,v0):4;
  const rawF=Array.isArray(p.turning_fractions)?p.turning_fractions:[p.turning_fractions ?? 1];
  const fs=rawF.map(z=>{const q=num(z,x);return Number.isFinite(q)?Math.max(0,q):0;});
  const rawDir=Array.isArray(p.outlet_direction)?p.outlet_direction:[p.outlet_direction ?? 'reverse'];
  const dirs=fs.map((_,i)=>String(rawDir[i] ?? rawDir[0] ?? 'reverse').toLowerCase());
  const rr0=num(p.reverse_speed_ratio ?? 1,x), reverseRatio=Number.isFinite(rr0)?Math.max(0,rr0):1;
  const explore=String(p.reverse_speed_ratio ?? '').trim()==='x' && fs.filter(f=>f>0).length===1;
  const DELTA='Δ', RHO='ρ';
  const clean=s=>esc(String(s??'').replace(/\$+/g,'').replace(/\\rho/g,'ρ').replace(/\\Delta/g,'Δ').replace(/\^2/g,'²').replace(/_([0-9])/g,'$1'));
  const arrow=(x0,y0,x1,y1,col,w=2.4)=>{
    const dx=x1-x0,dy=y1-y0,L=Math.hypot(dx,dy)||1,ux=dx/L,uy=dy/L;
    const bx=x1-8*ux,by=y1-8*uy,px=-uy,py=ux;
    return `<line x1="${x0}" y1="${y0}" x2="${bx}" y2="${by}" style="stroke:${col};stroke-width:${w};stroke-linecap:round"/>`+
      `<path d="M ${bx+4.5*px} ${by+4.5*py} L ${x1} ${y1} L ${bx-4.5*px} ${by-4.5*py} Z" style="fill:${col}"/>`;
  };
  const cx=174, cy=112;
  let o='', legend=[];

  // Incident jet. Static use shows a conceptual turn/stop device; explore shows a plate.
  if (!explore) o += `<rect x="${cx-18}" y="48" width="36" height="128" rx="8" style="fill:var(--card);stroke:var(--ink);stroke-width:2.5"/>`;
  else o += `<rect x="${cx-7}" y="48" width="14" height="128" rx="5" style="fill:var(--card);stroke:var(--ink);stroke-width:2.5"/>`;
  const hitX = explore ? cx-11 : cx-22;
  o += `<line x1="24" y1="${cy}" x2="${hitX}" y2="${cy}" style="stroke:var(--blue);stroke-width:11;stroke-linecap:round"/>`;
  o += arrow(32,cy,hitX-4,cy,'var(--blue)',2.2);
  o += `<text x="30" y="${cy-14}" style="fill:var(--blue);font-size:11px">incoming v = ${f2(v)} m/s</text>`;

  if (!explore) {
    // Three outcome lanes: unchanged, stopped, reversed.
    const lanes=[66,112,158];
    let totalWeight=0;
    fs.forEach((f,i)=>{
      if(f<=0) return;
      const d=dirs[i]||'reverse', y=lanes[i%lanes.length];
      const unchanged=d.includes('unchanged')||d.includes('straight')||d.includes('forward');
      const stopped=d.includes('stop');
      const reversed=d.includes('reverse')||(!unchanged&&!stopped);
      const weight=unchanged?0:stopped?f:2*f;
      totalWeight += weight;
      const fracText=`${f2(100*f)}%`;
      if(unchanged){
        o += `<path d="M ${cx+18} ${cy-20} Q ${cx+30} ${y}, ${cx+42} ${y}" style="fill:none;stroke:var(--muted);stroke-width:1.4"/>`;
        o += `<line x1="${cx+42}" y1="${y}" x2="326" y2="${y}" style="stroke:var(--green);stroke-width:5;stroke-linecap:round"/>`;
        o += arrow(cx+46,y,326,y,'var(--green)',1.8);
        o += `<text x="321" y="${y-9}" text-anchor="end" style="fill:var(--green);font-size:11px">${fracText} unchanged</text>`;

      } else if(stopped){
        o += `<circle cx="${cx}" cy="${y}" r="6" style="fill:var(--accent)"/>`;
        o += `<line x1="${cx+18}" y1="${y}" x2="${cx+42}" y2="${y}" style="stroke:var(--muted);stroke-width:1.2"/>`;
        o += `<text x="321" y="${y-9}" text-anchor="end" style="fill:var(--accent);font-size:11px">${fracText} stopped</text>`;

      } else if(reversed){
        o += `<path d="M ${cx-18} ${cy+20} Q ${cx-30} ${y}, ${cx-42} ${y}" style="fill:none;stroke:var(--muted);stroke-width:1.4"/>`;
        o += `<line x1="${cx-42}" y1="${y}" x2="58" y2="${y}" style="stroke:var(--accent);stroke-width:5;stroke-linecap:round"/>`;
        o += arrow(cx-46,y,58,y,'var(--accent)',1.8);
        o += `<text x="321" y="${y-9}" text-anchor="end" style="fill:var(--accent);font-size:11px">${fracText} reversed</text>`;

      }
    });
    // Reaction on plate: points with incident jet direction (+x).
    const rStart=104, rEnd=104+Math.min(84,52+42*totalWeight);
    o += arrow(rStart,205,rEnd,205,'var(--accent)',3.2);
    o += `<text x="${rStart}" y="194" style="fill:var(--accent);font-size:11px">reaction on device</text>`;
    o += `<text x="328" y="220" text-anchor="end" style="fill:var(--ink);font-size:11px">net momentum-change weight = ${f2(totalWeight)}</text>`;
    legend.push(`<span>Only the x-momentum change matters: unchanged ${DELTA}vx = 0; stopped ${DELTA}vx = -v; reversed ${DELTA}vx = -2v.</span>`);
    legend.push(`<span>With fractions 0.50, 0.25, 0.25, the force weights are 0 + 0.25 + 0.50 = 0.75 of ${RHO}Av².</span>`);
  } else {
    // All flow is stopped/reversed. x is rebound-speed ratio.
    const rho=1000;
    const forcePerArea=rho*v*v*(1+reverseRatio);
    const outSpeed=v*reverseRatio;
    const yOut=156;
    if(reverseRatio>1e-6){
      const len=48+76*reverseRatio;
      o += `<line x1="${cx-8}" y1="${yOut}" x2="${cx-8-len}" y2="${yOut}" style="stroke:var(--accent);stroke-width:8;stroke-linecap:round"/>`;
      o += arrow(cx-14,yOut,cx-8-len,yOut,'var(--accent)',2.1);
      o += `<text x="${cx-16-len}" y="${yOut-11}" style="fill:var(--accent);font-size:11px">rebound = ${f2(reverseRatio)}v = ${f2(outSpeed)} m/s</text>`;
    } else {
      o += `<circle cx="${cx-9}" cy="${yOut}" r="6" style="fill:var(--accent)"/>`;
      o += `<text x="${cx-23}" y="${yOut+4}" text-anchor="end" style="fill:var(--accent);font-size:11px">stopped</text>`;
    }
    // Force arrow length grows with (1+x).
    const rStart=82, rLen=72+72*reverseRatio;
    o += arrow(rStart,213,rStart+rLen,213,'var(--green)',3.4);
    o += `<text x="${rStart}" y="199" style="fill:var(--green);font-size:11px">force on plate</text>`;
    o += `<text x="330" y="213" text-anchor="end" dominant-baseline="middle" style="fill:var(--ink);font-size:12px">F/A = ${f2(forcePerArea/1000)} kPa</text>`;
    legend.push(`<span>Momentum change per kg: ${DELTA}vx = -(1 + x)v, so F/A = ${RHO}v²(1+x).</span>`);
    legend.push(`<span>x = 0: water stops → 16 kPa. x = 1: equal-speed reversal → 32 kPa.</span>`);
  }
  if(labels?.incoming_jet) legend.push(`<span><i style="background:var(--blue)"></i>${clean(labels.incoming_jet)}</span>`);
  if(labels?.outgoing_jet) legend.push(`<span>${clean(labels.outgoing_jet)}</span>`);
  if(labels?.reaction) legend.push(`<span><i style="background:var(--accent)"></i>${clean(labels.reaction)}</span>`);
  return `<svg class="fig" viewBox="0 28 350 212" role="img" aria-label="water jet momentum change and reaction force">${o}</svg>${legend.length?`<div class="legend">${legend.join('')}</div>`:''}`;
}
