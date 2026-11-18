// ---- template: tank_jet (same geometry as the server-side template) ----
function tank_jet(p, labels, x) {
  const g = 10, H = num(p.surface ?? 1, x), holes = (p.holes || []).map((h) => num(h, x));
  const jets = holes.map((y) => { const v = Math.sqrt(Math.max(0, 2 * g * (H - y))); return { y, v, R: v * Math.sqrt(Math.max(0, 2 * y / g)) }; });
  const F = 236, X0 = 46, X1 = 150, maxR = Math.max(0.001, ...jets.map((j) => j.R));
  const s = Math.min(190 / H, (330 - X1) / maxR), Y = (m) => F - m * s, top = Y(H) - 18;
  const col = ["var(--green)", "var(--accent)"];
  let o = `<rect x="${X0}" y="${Y(H)}" width="${X1 - X0}" height="${F - Y(H)}" style="fill:var(--water)"/>`;
  o += `<line x1="${X0}" y1="${Y(H)}" x2="${X1}" y2="${Y(H)}" style="stroke:var(--blue);stroke-width:2"/>`;
  o += `<polyline points="${X0},${top} ${X0},${F} ${X1},${F} ${X1},${top}" style="fill:none;stroke:var(--ink);stroke-width:3"/>`;
  o += `<line x1="8" y1="${F}" x2="340" y2="${F}" style="stroke:var(--ink);stroke-width:2"/>`;
  o += `<line x1="${X0 - 18}" y1="${Y(H)}" x2="${X0 - 18}" y2="${F}" style="stroke:var(--muted);stroke-width:1.5"/>` +
       `<line x1="${X0 - 24}" y1="${Y(H)}" x2="${X0 - 12}" y2="${Y(H)}" style="stroke:var(--muted)"/><text x="${X0 - 24}" y="${(Y(H) + F) / 2}" text-anchor="end" style="fill:var(--muted);font-size:12px">H</text>`;
  jets.forEach((j, i) => {
    const c = col[i % 2], hy = Y(j.y);
    if (j.y > 1e-6) {
      const pts = []; const T = Math.sqrt(2 * j.y / g);
      for (let k = 0; k <= 30; k++) { const t = (T * k) / 30; pts.push(`${(X1 + j.v * t * s).toFixed(1)},${Y(j.y - (g * t * t) / 2).toFixed(1)}`); }
      o += `<polyline points="${pts.join(" ")}" style="fill:none;stroke:${c};stroke-width:3;stroke-linecap:round"/>`;
    }
    o += `<circle cx="${X1}" cy="${hy}" r="4.5" style="fill:${c}"/>`;
    o += `<text x="${X1 - 8}" y="${hy + 4}" text-anchor="end" style="fill:var(--ink);font-size:12px">${f2(j.y / H)} H</text>`;
  });
  const landed = jets.filter((j) => j.y > 1e-6);
  if (landed.length) {
    const R = Math.max(...landed.map((j) => j.R)), same = landed.every((j) => Math.abs(j.R - R) < 1e-6 * Math.max(1, R));
    o += `<line x1="${X1}" y1="${F + 16}" x2="${X1 + R * s}" y2="${F + 16}" style="stroke:var(--muted);stroke-width:1.5"/>` +
         `<line x1="${X1}" y1="${F + 10}" x2="${X1}" y2="${F + 22}" style="stroke:var(--muted)"/><line x1="${X1 + R * s}" y1="${F + 10}" x2="${X1 + R * s}" y2="${F + 22}" style="stroke:var(--muted)"/>` +
         `<text x="${X1 + (R * s) / 2}" y="${F + 34}" text-anchor="middle" style="fill:var(--muted);font-size:12px">${same && landed.length > 1 ? "equal range" : "R = " + f2(R / H) + " H"}</text>`;
  }
  const leg = ["jet", "jet2"].map((k, i) => labels && labels[k] ? `<span><i style="background:${col[i]}"></i>${esc(labels[k])}</span>` : "").join("") +
              (labels && labels.floor ? `<span>${esc(labels.floor)}</span>` : "");
  return `<svg class="fig" viewBox="0 ${top - 8} 350 ${F + 44 - top}" role="img" aria-label="tank with jets">${o}</svg>${leg ? `<div class="legend">${leg}</div>` : ""}`;
}
