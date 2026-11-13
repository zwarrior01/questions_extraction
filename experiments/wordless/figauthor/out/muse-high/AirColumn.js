class AirColumn extends FigBase {
  constructor(host, P) { super(host, P, 560, 460); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const x1 = 140, x2 = 360, y_top = 36, y_g = 372, y_gb = 414;
    const xg1 = 60, xg2 = 480;
    const hy = 150;
    const xd = x2 + 36;
    // column shading: darker near ground, fading upwards
    const N = 16, ch = (y_g - y_top) / N;
    for (let i = 0; i < N; i++) {
      const y = y_g - (i + 1) * ch;
      const op = 0.50 * (1 - i / N) + 0.04;
      sv("rect", { x: x1, y: y.toFixed(1), width: x2 - x1, height: (ch + 0.7).toFixed(1), fill: WATER, opacity: op.toFixed(3) }, this.g);
    }
    // air particles: crowded near ground, sparse above
    const Np = 85;
    for (let i = 0; i < Np; i++) {
      const fx = (i * 0.7548776662) % 1;
      const u = (i * 0.569840290998 + 0.173) % 1;
      const hfrac = u * u * 0.96 + 0.02;
      const y = y_g - 8 - hfrac * (y_g - y_top - 20);
      const x = x1 + 14 + fx * (x2 - x1 - 28);
      const r = 2.4 + ((i * 0.372) % 1) * 1.6;
      const op = 0.85 - 0.45 * hfrac;
      sv("circle", { cx: x.toFixed(1), cy: y.toFixed(1), r: r.toFixed(1), fill: INK, opacity: op.toFixed(2) }, this.g);
    }
    // column walls (open at top)
    sv("line", { x1, y1: y_top, x2: x1, y2: y_g, stroke: WALL, "stroke-width": 4, "stroke-linecap": "round" }, this.g);
    sv("line", { x1: x2, y1: y_top, x2, y2: y_g, stroke: WALL, "stroke-width": 4, "stroke-linecap": "round" }, this.g);
    // ground strip
    sv("rect", { x: xg1, y: y_g, width: xg2 - xg1, height: y_gb - y_g, fill: "#3a3f4a" }, this.g);
    for (let x = xg1 + 12; x < xg2 - 6; x += 28) {
      sv("line", { x1: x, y1: y_gb - 4, x2: x + 12, y2: y_g + 4, stroke: MUTE, "stroke-width": 2, opacity: 0.7 }, this.g);
    }
    sv("line", { x1: xg1 - 6, y1: y_g, x2: xg2 + 6, y2: y_g, stroke: WALL, "stroke-width": 4, "stroke-linecap": "round" }, this.g);
    sv("line", { x1: xg1, y1: y_gb, x2: xg2, y2: y_gb, stroke: WALL, "stroke-width": 3, opacity: 0.6 }, this.g);
    const gt = sv("text", { x: (xg1 + xg2) / 2, y: y_g + 29, fill: MUTE, "font-size": 17, "text-anchor": "middle" }, this.g);
    gt.textContent = "ground";
    // density sample at the ground
    if (this.on(s, "rho0")) {
      sv("rect", { x: x1 + 8, y: y_g - 72, width: x2 - x1 - 16, height: 64, class: this.cls("rho0"), fill: "var(--c)", "fill-opacity": 0.22, stroke: "var(--c)", "stroke-width": 3 }, this.g);
    }
    // height level + dimension
    if (this.on(s, "h")) {
      this.dashed(x1 - 12, hy, xd, hy, "#fff", 0.55);
      this.dim(xd, y_g, xd, hy, this.cls("h"));
    }
    // pressure at the ground
    if (this.on(s, "p0")) {
      for (const x of [182, 250, 318]) this.arrow(x, y_g - 56, x, y_g - 12, this.cls("p0"), 5, 12);
    }
    // pressure at height h
    if (this.on(s, "p")) {
      for (const x of [182, 250, 318]) this.arrow(x, hy - 52, x, hy - 8, this.cls("p"), 5, 12);
    }
    // gravity
    if (this.on(s, "g")) {
      this.arrow(500, 178, 500, 270, this.cls("g"), 6, 15);
    }
    this.lab(s, "h", xd + 10, (y_g + hy) / 2, 0, -50);
    this.lab(s, "p", x1 - 18, hy - 20, -100, -50);
    this.lab(s, "p0", x1 - 18, y_g - 34, -100, -50);
    this.lab(s, "rho0", x2 + 12, y_g - 40, 0, -50);
    this.lab(s, "g", 490, 224, -100, -50);
    this.end();
  }
}