function photoelectric_setup(p, labels, x) {
  const budget = p.wavelength !== undefined;
  const clean = (s) => esc(String(s ?? '')
    .replace(/\$+/g,'')
    .replace(/\\lambda/g,'λ')
    .replace(/\\Phi/g,'Φ')
    .replace(/K_\{?max\}?/g,'Kmax')
    .replace(/\\nu/g,'ν')
    .replace(/\^2/g,'²')
    .replace(/_([0-9])/g,'$1'));
  const arrow = (x0,y0,x1,y1,col,w=2.2) => {
    const dx=x1-x0,dy=y1-y0,L=Math.hypot(dx,dy)||1,ux=dx/L,uy=dy/L;
    const bx=x1-8*ux,by=y1-8*uy,px=-uy,py=ux;
    return `<line x1="${x0}" y1="${y0}" x2="${bx}" y2="${by}" style="stroke:${col};stroke-width:${w};stroke-linecap:round"/>`+
      `<path d="M ${bx+4*px} ${by+4*py} L ${x1} ${y1} L ${bx-4*px} ${by-4*py} Z" style="fill:${col}"/>`;
  };
  const wave = (x0,x1,y,amp=5,cycles=5,col='var(--accent)') => {
    const pts=[];
    const n=40;
    for(let i=0;i<=n;i++){
      const t=i/n, xx=x0+(x1-x0)*t, yy=y+amp*Math.sin(t*cycles*2*Math.PI);
      pts.push(`${xx.toFixed(1)},${yy.toFixed(1)}`);
    }
    return `<polyline points="${pts.join(' ')}" style="fill:none;stroke:${col};stroke-width:2.2;stroke-linecap:round"/>`+
      arrow(x1-14,y,x1,y,col,1.7);
  };
  const metalLabel=clean(labels?.metal || 'Photosensitive metal');
  const photonLabel=clean(labels?.photons || 'Incident photons');
  const electronLabel=clean(labels?.electrons || 'Emitted electrons');
  let o='',legend=[];

  if(!budget){
    const topY=78, botY=184, plateX=160, collectorX=292;
    o += `<line x1="18" y1="132" x2="332" y2="132" style="stroke:var(--muted);stroke-width:1;stroke-dasharray:4 4"/>`;
    o += `<text x="22" y="26" style="fill:var(--ink);font-size:12px">Threshold test</text>`;
    o += `<text x="22" y="48" style="fill:var(--muted);font-size:11px">ν &lt; ν₀: more intensity = more low-energy photons</text>`;
    [66,84,102].forEach((yy,i)=>{ o += wave(34,plateX-8,yy,4,5,'var(--accent)'); });
    o += `<rect x="${plateX}" y="54" width="16" height="58" rx="2" style="fill:var(--card);stroke:var(--ink);stroke-width:2.2"/>`;
    o += `<line x1="${plateX+24}" y1="82" x2="${plateX+42}" y2="82" style="stroke:var(--muted);stroke-width:1.4"/>`;
    o += `<line x1="${plateX+29}" y1="72" x2="${plateX+39}" y2="92" style="stroke:var(--accent);stroke-width:2"/>`;
    o += `<line x1="${plateX+39}" y1="72" x2="${plateX+29}" y2="92" style="stroke:var(--accent);stroke-width:2"/>`;
    o += `<text x="${plateX+50}" y="86" style="fill:var(--accent);font-size:11px">no e⁻ emitted</text>`;
    o += `<text x="22" y="120" style="fill:var(--accent);font-size:11px">${photonLabel}</text>`;
    o += `<text x="22" y="152" style="fill:var(--muted);font-size:11px">ν &gt; ν₀: one photon can eject one electron</text>`;
    o += wave(34,plateX-8,176,5,6,'var(--accent)');
    o += `<rect x="${plateX}" y="158" width="16" height="56" rx="2" style="fill:var(--card);stroke:var(--ink);stroke-width:2.2"/>`;
    o += `<rect x="${collectorX}" y="154" width="12" height="68" rx="2" style="fill:var(--blue);opacity:.35;stroke:var(--ink);stroke-width:2"/>`;
    o += arrow(plateX+16,176,collectorX-8,176,'var(--green)',2.8);
    o += `<circle cx="${plateX+20}" cy="176" r="4" style="fill:var(--green)"/>`;
    o += `<text x="222" y="164" text-anchor="middle" style="fill:var(--green);font-size:11px">${electronLabel}</text>`;
    o += `<text x="${plateX-8}" y="232" text-anchor="end" style="fill:var(--ink);font-size:11px">${metalLabel}</text>`;
    o += `<text x="${collectorX-6}" y="232" text-anchor="end" style="fill:var(--ink);font-size:11px">${clean(labels?.collector || 'Collector')}</text>`;
    o += `<line x1="${plateX+8}" y1="222" x2="${plateX+8}" y2="252" style="stroke:var(--muted);stroke-width:1.4"/>`;
    o += `<line x1="${collectorX+6}" y1="222" x2="${collectorX+6}" y2="252" style="stroke:var(--muted);stroke-width:1.4"/>`;
    o += `<line x1="${plateX+8}" y1="252" x2="215" y2="252" style="stroke:var(--muted);stroke-width:1.4"/>`;
    o += `<line x1="248" y1="252" x2="${collectorX+6}" y2="252" style="stroke:var(--muted);stroke-width:1.4"/>`;
    o += `<line x1="220" y1="244" x2="220" y2="260" style="stroke:var(--ink);stroke-width:1.5"/>`;
    o += `<line x1="230" y1="247" x2="230" y2="257" style="stroke:var(--ink);stroke-width:1.5"/>`;
    o += `<text x="230" y="280" text-anchor="middle" style="fill:var(--muted);font-size:11px">Vstop optional</text>`;
    legend.push(`<span>Intensity changes photon count. Frequency changes energy per photon.</span>`);
    legend.push(`<span>Below threshold (hν &lt; Φ), no emitted electron appears even if many photons arrive.</span>`);
    legend.push(`<span>Above threshold (hν &gt; Φ), the excess photon energy can become electron kinetic energy.</span>`);
  } else {
    const plateX=145, plateY=80, plateH=88;
    o += `<text x="20" y="28" style="fill:var(--ink);font-size:12px">One-photon energy budget</text>`;
    o += wave(28,plateX-7,112,5,6,'var(--accent)');
    o += `<text x="28" y="89" style="fill:var(--accent);font-size:11px">hc/λ</text>`;
    o += `<rect x="${plateX}" y="${plateY}" width="18" height="${plateH}" rx="2" style="fill:var(--card);stroke:var(--ink);stroke-width:2.4"/>`;
    o += `<text x="${plateX+9}" y="190" text-anchor="middle" style="fill:var(--ink);font-size:11px">${metalLabel}</text>`;
    o += `<path d="M ${plateX+18} 112 C 202 112, 236 126, 278 156" style="fill:none;stroke:var(--green);stroke-width:2.8;stroke-linecap:round"/>`;
    o += arrow(263,146,278,156,'var(--green)',2.4);
    o += `<circle cx="${plateX+22}" cy="112" r="4" style="fill:var(--green)"/>`;
    o += `<text x="202" y="102" style="fill:var(--green);font-size:11px">fastest e⁻</text>`;
    [[225,145],[257,116],[292,132]].forEach(([cx,cy])=>{
      o += `<circle cx="${cx}" cy="${cy}" r="8" style="fill:none;stroke:var(--blue);stroke-width:1.4"/>`;
      o += `<circle cx="${cx}" cy="${cy}" r="2.2" style="fill:var(--blue)"/>`;
    });
    o += `<text x="215" y="176" style="fill:var(--blue);font-size:11px">B perpendicular to page</text>`;
    const bx=34,by=218,bw=282,bh=20,phiW=150;
    o += `<rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="4" style="fill:var(--card);stroke:var(--muted);stroke-width:1.2"/>`;
    o += `<rect x="${bx+1}" y="${by+1}" width="${phiW-1}" height="${bh-2}" rx="3" style="fill:var(--accent);opacity:.6"/>`;
    o += `<rect x="${bx+phiW}" y="${by+1}" width="${bw-phiW-1}" height="${bh-2}" rx="3" style="fill:var(--green);opacity:.55"/>`;
    o += `<text x="${bx+phiW/2}" y="${by+14}" text-anchor="middle" style="fill:var(--ink);font-size:11px">escape cost Φ</text>`;
    o += `<text x="${bx+phiW+(bw-phiW)/2}" y="${by+14}" text-anchor="middle" style="fill:var(--ink);font-size:11px">leftover Kmax</text>`;
    o += `<text x="175" y="258" text-anchor="middle" style="fill:var(--ink);font-size:12px">hc/λ = Φ + Kmax</text>`;
    legend.push(`<span>${clean(labels?.photons || 'Photon energy hc/λ')} strikes the metal first.</span>`);
    legend.push(`<span>${clean(labels?.metal || 'Escape cost Φ')} is paid before any kinetic energy remains.</span>`);
    legend.push(`<span>${clean(labels?.electrons || 'Leftover becomes Kmax')}.</span>`);
    legend.push(`<span>The energy-bar split is schematic because λ and Φ are symbolic here.</span>`);
    if(labels?.magnetic_field) legend.push(`<span>${clean(labels.magnetic_field)}</span>`);
  }
  return `<svg class="fig" viewBox="0 0 350 300" role="img" aria-label="photoelectric-effect threshold and energy setup">${o}</svg>${legend.length?`<div class="legend">${legend.join('')}</div>`:''}`;
}
