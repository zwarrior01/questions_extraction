function surface_film(p, labels, x) {
  const val = (v, fallback) => {
    const n = num(v ?? fallback, x);
    return Number.isFinite(n) ? n : fallback;
  };
  const S = Math.max(0, val(p.surface_tension ?? p.tension ?? p.S, 0.03));
  const l = Math.max(1e-6, val(p.wire_length ?? p.length ?? p.l, 0.075));
  const d = Math.max(0, val(p.displacement ?? p.shift ?? p.d, 0.045));
  const theta = Math.max(0, Math.min(180, val(p.contact_angle ?? p.theta, 30)));
  const force = 2 * S * l;
  const work = force * d;
  const fmt = (v) => Number.isFinite(v) ? Number(v.toPrecision(3)).toString() : "";

  const clean = (v) => esc(String(v ?? "")
    .replace(/\$/g, "")
    .replace(/\\Phi/g, "Phi").replace(/\\lambda/g, "lambda").replace(/\\rho/g, "rho")
    .replace(/\\Delta/g, "Delta").replace(/\\pi/g, "pi")
    .replace(/\^2/g, "2").replace(/_\{?max\}?/g, "max"));
  const label = (key, fallback) => clean(labels && labels[key] ? labels[key] : fallback);

  const left = 46, top = 38, bottom = 142, wireX = 252;
  const wirePx = bottom - top;
  const dPx = Math.max(18, Math.min(72, wirePx * d / l));
  const oldX = wireX - dPx;
  const midY = (top + bottom) / 2;

  const lineArrow = (x1, y1, x2, y2, color, width = 2.6, head = 7) => {
    const dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) || 1;
    const ux = dx / L, uy = dy / L, px = -uy, py = ux;
    const bx = x2 - ux * head, by = y2 - uy * head;
    const p1 = `${x2},${y2}`;
    const p2 = `${bx + px * head * 0.55},${by + py * head * 0.55}`;
    const p3 = `${bx - px * head * 0.55},${by - py * head * 0.55}`;
    return `<line x1="${x1}" y1="${y1}" x2="${bx}" y2="${by}" style="stroke:${color};stroke-width:${width};stroke-linecap:round"/><polygon points="${p1} ${p2} ${p3}" style="fill:${color}"/>`;
  };

  let o = '';
  o += `<rect x="${left + 5}" y="${top + 5}" width="${wireX - left - 7}" height="${bottom - top - 10}" rx="2" style="fill:var(--water);opacity:.68"/>`;
  o += `<path d="M${wireX} ${top} H${left} V${bottom} H${wireX}" style="fill:none;stroke:var(--ink);stroke-width:4;stroke-linecap:round;stroke-linejoin:round"/>`;
  o += `<line x1="${oldX}" y1="${top + 2}" x2="${oldX}" y2="${bottom - 2}" style="stroke:var(--muted);stroke-width:1.5;stroke-dasharray:5 5"/>`;
  o += `<line x1="${wireX}" y1="${top}" x2="${wireX}" y2="${bottom}" style="stroke:var(--accent);stroke-width:6;stroke-linecap:round"/>`;

  o += `<text x="${left + 18}" y="${top + 24}" style="fill:var(--blue);font-size:13px;font-weight:600">${label('film', 'Two film faces')}</text>`;
  o += `<text x="${wireX - 8}" y="${top - 12}" text-anchor="end" style="fill:var(--accent);font-size:12px">${label('movable_wire', 'Movable wire')}</text>`;
  o += `<line x1="${wireX - 5}" y1="${top - 9}" x2="${wireX}" y2="${top + 5}" style="stroke:var(--accent);stroke-width:1.4"/>`;

  o += lineArrow(wireX - 3, midY - 13, wireX - 57, midY - 13, 'var(--green)', 2.7, 7);
  o += lineArrow(wireX - 3, midY + 13, wireX - 57, midY + 13, 'var(--green)', 2.7, 7);
  o += `<text x="${wireX - 64}" y="${midY - 20}" text-anchor="end" style="fill:var(--green);font-size:11.5px">S l</text>`;
  o += `<text x="${wireX - 64}" y="${midY + 18}" text-anchor="end" style="fill:var(--green);font-size:11.5px">S l</text>`;
  o += `<text x="${left + 12}" y="${bottom + 54}" style="fill:var(--ink);font-size:12px">${label('tension_force', 'Each face contributes S l')}</text>`;
  o += `<text x="${left + 12}" y="${bottom + 72}" style="fill:var(--green);font-size:12px;font-weight:600">Total pull = 2Sl = ${fmt(force)} N</text>`;

  const dimY = bottom + 13;
  o += `<line x1="${oldX}" y1="${dimY}" x2="${wireX}" y2="${dimY}" style="stroke:var(--muted);stroke-width:1.3"/>`;
  o += `<line x1="${oldX}" y1="${dimY - 5}" x2="${oldX}" y2="${dimY + 5}" style="stroke:var(--muted);stroke-width:1.3"/>`;
  o += `<line x1="${wireX}" y1="${dimY - 5}" x2="${wireX}" y2="${dimY + 5}" style="stroke:var(--muted);stroke-width:1.3"/>`;
  o += `<text x="${(oldX + wireX) / 2}" y="${dimY + 16}" text-anchor="middle" style="fill:var(--muted);font-size:11px">d = ${fmt(d)} m</text>`;

  const dimX = 315;
  o += `<line x1="${dimX}" y1="${top}" x2="${dimX}" y2="${bottom}" style="stroke:var(--muted);stroke-width:1.3"/>`;
  o += `<line x1="${dimX - 5}" y1="${top}" x2="${dimX + 5}" y2="${top}" style="stroke:var(--muted);stroke-width:1.3"/>`;
  o += `<line x1="${dimX - 5}" y1="${bottom}" x2="${dimX + 5}" y2="${bottom}" style="stroke:var(--muted);stroke-width:1.3"/>`;
  o += `<text x="${dimX - 8}" y="${midY + 4}" text-anchor="end" style="fill:var(--muted);font-size:11px">l = ${fmt(l)} m</text>`;

  // Local contact-angle inset: angle is between the solid surface and the film tangent on the liquid side.
  const cx = 286, cy = 270, R = 38;
  const rad = theta * Math.PI / 180;
  const tx = cx - R * Math.sin(rad), ty = cy + R * Math.cos(rad);
  o += `<text x="18" y="238" style="fill:var(--ink);font-size:12px;font-weight:600">Contact geometry</text>`;
  o += `<line x1="${cx}" y1="242" x2="${cx}" y2="319" style="stroke:var(--accent);stroke-width:5;stroke-linecap:round"/>`;
  o += `<circle cx="${cx}" cy="${cy}" r="3.5" style="fill:var(--accent)"/>`;
  o += `<line x1="${cx}" y1="${cy}" x2="${tx}" y2="${ty}" style="stroke:var(--blue);stroke-width:2.6;stroke-linecap:round"/>`;
  const rr = 20;
  const ax0 = cx, ay0 = cy + rr;
  const ax1 = cx - rr * Math.sin(rad), ay1 = cy + rr * Math.cos(rad);
  o += `<path d="M${ax0} ${ay0} A${rr} ${rr} 0 0 1 ${ax1} ${ay1}" style="fill:none;stroke:var(--muted);stroke-width:1.5"/>`;
  o += `<text x="${cx - 46}" y="${cy + 38}" style="fill:var(--muted);font-size:11px">&#952; = ${fmt(theta)}&#176;</text>`;
  o += `<text x="74" y="292" style="fill:var(--blue);font-size:12px">${label('contact_line', 'Local tangent')}</text>`;
  o += `<polyline points="164,288 205,288 ${tx + 7},${ty - 1}" style="fill:none;stroke:var(--blue);stroke-width:1.2"/>`;
  o += `<text x="18" y="334" style="fill:var(--muted);font-size:11px">Moving the wire by d adds area 2ld; work = 2Sld = ${fmt(work)} J.</text>`;

  return `<svg class="fig" viewBox="0 0 350 344" role="img" aria-label="soap film pulling a movable wire">${o}</svg>`;
}
