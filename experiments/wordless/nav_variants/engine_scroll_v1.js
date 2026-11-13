// Wordless solution player. No voice, no explanatory text: every quantity has ONE colour, and that colour links the
// question text, the Given chips, the diagram and every line of the working. Values physically fly from where they
// come from (question -> chip -> formula slot), pieces of an expression fold into their result, and the unknown's "?"
// fills in at the end. Tapping a quantity anywhere lights up all of its appearances.
//
// Working lines are LaTeX with four extra marks (parsed here, rendered by KaTeX \htmlClass):
//   [[r]]        the variable r's symbol (coloured, linked)          [[r:7]]   a VALUE of r (coloured like r)
//   {{key:tex}}  a keyed piece: in the next line, the piece with the same key flies from here to its new place
//   <<key:tex>>  a group that FOLDS into the next line's {{key:...}} (e.g. 22/7 x 7^2 -> 154)
//   ((r:7))      a value coloured like r, without a key (nothing flies to or from it)
// Inside \\dfrac{..}{..} leave a space between a LaTeX brace and a mark: "{ {{pi:\\pi}} }", never "{{{".
//
// Navigation is the page scroll (no buttons): the figure and the chips stay pinned, the question scrolls away, and
// each scroll that lifts the end of the working above the reading line plays the next step. Scrolling far past a
// step finishes it at once; scrolling back shows the figure as it was at the step in view; tapping a line replays it.
"use strict";

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const sleep = (ms) => new Promise((res) => setTimeout(res, ms));
const KOPT = { throwOnError: false, strict: false, trust: (c) => c.command === "\\htmlClass" };

function kt(el, tex, display = false) { katex.render(tex, el, { ...KOPT, displayMode: display }); return el; }
function mk(tag, cls, parent, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; if (parent) parent.appendChild(e); return e; }

// 'A = B' -> two rows, broken at the top-level = or \approx nearest the middle (marks and brackets stay whole)
function splitRel(tex) {
  const cuts = []; let d = 0;
  for (let i = 0; i < tex.length; i++) {
    const c = tex[i], two = tex.slice(i, i + 2);
    if (two === "<<") { d++; i++; continue; }
    if (two === ">>") { d--; i++; continue; }
    if ("{([".includes(c)) d++;
    else if ("})]".includes(c)) d--;
    else if (d === 0 && i > 0 && (tex.startsWith(" = ", i) || tex.startsWith(" \\approx ", i))) cuts.push(i);
  }
  if (!cuts.length) return null;
  const i = cuts.reduce((b, c) => (Math.abs(c - tex.length / 2) < Math.abs(b - tex.length / 2) ? c : b));
  return `\\begin{aligned}&${tex.slice(0, i)}\\\\&\\quad${tex.slice(i)}\\end{aligned}`;
}

// ---------------------------------------------------------------- the four marks -> \htmlClass
function prep(tex, vars) {
  const pairs = { "[[": "]]", "{{": "}}", "<<": ">>", "((": "))" };
  let out = "", i = 0;
  while (i < tex.length) {
    const op = tex.slice(i, i + 2);
    if (!pairs[op]) { out += tex[i++]; continue; }
    const cl = pairs[op];
    let depth = 1, j = i + 2;
    while (j < tex.length && depth) {
      if (tex.slice(j, j + 2) === op) { depth++; j += 2; continue; }
      if (tex.slice(j, j + 2) === cl) { depth--; if (!depth) break; j += 2; continue; }
      j++;
    }
    const inner = tex.slice(i + 2, j);
    const c = inner.indexOf(":");
    const key = c < 0 ? inner : inner.slice(0, c), body = c < 0 ? null : prep(inner.slice(c + 1), vars);
    if (op === "[[") {
      const v = vars[key]; if (!v) console.warn("unknown variable", key);
      out += `\\htmlClass{v v-${key} k-${key}}{${body === null ? v.tex : body}}`;
    } else if (op === "((") out += `\\htmlClass{v v-${key}}{${body}}`;
    else if (op === "{{") out += `\\htmlClass{k-${key}}{${body}}`;
    else out += `\\htmlClass{g-${key}}{${body}}`;
    i = j + 2;
  }
  return out;
}

const keyOf = (el) => (el.className.match(/(?:^|\s)k-([\w-]+)/) || [])[1];
const varOf = (el) => (String(el.className.baseVal !== undefined ? el.className.baseVal : el.className).match(/(?:^|\s)v-([\w-]+)/) || [])[1];

// ---------------------------------------------------------------- flights (a clone of a piece travels between two places)
function fly(srcEl, tgtRect, overlay, dur, delay = 0, fade = false) {
  const r = srcEl.getBoundingClientRect();
  if (!r.width || !tgtRect.width) return Promise.resolve();
  const w = mk("span", "katex flyer", overlay);
  const cs = getComputedStyle(srcEl);
  w.style.fontSize = cs.fontSize; w.style.color = cs.color;
  w.style.left = r.left + "px"; w.style.top = r.top + "px";
  w.appendChild(srcEl.cloneNode(true));
  const sx = tgtRect.width / r.width, sy = tgtRect.height / r.height, s = Math.max(0.4, Math.min(2.2, Math.sqrt(sx * sy)));
  const dx = tgtRect.left + tgtRect.width / 2 - (r.left + r.width / 2 * s), dy = tgtRect.top + tgtRect.height / 2 - (r.top + r.height / 2 * s);
  const a = w.animate([{ transform: "translate(0,0) scale(1)", opacity: 1 },
                       { transform: `translate(${dx}px,${dy}px) scale(${s})`, opacity: fade ? 0.15 : 1 }],
                      { duration: dur, delay, easing: "cubic-bezier(.45,.05,.25,1)", fill: "forwards" });
  return a.finished.then(() => w.remove());
}

function leaves(root) {          // glyph-level elements of a line that are NOT inside a keyed piece
  const out = [];
  const walk = (e) => {
    if (/(?:^|\s)(k|g)-/.test(e.className) && e !== root) return;
    if (!e.children.length) { if (e.textContent.trim() || e.offsetWidth) out.push(e); return; }
    for (const c of e.children) walk(c);
  };
  walk(root);
  return out;
}

// ---------------------------------------------------------------- Given chips
class Chips {
  constructor(host, P) { this.host = host; this.P = P; this.el = {}; }
  reset() { this.host.innerHTML = ""; this.el = {}; }
  add(id, value, kind, unit) {
    const v = this.P.vars[id];
    const c = mk("div", `chip v v-${id} ${kind}`, this.host);
    c.dataset.var = id;
    if (v.part) mk("span", "cpart", c, "(" + v.part + ")");
    const sym = mk("span", "csym", c); kt(sym, `\\htmlClass{v v-${id}}{${v.tex}}`);
    mk("span", "ceq", c, "=");
    const val = mk("span", "cval", c);
    this.el[id] = c;
    c.dataset.unit = unit !== undefined ? unit : (v.unit || "");
    this.setValue(id, value, kind);
    return c;
  }
  setValue(id, value, kind, unit) {
    const c = this.el[id], val = $(".cval", c);
    if (unit !== undefined) c.dataset.unit = unit;
    c.classList.remove("known", "unknown", "derived", "answer"); c.classList.add(kind);
    if (value === null) { val.innerHTML = '<span class="qmark">?</span>'; return; }
    const u = c.dataset.unit;
    kt(val, `\\htmlClass{v v-${id} k-${id}}{${value}}${u ? "\\ " + u : ""}`);
  }
  valueEl(id) { const c = this.el[id]; return c && ($(".cval .enclosing", c) || $(".cval", c)); }
}

// ---------------------------------------------------------------- the player
class Wordless {
  constructor(root, problems) {
    this.root = root; this.problems = problems; this.instant = false; this.playing = false; this.speed = 1;
    root.innerHTML = `
      <nav class="tabs"></nav>
      <div class="wrap">
        <div class="left">
          <div class="question"></div>
          <div class="pin">
            <div class="progress" aria-hidden="true"><i></i></div>
            <div class="figbox"></div>
            <div class="chips" aria-label="Given"></div>
          </div>
        </div>
        <div class="right">
          <div class="board"></div>
          <div class="runway"><div class="hint" aria-hidden="true">⌄</div></div>
          <div class="endcard"></div>
        </div>
      </div>
      <div class="overlay" aria-hidden="true"></div>`;
    this.overlay = $(".overlay", root);
    this.board = $(".board", root);
    this.pin = $(".pin", root);
    if (problems.length > 6) {                // many problems: a picker with arrows
      const nav = $(".tabs", root); nav.classList.add("picker");
      const prev = mk("button", "b pk", nav, "‹"), sel = mk("select", "pksel", nav), next = mk("button", "b pk", nav, "›");
      prev.setAttribute("aria-label", "previous problem"); next.setAttribute("aria-label", "next problem"); sel.setAttribute("aria-label", "problem");
      problems.forEach((P, i) => { const o = mk("option", null, sel, `${i + 1}. ${P.id}`); o.value = i; });
      sel.onchange = () => { this.open(+sel.value); history.replaceState(null, "", "#" + this.P.id); };
      prev.onclick = () => { sel.value = Math.max(0, +sel.value - 1); sel.onchange(); };
      next.onclick = () => { sel.value = Math.min(problems.length - 1, +sel.value + 1); sel.onchange(); };
      this.picker = sel;
    }
    if (problems.length <= 6) problems.forEach((P, i) => {
      const b = mk("button", "tab", $(".tabs", root));
      b.innerHTML = `<span class="tsub">${P.subject}</span>`;
      const t = mk("span", "tname", b); kt(t, P.tabTex);
      b.onclick = () => { this.open(i); history.replaceState(null, "", "#" + P.id); };
    });
    document.addEventListener("keydown", (e) => {
      if (e.code === "ArrowRight" || e.code === "Space") { e.preventDefault(); this.next(); }
      if (e.code === "ArrowLeft") this.go(this.k - 1);
    });
    const tick = () => { if (this.fig && this.fig.animated && this.state.show) this.fig.draw(this.state); };
    const loop = () => { tick(); requestAnimationFrame(loop); };
    if (window.__QA) setInterval(tick, 250); else requestAnimationFrame(loop);      // QA: 4 redraws a second is plenty
    // labels are re-placed when the maths fonts arrive (labels get wider) and when the figure changes size
    const redraw = () => { if (this.fig && this.state) { this.fig._sig = null; this.fig.draw(this.state); } };
    const refit = () => (this.lines || []).forEach((l) => this.fitLine(l));
    if (document.fonts) {          // KaTeX fonts load lazily (when their glyphs first appear): re-place on every load
      document.fonts.ready.then(redraw);
      document.fonts.addEventListener("loadingdone", () => { redraw(); refit(); });
    }
    if (window.ResizeObserver) new ResizeObserver(redraw).observe($(".figbox", root));
    window.addEventListener("resize", refit);
    this.lastY = window.scrollY;
    window.addEventListener("scroll", () => this.onScroll(), { passive: true });
    // at the end of the page a scroll moves nothing and fires no scroll event: a downward wheel or swipe still counts
    window.addEventListener("wheel", (e) => { if (e.deltaY > 0) this.onScroll(true); }, { passive: true });
    let ty = null;
    window.addEventListener("touchstart", (e) => { ty = e.touches[0].clientY; }, { passive: true });
    window.addEventListener("touchmove", (e) => { if (ty !== null && ty - e.touches[0].clientY > 24) { ty = null; this.onScroll(true); } }, { passive: true });
    if (document.fonts) document.fonts.ready.then(refit);
    // linking: point at (or tap) any quantity -> every appearance of it lights up
    const hl = (e) => { const t = e.target.closest(".v"); this.root.dataset.hl = t ? varOf(t) || "" : ""; };
    root.addEventListener("pointerover", hl);
    root.addEventListener("pointerleave", () => (this.root.dataset.hl = ""));
    root.addEventListener("click", (e) => {
      if (e.target.closest(".v")) { hl(e); return; }
      this.root.dataset.hl = "";
      const L = e.target.closest(".board .line, .board .op");      // tap a line: replay its step
      if (L && L.dataset.step !== undefined) this.replay(+L.dataset.step);
    });
  }

  open(i) {
    this.stop();
    this.i = i;
    this.P = this.problems[i];
    $$(".tab", this.root).forEach((t, j) => t.classList.toggle("on", i === j));
    if (this.picker) this.picker.value = i;
    this.styleVars();
    this.chips = new Chips($(".chips", this.root), this.P);
    this.endCard();
    window.scrollTo(0, 0); this.lastY = 0;
    this.go(-1).then(() => {               // the Read step plays by itself: the coloured data invite the first scroll
      const my = this.token;
      setTimeout(() => { if (my === this.token && this.k < 0 && !window.__QA) this.next(); }, 500);
    });
  }

  endCard() {          // after the answer: the next problem (only when there is one)
    const e = $(".endcard", this.root); e.innerHTML = "";
    if (this.i + 1 >= this.problems.length) return;
    const b = mk("button", "nextp", e); b.setAttribute("aria-label", "next problem");
    mk("span", "arrow", b, "→");
    const t = mk("span", "nname", b); const N = this.problems[this.i + 1];
    if (N.tabTex) kt(t, N.tabTex); else t.textContent = N.id;
    b.onclick = () => { this.open(this.i + 1); history.replaceState(null, "", "#" + this.P.id); };
  }

  // ---------------- scroll navigation
  side() { return this.pin.getBoundingClientRect().right <= this.board.getBoundingClientRect().left; }   // laptop: side by side

  readLine() {         // the next step plays when the end of the working rises above this line (just under the middle
    const top = this.side() ? 0 : Math.max(0, this.pin.getBoundingClientRect().bottom);   // of the space under the pin)
    return top + 0.55 * Math.max(120, window.innerHeight - top);
  }

  onScroll(push = false) {
    const y = window.scrollY, down = push || y > this.lastY + 0.5; this.lastY = y;
    if (!this.P || this.autoScroll) return;
    if (!push) this.followFig();
    if (!down) return;
    const end = this.board.getBoundingClientRect().bottom;
    if (this.busy) {                       // scrolled far past the step that is playing: finish it at once
      if (end < (this.side() ? 0 : Math.max(0, this.pin.getBoundingClientRect().bottom)) + 24) this.skip = true;
      return;
    }
    if (this.k + 1 < this.P.steps.length && end < this.readLine()) this.next();
  }

  followFig() {        // scrolling back: the figure shows its state at the step that is in view
    if (!this.fig || this.busy || !this.snap) return;
    const rl = this.readLine();
    let j = this.k;
    const lines = $$(".board > [data-step]", this.root);
    if (lines.length && lines[lines.length - 1].getBoundingClientRect().top > rl) {
      j = -1;
      for (const l of lines) if (l.getBoundingClientRect().top <= rl) j = +l.dataset.step;
    }
    j = Math.max(j, 0);
    if (j === this.viewing || !this.snap[j]) return;
    this.viewing = j;
    this.state = Object.assign({}, this.snap[j]); this.fig.draw(this.state);
  }

  backToNow() {        // before playing on: the figure returns to the latest step
    if (this.snap && this.viewing !== this.k && this.snap[this.k]) { this.state = Object.assign({}, this.snap[this.k]); if (this.fig) this.fig.draw(this.state); }
    this.viewing = this.k;
  }

  async replay(j) {
    if (this.busy || !this.P || j > this.k) return;
    const K = this.k;
    this.board.style.minHeight = this.board.offsetHeight + "px";       // the page keeps its length while it rebuilds
    await this.go(j);
    const my = this.token;
    this.instant = true;
    for (let s = j + 1; s <= K && my === this.token; s++) await this.runStep(s, my);
    this.instant = false;
    if (my !== this.token) return;
    this.k = K; this.board.style.minHeight = "";
    this.markDots(true);
    this.viewing = K; this.followFig();
  }

  styleVars() {        // one colour per quantity, used by text, chips, SVG and the highlight rule
    let css = "";
    for (const [id, v] of Object.entries(this.P.vars)) {
      css += `.v-${id}{color:${v.color};--c:${v.color}}\n`;
      css += `[data-hl="${id}"] .v-${id}{text-shadow:0 0 10px ${v.color},0 0 2px ${v.color};}\n`;
      css += `[data-hl="${id}"] .chip.v-${id},[data-hl="${id}"] .mark.v-${id}{box-shadow:0 0 0 2px ${v.color},0 0 14px ${v.color}}\n`;
      css += `[data-hl="${id}"] svg .v-${id}{filter:drop-shadow(0 0 6px ${v.color})}\n`;
    }
    let st = $("#varcss"); if (!st) { st = mk("style", null, document.head); st.id = "varcss"; }
    st.textContent = css;
  }

  reset() {
    const P = this.P;
    const q = $(".question", this.root); q.innerHTML = "";
    // the question text with its data marked (colour appears in the Read step)
    let html = P.question.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
    for (const [txt, id] of P.marks) {
      const safe = txt.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
      html = html.replace(safe, `<span class="mark v v-${id}" data-var="${id}">${safe}</span>`);
    }
    q.innerHTML = html;
    this.chips.reset();
    this.board.innerHTML = "";
    this.lines = [];
    this.overlay.innerHTML = "";
    const fb = $(".figbox", this.root);
    this.root.classList.toggle("nofig", !P.figure);
    this.fig = P.figure && FIGS[P.figure.type] ? new FIGS[P.figure.type](fb, P) : null;
    if (!this.fig) { fb.innerHTML = ""; this.state = {}; }
    else { this.state = Object.assign(this.fig.defaults(), P.figure.state || {}); this.fig.draw(this.state); }
    const op = $(".options", this.root); if (op) op.remove();
    this.root.classList.remove("solved");
  }

  // ---------------- navigation: go(k) rebuilds instantly up to step k-1, then plays step k
  async go(k, replay = false) {
    if (!this.P) return;
    k = Math.max(-1, Math.min(this.P.steps.length - 1, k));
    this.token = (this.token || 0) + 1;
    const my = this.token;
    this.reset();
    this.snap = []; this.viewing = -1;
    this.instant = true;
    for (let j = 0; j < k; j++) await this.runStep(j, my);       // everything before step k, instantly
    this.instant = false;
    this.k = k;
    this.markDots();
    if (k >= 0) await this.runStep(k, my);
    if (my === this.token) this.markDots(true);
  }

  async next() {
    if (!this.P) return;
    if (this.busy) { this.skip = true; return; }       // a tap during an animation finishes it at once
    if (this.k + 1 >= this.P.steps.length) return;
    this.backToNow();
    this.k++;
    this.viewing = this.k;
    this.markDots();
    const my = this.token;
    await this.runStep(this.k, my);
    this.markDots(true);
  }

  async autoplay() {          // QA only (?auto): play every step in turn, without scrolling
    this.playing = true;
    if (this.k + 1 >= this.P.steps.length) await this.go(-1);
    while (this.playing && this.k + 1 < this.P.steps.length) {
      await this.next();
      if (!this.playing) break;
      await sleep((this.P.steps[this.k].hold || 1400) / this.speed);
    }
    this.stop();
  }

  stop() { this.playing = false; }

  markDots(done) {           // the thin progress bar on the pinned figure; "solved" shows the end card
    const n = this.P.steps.length, k = this.k + (done ? 1 : 0.5);
    $(".progress i", this.root).style.width = (100 * Math.max(0, k) / n).toFixed(1) + "%";
    this.root.classList.toggle("solved", this.k === n - 1 && !!done);
    this.root.classList.toggle("busy", !done && this.k >= 0);
  }

  dur(ms) { return this.instant || this.skip ? 0 : ms / this.speed; }

  async runStep(j, my) {
    this.busy = !this.instant; this.skip = false; this.cur = j;
    for (const a of this.P.steps[j].acts) {
      if (my !== this.token) break;
      await this.act(a);
    }
    if (my === this.token) this.snap[j] = Object.assign({}, this.state);
    this.busy = false; this.skip = false;
  }

  // ---------------- actions
  async act(a) {
    // order matters: a line, derive or convert may also carry chips / fig options, so they are matched first
    if (a.line !== undefined) return this.doLine(a);
    if (a.derive) return this.doDerive(a, "derived");
    if (a.answer) return this.doDerive(a, "answer");
    if (a.convert) return this.doConvert(a);
    if (a.marks) return this.doMarks();
    if (a.chips) return this.doChips(a.chips);
    if (a.fig) return this.doFig(a.fig, a.dur || 900);
    if (a.options) return this.doOptions(a.options);
    if (a.choose) return this.doChoose(a.choose);
    if (a.pulse) return this.doPulse(a.pulse);
    if (a.wait) return sleep(this.dur(a.wait));
  }

  async doMarks() {
    const ms = $$(".question .mark", this.root);
    for (const m of ms) { m.classList.add("on"); if (!this.instant) await sleep(this.dur(260)); }
  }

  async doChips(ids) {
    const flights = [];
    for (const id of ids) {
      const known = this.P.given[id];
      const c = this.chips.add(id, known === undefined ? null : known[0], known === undefined ? "unknown" : "known", known === undefined ? undefined : known[1]);
      if (this.instant) continue;
      c.style.visibility = "hidden";
      const src = $(`.question .mark.v-${id}`, this.root);
      const tgt = this.chips.valueEl(id) || c;
      const p = (src ? fly(src, tgt.getBoundingClientRect(), this.overlay, this.dur(900)) : sleep(this.dur(300))).then(() => { c.style.visibility = ""; c.classList.add("pop"); });
      flights.push(p);
      await sleep(this.dur(180));
    }
    await Promise.all(flights);
  }

  doFig(vals, ms) {
    if (!this.fig) { Object.assign(this.state, vals); return Promise.resolve(); }
    if (this.instant || this.skip) { Object.assign(this.state, vals); this.fig.draw(this.state); return Promise.resolve(); }
    const from = {}; for (const k in vals) from[k] = this.state[k];
    const t0 = performance.now(), D = ms / this.speed;
    return new Promise((res) => {
      const step = () => {
        const k = Math.max(0, Math.min(1, (performance.now() - t0) / D)), e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        for (const key in vals) this.state[key] = typeof vals[key] === "number" ? from[key] + (vals[key] - from[key]) * e : (k > 0.5 ? vals[key] : from[key]);
        this.fig.draw(this.state);
        if (k < 1 && !this.skip) requestAnimationFrame(step); else { Object.assign(this.state, vals); this.fig.draw(this.state); res(); }
      };
      requestAnimationFrame(step);
    });
  }

  async doLine(a) {
    const prev = a.from === "none" ? null : (typeof a.from === "number" ? this.lines[a.from] : [...this.lines].reverse().find((l) => !l.classList.contains("scratch")));
    if (a.op) {                                        // the operation applied to both sides, as a badge between lines
      const op = mk("div", "op", this.board); kt(op, prep(a.op, this.P.vars));
      op.dataset.step = this.cur;
      if (!this.instant) op.classList.add("pop");
    }
    const L = mk("div", "line" + (a.scratch ? " scratch" : "") + (a.result ? " result" : ""), this.board);
    kt(L, prep(a.line, this.P.vars), true);
    L.dataset.tex = a.line;
    L.dataset.step = this.cur;
    this.lines.push(L);
    this.fitLine(L);
    $$(".line:not(.scratch)", this.board).forEach((l) => l !== L && !a.scratch && l.classList.add("old"));
    if (this.instant) return;
    {                                            // a new line off screen (below the edge, or under the pinned figure): bring it into view
      const r = L.getBoundingClientRect(), top = this.side() ? 0 : this.pin.getBoundingClientRect().bottom;
      let dy = 0;
      if (r.top < top + 8) dy = r.bottom - this.readLine();
      else if (r.bottom > window.innerHeight - 12) dy = r.bottom - window.innerHeight + 24;
      if (dy) {
        this.autoScroll = true; window.scrollBy(0, dy);
        await sleep(40); this.lastY = window.scrollY; this.autoScroll = false;
      }
    }
    // what flies where
    const targets = $$("[class*='k-']", L).filter((e) => keyOf(e));
    const used = new Map();
    const plain = leaves(L);
    plain.forEach((e) => (e.style.opacity = 0));
    targets.forEach((t) => (t.style.visibility = "hidden"));
    const D = this.dur(a.slow ? 1300 : 950);
    const jobs = [];
    targets.forEach((t, n) => {
      const key = keyOf(t), r = t.getBoundingClientRect();
      let src = null, merge = null;
      if (a.chips && a.chips.includes(key)) src = this.chips.valueEl(key);
      if (!src && a.figsrc && a.figsrc[key] && this.fig) src = this.fig.labs[a.figsrc[key]] || null;
      if (!src && prev) {
        const same = $$(`.k-${key}`, prev); const u = used.get(key) || 0;
        if (same.length) { src = same[Math.min(u, same.length - 1)]; used.set(key, u + 1); }
        else { const g = $$(`.g-${key}`, prev); if (g.length) merge = g; }
      }
      const delay = n * this.dur(70);
      if (src) jobs.push(fly(src, r, this.overlay, D, delay).then(() => (t.style.visibility = "")));
      else if (merge) jobs.push(Promise.all(merge.map((g) => fly(g, r, this.overlay, D, delay, true))).then(() => { t.style.visibility = ""; t.classList.add("pop"); }));
      else jobs.push(sleep(D * 0.55 + delay).then(() => { t.style.visibility = ""; t.classList.add("fadein"); }));
    });
    jobs.push(sleep(D * 0.45).then(() => plain.forEach((e) => { e.style.transition = `opacity ${this.dur(380)}ms`; e.style.opacity = ""; })));
    await Promise.all(jobs);
    // auto-linking: every quantity in the new line glows together with its chip and its part of the diagram
    const ids = [...new Set($$(".v", L).map(varOf).filter(Boolean))];
    if (ids.length && !a.scratch) await this.doPulse(ids, 700);
  }

  fitLine(L) {          // a line wider than the board shrinks (to 60 %) instead of being cut or scrolling sideways;
    const k = $(".katex", L); if (!k) return;      // still too wide (phones): it breaks at its middle = or ≈ onto two rows
    k.style.fontSize = "";
    let f = 1;
    while (L.scrollWidth > L.clientWidth + 1 && f > 0.62) { f -= 0.06; k.style.fontSize = (1.18 * f).toFixed(3) + "em"; }
    if (L.scrollWidth > L.clientWidth + 1 && L.dataset.tex && !L.dataset.split) {
      const two = splitRel(L.dataset.tex);
      if (two) { L.dataset.split = 1; kt(L, prep(two, this.P.vars), true); this.fitLine(L); }
    }
  }

  async doDerive(a, kind) {
    const id = a.derive || a.answer;
    const had = this.chips.el[id];
    if (!had) this.chips.add(id, a.value, kind, a.unit); else this.chips.setValue(id, a.value, kind, a.unit);
    if (a.fig) Object.assign(this.state, a.fig);
    if (this.instant) { if (this.fig) this.fig.draw(this.state); return; }
    const c = this.chips.el[id];
    const tgt = this.chips.valueEl(id);
    c.style.visibility = "hidden";
    const last = this.lines[this.lines.length - 1];
    const src = a.fromKey && last ? $$(`.k-${a.fromKey}`, last).pop() : null;
    if (src && tgt) await fly(src, tgt.getBoundingClientRect(), this.overlay, this.dur(900));
    c.style.visibility = ""; c.classList.add("pop");
    if (a.fig) await this.doFig(a.fig, 900);
    if (kind === "answer") { c.classList.add("solvedchip"); await this.doPulse([id], 900); }
  }

  async doConvert(a) {
    const id = a.convert, c = this.chips.el[id];
    if (!this.instant && a.badge) {
      const b = mk("span", "badge", c); kt(b, a.badge); b.classList.add("pop");
      await sleep(this.dur(700));
      b.remove();
    }
    this.chips.setValue(id, a.value, c.classList.contains("derived") ? "derived" : "known", a.unit);
    if (a.fig) await this.doFig(a.fig, 600);
    if (!this.instant) { c.classList.remove("pop"); void c.offsetWidth; c.classList.add("pop"); await sleep(this.dur(400)); }
  }

  doOptions(opts) {          // MCQ with numerical options: cards in the working (the pinned strip stays small)
    const box = mk("div", "options", this.board);
    box.dataset.step = this.cur;
    for (const o of opts) {
      const c = mk("div", "opt", box); c.dataset.label = o.label;
      mk("span", "olab", c, "(" + o.label + ")");
      kt(mk("span", "oval", c), o.tex);
      if (!this.instant) c.classList.add("pop");
    }
  }

  async doChoose(label) {
    const c = $$(".options .opt", this.root).find((e) => e.dataset.label === label);
    if (!c) return;
    const box = c.parentElement; box.dataset.step = this.cur; this.board.appendChild(box);      // the choice ends the working
    $$(".options .opt", this.root).forEach((e) => e.classList.toggle("dim", e !== c));
    c.classList.add("chosen");
    if (!this.instant) { c.classList.add("pop"); await sleep(this.dur(600)); }
  }

  async doPulse(ids, ms = 800) {
    if (this.instant) return;
    const els = ids.flatMap((id) => [...$$(`.chip.v-${id}`, this.root), ...$$(`.figbox .v-${id}`, this.root)]);
    els.forEach((e) => e.classList.add("glow"));
    await sleep(this.dur(ms));
    els.forEach((e) => e.classList.remove("glow"));
  }

  // ---------------- QA (headless checks): overlaps among figure labels, sideways overflow
  qa() {
    const out = [], fb = $(".figbox", this.root).getBoundingClientRect();
    if (this.fig && this.P.figure) {                 // every bound slot that is shown has its label on screen
      for (const [slot, qid] of Object.entries(this.P.figure.bind || {}))
        if (this.state["show_" + slot] && !this.fig.labs["s_" + slot] && !["volume", "eta"].includes(slot)) out.push("slot without a label: " + slot);
    }
    const labs = $$(".figbox .flab", this.root).filter((e) => +getComputedStyle(e).opacity > 0.5);
    const R = labs.map((e) => e.getBoundingClientRect());
    R.forEach((a, i) => {
      if (a.left < fb.left - 1 || a.right > fb.right + 1 || a.top < fb.top - 1 || a.bottom > fb.bottom + 1) out.push("label outside figure: " + labs[i].textContent);
      for (let j = i + 1; j < R.length; j++) {
        const b = R[j];
        if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > -2 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > -1) out.push("labels touch: " + labs[i].textContent + " | " + labs[j].textContent);
      }
    });
    $$(".line", this.root).forEach((l) => {
      if (l.scrollWidth > l.clientWidth + 2) out.push("line too wide: " + l.textContent.slice(0, 30));
      const k = $(".katex", l); if (k && k.getBoundingClientRect().bottom > l.getBoundingClientRect().bottom + 2) out.push("line taller than its box: " + l.textContent.slice(0, 30));
    });
    {                                                // the pinned strip must leave room to read the working under it
      const ph = this.pin.offsetHeight, max = this.side() ? window.innerHeight : window.innerHeight * 0.62;
      if (ph > max) out.push(`pinned figure too tall (${ph} of ${window.innerHeight} px)`);
    }
    if (document.documentElement.scrollWidth > window.innerWidth + 1) {
      const wide = $$("body *").filter((e) => e.getBoundingClientRect().right > window.innerWidth + 1 && !e.closest(".overlay"))
        .filter((e) => !e.parentElement || e.parentElement.getBoundingClientRect().right <= window.innerWidth + 1).slice(0, 4)
        .map((e) => `${e.tagName.toLowerCase()}.${String(e.className.baseVal ?? e.className).split(" ").slice(0, 2).join(".")}@${Math.round(e.getBoundingClientRect().right)}`);
      out.push("page scrolls sideways: " + wide.join(", "));
      out.push("widths: doc " + document.documentElement.scrollWidth + " win " + window.innerWidth + " | " +
        ["#app", ".tabs", ".wrap", ".left", ".chips", ".right", ".board", ".pin", ".figbox", ".question"].map((q) => { const e = $(q); return e ? `${q}:${e.offsetWidth}/${e.scrollWidth}` : q + ":-"; }).join(" "));
    }
    return out;
  }
}

// step icons (no words): a small picture of what the step does
const ICONS = {
  read: '<svg viewBox="0 0 24 24"><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/></svg>',
  given: '<svg viewBox="0 0 24 24"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/></svg>',
  figure: '<svg viewBox="0 0 24 24"><path d="M4 20 12 4l8 16z"/></svg>',
  convert: '<svg viewBox="0 0 24 24"><path d="M4 8h13l-3-3M20 16H7l3 3"/></svg>',
  formula: '<svg viewBox="0 0 24 24"><path d="M5 5h7M8.5 5v14M14 9l6 6M20 9l-6 6"/></svg>',
  rearrange: '<svg viewBox="0 0 24 24"><path d="M7 4v16l-3-3M17 20V4l3 3"/></svg>',
  substitute: '<svg viewBox="0 0 24 24"><path d="M12 3v11m-4-4 4 4 4-4"/><rect x="6" y="16" width="12" height="5" rx="1"/></svg>',
  compute: '<svg viewBox="0 0 24 24"><path d="M5 9h14M5 15h14"/></svg>',
  answer: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"/><path d="M12 8v5M12 16v.5"/></svg>',
  check: '<svg viewBox="0 0 24 24"><path d="m4 12 5 5L20 6"/></svg>',
};
