// Live figures for the lesson player. Each figure is drawn from its STATE (plain numbers) every frame, so a change
// of one value moves every linked part by the physics rule, and labels (KaTeX, in an HTML layer) follow their anchors.
// A figure: constructor(host) builds the SVG; draw(state) redraws; defaults() gives the starting state;
// labels(state) -> [{id, tex, x, y, dx, dy, color, show}] in SVG units.
"use strict";

const SVGNS = "http://www.w3.org/2000/svg";
const COL = { wall: "#d0d4da", water: "#2b6cb0", waterEdge: "#63b3ed", oil: "#b7862b", force: "#ff8c42", press: "#f06595",
  yellow: "#ffd166", green: "#83c167", blue: "#58c4dd", muted: "#8a8f98", ink: "#e8e8e8", violet: "#c9b6ff", dot: "#fff3bf", bg: "#0f1117" };

function el(tag, attrs, parent) {
  const e = document.createElementNS(SVGNS, tag);
  for (const k in attrs) e.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(e);
  return e;
}
const pts = (a) => a.map((p) => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
const lerp = (a, b, t) => a + (b - a) * t;
const smooth = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : t * t * (3 - 2 * t));

function arrowPath(x1, y1, x2, y2, head = 12) {
  const a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1);
  const h = Math.min(head, L * 0.45);
  const bx = x2 - h * Math.cos(a), by = y2 - h * Math.sin(a);
  return { line: `M${x1},${y1} L${bx},${by}`, head: pts([[x2, y2], [bx + (h * 0.55) * Math.sin(a), by - (h * 0.55) * Math.cos(a)], [bx - (h * 0.55) * Math.sin(a), by + (h * 0.55) * Math.cos(a)]]) };
}

class Figure {
  constructor(host, w, h) {
    this.w = w; this.h = h;
    host.innerHTML = "";
    host.style.aspectRatio = `${w} / ${h}`;
    this.svg = el("svg", { viewBox: `0 0 ${w} ${h}`, class: "fig-svg", role: "img" }, host);
    this.layer = document.createElement("div");
    this.layer.className = "fig-labels";
    host.appendChild(this.layer);
    this.g = el("g", {}, this.svg);
    this.labelEls = {};
  }
  clear() { this.g.innerHTML = ""; }
  arrow(x1, y1, x2, y2, color, width = 5, head = 14, op = 1) {
    if (Math.hypot(x2 - x1, y2 - y1) < 2) return;
    const a = arrowPath(x1, y1, x2, y2, head);
    el("path", { d: a.line, stroke: color, "stroke-width": width, fill: "none", opacity: op, "stroke-linecap": "round" }, this.g);
    el("polygon", { points: a.head, fill: color, opacity: op }, this.g);
  }
  dim(x1, y1, x2, y2, color, op = 1) {          // double-headed dimension arrow
    if (Math.hypot(x2 - x1, y2 - y1) < 6) return;
    const a = arrowPath(x1, y1, x2, y2, 9), b = arrowPath(x2, y2, x1, y1, 9);
    el("path", { d: `M${x1},${y1} L${x2},${y2}`, stroke: color, "stroke-width": 2, fill: "none", opacity: op }, this.g);
    el("polygon", { points: a.head, fill: color, opacity: op }, this.g);
    el("polygon", { points: b.head, fill: color, opacity: op }, this.g);
  }
  dashed(x1, y1, x2, y2, color = "#ffffff", op = 0.6) {
    el("line", { x1, y1, x2, y2, stroke: color, "stroke-width": 2, "stroke-dasharray": "7 6", opacity: op }, this.g);
  }
  // labels: HTML + KaTeX, positioned in % of the figure, created once and moved every frame
  placeLabels(list) {
    const seen = new Set();
    for (const L of list) {
      seen.add(L.id);
      let e = this.labelEls[L.id];
      if (!e) {
        e = document.createElement("div");
        e.className = "fig-label";
        this.layer.appendChild(e);
        this.labelEls[L.id] = e;
      }
      const content = L.text !== undefined ? "t:" + L.text : "m:" + L.tex;
      if (e.dataset.c !== content) {           // (re)render only when the label's text changes (live values in Explore)
        e.dataset.c = content;
        if (L.text !== undefined) e.textContent = L.text; else katex.render(L.tex, e, { throwOnError: false });
      }
      e.style.left = (100 * L.x / this.w) + "%";
      e.style.top = (100 * L.y / this.h) + "%";
      e.style.color = L.color || COL.ink;
      e.style.transform = `translate(${L.ax === undefined ? -50 : L.ax}%, ${L.ay === undefined ? -50 : L.ay}%)`;
      e.style.opacity = L.op === undefined ? 1 : L.op;
      e.classList.toggle("small", !!L.small);
    }
    for (const id in this.labelEls) if (!seen.has(id)) this.labelEls[id].style.opacity = 0;
  }
}

// ------------------------------------------------------------------ Bernoulli pipe (NCERT Fig 9.9)
// A pipe that narrows and rises. Fluid element B..D moves in time dt to C..E: BC = v1 dt, DE = v2 dt, and
// A1 v1 = A2 v2 (continuity) because the drawn areas follow the diameters squared.
class BernoulliPipe extends Figure {
  constructor(host) { super(host, 820, 520); this.flowT = 0; }
  defaults() {
    return { pipe: 1, labels1: 0, labels2: 0, element: 0, t: 0, slabs: 0, mid: 0, forces: 0, heights: 0, flow: 0,
             ratio: 0.62, rise: 160, v1: 2.0, bars: 0, explore: 0 };
  }
  geom(s) {
    const D1 = 130, D2 = D1 * s.ratio, x0 = 30, x1 = 790, xa = 330, xb = 500;
    const y1 = 330, y2 = 330 - s.rise;
    const k = (x) => smooth((x - xa) / (xb - xa));
    return { D1, D2, x0, x1, xa, xb, yc: (x) => lerp(y1, y2, k(x)), d: (x) => lerp(D1, D2, k(x)), y1, y2, ground: 470 };
  }
  draw(s, dt = 0) {
    this.clear();
    const G = this.geom(s);
    const xs = []; for (let x = G.x0; x <= G.x1; x += 6) xs.push(x);
    const top = xs.map((x) => [x, G.yc(x) - G.d(x) / 2]), bot = xs.map((x) => [x, G.yc(x) + G.d(x) / 2]);
    el("line", { x1: 10, y1: G.ground, x2: 810, y2: G.ground, stroke: COL.muted, "stroke-width": 2 }, this.g);
    el("polygon", { points: pts(top.concat(bot.slice().reverse())), fill: COL.water, opacity: 0.35 * s.pipe }, this.g);
    // the fluid element and its slabs
    const ratio2 = (G.D1 / G.D2) ** 2;                 // v2 / v1 (continuity)
    const B = 150, D = 560, BC = 46 * s.t, DE = 46 * ratio2 * s.t;
    const band = (xl, xr, fill, op, stroke) => {
      if (xr - xl < 0.5) return;
      const xx = []; for (let x = xl; x <= xr; x += 3) xx.push(x); xx.push(xr);
      el("polygon", { points: pts(xx.map((x) => [x, G.yc(x) - G.d(x) / 2]).concat(xx.slice().reverse().map((x) => [x, G.yc(x) + G.d(x) / 2]))),
        fill, opacity: op, stroke: stroke || "none", "stroke-width": stroke ? 2 : 0 }, this.g);
    };
    if (s.element > 0) {
      band(B + BC, D + DE, "#4f8fe0", 0.55 * s.element);
      if (s.slabs > 0) {
        band(B, B + BC, COL.yellow, 0.7 * s.slabs, COL.yellow);
        band(D, D + DE, COL.yellow, 0.7 * s.slabs, COL.yellow);
      }
      if (s.mid > 0) band(B + BC, D, "#9aa3b2", 0.35 * s.mid);
      const face = (x, c, w = 3) => el("line", { x1: x, y1: G.yc(x) - G.d(x) / 2, x2: x, y2: G.yc(x) + G.d(x) / 2, stroke: c, "stroke-width": w, opacity: s.element }, this.g);
      face(B + BC, "#ffffff"); face(D + DE, "#ffffff");
      if (s.t > 0.02) { this.dashedFace(G, B, s.element); this.dashedFace(G, D, s.element); }
    }
    // flow dots: speed v1 (D1/d)^2 at each x
    if (s.flow > 0) {
      this.flowT += dt;
      const rows = [-0.3, 0, 0.3];
      for (const f of rows) {
        for (let i = 0; i < 14; i++) {
          // travel time along the pipe: integrate dx / v(x); use phase in "volume" space: dots evenly spaced in volume
          const u = ((i / 14) + this.flowT * 0.05 * s.v1) % 1;
          const x = this.xAtVolume(G, u);
          el("circle", { cx: x, cy: G.yc(x) + f * G.d(x), r: 3.2, fill: COL.dot, opacity: 0.85 * s.flow }, this.g);
        }
      }
    }
    el("polyline", { points: pts(top), fill: "none", stroke: COL.wall, "stroke-width": 4 }, this.g);
    el("polyline", { points: pts(bot), fill: "none", stroke: COL.wall, "stroke-width": 4 }, this.g);
    if (s.forces > 0) {
      const xB = B + BC, xD = D + DE;
      this.arrow(xB - 95, G.yc(xB), xB - 4, G.yc(xB), COL.force, 6, 16, s.forces);
      this.arrow(xD + 95, G.yc(xD), xD + 4, G.yc(xD), COL.force, 6, 16, s.forces);
    }
    if (s.heights > 0) {
      this.dim(70, G.ground, 70, G.y1, COL.blue, s.heights);
      this.dim(745, G.ground, 745, G.y2, COL.blue, s.heights);
      this.dashed(55, G.y1, 120, G.y1, COL.blue, 0.5 * s.heights);
      this.dashed(700, G.y2, 760, G.y2, COL.blue, 0.5 * s.heights);
    }
    this.s = s; this.G = G; this.BC = BC; this.DE = DE; this.B = B; this.Dx = D;
  }
  dashedFace(G, x, op) { this.dashed(x, G.yc(x) - G.d(x) / 2 - 10, x, G.yc(x) + G.d(x) / 2 + 10, "#ffffff", 0.55 * op); }
  xAtVolume(G, u) {
    if (!this._vt || this._vt.r !== G.D2 || this._vt.rise !== G.y2) {
      const xs = [], cum = [0];
      for (let x = G.x0; x <= G.x1; x += 4) xs.push(x);
      for (let i = 1; i < xs.length; i++) cum.push(cum[i - 1] + 4 * (G.d(xs[i]) ** 2));
      this._vt = { xs, cum, r: G.D2, rise: G.y2 };
    }
    const { xs, cum } = this._vt, V = u * cum[cum.length - 1];
    let i = 1; while (i < cum.length - 1 && cum[i] < V) i++;
    return lerp(xs[i - 1], xs[i], (V - cum[i - 1]) / (cum[i] - cum[i - 1]));
  }
  labels(s) {
    const G = this.G, L = [], B = this.B, D = this.Dx;
    const top = (x) => G.yc(x) - G.d(x) / 2;
    // lanes (no two labels share one): region 1 - A1 low inside, v1 low inside further right, P1 above the wall;
    // region 2 - P2 and A2 above the wall, v2 below it, right of the slab labels
    if (s.labels1 > 0) {
      L.push({ id: "A1", tex: "A_1", x: 95, y: G.y1 + 34, color: COL.blue, op: s.labels1 });
      L.push({ id: "v1", tex: "v_1 \\rightarrow", x: 265, y: G.y1 + 34, color: COL.green, op: s.labels1 });
      L.push({ id: "P1", tex: "P_1", x: 265, y: top(265) - 22, color: COL.press, op: s.labels1 });
    }
    if (s.labels2 > 0) {
      L.push({ id: "A2", tex: "A_2", x: 762, y: top(762) - 22, color: COL.blue, op: s.labels2 });
      L.push({ id: "v2", tex: "v_2 \\rightarrow", x: 528, y: G.y2 + G.D2 / 2 + 24, color: COL.green, op: s.labels2 });
      L.push({ id: "P2", tex: "P_2", x: 715, y: top(715) - 22, color: COL.press, op: s.labels2 });
    }
    if (s.heights > 0) {
      L.push({ id: "h1", tex: "h_1", x: 52, y: (G.ground + G.y1) / 2, color: COL.blue, op: s.heights, ax: -100 });
      L.push({ id: "h2", tex: "h_2", x: 765, y: (G.ground + G.y2) / 2, color: COL.blue, op: s.heights, ax: 0 });
    }
    if (s.element > 0) {
      const ptB = (x, name, dy = -16) => L.push({ id: "pt" + name, tex: "\\mathrm{" + name + "}", x, y: top(x) + dy, color: COL.ink, op: s.element, small: 1 });
      ptB(B, "B"); ptB(D, "D");
      if (s.t > 0.3) { ptB(B + this.BC, "C", -16); ptB(D + this.DE, "E", -16); }
      if (s.slabs > 0 && s.t > 0.5) {
        L.push({ id: "dV1", tex: "\\Delta V", x: B + this.BC / 2, y: G.yc(B) + G.d(B) / 2 + 22, color: COL.yellow, op: s.slabs });
        L.push({ id: "dV2", tex: "\\Delta V", x: D + this.DE / 2, y: G.yc(D + this.DE / 2) + G.d(D) / 2 + 20, color: COL.yellow, op: s.slabs });
        L.push({ id: "bc", tex: "v_1\\Delta t", x: B + this.BC / 2, y: top(B) - 58, color: COL.yellow, op: s.slabs, small: 1 });
        L.push({ id: "de", tex: "v_2\\Delta t", x: D + this.DE / 2, y: top(D + this.DE / 2) - 58, color: COL.yellow, op: s.slabs, small: 1 });
      }
      if (s.mid > 0) L.push({ id: "same", text: "unchanged", x: 262, y: G.y1 - 12, color: COL.ink, op: s.mid, small: 1 });
    }
    if (s.forces > 0) {
      const xB = B + this.BC, xD = D + this.DE;
      L.push({ id: "F1", tex: "P_1A_1", x: xB - 52, y: G.yc(xB) - 24, color: COL.force, op: s.forces });
      L.push({ id: "F2", tex: "P_2A_2", x: xD + 50, y: G.yc(xD) + 20, color: COL.force, op: s.forces });
    }
    return L;
  }
  // explore: pressures from Bernoulli (water, P1 = 2.0e5 Pa); returns numbers for the readout
  physics(s) {
    const rho = 1000, g = 9.8, P1 = 2.0e5, h1 = 1.0, h2 = 1.0 + s.rise / 100;     // 100 px = 1 m
    const v2 = s.v1 / (s.ratio ** 2);
    const P2 = P1 + 0.5 * rho * (s.v1 ** 2 - v2 ** 2) + rho * g * (h1 - h2);
    return { rho, g, P1, h1, h2, v1: s.v1, v2, P2, K1: 0.5 * rho * s.v1 ** 2, K2: 0.5 * rho * v2 ** 2, U1: rho * g * h1, U2: rho * g * h2 };
  }
}

// ------------------------------------------------------------------ Torricelli tank (NCERT Fig 9.10)
class TorricelliTank extends Figure {
  constructor(host) { super(host, 820, 500); }
  defaults() { return { tank: 1, jet: 0, hmark: 0, points: 0, press: 0, v2: 0, ball: 0, ballT: 0, depth: 200, dP: 0, explore: 0 }; }
  draw(s) {
    this.clear();
    const ground = 470, bottom = 400, hole = 330, W0 = 70, W1 = 360;
    const surf = hole - s.depth;
    el("line", { x1: 10, y1: ground, x2: 810, y2: ground, stroke: COL.muted, "stroke-width": 2 }, this.g);
    el("rect", { x: W0 + 30, y: bottom, width: 18, height: ground - bottom, fill: COL.wall, opacity: 0.6 }, this.g);
    el("rect", { x: W1 - 48, y: bottom, width: 18, height: ground - bottom, fill: COL.wall, opacity: 0.6 }, this.g);
    el("rect", { x: W0, y: surf, width: W1 - W0, height: bottom - surf, fill: COL.water, opacity: 0.55 }, this.g);
    el("line", { x1: W0, y1: surf, x2: W1, y2: surf, stroke: COL.waterEdge, "stroke-width": 3 }, this.g);
    el("polyline", { points: pts([[W0, 40], [W0, bottom], [W1, bottom], [W1, hole + 7]]), fill: "none", stroke: COL.wall, "stroke-width": 4 }, this.g);
    el("polyline", { points: pts([[W1, hole - 7], [W1, 40]]), fill: "none", stroke: COL.wall, "stroke-width": 4 }, this.g);
    // jet: horizontal launch at v = sqrt(2 g h_eff): drop = x^2 / (4 h_eff) (scale-free), h_eff includes the pressure term
    const heff = s.depth + s.dP;
    if (s.jet > 0 && heff > 1) {
      const yfall = ground - hole, R = 2 * Math.sqrt(heff * yfall);
      const n = 40, P = [];
      for (let i = 0; i <= n; i++) { const x = R * s.jet * i / n; P.push([W1 + x, hole + x * x / (4 * heff)]); }
      el("polyline", { points: pts(P), fill: "none", stroke: COL.waterEdge, "stroke-width": 6, "stroke-linecap": "round" }, this.g);
    }
    if (s.press > 0) for (const x of [130, 215, 300]) this.arrow(x, surf - 70, x, surf - 6, COL.press, 4, 12, s.press);
    if (s.hmark > 0) {
      this.dim(W1 - 25, surf, W1 - 25, hole, COL.yellow, s.hmark);
      this.dashed(W1 - 60, hole, W1 + 5, hole, COL.yellow, 0.6 * s.hmark);
    }
    if (s.points > 0) {
      el("circle", { cx: W1 - 6, cy: hole, r: 6, fill: COL.yellow, opacity: s.points }, this.g);
      el("circle", { cx: 215, cy: surf, r: 6, fill: COL.yellow, opacity: s.points }, this.g);
      this.arrow(W1 + 6, hole - 22, W1 + 80, hole - 22, COL.green, 4, 12, s.points);
    }
    if (s.ball > 0) {             // a stone falling freely through h beside the tank reaches the same speed
      const bx = 560, top = surf, y = top + (hole - top) * s.ballT * s.ballT;
      this.dashed(bx - 40, top, bx + 40, top, COL.muted, 0.5 * s.ball);
      this.dashed(bx - 40, hole, bx + 40, hole, COL.muted, 0.5 * s.ball);
      el("circle", { cx: bx, cy: y, r: 12, fill: "#c0c6cf", opacity: s.ball }, this.g);
      if (s.ballT > 0.98) this.arrow(bx + 24, hole - 50, bx + 24, hole + 20, COL.green, 4, 12, s.ball);
    }
    this.s = s; this.geo = { surf, hole, W0, W1, ground };
  }
  labels(s) {
    const g = this.geo, L = [];
    if (s.press > 0) L.push({ id: "P", tex: "P", x: 345, y: g.surf - 50, color: COL.press, op: s.press, ax: 0 });
    if (s.hmark > 0) L.push({ id: "h", tex: "h", x: g.W1 - 45, y: (g.surf + g.hole) / 2, color: COL.yellow, op: s.hmark });
    if (s.points > 0) {
      L.push({ id: "p1", text: "1: hole, pressure Pₐ", x: g.W1 + 14, y: g.hole + 30, color: COL.yellow, op: s.points, ax: 0, small: 1 });
      L.push({ id: "p2", text: "2: top surface, v₂ ≈ 0", x: 215, y: g.surf + 24, color: COL.yellow, op: s.points, small: 1 });
      L.push({ id: "v1", tex: "v_1", x: g.W1 + 92, y: g.hole - 22, color: COL.green, op: s.points, ax: 0 });
    }
    if (s.ball > 0 && s.ballT > 0.98) L.push({ id: "vb", tex: "v=\\sqrt{2gh}", x: 600, y: g.hole - 10, color: COL.green, op: s.ball, ax: 0 });
    if (s.ball > 0) L.push({ id: "stone", text: "stone falling through h", x: 560, y: g.surf - 24, color: COL.muted, op: s.ball, small: 1 });
    return L;
  }
  physics(s) {
    const g = 9.8, h = s.depth / 100, dP = s.dP / 100 * 1000 * g;           // 100 px = 1 m of water
    return { h, dP, v: Math.sqrt(2 * g * h + 2 * dP / 1000) };
  }
}

// ------------------------------------------------------------------ two syringes (Example 9.5)
class Syringes extends Figure {
  constructor(host) { super(host, 940, 270); }
  defaults() { return { show: 1, x1: 0, shade: 0, dlabels: 0, travel: 0, force: 0, d1: 34, d2: 102, explore: 0 }; }
  draw(s) {
    this.clear();
    const cy = 120, L = 250, xa = 165, xb = 485, fill = 0.7;
    const d1 = s.d1, d2 = s.d2, ratio = (d1 / d2) ** 2;
    const f0L = xa + L * (1 - fill), f0R = xb + L * fill;
    const fL = f0L + s.x1, fR = f0R + s.x1 * ratio;
    el("rect", { x: fL, y: cy - d1 / 2, width: xa + L - fL, height: d1, fill: COL.water, opacity: 0.6 }, this.g);
    el("rect", { x: xb, y: cy - d2 / 2, width: fR - xb, height: d2, fill: COL.water, opacity: 0.6 }, this.g);
    el("line", { x1: xa + L, y1: cy, x2: xb, y2: cy, stroke: COL.waterEdge, "stroke-width": 7 }, this.g);
    if (s.shade > 0 && s.x1 > 1) {
      el("rect", { x: f0L, y: cy - d1 / 2, width: fL - f0L, height: d1, fill: COL.yellow, opacity: 0.55 * s.shade, stroke: COL.yellow, "stroke-width": 1.5 }, this.g);
      el("rect", { x: f0R, y: cy - d2 / 2, width: fR - f0R, height: d2, fill: COL.yellow, opacity: 0.55 * s.shade, stroke: COL.yellow, "stroke-width": 1.5 }, this.g);
    }
    // tracer dots: equal volume per dot, riding with the water
    const segs = [[f0L, xa + L, (d1 / 2) ** 2, d1 / 2], [xa + L, xb, (d1 * 0.22) ** 2, 0], [xb, xb + L - 4, (d2 / 2) ** 2, d2 / 2]];
    const lens = segs.map((q) => q[1] - q[0]), vols = segs.map((q, i) => lens[i] * q[2]);
    const Vtot0 = vols[0] + vols[1] + (f0R - xb) * segs[2][2];
    const shift = (d1 / 2) ** 2 * s.x1;
    const n = 30;
    for (let j = 0; j < n; j++) {
      let V = Vtot0 * (j + 0.5) / n + shift, i = 0;
      while (i < 2 && V > vols[i]) { V -= vols[i]; i++; }
      const x = segs[i][0] + V / segs[i][2];
      if (x < fL - 1 || x > fR + 1) continue;
      const lat = (((j * 0.618034) % 1) * 2 - 1) * 0.78 * segs[i][3];
      el("circle", { cx: x, cy: cy + lat, r: 3.4, fill: COL.dot, opacity: 0.9 }, this.g);
    }
    el("rect", { x: xa, y: cy - d1 / 2, width: L, height: d1, fill: "none", stroke: COL.wall, "stroke-width": 3 }, this.g);
    el("rect", { x: xb, y: cy - d2 / 2, width: L, height: d2, fill: "none", stroke: COL.wall, "stroke-width": 3 }, this.g);
    if (s.x1 > 1) { this.dashed(f0L, cy - d1 / 2 - 14, f0L, cy + d1 / 2 + 14); this.dashed(f0R, cy - d2 / 2 - 14, f0R, cy + d2 / 2 + 14); }
    el("rect", { x: fL - 10, y: cy - d1 / 2 + 2, width: 10, height: d1 - 4, fill: COL.wall }, this.g);
    el("rect", { x: fL - 10 - 100, y: cy - 4, width: 100, height: 8, fill: COL.wall }, this.g);
    el("rect", { x: fR, y: cy - d2 / 2 + 2, width: 10, height: d2 - 4, fill: COL.wall }, this.g);
    el("rect", { x: fR + 10, y: cy - 4, width: 90, height: 8, fill: COL.wall }, this.g);
    if (s.force > 0) {
      this.arrow(fL - 110 - 70, cy, fL - 110 - 4, cy, COL.force, 6, 14, s.force);
      // F2 = (d2/d1)^2 F1 cannot be drawn to scale (9 x): longer than F1, capped, and the label says how much
      this.arrow(fR + 104, cy, fR + 104 + Math.min(150, 70 * Math.sqrt((d2 / d1) ** 2)), cy, COL.green, 6, 14, s.force);
    }
    if (s.travel > 0) {
      this.dim(f0L, cy + d1 / 2 + 30, fL, cy + d1 / 2 + 30, COL.yellow, s.travel);
      this.dim(f0R, cy + d2 / 2 + 22, fR, cy + d2 / 2 + 22, COL.yellow, s.travel);
    }
    this.geo = { cy, xa, xb, L, fL, fR, f0L, f0R, d1, d2 };
  }
  labels(s) {
    const g = this.geo, L = [];
    if (s.dlabels > 0) {
      L.push({ id: "d1", tex: "d_1 = 1.0\\,\\mathrm{cm}", x: g.xa + g.L / 2, y: g.cy - g.d1 / 2 - 22, color: COL.ink, op: s.dlabels });
      L.push({ id: "d2", tex: "d_2 = 3.0\\,\\mathrm{cm}", x: g.xb + g.L / 2, y: g.cy - g.d2 / 2 - 22, color: COL.ink, op: s.dlabels });
    }
    if (s.force > 0) {
      L.push({ id: "F1", tex: "F_1", x: g.fL - 145, y: g.cy - 26, color: COL.force, op: s.force });
      const r = (g.d2 / g.d1) ** 2, rs = Math.abs(r - Math.round(r)) < 0.05 ? Math.round(r).toString() : r.toFixed(1);
      L.push({ id: "F2", tex: `F_2 = ${rs}\\,F_1`, x: g.fR + 100, y: g.cy - 30, color: COL.green, op: s.force, ax: 0 });
    }
    if (s.travel > 0) {
      L.push({ id: "x1", tex: "x_1", x: (g.f0L + g.fL) / 2, y: g.cy + g.d1 / 2 + 50, color: COL.yellow, op: s.travel });
      L.push({ id: "x2", tex: "x_2", x: (g.f0R + g.fR) / 2 + 18, y: g.cy + g.d2 / 2 + 42, color: COL.yellow, op: s.travel, ax: 0 });
    }
    return L;
  }
  physics(s) { const r = (s.d2 / s.d1) ** 2; return { ratio: r, F2: 10 * r, L2: 6 / r }; }
}

// ------------------------------------------------------------------ wing (Example 9.7)
class Wing extends Figure {
  constructor(host) { super(host, 820, 380); this.flowT = 0; }
  defaults() { return { wing: 1, flow: 0, press: 0, forces: 0, speeds: 0, explore: 0, frac: 0.08 }; }
  airfoil() {
    // a simple cambered aerofoil, chord from x 210 to 610, centre line y 190
    const P = [], N = 60;
    for (let i = 0; i <= N; i++) { const t = i / N, x = 210 + 400 * t; P.push([x, 190 - 46 * Math.sin(Math.PI * Math.pow(t, 0.7)) - 6 * t]); }
    for (let i = N; i >= 0; i--) { const t = i / N, x = 210 + 400 * t; P.push([x, 190 + 14 * Math.sin(Math.PI * Math.pow(t, 0.8)) - 6 * t]); }
    return P;
  }
  draw(s, dt = 0) {
    this.clear();
    const P = this.airfoil();
    // streamlines: above the wing they crowd (faster), below they spread (slower)
    const lines = [[-1, 72], [-1, 112], [1, 270], [1, 316]];
    for (const [side, y0] of lines) {
      const pts2 = [];
      for (let x = 20; x <= 800; x += 10) {
        const bump = Math.exp(-(((x - 400) / 190) ** 2));
        pts2.push([x, y0 + (side < 0 ? 40 : 10) * bump * (side < 0 ? 1 : -0.4)]);
      }
      el("polyline", { points: pts(pts2), fill: "none", stroke: COL.waterEdge, "stroke-width": 1.5, opacity: 0.35 * s.flow }, this.g);
      if (s.flow > 0) {
        this.flowT += side < 0 && y0 === 72 ? dt : 0;
        const sp = side < 0 ? 1 + 2.5 * s.frac * 4 : 1;      // exaggerated so the difference is visible
        for (let i = 0; i < 12; i++) {
          const u = ((i / 12) + this.flowT * 0.12 * sp) % 1, x = 20 + 780 * u;
          const bump = Math.exp(-(((x - 400) / 190) ** 2));
          el("circle", { cx: x, cy: y0 + (side < 0 ? 40 : 10) * bump * (side < 0 ? 1 : -0.4), r: 3.2, fill: COL.dot, opacity: 0.85 * s.flow }, this.g);
        }
      }
    }
    el("polygon", { points: pts(P), fill: "#3a4256", stroke: COL.wall, "stroke-width": 3 }, this.g);
    if (s.press > 0) {
      for (const x of [300, 400, 500]) {
        this.arrow(x, 290, x, 212, COL.press, 5, 14, s.press);
        this.arrow(x, 70, x, 132, COL.press, 2.5, 10, 0.6 * s.press);
      }
    }
    if (s.forces > 0) {
      this.arrow(690, 220, 690, 70, COL.green, 7, 18, s.forces);
      this.arrow(730, 160, 730, 310, COL.force, 7, 18, s.forces);
    }
  }
  labels(s) {
    const L = [];
    if (s.speeds > 0) {
      L.push({ id: "v2", tex: "v_2\\ (\\text{faster, lower } P)", x: 400, y: 40, color: COL.green, op: s.speeds });
      L.push({ id: "v1", tex: "v_1\\ (\\text{slower, higher } P)", x: 400, y: 350, color: COL.green, op: s.speeds });
    }
    if (s.press > 0) L.push({ id: "dP", tex: "\\Delta P", x: 560, y: 262, color: COL.press, op: s.press, ax: 0 });
    if (s.forces > 0) {
      L.push({ id: "lift", tex: "\\Delta P\\,A", x: 676, y: 64, color: COL.green, op: s.forces, ax: -100 });
      L.push({ id: "mg", tex: "mg", x: 744, y: 316, color: COL.force, op: s.forces, ax: 0 });
    }
    return L;
  }
}

const FIGURES = { BernoulliPipe, TorricelliTank, Syringes, Wing };
