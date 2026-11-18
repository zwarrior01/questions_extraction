function atomic_energy_levels(p, labels, x) {
  const Zs=Array.isArray(p.species_Z)?p.species_Z:[p.species_Z??1], initials=Array.isArray(p.initial_n)?p.initial_n:[p.initial_n??1], finals=Array.isArray(p.final_n)?p.final_n:[p.final_n??2];
  const vals=[...initials,...finals].map(v=>Math.max(1,num(v,x))), nmax=Math.max(6,...vals.map(Math.ceil));
  const xL=78,xR=310,yTop=38,y0=213,span=158,Y=n=>y0-span*(1-1/(n*n));
  let o=`<line x1="${xL}" y1="${y0+7}" x2="${xL}" y2="${yTop}" style="stroke:var(--ink);stroke-width:2"/><path d="M74 46 l4 -8 4 8" style="fill:none;stroke:var(--ink);stroke-width:2"/><line x1="${xL}" y1="${yTop}" x2="322" y2="${yTop}" style="stroke:var(--muted);stroke-width:1.5;stroke-dasharray:5 4"/><text x="326" y="42" style="fill:var(--muted);font-size:12px">E=0</text>`;
  for(let n=1;n<=nmax;n++) o+=`<line x1="${xL+16}" y1="${Y(n)}" x2="${xR}" y2="${Y(n)}" style="stroke:var(--blue);stroke-width:1.6"/>`;
  // Keep individually readable low states and group the crowded high-n band.
  [1,2,3].forEach(n=>o+=`<text x="${xL+8}" y="${Y(n)+4}" text-anchor="end" style="fill:var(--muted);font-size:11px">n=${n}</text>`);
  o+=`<path d="M66 ${Y(4)} L75 ${Y(4)}" style="stroke:var(--muted);stroke-width:1"/><text x="64" y="${Y(4)-4}" text-anchor="end" style="fill:var(--muted);font-size:11px">n=4,5,6…</text>`;
  const count=Math.max(Zs.length,initials.length,finals.length), cols=count>1?[139,211,277]:[204];
  for(let i=0;i<count;i++) {const a=Math.max(1,num(initials[i%initials.length],x)),b=Math.max(1,num(finals[i%finals.length],x)),xi=cols[i%cols.length], high=Math.max(a,b),low=Math.min(a,b), emission=a>b, col=emission?'var(--accent)':'var(--green)', top=Y(high),bottom=Y(low);
    // Arrow points in the direction of energy transfer: absorption up, emission down.
    o+=`<line x1="${xi}" y1="${top}" x2="${xi}" y2="${bottom}" style="stroke:${col};stroke-width:2.4"/>`;
    if(emission) o+=`<path d="M${xi-5} ${bottom-7} l5 7 5 -7" style="fill:none;stroke:${col};stroke-width:2"/>`;
    else o+=`<path d="M${xi-5} ${top+7} l5 -7 5 7" style="fill:none;stroke:${col};stroke-width:2"/>`;
    let ly=236+(i%2)*17, lx=xi; if(count>1){lx=i===0?121:i===1?213:292;ly=253+(i===1?0:0);}
    o+=`<text x="${lx}" y="${ly}" text-anchor="middle" style="fill:var(--muted);font-size:11px">Z=${esc(f2(num(Zs[i%Zs.length],x)))}: ${a}→${b}</text>`;
  }
  if(labels&&labels.series_limit) o+=`<text x="170" y="273" text-anchor="middle" style="fill:var(--muted);font-size:11px">${esc(labels.series_limit)}</text>`;
  return `<svg class="fig" viewBox="0 0 350 292" role="img" aria-label="Hydrogen-like atomic energy levels">${o}</svg>`;
}
