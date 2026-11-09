class HotAirBalloon extends FigBase {
  constructor(host, P) { super(host, P, 640, 440); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const cx = 295, cy = 178, R = 122;
    const neckY1 = cy + R - 12, neckY2 = neckY1 + 28;
    const bx0 = cx - 46, bx1 = cx + 46, by0 = 358, by1 = 402;

    // outside air dots (neutral base)
    const outDots = [];
    for (let i = 0; i < 90; i++) {
      const fx = ((i * 0.7548776662) % 1), fy = ((i * 0.5698402909 + 0.37) % 1);
      const x = 24 + fx * (640 - 48), y = 24 + fy * (440 - 48);
      const dx = x - cx, dy = y - cy;
      if (Math.hypot(dx, dy) < R + 18) continue;
      if (x > bx0 - 14 && x < bx1 + 14 && y > by0 - 40 && y < by1 + 10) continue;
      if (x > cx - 40 && x < cx + 40 && y > neckY1 - 10 && y < by0) continue;
      outDots.push([x, y]);
    }
    // inside sparse dots (neutral base positions)
    const inDots = [];
    for (let i = 0; i < 40; i++) {
      const fx = ((i * 0.7548776662 + 0.13) % 1) * 2 - 1;
      const fy = ((i * 0.5698402909 + 0.61) % 1) * 2 - 1;
      if (Math.hypot(fx, fy) > 0.72) continue;
      inDots.push([cx + fx * R, cy + fy * R]);
      if (inDots.length >= 12) break;
    }

    // hot interior tint for T_in
    if (this.on(s, "T_in")) {
      sv("circle", { cx, cy, r: R - 3, class: this.cls("T_in"), fill: "var(--c)", opacity: 0.14 }, this.g);
    }
    // outside dots
    if (this.on(s, "rho_out")) {
      for (const [x, y] of outDots) sv("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 3.2, class: this.cls("rho_out"), fill: "var(--c)", opacity: 0.9 }, this.g);
    } else {
      for (const [x, y] of outDots) sv("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 3.2, fill: MUTE, opacity: 0.55 }, this.g);
    }
    // inside dots
    if (this.on(s, "rho_in")) {
      for (const [x, y] of inDots) sv("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 4.2, class: this.cls("rho_in"), fill: "var(--c)" }, this.g);
    } else {
      for (const [x, y] of inDots) sv("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 4.2, fill: "#c0c6cf", opacity: 0.85 }, this.g);
    }
    // cool-air wiggles for T_out (outside, left side)
    if (this.on(s, "T_out")) {
      const g = sv("g", { class: this.cls("T_out"), fill: "none", stroke: "var(--c)", "stroke-width": 3, "stroke-linecap": "round" }, this.g);
      for (let k = 0; k < 3; k++) {
        const y = 96 + k * 20;
        sv("path", { d: `M60,${y} q10,-9 20,0 t20,0 t20,0` }, g);
      }
    }

    // envelope
    sv("circle", { cx, cy, r: R, fill: "none", stroke: WALL, "stroke-width": 4 }, this.g);
    // neck
    sv("line", { x1: cx - 26, y1: neckY1, x2: cx - 26, y2: neckY2, stroke: WALL, "stroke-width": 4 }, this.g);
    sv("line", { x1: cx + 26, y1: neckY1, x2: cx + 26, y2: neckY2, stroke: WALL, "stroke-width": 4 }, this.g);
    sv("line", { x1: cx - 26, y1: neckY2, x2: cx + 26, y2: neckY2, stroke: WALL, "stroke-width": 4 }, this.g);
    // ropes
    sv("line", { x1: cx - 26, y1: neckY2, x2: bx0 + 6, y2: by0, stroke: WALL, "stroke-width": 2.5 }, this.g);
    sv("line", { x1: cx + 26, y1: neckY2, x2: bx1 - 6, y2: by0, stroke: WALL, "stroke-width": 2.5 }, this.g);
    // basket
    sv("rect", { x: bx0, y: by0, width: bx1 - bx0, height: by1 - by0, rx: 6, fill: "none", stroke: WALL, "stroke-width": 4 }, this.g);
    sv("line", { x1: bx0, y1: by0 + 14, x2: bx1, y2: by0 + 14, stroke: WALL, "stroke-width": 2, opacity: 0.7 }, this.g);
    sv("line", { x1: bx0, y1: by0 + 28, x2: bx1, y2: by0 + 28, stroke: WALL, "stroke-width": 2, opacity: 0.7 }, this.g);
    // centre mark
    sv("circle", { cx, cy, r: 3.5, fill: MUTE }, this.g);

    // radius dimension
    if (this.on(s, "r")) this.dim(cx, cy, cx + R, cy - 0.5, this.cls("r"));

    // atmospheric pressure: three inward arrows from outside
    if (this.on(s, "P_atm")) {
      const defs = [[0.35, 1], [-0.5, 1], [1.15, 1]];
      for (const [a] of defs) {
        const c = Math.cos(a), si = Math.sin(a);
        this.arrow(cx + c * (R + 52), cy + si * (R + 52), cx + c * (R + 12), cy + si * (R + 12), this.cls("P_atm"), 4, 10);
      }
    }
    // membrane tension: short tangential arrows on envelope
    if (this.on(s, "tension")) {
      for (const deg of [-38, 38, 148, 218]) {
        const a = deg * Math.PI / 180;
        const px = cx + Math.cos(a) * R, py = cy + Math.sin(a) * R;
        const tx = -Math.sin(a), ty = Math.cos(a);
        this.arrow(px - tx * 17, py - ty * 17, px + tx * 17, py + ty * 17, this.cls("tension"), 3.5, 9);
      }
    }
    // lift arrow upward from basket area
    if (this.on(s, "m_lift")) this.arrow(430, 386, 430, 208, this.cls("m_lift"), 6, 15);

    this.lab(s, "r", cx + R / 2, cy - 14, -50, -100);
    this.lab(s, "T_in", cx, cy - 42, -50, -50);
    this.lab(s, "rho_in", cx, cy + 62, -50, -50);
    this.lab(s, "T_out", 62, 140, -50, -50);
    this.lab(s, "rho_out", 130, 348, -50, -50);
    this.lab(s, "P_atm", 540, 130, -50, -50);
    this.lab(s, "tension", cx + R + 34, cy - 88, 0, -50);
    this.lab(s, "m_lift", 444, 290, 0, -50);
    this.end();
  }
}