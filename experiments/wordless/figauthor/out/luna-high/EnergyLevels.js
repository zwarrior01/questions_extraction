class EnergyLevels extends FigBase {
  constructor(host, P) { super(host, P, 600, 460); }

  draw(s) {
    this.begin();
    if (!s.show) return this.end();

    const xAxis = 72, x1 = 108, x2 = 475;
    const y0 = 42, scale = 338;
    const yLevel = (n) => y0 + scale / (n * n);

    const niRaw = this.num(s, "n_i");
    const nfRaw = this.num(s, "n_f");
    const ni = Math.max(1, Math.min(6, Math.round(niRaw === null ? 5 : niRaw)));
    const nf = Math.max(1, Math.min(6, Math.round(nfRaw === null ? 2 : nfRaw)));
    const yi = yLevel(ni), yf = yLevel(nf);
    const ym = (yi + yf) / 2;
    const emission = yi > yf;

    // Energy axis and ionisation limit.
    this.arrow(xAxis, 405, xAxis, 28, "", 3, 10, MUTE);
    this.dashed(xAxis + 4, y0, x2 + 12, y0, MUTE, .75);
    sv("text", {
      x: 50, y: 28, fill: MUTE, "font-size": 17,
      "text-anchor": "middle", "dominant-baseline": "middle"
    }, this.g).textContent = "E";
    sv("text", {
      x: xAxis + 12, y: y0 - 8, fill: MUTE, "font-size": 15,
      "text-anchor": "start"
    }, this.g).textContent = "E = 0";

    // Hydrogen energy levels.
    for (let n = 1; n <= 6; n++) {
      const y = yLevel(n);
      sv("line", {
        x1, y1: y, x2, y2: y,
        stroke: WALL, "stroke-width": 3,
        "stroke-linecap": "round"
      }, this.g);

      sv("text", {
        x: x1 - 10, y, fill: MUTE, "font-size": 15,
        "text-anchor": "end", "dominant-baseline": "middle"
      }, this.g).textContent = `n = ${n}`;
    }

    // Selected initial and final levels.
    if (this.on(s, "n_i")) {
      sv("line", {
        x1, y1: yi, x2: x1 + 92, y2: yi,
        class: this.cls("n_i"), stroke: "var(--c)",
        "stroke-width": 6, "stroke-linecap": "round"
      }, this.g);
      sv("circle", {
        cx: x1 + 12, cy: yi, r: 5,
        class: this.cls("n_i"), fill: "var(--c)"
      }, this.g);
    }

    if (this.on(s, "n_f")) {
      sv("line", {
        x1, y1: yf, x2: x1 + 92, y2: yf,
        class: this.cls("n_f"), stroke: "var(--c)",
        "stroke-width": 6, "stroke-linecap": "round"
      }, this.g);
      sv("circle", {
        cx: x1 + 30, cy: yf, r: 5,
        class: this.cls("n_f"), fill: "var(--c)"
      }, this.g);
    }

    // Energy highlights at the right ends of the two levels.
    if (this.on(s, "E_i")) {
      sv("line", {
        x1: x2 - 92, y1: yi, x2, y2: yi,
        class: this.cls("E_i"), stroke: "var(--c)",
        "stroke-width": 6, "stroke-linecap": "round"
      }, this.g);
    }

    if (this.on(s, "E_f")) {
      sv("line", {
        x1: x2 - 92, y1: yf, x2, y2: yf,
        class: this.cls("E_f"), stroke: "var(--c)",
        "stroke-width": 6, "stroke-linecap": "round"
      }, this.g);
    }

    // Electron transition arrow.
    const jumpColor = this.on(s, "dE") ? "var(--c)" : MUTE;
    const jumpClass = this.on(s, "dE") ? this.cls("dE") : "";
    this.arrow(315, yi, 315, yf, jumpClass, 5, 14, jumpColor);

    // Small electron marker at the initial level.
    sv("circle", {
      cx: 315, cy: yi, r: 6,
      fill: this.on(s, "n_i") ? "var(--c)" : INK,
      class: this.on(s, "n_i") ? this.cls("n_i") : ""
    }, this.g);

    // Energy-difference guide beside the transition.
    if (this.on(s, "dE")) {
      sv("line", {
        x1: 333, y1: Math.min(yi, yf),
        x2: 333, y2: Math.max(yi, yf),
        class: this.cls("dE"), stroke: "var(--c)",
        "stroke-width": 2, opacity: .7
      }, this.g);
    }

    // Wavy photon travelling sideways from the jump.
    const px1 = 382, px2 = 558;
    const amp = 9, cycles = 4;
    let wave = `M${px1},${ym}`;
    for (let i = 0; i < cycles; i++) {
      const xa = px1 + (px2 - px1) * i / cycles;
      const xb = px1 + (px2 - px1) * (i + 1) / cycles;
      const xm = (xa + xb) / 2;
      const sign = i % 2 === 0 ? -1 : 1;
      wave += ` Q${xm - 10},${ym + sign * amp} ${xm},${ym}`;
      wave += ` Q${xm + 10},${ym - sign * amp} ${xb},${ym}`;
    }

    sv("path", {
      d: wave, fill: "none",
      stroke: this.on(s, "lam") ? "var(--c)" : MUTE,
      class: this.on(s, "lam") ? this.cls("lam") : "",
      "stroke-width": 3, "stroke-linecap": "round"
    }, this.g);

    // Photon direction/frequency indicator.
    const photonClass = this.on(s, "nu") ? this.cls("nu") : "";
    const photonColor = this.on(s, "nu") ? "var(--c)" : MUTE;
    if (emission) {
      this.arrow(430, ym - 24, 548, ym - 24, photonClass, 3, 10, photonColor);
    } else {
      this.arrow(548, ym - 24, 430, ym - 24, photonClass, 3, 10, photonColor);
    }

    // A small wavelength bracket beneath the wave.
    if (this.on(s, "lam")) {
      this.dim(418, ym + 22, 478, ym + 22, this.cls("lam"));
    }

    // Exactly one label call for every slot.
    this.lab(s, "n_i", x1 + 88, yi - 17, 0, -50);
    this.lab(s, "n_f", x1 + 88, yf + 17, 0, -50);
    this.lab(s, "E_i", x2 + 10, yi, 0, -50);
    this.lab(s, "E_f", x2 + 10, yf, 0, -50);
    this.lab(s, "dE", 344, ym, 0, -50);
    this.lab(s, "lam", 448, ym + 39, -50, -50);
    this.lab(s, "nu", 490, ym - 39, -50, -50);

    this.end();
  }
}