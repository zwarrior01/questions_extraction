class HotAirBalloon extends FigBase {
  constructor(host, P) { super(host, P, 640, 440); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const cx = 300, cy = 165, R = 115;
    const frac = (x) => x - Math.floor(x);

    // outside (cooler, denser) air dots — behind everything
    const outOn = this.on(s, "rho_out");
    const gO = sv("g", { class: outOn ? this.cls("rho_out") : "" }, this.g);
    let nO = 0;
    for (let i = 0; i < 700 && nO < 95; i++) {
      const x = 18 + frac(i * 0.7548776662) * (640 - 36);
      const y = 18 + frac(i * 0.3791234567 + 0.13) * (440 - 36);
      if (Math.hypot(x - cx, y - cy) < R + 18) continue;
      if (x > 232 && x < 368 && y > 300 && y < 418) continue;
      sv("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 3.2, fill: outOn ? "var(--c)" : MUTE, opacity: outOn ? 0.95 : 0.75 }, gO);
      nO++;
    }

    // envelope
    sv("circle", { cx, cy, r: R, fill: "#202737", stroke: WALL, "stroke-width": 3.5 }, this.g);

    // inside (hot, sparse) air dots
    const inOn = this.on(s, "rho_in");
    const gI = sv("g", { class: inOn ? this.cls("rho_in") : "" }, this.g);
    for (let i = 0; i < 60; i++) {
      const a = frac(i * 0.7548776662) * Math.PI * 2;
      const rr = Math.sqrt(frac(i * 0.5698402909 + 0.37)) * (R - 24);
      const x = cx + rr * Math.cos(a), y = cy + rr * Math.sin(a);
      sv("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 4.2, fill: inOn ? "var(--c)" : "#d9a05f", opacity: inOn ? 0.95 : 0.8 }, gI);
      if (i >= 23) break;
    }

    // neck
    sv("line", { x1: cx - 20, y1: cy + R - 12, x2: cx - 20, y2: cy + R + 22, stroke: WALL, "stroke-width": 3.5 }, this.g);
    sv("line", { x1: cx + 20, y1: cy + R - 12, x2: cx + 20, y2: cy + R + 22, stroke: WALL, "stroke-width": 3.5 }, this.g);
    // ropes
    sv("line", { x1: cx - 20, y1: cy + R + 22, x2: cx - 45, y2: 360, stroke: WALL, "stroke-width": 2.5 }, this.g);
    sv("line", { x1: cx + 20, y1: cy + R + 22, x2: cx + 45, y2: 360, stroke: WALL, "stroke-width": 2.5 }, this.g);
    // basket
    sv("rect", { x: cx - 45, y: 360, width: 90, height: 42, rx: 5, fill: "#2b303c", stroke: WALL, "stroke-width": 3 }, this.g);
    sv("line", { x1: cx - 45, y1: 373, x2: cx + 45, y2: 373, stroke: WALL, "stroke-width": 1.6, opacity: 0.7 }, this.g);
    // centre mark for radius
    sv("circle", { cx, cy, r: 3.5, fill: INK }, this.g);

    // radius dimension (from centre outward, up-right)
    const ra = -25 * Math.PI / 180;
    const ex = cx + R * Math.cos(ra), ey = cy + R * Math.sin(ra);
    if (this.on(s, "r")) this.dim(cx, cy, ex, ey, this.cls("r"));

    // membrane tension: short tangential arrows on the envelope
    if (this.on(s, "tension")) {
      for (const deg of [45, 135, 225, 315]) {
        const a = deg * Math.PI / 180;
        const px = cx + R * Math.cos(a), py = cy + R * Math.sin(a);
        const tx = -Math.sin(a), ty = Math.cos(a);
        this.arrow(px - tx * 17, py - ty * 17, px + tx * 17, py + ty * 17, this.cls("tension"), 3, 8);
      }
    }

    // atmospheric pressure: inward arrows in outside air (right side)
    if (this.on(s, "P_atm")) {
      for (const y of [118, 160, 202]) {
        this.arrow(545, y, 432, y, this.cls("P_atm"), 4, 10);
      }
    }

    // inside thermometer
    if (this.on(s, "T_in")) {
      const g = sv("g", { class: this.cls("T_in") }, this.g);
      const tx = cx - 52, ty = cy + 20;
      sv("line", { x1: tx, y1: ty - 28, x2: tx, y2: ty + 6, stroke: "var(--c)", "stroke-width": 9, "stroke-linecap": "round" }, g);
      sv("circle", { cx: tx, cy: ty + 13, r: 12, fill: "var(--c)" }, g);
    }
    // outside thermometer
    if (this.on(s, "T_out")) {
      const g = sv("g", { class: this.cls("T_out") }, this.g);
      const tx = 96, ty = 158;
      sv("line", { x1: tx, y1: ty - 28, x2: tx, y2: ty + 6, stroke: "var(--c)", "stroke-width": 9, "stroke-linecap": "round" }, g);
      sv("circle", { cx: tx, cy: ty + 13, r: 12, fill: "var(--c)" }, g);
    }

    // lift arrow from basket area, upward
    const lx = cx + 95;
    if (this.on(s, "m_lift")) this.arrow(lx, 410, lx, 268, this.cls("m_lift"), 6, 15);

    this.lab(s, "r", (cx + ex) / 2 + 8, (cy + ey) / 2 - 18, -50, -50);
    this.lab(s, "T_in", cx - 52, cy - 38, -50, -50);
    this.lab(s, "T_out", 96, 210, -50, -50);
    this.lab(s, "P_atm", 532, 258, -50, -50);
    this.lab(s, "tension", 438, 58, 0, -50);
    this.lab(s, "rho_in", cx + 22, cy + 72, -50, -50);
    this.lab(s, "rho_out", 116, 318, -50, -50);
    this.lab(s, "m_lift", lx + 14, 340, 0, -50);
    this.end();
  }
}