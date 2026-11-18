function hydrostatic_column(p, labels, x) {
  const hs=(p.layer_heights||[1]).map(v=>Math.max(0,num(v,x)||0)), ds=(p.densities||[1000]).map(v=>Math.max(1,num(v,x)||1000));
  const total=hs.reduce((a,b)=>a+b,0)||1,H=158,top=56,bottom=top+H,left=104,right=250,scale=H/total;
  let o=`<rect x="${left}" y="${top}" width="${right-left}" height="${H}" style="fill:var(--water);opacity:.22"/>`;
  let y=top; hs.forEach((h,i)=>{const hh=h*scale;o+=`<rect x="${left+2}" y="${y}" width="${right-left-4}" height="${hh}" style="fill:var(--water);opacity:${Math.min(.58,.25+i*.12)}"/>`;
    if(i>0)o+=`<line x1="${left}" y1="${y}" x2="${right}" y2="${y}" style="stroke:var(--accent);stroke-width:2"/>`;
    o+=`<text x="${(left+right)/2}" y="${y+hh/2+4}" text-anchor="middle" style="fill:var(--ink);font-size:12px">ρ${i+1}=${f2(ds[i]??ds.at(-1))} kg/m³</text>`;y+=hh;});
  o+=`<path d="M ${left} ${top-10} V ${bottom} H ${right} V ${top-10}" style="fill:none;stroke:var(--ink);stroke-width:3"/>`;
  o+=`<line x1="${left-22}" y1="${top}" x2="${left-22}" y2="${bottom}" style="stroke:var(--muted);stroke-width:1.5"/><path d="M ${left-27} ${top}h10 M ${left-27} ${bottom}h10" style="stroke:var(--muted)"/><text x="${left-31}" y="${(top+bottom)/2}" text-anchor="end" style="fill:var(--muted);font-size:12px">depth</text>`;
  const sp=num(p.surface_pressure??0,x),dep=num(p.depth??total,x), gauge=ds.reduce((s,d,i)=>s+d*(hs[i]||0)*9.8,0), abs=sp+gauge;
  o+=`<text x="${(left+right)/2}" y="${top-14}" text-anchor="middle" style="fill:var(--muted);font-size:12px">p₀=${f2(sp/1000)} kPa</text><text x="${(left+right)/2}" y="${bottom+18}" text-anchor="middle" style="fill:var(--ink);font-size:12px">z=${f2(dep)} m · p=${f2(abs/1000)} kPa abs</text>`;
  const fs=labels?.free_surface, inter=labels?.interfaces, dm=labels?.depth_marker;
  if(fs)o+=`<text x="${right+8}" y="${top+4}" style="fill:var(--muted);font-size:11px">${esc(fs)}</text>`;
  if(inter&&hs.length>1)o+=`<text x="${right+8}" y="${top+H*hs[0]/total+4}" style="fill:var(--muted);font-size:11px">${esc(inter)}</text>`;
  if(dm)o+=`<text x="${left+4}" y="${bottom+36}" style="fill:var(--muted);font-size:11px">${esc(dm)}</text>`;
  // Gas at depth expands as it rises: bubbles increase in size toward the free surface.
  if(String(p.lesson||'').includes('gas-pressure')){
    for(let i=0;i<4;i++){const by=top+22+i*31,r=3+i*1.8,bx=left+42+(i%2)*43;o+=`<circle cx="${bx}" cy="${by}" r="${r}" style="fill:var(--card);stroke:var(--blue);stroke-width:1.5"/>`;}
    o+=`<text x="${right+8}" y="${top+84}" style="fill:var(--muted);font-size:11px">Bubbles expand upward</text>`;
  }
  return `<svg class="fig" viewBox="0 0 350 255" role="img" aria-label="layered liquid column with pressure and depth markers">${o}</svg>`;
}
