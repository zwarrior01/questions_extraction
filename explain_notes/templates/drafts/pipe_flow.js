function pipe_flow(p, labels, x) {
  const areas=(p.section_areas||[1,.5]).map(v=>Math.max(.03,num(v,x)||.03)), n=Math.min(areas.length,3), a=areas.slice(0,n), max=Math.max(...a);
  const speeds=(p.speeds||[]).slice(0,n).map(v=>num(v,x));
  const elev=(p.elevation||[]).slice(0,n).map(v=>num(v,x)||0), xx=Array.from({length:n},(_,i)=>45+i*260/Math.max(1,n-1));
  const mid=112, scale=43/Math.sqrt(max), ys=a.map((v,i)=>mid-v*scale-(elev[i]||0)*4);
  let o=`<rect x="12" y="48" width="326" height="128" style="fill:var(--water);opacity:.22"/>`;
  o+=`<polyline points="${xx.map((v,i)=>`${v},${ys[i]}`).join(' ')}" style="fill:none;stroke:var(--ink);stroke-width:3"/><polyline points="${xx.map((v,i)=>`${v},${2*mid-ys[i]}`).join(' ')}" style="fill:none;stroke:var(--ink);stroke-width:3"/>`;
  const pois=String(p.lesson||'').includes('poiseuille');
  for(let j=0;j<7;j++){
    const pts=[];
    for(let k=0;k<=50;k++){const t=k/50,pos=t*(n-1),i=Math.min(n-2,Math.floor(pos)),u=pos-i,half=n===1?mid-ys[0]:mid-(ys[i]*(1-u)+ys[i+1]*u), z=(j-3)/4;
      // A parabolic speed profile has zero speed at the walls and its maximum at the centre.
      const profile=pois?Math.sqrt(Math.max(0,1-z*z)):1;
      pts.push(`${(45+t*260).toFixed(1)},${(mid+z*half*.82).toFixed(1)}`);
      if(k===25){const px=45+t*260, py=mid+z*half*.82, len=pois?3+profile*7:7;
        o+=`<path d="M ${px-len} ${py-2.7} L ${px} ${py} L ${px-len} ${py+2.7} Z" style="fill:var(--blue)"/>`;}
    }
    o+=`<polyline points="${pts.join(' ')}" style="fill:none;stroke:var(--blue);stroke-width:1.4;opacity:.85"/>`;
  }
  a.forEach((v,i)=>{const y=ys[i];o+=`<line x1="${xx[i]}" y1="${y-16}" x2="${xx[i]}" y2="${y-4}" style="stroke:var(--muted);stroke-width:1.4"/><text x="${xx[i]}" y="${y-20}" text-anchor="middle" style="fill:var(--muted);font-size:12px">A${i+1}=${f2(v)}</text>`;
    if(Number.isFinite(speeds[i]))o+=`<text x="${xx[i]}" y="${2*mid-y+17}" text-anchor="middle" style="fill:var(--ink);font-size:12px">v${i+1}=${f2(speeds[i])}</text>`;});
  const legend=['wide_section','narrow_section','pressure_labels','flow_arrows'].map(k=>labels?.[k]?`<span>${esc(labels[k])}</span>`:'').join('');
  return `<svg class="fig" viewBox="0 0 350 210" role="img" aria-label="flow through a pipe of changing area">${o}</svg>${legend?`<div class="legend">${legend}</div>`:''}`;
}
