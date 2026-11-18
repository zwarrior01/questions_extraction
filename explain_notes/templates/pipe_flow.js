function pipe_flow(p, labels, x) {
  const rawAreas = Array.isArray(p.section_areas) && p.section_areas.length ? p.section_areas : [1, 0.5];
  const n = Math.max(2, Math.min(3, rawAreas.length));
  const areas = rawAreas.slice(0, n).map(v => {
    const z = num(v, x);
    return Number.isFinite(z) ? Math.max(0.03, z) : 1;
  });
  while (areas.length < n) areas.push(areas[areas.length - 1] || 1);

  const rawSpeeds = Array.isArray(p.speeds) ? p.speeds : [];
  const speeds = Array.from({length:n}, (_,i) => {
    const z = num(rawSpeeds[i] ?? NaN, x);
    return Number.isFinite(z) ? Math.max(0, z) : NaN;
  });
  const rawElev = Array.isArray(p.elevation) ? p.elevation : [];
  const elev = Array.from({length:n}, (_,i) => {
    const z = num(rawElev[i] ?? 0, x);
    return Number.isFinite(z) ? z : 0;
  });
  const rawPress = Array.isArray(p.pressures) ? p.pressures : [];
  const pressures = Array.from({length:n}, (_,i) => {
    const z = num(rawPress[i] ?? NaN, x);
    return Number.isFinite(z) ? z : NaN;
  });

  const X = n === 2 ? [56, 294] : [48, 175, 302];
  const maxArea = Math.max(...areas, 0.03);
  const maxElev = Math.max(...elev), minElev = Math.min(...elev);
  const elevSpan = maxElev - minElev;
  const elevScale = elevSpan > 0 ? Math.min(13, 44 / elevSpan) : 0;
  const baseC = 116 + ((maxElev + minElev) * elevScale) / 2;
  const C = elev.map(z => baseC - z * elevScale);
  const H = areas.map(a => Math.max(15, 42 * Math.sqrt(a / maxArea)));

  const clean = (s) => esc(String(s ?? "")
    .replace(/\$+/g, "")
    .replace(/\\rho/g, "ρ").replace(/\\lambda/g, "λ").replace(/\\Delta/g, "Δ")
    .replace(/\^2/g, "²").replace(/_([0-9])/g, "$1"));

  const interp = (arr, t) => {
    if (n === 2) return arr[0] + (arr[1] - arr[0]) * t;
    if (t <= 0.5) { const u=t/0.5; return arr[0] + (arr[1]-arr[0])*u; }
    const u=(t-0.5)/0.5; return arr[1] + (arr[2]-arr[1])*u;
  };
  const xAt = t => n === 2 ? X[0] + (X[1]-X[0])*t : (t<=.5 ? X[0]+(X[1]-X[0])*(t/.5) : X[1]+(X[2]-X[1])*((t-.5)/.5));

  const topPts=[], botPts=[];
  for(let k=0;k<=80;k++){
    const t=k/80, xx=xAt(t), cc=interp(C,t), hh=interp(H,t);
    topPts.push(`${xx.toFixed(1)},${(cc-hh).toFixed(1)}`);
    botPts.push(`${xx.toFixed(1)},${(cc+hh).toFixed(1)}`);
  }
  const waterPoly = [...topPts, ...botPts.slice().reverse()].join(" ");
  let o=`<polygon points="${waterPoly}" style="fill:var(--water)"/>`;
  o+=`<polyline points="${topPts.join(" ")}" style="fill:none;stroke:var(--ink);stroke-width:3;stroke-linejoin:round"/>`;
  o+=`<polyline points="${botPts.join(" ")}" style="fill:none;stroke:var(--ink);stroke-width:3;stroke-linejoin:round"/>`;

  const streamQ=[-0.72,-0.36,0,0.36,0.72];
  for(const q of streamQ){
    const pts=[];
    for(let k=0;k<=80;k++){
      const t=k/80, xx=xAt(t), cc=interp(C,t), hh=interp(H,t);
      pts.push(`${xx.toFixed(1)},${(cc+q*hh*0.80).toFixed(1)}`);
    }
    o+=`<polyline points="${pts.join(" ")}" style="fill:none;stroke:var(--blue);stroke-width:${q===0?1.8:1.25};opacity:.88;stroke-linecap:round"/>`;
  }

  const arrow = (cx,cy,len,colour="var(--green)") => {
    const x0=cx-len/2, x1=cx+len/2;
    return `<line x1="${x0}" y1="${cy}" x2="${x1-5}" y2="${cy}" style="stroke:${colour};stroke-width:2.2;stroke-linecap:round"/>`+
      `<path d="M ${x1-7} ${cy-4} L ${x1} ${cy} L ${x1-7} ${cy+4} Z" style="fill:${colour}"/>`;
  };

  X.forEach((xx,i)=>{
    if(Number.isFinite(speeds[i])){
      const len=Math.max(15,Math.min(58,15+9*speeds[i]));
      o+=arrow(xx,C[i],len);
      o+=`<text x="${xx}" y="${C[i]+H[i]+16}" text-anchor="middle" style="fill:var(--green);font-size:11px">v${i+1} = ${f2(speeds[i])}</text>`;
    }
    o+=`<line x1="${xx}" y1="${C[i]-H[i]-10}" x2="${xx}" y2="${C[i]-H[i]-3}" style="stroke:var(--muted);stroke-width:1.2"/>`;
    o+=`<text x="${xx}" y="${C[i]-H[i]-14}" text-anchor="middle" style="fill:var(--muted);font-size:11px">A${i+1} = ${f2(areas[i])}</text>`;
    if(Number.isFinite(pressures[i])){
      o+=`<text x="${xx}" y="${C[i]+H[i]+31}" text-anchor="middle" style="fill:var(--accent);font-size:11px">P${i+1} = ${f2(pressures[i])} kPa</text>`;
    }
  });

  // Special overlays for the Reynolds-number and Poiseuille lesson uses.
  const expr2=String(rawAreas[1] ?? "");
  const poiseuille = /x\s*\^\s*2|x\s*\*\s*x/.test(expr2) && n===2;
  const reynolds = n===2 && String(rawSpeeds[0] ?? "").trim()==="x" &&
    String(rawSpeeds[1] ?? "").trim()==="x" && Math.abs(areas[0]-areas[1])<1e-9;
  const bernoulliExplore = n===2 && rawAreas[0]===1 && String(rawAreas[1] ?? "").trim()==="x" &&
    rawSpeeds[0]===2 && String(rawSpeeds[1] ?? "").replace(/\s+/g,"")==="2/x" &&
    Number(p.density)===1000 && Math.abs(elev[0]-elev[1])<1e-9;

  if(bernoulliExplore){
    const rho=Number(p.density);
    const dpKPa=0.5*rho*(speeds[1]*speeds[1]-speeds[0]*speeds[0])/1000;
    const yP=Math.max(...C.map((c,i)=>c+H[i]))+32;
    const p2Text=Math.abs(dpKPa)<0.005 ? "P2 = P0" : `P2 = P0 - ${f2(dpKPa)} kPa`;
    o+=`<text x="${X[0]}" y="${yP}" text-anchor="middle" style="fill:var(--accent);font-size:11px">P1 = P0</text>`;
    o+=`<text x="${X[1]}" y="${yP}" text-anchor="middle" style="fill:var(--accent);font-size:11px">${p2Text}</text>`;
    o+=`<text x="175" y="${yP+18}" text-anchor="middle" style="fill:var(--accent);font-size:12px">ΔP = P1 - P2 = ${f2(dpKPa)} kPa</text>`;
  }

  if(reynolds){
    const factor=Number.isFinite(x) ? x : (Number.isFinite(speeds[0]) ? speeds[0] : 1);
    const marker=42 + Math.max(0,Math.min(1,(factor-0.25)/3.75))*266;
    const y0=Math.max(...C.map((c,i)=>c+H[i]))+38;
    o+=`<text x="175" y="${y0}" text-anchor="middle" style="fill:var(--ink);font-size:12px">speed = ${f2(factor)}× baseline · Re/Re₀ = ${f2(factor)}×</text>`;
    o+=`<line x1="42" y1="${y0+20}" x2="308" y2="${y0+20}" style="stroke:var(--muted);stroke-width:1.5"/>`+
       `<path d="M 302 ${y0+16} L 310 ${y0+20} L 302 ${y0+24} Z" style="fill:var(--muted)"/>`;
    o+=`<text x="42" y="${y0+36}" text-anchor="start" style="fill:var(--blue);font-size:11px">smooth / ordered</text>`+
       `<text x="308" y="${y0+36}" text-anchor="end" style="fill:var(--accent);font-size:11px">greater instability tendency</text>`;
    o+=`<circle cx="${marker}" cy="${y0+20}" r="5" style="fill:var(--green);stroke:var(--card);stroke-width:1.5"/>`;
    const miniY=y0+56;
    for(let j=-1;j<=1;j++){
      const yy=miniY+j*7;
      o+=`<line x1="50" y1="${yy}" x2="130" y2="${yy}" style="stroke:var(--blue);stroke-width:1.2"/>`;
      const pts=[];
      for(let k=0;k<=20;k++){
        const xx=220+k*4, phase=k/20*Math.PI*3;
        pts.push(`${xx},${(yy+Math.sin(phase+j*.6)*3.5).toFixed(1)}`);
      }
      o+=`<polyline points="${pts.join(" ")}" style="fill:none;stroke:var(--accent);stroke-width:1.2"/>`;
    }
  }

  if(poiseuille){
    const radiusFactor=Math.sqrt(areas[1]/areas[0]);
    const flowFactor=Math.pow(radiusFactor,4);
    const speedFactor=Math.pow(radiusFactor,2);
    const px=238, cc=interp(C,0.76), hh=interp(H,0.76)*0.76;
    const gain=Math.max(.35,Math.min(4,speedFactor));
    o+=`<line x1="${px}" y1="${cc-hh}" x2="${px}" y2="${cc+hh}" style="stroke:var(--accent);stroke-width:1.2;opacity:.75"/>`;
    for(let j=-3;j<=3;j++){
      const r=j/3, yy=cc+r*hh, frac=Math.max(0,1-r*r);
      if(frac < 1e-9) o+=`<circle cx="${px}" cy="${yy}" r="2" style="fill:var(--accent)"/>`;
      else {
        const len=Math.min(56,18*frac*gain);
        o+=arrow(px+len/2,yy,len,"var(--accent)");
      }
    }
    const y0=Math.max(...C.map((c,i)=>c+H[i]))+40;
    o+=`<text x="175" y="${y0}" text-anchor="middle" style="fill:var(--ink);font-size:12px">r/r₀ = ${f2(radiusFactor)}× · Q/Q₀ = (${f2(radiusFactor)})⁴ = ${f2(flowFactor)}×</text>`;
    o+=`<text x="175" y="${y0+18}" text-anchor="middle" style="fill:var(--accent);font-size:11px">Poiseuille: velocity scale ∝ r², total flow ∝ r⁴</text>`;
  }

  // Short labels stay next to their named sections; long explanatory labels go below as a legend.
  if(labels?.wide_section){
    const txt=String(labels.wide_section), long=txt.length>18;
    o+=`<text x="${long?8:X[0]}" y="${C[0]+H[0]+(Number.isFinite(pressures[0])?47:31)}" text-anchor="${long?'start':'middle'}" style="fill:var(--ink);font-size:11px">${clean(txt)}</text>`;
  }
  if(labels?.narrow_section){
    const i=n-1, txt=String(labels.narrow_section), long=txt.length>18;
    o+=`<text x="${long?342:X[i]}" y="${C[i]+H[i]+(Number.isFinite(pressures[i])?47:31)}" text-anchor="${long?'end':'middle'}" style="fill:var(--ink);font-size:11px">${clean(txt)}</text>`;
  }

  const legend=[];
  if(labels?.pressure_labels) legend.push(`<span><i style="background:var(--accent)"></i>${clean(labels.pressure_labels)}</span>`);
  if(labels?.flow_arrows) legend.push(`<span><i style="background:var(--green)"></i>${clean(labels.flow_arrows)}</span>`);
  if(poiseuille) legend.push(`<span><i style="background:var(--accent)"></i>Velocity is zero at the wall and largest at the centre.</span>`);

  const minY=Math.min(...C.map((c,i)=>c-H[i]))-35;
  const extra=reynolds ? 112 : (poiseuille ? 76 : (bernoulliExplore ? 62 : 0));
  const maxY=Math.max(...C.map((c,i)=>c+H[i]))+(labels?.wide_section||labels?.narrow_section?58:38)+extra;
  return `<svg class="fig" viewBox="0 ${Math.floor(minY)} 350 ${Math.ceil(maxY-minY)}" role="img" aria-label="flow through a pipe of changing area">${o}</svg>${legend.length?`<div class="legend">${legend.join("")}</div>`:""}`;
}
