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