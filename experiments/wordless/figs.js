// Figures for the wordless player. Every labelled part carries its quantity's class (v v-<id>), so it has that
// quantity's colour and lights up with it everywhere. Drawn from state; labels are KaTeX in an HTML layer.
"use strict";

const NS = "http://www.w3.org/2000/svg";
function sv(tag, attrs, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
const P2 = (a) => a.map((p) => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
const INK = "#e8e8e8", WALL = "#c9ced6", MUTE = "#8a8f98";

class FigBase {
  constructor(host, P, w, h) {
    this.P = P; this.w = w; this.h = h;
    host.innerHTML = ""; host.style.aspectRatio = `${w} / ${h}`; host.style.setProperty("--ar", (w / h).toFixed(3));
    this.svg = sv("svg", { viewBox: `0 0 ${w} ${h}`, class: "fsvg" }, host);
    this.g = sv("g", {}, this.svg);
    this.layer = document.createElement("div"); this.layer.className = "flabels"; host.appendChild(this.layer);
    this.labs = {};
  }
  clear() { this.g.innerHTML = ""; }
  arrow(x1, y1, x2, y2, cls, w = 5, head = 13, extra = {}) {
    const a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1); if (L < 3) return;
    const h = Math.min(head, L * 0.45), bx = x2 - h * Math.cos(a), by = y2 - h * Math.sin(a);
    const g = sv("g", { class: cls, ...extra }, this.g);
    sv("line", { x1, y1, x2: bx, y2: by, stroke: "var(--c, #fff)", "stroke-width": w, "stroke-linecap": "round" }, g);
    sv("polygon", { points: P2([[x2, y2], [bx + h * .55 * Math.sin(a), by - h * .55 * Math.cos(a)], [bx - h * .55 * Math.sin(a), by + h * .55 * Math.cos(a)]]), fill: "var(--c, #fff)" }, g);
    return g;
  }
  dim(x1, y1, x2, y2, cls, extra = {}) {      // double arrow
    const g = sv("g", { class: cls, ...extra }, this.g);
    const a = Math.atan2(y2 - y1, x2 - x1), h = 10;
    sv("line", { x1, y1, x2, y2, stroke: "var(--c,#fff)", "stroke-width": 2.5 }, g);
    for (const [x, y, s] of [[x1, y1, 1], [x2, y2, -1]]) {
      const bx = x + s * h * Math.cos(a), by = y + s * h * Math.sin(a);
      sv("polygon", { points: P2([[x, y], [bx + 5 * Math.sin(a), by - 5 * Math.cos(a)], [bx - 5 * Math.sin(a), by + 5 * Math.cos(a)]]), fill: "var(--c,#fff)" }, g);
    }
    return g;
  }
  // a label: id (unique), var (colour/link), tex, position (svg units), anchor ax/ay in % of its box
  label(id, v, tex, x, y, ax = -50, ay = -50, op = 1, cls = "") {
    let e = this.labs[id];
    if (!e) { e = document.createElement("div"); this.layer.appendChild(e); this.labs[id] = e; }
    e.className = `flab ${v ? "v v-" + v : ""} ${cls}`;
    if (e.dataset.t !== tex) { e.dataset.t = tex; katex.render(tex, e, { throwOnError: false, strict: false, trust: true }); }
    e.style.left = (100 * x / this.w) + "%"; e.style.top = (100 * y / this.h) + "%";
    e.style.transform = `translate(${ax}%, ${ay}%)`; e.style.opacity = op;
    e.dataset.seen = this.frame;
  }
  begin() { this.clear(); this.frame = (this.frame || 0) + 1; }
  end() { for (const id in this.labs) if (+this.labs[id].dataset.seen !== this.frame) this.labs[id].style.opacity = 0; }
  val(id, s) {          // "r = 7 cm" once known, "r" while only named, "h = ?" for the unknown
    const v = this.P.vars[id], x = s["val_" + id], u = s["unit_" + id] !== undefined ? s["unit_" + id] : (v.unit || "");
    if (x === undefined || x === null) return v.tex + (s["ask_" + id] ? " = \\,?" : "");
    return `${v.tex} = ${x}${u ? "\\ \\mathrm{" + u + "}" : ""}`;
  }
}

// ---------------------------------------------------------------- cylinder (V = pi r^2 h)
class Cylinder extends FigBase {
  constructor(host, P) { super(host, P, 600, 420); }
  defaults() { return { show: 0, H: 210, base: 0, stack: 0, labels: 0 }; }
  draw(s) {
    this.begin();
    const cx = 270, R = 115, ry = 30, yb = 360, H = s.H, yt = yb - H, op = s.show;
    if (op <= 0) { this.end(); return; }
    // volume: the base disc swept up through the height (V = base area x h)
    if (s.stack > 0) {
      const ys = yb - H * s.stack;
      const body = sv("path", { d: `M${cx - R},${yb} L${cx - R},${ys} A${R},${ry} 0 0 1 ${cx + R},${ys} L${cx + R},${yb} A${R},${ry} 0 0 1 ${cx - R},${yb} Z`, class: "v v-V", fill: "var(--c)", "fill-opacity": 0.28 * op }, this.g);
      sv("ellipse", { cx, cy: ys, rx: R, ry, class: "v v-r", fill: "var(--c)", "fill-opacity": 0.35, stroke: "var(--c)", "stroke-width": 2 }, this.g);
    }
    sv("ellipse", { cx, cy: yb, rx: R, ry, fill: s.base ? "var(--c)" : "none", "fill-opacity": 0.4 * s.base, stroke: WALL, "stroke-width": 3, class: s.base ? "v v-r" : "" }, this.g);
    sv("line", { x1: cx - R, y1: yb, x2: cx - R, y2: yt, stroke: WALL, "stroke-width": 3, opacity: op }, this.g);
    sv("line", { x1: cx + R, y1: yb, x2: cx + R, y2: yt, stroke: WALL, "stroke-width": 3, opacity: op }, this.g);
    sv("ellipse", { cx, cy: yt, rx: R, ry, fill: "none", stroke: WALL, "stroke-width": 3, opacity: op }, this.g);
    // radius on the top face, height beside the body
    sv("line", { x1: cx, y1: yt, x2: cx + R, y2: yt, class: "v v-r", stroke: "var(--c)", "stroke-width": 4 }, this.g);
    sv("circle", { cx, cy: yt, r: 4, fill: INK }, this.g);
    this.dim(cx + R + 40, yb, cx + R + 40, yt, "v v-h");
    if (s.labels) {
      this.label("r", "r", this.val("r", s), cx + R / 2, yt - 22, -50, -50);
      this.label("h", "h", this.val("h", s), cx + R + 54, yb - H / 2, 0, -50);
      if (s.stack > 0.6) this.label("V", "V", this.val("V", s), cx, yb - H * 0.45, -50, -50);
    }
    if (s.base > 0.5 && s.stack < 0.1) this.label("base", "r", "\\pi r^2", cx, yb, -50, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- car lift (Example 9.6)
class CarLift extends FigBase {
  constructor(host, P) { super(host, P, 760, 430); }
  defaults() { return { show: 0, labels: 0, weight: 0, press: 0, area: 0, F1: 0 }; }
  draw(s) {
    this.begin();
    if (!s.show) { this.end(); return; }
    const xl = 100, r1 = 34, xr = 390, r2 = 100, yb = 380, bh = 50, lev = 230, top = 150;
    const W = WALL;
    // oil
    sv("rect", { x: xl - r1, y: yb - bh, width: xr + r2 - (xl - r1), height: bh, fill: "#b7862b", opacity: .5 }, this.g);
    sv("rect", { x: xl - r1, y: lev, width: 2 * r1, height: yb - bh - lev, fill: "#b7862b", opacity: .5 }, this.g);
    sv("rect", { x: xr - r2, y: lev, width: 2 * r2, height: yb - bh - lev, fill: "#b7862b", opacity: .5 }, this.g);
    sv("polyline", { points: P2([[xl - r1, top], [xl - r1, yb], [xr + r2, yb], [xr + r2, top]]), fill: "none", stroke: W, "stroke-width": 4 }, this.g);
    sv("polyline", { points: P2([[xl + r1, top], [xl + r1, yb - bh], [xr - r2, yb - bh], [xr - r2, top]]), fill: "none", stroke: W, "stroke-width": 4 }, this.g);
    // pistons, with the small one's face shaded when its area A1 is in play
    sv("rect", { x: xl - r1 + 2, y: lev - 14, width: 2 * r1 - 4, height: 14, fill: W }, this.g);
    if (s.area > 0) sv("ellipse", { cx: xl, cy: lev - 14, rx: r1 - 2, ry: 7, class: "v v-A1", fill: "var(--c)", opacity: s.area }, this.g);
    sv("rect", { x: xr - r2 + 2, y: lev - 16, width: 2 * r2 - 4, height: 16, fill: W }, this.g);
    // radii drawn on the pistons
    sv("line", { x1: xl, y1: lev - 30, x2: xl + r1, y2: lev - 30, class: "v v-r1", stroke: "var(--c)", "stroke-width": 4 }, this.g);
    sv("line", { x1: xr, y1: lev + 12, x2: xr + r2, y2: lev + 12, class: "v v-r2", stroke: "var(--c)", "stroke-width": 4 }, this.g);   // under the big piston (the car stands on it)
    // car on the big piston
    const cy = lev - 16;
    const car = sv("g", { class: "v v-m" }, this.g);
    sv("rect", { x: xr - 85, y: cy - 52, width: 170, height: 30, rx: 8, fill: "var(--c)" }, car);
    sv("rect", { x: xr - 50, y: cy - 78, width: 92, height: 28, rx: 8, fill: "var(--c)", opacity: .85 }, car);
    for (const dx of [-50, 50]) sv("circle", { cx: xr + dx, cy: cy - 18, r: 15, fill: "#343a40" }, this.g);
    // force on the small piston
    this.arrow(xl, 40, xl, lev - 40, "v v-F1", 6, 15, { opacity: s.F1 ? 1 : .0001 });
    // the car's weight = the force the big piston must give
    if (s.weight > 0) {
      this.arrow(xr + r2 + 40, cy - 70, xr + r2 + 40, cy + 40, "v v-F2", 6, 15, { opacity: s.weight });
    }
    // same pressure on both pistons
    if (s.press > 0) {
      for (const x of [xl - 18, xl + 18]) this.arrow(x, yb - bh - 10, x, lev + 6, "v v-P", 3.5, 10, { opacity: s.press });
      for (const x of [xr - 70, xr, xr + 70]) this.arrow(x, yb - bh - 10, x, lev + 6, "v v-P", 3.5, 10, { opacity: s.press });
    }
    if (s.labels) {
      this.label("r1", "r1", this.val("r1", s), xl + r1 + 12, lev - 30, 0, -50);
      this.label("r2", "r2", this.val("r2", s), xr + r2 / 2, lev + 34, -50, -50);
      this.label("m", "m", this.val("m", s), xr, cy - 100 - 22, -50, -50);
      if (s.F1) this.label("F1", "F1", this.val("F1", s), xl + 16, 46, 0, 0);
    }
    if (s.weight > 0) this.label("F2", "F2", this.val("F2", s), xr + r2 + 54, cy - 20, 0, -50, s.weight);
    if (s.press > 0) this.label("P", "P", this.val("P", s), (xl + xr) / 2 + 10, yb - bh / 2, -50, -50, s.press);
    if (s.area > 0) this.label("A1", "A1", this.val("A1", s), xl - r1, yb + 26, 0, -50, s.area);       // under the lift
    this.end();
  }
}

// ---------------------------------------------------------------- molecules in water (n = m / M, N = n N_A)
class WaterMoles extends FigBase {
  constructor(host, P) { super(host, P, 640, 400); }
  defaults() { return { mol: 0, masses: 0, heap: 0, split: 0, bags: 0, total: 0 }; }
  atom(x, y, r, fill, label) {
    sv("circle", { cx: x, cy: y, r, fill, stroke: "#fff", "stroke-width": 1.5 }, this.g);
  }
  draw(s) {
    this.begin();
    // one molecule, with each atom's mass (they add up to M)
    if (s.mol > 0) {
      const ox = 150, oy = 120;
      sv("line", { x1: ox, y1: oy, x2: ox - 60, y2: oy + 45, stroke: WALL, "stroke-width": 6 }, this.g);
      sv("line", { x1: ox, y1: oy, x2: ox + 60, y2: oy + 45, stroke: WALL, "stroke-width": 6 }, this.g);
      this.atom(ox, oy, 34, "#ef476f"); this.atom(ox - 60, oy + 45, 22, "#f1f1f1"); this.atom(ox + 60, oy + 45, 22, "#f1f1f1");
      this.label("O", null, "\\mathrm{O}", ox, oy, -50, -50, s.mol, "atomlab");
      this.label("H1", null, "\\mathrm{H}", ox - 60, oy + 45, -50, -50, s.mol, "atomlab dark");
      this.label("H2", null, "\\mathrm{H}", ox + 60, oy + 45, -50, -50, s.mol, "atomlab dark");
      if (s.masses > 0) {
        this.label("mO", "M", "16", ox, oy - 52, -50, -50, s.masses);
        this.label("mH1", "M", "1", ox - 60, oy + 86, -50, -50, s.masses);
        this.label("mH2", "M", "1", ox + 60, oy + 86, -50, -50, s.masses);
      }
      if (s.val_M) this.label("M", "M", this.val("M", s), ox, oy + 132, -50, -50);
    }
    // the sample: 36 g, then split into portions of M grams = moles
    if (s.heap > 0) {
      const bx = 455, by = 150, sp = 88 * s.split;
      const draw1 = (x, w, txt, id) => {
        sv("path", { d: `M${x - w / 2},${by + 60} Q${x},${by - 40} ${x + w / 2},${by + 60} Z`, class: "v v-m", fill: "var(--c)", "fill-opacity": .45, stroke: "var(--c)", "stroke-width": 2 }, this.g);
      };
      if (s.split < 0.02) { draw1(bx, 190); this.label("m", "m", this.val("m", s), bx, by + 84, -50, 0, s.heap); }
      else {
        for (const sg of [-1, 1]) {
          const x = bx + sg * sp;
          sv("path", { d: `M${x - 74},${by + 60} Q${x},${by - 30} ${x + 74},${by + 60} Z`, class: "v v-M", fill: "var(--c)", "fill-opacity": .35, stroke: "var(--c)", "stroke-width": 2 }, this.g);
          this.label("bag" + sg, "M", "18\\ \\mathrm{g}", x, by + 70, -50, 0, s.split);
          if (s.bags > 0) this.label("na" + sg, "NA", "N_A", x, by + 26, -50, -50, s.bags);
        }
        this.label("n", "n", this.val("n", s), bx, by - 70, -50, -50, Math.min(1, s.split * 1.5));
      }
      if (s.total > 0) this.label("N", "N", this.val("N", s), bx, by + 150, -50, -50, s.total);
    }
    this.end();
  }
}

const FIGS = { Cylinder, CarLift, WaterMoles };
