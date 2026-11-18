function bubble_or_drop(p, labels, x) {
  const rawR=p.radius ?? 0.001;
  const radii=(Array.isArray(rawR)?rawR:[rawR]).map(v=>{
    const z=num(v,x); return Number.isFinite(z)?Math.max(1e-9,z):1e-3;
  });
  const s0=num(p.surface_tension ?? 0.072,x), S=Number.isFinite(s0)?Math.max(0,s0):0;
  const n0=num(p.number_of_drops ?? radii.length,x), N=Number.isFinite(n0)?Math.max(1,Math.round(n0)):1;
  const ambient0=num(p.ambient_pressure ?? 0,x), ambient=Number.isFinite(ambient0)?ambient0:0;
  const depth0=num(p.depth ?? NaN,x), depth=Number.isFinite(depth0)?Math.max(0,depth0):NaN;
  const clean=s=>esc(String(s??'').replace(/\$+/g,'').replace(/\\Delta/g,'Δ').replace(/\\pi/g,'π').replace(/\^2/g,'²').replace(/\^3/g,'³').replace(/_([0-9])/g,'$1'));
  const arrow=(x0,y0,x1,y1,col)=>{
    const dx=x1-x0,dy=y1-y0,L=Math.hypot(dx,dy)||1,ux=dx/L,uy=dy/L;
    const bx=x1-7*ux,by=y1-7*uy,px=-uy,py=ux;
    return `<line x1="${x0}" y1="${y0}" x2="${bx}" y2="${by}" style="stroke:${col};stroke-width:2;stroke-linecap:round"/>`+
      `<path d="M ${bx+4*px} ${by+4*py} L ${x1} ${y1} L ${bx-4*px} ${by-4*py} Z" style="fill:${col}"/>`;
  };
  const doubleCircle=(cx,cy,r,col)=>
    `<circle cx="${cx}" cy="${cy}" r="${r}" style="fill:var(--card);stroke:${col};stroke-width:2.5"/>`+
    `<circle cx="${cx}" cy="${cy}" r="${Math.max(2,r-5)}" style="fill:none;stroke:${col};stroke-width:1.2;opacity:.65"/>`;

  let o='', legend=[];

  // Two soap bubbles merge in vacuum. Two interfaces => ΔP = 4S/r.
  if (radii.length>1 || (N===2 && String(labels?.sphere||'').toLowerCase().includes('bubble'))) {
    const r1=radii[0], r2=radii[1] ?? radii[0];
    const R=Math.sqrt(r1*r1+r2*r2);
    const maxR=Math.max(r1,r2,R);
    const scale=38/maxR;
    const a=Math.max(12,r1*scale), b=Math.max(12,r2*scale), c=Math.max(12,R*scale);
    const y=102, x1=60, x2=142, x3=280;
    o+=doubleCircle(x1,y,a,'var(--blue)');
    o+=doubleCircle(x2,y,b,'var(--accent)');
    o+=arrow(188,y,229,y,'var(--green)');
    o+=doubleCircle(x3,y,c,'var(--green)');
    o+=`<text x="${x1}" y="${y+a+18}" text-anchor="middle" style="fill:var(--blue);font-size:11px">r1 = ${f2(r1*1000)} mm</text>`;
    o+=`<text x="${x2}" y="${y+b+18}" text-anchor="middle" style="fill:var(--accent);font-size:11px">r2 = ${f2(r2*1000)} mm</text>`;
    o+=`<text x="${x3}" y="${y+c+18}" text-anchor="middle" style="fill:var(--green);font-size:11px">R = ${f2(R*1000)} mm</text>`;
    const dp1=4*S/r1, dp2=4*S/r2;
    o+=`<text x="${x1}" y="38" text-anchor="middle" style="fill:var(--blue);font-size:11px">ΔP1 = ${f2(dp1)} Pa</text>`;
    o+=`<text x="${x2}" y="38" text-anchor="middle" style="fill:var(--accent);font-size:11px">ΔP2 = ${f2(dp2)} Pa</text>`;
    o+=`<text x="${x3}" y="38" text-anchor="middle" style="fill:var(--green);font-size:11px">R² = r1² + r2²</text>`;
    legend.push(`<span><i style="background:var(--blue)"></i>Smaller bubble: higher inside pressure because ΔP = 4S/r.</span>`);
    legend.push(`<span><i style="background:var(--muted)"></i>Each soap bubble is drawn with two interfaces.</span>`);
    legend.push(`<span>At fixed temperature in vacuum, gas amount ∝ PV ∝ r², so merging gives R² = r1² + r2².</span>`);
    if(labels?.sphere) legend.push(`<span>${clean(labels.sphere)}</span>`);
    if(labels?.pressure_inside) legend.push(`<span>${clean(labels.pressure_inside)}</span>`);
    if(labels?.interface) legend.push(`<span>${clean(labels.interface)}</span>`);
  }
  // Many equal liquid droplets coalesce. Volume conserved; area decreases.
  else if (N>1) {
    const r=radii[0], R=r*Math.cbrt(N);
    const small=6.2, big=small*Math.cbrt(N);
    const cols=Math.ceil(Math.sqrt(N)), rows=Math.ceil(N/cols), gap=15;
    const gridW=(cols-1)*gap+2*small, gridH=(rows-1)*gap+2*small;
    const gx=24, gy=54;
    for(let i=0;i<N;i++){
      const row=Math.floor(i/cols), col=i%cols;
      const cx=gx+small+col*gap, cy=gy+small+row*gap;
      o+=`<circle cx="${cx}" cy="${cy}" r="${small}" style="fill:var(--water);fill-opacity:.55;stroke:var(--blue);stroke-width:1.5"/>`;
    }
    const arrowY=gy+gridH/2;
    o+=arrow(154,arrowY,218,arrowY,'var(--green)');
    const bx=278, by=arrowY;
    o+=`<circle cx="${bx}" cy="${by}" r="${big}" style="fill:var(--water);fill-opacity:.55;stroke:var(--green);stroke-width:2.5"/>`;
    o+=`<text x="${gx+gridW/2}" y="${gy+gridH+22}" text-anchor="middle" style="fill:var(--ink);font-size:11px">${N} drops, r = ${f2(r*1000)} mm</text>`;
    o+=`<text x="${bx}" y="${by+big+20}" text-anchor="middle" style="fill:var(--green);font-size:11px">1 drop, R = ${f2(R*1000)} mm</text>`;
    const Ai=N*4*Math.PI*r*r, Af=4*Math.PI*R*R, dA=Ai-Af, release=S*dA;
    o+=`<text x="190" y="30" text-anchor="middle" style="fill:var(--accent);font-size:11px">volume conserved: R = N^(1/3) r = ${f2(R*1000)} mm</text>`;
    legend.push(`<span><i style="background:var(--blue)"></i>Initial area = ${f2(Ai*1e6)} mm².</span>`);
    legend.push(`<span><i style="background:var(--green)"></i>Final area = ${f2(Af*1e6)} mm²; area falls by factor ${f2(Ai/Af)}.</span>`);
    legend.push(`<span>Surface energy released = SΔA = ${f2(release*1e6)} μJ.</span>`);
    if(labels?.sphere) legend.push(`<span>${clean(labels.sphere)}</span>`);
    if(labels?.interface) legend.push(`<span>${clean(labels.interface)}</span>`);
    if(labels?.tension) legend.push(`<span>${clean(labels.tension)}</span>`);
  }
  // One curved liquid interface: ΔP = 2S/r.
  else {
    const r=radii[0], dp=2*S/r, cx=175,cy=112,R=54;
    o+=`<circle cx="${cx}" cy="${cy}" r="${R}" style="fill:var(--water);fill-opacity:.42;stroke:var(--blue);stroke-width:3"/>`;
    o+=`<line x1="${cx}" y1="${cy}" x2="${cx+R}" y2="${cy}" style="stroke:var(--muted);stroke-width:1.4"/>`;
    o+=`<text x="${cx+R/2}" y="${cy-8}" text-anchor="middle" style="fill:var(--muted);font-size:11px">r = ${f2(r*1000)} mm</text>`;
    o+=`<text x="${cx-18}" y="${cy+27}" text-anchor="middle" style="fill:var(--ink);font-size:12px">Pinside</text>`;
    o+=`<text x="${cx+R+48}" y="${cy+4}" text-anchor="middle" style="fill:var(--muted);font-size:11px">Poutside</text>`;
    o+=arrow(cx+R+42,cy-26,cx+R+4,cy-10,'var(--accent)');
    o+=`<text x="${cx+R+48}" y="${cy-31}" text-anchor="middle" style="fill:var(--accent);font-size:11px">curved interface</text>`;
    // Surface tension acts tangentially along the interface.
    o+=arrow(cx-30,cy-R+8,cx-8,cy-R-4,'var(--green)');
    o+=arrow(cx+30,cy-R+8,cx+8,cy-R-4,'var(--green)');
    o+=`<text x="${cx}" y="${cy-R-31}" text-anchor="middle" style="fill:var(--green);font-size:11px">tangential surface tension</text>`;
    o+=`<text x="${cx}" y="205" text-anchor="middle" style="fill:var(--accent);font-size:12px">ΔP = Pinside - Poutside = ${f2(dp)} Pa</text>`;
    legend.push(`<span><i style="background:var(--blue)"></i>One liquid interface: ΔP = 2S/r.</span>`);
    legend.push(`<span>At fixed S, smaller r means larger pressure jump.</span>`);
    if(labels?.pressure_inside) legend.push(`<span>${clean(labels.pressure_inside)}</span>`);
    if(Number.isFinite(depth)) legend.push(`<span>Depth = ${f2(depth)} m. Depth can change the outside-pressure baseline, but the Laplace jump remains 2S/r for the same S and r.</span>`);
    if(ambient) legend.push(`<span>Ambient pressure = ${f2(ambient/1000)} kPa; the diagram shows the Laplace pressure difference.</span>`);
  }

  return `<svg class="fig" viewBox="0 0 350 230" role="img" aria-label="surface tension, Laplace pressure, and coalescence">${o}</svg>${legend.length?`<div class="legend">${legend.join('')}</div>`:''}`;
}
