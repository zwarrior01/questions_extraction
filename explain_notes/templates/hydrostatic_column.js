function hydrostatic_column(p, labels, x) {
  const rawH = Array.isArray(p.layer_heights) && p.layer_heights.length ? p.layer_heights : [p.depth ?? 1];
  const rawD = Array.isArray(p.densities) && p.densities.length ? p.densities : [1000];
  const hs = rawH.map(v => { const z=num(v,x); return Number.isFinite(z)?Math.max(0,z):0; });
  const ds = hs.map((_,i)=>{ const z=num(rawD[i] ?? rawD[rawD.length-1] ?? 1000,x); return Number.isFinite(z)?Math.max(1,z):1000; });
  const sp0=num(p.surface_pressure ?? 0,x), sp=Number.isFinite(sp0)?sp0:0;
  const dep0=num(p.depth ?? hs.reduce((a,b)=>a+b,0),x), depth=Number.isFinite(dep0)?Math.max(0,dep0):0;
  const g=10;
  const total=hs.reduce((a,b)=>a+b,0);
  const exploreDepth = rawH.length===1 && String(rawH[0]).trim()==='x' && String(p.depth ?? '').trim()==='x';
  const bubbleMode = rawH.length===1 && ds.length===1 && depth>=8 && sp>0 && sp<95000;
  const clean=s=>esc(String(s??'').replace(/\$+/g,'').replace(/\\rho/g,'ρ').replace(/\\Delta/g,'Δ').replace(/\^2/g,'²').replace(/_([0-9])/g,'$1'));

  const left=108,right=242, top=52;
  const fullH=168;
  const displayMax = exploreDepth ? 20 : Math.max(total,depth,0.001);
  const shownH = exploreDepth ? fullH*Math.min(1,depth/displayMax) : fullH;
  const bottom = top + shownH;
  const YfromTop = d => top + (exploreDepth ? fullH*(d/displayMax) : fullH*(d/displayMax));
  const pressureAt = d => {
    let rem=Math.max(0,d), pg=0;
    for(let i=0;i<hs.length && rem>0;i++) { const take=Math.min(rem,hs[i]); pg += ds[i]*g*take; rem-=take; }
    if(rem>0 && ds.length) pg += ds[ds.length-1]*g*rem;
    return sp+pg;
  };
  const totalGauge=pressureAt(depth)-sp;
  let o='';

  // A faint full-depth guide makes the explore geometry visibly scale with x.
  if(exploreDepth){
    o += `<rect x="${left}" y="${top}" width="${right-left}" height="${fullH}" style="fill:none;stroke:var(--muted);stroke-width:1.2;stroke-dasharray:5 4;opacity:.55"/>`;
  }

  // Draw current liquid layers from the free surface downward.
  let cum=0;
  const opac=[.34,.58,.72];
  hs.forEach((h,i)=>{
    if(h<=0) return;
    const y0=YfromTop(cum), y1=YfromTop(cum+h), hh=Math.max(0,y1-y0);
    o += `<rect x="${left+2}" y="${y0}" width="${right-left-4}" height="${hh}" style="fill:var(--water);opacity:${opac[Math.min(i,opac.length-1)]}"/>`;
    if(i>0) o += `<line x1="${left}" y1="${y0}" x2="${right}" y2="${y0}" style="stroke:var(--accent);stroke-width:2"/>`;
    if(hh>30) o += `<text x="${(left+right)/2}" y="${y0+hh/2+4}" text-anchor="middle" style="fill:var(--ink);font-size:11px">ρ${i+1} = ${f2(ds[i])} kg/m³</text>`;
    cum+=h;
  });
  o += `<line x1="${left}" y1="${top}" x2="${right}" y2="${top}" style="stroke:var(--blue);stroke-width:2"/>`;
  const vesselBottom = top+fullH;
  o += `<path d="M ${left} ${top-12} V ${vesselBottom} H ${right} V ${top-12}" style="fill:none;stroke:var(--ink);stroke-width:3"/>`;

  // Depth bracket ends at the actual sampled depth.
  const yDepth=YfromTop(depth);
  o += `<line x1="${left-24}" y1="${top}" x2="${left-24}" y2="${yDepth}" style="stroke:var(--muted);stroke-width:1.4"/>`;
  o += `<line x1="${left-30}" y1="${top}" x2="${left-18}" y2="${top}" style="stroke:var(--muted);stroke-width:1.2"/>`;
  o += `<line x1="${left-30}" y1="${yDepth}" x2="${left-18}" y2="${yDepth}" style="stroke:var(--muted);stroke-width:1.2"/>`;
  o += `<text x="${left-34}" y="${(top+yDepth)/2+4}" text-anchor="end" style="fill:var(--muted);font-size:11px">${f2(depth)} m</text>`;

  // Pressure labels at surface and selected depth.
  o += `<text x="340" y="${top+4}" text-anchor="end" style="fill:var(--muted);font-size:11px">P₀ = ${f2(sp/1000)} kPa</text>`;
  if (exploreDepth) {
    o += `<text x="340" y="${top+24}" text-anchor="end" style="fill:var(--accent);font-size:11px">P = ${f2(pressureAt(depth)/1000)} kPa abs</text>`;
    o += `<text x="340" y="${top+39}" text-anchor="end" style="fill:var(--green);font-size:11px">Pg = ${f2(totalGauge/1000)} kPa</text>`;
  } else {
    const depthLabelY=Math.min(top+fullH+10,Math.max(top+25,yDepth-4));
    o += `<line x1="${right}" y1="${yDepth}" x2="${right+14}" y2="${yDepth}" style="stroke:var(--accent);stroke-width:1.2"/>`;
    o += `<text x="340" y="${depthLabelY}" text-anchor="end" style="fill:var(--accent);font-size:11px">P = ${f2(pressureAt(depth)/1000)} kPa abs</text>`;
    o += `<text x="340" y="${depthLabelY+15}" text-anchor="end" style="fill:var(--green);font-size:11px">Pg = ${f2(totalGauge/1000)} kPa</text>`;
  }

  const legend=[];
  if(exploreDepth) legend.push(`<span>Dashed outline = 20 m slider maximum.</span>`);
  if(labels?.free_surface) legend.push(`<span><i style="background:var(--blue)"></i>${clean(labels.free_surface)}</span>`);
  if(labels?.interfaces && hs.length>1) {
    const yi=YfromTop(hs[0]);
    o += `<line x1="${right}" y1="${yi}" x2="${right+12}" y2="${yi}" style="stroke:var(--accent);stroke-width:1.2"/>`;
    o += `<text x="${right+16}" y="${yi-7}" style="fill:var(--accent);font-size:11px">interface</text>`;
    legend.push(`<span><i style="background:var(--accent)"></i>${clean(labels.interfaces)}</span>`);
  }
  if(labels?.depth_marker) legend.push(`<span>${clean(labels.depth_marker)}</span>`);

  // Bubble-rise teaching use: surrounding pressure falls upward, so bubble size increases upward.
  if(bubbleMode){
    const bx=172;
    const dsamp=[.90,.65,.40,.17];
    dsamp.forEach((frac,i)=>{
      const d=depth*frac, yy=YfromTop(d), pr=pressureAt(d);
      const r=4.2*Math.sqrt(pressureAt(depth)/pr);
      o += `<circle cx="${bx+(i%2?18:-12)}" cy="${yy}" r="${r.toFixed(1)}" style="fill:var(--card);stroke:var(--blue);stroke-width:1.7"/>`;
    });
    o += `<path d="M 205 ${YfromTop(depth*.78)} C 224 ${YfromTop(depth*.65)}, 224 ${YfromTop(depth*.38)}, 208 ${YfromTop(depth*.20)}" style="fill:none;stroke:var(--green);stroke-width:1.6;stroke-dasharray:4 3"/>`;
    o += `<path d="M 203 ${YfromTop(depth*.20)+7} L 208 ${YfromTop(depth*.20)} L 213 ${YfromTop(depth*.20)+7} Z" style="fill:var(--green)"/>`;
    legend.push(`<span><i style="background:var(--green)"></i>As a bubble rises, surrounding pressure falls and the bubble expands.</span>`);
  }

  if(hs.length>1){
    hs.forEach((h,i)=>{
      legend.push(`<span>Layer ${i+1}: ${f2(h)} m at ρ=${f2(ds[i])}; ΔP=${f2(ds[i]*g*h/1000)} kPa.</span>`);
    });
  }

  const maxY=top+fullH+34;
  return `<svg class="fig" viewBox="0 0 350 ${maxY}" role="img" aria-label="hydrostatic liquid column with depth and pressure labels">${o}</svg>${legend.length?`<div class="legend">${legend.join('')}</div>`:''}`;
}
