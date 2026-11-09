class AirColumn extends FigBase {
  constructor(host, P) { super(host, P, 560, 460); }

  draw(s) {
    this.begin();
    if (!s.show) return this.end();

    const left = 135, right = 395, top = 38, ground = 382;
    const mid = (left + right) / 2;
    const hLevel = 165;

    // Atmospheric column: darker and denser near the ground.
    const bands = [
      [top, 92, 0.12],
      [92, 146, 0.17],
      [146, 205, 0.23],
      [205, 267, 0.30],
      [267, 330, 0.38],
      [330, ground, 0.48]
    ];
    for (const [y, y2, op] of bands) {
      sv("rect", {
        x: left, y, width: right - left, height: y2 - y,
        fill: MUTE, opacity: op
      }, this.g);
    }

    // Column walls and ground.
    this.walls([[left, top], [left, ground], [right, ground], [right, top]], 3);
    sv("rect", {
      x: 88, y: ground, width: 354, height: 34,
      fill: MUTE, opacity: .72
    }, this.g);
    sv("line", {
      x1: 70, y1: ground, x2: 460, y2: ground,
      stroke: WALL, "stroke-width": 4
    }, this.g);

    // Fixed deterministic air particles, crowded near the ground.
    const particles = [];
    for (let i = 0; i < 64; i++) {
      const f = (i * 0.7548776662) % 1;
      const g = (i * 0.569840291) % 1;
      const y = ground - 18 - Math.pow(f, 0.62) * 325;
      const x = left + 15 + g * (right - left - 30);
      const r = y > 300 ? 3.0 : y > 225 ? 2.6 : y > 145 ? 2.2 : 1.9;
      particles.push([x, y, r]);
    }
    for (const [x, y, r] of particles) {
      sv("circle", {
        cx: x, cy: y, r,
        fill: this.on(s, "rho0") ? "var(--c)" : INK,
        opacity: y > 300 ? .82 : y > 220 ? .64 : y > 130 ? .46 : .30,
        class: this.on(s, "rho0") ? this.cls("rho0") : ""
      }, this.g);
    }

    // Reference level at height h.
    this.dashed(left - 12, hLevel, right + 18, hLevel, WALL, .65);

    // Height marker.
    if (this.on(s, "h")) {
      this.dim(right + 42, ground, right + 42, hLevel, this.cls("h"));
    }

    // Pressure at the ground: opposing horizontal arrows.
    if (this.on(s, "p0")) {
      this.arrow(left - 62, ground - 18, left + 18, ground - 18,
        this.cls("p0"), 4, 11);
      this.arrow(right + 62, ground - 18, right - 18, ground - 18,
        this.cls("p0"), 4, 11);
    }

    // Pressure at height h: smaller opposing arrows.
    if (this.on(s, "p")) {
      this.arrow(left - 48, hLevel, left + 22, hLevel,
        this.cls("p"), 4, 10);
      this.arrow(right + 48, hLevel, right - 22, hLevel,
        this.cls("p"), 4, 10);
    }

    // Gravity arrow at the side.
    if (this.on(s, "g")) {
      this.arrow(505, 115, 505, 205, this.cls("g"), 4, 13);
    }

    // Labels: exactly one for every slot.
    this.lab(s, "h", right + 54, (ground + hLevel) / 2, 0, -50);
    this.lab(s, "p0", left - 58, ground - 18, -100, -50);
    this.lab(s, "p", right + 54, hLevel, 0, -50);
    this.lab(s, "rho0", left + 18, ground - 56, 0, -50);
    this.lab(s, "g", 515, 155, 0, -50);

    this.end();
  }
}