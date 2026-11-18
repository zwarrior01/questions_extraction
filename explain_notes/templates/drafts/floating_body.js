function floating_body(p, labels, x) {
  const ds=(p.liquid_densities||[1000]).map(v=>Math.max(1,num(v,x)||1000)),fr=(p.submerged_fractions||[.5]).map(v=>Math.max(0,Math.min(1,num(v,x)||0)));
  const rho=num(p.body_density??700,x)||700,g=num(p.g??10,x)||10,shape=String(p.body_shape||'block').toLowerCase(),multi=ds.length>1;
  const surface=132, split=multi?surface+52:surface+100,bottom=285,objH=104,objW=78,cx=175;
  let o=`<rect x="36" y="${surface}" width="278" height="${bottom-surface}" style="fill:var(--water);opacity:.26"/>`;
  if(multi){o+=`<rect x="36" y="${split}" width="278" height="${bottom-split}" style="fill:var(--water);opacity:.48"/><line x1="36" y1="${split}" x2="314" y2="${split}" style="stroke:var(--accent);stroke-width:2"/><text x="44" y="${split-8}" style="fill:var(--muted);font-size:12px">ρ=${f2(ds[0])}</text><text x="44" y="${bottom-8}" style="fill:var(--muted);font-size:12px">ρ=${f2(ds[1])}</text>`;}
  o+=`<line x1="28" y1="${surface}" x2="322" y2="${surface}" style="stroke:var(--blue);stroke-width:2"/>`;
  const sub=fr[0]??.5; let objY;
  if(multi)objY=split-objH/2;
  else objY=sub>=.999?surface+18:surface-(1-sub)*objH;
  const bodyCY=objY+objH/2;
  if(shape.includes('sphere'))o+=`<circle cx="${cx}" cy="${bodyCY}" r="${objW/2}" style="fill:var(--card);stroke:var(--ink);stroke-width:3"/>`;
  else if(shape.includes('cylinder'))o+=`<rect x="${cx-objW/2}" y="${objY}" width="${objW}" height="${objH}" rx="1" style="fill:var(--card);stroke:var(--ink);stroke-width:3"/>`;
  else o+=`<rect x="${cx-objW/2}" y="${objY}" width="${objW}" height="${objH}" rx="4" style="fill:var(--card);stroke:var(--ink);stroke-width:3"/>`;
  // Centre of buoyancy is the centroid of displaced slices, including both liquids when crossed.
  let by;
  if(multi){const upperH=Math.max(0,split-Math.max(surface,objY)),lowerH=Math.max(0,Math.min(objY+objH,bottom)-split),weighted=ds[0]*upperH+ds[1]*lowerH;by=weighted?((ds[0]*upperH*(Math.max(surface,objY)+upperH/2)+ds[1]*lowerH*(split+lowerH/2))/weighted):split;} else by=sub>=.999?bodyCY:surface+Math.max(1,sub*objH/2);
  const coincide=!multi&&sub>=.999;
  o+=`<circle cx="${cx}" cy="${bodyCY}" r="4" style="fill:var(--ink)"/>`;
  if(coincide)o+=`<text x="${cx+12}" y="${bodyCY+4}" style="fill:var(--ink);font-size:11px">G = B</text>`;
  else o+=`<text x="${cx+11}" y="${bodyCY+4}" style="fill:var(--ink);font-size:11px">G</text><circle cx="${cx}" cy="${by}" r="4" style="fill:var(--accent)"/><text x="${cx+11}" y="${by+4}" style="fill:var(--muted);font-size:11px">B</text>`;
  // Force arrows begin at their application points and remain on the body.
  const forceLen=22;
  o+=`<line x1="${cx}" y1="${bodyCY+5}" x2="${cx}" y2="${Math.min(objY+objH-4,bodyCY+forceLen)}" style="stroke:var(--ink);stroke-width:2.5"/><path d="M ${cx-4} ${Math.min(objY+objH-8,bodyCY+forceLen-5)} L ${cx} ${Math.min(objY+objH-4,bodyCY+forceLen)} L ${cx+4} ${Math.min(objY+objH-8,bodyCY+forceLen-5)}" style="fill:none;stroke:var(--ink);stroke-width:2"/><text x="${cx+14}" y="${bodyCY+19}" style="fill:var(--ink);font-size:11px">W</text>`;
  o+=`<line x1="${cx}" y1="${by-5}" x2="${cx}" y2="${Math.max(objY+4,by-forceLen)}" style="stroke:var(--green);stroke-width:2.5"/><path d="M ${cx-4} ${Math.max(objY+9,by-forceLen+5)} L ${cx} ${Math.max(objY+4,by-forceLen)} L ${cx+4} ${Math.max(objY+9,by-forceLen+5)}" style="fill:none;stroke:var(--green);stroke-width:2"/><text x="${cx+14}" y="${by-forceLen+3}" style="fill:var(--green);font-size:11px">Fᵦ</text>`;
  const annot=[]; if(labels?.body)annot.push(`<text x="${cx}" y="${objY-10}" text-anchor="middle" style="fill:var(--muted);font-size:11px">${esc(labels.body)}</text>`);
  if(labels?.free_surface)annot.push(`<text x="${cx+objW/2+8}" y="${surface-5}" style="fill:var(--muted);font-size:11px">${esc(labels.free_surface)}</text>`);
  if(labels?.interfaces)annot.push(`<text x="${cx+objW/2+8}" y="${split+4}" style="fill:var(--muted);font-size:11px">${esc(labels.interfaces)}</text>`);
  o+=annot.join('');
  return `<svg class="fig" viewBox="0 0 350 330" role="img" aria-label="body in liquid with weight at its centre of gravity and buoyancy at its centre of buoyancy">${o}</svg>`;
}
