// Claude's reference versions of the three new figure tools (the briefs in figauthor/briefs.json)

// ---------------------------------------------------------------- HotAirBalloon
class HotAirBalloon extends FigBase {
  constructor(host, P) { super(host, P, 640, 440); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const cx = 250, cy = 165, R = 120, neck = cy + R + 26, by = 352;
    // outside: cool, dense air (many particles); inside: hot, thin air (few)
    for (let i = 0; i < 90; i++) {
      const x = 16 + 608 * ((i * 0.7548776662) % 1), y = 16 + 408 * ((i * 0.5698402910) % 1);
      if (Math.hypot(x - cx, y - cy) < R + 10 || (Math.abs(x - cx) < 60 && y > cy + R - 10)) continue;
      sv("circle", { cx: x, cy: y, r: 3, class: this.cls("rho_out"), fill: this.q("rho_out") ? "var(--c)" : MUTE, opacity: .7 }, this.g);
    }
    sv("circle", { cx, cy, r: R, fill: "#f4a261", opacity: .1 }, this.g);
    for (let i = 0; i < 16; i++) {
      const r = R * 0.86 * Math.sqrt((i + 0.5) / 16), a = i * 2.39996;
      sv("circle", { cx: cx + r * Math.cos(a), cy: cy + r * Math.sin(a), r: 3, class: this.cls("rho_in"), fill: this.q("rho_in") ? "var(--c)" : MUTE, opacity: .8 }, this.g);
    }
    sv("circle", { cx, cy, r: R, fill: "none", stroke: WALL, "stroke-width": 3 }, this.g);
    sv("path", { d: `M${cx - 26},${cy + R - 4} L${cx - 14},${neck} L${cx + 14},${neck} L${cx + 26},${cy + R - 4}`, fill: "none", stroke: WALL, "stroke-width": 3 }, this.g);
    for (const k of [-1, 1]) sv("line", { x1: cx + k * 14, y1: neck, x2: cx + k * 30, y2: by, stroke: WALL, "stroke-width": 2 }, this.g);
    sv("rect", { x: cx - 32, y: by, width: 64, height: 34, rx: 4, fill: "#8d6e4f", stroke: WALL, "stroke-width": 2 }, this.g);
    if (this.on(s, "r")) { this.dim(cx, cy, cx + R, cy, this.cls("r")); sv("circle", { cx, cy, r: 4, fill: INK }, this.g); }
    if (this.on(s, "tension")) for (const k of [-1, 1]) this.arrow(cx + k * 6, cy - R, cx + k * 46, cy - R, this.cls("tension"), 3, 9);
    if (this.on(s, "P_atm")) for (const a of [2.6, 3.5, 0.45]) {
      const ex = cx + (R + 6) * Math.cos(a), ey = cy + (R + 6) * Math.sin(a);
      this.arrow(ex + 34 * Math.cos(a), ey + 34 * Math.sin(a), ex, ey, this.cls("P_atm"), 3, 9);
    }
    if (this.on(s, "m_lift")) this.arrow(cx + 70, by + 40, cx + 70, by - 44, this.cls("m_lift"), 6, 15);
    this.lab(s, "r", cx + R / 2, cy - 22);
    this.lab(s, "T_in", cx, cy - 62);
    this.lab(s, "rho_in", cx, cy + 56);
    this.lab(s, "tension", cx, cy - R - 30);
    this.lab(s, "P_atm", cx - R - 40, cy + 92, -100, -50);
    this.lab(s, "T_out", cx + R + 90, 70, 0, -50);
    this.lab(s, "rho_out", cx + R + 90, cy + 96, 0, -50);
    this.lab(s, "m_lift", cx + 84, by, 0, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- AirColumn
class AirColumn extends FigBase {
  constructor(host, P) { super(host, P, 560, 460); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const x0 = 150, x1 = 330, top = 30, yg = 400, yh = 175, n = 12, bh = (yg - top) / n;
    // the air thins upwards: bands fading with height, particles crowded near the ground
    for (let i = 0; i < n; i++)
      sv("rect", { x: x0, y: yg - (i + 1) * bh, width: x1 - x0, height: bh + 0.5, class: this.cls("rho0"), fill: this.q("rho0") ? "var(--c)" : "#8ecae6", opacity: (0.42 * Math.exp(-i / 3.2)).toFixed(3) }, this.g);
    for (let i = 0; i < 80; i++) {
      const u = (i * 0.7548776662) % 1, v = (i * 0.5698402910) % 1, y = yg - 6 - (yg - top) * (-Math.log(1 - v * 0.97)) / 3.5;
      if (y > top) sv("circle", { cx: x0 + 8 + u * (x1 - x0 - 16), cy: y, r: 2.6, fill: INK, opacity: .55 }, this.g);
    }
    for (const x of [x0, x1]) sv("line", { x1: x, y1: top, x2: x, y2: yg, stroke: WALL, "stroke-width": 1.5, opacity: .5 }, this.g);
    sv("rect", { x: 40, y: yg, width: 480, height: 34, fill: "#5c4a32" }, this.g);
    sv("line", { x1: 40, y1: yg, x2: 520, y2: yg, stroke: WALL, "stroke-width": 3 }, this.g);
    this.dashed(x0 - 24, yh, x1 + 56, yh, "#fff", .6);
    if (this.on(s, "h")) this.dim(x1 + 42, yg, x1 + 42, yh, this.cls("h"));
    if (this.on(s, "p0")) for (const x of [x0 + 40, x0 + 90, x0 + 140]) this.arrow(x, yg - 34, x, yg - 4, this.cls("p0"), 3, 9);
    if (this.on(s, "p")) for (const x of [x0 + 60, x0 + 120]) this.arrow(x, yh - 26, x, yh - 3, this.cls("p"), 3, 9);
    if (this.on(s, "g")) this.arrow(470, 240, 470, 320, this.cls("g"), 4, 11);
    this.lab(s, "h", x1 + 54, (yg + yh) / 2, 0, -50);
    this.lab(s, "p0", x0 - 14, yg - 20, -100, -50);
    this.lab(s, "p", x0 - 14, yh, -100, -50);
    this.lab(s, "rho0", (x0 + x1) / 2, yg - 64);
    this.lab(s, "g", 482, 280, 0, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- EnergyLevels
class EnergyLevels extends FigBase {
  constructor(host, P) { super(host, P, 600, 460); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const top = 40, span = 400, x0 = 110, x1 = 390, y = (n) => top + span / (n * n);   // E = 0 at the top, E_n ∝ -1/n²
    let ni = Math.round(this.num(s, "n_i") || 3), nf = Math.round(this.num(s, "n_f") || 2);
    ni = Math.min(6, Math.max(1, ni)); nf = Math.min(6, Math.max(1, nf));
    if (ni === nf) nf = ni > 1 ? ni - 1 : 2;
    this.arrow(70, 440, 70, 24, "", 2.5, 10, MUTE);
    sv("text", { x: 80, y: 34, fill: MUTE, "font-size": 18, "font-style": "italic", "font-family": "serif" }, this.g).textContent = "E";
    this.dashed(x0, top, x1, top, MUTE, .8);
    sv("text", { x: x1 + 8, y: top + 5, fill: MUTE, "font-size": 15, "font-family": "sans-serif" }, this.g).textContent = "0";
    for (let n = 1; n <= 6; n++) {
      const slot = n === ni ? "E_i" : n === nf ? "E_f" : null, on = slot && this.q(slot);
      sv("line", { x1: x0, y1: y(n), x2: x1, y2: y(n), class: on ? this.cls(slot) : "", stroke: on ? "var(--c)" : WALL, "stroke-width": slot ? 4 : 2.5 }, this.g);
      if (n <= 3 && !slot && (n - ni) * (n - nf) > 0) sv("text", { x: x0 - 10, y: y(n) + 5, fill: MUTE, "font-size": 15, "font-family": "sans-serif", "text-anchor": "end" }, this.g).textContent = "n = " + n;
    }
    const xa = 250, ya = y(ni), yb = y(nf), ym = (ya + yb) / 2;
    if (this.on(s, "dE")) this.arrow(xa, ya, xa, yb, this.cls("dE"), 5, 14);
    if (this.on(s, "lam")) {
      const pts = [];
      for (let k = 0; k <= 60; k++) { const x = xa + 8 + k * 2; pts.push([x, ym + 7 * Math.sin(k / 60 * 5 * 2 * Math.PI)]); }
      sv("polyline", { points: P2(pts), class: this.cls("lam"), fill: "none", stroke: "var(--c)", "stroke-width": 3 }, this.g);
      this.arrow(xa + 120, ym, xa + 140, ym, this.cls("lam"), 3, 10);
    }
    this.lab(s, "n_i", x0 - 10, ya, -100, -50);
    this.lab(s, "n_f", x0 - 10, yb, -100, -50);
    this.lab(s, "E_i", x1 + 12, ya, 0, -50);
    this.lab(s, "E_f", x1 + 12, yb, 0, -50);
    this.lab(s, "dE", xa - 12, ym, -100, -50);
    this.lab(s, "lam", xa + 140, ym - 24, -50, -50);
    this.lab(s, "nu", xa + 140, ym + 24, -50, -50);
    this.end();
  }
}
