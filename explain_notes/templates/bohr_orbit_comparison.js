function bohr_orbit_comparison(p, labels, x) {
  const vals = (v, fallback) => {
    const a = Array.isArray(v) ? v : [v ?? fallback];
    return a.map((q) => {
      const n = num(q, x);
      return Number.isFinite(n) ? n : fallback;
    });
  };
  const zs0 = vals(p.Z ?? p.species_Z, 1).map((v) => Math.max(0.1, v));
  const ns0 = vals(p.orbit_n ?? p.n, 1).map((v) => Math.max(1, v));
  const count = Math.max(zs0.length, ns0.length);
  const zs = Array.from({ length: count }, (_, i) => zs0[i % zs0.length]);
  const ns = Array.from({ length: count }, (_, i) => ns0[i % ns0.length]);
  const clean = (v) => esc(String(v ?? "")
    .replace(/\$/g, "")
    .replace(/\\Phi/g, "Phi").replace(/\\lambda/g, "lambda").replace(/\\rho/g, "rho")
    .replace(/\\Delta/g, "Delta").replace(/\\pi/g, "pi")
    .replace(/_\{?max\}?/g, "max"))
    .replace(/\^2/g, "&#178;").replace(/\^3/g, "&#179;")
    .replace(/ proportional to /gi, " scales as ");
  const label = (key, fallback) => clean(labels && labels[key] ? labels[key] : fallback);
  const fmt = (v) => Number.isFinite(v) ? Number(v.toPrecision(3)).toString() : "";

  const data = Array.from({ length: count }, (_, i) => ({
    Z: zs[i], n: ns[i],
    rFactor: ns[i] * ns[i] / zs[i],
    tFactor: ns[i] * ns[i] * ns[i] / (zs[i] * zs[i])
  }));
  const maxR = Math.max(0.001, ...data.map((d) => d.rFactor));
  const radiusScale = Math.min(7.2, 38 / maxR);
  const centers = count === 1 ? [175] : Array.from({ length: count }, (_, i) => 60 + i * (230 / Math.max(1, count - 1)));
  const cy = 112;

  const arrowHead = (x0, y0, angle, color, size = 6) => {
    const ux = Math.cos(angle), uy = Math.sin(angle), px = -uy, py = ux;
    const bx = x0 - ux * size, by = y0 - uy * size;
    const p1 = `${x0},${y0}`;
    const p2 = `${bx + px * size * 0.55},${by + py * size * 0.55}`;
    const p3 = `${bx - px * size * 0.55},${by - py * size * 0.55}`;
    return `<polygon points="${p1} ${p2} ${p3}" style="fill:${color}"/>`;
  };

  let o = '';
  o += `<text x="175" y="20" text-anchor="middle" style="fill:var(--ink);font-size:12px;font-weight:600">Hydrogen-like ions on the same radius scale</text>`;

  data.forEach((d, i) => {
    const cx = centers[i], r = Math.max(8, d.rFactor * radiusScale);
    const electronAngle = -0.62 + i * 0.28;
    const ex = cx + r * Math.cos(electronAngle), ey = cy + r * Math.sin(electronAngle);
    const radAngle = 0.18;
    const rx = cx + r * Math.cos(radAngle), ry = cy + r * Math.sin(radAngle);
    const arcStart = -2.08, arcEnd = -0.98;
    const ax1 = cx + r * Math.cos(arcStart), ay1 = cy + r * Math.sin(arcStart);
    const ax2 = cx + r * Math.cos(arcEnd), ay2 = cy + r * Math.sin(arcEnd);

    o += `<circle cx="${cx}" cy="${cy}" r="${r}" style="fill:none;stroke:var(--blue);stroke-width:2"/>`;
    o += `<circle cx="${cx}" cy="${cy}" r="6.5" style="fill:var(--accent);stroke:var(--ink);stroke-width:1.5"/>`;
    o += `<text x="${cx}" y="${cy + 3.5}" text-anchor="middle" style="fill:var(--card);font-size:9px;font-weight:700">+</text>`;
    o += `<circle cx="${ex}" cy="${ey}" r="4.2" style="fill:var(--green);stroke:var(--ink);stroke-width:1"/>`;

    o += `<line x1="${cx + 7}" y1="${cy + 1}" x2="${rx - 5}" y2="${ry - 1}" style="stroke:var(--accent);stroke-width:1.8"/>`;
    o += arrowHead(rx, ry, radAngle, 'var(--accent)', 5.5);

    o += `<path d="M${ax1} ${ay1} A${r} ${r} 0 0 1 ${ax2} ${ay2}" style="fill:none;stroke:var(--green);stroke-width:2.2;stroke-linecap:round"/>`;
    o += arrowHead(ax2, ay2, arcEnd + Math.PI / 2, 'var(--green)', 5.5);

    o += `<text x="${cx}" y="174" text-anchor="middle" style="fill:var(--ink);font-size:12px;font-weight:600">Z=${fmt(d.Z)}, n=${fmt(d.n)}</text>`;
    o += `<text x="${cx}" y="191" text-anchor="middle" style="fill:var(--accent);font-size:11px">r factor = ${fmt(d.rFactor)}</text>`;
    o += `<text x="${cx}" y="207" text-anchor="middle" style="fill:var(--green);font-size:11px">T factor = ${fmt(d.tFactor)}</text>`;
  });

  // Compact color key keeps labels beside their visual encoding without crossing the data.
  o += `<circle cx="20" cy="232" r="5" style="fill:var(--accent);stroke:var(--ink);stroke-width:1"/>`;
  o += `<text x="32" y="236" style="fill:var(--accent);font-size:11.5px">${label('nucleus', 'Nuclear charge +Ze')}</text>`;
  o += `<line x1="173" y1="232" x2="195" y2="232" style="stroke:var(--blue);stroke-width:2"/>`;
  o += `<text x="202" y="236" style="fill:var(--blue);font-size:11.5px">${label('orbits', 'Allowed stationary orbits')}</text>`;
  o += `<circle cx="20" cy="253" r="4.2" style="fill:var(--green);stroke:var(--ink);stroke-width:1"/>`;
  o += `<text x="32" y="257" style="fill:var(--green);font-size:11.5px">${label('electron', 'Electron')}</text>`;

  o += `<text x="18" y="284" style="fill:var(--accent);font-size:11.5px">${label('radius_arrow', 'r proportional to n^2/Z')}</text>`;
  o += `<text x="18" y="303" style="fill:var(--green);font-size:11.5px">${label('period_arrow', 'T proportional to n^3/Z^2')}</text>`;
  o += `<text x="18" y="324" style="fill:var(--muted);font-size:11px">Orbit radius is drawn to scale; period is listed numerically.</text>`;

  return `<svg class="fig" viewBox="0 0 350 338" role="img" aria-label="Bohr orbit radius and period comparison for hydrogen-like ions">${o}</svg>`;
}
