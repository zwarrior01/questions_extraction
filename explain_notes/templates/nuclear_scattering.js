function nuclear_scattering(p, labels, x) {
  const clean = (v) => esc(String(v ?? "")
    .replace(/\$/g, "")
    .replace(/\\alpha/g, "&#945;")
    .replace(/\\Phi/g, "&#934;").replace(/\\lambda/g, "&#955;").replace(/\\rho/g, "&#961;")
    .replace(/\\Delta/g, "&#916;").replace(/\\pi/g, "&#960;")
    .replace(/\^2/g, "&#178;").replace(/_\{?max\}?/g, "max"));
  const label = (key, fallback) => clean(labels && labels[key] ? labels[key] : fallback);

  const requested = Array.isArray(p.deflection) ? p.deflection.map(String) : [String(p.deflection ?? "straight,small-angle,backscatter")];
  const wants = (name) => requested.some((v) => v.toLowerCase().includes(name));
  const cx = 220, cy = 154, atomR = 104, nucleusR = 11;

  const arrowHead = (x, y, dir, color) => {
    const h = 7, w = 4;
    const pts = dir === "right" ? `${x},${y} ${x-h},${y-w} ${x-h},${y+w}`
      : dir === "left" ? `${x},${y} ${x+h},${y-w} ${x+h},${y+w}`
      : dir === "up" ? `${x},${y} ${x-w},${y+h} ${x+w},${y+h}`
      : `${x},${y} ${x-w},${y-h} ${x+w},${y-h}`;
    return `<polygon points="${pts}" style="fill:${color}"/>`;
  };

  let o = '';
  o += `<circle cx="${cx}" cy="${cy}" r="${atomR}" style="fill:var(--water);opacity:.32;stroke:var(--muted);stroke-width:1.4;stroke-dasharray:5 6"/>`;
  o += `<circle cx="${cx}" cy="${cy}" r="${nucleusR}" style="fill:var(--accent);stroke:var(--ink);stroke-width:2"/>`;
  o += `<text x="${cx}" y="${cy + 4}" text-anchor="middle" style="fill:var(--card);font-size:12px;font-weight:700">+</text>`;

  // Mostly straight trajectory: impact parameter is large, so repulsion is negligible.
  if (wants("straight")) {
    o += `<path d="M28 72 H326" style="fill:none;stroke:var(--blue);stroke-width:2.6;stroke-linecap:round"/>`;
    o += arrowHead(326, 72, "right", "var(--blue)");
    o += `<text x="168" y="52" text-anchor="middle" style="fill:var(--blue);font-size:11.5px">${label('straight_path', 'Most pass nearly straight')}</text>`;
  }

  // Above-centre alpha is repelled upward, away from the positive nucleus.
  if (wants("small-angle")) {
    o += `<path d="M28 105 C110 105 151 105 177 98 C196 93 211 88 226 86 L326 76" style="fill:none;stroke:var(--green);stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round"/>`;
    o += arrowHead(326, 76, "right", "var(--green)");
    o += `<text x="32" y="130" style="fill:var(--green);font-size:11.5px">small deflection</text>`;
  }

  // Close pass below the nucleus: stronger repulsion bends the alpha farther downward.
  o += `<path d="M28 184 C106 184 147 184 171 196 C191 206 208 220 225 233 L326 286" style="fill:none;stroke:var(--green);stroke-width:2.8;stroke-linecap:round;stroke-linejoin:round"/>`;
  o += arrowHead(326, 286, "right", "var(--green)");
  o += `<text x="250" y="304" text-anchor="middle" style="fill:var(--green);font-size:11.5px">${label('deflected_path', 'Few bend strongly')}</text>`;

  // Head-on alpha stops at closest approach and reverses along the same line.
  if (wants("backscatter")) {
    o += `<line x1="28" y1="154" x2="178" y2="154" style="stroke:var(--accent);stroke-width:3;stroke-linecap:round"/>`;
    o += arrowHead(164, 154, "right", "var(--accent)");
    o += arrowHead(88, 154, "left", "var(--accent)");
    o += `<circle cx="184" cy="154" r="3.6" style="fill:var(--accent)"/>`;
    o += `<text x="92" y="171" text-anchor="middle" style="fill:var(--accent);font-size:11.5px">${label('backscatter', 'Very rare reversal')}</text>`;
  }

  o += `<text x="31" y="42" style="fill:var(--ink);font-size:12px;font-weight:600">${label('incident_alpha', 'Incoming &#945;')}</text>`;
  o += `<line x1="84" y1="45" x2="112" y2="68" style="stroke:var(--muted);stroke-width:1.2"/>`;

  o += `<text x="315" y="32" text-anchor="end" style="fill:var(--muted);font-size:11.5px">${label('electron_cloud', 'Mostly empty atomic volume')}</text>`;
  o += `<line x1="270" y1="36" x2="286" y2="59" style="stroke:var(--muted);stroke-width:1.2"/>`;

  o += `<text x="${cx}" y="${cy - 24}" text-anchor="middle" style="fill:var(--accent);font-size:11.5px;font-weight:600">${label('nucleus', 'Tiny, massive, positive nucleus')}</text>`;
  o += `<line x1="${cx}" y1="${cy - 20}" x2="${cx}" y2="${cy - 12}" style="stroke:var(--accent);stroke-width:1.3"/>`;

  o += `<text x="175" y="328" text-anchor="middle" style="fill:var(--muted);font-size:11px">Closer pass &#8594; stronger repulsion &#8594; larger deflection</text>`;

  return `<svg class="fig" viewBox="0 0 350 342" role="img" aria-label="Rutherford alpha-particle scattering from a small positive nucleus">${o}</svg>`;
}
