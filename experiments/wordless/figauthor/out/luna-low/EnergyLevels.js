class EnergyLevels extends FigBase {
  constructor(host, P) { super(host, P, 600, 460); }

  draw(s) {
    this.begin();
    if (!s.show) return this.end();

    const x0 = 105, x1 = 475, axisX = 72;
    const top = 52, bottom = 370;
    const levelY = (n) => top + (bottom - top) / (n * n);
    const ni = Math.max(1, Math.min(6, Math.round(this.num(s, "n_i") ?? 5)));
    const nf = Math.max(1, Math.min(6, Math.round(this.num(s, "n_f") ?? 2)));
    const yi = levelY(ni), yf = levelY(nf);
    const upward = nf > ni;
    const ym = (yi + yf) / 2;

    // Energy axis and zero-energy reference.
    this.arrow(axisX, bottom + 18, axisX, top - 18, "", 3, 10, WALL);
    sv("line", {
      x1: axisX - 8, y1: top, x2: x1 + 18, y2: top,
      stroke: MUTE, "stroke-width": 2, "stroke-dasharray": "6 5"
    }, this.g);
    sv("text", {
      x: axisX - 5, y: top - 12, fill: MUTE, "font-size": 16,
      "text-anchor": "middle"
    }, this.g).textContent = "E = 0";

    // Hydrogen energy levels, crowded near E = 0.
    for (let n = 1; n <= 6; n++) {
      const y = levelY(n);
      let stroke = WALL, width = 2.5;
      if (n === ni && this.on(s, "n_i")) {
        stroke = "var(--c)";
        width = 4;
      }
      if (n === nf && this.on(s, "n_f")) {
        stroke = "var(--c)";
        width = 4;
      }
      sv("line", {
        x1: x0, y1: y, x2: x1, y2: y,
        stroke, "stroke-width": width,
        class: n === ni && this.on(s, "n_i") ? this.cls("n_i") :
          (n === nf && this.on(s, "n_f") ? this.cls("n_f") : "")
      }, this.g);
      sv("text", {
        x: x0 - 14, y: y + 5, fill: MUTE, "font-size": 16,
        "text-anchor": "end"
      }, this.g).textContent = `n = ${n}`;
    }

    // Highlight the two energy levels as short coloured end markers.
    if (this.on(s, "E_i")) {
      sv("line", {
        x1: x1 - 62, y1: yi, x2: x1, y2: yi,
        stroke: "var(--c)", "stroke-width": 5,
        class: this.cls("E_i")
      }, this.g);
    }
    if (this.on(s, "E_f")) {
      sv("line", {
        x1: x1 - 62, y1: yf, x2: x1, y2: yf,
        stroke: "var(--c)", "stroke-width": 5,
        class: this.cls("E_f")
      }, this.g);
    }

    // Electron transition arrow.
    const jumpX = 285;
    if (this.on(s, "n_i") || this.on(s, "n_f") || this.on(s, "dE")) {
      this.arrow(
        jumpX, upward ? yf : yi,
        jumpX, upward ? yi : yf,
        this.on(s, "dE") ? this.cls("dE") : "",
        5, 14,
        this.on(s, "dE") ? "var(--c)" : MUTE
      );
    }

    // Energy difference marker alongside the jump.
    if (this.on(s, "dE")) {
      this.dim(jumpX + 28, yi, jumpX + 28, yf, this.cls("dE"));
    }

    // Photon leaving sideways from the middle of the transition.
    const px0 = jumpX + 35, px1 = 530, amp = 12, cycles = 4;
    let d = `M ${px0} ${ym}`;
    for (let i = 0; i <= 32; i++) {
      const x = px0 + (px1 - px0) * i / 32;
      const y = ym + amp * Math.sin((i / 32) * cycles * 2 * Math.PI);
      d += ` L ${x.toFixed(1)} ${y.toFixed(1)}`;
    }
    sv("path", {
      d, fill: "none",
      stroke: this.on(s, "lam") ? "var(--c)" : WATERE,
      "stroke-width": 3,
      class: this.on(s, "lam") ? this.cls("lam") : ""
    }, this.g);

    if (this.on(s, "nu")) {
      this.arrow(px0 + 8, ym + 30, px1 - 8, ym + 30, this.cls("nu"), 3, 10);
    }
    if (this.on(s, "lam")) {
      this.dim(px0 + 12, ym - 30, px1 - 12, ym - 30, this.cls("lam"));
    }

    // Labels: exactly one for every slot.
    this.lab(s, "n_i", x0 + 8, yi - 18, 0, -50);
    this.lab(s, "n_f", x0 + 8, yf + 18, 0, -50);
    this.lab(s, "E_i", x1 + 8, yi, 0, -50);
    this.lab(s, "E_f", x1 + 8, yf, 0, -50);
    this.lab(s, "dE", jumpX + 42, ym, 0, -50);
    this.lab(s, "lam", (px0 + px1) / 2, ym - 43, -50, -50);
    this.lab(s, "nu", (px0 + px1) / 2, ym + 43, -50, -50);

    this.end();
  }
}