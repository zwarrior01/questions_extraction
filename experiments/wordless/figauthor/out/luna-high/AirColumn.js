class AirColumn extends FigBase {
  constructor(host, P) { super(host, P, 560, 460); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();

    const left = 120, right = 390, top = 64, ground = 395;
    const level = 180, dimX = 438;

    // Air column: discrete darker bands toward the ground.
    const bands = 9, bh = (ground - top) / bands;
    for (let i = 0; i < bands; i++) {
      sv("rect", {
        x: left, y: top + i * bh, width: right - left, height: bh + 1,
        fill: MUTE, opacity: (0.055 + i * 0.032).toFixed(3)
      }, this.g);
    }

    // Neutral outline of the atmospheric column.
    this.walls([[left, top], [left, ground], [right, ground], [right, top]], 2.5);

    // Deterministic air particles, increasingly crowded lower down.
    const particleGroup = sv("g", {
      class: this.on(s, "rho0") ? this.cls("rho0") : ""
    }, this.g);
    for (let j = 0; j < 12; j++) {
      const y0 = 84 + j * 26;
      const count = 2 + Math.floor(j * 1.05);
      for (let i = 0; i < count; i++) {
        const fx = (i * 83 + j * 41 + i * i * 7) % 220;
        const fy = ((i * 19 + j * 13) % 11) - 5;
        sv("circle", {
          cx: left + 15 + fx,
          cy: y0 + fy,
          r: (2.0 + 0.15 * (j % 3)).toFixed(1),
          fill: this.on(s, "rho0") ? "var(--c)" : MUTE,
          opacity: (0.38 + j * 0.035).toFixed(2)
        }, particleGroup);
      }
    }

    // Ground strip.
    sv("rect", {
      x: 72, y: ground, width: 376, height: 32,
      fill: MUTE, opacity: .58
    }, this.g);
    sv("line", {
      x1: 64, y1: ground, x2: 456, y2: ground,
      stroke: WALL, "stroke-width": 4, "stroke-linecap": "round"
    }, this.g);

    // Height level and marker.
    this.dashed(left - 12, level, dimX, level, MUTE, .7);
    if (this.on(s, "h")) {
      this.dim(dimX, ground, dimX, level, this.cls("h"));
    }

    // Pressure arrows at the ground and at height h.
    if (this.on(s, "p0")) {
      this.arrow(78, 377, left - 3, 377, this.cls("p0"), 4, 11);
      this.arrow(432, 377, right + 3, 377, this.cls("p0"), 4, 11);
    }
    if (this.on(s, "p")) {
      this.arrow(78, level, left - 3, level, this.cls("p"), 4, 11);
      this.arrow(432, level, right + 3, level, this.cls("p"), 4, 11);
    }

    // Gravity at the side.
    if (this.on(s, "g")) {
      this.arrow(505, 82, 505, 158, this.cls("g"), 4, 12);
    }

    this.lab(s, "h", dimX + 12, (ground + level) / 2, 0, -50);
    this.lab(s, "p0", 108, 377, -100, -50);
    this.lab(s, "p", 108, level, -100, -50);
    this.lab(s, "rho0", 270, ground + 16, -50, -50);
    this.lab(s, "g", 518, 116, -100, -50);

    this.end();
  }
}