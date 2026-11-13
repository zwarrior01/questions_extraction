class EnergyLevels extends FigBase {
  constructor(host, P) { super(host, P, 600, 460); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const xAxis = 55, xL = 150, xR = 400, xJ = 275, xPEnd = 530, y0 = 48;
    const Y = { 1: 380, 2: 240, 3: 180, 4: 138, 5: 102, 6: 72 };
    let niRaw = this.num(s, "n_i"), nfRaw = this.num(s, "n_f");
    let ni = niRaw == null ? 3 : Math.round(niRaw);
    let nf = nfRaw == null ? 2 : Math.round(nfRaw);
    ni = Math.min(6, Math.max(1, ni));
    nf = Math.min(6, Math.max(1, nf));
    const yi = Y[ni], yf = Y[nf];
    const yMid = (yi + yf) / 2;
    const isEm = ni >= nf;
    // energy axis
    this.arrow(xAxis, 410, xAxis, 28, "", 3, 10, WALL);
    sv("text", { x: xAxis, y: 20, "text-anchor": "middle", fill: MUTE, "font-size": 18 }, this.g).textContent = "E";
    // E = 0 limit
    this.dashed(xL, y0, xR, y0, "#fff", 0.45);
    sv("text", { x: xR + 8, y: y0 + 5, "text-anchor": "start", fill: MUTE, "font-size": 15 }, this.g).textContent = "E = 0";
    // base level lines + n markers
    for (let n = 1; n <= 6; n++) {
      sv("line", { x1: xL, y1: Y[n], x2: xR, y2: Y[n], stroke: WALL, "stroke-width": 3, "stroke-linecap": "round" }, this.g);
      sv("text", { x: xL - 10, y: Y[n] + 5, "text-anchor": "end", fill: MUTE, "font-size": 16 }, this.g).textContent = "n = " + n;
    }
    // slot highlights: n on left half, E on right half of the same level
    if (this.on(s, "n_i")) sv("line", { x1: xL, y1: yi, x2: xJ, y2: yi, class: this.cls("n_i"), stroke: "var(--c)", "stroke-width": 5, "stroke-linecap": "round" }, this.g);
    if (this.on(s, "n_f")) sv("line", { x1: xL, y1: yf, x2: xJ, y2: yf, class: this.cls("n_f"), stroke: "var(--c)", "stroke-width": 5, "stroke-linecap": "round" }, this.g);
    if (this.on(s, "E_i")) sv("line", { x1: xJ, y1: yi, x2: xR, y2: yi, class: this.cls("E_i"), stroke: "var(--c)", "stroke-width": 5, "stroke-linecap": "round" }, this.g);
    if (this.on(s, "E_f")) sv("line", { x1: xJ, y1: yf, x2: xR, y2: yf, class: this.cls("E_f"), stroke: "var(--c)", "stroke-width": 5, "stroke-linecap": "round" }, this.g);
    // electron jump arrow (dE part when bound)
    if (Math.abs(yf - yi) > 2) {
      if (this.on(s, "dE")) this.arrow(xJ, yi, xJ, yf, this.cls("dE"), 5, 13, "var(--c)");
      else this.arrow(xJ, yi, xJ, yf, "", 4, 12, MUTE);
    }
    // wavy photon sideways from middle of jump
    const xS = isEm ? xJ + 14 : xPEnd;
    const xE = isEm ? xPEnd : xJ + 14;
    const xWEnd = isEm ? xE - 12 : xE + 12;
    const pts = [];
    const N = 60, amp = 9, waves = 3;
    for (let i = 0; i <= N; i++) {
      const t = i / N;
      const x = xS + (xWEnd - xS) * t;
      const y = yMid + amp * Math.sin(t * Math.PI * 2 * waves);
      pts.push([x, y]);
    }
    const lamOn = this.on(s, "lam");
    sv("polyline", { points: P2(pts), fill: "none", stroke: lamOn ? "var(--c)" : MUTE, "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round", class: lamOn ? this.cls("lam") : "" }, this.g);
    const nuOn = this.on(s, "nu");
    let hp;
    if (isEm) hp = P2([[xE, yMid], [xE - 13, yMid - 7], [xE - 13, yMid + 7]]);
    else hp = P2([[xE, yMid], [xE + 13, yMid - 7], [xE + 13, yMid + 7]]);
    sv("polygon", { points: hp, fill: nuOn ? "var(--c)" : MUTE, class: nuOn ? this.cls("nu") : "" }, this.g);
    sv("circle", { cx: xJ, cy: yMid, r: 4, fill: MUTE, opacity: 0.8 }, this.g);
    // labels (one per slot)
    this.lab(s, "n_i", xL + 40, yi - 18, -50, -50);
    this.lab(s, "n_f", xL + 40, yf - 18, -50, -50);
    this.lab(s, "E_i", xR + 14, yi, 0, -50);
    this.lab(s, "E_f", xR + 14, yf, 0, -50);
    this.lab(s, "dE", xJ - 16, yMid, -100, -50);
    const xPm = (xJ + 14 + xPEnd) / 2;
    this.lab(s, "lam", xPm + 40, yMid - 22, -50, -50);
    this.lab(s, "nu", xPm + 40, yMid + 22, -50, -50);
    this.end();
  }
}