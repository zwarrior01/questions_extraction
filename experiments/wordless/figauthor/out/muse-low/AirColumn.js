class AirColumn extends FigBase {
  constructor(host, P) { super(host, P, 560, 460); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const xL = 120, xR = 340, yT = 30, yG = 370, hy = 150;
    const n = 12, H = yG - yT;
    for (let i = 0; i < n; i++) {
      const y1 = yG - (i + 1) * H / n, hh = H / n + 1;
      const op = 0.52 * (1 - i / n) + 0.05;
      sv("rect", { x: xL, y: y1.toFixed(1), width: xR - xL, height: hh.toFixed(1), fill: WATER, opacity: op.toFixed(3) }, this.g);
    }
    if (this.on(s, "rho0")) {
      sv("rect", { x: xL + 2, y: yG - 64, width: xR - xL - 4, height: 62, class: this.cls("rho0"), fill: "var(--c)", opacity: 0.35 }, this.g);
    }
    const N = 80;
    for (let i = 0; i < N; i++) {
      const u1 = (i * 0.7548776662) % 1, u2 = (i * 0.5698402909 + 0.31) % 1;
      const dist = H * u1 * u1;
      const y = yG - 12 - dist * 0.94;
      if (y < yT + 10) continue;
      const x = xL + 12 + u2 * (xR - xL - 24);
      const near = (y > yG - 70 && this.on(s, "rho0")) || (Math.abs(y - hy) < 24 && this.on(s, "p"));
      sv("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: 3.2, fill: near ? "var(--c)" : INK, opacity: near ? 0.95 : 0.6, class: near ? "" : "" }, this.g);
    }
    sv("line", { x1: xL, y1: yT, x2: xL, y2: yG, stroke: WALL, "stroke-width": 3 }, this.g);
    sv("line", { x1: xR, y1: yT, x2: xR, y2: yG, stroke: WALL, "stroke-width": 3 }, this.g);
    sv("rect", { x: 60, y: yG, width: 340, height: 26, fill: "#3a404b", stroke: WALL, "stroke-width": 3 }, this.g);
    for (let x = 78; x < 392; x += 24) sv("line", { x1: x, y1: yG + 26, x2: x - 12, y2: yG + 38, stroke: MUTE, "stroke-width": 2.5 }, this.g);
    sv("text", { x: 230, y: yG + 20, fill: MUTE, "font-size": 16, "text-anchor": "middle" }, this.g).textContent = "ground";
    this.dashed(xL - 24, hy, xR + 60, hy, "#ffffff", 0.45);
    sv("line", { x1: xL - 24, y1: yG, x2: xR + 60, y2: yG, stroke: "#ffffff", "stroke-width": 2, opacity: 0.45 }, this.g);
    if (this.on(s, "h")) this.dim(xR + 30, yG, xR + 30, hy, this.cls("h"));
    else sv("line", { x1: xR + 30, y1: hy, x2: xR + 30, y2: yG, stroke: MUTE, "stroke-width": 2, "stroke-dasharray": "4 5", opacity: 0.6 }, this.g);
    if (this.on(s, "p")) {
      for (const x of [170, 230, 290]) this.arrow(x, hy - 62, x, hy - 8, this.cls("p"), 4, 10);
    }
    if (this.on(s, "p0")) {
      for (const x of [170, 230, 290]) this.arrow(x, yG - 88, x, yG - 8, this.cls("p0"), 4, 10);
    }
    if (this.on(s, "g")) this.arrow(492, 220, 492, 320, this.cls("g"), 6, 14);
    this.lab(s, "h", xR + 42, (yG + hy) / 2, 0, -50);
    this.lab(s, "p", xL - 32, hy, -100, -50);
    this.lab(s, "p0", xL - 32, yG - 24, -100, -50);
    this.lab(s, "rho0", xR + 42, yG - 32, 0, -50);
    this.lab(s, "g", 506, 270, 0, -50);
    this.end();
  }
}