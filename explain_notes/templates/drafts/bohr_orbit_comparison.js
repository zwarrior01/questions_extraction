function bohr_orbit_comparison(p, labels, x) {
  const zs=(Array.isArray(p.Z)?p.Z:[p.Z??1]).map(v=>Math.max(.1,num(v,x))), ns=(Array.isArray(p.orbit_n)?p.orbit_n:[p.orbit_n??1]).map(v=>Math.max(1,num(v,x)));
  const count=Math.max(zs.length,ns.length), cx=145,cy=148;
  const raw=Array.from({length:count},(_,i)=>26*ns[i%ns.length]**2/zs[i%zs.length]), scale=Math.min(1,86/Math.max(...raw));
  let o=`<circle cx="${cx}" cy="${cy}" r="9" style="fill:var(--accent);stroke:var(--ink);stroke-width:2"/>`;
  raw.forEach((r,i)=>{const rr=r*scale, theta=-Math.PI/3+i*2.1, ex=cx+rr*Math.cos(theta),ey=cy+rr*Math.sin(theta), color=i%2?'var(--green)':'var(--blue)';
    o+=`<circle cx="${cx}" cy="${cy}" r="${rr}" style="fill:none;stroke:${color};stroke-width:1.7"/><circle cx="${ex}" cy="${ey}" r="4.5" style="fill:${color}"/>`;
    const ly=53+i*25; o+=`<path d="M${ex} ${ey} L247 ${ly-4}" style="stroke:${color};stroke-width:1"/><text x="252" y="${ly}" style="fill:var(--muted);font-size:12px">n=${esc(f2(ns[i%ns.length]))}, Z=${esc(f2(zs[i%zs.length]))}</text>`;
  });
  o+=`<text x="${cx}" y="${cy+4}" text-anchor="middle" style="fill:var(--ink);font-size:11px">+Ze</text>`;
  // Radius vector and a tangential period arrow are shown on the largest orbit.
  const rr=raw[count-1]*scale, ang=-.72, ax=cx+rr*.18*Math.cos(ang), ay=cy+rr*.18*Math.sin(ang), bx=cx+rr*.78*Math.cos(ang), by=cy+rr*.78*Math.sin(ang);
  o+=`<line x1="${ax}" y1="${ay}" x2="${bx}" y2="${by}" style="stroke:var(--accent);stroke-width:2"/><path d="M${bx-5} ${by-2} l6 2 -4 5" style="fill:none;stroke:var(--accent);stroke-width:2"/><text x="${cx+rr*.38}" y="${cy-rr*.22}" style="fill:var(--accent);font-size:12px">r</text>`;
  o+=`<path d="M${cx+rr*.5} ${cy-rr*.86} A ${rr*.9} ${rr*.9} 0 0 1 ${cx+rr*.86} ${cy-rr*.45}" style="fill:none;stroke:var(--green);stroke-width:2"/><path d="M${cx+rr*.86-3} ${cy-rr*.45-5} l5 5 -6 2" style="fill:none;stroke:var(--green);stroke-width:2"/><text x="245" y="233" style="fill:var(--green);font-size:12px">T (period)</text><text x="245" y="252" style="fill:var(--accent);font-size:12px">r (radius)</text>`;
  return `<svg class="fig" viewBox="0 0 350 280" role="img" aria-label="Bohr orbit comparison">${o}</svg>`;
}
