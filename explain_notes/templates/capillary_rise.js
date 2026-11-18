function capillary_rise(p, labels, x) {
  const val=(v,d)=>{const z=num(v??d,x); return Number.isFinite(z)?z:d;};
  const r=Math.max(1e-9,val(p.tube_radius,.0004));
  const thetaDeg=val(p.contact_angle,0), theta=thetaDeg*Math.PI/180;
  const S=Math.max(0,val(p.surface_tension,.072));
  const rho=Math.max(1,val(p.density,1000));
  const pGas=val(p.gas_pressure,100000), pAtm=100000, g=9.8;
  const hCap=2*S*Math.cos(theta)/(rho*g*r);
  const hGas=(pGas-pAtm)/(rho*g);
  const hTotal=hCap+hGas;
  const clean=s=>esc(String(s??'').replace(/\$+/g,'').replace(/\\theta/g,'θ').replace(/\\rho/g,'ρ').replace(/\\Delta/g,'Δ').replace(/\^2/g,'²').replace(/_([0-9])/g,'$1'));
  const arrow=(x0,y0,x1,y1,col,w=2)=>{
    const dx=x1-x0,dy=y1-y0,L=Math.hypot(dx,dy)||1,ux=dx/L,uy=dy/L;
    const bx=x1-7*ux,by=y1-7*uy,px=-uy,py=ux;
    return `<line x1="${x0}" y1="${y0}" x2="${bx}" y2="${by}" style="stroke:${col};stroke-width:${w};stroke-linecap:round"/>`+
      `<path d="M ${bx+4*px} ${by+4*py} L ${x1} ${y1} L ${bx-4*px} ${by-4*py} Z" style="fill:${col}"/>`;
  };

  const resLeft=28,resRight=322,resBase=218,resSurface=174;
  const tubeL=156,tubeR=194,tubeTop=34,tubeCx=(tubeL+tubeR)/2;
  const sealed=Math.abs(pGas-pAtm)>1e-6;
  // Schematic vertical scale chosen per use so the rise is readable; the numeric height is exact.
  const scale=Math.min(6000,110/Math.max(Math.abs(hTotal),.018));
  const totalPx=Math.max(8,Math.min(110,hTotal*scale));
  const menY=resSurface-totalPx;
  const gasPx=Math.max(0,Math.min(totalPx,hGas*scale));
  const gasLevelY=resSurface-gasPx;
  let o='',legend=[];

  // Reservoir and connected narrow capillary.
  o += `<path d="M ${resLeft} 112 V ${resBase} H ${resRight} V 112" style="fill:none;stroke:var(--ink);stroke-width:3"/>`;
  o += `<rect x="${resLeft+2}" y="${resSurface}" width="${resRight-resLeft-4}" height="${resBase-resSurface-2}" style="fill:var(--water);opacity:.5"/>`;
  o += `<line x1="${resLeft+2}" y1="${resSurface}" x2="${resRight-2}" y2="${resSurface}" style="stroke:var(--blue);stroke-width:2"/>`;
  o += `<rect x="${tubeL}" y="${tubeTop}" width="${tubeR-tubeL}" height="${resBase-tubeTop}" style="fill:var(--card);stroke:var(--ink);stroke-width:2.5"/>`;
  o += `<rect x="${tubeL+4}" y="${menY+7}" width="${tubeR-tubeL-8}" height="${resBase-menY-7}" style="fill:var(--water);opacity:.68"/>`;

  // Concave wetting meniscus; smaller contact angle gives stronger curvature.
  const sag=5+10*Math.max(0,Math.cos(theta));
  o += `<path d="M ${tubeL+4} ${menY+7} Q ${tubeCx} ${menY+7+sag} ${tubeR-4} ${menY+7}" style="fill:none;stroke:var(--blue);stroke-width:3"/>`;
  o += `<line x1="${tubeL+4}" y1="${menY+7}" x2="${tubeL+18}" y2="${menY+7}" style="stroke:var(--muted);stroke-width:1.2"/>`;
  o += `<line x1="132" y1="${menY-6}" x2="${tubeL+4}" y2="${menY+7}" style="stroke:var(--muted);stroke-width:1.1"/>`;
  o += `<text x="126" y="${menY-8}" text-anchor="end" style="fill:var(--muted);font-size:11px">θ = ${f2(thetaDeg)}°</text>`;

  // Surface tension is tangent to the meniscus. Its vertical component is S cosθ.
  const tLen=14, tDx=tLen*Math.sin(theta), tDy=tLen*Math.cos(theta);
  const ltx=tubeL+6+tDx,lty=menY+8-tDy,rtx=tubeR-6-tDx,rty=menY+8-tDy;
  o += arrow(tubeL+6,menY+8,ltx,lty,'var(--green)',2);
  o += arrow(tubeR-6,menY+8,rtx,rty,'var(--green)',2);
  o += `<line x1="150" y1="${menY-26}" x2="${ltx-2}" y2="${lty-1}" style="stroke:var(--green);stroke-width:1.1"/>`;
  o += `<text x="146" y="${menY-30}" text-anchor="end" style="fill:var(--green);font-size:11px">surface tension</text>`;

  // Total rise bracket.
  const bX=218;
  o += `<line x1="${bX}" y1="${resSurface}" x2="${bX}" y2="${menY+8}" style="stroke:var(--muted);stroke-width:1.4"/>`;
  o += `<line x1="${bX-6}" y1="${resSurface}" x2="${bX+6}" y2="${resSurface}" style="stroke:var(--muted);stroke-width:1.2"/>`;
  o += `<line x1="${bX-6}" y1="${menY+8}" x2="${bX+6}" y2="${menY+8}" style="stroke:var(--muted);stroke-width:1.2"/>`;
  o += `<text x="${bX+8}" y="${menY-7}" style="fill:var(--ink);font-size:11px">h = ${f2(hTotal*1000)} mm</text>`;

  if(sealed){
    // A sealed gas space presses on the reservoir; capillary top remains open to atmosphere.
    o += `<line x1="${resLeft+2}" y1="112" x2="${tubeL}" y2="112" style="stroke:var(--ink);stroke-width:3"/>`;
    o += `<line x1="${tubeR}" y1="112" x2="${resRight-2}" y2="112" style="stroke:var(--ink);stroke-width:3"/>`;
    o += `<line x1="142" y1="132" x2="118" y2="142" style="stroke:var(--accent);stroke-width:1.1"/>`;
    o += `<text x="138" y="128" text-anchor="end" style="fill:var(--accent);font-size:11px">sealed gas ${f2(pGas/1000)} kPa</text>`;
    o += `<text x="245" y="30" style="fill:var(--muted);font-size:11px">open: ${f2(pAtm/1000)} kPa</text>`;
    if(hGas>0){
      o += `<line x1="266" y1="${resSurface}" x2="266" y2="${gasLevelY}" style="stroke:var(--accent);stroke-width:2"/>`;
      o += `<line x1="260" y1="${resSurface}" x2="272" y2="${resSurface}" style="stroke:var(--accent);stroke-width:1.2"/>`;
      o += `<line x1="260" y1="${gasLevelY}" x2="272" y2="${gasLevelY}" style="stroke:var(--accent);stroke-width:1.2"/>`;
      o += `<text x="276" y="${(resSurface+gasLevelY)/2+4}" style="fill:var(--accent);font-size:11px">gas</text>`;
      o += `<line x1="266" y1="${gasLevelY}" x2="266" y2="${menY+8}" style="stroke:var(--green);stroke-width:2"/>`;
      o += `<line x1="260" y1="${menY+8}" x2="272" y2="${menY+8}" style="stroke:var(--green);stroke-width:1.2"/>`;
      o += `<text x="276" y="${(gasLevelY+menY+8)/2+4}" style="fill:var(--green);font-size:11px">capillary</text>`;
    }
  } else {
    o += `<line x1="112" y1="154" x2="92" y2="170" style="stroke:var(--muted);stroke-width:1.1"/>`;
    o += `<text x="106" y="150" text-anchor="end" style="fill:var(--muted);font-size:11px">open reservoir</text>`;
  }

  o += `<text x="${resLeft+8}" y="${resBase+20}" style="fill:var(--ink);font-size:11px">${clean(labels?.reservoir || 'Reservoir')}</text>`;
  o += `<text x="${tubeCx}" y="${resBase+20}" text-anchor="middle" style="fill:var(--ink);font-size:11px">${clean(labels?.capillary || 'Capillary')}</text>`;
  o += `<line x1="132" y1="${menY+20}" x2="${tubeL+8}" y2="${menY+12}" style="stroke:var(--blue);stroke-width:1.1"/>`;
  o += `<text x="126" y="${menY+24}" text-anchor="end" style="fill:var(--blue);font-size:11px">meniscus</text>`;

  legend.push(`<span>r = ${f2(r*1000)} mm; S = ${f2(S)} N/m; ρ = ${f2(rho)} kg/m³; θ = ${f2(thetaDeg)}°.</span>`);
  legend.push(`<span>Capillary head hcap = 2S cosθ/(ρgr) = ${f2(hCap*1000)} mm.</span>`);
  legend.push(`<span>Vertical height is schematic; numeric head values are exact.</span>`);
  if(sealed) legend.push(`<span>Gas head = (Pgas - Patm)/(ρg) = ${f2(hGas*1000)} mm; total rise = ${f2(hTotal*1000)} mm.</span>`);
  if(labels?.meniscus) legend.push(`<span>${clean(labels.meniscus)}</span>`);
  if(labels?.rise_height) legend.push(`<span>${clean(labels.rise_height)}</span>`);

  return `<svg class="fig" viewBox="0 0 350 250" role="img" aria-label="capillary rise with concave meniscus and pressure head">${o}</svg>${legend.length?`<div class="legend">${legend.join('')}</div>`:''}`;
}
