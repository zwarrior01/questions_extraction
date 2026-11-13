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