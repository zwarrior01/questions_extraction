function atomic_energy_levels(p, labels, x) {
  const rawZ = Array.isArray(p.species_Z) ? p.species_Z : [p.species_Z ?? 1];
  const rawI = Array.isArray(p.initial_n) ? p.initial_n : [p.initial_n ?? 1];
  const rawF = Array.isArray(p.final_n) ? p.final_n : [p.final_n ?? 2];
  const Zs = rawZ.map(v => Math.max(1, num(v,x) || 1));
  const initials = rawI.map(v => Math.max(1, Math.round(num(v,x) || 1)));
  const finals = rawF.map(v => Math.max(1, Math.round(num(v,x) || 1)));
  const mode = String(p.energy_wavelength || '').toLowerCase();
  const matched = Zs.length > 1 || initials.length > 1 || finals.length > 1;
  const seriesMode = /lyman|balmer|paschen/.test(mode);
  const successive = /successive/.test(mode);
  const absorbEmit = /absorption and emission/.test(mode);
  const bindingMode = /hydrogen-like levels/.test(mode) && !matched;
  const E = (Z,n) => -13.6*Z*Z/(n*n);
  const clean = s => esc(String(s ?? '')
    .replace(/\$+/g,'').replace(/\\Delta/g,'Δ').replace(/\\lambda/g,'λ')
    .replace(/\^2/g,'²').replace(/_([0-9])/g,'$1'));
  const arrow = (xx,y0,y1,col,up) => {
    const s=up?-1:1;
    return `<line x1="${xx}" y1="${y0}" x2="${xx}" y2="${y1+s*7}" style="stroke:${col};stroke-width:2.5;stroke-linecap:round"/>`+
      `<path d="M ${xx-5} ${y1+s*8} L ${xx} ${y1} L ${xx+5} ${y1+s*8} Z" style="fill:${col}"/>`;
  };

  let minE;
  if (matched) minE = Math.min(...Zs.flatMap((Z,i)=>[E(Z,initials[i%initials.length]),E(Z,finals[i%finals.length])]), -13.6);
  else minE = E(Zs[0],1);
  const yTop=32, yBot=218, span=yBot-yTop;
  const Y = en => yTop + (-en/(-minE))*span;
  let o='';
  const legend=[];

  // Energy axis and continuum.
  o += `<line x1="58" y1="${yBot+8}" x2="58" y2="${yTop-8}" style="stroke:var(--ink);stroke-width:2"/>`;
  o += `<path d="M 53 ${yTop-1} L 58 ${yTop-9} L 63 ${yTop-1} Z" style="fill:var(--ink)"/>`;
  o += `<line x1="78" y1="${yTop}" x2="324" y2="${yTop}" style="stroke:var(--muted);stroke-width:1.5;stroke-dasharray:5 4"/>`;
  o += `<text x="322" y="${yTop-7}" text-anchor="end" style="fill:var(--muted);font-size:11px">E = 0</text>`;
  if (labels?.energy_axis) o += `<text x="20" y="128" transform="rotate(-90 20 128)" text-anchor="middle" style="fill:var(--ink);font-size:11px">${clean(labels.energy_axis)}</text>`;
  if (labels?.levels) legend.push(`<span><i style="background:var(--blue)"></i>${clean(labels.levels)}</span>`);
  if (labels?.continuum) legend.push(`<span>${clean(labels.continuum)}</span>`);

  if (matched) {
    const count=Math.max(Zs.length,initials.length,finals.length);
    const xs=count===4?[105,165,225,285]:Array.from({length:count},(_,i)=>100+i*(190/Math.max(1,count-1)));
    const seen=new Set();
    for(let i=0;i<count;i++) {
      const Z=Zs[i%Zs.length], ni=initials[i%initials.length], nf=finals[i%finals.length];
      const ei=E(Z,ni), ef=E(Z,nf), yi=Y(ei), yf=Y(ef);
      for(const en of [ei,ef]) {
        const key=f2(en);
        if(!seen.has(key)) { seen.add(key); o += `<line x1="82" y1="${Y(en)}" x2="318" y2="${Y(en)}" style="stroke:var(--blue);stroke-width:1.5"/>`; }
      }
      const emission=ei>ef;
      o += arrow(xs[i],yi,yf,emission?'var(--accent)':'var(--green)',!emission);
      o += `<text x="${xs[i]}" y="${yBot+22}" text-anchor="middle" style="fill:var(--ink);font-size:11px">Z=${f2(Z)} ${ni}→${nf}</text>`;
    }
    const de=Math.abs(E(Zs[0],finals[0])-E(Zs[0],initials[0]));
    o += `<text x="200" y="${yBot+42}" text-anchor="middle" style="fill:var(--accent);font-size:12px">all ΔE = ${f2(de)} eV</text>`;
    if(labels?.emission_arrow) legend.push(`<span><i style="background:var(--accent)"></i>${clean(labels.emission_arrow)}</span>`);
  } else {
    const Z=Zs[0], ni=initials[0], nf=finals[0];
    const nmax=Math.min(Math.max(6,ni,nf,seriesMode?9:0),10);
    for(let n=1;n<=nmax;n++) {
      const yy=Y(E(Z,n));
      const strong=(n<=3||n===ni||n===nf);
      o += `<line x1="82" y1="${yy}" x2="318" y2="${yy}" style="stroke:var(--blue);stroke-width:${strong?1.7:1.05};opacity:${strong?1:.68}"/>`;
    }
    // Keep only low-state labels on the crowded left margin.
    [1,2,3].filter(n=>n<=nmax).forEach(n=>o += `<text x="76" y="${Y(E(Z,n))+4}" text-anchor="end" style="fill:var(--muted);font-size:11px">n=${n}</text>`);

    if(successive) {
      const a=Math.min(ni,nf), b=Math.max(ni,nf);
      const pairs=[]; for(let n=a;n<b;n++) pairs.push([n,n+1]);
      const xs=[155,200,245,290,315];
      pairs.forEach((pair,i)=>o += arrow(xs[i]||315,Y(E(Z,pair[0])),Y(E(Z,pair[1])),'var(--green)',true));
      // Selected high level label, away from E=0 text.
      if(b>3) o += `<text x="104" y="${Y(E(Z,b))+4}" style="fill:var(--muted);font-size:11px">n=${b}</text>`;
      legend.push(`<span><i style="background:var(--green)"></i>${clean(labels?.absorption_arrow || 'Successive upward gaps shrink')}</span>`);
      legend.push(`<span>gap size: 2→3 &gt; 3→4 &gt; 4→5 &gt; 5→6</span>`);
    } else if(seriesMode) {
      const yi=Y(E(Z,ni)), yf=Y(E(Z,nf));
      o += arrow(212,yi,yf,'var(--accent)',false);
      o += `<text x="224" y="${(yi+yf)/2+4}" style="fill:var(--accent);font-size:11px">${ni}→${nf}</text>`;
      o += `<text x="314" y="${Y(E(Z,1))-7}" text-anchor="end" style="fill:var(--ink);font-size:11px">Lyman</text>`;
      o += `<text x="314" y="${Y(E(Z,2))+17}" text-anchor="end" style="fill:var(--ink);font-size:11px">Balmer</text>`;
      o += `<text x="314" y="${Y(E(Z,3))-8}" text-anchor="end" style="fill:var(--ink);font-size:11px">Paschen</text>`;
      if(labels?.series_limit) legend.push(`<span>${clean(labels.series_limit)}</span>`);
      if(labels?.emission_arrow) legend.push(`<span><i style="background:var(--accent)"></i>${clean(labels.emission_arrow)}</span>`);
    } else {
      const yi=Y(E(Z,ni)), yf=Y(E(Z,nf));
      if(absorbEmit) {
        o += arrow(190,yi,yf,'var(--green)',true);
        o += arrow(238,yf,yi,'var(--accent)',false);
        if(labels?.absorption_arrow) legend.push(`<span><i style="background:var(--green)"></i>${clean(labels.absorption_arrow)}</span>`);
        if(labels?.emission_arrow) legend.push(`<span><i style="background:var(--accent)"></i>${clean(labels.emission_arrow)}</span>`);
      } else {
        const up=nf>ni;
        o += arrow(205,yi,yf,up?'var(--green)':'var(--accent)',up);
        if(up && labels?.absorption_arrow) legend.push(`<span><i style="background:var(--green)"></i>${clean(labels.absorption_arrow)}</span>`);
        if(!up && labels?.emission_arrow) legend.push(`<span><i style="background:var(--accent)"></i>${clean(labels.emission_arrow)}</span>`);
      }
      if(ni>3) o += `<text x="104" y="${yi+4}" style="fill:var(--muted);font-size:11px">n=${ni}</text>`;
      if(nf>3) o += `<text x="104" y="${yf+4}" style="fill:var(--muted);font-size:11px">n=${nf}</text>`;
      legend.push(`<span>E${ni} = ${f2(E(Z,ni))} eV; E${nf} = ${f2(E(Z,nf))} eV</span>`);
      if(bindingMode) {
        const yLev=yf;
        o += `<line x1="282" y1="${yLev}" x2="282" y2="${yTop+8}" style="stroke:var(--accent);stroke-width:1.5;stroke-dasharray:4 3"/>`;
        o += `<path d="M 278 ${yTop+15} L 282 ${yTop+8} L 286 ${yTop+15} Z" style="fill:var(--accent)"/>`;
        o += `<text x="274" y="${Math.max(yTop+30,(yLev+yTop)/2+4)}" text-anchor="end" style="fill:var(--accent);font-size:11px">ionise +${f2(Math.abs(E(Z,nf)))} eV</text>`;
      }
    }
    legend.push(`<span>Higher n levels crowd toward E = 0.</span>`);
  }

  const h=matched?278:248;
  return `<svg class="fig" viewBox="0 0 350 ${h}" role="img" aria-label="hydrogen-like atomic energy levels and transitions">${o}</svg>${legend.length?`<div class="legend">${legend.join('')}</div>`:''}`;
}
