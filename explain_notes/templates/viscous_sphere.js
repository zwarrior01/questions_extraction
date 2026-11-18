function viscous_sphere(p, labels, x) {
  const val=(v,d)=>{const z=num(v??d,x);return Number.isFinite(z)?z:d;};
  const r=Math.max(1e-9,val(p.sphere_radius,.0002));
  const rhoS=Math.max(0,val(p.sphere_density,2500));
  const rhoF=Math.max(0,val(p.fluid_density,1000));
  const eta=Math.max(1e-12,val(p.viscosity,.5));
  const v=Math.max(0,val(p.speed,.03));
  const fall=Math.max(0,val(p.fall_distance,.1));
  const g=9.8,V=4*Math.PI*r*r*r/3;
  const W=rhoS*V*g,B=rhoF*V*g,D=6*Math.PI*eta*r*v;
  const vt=2*r*r*g*Math.max(0,rhoS-rhoF)/(9*eta);
  const terminal=Math.abs(v-vt)<=Math.max(2e-7,Math.abs(vt)*.01);
  const clean=s=>esc(String(s??'').replace(/\$+/g,'').replace(/\\pi/g,'π').replace(/\\eta/g,'η').replace(/\\rho/g,'ρ').replace(/\^2/g,'²').replace(/_([0-9])/g,'$1'));
  const micro=n=>`${f2(n*1e6)} μN`;
  const mmps=n=>`${f2(n*1000)} mm/s`;
  const arrow=(x0,y0,x1,y1,col,w=2.5)=>{
    const dx=x1-x0,dy=y1-y0,L=Math.hypot(dx,dy)||1,ux=dx/L,uy=dy/L;
    const bx=x1-8*ux,by=y1-8*uy,px=-uy,py=ux;
    return `<line x1="${x0}" y1="${y0}" x2="${bx}" y2="${by}" style="stroke:${col};stroke-width:${w};stroke-linecap:round"/>`+
      `<path d="M ${bx+4.5*px} ${by+4.5*py} L ${x1} ${y1} L ${bx-4.5*px} ${by-4.5*py} Z" style="fill:${col}"/>`;
  };
  const cx=175,cy=118,R=30;
  let o='',legend=[];
  o += `<rect x="30" y="24" width="290" height="188" rx="8" style="fill:var(--water);opacity:.34;stroke:var(--blue);stroke-width:2"/>`;
  o += `<text x="44" y="45" style="fill:var(--muted);font-size:11px">${clean(labels?.fluid||'viscous fluid')}</text>`;
  o += `<circle cx="${cx}" cy="${cy}" r="${R}" style="fill:var(--card);stroke:var(--ink);stroke-width:2.5"/>`;
  o += `<circle cx="${cx}" cy="${cy}" r="3.5" style="fill:var(--ink)"/>`;
  o += `<line x1="${cx-R}" y1="${cy+12}" x2="116" y2="${cy+34}" style="stroke:var(--muted);stroke-width:1.1"/>`;
  o += `<text x="108" y="${cy+39}" text-anchor="end" style="fill:var(--ink);font-size:11px">${clean(labels?.sphere||'sphere')}</text>`;

  // Motion is vertical, so buoyancy and Stokes drag point straight up; weight points straight down.
  let Lw,Lb,Ld;
  if(terminal){
    Lw=72;
    const up=B+D;
    Lb=Lw*(B/up);
    Ld=Lw*(D/up); // visual upward lengths add exactly to the weight length
  } else {
    Lw=48;
    Lb=Math.max(24,Lw*(B/Math.max(W,1e-15)));
    Ld=Math.min(72,Lw*(D/Math.max(W,1e-15))); // cap huge drag in use 1
  }
  const bX=cx-10,dX=cx+10;
  o += arrow(cx,cy,cx,cy+Lw,'var(--accent)',3);
  o += `<text x="${cx+14}" y="${cy+Lw*0.62}" style="fill:var(--accent);font-size:11px">W ${micro(W)}</text>`;
  o += arrow(bX,cy,bX,cy-Lb,'var(--green)',3);
  o += `<text x="72" y="84" style="fill:var(--green);font-size:11px">B ${micro(B)}</text>`;
  o += arrow(dX,cy,dX,cy-Ld,'var(--blue)',3);
  o += `<text x="206" y="84" style="fill:var(--blue);font-size:11px">D ${micro(D)}</text>`;

  // Keep downward motion visible even at terminal speed.
  const vLen=terminal?48:66;
  o += `<text x="330" y="56" text-anchor="end" style="fill:var(--muted);font-size:11px">v = ${mmps(v)}</text>`;
  o += arrow(300,70,300,70+vLen,'var(--muted)',2.5);
  if(fall>0){
    o += `<line x1="48" y1="72" x2="48" y2="172" style="stroke:var(--muted);stroke-width:1.2;stroke-dasharray:4 3"/>`;
    o += `<line x1="43" y1="72" x2="53" y2="72" style="stroke:var(--muted);stroke-width:1.1"/>`;
    o += `<line x1="43" y1="172" x2="53" y2="172" style="stroke:var(--muted);stroke-width:1.1"/>`;
    o += `<text x="58" y="126" style="fill:var(--muted);font-size:11px">fall ${f2(fall)} m</text>`;
  }

  if(terminal){
    o += `<text x="175" y="198" text-anchor="middle" style="fill:var(--green);font-size:12px">terminal: W = B + D; a = 0; v &gt; 0</text>`;
    legend.push(`<span><i style="background:var(--green)"></i>Terminal speed vt = 2r²g(ρs-ρf)/(9η) = ${mmps(vt)}.</span>`);
    legend.push(`<span>Force balance: W = ${micro(W)}; B + D = ${micro(B+D)}.</span>`);
  } else {
    o += `<text x="175" y="188" text-anchor="middle" style="fill:var(--muted);font-size:11px">force arrows not to scale</text>`;
    o += `<text x="175" y="204" text-anchor="middle" style="fill:var(--ink);font-size:12px">Stokes drag D = 6πηrv</text>`;
    legend.push(`<span><i style="background:var(--blue)"></i>Stokes drag D = 6πηrv = ${micro(D)} at v = ${mmps(v)}.</span>`);
    legend.push(`<span>Drag is ${f2(D/W)}× the weight here, so its arrow is capped; numeric force labels are authoritative.</span>`);
    legend.push(`<span>For comparison, terminal speed for this sphere-fluid pair is ${mmps(vt)}.</span>`);
  }
  legend.push(`<span>r = ${f2(r*1000)} mm; ρs = ${f2(rhoS)} kg/m³; ρf = ${f2(rhoF)} kg/m³; η = ${f2(eta)} Pa·s.</span>`);
  if(labels?.drag) legend.push(`<span>${clean(labels.drag)}</span>`);
  if(labels?.weight) legend.push(`<span>${clean(labels.weight)}</span>`);
  if(labels?.buoyancy) legend.push(`<span>${clean(labels.buoyancy)}</span>`);
  return `<svg class="fig" viewBox="0 0 350 224" role="img" aria-label="sphere moving through viscous fluid with weight buoyancy drag and velocity">${o}</svg>${legend.length?`<div class="legend">${legend.join('')}</div>`:''}`;
}
