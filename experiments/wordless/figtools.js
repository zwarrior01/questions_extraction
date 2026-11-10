// Figure tools for the wordless player (manifest: figtools.json). A plan binds quantities to SLOTS:
// P.figure = {type, bind: {slot: quantityId}, state}. A slot's part is drawn in its quantity's colour (class v v-<id>),
// labelled with the quantity's symbol / value / "?", and lights up with the quantity everywhere.
// State: show (figure on), show_<slot> (slot visible), val_<id> / unit_<id> / ask_<id> (label text), plus tool states.
"use strict";

const NS = "http://www.w3.org/2000/svg";
function sv(tag, attrs, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
const P2 = (a) => a.map((p) => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
// colours come from the page theme (--f-*), with the original dark-theme values as fallbacks
const INK = "var(--f-ink, #e8e8e8)", WALL = "var(--f-wall, #c9ced6)", MUTE = "var(--f-mute, #8a8f98)", WATER = "var(--f-water, #2b6cb0)", WATERE = "var(--f-watere, #63b3ed)", OIL = "#b7862b";

class FigBase {
  constructor(host, P, w, h) {
    this.P = P; this.w = w; this.h = h;
    this.bind = (P.figure && P.figure.bind) || {};
    host.innerHTML = ""; host.style.aspectRatio = `${w} / ${h}`; host.style.setProperty("--ar", (w / h).toFixed(3));
    this.svg = sv("svg", { viewBox: `0 0 ${w} ${h}`, class: "fsvg" }, host);
    this.g = sv("g", {}, this.svg);
    this.layer = document.createElement("div"); this.layer.className = "flabels"; host.appendChild(this.layer);
    this.labs = {};
  }
  defaults() { return {}; }
  q(slot) { return this.bind[slot] || null; }
  on(s, slot) { return !!this.bind[slot] && !!s["show_" + slot]; }
  cls(slot) { return this.bind[slot] ? `v v-${this.bind[slot]}` : ""; }
  col(slot) { return this.bind[slot] ? "var(--c)" : WALL; }
  clear() { this.g.innerHTML = ""; }
  begin() { this.clear(); this.frame = (this.frame || 0) + 1; }
  end() {
    for (const id in this.labs) if (+this.labs[id].dataset.seen !== this.frame) this.labs[id].style.opacity = 0;
    this.declutter();
  }
  // Automatic label placement (every tool gets it): labels are measured after drawing; one that pokes outside the
  // figure is pulled inside, one that overlaps an earlier label moves to the nearest free spot (below, above, sideways).
  declutter() {
    const box = this.layer.getBoundingClientRect();
    if (!box.width) return;
    const shown = Object.values(this.labs).filter((e) => +e.dataset.seen === this.frame && e.style.opacity !== "0");
    // only when something changed (labels, their text or anchor, the figure's size): animated figures redraw often
    const sig = box.width.toFixed(0) + "|" + shown.map((e) => e.dataset.t + "@" + e.style.left + e.style.top + ":" + e.offsetWidth + "x" + e.offsetHeight).join("|");
    if (sig === this._sig) return;
    this._sig = sig;
    let failed = false;
    const placed = [];
    const hit = (r) => placed.some((p) => r.left < p.right + 3 && r.right > p.left - 3 && r.top < p.bottom + 2 && r.bottom > p.top - 2);
    for (const e of shown) {
      e.style.setProperty("--dx", "0px"); e.style.setProperty("--dy", "0px");
      const r0 = e.getBoundingClientRect();
      if (!r0.width) continue;
      const w = r0.width, h = r0.height;
      const inside = (dx, dy) => {      // shift needed to keep the label inside the figure
        let ix = 0, iy = 0;
        if (r0.left + dx < box.left + 2) ix = box.left + 2 - (r0.left + dx);
        if (r0.right + dx > box.right - 2) ix = box.right - 2 - (r0.right + dx);
        if (r0.top + dy < box.top + 2) iy = box.top + 2 - (r0.top + dy);
        if (r0.bottom + dy > box.bottom - 2) iy = box.bottom - 2 - (r0.bottom + dy);
        return [dx + ix, dy + iy];
      };
      let best = null;
      const tries = [[0, 0]];            // rings of candidate spots, nearest first
      for (let k = 1; k <= 6; k++) for (const [ux, uy] of [[0, 1], [0, -1], [1, 0], [-1, 0], [1, 1], [-1, 1], [1, -1], [-1, -1]])
        tries.push([ux * k * 28, uy * k * (h + 3)]);
      tries.sort((a, b) => Math.hypot(a[0], a[1]) - Math.hypot(b[0], b[1]));
      for (const [tx, ty] of tries) {
        const [dx, dy] = inside(tx, ty);
        const r = { left: r0.left + dx, right: r0.right + dx, top: r0.top + dy, bottom: r0.bottom + dy };
        if (!hit(r)) { best = [dx, dy, r]; break; }
      }
      if (!best) { failed = true; const [dx, dy] = inside(0, 0); best = [dx, dy, { left: r0.left + dx, right: r0.right + dx, top: r0.top + dy, bottom: r0.bottom + dy }]; }
      e.style.setProperty("--dx", best[0].toFixed(1) + "px"); e.style.setProperty("--dy", best[1].toFixed(1) + "px");
      placed.push(best[2]);
    }
    // too crowded for this size: all labels of this figure 10 % smaller, then place again (down to 70 %)
    const ls = +(this.layer.style.getPropertyValue("--ls") || 1);
    if (failed && ls > 0.72) { this.layer.style.setProperty("--ls", (ls - 0.1).toFixed(2)); this._sig = null; this.declutter(); }
  }
  arrow(x1, y1, x2, y2, cls, w = 5, head = 13, color = "var(--c, var(--f-ink, #fff))", op = 1) {
    const a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1); if (L < 3) return;
    const h = Math.min(head, L * 0.45), bx = x2 - h * Math.cos(a), by = y2 - h * Math.sin(a);
    const g = sv("g", { class: cls || "", opacity: op }, this.g);
    sv("line", { x1, y1, x2: bx, y2: by, stroke: color, "stroke-width": w, "stroke-linecap": "round" }, g);
    sv("polygon", { points: P2([[x2, y2], [bx + h * .55 * Math.sin(a), by - h * .55 * Math.cos(a)], [bx - h * .55 * Math.sin(a), by + h * .55 * Math.cos(a)]]), fill: color }, g);
    return g;
  }
  dim(x1, y1, x2, y2, cls, color = "var(--c, var(--f-ink, #fff))") {
    const g = sv("g", { class: cls || "" }, this.g), a = Math.atan2(y2 - y1, x2 - x1), h = 9;
    sv("line", { x1, y1, x2, y2, stroke: color, "stroke-width": 2.5 }, g);
    for (const [x, y, s] of [[x1, y1, 1], [x2, y2, -1]]) {
      const bx = x + s * h * Math.cos(a), by = y + s * h * Math.sin(a);
      sv("polygon", { points: P2([[x, y], [bx + 5 * Math.sin(a), by - 5 * Math.cos(a)], [bx - 5 * Math.sin(a), by + 5 * Math.cos(a)]]), fill: color }, g);
    }
    return g;
  }
  dashed(x1, y1, x2, y2, color = "var(--f-ink, #fff)", op = .5) { sv("line", { x1, y1, x2, y2, stroke: color, "stroke-width": 2, "stroke-dasharray": "7 6", opacity: op }, this.g); }
  label(id, v, tex, x, y, ax = -50, ay = -50, op = 1, cls = "") {
    let e = this.labs[id];
    if (!e) { e = document.createElement("div"); this.layer.appendChild(e); this.labs[id] = e; }
    e.className = `flab ${v ? "v v-" + v : ""} ${cls}`;
    if (e.dataset.t !== tex) { e.dataset.t = tex; katex.render(tex, e, { throwOnError: false, strict: false, trust: true }); }
    e.style.left = (100 * x / this.w) + "%"; e.style.top = (100 * y / this.h) + "%";
    e.style.transform = `translate(${ax}%, ${ay}%) translate(var(--dx, 0px), var(--dy, 0px))`; e.style.opacity = op;
    e.dataset.seen = this.frame;
  }
  val(id, s) {          // "r = 7 cm" once known, "h = ?" while asked, "F_2" while only named
    const v = this.P.vars[id]; if (!v) return id;
    const x = s["val_" + id], u = s["unit_" + id] !== undefined ? s["unit_" + id] : (v.unit || "");
    if (x === undefined || x === null) return v.tex + (s["ask_" + id] ? " = \\,?" : "");
    return `${v.tex} = ${x}${u ? "\\ " + u : ""}`;
  }
  lab(s, slot, x, y, ax = -50, ay = -50) { if (this.on(s, slot)) this.label("s_" + slot, this.q(slot), this.val(this.q(slot), s), x, y, ax, ay); }
  num(s, slot) {        // the number a slot's label shows ('5', '4.34\times10^{-7}'), or null while it is unknown
    const id = this.q(slot), t = id && s["val_" + id];
    if (t === undefined || t === null) return null;
    const m = String(t).replace(/[\s{}]/g, "").match(/^(-?[\d.]+)(?:\\times10\^(-?\d+))?$/);
    return m ? +m[1] * Math.pow(10, +(m[2] || 0)) : null;
  }
  liquid(x, y, w, h, color = WATER, op = .5) { sv("rect", { x, y, width: w, height: h, fill: color, opacity: op }, this.g); }
  walls(points, w = 4) { sv("polyline", { points: P2(points), fill: "none", stroke: WALL, "stroke-width": w }, this.g); }
}

// ---------------------------------------------------------------- Cylinder
class Cylinder extends FigBase {
  constructor(host, P) { super(host, P, 600, 420); }
  defaults() { return { H: 210, base: 0, stack: 0 }; }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const cx = 250, R = 115, ry = 30, yb = 360, H = s.H || 210, yt = yb - H;
    if (s.stack > 0 && this.q("volume")) {
      const ys = yb - H * s.stack;
      sv("path", { d: `M${cx - R},${yb} L${cx - R},${ys} A${R},${ry} 0 0 1 ${cx + R},${ys} L${cx + R},${yb} A${R},${ry} 0 0 1 ${cx - R},${yb} Z`, class: this.cls("volume"), fill: "var(--c)", "fill-opacity": .28 }, this.g);
    }
    const baseOn = s.base > 0 && (this.q("base_area") || this.q("radius"));
    sv("ellipse", { cx, cy: yb, rx: R, ry, fill: baseOn ? "var(--c)" : "none", "fill-opacity": .35, stroke: WALL, "stroke-width": 3, class: baseOn ? this.cls(this.q("base_area") ? "base_area" : "radius") : "" }, this.g);
    sv("line", { x1: cx - R, y1: yb, x2: cx - R, y2: yt, stroke: WALL, "stroke-width": 3 }, this.g);
    sv("line", { x1: cx + R, y1: yb, x2: cx + R, y2: yt, stroke: WALL, "stroke-width": 3 }, this.g);
    sv("ellipse", { cx, cy: yt, rx: R, ry, fill: "none", stroke: WALL, "stroke-width": 3 }, this.g);
    if (this.on(s, "radius")) { sv("line", { x1: cx, y1: yt, x2: cx + R, y2: yt, class: this.cls("radius"), stroke: "var(--c)", "stroke-width": 4 }, this.g); sv("circle", { cx, cy: yt, r: 4, fill: INK }, this.g); }
    if (this.on(s, "diameter")) sv("line", { x1: cx - R, y1: yt, x2: cx + R, y2: yt, class: this.cls("diameter"), stroke: "var(--c)", "stroke-width": 4 }, this.g);
    if (this.on(s, "height")) this.dim(cx + R + 36, yb, cx + R + 36, yt, this.cls("height"));
    this.lab(s, "radius", cx + R / 2, yt - 50);
    this.lab(s, "diameter", cx, yt - 50);
    this.lab(s, "height", cx + R + 50, yb - H / 2, 0, -50);
    if (s.stack > 0.6) this.lab(s, "volume", cx, yb - H * 0.5);
    this.lab(s, "base_area", cx, yb + 44);
    this.lab(s, "surface_area", cx - R - 14, yb - H / 2, -100, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- HydraulicLift
class HydraulicLift extends FigBase {
  constructor(host, P) { super(host, P, 780, 440); }
  defaults() { return { push: 0 }; }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const xl = 120, r1 = 34, xr = 400, r2 = 100, yb = 390, bh = 50, top = 160;
    const d = 26 * (s.push || 0), lev1 = 240 + d, lev2 = 240 - d * (r1 / r2) ** 2;
    this.liquid(xl - r1, yb - bh, xr + r2 - (xl - r1), bh, OIL);
    this.liquid(xl - r1, lev1, 2 * r1, yb - bh - lev1, OIL);
    this.liquid(xr - r2, lev2, 2 * r2, yb - bh - lev2, OIL);
    this.walls([[xl - r1, top], [xl - r1, yb], [xr + r2, yb], [xr + r2, top]]);
    this.walls([[xl + r1, top], [xl + r1, yb - bh], [xr - r2, yb - bh], [xr - r2, top]]);
    if (s.push > 0) { this.dashed(xl - r1 - 8, 240, xl + r1 + 8, 240); this.dashed(xr - r2 - 8, 240, xr + r2 + 8, 240); }
    sv("rect", { x: xl - r1 + 2, y: lev1 - 14, width: 2 * r1 - 4, height: 14, fill: WALL }, this.g);
    if (this.on(s, "A_small")) sv("ellipse", { cx: xl, cy: lev1 - 14, rx: r1 - 2, ry: 7, class: this.cls("A_small"), fill: "var(--c)" }, this.g);
    sv("rect", { x: xr - r2 + 2, y: lev2 - 16, width: 2 * r2 - 4, height: 16, fill: WALL }, this.g);
    if (this.on(s, "A_big")) sv("ellipse", { cx: xr, cy: lev2 - 16, rx: r2 - 2, ry: 9, class: this.cls("A_big"), fill: "var(--c)", opacity: .8 }, this.g);
    if (this.on(s, "r_small")) sv("line", { x1: xl, y1: lev1 + 14, x2: xl + r1, y2: lev1 + 14, class: this.cls("r_small"), stroke: "var(--c)", "stroke-width": 4 }, this.g);
    if (this.on(s, "d_small")) sv("line", { x1: xl - r1, y1: lev1 + 14, x2: xl + r1, y2: lev1 + 14, class: this.cls("d_small"), stroke: "var(--c)", "stroke-width": 4 }, this.g);
    if (this.on(s, "r_big")) sv("line", { x1: xr, y1: lev2 + 14, x2: xr + r2, y2: lev2 + 14, class: this.cls("r_big"), stroke: "var(--c)", "stroke-width": 4 }, this.g);
    if (this.on(s, "d_big")) sv("line", { x1: xr - r2, y1: lev2 + 14, x2: xr + r2, y2: lev2 + 14, class: this.cls("d_big"), stroke: "var(--c)", "stroke-width": 4 }, this.g);
    // the load on the big piston
    const cy = lev2 - 16;
    const car = sv("g", { class: this.q("m_load") ? this.cls("m_load") : "" }, this.g);
    sv("rect", { x: xr - 80, y: cy - 50, width: 160, height: 28, rx: 8, fill: this.q("m_load") ? "var(--c)" : "#ef476f" }, car);
    sv("rect", { x: xr - 46, y: cy - 74, width: 86, height: 26, rx: 8, fill: this.q("m_load") ? "var(--c)" : "#ef476f", opacity: .85 }, car);
    for (const dx of [-48, 48]) sv("circle", { cx: xr + dx, cy: cy - 18, r: 14, fill: "#343a40" }, this.g);
    if (this.on(s, "F_small")) this.arrow(xl, 50 + d, xl, lev1 - 36, this.cls("F_small"), 6, 15);
    if (this.on(s, "F_big")) this.arrow(xr + r2 + 46, cy - 70, xr + r2 + 46, cy + 40, this.cls("F_big"), 6, 15);
    if (this.on(s, "P")) for (const x of [xl - 14, xl + 14, xr - 60, xr, xr + 60]) this.arrow(x, yb - bh - 8, x, (x < 250 ? lev1 : lev2) + 18, this.cls("P"), 3, 9);
    if (this.on(s, "x_small")) this.dim(xl - r1 - 18, 240 - 14, xl - r1 - 18, lev1 - 14, this.cls("x_small"));
    if (this.on(s, "x_big")) this.dim(xr - r2 - 18, 240 - 16, xr - r2 - 18, lev2 - 16, this.cls("x_big"));
    this.lab(s, "F_small", xl + 16, 54 + d, 0, 0);
    this.lab(s, "r_small", xl + r1 + 10, lev1 + 14, 0, -50);
    this.lab(s, "d_small", xl + r1 + 10, lev1 + 14, 0, -50);
    this.lab(s, "A_small", xl - r1, yb + 26, 0, -50);          // under the vessel, where there is room
    this.lab(s, "m_load", xr, cy - 96, -50, -50);
    this.lab(s, "r_big", xr + r2 / 2, lev2 + 36);
    this.lab(s, "d_big", xr, lev2 + 36);
    this.lab(s, "A_big", xr, lev2 + 70);
    this.lab(s, "F_big", xr + r2 + 58, cy - 16, 0, -50);
    this.lab(s, "P", (xl + xr) / 2 + 10, yb - bh / 2);
    this.lab(s, "x_small", xl - r1 - 26, (240 + lev1) / 2 - 14, -100, -50);
    this.lab(s, "x_big", xr - r2 - 26, (240 + lev2) / 2 - 16, -100, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- DepthPressure
class DepthPressure extends FigBase {
  constructor(host, P) { super(host, P, 640, 440); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const x0 = 90, x1 = 400, ys = 120, yb = 400, yp = 300;
    this.liquid(x0, ys, x1 - x0, yb - ys, this.q("rho") && s.show_rho ? "var(--c)" : WATER, .45);
    if (this.q("rho")) this.g.lastChild.setAttribute("class", this.cls("rho"));
    sv("line", { x1: x0, y1: ys, x2: x1, y2: ys, stroke: WATERE, "stroke-width": 3 }, this.g);
    this.walls([[x0, 70], [x0, yb], [x1, yb], [x1, 70]]);
    if (this.on(s, "P_surface")) for (const x of [140, 245, 350]) this.arrow(x, 52, x, ys - 6, this.cls("P_surface"), 4, 11);
    if (this.on(s, "depth")) this.dim(x0 + 40, ys, x0 + 40, yp, this.cls("depth"));
    sv("circle", { cx: 245, cy: yp, r: 7, fill: INK }, this.g);
    if (this.on(s, "P") || this.on(s, "P_gauge")) {
      const c = this.on(s, "P") ? "P" : "P_gauge";
      for (const [dx, dy] of [[0, -1], [0, 1], [-1, 0], [1, 0]]) this.arrow(245 - dx * 42, yp - dy * 42, 245 - dx * 12, yp - dy * 12, this.cls(c), 3.5, 9);
    }
    if (this.on(s, "area") || this.on(s, "force")) {
      sv("rect", { x: x1 - 4, y: yp - 34, width: 8, height: 68, class: this.cls("area"), fill: this.q("area") ? "var(--c)" : "#9ad", stroke: "none" }, this.g);
      if (this.on(s, "force")) this.arrow(x1 + 8, yp, x1 + 96, yp, this.cls("force"), 6, 14);
    }
    if (this.on(s, "g")) this.arrow(560, 300, 560, 380, this.cls("g"), 4, 11);
    this.lab(s, "P_surface", 410, 40, 0, -50);
    this.lab(s, "depth", x0 + 52, (ys + yp) / 2, 0, -50);
    this.lab(s, "P", 245, yp + 66);
    this.lab(s, "P_gauge", 245, yp + 66 + (this.on(s, "P") ? 34 : 0));
    this.lab(s, "rho", 300, 175);
    this.lab(s, "area", x1 + 14, yp - 50, 0, -50);
    this.lab(s, "force", x1 + 104, yp, 0, -50);
    this.lab(s, "g", 572, 340, 0, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- ForceOnArea
class ForceOnArea extends FigBase {
  constructor(host, P) { super(host, P, 600, 420); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const cx = 250;
    const blk = sv("g", { class: this.cls("mass") }, this.g);
    sv("rect", { x: cx - 110, y: 60, width: 220, height: 110, rx: 10, fill: this.q("mass") ? "var(--c)" : "#ef476f", opacity: .75 }, blk);
    sv("rect", { x: cx - 26, y: 170, width: 52, height: 160, fill: "var(--f-solid, #3a4256)", stroke: WALL, "stroke-width": 3 }, this.g);
    sv("line", { x1: 60, y1: 330, x2: 460, y2: 330, stroke: MUTE, "stroke-width": 2 }, this.g);
    if (this.on(s, "area")) sv("ellipse", { cx, cy: 330, rx: 48, ry: 12, class: this.cls("area"), fill: "var(--c)", opacity: .85 }, this.g);
    if (this.on(s, "force")) this.arrow(cx + 160, 70, cx + 160, 300, this.cls("force"), 6, 15);
    if (this.on(s, "pressure")) for (const dx of [-30, 0, 30]) this.arrow(cx + dx, 360, cx + dx, 338, this.cls("pressure"), 3, 8);
    this.lab(s, "mass", cx, 115);
    this.lab(s, "area", cx + 62, 352, 0, -50);
    this.lab(s, "force", cx + 174, 185, 0, -50);
    this.lab(s, "pressure", cx, 392);
    this.end();
  }
}

// ---------------------------------------------------------------- SyringePair
class SyringePair extends FigBase {
  constructor(host, P) { super(host, P, 940, 300); }
  defaults() { return { push: 0 }; }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const cy = 140, L = 250, xa = 170, xb = 490, d1 = 36, d2 = 104, fill = .7;
    const x1 = 60 * (s.push || 0), x2 = x1 * (d1 / d2) ** 2;
    const f0L = xa + L * (1 - fill), f0R = xb + L * fill, fL = f0L + x1, fR = f0R + x2;
    this.liquid(fL, cy - d1 / 2, xa + L - fL, d1, WATER, .6);
    this.liquid(xb, cy - d2 / 2, fR - xb, d2, WATER, .6);
    sv("line", { x1: xa + L, y1: cy, x2: xb, y2: cy, stroke: WATERE, "stroke-width": 7 }, this.g);
    sv("rect", { x: xa, y: cy - d1 / 2, width: L, height: d1, fill: "none", stroke: WALL, "stroke-width": 3 }, this.g);
    sv("rect", { x: xb, y: cy - d2 / 2, width: L, height: d2, fill: "none", stroke: WALL, "stroke-width": 3 }, this.g);
    if (x1 > 1) { this.dashed(f0L, cy - d1 / 2 - 12, f0L, cy + d1 / 2 + 12); this.dashed(f0R, cy - d2 / 2 - 12, f0R, cy + d2 / 2 + 12); }
    sv("rect", { x: fL - 10, y: cy - d1 / 2 + 2, width: 10, height: d1 - 4, fill: WALL }, this.g);
    sv("rect", { x: fL - 110, y: cy - 4, width: 100, height: 8, fill: WALL }, this.g);
    sv("rect", { x: fR, y: cy - d2 / 2 + 2, width: 10, height: d2 - 4, fill: WALL }, this.g);
    sv("rect", { x: fR + 10, y: cy - 4, width: 90, height: 8, fill: WALL }, this.g);
    for (const [slot, x, y0, y1] of [["d_small", xa + L / 2, cy - d1 / 2, cy + d1 / 2], ["d_big", xb + L / 2, cy - d2 / 2, cy + d2 / 2]])
      if (this.on(s, slot)) this.dim(x, y0, x, y1, this.cls(slot));
    for (const [slot, x, y0, y1] of [["r_small", xa + L / 2, cy, cy + d1 / 2], ["r_big", xb + L / 2, cy, cy + d2 / 2]])
      if (this.on(s, slot)) this.dim(x, y0, x, y1, this.cls(slot));
    if (this.on(s, "F_small")) this.arrow(fL - 180, cy, fL - 114, cy, this.cls("F_small"), 6, 14);
    if (this.on(s, "F_big")) this.arrow(fR + 104, cy, fR + 220, cy, this.cls("F_big"), 6, 14);
    if (this.on(s, "x_small") && x1 > 1) this.dim(f0L, cy + d1 / 2 + 28, fL, cy + d1 / 2 + 28, this.cls("x_small"));
    if (this.on(s, "x_big") && x1 > 1) this.dim(f0R, cy + d2 / 2 + 22, Math.max(fR, f0R + 8), cy + d2 / 2 + 22, this.cls("x_big"));
    this.lab(s, "d_small", xa + L / 2, cy - d1 / 2 - 26);
    this.lab(s, "r_small", xa + L / 2, cy - d1 / 2 - 26);
    this.lab(s, "d_big", xb + L / 2, cy - d2 / 2 - 26);
    this.lab(s, "r_big", xb + L / 2, cy - d2 / 2 - 26);
    this.lab(s, "F_small", fL - 160, cy - 30, -50, -50);
    this.lab(s, "F_big", fR + 110, cy - 30, 0, -50);
    this.lab(s, "x_small", (f0L + fL) / 2, cy + d1 / 2 + 54);
    this.lab(s, "x_big", f0R, cy + d2 / 2 + 50, 0, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- Pipe
class Pipe extends FigBase {
  constructor(host, P) { super(host, P, 720, 360); this.t0 = performance.now();  this.animated = true; }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const y = 200, D1 = 130, D2 = 64, xa = 280, xb = 420;
    const k = (x) => x <= xa ? 0 : x >= xb ? 1 : (1 - Math.cos(Math.PI * (x - xa) / (xb - xa))) / 2;
    const d = (x) => D1 + (D2 - D1) * k(x);
    const xs = []; for (let x = 30; x <= 690; x += 6) xs.push(x);
    sv("polygon", { points: P2(xs.map((x) => [x, y - d(x) / 2]).concat(xs.slice().reverse().map((x) => [x, y + d(x) / 2]))), fill: WATER, opacity: .4 }, this.g);
    sv("polyline", { points: P2(xs.map((x) => [x, y - d(x) / 2])), fill: "none", stroke: WALL, "stroke-width": 4 }, this.g);
    sv("polyline", { points: P2(xs.map((x) => [x, y + d(x) / 2])), fill: "none", stroke: WALL, "stroke-width": 4 }, this.g);
    const tt = (performance.now() - this.t0) / 1000;
    for (const f of [-0.28, 0, 0.28]) for (let i = 0; i < 9; i++) {
      const u = ((i / 9 + tt * 0.05) % 1); const x = 30 + 660 * u;
      sv("circle", { cx: x, cy: y + f * d(x), r: 3, fill: "var(--f-dot, #fff3bf)", opacity: .8 }, this.g);
    }
    for (const [sl, x, D] of [["d1", 140, D1], ["d2", 560, D2]]) if (this.on(s, sl)) this.dim(x, y - D / 2, x, y + D / 2, this.cls(sl));
    for (const [sl, x, D] of [["r1", 140, D1], ["r2", 560, D2]]) if (this.on(s, sl)) this.dim(x, y, x, y + D / 2, this.cls(sl));
    for (const [sl, x, D] of [["A1", 100, D1], ["A2", 600, D2]]) if (this.on(s, sl)) sv("ellipse", { cx: x, cy: y, rx: 12, ry: D / 2 - 3, class: this.cls(sl), fill: "var(--c)", opacity: .7 }, this.g);
    if (this.on(s, "v1")) this.arrow(170, y - 20, 240, y - 20, this.cls("v1"), 5, 12);
    if (this.on(s, "v2")) this.arrow(470, y, 640, y, this.cls("v2"), 5, 12);
    for (const [sl, x, D] of [["P1", 200, D1], ["P2", 500, D2]]) if (this.on(s, sl)) for (const dy of [-1, 1]) this.arrow(x, y + dy * (D / 2 + 34), x, y + dy * (D / 2 + 6), this.cls(sl), 3.5, 9);
    this.lab(s, "d1", 154, y + D1 / 2 + 22, 0, -50);
    this.lab(s, "r1", 154, y + D1 / 2 + 22, 0, -50);
    this.lab(s, "A1", 92, y - D1 / 2 - 26, -50, -50);
    this.lab(s, "v1", 205, y - 44);
    this.lab(s, "P1", 200, y - D1 / 2 - 52);
    this.lab(s, "d2", 560, y + D2 / 2 + 24);
    this.lab(s, "r2", 560, y + D2 / 2 + 24);
    this.lab(s, "A2", 600, y - D2 / 2 - 24);
    this.lab(s, "v2", 560, y - 22);
    this.lab(s, "P2", 470, y - D2 / 2 - 52);
    this.lab(s, "ratio", 360, 330);
    this.end();
  }
}

// ---------------------------------------------------------------- StokesBall
class StokesBall extends FigBase {
  constructor(host, P) { super(host, P, 600, 440); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const x0 = 80, x1 = 330, cx = 205, cy = 220;
    this.liquid(x0, 60, x1 - x0, 350, this.q("rho_fluid") ? "var(--c)" : OIL, .35);
    if (this.q("rho_fluid")) this.g.lastChild.setAttribute("class", this.cls("rho_fluid"));
    this.walls([[x0, 40], [x0, 410], [x1, 410], [x1, 40]]);
    sv("circle", { cx, cy, r: 26, class: this.cls("rho_ball") || this.cls("radius"), fill: this.q("rho_ball") ? "var(--c)" : "var(--f-ball, #c0c6cf)" }, this.g);
    if (this.on(s, "radius")) this.dim(cx, cy, cx + 26, cy, this.cls("radius"));
    if (this.on(s, "v")) this.arrow(cx - 70, cy - 40, cx - 70, cy + 50, this.cls("v"), 5, 12);
    if (this.on(s, "weight")) this.arrow(cx, cy + 30, cx, cy + 120, this.cls("weight"), 6, 14);
    if (this.on(s, "buoyancy")) this.arrow(cx + 12, cy - 30, cx + 12, cy - 100, this.cls("buoyancy"), 5, 12);
    if (this.on(s, "drag")) this.arrow(cx - 12, cy - 30, cx - 12, cy - 120, this.cls("drag"), 5, 12);
    if (this.on(s, "g")) this.arrow(520, 300, 520, 380, this.cls("g"), 4, 11);
    this.lab(s, "radius", cx + 40, cy + 2, 0, -50);
    this.lab(s, "v", cx - 82, cy, -100, -50);
    this.lab(s, "rho_ball", x1 + 20, cy, 0, -50);
    this.lab(s, "rho_fluid", x1 + 20, 110, 0, -50);
    this.lab(s, "eta", x1 + 20, 160, 0, -50);
    this.lab(s, "weight", cx + 14, cy + 112, 0, -50);
    this.lab(s, "buoyancy", cx + 24, cy - 96, 0, -50);
    this.lab(s, "drag", cx - 24, cy - 116, -100, -50);
    this.lab(s, "g", 532, 340, 0, -50);
    if (this.on(s, "eta")) {}
    this.end();
  }
}

// ---------------------------------------------------------------- ViscousPlate
class ViscousPlate extends FigBase {
  constructor(host, P) { super(host, P, 700, 400); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const ty = 240;
    sv("rect", { x: 40, y: ty, width: 480, height: 18, fill: "var(--f-solid, #3a4256)", stroke: WALL, "stroke-width": 2 }, this.g);
    sv("rect", { x: 120, y: ty - 16, width: 300, height: 16, class: this.cls("eta"), fill: this.q("eta") ? "var(--c)" : OIL, opacity: .55 }, this.g);
    sv("rect", { x: 140, y: ty - 76, width: 260, height: 60, rx: 6, fill: "var(--f-plate, #8d96a8)", stroke: WALL, "stroke-width": 2 }, this.g);
    if (this.on(s, "area")) sv("rect", { x: 140, y: ty - 22, width: 260, height: 6, class: this.cls("area"), fill: "var(--c)" }, this.g);
    sv("line", { x1: 400, y1: ty - 46, x2: 540, y2: ty - 46, stroke: INK, "stroke-width": 2 }, this.g);
    sv("circle", { cx: 548, cy: ty - 32, r: 16, fill: "none", stroke: WALL, "stroke-width": 3 }, this.g);
    sv("line", { x1: 564, y1: ty - 32, x2: 564, y2: ty + 70, stroke: INK, "stroke-width": 2 }, this.g);
    const hm = sv("g", { class: this.cls("m_hang") }, this.g);
    sv("rect", { x: 544, y: ty + 70, width: 40, height: 40, rx: 4, fill: this.q("m_hang") ? "var(--c)" : "#ef476f" }, hm);
    if (this.on(s, "thickness")) this.dim(110, ty, 110, ty - 16, this.cls("thickness"));
    if (this.on(s, "v")) this.arrow(200, ty - 104, 330, ty - 104, this.cls("v"), 5, 12);
    if (this.on(s, "force")) this.arrow(420, ty - 46, 490, ty - 46, this.cls("force"), 5, 12);
    if (this.on(s, "g")) this.arrow(640, ty + 40, 640, ty + 120, this.cls("g"), 4, 11);
    this.lab(s, "area", 270, ty - 46);
    this.lab(s, "thickness", 98, ty - 8, -100, -50);
    this.lab(s, "v", 265, ty - 128);
    this.lab(s, "m_hang", 596, ty + 90, 0, -50);
    this.lab(s, "force", 455, ty - 70);
    this.lab(s, "eta", 270, ty + 36);
    this.lab(s, "g", 652, ty + 80, 0, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- Capillary
class Capillary extends FigBase {
  constructor(host, P) { super(host, P, 600, 440); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const ys = 330, cx = 220, w = 30, rise = 170;
    this.liquid(70, ys, 300, 80, this.q("rho") ? "var(--c)" : WATER, .45);
    if (this.q("rho")) this.g.lastChild.setAttribute("class", this.cls("rho"));
    this.walls([[70, 290], [70, 410], [370, 410], [370, 290]]);
    sv("rect", { x: cx - w / 2 + 2, y: ys - rise, width: w - 4, height: rise + 50, fill: WATER, opacity: .6 }, this.g);
    sv("path", { d: `M${cx - w / 2 + 2},${ys - rise} Q${cx},${ys - rise + 12} ${cx + w / 2 - 2},${ys - rise}`, fill: "none", stroke: WATERE, "stroke-width": 3 }, this.g);
    sv("line", { x1: cx - w / 2, y1: 40, x2: cx - w / 2, y2: ys + 50, stroke: WALL, "stroke-width": 3 }, this.g);
    sv("line", { x1: cx + w / 2, y1: 40, x2: cx + w / 2, y2: ys + 50, stroke: WALL, "stroke-width": 3 }, this.g);
    this.dashed(70, ys, 400, ys, INK, .4);
    if (this.on(s, "height")) this.dim(cx + w / 2 + 24, ys, cx + w / 2 + 24, ys - rise, this.cls("height"));
    if (this.on(s, "radius")) this.dim(cx, 70, cx + w / 2, 70, this.cls("radius"));
    if (this.on(s, "T")) { this.arrow(cx - w / 2 + 2, ys - rise, cx - w / 2 - 30, ys - rise - 46, this.cls("T"), 3, 9); this.arrow(cx + w / 2 - 2, ys - rise, cx + w / 2 + 30, ys - rise - 46, this.cls("T"), 3, 9); }
    if (this.on(s, "g")) this.arrow(520, 300, 520, 380, this.cls("g"), 4, 11);
    this.lab(s, "height", cx + w / 2 + 36, ys - rise / 2, 0, -50);
    this.lab(s, "radius", cx + w / 2 + 10, 70, 0, -50);
    this.lab(s, "T", cx + w / 2 + 36, ys - rise - 50, 0, -50);
    this.lab(s, "angle", cx - w / 2 - 36, ys - rise - 20, -100, -50);
    this.lab(s, "rho", 300, 380);
    this.lab(s, "g", 532, 340, 0, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- Drops
class Drops extends FigBase {
  constructor(host, P) { super(host, P, 640, 380); }
  defaults() { return { merge: 0 }; }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const m = s.merge || 0, two = !!this.q("r2");
    const ra = 40, rb = two ? 56 : 0, R = two ? Math.cbrt(ra ** 3 + rb ** 3) : ra;
    const cy = 190;
    const op1 = 1 - m * .75;
    sv("circle", { cx: 130, cy, r: ra, class: this.cls("r1"), fill: "var(--f-ball, #c0c6cf)", opacity: op1 }, this.g);
    if (two) sv("circle", { cx: 270, cy, r: rb, class: this.cls("r2"), fill: "var(--f-ball, #c0c6cf)", opacity: op1 }, this.g);
    if (this.on(s, "r1")) this.dim(130, cy, 130 + ra, cy, this.cls("r1"));
    if (two && this.on(s, "r2")) this.dim(270, cy, 270 + rb, cy, this.cls("r2"));
    if (m > 0) {
      this.arrow(345, cy, 395, cy, "", 4, 11, MUTE);
      sv("circle", { cx: 490, cy, r: R, class: this.cls("R"), fill: "var(--f-ball, #c0c6cf)", opacity: Math.min(1, m) }, this.g);
      if (this.on(s, "R")) this.dim(490, cy, 490 + R, cy, this.cls("R"));
    }
    if (this.on(s, "T")) for (const a of [0.6, 2.4]) this.arrow(130 + ra * Math.cos(a) * 1.0, cy - ra * Math.sin(a), 130 + (ra + 30) * Math.cos(a), cy - (ra + 30) * Math.sin(a), this.cls("T"), 3, 8);
    this.lab(s, "r1", 130, cy + ra + 26);
    this.lab(s, "r2", 270, cy + rb + 26);
    this.lab(s, "R", 490, cy + R + 26);
    this.lab(s, "T", 130, cy - ra - 50);
    this.lab(s, "dA", 320, 60);
    this.lab(s, "E", 320, 330);
    this.lab(s, "P_excess", 490, cy - R - 30);
    this.end();
  }
}

// ---------------------------------------------------------------- TubeBubble
class TubeBubble extends FigBase {
  constructor(host, P) { super(host, P, 640, 440); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const ys = 120, tx = 220, w = 26, yend = 300;
    this.liquid(80, ys, 330, 290, this.q("rho") ? "var(--c)" : WATER, .45);
    if (this.q("rho")) this.g.lastChild.setAttribute("class", this.cls("rho"));
    this.walls([[80, 80], [80, 410], [410, 410], [410, 80]]);
    sv("rect", { x: tx - w / 2, y: 40, width: w, height: yend - 40, fill: "var(--f-hole, #0e1016)", stroke: WALL, "stroke-width": 3 }, this.g);
    sv("path", { d: `M${tx - w / 2},${yend} A${w / 2 + 4},${w / 2 + 4} 0 0 0 ${tx + w / 2},${yend}`, class: this.cls("radius"), fill: "var(--f-light, #dfe6ef)", opacity: .9, stroke: this.q("radius") ? "var(--c)" : WALL, "stroke-width": 2.5 }, this.g);
    if (this.on(s, "P_atm")) for (const x of [140, 330]) this.arrow(x, 60, x, ys - 6, this.cls("P_atm"), 4, 10);
    if (this.on(s, "depth")) this.dim(tx + 70, ys, tx + 70, yend, this.cls("depth"));
    if (this.on(s, "P_in")) this.arrow(tx, 50, tx, yend - 20, this.cls("P_in"), 4, 10);
    if (this.on(s, "P_out")) for (const dx of [-1, 1]) this.arrow(tx + dx * 76, yend + 26, tx + dx * 26, yend + 10, this.cls("P_out"), 3.5, 9);
    if (this.on(s, "g")) this.arrow(560, 300, 560, 380, this.cls("g"), 4, 11);
    this.lab(s, "P_atm", 430, 60, 0, -50);
    this.lab(s, "depth", tx + 82, (ys + yend) / 2, 0, -50);
    this.lab(s, "radius", tx + 24, yend + 40, 0, -50);
    this.lab(s, "P_in", tx - 18, 66, -100, 0);
    this.lab(s, "P_out", tx - 90, yend + 46, -50, -50);
    this.lab(s, "P_excess", tx, yend + 90);
    this.lab(s, "T", 430, 230, 0, -50);
    this.lab(s, "rho", 300, 380);
    this.lab(s, "g", 572, 340, 0, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- FloatingBlock
class FloatingBlock extends FigBase {
  constructor(host, P) { super(host, P, 600, 420); }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const ys = 200, bx = 190, bw = 180, bh = 180, sub = 0.9 * bh;
    this.liquid(60, ys, 460, 190, this.q("rho_fluid") ? "var(--c)" : WATER, .4);
    if (this.q("rho_fluid")) this.g.lastChild.setAttribute("class", this.cls("rho_fluid"));
    this.walls([[60, 150], [60, 390], [520, 390], [520, 150]]);
    const top = ys + sub - bh;
    sv("rect", { x: bx, y: top, width: bw, height: bh, class: this.cls("rho_body"), fill: this.q("rho_body") ? "var(--c)" : "var(--f-light, #dfe6ef)", opacity: .75, stroke: WALL, "stroke-width": 2 }, this.g);
    sv("line", { x1: 60, y1: ys, x2: 520, y2: ys, stroke: WATERE, "stroke-width": 3 }, this.g);
    if (this.on(s, "fraction") || this.on(s, "V_sub")) {
      const sl = this.on(s, "fraction") ? "fraction" : "V_sub";
      sv("rect", { x: bx + 4, y: ys, width: bw - 8, height: sub - 4, class: this.cls(sl), fill: "var(--c)", opacity: .35 }, this.g);
      this.dim(bx + bw + 24, ys, bx + bw + 24, ys + sub, this.cls(sl));
    }
    this.lab(s, "rho_body", bx + bw / 2, top + 28);
    this.lab(s, "rho_fluid", 120, 340, 0, -50);
    this.lab(s, "fraction", bx + bw + 36, ys + sub / 2, 0, -50);
    this.lab(s, "V_sub", bx + bw + 36, ys + sub / 2 + (this.on(s, "fraction") ? 34 : 0), 0, -50);
    this.lab(s, "V", bx - 14, top + 20, -100, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- Wing
class Wing extends FigBase {
  constructor(host, P) { super(host, P, 760, 400); this.t0 = performance.now();  this.animated = true; }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const Pf = [], N = 50;
    for (let i = 0; i <= N; i++) { const t = i / N; Pf.push([220 + 380 * t, 200 - 44 * Math.sin(Math.PI * Math.pow(t, .7)) - 6 * t]); }
    for (let i = N; i >= 0; i--) { const t = i / N; Pf.push([220 + 380 * t, 200 + 12 * Math.sin(Math.PI * Math.pow(t, .8)) - 6 * t]); }
    const tt = (performance.now() - this.t0) / 1000;
    for (const [y0, sp, up] of [[90, 1.6, 1], [125, 1.6, 1], [280, 1, 0], [320, 1, 0]]) {
      for (let i = 0; i < 10; i++) {
        const u = (i / 10 + tt * .06 * sp) % 1, x = 30 + 700 * u, b = Math.exp(-(((x - 410) / 180) ** 2));
        sv("circle", { cx: x, cy: y0 + (up ? 38 * b : -6 * b), r: 3, fill: "var(--f-dot, #fff3bf)", opacity: .75 }, this.g);
      }
    }
    const wing = sv("polygon", { points: P2(Pf), class: this.cls("area"), fill: this.q("area") ? "var(--c)" : "var(--f-solid, #3a4256)", "fill-opacity": this.q("area") ? .45 : 1, stroke: WALL, "stroke-width": 3 }, this.g);
    if (this.on(s, "dP")) for (const x of [320, 420, 520]) this.arrow(x, 300, x, 220, this.cls("dP"), 4, 11);
    if (this.on(s, "weight")) this.arrow(680, 150, 680, 330, this.cls("weight"), 6, 15);
    if (this.on(s, "v")) this.arrow(40, 200, 170, 200, this.cls("v"), 5, 12);
    if (this.on(s, "mass")) sv("circle", { cx: 400, cy: 186, r: 8, class: this.cls("mass"), fill: "var(--c)" }, this.g);
    this.lab(s, "v", 105, 172);
    this.lab(s, "area", 400, 238);
    this.lab(s, "mass", 400, 160);
    this.lab(s, "dP", 540, 290, 0, -50);
    this.lab(s, "weight", 692, 240, 0, -50);
    this.lab(s, "frac", 400, 50);
    this.end();
  }
}

// ---------------------------------------------------------------- Wave
class Wave extends FigBase {
  constructor(host, P) { super(host, P, 720, 340); this.t0 = performance.now();  this.animated = true; }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const y = 170, A = 70, lam = 220, tt = (performance.now() - this.t0) / 1000;
    const pts = []; for (let x = 40; x <= 680; x += 4) pts.push([x, y - A * Math.sin(2 * Math.PI * (x - 40) / lam - tt * 1.2)]);
    sv("polyline", { points: P2(pts), fill: "none", class: this.cls("lam") || this.cls("nu"), stroke: this.q("lam") ? "var(--c)" : "#ffd166", "stroke-width": 4 }, this.g);
    sv("line", { x1: 30, y1: y, x2: 690, y2: y, stroke: MUTE, "stroke-width": 1.5 }, this.g);
    if (this.on(s, "lam")) this.dim(95, y - A - 26, 95 + lam, y - A - 26, this.cls("lam"));
    if (this.on(s, "c")) this.arrow(480, y + A + 40, 640, y + A + 40, this.cls("c"), 5, 12);
    this.lab(s, "lam", 95 + lam / 2, y - A - 52);
    this.lab(s, "c", 560, y + A + 64);
    this.lab(s, "nu", 200, y + A + 52);
    this.lab(s, "wavenumber", 560, 34);
    this.end();
  }
}

// ---------------------------------------------------------------- Photons
class Photons extends FigBase {
  constructor(host, P) { super(host, P, 720, 400); this.t0 = performance.now();  this.animated = true; }
  defaults() { return { metal: 0 }; }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const tt = (performance.now() - this.t0) / 1000;
    const src = sv("g", { class: this.cls("power") }, this.g);
    sv("circle", { cx: 110, cy: 190, r: 48, fill: this.q("power") ? "var(--c)" : "#ffd166", opacity: .9 }, src);
    sv("rect", { x: 92, y: 236, width: 36, height: 30, fill: WALL }, this.g);
    const cls = this.cls("E") || this.cls("nu") || this.cls("lam");
    for (let i = 0; i < 4; i++) {
      const u = (i / 4 + tt * .25) % 1, x0 = 170 + 330 * u, y0 = 120 + i * 45;
      const pts = []; for (let k = 0; k <= 24; k++) pts.push([x0 + k * 2.4, y0 + 7 * Math.sin(k * 1.1)]);
      sv("polyline", { points: P2(pts), fill: "none", class: cls, stroke: cls ? "var(--c)" : "#ffd166", "stroke-width": 3 }, this.g);
    }
    if (s.metal) {
      sv("rect", { x: 560, y: 70, width: 40, height: 260, class: this.cls("W0"), fill: this.q("W0") ? "var(--c)" : "var(--f-plate, #8d96a8)", opacity: .85 }, this.g);
      if (this.on(s, "KE")) this.arrow(540, 230, 470, 300, this.cls("KE"), 4, 11);
      sv("circle", { cx: 548, cy: 222, r: 7, fill: "#58c4dd" }, this.g);
    }
    this.lab(s, "power", 110, 296);
    this.lab(s, "nu", 330, 60);
    this.lab(s, "lam", 330, 360);
    this.lab(s, "E", 330, 96);
    this.lab(s, "N", 110, 330);
    this.lab(s, "E_mol", 330, 330);
    this.lab(s, "W0", 610, 340, 0, -50);
    this.lab(s, "KE", 460, 320, -50, -50);
    this.lab(s, "lam0", 640, 40, -50, -50);
    this.lab(s, "nu0", 640, 40, -50, -50);
    this.end();
  }
}

// ---------------------------------------------------------------- MovingBall
class MovingBall extends FigBase {
  constructor(host, P) { super(host, P, 720, 320); this.t0 = performance.now();  this.animated = true; }
  draw(s) {
    this.begin();
    if (!s.show) return this.end();
    const tt = (performance.now() - this.t0) / 1000, y = 170, x = 200;     // the ball stays put: labels must not chase it
    if (this.on(s, "dx")) sv("rect", { x: x - 90, y: y - 60, width: 180, height: 120, class: this.cls("dx"), fill: "var(--c)", opacity: .18 }, this.g);
    sv("circle", { cx: x, cy: y, r: 36, class: this.cls("m"), fill: this.q("m") ? "var(--c)" : "#ef476f" }, this.g);
    if (this.on(s, "v")) this.arrow(x + 44, y, x + 180, y, this.cls("v"), 6, 14);
    if (this.on(s, "lam")) { const pts = []; for (let k = 0; k <= 120; k++) pts.push([x + 200 + k * 2.2, y + 14 * Math.sin(k * .35 - tt * 3)]); sv("polyline", { points: P2(pts), fill: "none", class: this.cls("lam"), stroke: "var(--c)", "stroke-width": 3 }, this.g); this.dim(x + 200, y - 40, x + 200 + 2 * Math.PI / .35 * 2.2, y - 40, this.cls("lam")); }
    if (this.on(s, "dx")) this.dim(x - 90, y + 76, x + 90, y + 76, this.cls("dx"));
    this.lab(s, "m", x, y - 58);
    this.lab(s, "v", x + 112, y - 24);
    this.lab(s, "p", x + 112, y + 32);
    this.lab(s, "lam", x + 260, y - 64);
    this.lab(s, "dv", x + 112, y + 64);
    this.lab(s, "dx", x, y + 100);
    this.end();
  }
}

const FIGS = { Cylinder, HydraulicLift, DepthPressure, ForceOnArea, SyringePair, Pipe, StokesBall, ViscousPlate, Capillary, Drops, TubeBubble, FloatingBlock, Wing, Wave, Photons, MovingBall };
