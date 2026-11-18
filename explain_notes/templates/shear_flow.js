function shear_flow(p, labels, x) {
  const val=(v,d)=>{const z=num(v??d,x); return Number.isFinite(z)?z:d;};
  const A=Math.max(1e-9,val(p.plate_area,1));
  const U=Math.max(0,val(p.speed,.1));
  const h=Math.max(1e-9,val(p.gap,.1));
  const eta=Math.max(0,val(p.viscosity,1));
  const shearRate=U/h, tau=eta*shearRate, F=tau*A;
  const gapText=h<0.01?`${f2(h*1000)} mm`:`${f2(h)} m`;
  const clean=s=>esc(String(s??'').replace(/\$+/g,'').replace(/\\eta/g,'η').replace(/\\tau/g,'τ').replace(/\\Delta/g,'Δ').replace(/\^2/g,'²').replace(/_([0-9])/g,'$1'));
  const arrow=(x0,y0,x1,y1,col,w=2.4)=>{
    const dx=x1-x0,dy=y1-y0,L=Math.hypot(dx,dy)||1,ux=dx/L,uy=dy/L;
    const bx=x1-8*ux,by=y1-8*uy,px=-uy,py=ux;
    return `<line x1="${x0}" y1="${y0}" x2="${bx}" y2="${by}" style="stroke:${col};stroke-width:${w};stroke-linecap:round"/>`+
      `<path d="M ${bx+4*px} ${by+4*py} L ${x1} ${y1} L ${bx-4*px} ${by-4*py} Z" style="fill:${col}"/>`;
  };
  const left=58,right=300,top=66,bottom=204,fluidTop=75,fluidBottom=195;
  let o='',legend=[];
  o += `<rect x="${left}" y="${fluidTop}" width="${right-left}" height="${fluidBottom-fluidTop}" style="fill:var(--water);opacity:.48"/>`;
  o += `<line x1="${left}" y1="${top}" x2="${right}" y2="${top}" style="stroke:var(--ink);stroke-width:8;stroke-linecap:round"/>`;
  o += `<line x1="${left}" y1="${bottom}" x2="${right}" y2="${bottom}" style="stroke:var(--ink);stroke-width:8;stroke-linecap:round"/>`;

  const speedLen=70+Math.min(55,220*U);
  o += arrow(left+20,top-22,left+20+speedLen,top-22,'var(--blue)',3);
  o += `<text x="${left+20}" y="${top-33}" style="fill:var(--blue);font-size:11px">U = ${f2(U)} m/s</text>`;
  o += arrow(185,top-3,244,top-3,'var(--green)',3);
  o += `<text x="246" y="${top-12}" style="fill:var(--green);font-size:11px">drive F = ${f2(F)} N</text>`;
  o += arrow(155,top+7,100,top+7,'var(--accent)',3);
  o += `<text x="190" y="${top+25}" style="fill:var(--accent);font-size:11px">viscous drag</text>`;

  const levels=6;
  for(let i=0;i<levels;i++){
    const frac=i/(levels-1);
    const yy=fluidBottom-frac*(fluidBottom-fluidTop);
    const len=frac===0?0:14+72*frac;
    if(frac===0){
      o += `<circle cx="${left+24}" cy="${yy}" r="3.5" style="fill:var(--green)"/>`;
    } else {
      o += arrow(left+24,yy,left+24+len,yy,'var(--green)',1.8);
    }
  }
  o += `<line x1="${left+24}" y1="${fluidBottom}" x2="${left+24+86}" y2="${fluidTop}" style="stroke:var(--blue);stroke-width:1.8;stroke-dasharray:4 3"/>`;
  o += `<text x="${left+122}" y="137" style="fill:var(--blue);font-size:11px">linear u(y)</text>`;

  const bx=right+18;
  o += `<line x1="${bx}" y1="${fluidTop}" x2="${bx}" y2="${fluidBottom}" style="stroke:var(--muted);stroke-width:1.4"/>`;
  o += `<line x1="${bx-6}" y1="${fluidTop}" x2="${bx+6}" y2="${fluidTop}" style="stroke:var(--muted);stroke-width:1.2"/>`;
  o += `<line x1="${bx-6}" y1="${fluidBottom}" x2="${bx+6}" y2="${fluidBottom}" style="stroke:var(--muted);stroke-width:1.2"/>`;
  o += `<text x="${bx-12}" y="139" text-anchor="end" style="fill:var(--muted);font-size:11px">h = ${gapText}</text>`;

  o += `<text x="${left}" y="${top-9}" style="fill:var(--ink);font-size:11px">${clean(labels?.moving_plate || 'Moving plate')}</text>`;
  o += `<text x="${left}" y="${bottom+22}" style="fill:var(--ink);font-size:11px">${clean(labels?.fixed_plate || 'Fixed plate')}: u = 0</text>`;

  legend.push(`<span><i style="background:var(--green)"></i>No slip: u changes linearly from 0 at the fixed plate to U at the moving plate.</span>`);
  legend.push(`<span>A = ${f2(A)} m²; η = ${f2(eta)} Pa·s; du/dy = U/h = ${f2(shearRate)} s⁻¹; τ = ηU/h = ${f2(tau)} Pa.</span>`);
  legend.push(`<span>Required steady driving force F = τA = ηAU/h = ${f2(F)} N.</span>`);
  if(labels?.fluid_layer) legend.push(`<span>${clean(labels.fluid_layer)}</span>`);
  if(labels?.velocity_profile) legend.push(`<span>${clean(labels.velocity_profile)}</span>`);
  if(labels?.shear_force) legend.push(`<span>${clean(labels.shear_force)}</span>`);

  return `<svg class="fig" viewBox="0 24 350 226" role="img" aria-label="linear shear flow between a moving and fixed plate">${o}</svg>${legend.length?`<div class="legend">${legend.join('')}</div>`:''}`;
}
