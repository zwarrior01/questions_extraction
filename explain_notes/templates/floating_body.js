function floating_body(p, labels, x) {
  const rawD = Array.isArray(p.liquid_densities) && p.liquid_densities.length ? p.liquid_densities : [1000];
  const rawF = Array.isArray(p.submerged_fractions) && p.submerged_fractions.length ? p.submerged_fractions : [0.5];
  const densities = rawD.map(v => {
    const z = num(v, x);
    return Number.isFinite(z) ? Math.max(1, z) : 1000;
  });
  const fr = rawF.map(v => {
    const z = num(v, x);
    return Number.isFinite(z) ? Math.max(0, Math.min(1, z)) : 0;
  });
  const shape = String(p.body_shape || "block").toLowerCase();
  const rhoBodyRaw = num(p.body_density ?? NaN, x);
  const gRaw = num(p.g ?? 10, x);
  const g = Number.isFinite(gRaw) ? gRaw : 10;
  const multi = densities.length > 1;
  const cx = 164;
  const bodyW = shape.includes("sphere") ? 78 : 82;
  const bodyH = shape.includes("sphere") ? 78 : (shape.includes("cylinder") ? 122 : 108);
  const left = 30, right = 320, bottom = 300;
  const surface = multi ? 62 : 136;
  const interfaceY = multi ? 166 : null;

  const totalFrac = fr.reduce((a,b)=>a+b,0);
  const buoyancyDensity = densities.reduce((sum,rho,i)=>sum + rho*(fr[i]||0), 0);
  // When body density is omitted (the bobbing-cylinder teaching use), the shown state is equilibrium.
  const bodyDensity = Number.isFinite(rhoBodyRaw) ? Math.max(0, rhoBodyRaw) : buoyancyDensity;
  const weightForce = bodyDensity * g;
  const buoyForce = buoyancyDensity * g;

  let bodyY;
  if (multi) {
    const upperFrac = fr[0] || 0;
    bodyY = interfaceY - upperFrac * bodyH;
  } else if (totalFrac >= 0.999) {
    bodyY = surface + 44;
  } else {
    bodyY = surface - (1-totalFrac)*bodyH;
  }
  const bodyCY = bodyY + bodyH/2;

  const clean = (s) => esc(String(s ?? "")
    .replace(/\$+/g, "")
    .replace(/\\rho/g, "ρ").replace(/\\Delta/g, "Δ")
    .replace(/\^2/g, "²").replace(/_([0-9])/g, "$1"));

  let o = "";
  // Liquid regions.
  if (multi) {
    o += `<rect x="${left}" y="${surface}" width="${right-left}" height="${interfaceY-surface}" style="fill:var(--water);opacity:.45"/>`;
    o += `<rect x="${left}" y="${interfaceY}" width="${right-left}" height="${bottom-interfaceY}" style="fill:var(--blue);opacity:.15"/>`;
    o += `<line x1="${left}" y1="${surface}" x2="${right}" y2="${surface}" style="stroke:var(--blue);stroke-width:2"/>`;
    o += `<line x1="${left}" y1="${interfaceY}" x2="${right}" y2="${interfaceY}" style="stroke:var(--accent);stroke-width:2"/>`;
    o += `<text x="${left+8}" y="${surface+18}" style="fill:var(--muted);font-size:11px">ρ1 = ${f2(densities[0])}</text>`;
    o += `<text x="${left+8}" y="${interfaceY+18}" style="fill:var(--muted);font-size:11px">ρ2 = ${f2(densities[1])}</text>`;
  } else {
    o += `<rect x="${left}" y="${surface}" width="${right-left}" height="${bottom-surface}" style="fill:var(--water);opacity:.52"/>`;
    o += `<line x1="${left}" y1="${surface}" x2="${right}" y2="${surface}" style="stroke:var(--blue);stroke-width:2"/>`;
    o += `<text x="${left+8}" y="${bottom-10}" style="fill:var(--muted);font-size:11px">ρ = ${f2(densities[0])}</text>`;
  }
  o += `<line x1="${left}" y1="${bottom}" x2="${right}" y2="${bottom}" style="stroke:var(--ink);stroke-width:2"/>`;

  // Body shape.
  const bodyStyle = `fill:var(--card);stroke:var(--ink);stroke-width:3`;
  if (shape.includes("sphere")) {
    const r = bodyW/2;
    o += `<circle cx="${cx}" cy="${bodyCY}" r="${r}" style="${bodyStyle}"/>`;
  } else if (shape.includes("cylinder")) {
    const rx = bodyW/2, ry = 9;
    o += `<rect x="${cx-rx}" y="${bodyY+ry}" width="${bodyW}" height="${bodyH-2*ry}" style="${bodyStyle}"/>`;
    o += `<ellipse cx="${cx}" cy="${bodyY+ry}" rx="${rx}" ry="${ry}" style="${bodyStyle}"/>`;
    o += `<ellipse cx="${cx}" cy="${bodyY+bodyH-ry}" rx="${rx}" ry="${ry}" style="${bodyStyle}"/>`;
  } else {
    o += `<rect x="${cx-bodyW/2}" y="${bodyY}" width="${bodyW}" height="${bodyH}" rx="${shape.includes("solid")?12:4}" style="${bodyStyle}"/>`;
  }

  // Centre of buoyancy: centroid of displaced liquid volume weighted by density.
  let by = bodyCY;
  if (multi) {
    let numY = 0, den = 0;
    const upperH = bodyH * (fr[0] || 0);
    const lowerH = bodyH * (fr[1] || 0);
    if (upperH > 0) { const y = interfaceY - upperH/2; const w = densities[0]*upperH; numY += w*y; den += w; }
    if (lowerH > 0) { const y = interfaceY + lowerH/2; const w = densities[1]*lowerH; numY += w*y; den += w; }
    if (den > 0) by = numY/den;
  } else if (totalFrac < 0.999) {
    by = surface + totalFrac*bodyH/2;
  }

  const samePoint = Math.abs(by-bodyCY) < 3;
  // In the two-liquid use the physical resultant B lies only a few pixels below G.
  // Separate the markers slightly so both centres remain readable without changing force magnitudes.
  const displayBy = multi && !samePoint && Math.abs(by-bodyCY) < 10 ? bodyCY + 14 : by;

  const arrow = (x0,y0,dy,colour,gapY=null) => {
    const y1 = y0 + dy;
    const sign = dy >= 0 ? 1 : -1;
    const shaftEnd = y1-sign*6;
    let line = "";
    const lo=Math.min(y0,shaftEnd), hi=Math.max(y0,shaftEnd);
    if (Number.isFinite(gapY) && gapY>lo+5 && gapY<hi-5) {
      line += `<line x1="${x0}" y1="${y0}" x2="${x0}" y2="${gapY-sign*6}" style="stroke:${colour};stroke-width:2.7;stroke-linecap:round"/>`;
      line += `<line x1="${x0}" y1="${gapY+sign*6}" x2="${x0}" y2="${shaftEnd}" style="stroke:${colour};stroke-width:2.7;stroke-linecap:round"/>`;
    } else {
      line += `<line x1="${x0}" y1="${y0}" x2="${x0}" y2="${shaftEnd}" style="stroke:${colour};stroke-width:2.7;stroke-linecap:round"/>`;
    }
    return line + `<path d="M ${x0-4} ${y1-sign*7} L ${x0} ${y1} L ${x0+4} ${y1-sign*7} Z" style="fill:${colour}"/>`;
  };
  const maxForce = Math.max(weightForce, buoyForce, 1);
  const wLen = 20 + 30*(weightForce/maxForce);
  const bLen = 20 + 30*(buoyForce/maxForce);

  // Draw force vectors first; the G/B markers are then painted on top so the origins stay obvious.
  o += arrow(cx, bodyCY, wLen, "var(--ink)", samePoint ? null : displayBy);
  o += arrow(cx, displayBy, -bLen, "var(--green)", samePoint ? null : bodyCY);
  const wLabelX = shape.includes("cylinder") ? cx-bodyW/2-10 : cx-12;
  o += `<text x="${wLabelX}" y="${bodyCY+wLen/2+4}" text-anchor="end" style="fill:var(--ink);font-size:11px">W</text>`;
  o += `<text x="${cx-12}" y="${displayBy-bLen/2+4}" text-anchor="end" style="fill:var(--green);font-size:11px">FB</text>`;

  if (!samePoint) {
    o += `<circle cx="${cx}" cy="${bodyCY}" r="4.5" style="fill:var(--ink);stroke:var(--card);stroke-width:1"/>`;
    o += `<text x="${cx+10}" y="${bodyCY-7}" style="fill:var(--ink);font-size:11px">G</text>`;
    o += `<circle cx="${cx}" cy="${displayBy}" r="4.5" style="fill:var(--accent);stroke:var(--card);stroke-width:1"/>`;
    o += `<text x="${cx+10}" y="${displayBy+15}" style="fill:var(--accent);font-size:11px">B</text>`;
  } else {
    o += `<circle cx="${cx}" cy="${bodyCY}" r="4.5" style="fill:var(--ink);stroke:var(--card);stroke-width:1"/>`;
    const bodyRight = cx + bodyW/2;
    o += `<line x1="${cx+5}" y1="${bodyCY}" x2="${bodyRight+5}" y2="${bodyCY}" style="stroke:var(--muted);stroke-width:1.1"/>`;
    o += `<text x="${bodyRight+9}" y="${bodyCY+4}" style="fill:var(--ink);font-size:11px">G = B</text>`;
  }

  // Context labels with leaders. Long sphere text belongs in the legend so it cannot cross a force arrow.
  const bodyInLegend = shape.includes("sphere") && labels?.body && String(labels.body).length > 18;
  if (labels?.body && !bodyInLegend) {
    const y = Math.max(20, bodyY-15);
    o += `<text x="${cx-48}" y="${y}" text-anchor="middle" style="fill:var(--ink);font-size:11px">${clean(labels.body)}</text>`;
  }
  const oscillation = shape.includes("cylinder") && !Number.isFinite(rhoBodyRaw) && !multi;
  if (labels?.free_surface) {
    if (oscillation) {
      const words=String(labels.free_surface).trim().split(/\s+/);
      const last=clean(words.pop() || "");
      const first=clean(words.join(" "));
      o += `<line x1="${left+8}" y1="${surface}" x2="${cx-bodyW/2-8}" y2="${surface}" style="stroke:var(--muted);stroke-width:1.1"/>`;
      if(first) o += `<text x="${left+8}" y="${surface-24}" style="fill:var(--muted);font-size:11px">${first}</text>`;
      o += `<text x="${left+8}" y="${surface-10}" style="fill:var(--muted);font-size:11px">${last}</text>`;
    } else {
      o += `<line x1="${right-58}" y1="${surface}" x2="${right-8}" y2="${surface}" style="stroke:var(--muted);stroke-width:1.1"/>`;
      o += `<text x="${right-8}" y="${surface-7}" text-anchor="end" style="fill:var(--muted);font-size:11px">${clean(labels.free_surface)}</text>`;
    }
  }
  if (multi && labels?.interfaces) {
    o += `<line x1="${right-58}" y1="${interfaceY}" x2="${right-8}" y2="${interfaceY}" style="stroke:var(--muted);stroke-width:1.1"/>`;
    o += `<text x="${right-8}" y="${interfaceY-14}" text-anchor="end" style="fill:var(--muted);font-size:11px">${clean(labels.interfaces)}</text>`;
    o += `<text x="${cx}" y="${bottom-14}" text-anchor="middle" style="fill:var(--green);font-size:11px">FB = F1 + F2</text>`;
  }

  // Special teaching overlay: floating cylinder displaced downward by x.
  if (oscillation) {
    const shift = 18;
    const x2 = 274;
    const ghostW = 66, ghostH = 104, ry = 8;
    const top2 = surface - ghostH/2 + shift;
    o += `<rect x="${x2-ghostW/2}" y="${top2+ry}" width="${ghostW}" height="${ghostH-2*ry}" style="fill:none;stroke:var(--accent);stroke-width:1.5;stroke-dasharray:5 4"/>`;
    o += `<ellipse cx="${x2}" cy="${top2+ry}" rx="${ghostW/2}" ry="${ry}" style="fill:none;stroke:var(--accent);stroke-width:1.5;stroke-dasharray:5 4"/>`;
    o += `<ellipse cx="${x2}" cy="${top2+ghostH-ry}" rx="${ghostW/2}" ry="${ry}" style="fill:none;stroke:var(--accent);stroke-width:1.5;stroke-dasharray:5 4"/>`;
    o += `<line x1="${x2+ghostW/2+8}" y1="${top2-shift}" x2="${x2+ghostW/2+8}" y2="${top2}" style="stroke:var(--accent);stroke-width:1.3"/>`;
    o += `<text x="${x2+ghostW/2+13}" y="${top2-shift/2+4}" style="fill:var(--accent);font-size:11px">x</text>`;
    o += `<text x="${x2}" y="${top2+ghostH+22}" text-anchor="middle" style="fill:var(--accent);font-size:11px">ΔV = A x</text>`;
    o += `<text x="${x2}" y="${top2+ghostH+38}" text-anchor="middle" style="fill:var(--accent);font-size:11px">ΔFB = ρgAx</text>`;
  }

  // Show force inequality / net tendency where the body is not in equilibrium.
  const rel = buoyForce - weightForce;
  const legend=[];
  if (bodyInLegend) legend.push(`<span>${clean(labels.body)}</span>`);
  if (labels?.weight) legend.push(`<span><i style="background:var(--ink)"></i>${clean(labels.weight)}</span>`);
  if (labels?.buoyancy) legend.push(`<span><i style="background:var(--green)"></i>${clean(labels.buoyancy)}</span>`);
  if (Math.abs(rel) > 1e-9*Math.max(1,maxForce)) legend.push(`<span>${rel>0?"FB > W; net force upward":"W > FB; net force downward"}</span>`);
  if (oscillation) legend.push(`<span>Downward displacement x adds displaced volume A x, so buoyancy increases by ρgAx.</span>`);

  const minY = Math.min(0, bodyY-42, displayBy-bLen-18);
  const maxY = bottom + 12;
  return `<svg class="fig" viewBox="0 ${Math.floor(minY)} 350 ${Math.ceil(maxY-minY)}" role="img" aria-label="floating or immersed body with weight and buoyancy forces">${o}</svg>${legend.length?`<div class="legend">${legend.join("")}</div>`:""}`;
}
