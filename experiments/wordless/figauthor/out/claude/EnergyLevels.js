class EnergyLevels extends FigBase {
  constructor(host, P) { super(host, P, 600, 460); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const top = 40, span = 400, x0 = 110, x1 = 390, y = (n) => top + span / (n * n);   // E = 0 at the top, E_n ∝ -1/n²
    let ni = Math.round(this.num(s, "n_i") || 3), nf = Math.round(this.num(s, "n_f") || 2);
    ni = Math.min(6, Math.max(1, ni)); nf = Math.min(6, Math.max(1, nf));
    if (ni === nf) nf = ni > 1 ? ni - 1 : 2;
    this.arrow(70, 440, 70, 24, "", 2.5, 10, MUTE);
    sv("text", { x: 80, y: 34, fill: MUTE, "font-size": 18, "font-style": "italic", "font-family": "serif" }, this.g).textContent = "E";
    this.dashed(x0, top, x1, top, MUTE, .8);
    sv("text", { x: x1 + 8, y: top + 5, fill: MUTE, "font-size": 15, "font-family": "sans-serif" }, this.g).textContent = "0";
    for (let n = 1; n <= 6; n++) {
      const slot = n === ni ? "E_i" : n === nf ? "E_f" : null, on = slot && this.q(slot);
      sv("line", { x1: x0, y1: y(n), x2: x1, y2: y(n), class: on ? this.cls(slot) : "", stroke: on ? "var(--c)" : WALL, "stroke-width": slot ? 4 : 2.5 }, this.g);
      if (n <= 3 && !slot && (n - ni) * (n - nf) > 0) sv("text", { x: x0 - 10, y: y(n) + 5, fill: MUTE, "font-size": 15, "font-family": "sans-serif", "text-anchor": "end" }, this.g).textContent = "n = " + n;
    }
    const xa = 250, ya = y(ni), yb = y(nf), ym = (ya + yb) / 2;
    if (this.on(s, "dE")) this.arrow(xa, ya, xa, yb, this.cls("dE"), 5, 14);
    if (this.on(s, "lam")) {
      const pts = [];
      for (let k = 0; k <= 60; k++) { const x = xa + 8 + k * 2; pts.push([x, ym + 7 * Math.sin(k / 60 * 5 * 2 * Math.PI)]); }
      sv("polyline", { points: P2(pts), class: this.cls("lam"), fill: "none", stroke: "var(--c)", "stroke-width": 3 }, this.g);
      this.arrow(xa + 120, ym, xa + 140, ym, this.cls("lam"), 3, 10);
    }
    this.lab(s, "n_i", x0 - 10, ya, -100, -50);
    this.lab(s, "n_f", x0 - 10, yb, -100, -50);
    this.lab(s, "E_i", x1 + 12, ya, 0, -50);
    this.lab(s, "E_f", x1 + 12, yb, 0, -50);
    this.lab(s, "dE", xa - 12, ym, -100, -50);
    this.lab(s, "lam", xa + 140, ym - 24, -50, -50);
    this.lab(s, "nu", xa + 140, ym + 24, -50, -50);
    this.end();
  }
}