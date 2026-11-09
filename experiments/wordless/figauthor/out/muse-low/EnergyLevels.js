class EnergyLevels extends FigBase {
  constructor(host, P) { super(host, P, 600, 460); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const x1 = 150, x2 = 390, y0 = 52, y1 = 400;
    const Y = (n) => y0 + (y1 - y0) / (n * n);
    let ni = this.num(s, "n_i"), nf = this.num(s, "n_f");
    if (ni === null || !(ni >= 1 && ni <= 6)) ni = 3;
    else ni = Math.round(ni);
    if (nf === null || !(nf >= 1 && nf <= 6)) nf = 2;
    else nf = Math.round(nf);
    ni = Math.max(1, Math.min(6, ni));
    nf = Math.max(1, Math.min(6, nf));
    // energy axis
    sv("line", { x1: 92, y1: 30, x2: 92, y2: 420, stroke: MUTE, "stroke-width": 2 }, this.g);
    sv("polygon", { points: P2([[92, 22], [86, 34], [98, 34]]), fill: MUTE }, this.g);
    sv("text", { x: 92, y: 440, fill: MUTE, "font-size": 16, "text-anchor": "middle" }, this.g).textContent = "E";
    // E = 0 line
    this.dashed(x1 - 20, y0, x2 + 30, y0, MUTE, 0.7);
    sv("text", { x: x2 + 36, y: y0 + 5, fill: MUTE, "font-size": 15, "text-anchor": "start" }, this.g).textContent = "E = 0";
    // levels n=1..6
    for (let n = 1; n <= 6; n++) {
      const y = Y(n);
      let cls = "", col = WALL, w = 3;
      if (this.on(s, "n_i") && Math.round(this.num(s, "n_i")) === n) { cls = this.cls("n_i"); col = "var(--c)"; w = 5; }
      else if (this.on(s, "n_f") && Math.round(this.num(s, "n_f")) === n) { cls = this.cls("n_f"); col = "var(--c)"; w = 5; }
      sv("line", { x1, y1: y, x2, y2: y, stroke: col, "stroke-width": w, "stroke-linecap": "round", class: cls }, this.g);
      sv("text", { x: x1 - 8, y: y + 5, fill: MUTE, "font-size": 15, "text-anchor": "end" }, this.g).textContent = "n = " + n;
    }
    const yi = Y(ni), yf = Y(nf);
    const xa = 270;
    // electron jump arrow (dE part; neutral context when dE off but levels known)
    const midY = (yi + yf) / 2;
    const showArrow = this.on(s, "dE") || this.on(s, "n_i") || this.on(s, "n_f") || true;
    if (showArrow) {
      if (this.on(s, "dE")) this.arrow(xa, yi, xa, yf, this.cls("dE"), 5, 13);
      else this.arrow(xa, yi, xa, yf, "", 4, 12, MUTE);
    }
    // E_i / E_f marker dots at right ends
    if (this.on(s, "E_i")) sv("circle", { cx: x2, cy: yi, r: 8, class: this.cls("E_i"), fill: "var(--c)" }, this.g);
    else sv("circle", { cx: x2, cy: yi, r: 4, fill: MUTE, opacity: 0.6 }, this.g);
    if (this.on(s, "E_f")) sv("circle", { cx: x2, cy: yf, r: 8, class: this.cls("E_f"), fill: "var(--c)" }, this.g);
    else sv("circle", { cx: x2, cy: yf, r: 4, fill: MUTE, opacity: 0.6 }, this.g);
    // photon wavy leaving sideways from middle of jump
    const px0 = xa + 6, px1 = 540;
    const py = midY;
    const wave = (dy, amp) => {
      let d = `M${px0},${py + dy} `;
      const n = 7, step = (px1 - px0) / n;
      for (let k = 1; k <= n; k++) {
        const x = px0 + k * step;
        const y = py + dy + (k % 2 === 1 ? -amp : amp) * (k === n ? 0.2 : 1);
        d += `Q${(px0 + (k - 0.5) * step).toFixed(1)},${(py + dy + (k % 2 === 1 ? amp : -amp)).toFixed(1)} ${x.toFixed(1)},${y.toFixed(1)} `;
      }
      return d;
    };
    const lamOn = this.on(s, "lam"), nuOn = this.on(s, "nu");
    if (lamOn && nuOn) {
      sv("path", { d: wave(-12, 9), fill: "none", stroke: "var(--c)", "stroke-width": 3.5, class: this.cls("lam") }, this.g);
      sv("path", { d: wave(14, 9), fill: "none", stroke: "var(--c)", "stroke-width": 3.5, class: this.cls("nu") }, this.g);
      sv("polygon", { points: P2([[px1 + 10, py - 12], [px1 + 10, py - 12 + 8], [px1 + 20, py - 12 + 4]]), fill: "var(--c)", class: this.cls("lam") }, this.g);
      sv("polygon", { points: P2([[px1 + 10, py + 14], [px1 + 10, py + 14 + 8], [px1 + 20, py + 14 + 4]]), fill: "var(--c)", class: this.cls("nu") }, this.g);
    } else if (lamOn) {
      sv("path", { d: wave(0, 10), fill: "none", stroke: "var(--c)", "stroke-width": 3.5, class: this.cls("lam") }, this.g);
      sv("polygon", { points: P2([[px1 + 10, py], [px1 + 10, py + 9], [px1 + 22, py + 4.5]]), fill: "var(--c)", class: this.cls("lam") }, this.g);
    } else if (nuOn) {
      sv("path", { d: wave(0, 10), fill: "none", stroke: "var(--c)", "stroke-width": 3.5, class: this.cls("nu") }, this.g);
      sv("polygon", { points: P2([[px1 + 10, py], [px1 + 10, py + 9], [px1 + 22, py + 4.5]]), fill: "var(--c)", class: this.cls("nu") }, this.g);
    } else {
      sv("path", { d: wave(0, 10), fill: "none", stroke: MUTE, "stroke-width": 3 }, this.g);
      sv("polygon", { points: P2([[px1 + 10, py], [px1 + 10, py + 9], [px1 + 22, py + 4.5]]), fill: MUTE }, this.g);
    }
    sv("text", { x: px1 - 30, y: py - 22, fill: MUTE, "font-size": 16, "text-anchor": "middle" }, this.g).textContent = "photon";
    // labels (every slot exactly once)
    this.lab(s, "n_i", x1 - 58, yi, -100, -50);
    this.lab(s, "n_f", x1 - 58, yf, -100, -50);
    this.lab(s, "E_i", x2 + 14, yi - 14, 0, -50);
    this.lab(s, "E_f", x2 + 14, yf + 14, 0, -50);
    this.lab(s, "dE", xa + 14, midY, 0, -50);
    const bothPhoton = lamOn && nuOn;
    this.lab(s, "lam", 470, bothPhoton ? py - 34 : py - 30, -50, -100);
    this.lab(s, "nu", 470, bothPhoton ? py + 36 : py + 32, -50, 0);
    this.end();
  }
}