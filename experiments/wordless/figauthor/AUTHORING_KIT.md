# Writing a figure tool for the wordless solution player

A figure tool is ONE JavaScript class that draws a schematic textbook figure as SVG. It is reused for every question
of its kind: the solving program binds the question's quantities to the tool's SLOTS (named parts), and the player
colours each slot's part in its quantity's colour, writes its label ("r = 8 m", "h = ?") and lights it up together
with the same quantity everywhere on the page. You write the drawing once; it must look like the examples below.

## The contract
- `class <Name> extends FigBase { constructor(host, P) { super(host, P, W, H); } draw(s) { ... } }` with the W, H of
  the brief (SVG user units; the player scales it).
- `draw(s)` starts with `this.begin(); if (!s.show) return this.end();` and ends with `this.end();`.
  `s` is the state: `this.on(s, slot)` is true when that slot is bound and shown.
- Draw with `sv(tag, attrs, this.g)` (SVG elements), and the helpers of FigBase: `this.arrow(x1, y1, x2, y2, cls, width,
  head, color)`, `this.dim(x1, y1, x2, y2, cls)` (a dimension line with two arrow heads), `this.dashed(x1, y1, x2, y2,
  color, opacity)`, `this.liquid(x, y, w, h, color, opacity)`, `this.walls(points, width)`. `P2(points)` makes an
  SVG points string. `this.num(s, slot)` is the number a slot shows, or null while unknown (use it only when the
  geometry must follow a value, e.g. which energy level).
- A slot's part: draw it when `this.on(s, slot)`, with `class: this.cls(slot)` and `"var(--c)"` as its stroke or fill
  (that is its quantity's colour). Parts that belong to no slot use the neutral colours below.
- EVERY slot gets exactly one label call, next to its part: `this.lab(s, slot, x, y, ax, ay)` (x, y = the anchor in
  user units; ax, ay = where the anchor sits on the label in %: -50, -50 centres it; 0, -50 puts the label to the
  right of the anchor; -100, -50 to the left). Labels are KaTeX and are moved automatically to avoid overlaps and
  stay inside the figure, but put them where they belong and where there is room.
- Never write values or quantity names as SVG text: labels do that. Small fixed marks that are part of the drawing
  (an axis letter, "n = 1") may be `sv("text", ...)` with fill MUTE, font-size 15 to 18.

## The look
- Dark background (#161a23): strokes and walls in WALL (#c9ced6) 2–4 wide; muted parts in MUTE (#8a8f98); ink INK
  (#e8e8e8); water WATER/WATERE, oil OIL (all are global constants). No gradients, filters, images, fonts or CSS.
- Schematic and clean like a textbook figure: few shapes, generous spacing, nothing touching the edges (keep 16
  units of margin), parts big enough to see on a phone (the figure is about 360 px wide there).
- Deterministic: no Math.random (use fixed sequences such as (i * 0.7548776662) % 1 for scattered particles).
- Geometry is fixed (values are shown by labels), unless the brief says the drawing must follow a value.

## The shared base class (already loaded; do not repeat it)
```javascript
const NS = "http://www.w3.org/2000/svg";
function sv(tag, attrs, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
const P2 = (a) => a.map((p) => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
const INK = "#e8e8e8", WALL = "#c9ced6", MUTE = "#8a8f98", WATER = "#2b6cb0", WATERE = "#63b3ed", OIL = "#b7862b";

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
  arrow(x1, y1, x2, y2, cls, w = 5, head = 13, color = "var(--c, #fff)", op = 1) {
    const a = Math.atan2(y2 - y1, x2 - x1), L = Math.hypot(x2 - x1, y2 - y1); if (L < 3) return;
    const h = Math.min(head, L * 0.45), bx = x2 - h * Math.cos(a), by = y2 - h * Math.sin(a);
    const g = sv("g", { class: cls || "", opacity: op }, this.g);
    sv("line", { x1, y1, x2: bx, y2: by, stroke: color, "stroke-width": w, "stroke-linecap": "round" }, g);
    sv("polygon", { points: P2([[x2, y2], [bx + h * .55 * Math.sin(a), by - h * .55 * Math.cos(a)], [bx - h * .55 * Math.sin(a), by + h * .55 * Math.cos(a)]]), fill: color }, g);
    return g;
  }
  dim(x1, y1, x2, y2, cls, color = "var(--c,#fff)") {
    const g = sv("g", { class: cls || "" }, this.g), a = Math.atan2(y2 - y1, x2 - x1), h = 9;
    sv("line", { x1, y1, x2, y2, stroke: color, "stroke-width": 2.5 }, g);
    for (const [x, y, s] of [[x1, y1, 1], [x2, y2, -1]]) {
      const bx = x + s * h * Math.cos(a), by = y + s * h * Math.sin(a);
      sv("polygon", { points: P2([[x, y], [bx + 5 * Math.sin(a), by - 5 * Math.cos(a)], [bx - 5 * Math.sin(a), by + 5 * Math.cos(a)]]), fill: color }, g);
    }
    return g;
  }
  dashed(x1, y1, x2, y2, color = "#fff", op = .5) { sv("line", { x1, y1, x2, y2, stroke: color, "stroke-width": 2, "stroke-dasharray": "7 6", opacity: op }, this.g); }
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
```

## Three finished tools (match this quality and style)
### Capillary: a thin tube dipped in a liquid with the liquid risen (or fallen) inside: radius, height of rise, surface tension, angle of contact, density
slots: {"radius": "radius of the tube (m)", "height": "height of rise (m)", "T": "surface tension (N/m)", "angle": "angle of contact (degree)", "rho": "density of the liquid (kg m^-3)", "g": "acceleration due to gravity (m s^-2)"}
```javascript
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
    this.dashed(70, ys, 400, ys, "#fff", .4);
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
```

### HydraulicLift: two pistons joined by a liquid (hydraulic lift, press, brakes): forces, radii or diameters, areas, the common pressure, distances moved, a load on the big piston
slots: {"r_small": "radius of the small piston (m)", "r_big": "radius of the big piston (m)", "d_small": "diameter of the small piston (m)", "d_big": "diameter of the big piston (m)", "A_small": "area of the small piston (m^2)", "A_big": "area of the big piston (m^2)", "F_small": "force on the small piston (N)", "F_big": "force on (or weight held by) the big piston (N)", "m_load": "mass of the load on the big piston (kg)", "P": "pressure in the liquid (the same everywhere) (Pa)", "x_small": "distance the small piston moves (m)", "x_big": "distance the big piston moves (m)"}
```javascript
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
```

### Drops: liquid drops: one or two small drops (merging into one big drop), radii, surface tension, surface area change, surface energy, excess pressure inside a drop
slots: {"r1": "radius of the first small drop (m)", "r2": "radius of the second small drop (m)", "R": "radius of the merged drop (m)", "T": "surface tension (N/m)", "dA": "decrease in surface area (m^2)", "E": "energy released (J)", "P_excess": "excess pressure inside a drop (Pa)"}
```javascript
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
    sv("circle", { cx: 130, cy, r: ra, class: this.cls("r1"), fill: "#c0c6cf", opacity: op1 }, this.g);
    if (two) sv("circle", { cx: 270, cy, r: rb, class: this.cls("r2"), fill: "#c0c6cf", opacity: op1 }, this.g);
    if (this.on(s, "r1")) this.dim(130, cy, 130 + ra, cy, this.cls("r1"));
    if (two && this.on(s, "r2")) this.dim(270, cy, 270 + rb, cy, this.cls("r2"));
    if (m > 0) {
      this.arrow(345, cy, 395, cy, "", 4, 11, MUTE);
      sv("circle", { cx: 490, cy, r: R, class: this.cls("R"), fill: "#c0c6cf", opacity: Math.min(1, m) }, this.g);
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
```


## Your answer
Only the JavaScript class, in one ```javascript code block. No other text.
