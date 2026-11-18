function u_tube(p, labels, x) {
  const rawH=Array.isArray(p.column_heights)&&p.column_heights.length?p.column_heights:[0.2,0.2];
  const hs=rawH.map((v,i)=>{const z=num(v,x);return Number.isFinite(z)?Math.max(0.001,z):(i?0.2:0.2);});
  const rawD=Array.isArray(p.fluid_densities)&&p.fluid_densities.length?p.fluid_densities:[1000,13600,750];
  const ds=rawD.map((v,i)=>{const z=num(v,x);return Number.isFinite(z)?Math.max(1,z):([1000,13600,750][i]||1000);});
  const rhoL=ds[0],rhoHg=ds[1]??13600,rhoR=ds[2]??ds[0];
  const hL=hs[0],hR=hs[1]??hs[0];
  const derived=(rhoL*hL-rhoR*hR)/rhoHg;
  const explicit=num(p.level_difference ?? derived,x);
  const dh=Number.isFinite(explicit)?explicit:derived; // positive => left interface lower
  const clean=s=>esc(String(s??'').replace(/\$+/g,'').replace(/\\rho/g,'ρ').replace(/\\Delta/g,'Δ').replace(/\^2/g,'²').replace(/_([0-9])/g,'$1'));

  const L=92,R=258,floor=224;
  const colScale=270; // px per metre, preserves relative upper-column heights
  const sepScale=1800; // magnify mm-scale mercury separation for readability
  const sepPx=Math.max(-42,Math.min(42,dh*sepScale));
  const ref=154;
  const iL=ref+sepPx/2, iR=ref-sepPx/2;
  const sL=Math.max(32,Math.min(112,hL*colScale));
  const sR=Math.max(32,Math.min(112,hR*colScale));
  const topL=iL-sL, topR=iR-sR;
  const armW=40, fluidW=25;
  let o='',legend=[];

  // U-tube glass outline.
  o += `<path d="M ${L} 38 V 174 Q ${L} ${floor} ${L+50} ${floor} H ${R-50} Q ${R} ${floor} ${R} 174 V 38" style="fill:none;stroke:var(--ink);stroke-width:${armW};stroke-linecap:butt;stroke-linejoin:round"/>`;
  o += `<path d="M ${L} 38 V 174 Q ${L} ${floor} ${L+50} ${floor} H ${R-50} Q ${R} ${floor} ${R} 174 V 38" style="fill:none;stroke:var(--card);stroke-width:${armW-7};stroke-linecap:butt;stroke-linejoin:round"/>`;

  // Mercury occupies the bottom connection up to each interface.
  o += `<path d="M ${L} ${iL} V 174 Q ${L} ${floor} ${L+50} ${floor} H ${R-50} Q ${R} ${floor} ${R} 174 V ${iR}" style="fill:none;stroke:var(--muted);stroke-width:${fluidW};stroke-linejoin:round"/>`;
  // Upper liquids.
  o += `<line x1="${L}" y1="${topL}" x2="${L}" y2="${iL}" style="stroke:var(--water);stroke-width:${fluidW};stroke-linecap:butt"/>`;
  o += `<line x1="${R}" y1="${topR}" x2="${R}" y2="${iR}" style="stroke:var(--accent);stroke-width:${fluidW};stroke-linecap:butt;opacity:.38"/>`;
  o += `<line x1="${L-fluidW/2}" y1="${topL}" x2="${L+fluidW/2}" y2="${topL}" style="stroke:var(--blue);stroke-width:2"/>`;
  o += `<line x1="${R-fluidW/2}" y1="${topR}" x2="${R+fluidW/2}" y2="${topR}" style="stroke:var(--accent);stroke-width:2"/>`;

  // Interface markers and horizontal guides.
  o += `<line x1="${L-fluidW/2}" y1="${iL}" x2="${L+fluidW/2}" y2="${iL}" style="stroke:var(--blue);stroke-width:2.2"/>`;
  o += `<line x1="${R-fluidW/2}" y1="${iR}" x2="${R+fluidW/2}" y2="${iR}" style="stroke:var(--accent);stroke-width:2.2"/>`;
  o += `<line x1="${L+22}" y1="${iL}" x2="176" y2="${iL}" style="stroke:var(--blue);stroke-width:1.2;stroke-dasharray:4 3"/>`;
  o += `<line x1="174" y1="${iR}" x2="${R-22}" y2="${iR}" style="stroke:var(--accent);stroke-width:1.2;stroke-dasharray:4 3"/>`;

  // Signed interface separation bracket, enlarged visually but numerically exact.
  const yHi=Math.min(iL,iR), yLo=Math.max(iL,iR);
  if(Math.abs(sepPx)>2){
    const bx=178;
    o += `<line x1="${bx}" y1="${yHi}" x2="${bx}" y2="${yLo}" style="stroke:var(--green);stroke-width:1.4"/>`;
    o += `<line x1="${bx-5}" y1="${yHi}" x2="${bx+5}" y2="${yHi}" style="stroke:var(--green);stroke-width:1.4"/>`;
    o += `<line x1="${bx-5}" y1="${yLo}" x2="${bx+5}" y2="${yLo}" style="stroke:var(--green);stroke-width:1.4"/>`;
  } else {
    o += `<line x1="150" y1="${ref}" x2="206" y2="${ref}" style="stroke:var(--green);stroke-width:1.5;stroke-dasharray:4 3"/>`;
  }
  const signedDh=Math.abs(dh)<5e-10?'0':`${dh>0?'+':''}${f2(dh*1000)}`;
  o += `<text x="178" y="${yHi-10}" text-anchor="middle" style="fill:var(--green);font-size:11px">Δh = ${signedDh} mm</text>`;
  o += `<text x="175" y="193" text-anchor="middle" style="fill:var(--muted);font-size:11px">(Δh exaggerated)</text>`;

  // Upper-column height brackets.
  const bL=48,bR=302;
  o += `<line x1="${bL}" y1="${topL}" x2="${bL}" y2="${iL}" style="stroke:var(--muted);stroke-width:1.2"/>`;
  o += `<line x1="${bL-5}" y1="${topL}" x2="${bL+5}" y2="${topL}" style="stroke:var(--muted);stroke-width:1.1"/>`;
  o += `<line x1="${bL-5}" y1="${iL}" x2="${bL+5}" y2="${iL}" style="stroke:var(--muted);stroke-width:1.1"/>`;
  o += `<text x="${bL-8}" y="${(topL+iL)/2+4}" text-anchor="end" style="fill:var(--muted);font-size:11px">${f2(hL)} m</text>`;
  o += `<line x1="${bR}" y1="${topR}" x2="${bR}" y2="${iR}" style="stroke:var(--muted);stroke-width:1.2"/>`;
  o += `<line x1="${bR-5}" y1="${topR}" x2="${bR+5}" y2="${topR}" style="stroke:var(--muted);stroke-width:1.1"/>`;
  o += `<line x1="${bR-5}" y1="${iR}" x2="${bR+5}" y2="${iR}" style="stroke:var(--muted);stroke-width:1.1"/>`;
  o += `<text x="${bR+8}" y="${(topR+iR)/2+4}" style="fill:var(--muted);font-size:11px">${f2(hR)} m</text>`;

  // Material labels outside the tube.
  o += `<text x="${L}" y="${Math.max(18,topL-20)}" text-anchor="middle" style="fill:var(--blue);font-size:11px">${clean(labels?.left_arm || 'Water')}</text>`;
  o += `<text x="${R}" y="${Math.max(18,topR-20)}" text-anchor="middle" style="fill:var(--accent);font-size:11px">${clean(labels?.right_arm || 'Oil')}</text>`;
  o += `<text x="175" y="268" text-anchor="middle" style="fill:var(--muted);font-size:11px">Hg ρ = ${f2(rhoHg)} kg/m³</text>`;

  const side = dh>1e-9 ? 'water-side interface lower' : dh<-1e-9 ? 'oil-side interface lower' : 'mercury interfaces level';
  legend.push(`<span><i style="background:var(--blue)"></i>Water: ρ = ${f2(rhoL)} kg/m³, h = ${f2(hL)} m.</span>`);
  legend.push(`<span><i style="background:var(--accent)"></i>Oil: ρ = ${f2(rhoR)} kg/m³, h = ${f2(hR)} m.</span>`);
  legend.push(`<span>Pressure balance gives Δh = (ρw hw - ρo ho)/ρHg = ${f2(dh*1000)} mm; ${side}.</span>`);
  if(labels?.interfaces) legend.push(`<span>${clean(labels.interfaces)}</span>`);
  if(labels?.level_difference) legend.push(`<span>${clean(labels.level_difference)}</span>`);

  return `<svg class="fig" viewBox="0 0 350 286" role="img" aria-label="U-tube manometer with water, oil, mercury, and signed interface separation">${o}</svg>${legend.length?`<div class="legend">${legend.join('')}</div>`:''}`;
}
