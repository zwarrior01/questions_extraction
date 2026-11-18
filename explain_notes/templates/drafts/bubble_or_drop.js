function bubble_or_drop(p, labels, x) {
 const rv=p.radius??.001,rs=Array.isArray(rv)?rv.map(v=>Math.max(1e-9,num(v,x))):[Math.max(1e-9,num(rv,x))],S=Math.max(0,num(p.surface_tension??.072,x)),bubble=String(labels?.interface||'').toLowerCase().includes('two')||String(labels?.sphere||'').toLowerCase().includes('bubble'),mult=bubble?4:2;
 let s='';
 if(rs.length>1){
  const r1=rs[0],r2=rs[1],big=Math.max(r1,r2),rA=44*Math.sqrt(r1/big),rB=44*Math.sqrt(r2/big);
  s+=`<circle cx="82" cy="103" r="${rA}" style="fill:var(--card);stroke:var(--blue);stroke-width:3"/><circle cx="172" cy="103" r="${rB}" style="fill:var(--card);stroke:var(--accent);stroke-width:3"/><path d="M116 103 Q127 91 139 103 M116 103 Q128 116 140 103" style="fill:none;stroke:var(--muted);stroke-width:2"/><line x1="126" y1="72" x2="126" y2="50" style="stroke:var(--muted);stroke-width:1.5;marker-end:url(#bd)"/><text x="145" y="50" style="fill:var(--ink);font-size:11px">merge: R² = r₁² + r₂²</text><text x="75" y="161" style="fill:var(--muted);font-size:11px">r₁ = ${f2(r1*1000)} mm</text><text x="154" y="161" style="fill:var(--muted);font-size:11px">r₂ = ${f2(r2*1000)} mm</text><text x="117" y="187" style="fill:var(--ink);font-size:11px">${esc(labels?.pressure_inside||'Merging bubbles')}</text>`;
 } else if((p.number_of_drops??1)>1){
  const n=Math.min(9,Math.max(4,Math.round(num(p.number_of_drops,x)))), coords=[[72,78],[112,70],[153,82],[195,70],[235,80],[88,119],[131,122],[177,119],[220,122]];
  coords.slice(0,n).forEach(([cx,cy],i)=>{let r=9+(i%3)*3;s+=`<circle cx="${cx}" cy="${cy}" r="${r}" style="fill:var(--water);fill-opacity:.35;stroke:var(--blue);stroke-width:2"/>`;});
  s+='<line x1="91" y1="157" x2="191" y2="157" style="stroke:var(--muted);stroke-width:1.5;marker-end:url(#bd)"/><text x="94" y="177" style="fill:var(--ink);font-size:11px">coalesce → less total area</text><text x="15" y="205" style="fill:var(--muted);font-size:11px">Many small droplets: large total surface energy</text>';
 } else {
  s+='<circle cx="175" cy="112" r="56" style="fill:var(--water);fill-opacity:.18;stroke:var(--blue);stroke-width:3"/><line x1="175" y1="112" x2="231" y2="112" style="stroke:var(--muted);stroke-width:1.5"/><text x="203" y="103" style="fill:var(--muted);font-size:12px">r</text><text x="175" y="137" text-anchor="middle" style="fill:var(--ink);font-size:14px">ΔP = '+f2(mult*S/rs[0])+' Pa</text><text x="175" y="190" text-anchor="middle" style="fill:var(--muted);font-size:12px">one interface</text>';
 }
 s+='<defs><marker id="bd" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><path d="M0 0L0 6L7 3z" style="fill:var(--muted)"/></marker></defs>';
 return `<svg class="fig" viewBox="0 0 350 220" role="img" aria-label="Laplace pressure and surface area">${s}</svg>`;
}
