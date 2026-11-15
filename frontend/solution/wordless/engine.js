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
// Moving through the steps has four forms (see the class): tap, snap, scroll and flow. None of them needs a button.
//
// The plan map (spec.plan) says WHY each formula is used and why in that order, still without words: the asked
// formula comes first with its unknowns as dashed holes; under each hole, the formula that gives it (with the hole's
// symbol and an arrow up); numbers give the solving order. Each step then opens with a purpose row: its number, the
// law's name, its result and the step(s) it feeds. A hole turns solid when its value is found.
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
    this.reveal(c);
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
  reveal(c) {        // phones: the chip row scrolls sideways; bring a new or changed chip into view before anything flies to it
    const h = this.host;
    if (h.scrollWidth <= h.clientWidth) return;
    const l = c.offsetLeft, r = l + c.offsetWidth;          // the row is position:relative, so offsets are within it
    if (r > h.scrollLeft + h.clientWidth - 12) h.scrollLeft = r - h.clientWidth + 28;
    else if (l < h.scrollLeft) h.scrollLeft = Math.max(0, l - 8);
  }
  valueEl(id) { const c = this.el[id]; return c && ($(".cval .enclosing", c) || $(".cval", c)); }
}

// the light page (the default) shows deeper versions of the quantity colours; a dark page (html.dark) keeps the originals
const LIGHT = {
  "#58c4dd": "#0a7ea4", "#4dd0a1": "#0f8a68", "#83c167": "#3f8a1f", "#ffd166": "#b07800", "#ff8c42": "#d35f00", "#f06595": "#c2255c",
  "#b388ff": "#7048e8", "#ff6b6b": "#c92a2a", "#74c0fc": "#1971c2", "#c0eb75": "#5c940d", "#ffa8a8": "#c4513a", "#e9c46a": "#946200",
  "#aab4c3": "#5f6b7a", "#3bc9db": "#0c8599", "#faa2c1": "#a61e4d", "#96f2d7": "#099268",
};

// ---------------------------------------------------------------- the player
class Wordless {
  // nav: "tap"    one fixed screen; tap (or swipe left) for the next step, swipe right to go back (as in stories)
  //      "snap"   one fixed screen; the page scroll is a stepper: every swipe or wheel notch snaps to the next step
  //      "scroll" a normal page; the whole working is laid out (invisible) from the start so the page never changes
  //               length, and each line appears when it scrolls up to the reading line (Scrollama-style reveal)
  //      "flow"   one fixed screen; the working box scrolls. Scrolling down at the end of the working writes the next
  //               step; scrolling up only rereads (nothing is ever undone). The owner's choice (2026-11-10)
  constructor(root, problems, nav = "tap") {
    this.root = root; this.problems = problems; this.instant = false; this.playing = false; this.speed = 1;
    this.nav = ["tap", "snap", "scroll", "flow"].includes(nav) ? nav : "flow";
    this.stage = this.nav !== "scroll";
    root.classList.add("nav-" + this.nav, this.stage ? "staged" : "paged");
    if (window.__QA) root.classList.add("qa");        // headless QA runs on virtual time, where CSS transitions never finish
    if (this.nav === "snap") document.documentElement.classList.add("snapdoc");
    if (this.stage) document.documentElement.classList.add("stagedoc");
    root.innerHTML = `
      <div class="stage">
        <nav class="tabs"></nav>
        <div class="wrap">
          <div class="left">
            <div class="question"></div>
            <div class="pin">
              <div class="pinbar"><button class="qbtn" aria-label="show the question" aria-expanded="false">Q</button><div class="progress"></div></div>
              <div class="figbox"></div>
              <div class="chips" aria-label="Given"></div>
            </div>
          </div>
          <div class="right">
            <div class="board"><div class="live"></div><div class="ghosts" aria-hidden="true"></div></div>
            <div class="endcard"></div>
            <div class="hint" aria-hidden="true">${this.nav === "tap" ? '<span class="tapring"></span>' : '<span class="chev">⌄</span>'}</div>
          </div>
        </div>
      </div>
      <div class="track" aria-hidden="true"></div>
      <div class="overlay" aria-hidden="true"></div>`;
    this.overlay = $(".overlay", root);
    this.boardBox = $(".board", root);
    this.board = $(".live", root);
    this.ghosts = $(".ghosts", root);
    this.pin = $(".pin", root);
    const bar = $(".tabs", root);
    if (window.HOME) { const h = mk("a", "b home", bar, "⌂"); h.href = window.HOME; h.setAttribute("aria-label", "all versions"); }
    if (problems.length > 6) {                // many problems: a picker with arrows
      bar.classList.add("picker");
      const prev = mk("button", "b pk", bar, "‹"), sel = mk("select", "pksel", bar), next = mk("button", "b pk", bar, "›");
      prev.setAttribute("aria-label", "previous problem"); next.setAttribute("aria-label", "next problem"); sel.setAttribute("aria-label", "problem");
      problems.forEach((P, i) => { const o = mk("option", null, sel, `${i + 1}. ${P.id}`); o.value = i; });
      sel.onchange = () => { this.open(+sel.value); history.replaceState(null, "", "#" + this.problems[+sel.value].id); };
      prev.onclick = () => { sel.value = Math.max(0, +sel.value - 1); sel.onchange(); };
      next.onclick = () => { sel.value = Math.min(problems.length - 1, +sel.value + 1); sel.onchange(); };
      this.picker = sel;
    }
    if (problems.length <= 6) problems.forEach((P, i) => {
      const b = mk("button", "tab", bar);
      b.innerHTML = `<span class="tsub">${P.subject}</span>`;
      const t = mk("span", "tname", b); kt(t, P.tabTex);
      b.onclick = () => { this.open(i); history.replaceState(null, "", "#" + P.id); };
    });
    document.addEventListener("keydown", (e) => {
      if (e.target.closest && e.target.closest("select")) return;
      const fwd = ["ArrowRight", "Space", "Enter"].includes(e.code), back = e.code === "ArrowLeft";
      if (this.nav === "tap" && (fwd || e.code === "ArrowDown" || e.code === "PageDown")) { e.preventDefault(); this.forward(); }
      else if (this.nav === "tap" && (back || e.code === "ArrowUp" || e.code === "PageUp")) { e.preventDefault(); this.back(); }
      else if (this.nav === "snap" && (fwd || back)) { e.preventDefault(); fwd ? this.forward() : this.back(); }
      else if (this.nav === "flow" && (fwd || e.code === "ArrowDown" || e.code === "PageDown")) { e.preventDefault(); this.atBottom() ? this.forward() : this.toBottom(); }
      else if (this.nav === "flow" && (back || e.code === "ArrowUp" || e.code === "PageUp")) { e.preventDefault(); this.boardBox.scrollBy({ top: -160, behavior: "smooth" }); }
    });                                     // scroll: arrows and space scroll the page the browser's own way
    const tick = () => { if (this.fig && this.fig.animated && this.state.show) this.fig.draw(this.state); };
    const loop = () => { tick(); requestAnimationFrame(loop); };
    if (window.__QA) setInterval(tick, 250); else requestAnimationFrame(loop);      // QA: 4 redraws a second is plenty
    // labels are re-placed when the maths fonts arrive (labels get wider) and when the figure changes size
    const redraw = () => { if (this.fig && this.state) { this.fig._sig = null; this.fig.draw(this.state); } };
    const refit = () => [...(this.lines || []), ...(this.pfs || [])].forEach((l) => this.fitLine(l));
    if (document.fonts) {          // KaTeX fonts load lazily (when their glyphs first appear): re-place on every load
      document.fonts.ready.then(redraw);
      document.fonts.addEventListener("loadingdone", () => { redraw(); refit(); });
    }
    if (window.ResizeObserver) new ResizeObserver(redraw).observe($(".figbox", root));
    if (document.fonts) document.fonts.ready.then(refit);
    // sizes come from the window height in px, set again only when the width changes: phone toolbars change the
    // height while the page scrolls, and a step track that moved with them would lose its place
    let w0 = window.innerWidth;
    window.addEventListener("resize", () => {
      refit();
      if (Math.abs(window.innerWidth - w0) < 2) return;
      w0 = window.innerWidth; this.layout();
      if (this.nav === "snap") window.scrollTo(0, Math.max(0, this.k) * this.sh);
    });
    window.addEventListener("scroll", () => {
      if (!this.raf) this.raf = requestAnimationFrame(() => { this.raf = 0; this.onScroll(); });
    }, { passive: true });
    if (this.nav === "snap") {       // wheel or trackpad: one step per gesture (left to the browser, a small wheel turn
      let acc = 0, last = 0, armed = true;          // snaps straight back to the same step)
      window.addEventListener("wheel", (e) => {
        if (e.ctrlKey) return;                      // pinch zoom
        e.preventDefault();
        const now = performance.now();
        if (now - last > 220) { acc = 0; armed = true; }      // a pause ends the gesture (trackpads keep sending while they coast)
        last = now; acc += e.deltaY;
        if (!armed || Math.abs(acc) < 30) return;
        armed = false;
        acc > 0 ? this.forward() : this.back();
      }, { passive: false });
    }
    if (this.nav === "flow") {       // wheel or trackpad: up and down move the working; a fresh push down at its end writes the next step
      let acc = 0, last = 0, armed = true, fromEnd = false;
      window.addEventListener("wheel", (e) => {
        if (e.ctrlKey || !this.P) return;
        const now = performance.now(), dy = e.deltaY * (e.deltaMode === 1 ? 40 : 1), inBoard = this.boardBox.contains(e.target);
        if (now - last > 220) { acc = 0; armed = true; fromEnd = this.atBottom(); }   // a pause ends a gesture (trackpads coast)
        last = now;
        if (dy < 0 || !fromEnd) {                  // reading back, or catching up to the end: the working box scrolls
          if (!inBoard) { e.preventDefault(); this.boardBox.scrollBy(0, dy); }
          return;
        }
        e.preventDefault(); acc += dy;
        if (armed && acc > 30) { armed = false; this.forward(); }
      }, { passive: false });
      let ty = null, tEnd = false;                 // touch: the box scrolls itself; a swipe up at its end writes the next step
      root.addEventListener("touchstart", (e) => { ty = e.target.closest(".chips, .tabs, .question") ? null : e.touches[0].clientY; tEnd = this.atBottom(); }, { passive: true });
      root.addEventListener("touchend", (e) => {
        if (ty === null) return;
        const dy = ty - e.changedTouches[0].clientY, inBoard = this.boardBox.contains(e.target); ty = null;
        if (dy > 40 && tEnd && this.atBottom()) this.forward();
        else if (Math.abs(dy) > 40 && !inBoard) this.boardBox.scrollBy({ top: 2 * dy, behavior: "smooth" });
      }, { passive: true });
    }
    // linking: point at (or tap) any quantity -> every appearance of it lights up
    const hl = (e) => { const t = e.target.closest(".v"); this.root.dataset.hl = t ? varOf(t) || "" : ""; };
    root.addEventListener("pointerover", hl);
    root.addEventListener("pointerleave", () => (this.root.dataset.hl = ""));
    root.addEventListener("click", (e) => {
      const q = $(".question", root);
      if (e.target.closest(".qbtn")) { this.showQuestion(!q.classList.contains("open")); return; }
      if (q.classList.contains("open") && this.root.classList.contains("qaway") && !e.target.closest(".question")) { this.showQuestion(false); return; }
      const go = e.target.closest("[data-go]");
      if (go) { this.showCard(+go.dataset.go); return; }       // a step number: the working scrolls back to its card in the plan
      const ui = e.target.closest("button, select, a, .tabs, .endcard");
      if (ui) return;
      const seg = e.target.closest(".progress i");
      if (seg && this.nav === "flow") {            // flow never undoes: a segment scrolls the working to that step
        const g = this.anchor([...seg.parentNode.children].indexOf(seg));
        if (g) this.boardBox.scrollTo({ top: g.offsetTop - 8, behavior: "smooth" });
        return;
      }
      if (seg && this.stage) { this.toStep([...seg.parentNode.children].indexOf(seg)); return; }
      const inBoard = e.target.closest(".board");
      if (e.target.closest(".v") && !(this.nav === "tap" && inBoard)) { hl(e); return; }   // tap: the working is one big "next"
      this.root.dataset.hl = "";
      if (e.target.closest(".question") && this.stage) { if (this.root.classList.contains("qaway")) this.showQuestion(false); return; }
      if (this.nav === "tap") this.forward();
    });
    let sx = null, sy = 0;                  // tap: a sideways swipe moves a step (left = next, right = back)
    root.addEventListener("touchstart", (e) => {
      sx = this.nav === "tap" && !e.target.closest(".chips, .tabs") ? e.touches[0].clientX : null; sy = e.touches[0].clientY;
    }, { passive: true });
    root.addEventListener("touchend", (e) => {
      if (sx === null) return;
      const t = e.changedTouches[0], dx = t.clientX - sx, dy = t.clientY - sy; sx = null;
      if (Math.abs(dx) > 50 && Math.abs(dx) > 1.5 * Math.abs(dy)) (dx < 0 ? this.forward() : this.back());
    }, { passive: true });
  }

  open(i) { this.ready = this.load(i); return this.ready; }

  async load(i) {
    this.stop();
    this.dgen = (this.dgen || 0) + 1; this.driving = false; this.want = -1;
    this.i = i;
    this.P = this.problems[i];
    $$(".tab", this.root).forEach((t, j) => t.classList.toggle("on", i === j));
    if (this.picker) this.picker.value = i;
    this.styleVars();
    this.chips = new Chips($(".chips", this.root), this.P);
    this.endCard();
    const pr = $(".progress", this.root); pr.innerHTML = "";
    this.P.steps.forEach(() => mk("i", null, pr));
    this.root.classList.remove("started", "qaway");
    this.showQuestion(false);
    window.scrollTo(0, 0);
    this.layout();
    await this.buildGhosts();
    await this.go(-1);
    const my = this.token;            // the Read step plays by itself: the coloured data invite the first move
    if (!window.__QA) setTimeout(() => { if (my === this.token && this.k < 0) this.drive(0); }, 450);
  }

  layout() {           // px sizes from the window height (no vh units: see the resize note)
    const H = window.innerHeight, tr = $(".track", this.root);
    tr.innerHTML = ""; tr.style.height = "";
    if (!this.P) return;
    if (this.nav === "snap") {             // one snap point per step; the last one leaves a full screen below it
      this.sh = Math.round(H * 0.42);
      const n = this.P.steps.length;
      for (let j = 0; j < n; j++) mk("div", "pt", tr).style.height = (j === n - 1 ? H : this.sh) + "px";
    } else if (this.nav === "scroll") {    // every step that writes gets the same scroll distance (Scrollama-style steps)
      tr.style.height = Math.round(H * 0.5) + "px";                       // and room to lift the last one to the reading line
      this.root.style.setProperty("--stepH", Math.round(H * 0.26) + "px");
    }
  }

  async buildGhosts() {   // scroll: lay the whole working out once; its copies hold every later step's place
    this.ghostSet = null;
    this.ghosts.innerHTML = "";
    if (this.nav !== "scroll") return;
    await this.go(this.P.steps.length - 1, false);
    this.ghostSet = $$(".grp", this.board).map((g) => g.cloneNode(true));
  }

  endCard() {          // after the answer: the next problem (only when there is one)
    const e = $(".endcard", this.root); e.innerHTML = "";
    if (this.i + 1 >= this.problems.length) return;
    const b = mk("button", "nextp", e); b.setAttribute("aria-label", "next problem");
    mk("span", "arrow", b, "→");
    const t = mk("span", "nname", b); const N = this.problems[this.i + 1];
    if (N.tabTex) kt(t, N.tabTex); else t.textContent = N.id;
    b.onclick = () => { this.open(this.i + 1); history.replaceState(null, "", "#" + this.problems[this.i].id); };
  }

  // ---------------- moving between steps
  forward() {
    if (!this.P) return;
    const n = this.P.steps.length;
    if (this.nav === "snap") return this.scrollToStep(Math.min(n - 1, Math.max(this.want, this.k) + 1));
    if (this.busy) { this.skip = true; return; }       // a tap (or push) during an animation finishes it at once
    this.drive(Math.min(n - 1, this.k + 1));
  }

  back() {
    if (this.nav === "flow") return this.boardBox.scrollBy({ top: -160, behavior: "smooth" });   // flow never undoes
    this.toStep(Math.max(0, Math.min(this.want, this.k) - 1));
  }

  toStep(j) { if (this.nav === "snap") this.scrollToStep(j); else this.drive(j); }

  scrollToStep(j) { window.scrollTo({ top: j * this.sh, behavior: "smooth" }); }

  atBottom() { const b = this.boardBox; return b.scrollTop + b.clientHeight >= b.scrollHeight - 4; }
  toBottom() { this.boardBox.scrollTo({ top: this.boardBox.scrollHeight, behavior: "smooth" }); }

  showQuestion(on) {   // after the data have flown out, the question hides behind the Q button and opens over the figure
    const q = $(".question", this.root), b = $(".qbtn", this.root);
    if (on && this.root.classList.contains("qaway")) {
      const st = $(".stage", this.root).getBoundingClientRect(), r = b.getBoundingClientRect(), p = this.pin.getBoundingClientRect();
      q.style.top = r.bottom - st.top + 6 + "px"; q.style.left = p.left - st.left + "px"; q.style.width = p.width + "px";
    }
    q.classList.toggle("open", on); b.classList.toggle("on", on); b.setAttribute("aria-expanded", on ? "true" : "false");
  }

  async drive(t) {     // reach step t: forward one step at a time (steps already left behind play at once), back by rebuilding
    if (!this.P) return;
    this.want = Math.max(0, Math.min(this.P.steps.length - 1, t));
    if (this.want >= 1) this.root.classList.add("started");
    if (this.driving) { if (this.want < this.k || this.want > this.k + 1) this.skip = true; return; }
    this.driving = true;
    const gen = this.dgen;
    while (gen === this.dgen && this.want !== this.k) {
      if (this.want < this.k) { await this.go(this.want, false); continue; }
      const tok = this.token;
      await this.next(this.rush(this.k + 1));
      if (tok !== this.token) break;
    }
    if (gen === this.dgen) this.driving = false;
  }

  rush(j) {            // a step the reader has already gone past plays at once
    if (this.nav === "snap") return this.want > j;
    if (this.nav === "scroll") { const g = this.anchor(j); return !!g && g.getBoundingClientRect().bottom < this.viewTop() - 8; }
    return false;
  }

  onScroll() {
    if (!this.P || this.token === undefined) return;
    if (this.nav === "snap") { this.drive(Math.round(window.scrollY / this.sh)); return; }
    if (this.nav !== "scroll") return;
    const rl = this.readLine();
    let t = this.k;
    for (let j = this.k + 1; j < this.P.steps.length; j++) {
      const g = this.anchor(j);
      if (g && g.getBoundingClientRect().top <= rl) t = j; else break;
    }
    if (t > Math.max(this.k, this.driving ? this.want : -1)) this.drive(t);   // reveal only: scrolling back keeps the working
    else if (!this.driving) this.followFig();
  }

  side() { return this.pin.getBoundingClientRect().right <= this.boardBox.getBoundingClientRect().left; }   // laptop: side by side
  viewTop() { return this.side() ? 0 : Math.max(0, this.pin.getBoundingClientRect().bottom); }
  readLine() { const top = this.viewTop(); return top + 0.55 * Math.max(120, window.innerHeight - top); }
  anchor(j) { return $(`.board .grp[data-step="${j}"]`, this.root); }

  followFig() {        // scroll, reading back: the figure shows its state at the step on the reading line
    if (!this.fig || this.busy || !this.snap) return;
    const rl = this.readLine();
    let j = 0;
    for (const g of $$(".live > .grp", this.root)) if (g.getBoundingClientRect().top <= rl) j = +g.dataset.step;
    if (j === this.viewing || !this.snap[j]) return;
    this.viewing = j;
    this.state = Object.assign({}, this.snap[j]); this.fig.draw(this.state); this.syncFig();
  }

  backToNow() {        // before playing on: the figure returns to the latest step
    if (this.snap && this.viewing !== this.k && this.snap[this.k]) { this.state = Object.assign({}, this.snap[this.k]); if (this.fig) this.fig.draw(this.state); }
    this.viewing = this.k;
  }

  styleVars() {        // one colour per quantity, used by text, chips, SVG and the highlight rule
    let css = "";
    const dark = document.documentElement.classList.contains("dark");
    for (const [id, v] of Object.entries(this.P.vars)) {
      const c = dark ? v.color : LIGHT[String(v.color).toLowerCase()] || v.color;
      css += `.v-${id}{color:${c};--c:${c}}\n`;
      css += `[data-hl="${id}"] .v-${id}{text-shadow:0 0 10px ${c},0 0 2px ${c};}\n`;
      css += `[data-hl="${id}"] .chip.v-${id},[data-hl="${id}"] .mark.v-${id}{box-shadow:0 0 0 2px ${c},0 0 14px ${c}}\n`;
      css += `[data-hl="${id}"] svg .v-${id}{filter:drop-shadow(0 0 6px ${c})}\n`;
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
    this.boardBox.scrollTop = 0;
    this.ghosts.innerHTML = "";
    if (this.ghostSet) this.ghostSet.forEach((g) => this.ghosts.appendChild(g.cloneNode(true)));
    this.lines = []; this.pfs = []; this.planBox = null;
    this.overlay.innerHTML = "";
    const fb = $(".figbox", this.root);
    this.root.classList.toggle("nofig", !P.figure);
    this.fig = P.figure && FIGS[P.figure.type] ? new FIGS[P.figure.type](fb, P) : null;
    if (!this.fig) { fb.innerHTML = ""; this.state = {}; }
    else { this.state = Object.assign(this.fig.defaults(), P.figure.state || {}); this.fig.draw(this.state); }
    this.syncFig();
    const op = $(".options", this.root); if (op) op.remove();
    this.root.classList.remove("solved");
  }

  // ---------------- go(k) rebuilds up to step k-1 at once, then plays step k (or shows it at once)
  async go(k, animate = true) {
    if (!this.P) return;
    k = Math.max(-1, Math.min(this.P.steps.length - 1, k));
    this.token = (this.token || 0) + 1;
    const my = this.token;
    this.reset();
    this.snap = []; this.viewing = -1;
    this.instant = true;
    for (let j = 0; j < k; j++) await this.runStep(j, my);
    this.instant = !animate;
    this.k = k;
    this.markDots();
    if (k >= 0) await this.runStep(k, my);
    this.instant = false;
    if (my === this.token) { this.markDots(true); this.viewing = k; }
  }

  async next(rush = false) {
    if (!this.P || this.k + 1 >= this.P.steps.length) return;
    this.backToNow();
    this.k++;
    this.viewing = this.k;
    this.markDots();
    this.instant = rush;
    await this.runStep(this.k, this.token);
    this.instant = false;
    this.markDots(true);
  }

  async autoplay() {          // QA only (?auto): play every step in turn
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

  markDots(done) {           // the step bar; "solved" shows the end card
    const n = this.P.steps.length;
    $$(".progress i", this.root).forEach((s, j) => {
      s.classList.toggle("done", j < this.k || (j === this.k && !!done)); s.classList.toggle("now", j === this.k && !done);
    });
    this.root.classList.toggle("solved", this.k === n - 1 && !!done);
    this.root.classList.toggle("busy", !done && this.k >= 0);
    this.root.classList.toggle("pastread", this.k >= 1);
    const away = this.k > 1 || (this.k === 1 && !!done);              // the data have flown out of the question
    if (away !== this.root.classList.contains("qaway")) { this.root.classList.toggle("qaway", away); this.showQuestion(false); }
    this.syncFig();
    if (this.stage && this.k === n - 1 && done)          // the end card took room from the working: show its last line again
      requestAnimationFrame(() => this.boardBox.scrollTo({ top: this.boardBox.scrollHeight, behavior: "smooth" }));
  }

  syncFig() { this.root.classList.toggle("figon", !!(this.fig && this.state && this.state.show)); }   // the figure's box shows once it draws

  dur(ms) { return this.instant || this.skip ? 0 : ms / this.speed; }

  async runStep(j, my) {
    this.busy = !this.instant; this.skip = false; this.cur = j;
    this.grp = mk("div", "grp", this.board); this.grp.dataset.step = j;      // everything this step writes in the working
    const ghost = $(`.ghosts > .grp[data-step="${j}"]`, this.root);
    if (ghost) { this.grp.style.minHeight = ghost.offsetHeight + "px"; ghost.remove(); }   // keeps its place while it fills
    for (const a of this.P.steps[j].acts) {
      if (my !== this.token) break;
      await this.act(a);
    }
    if (my === this.token) this.snap[j] = Object.assign({}, this.state);
    if (this.instant && this.stage) this.boardBox.scrollTop = this.boardBox.scrollHeight;
    this.grp.style.minHeight = "";
    this.busy = false; this.skip = false;
  }

  // ---------------- actions
  async act(a) {
    // order matters: a line, derive or convert may also carry chips / fig options, so they are matched first
    if (a.line !== undefined) return this.doLine(a);
    if (a.plan) return this.doPlan();
    if (a.purpose !== undefined) return this.doPurpose(a.purpose);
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
    if (vals.show) this.root.classList.add("figon");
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
      const op = mk("div", "op", this.grp); kt(op, prep(a.op, this.P.vars));
      if (!this.instant) op.classList.add("pop");
    }
    const L = mk("div", "line" + (a.scratch ? " scratch" : "") + (a.result ? " result" : ""), this.grp);
    kt(L, prep(a.line, this.P.vars), true);
    L.dataset.tex = a.line;
    this.lines.push(L);
    this.fitLine(L);
    $$(".line:not(.scratch)", this.board).forEach((l) => l !== L && !a.scratch && l.classList.add("old"));
    if (this.instant) return;
    if (this.stage) {                            // one screen: the working box scrolls to its newest line (the page never moves)
      const bb = this.boardBox, top = bb.scrollHeight - bb.clientHeight;
      if (top > bb.scrollTop + 1) { bb.scrollTo({ top, behavior: "smooth" }); await sleep(320); }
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
    const base = +(L.dataset.fs || 1.18);          // (plan cards: smaller, inline maths)
    k.style.fontSize = "";
    let f = 1;
    while (L.scrollWidth > L.clientWidth + 1 && f > 0.62) { f -= 0.06; k.style.fontSize = (base * f).toFixed(3) + "em"; }
    if (L.scrollWidth > L.clientWidth + 1 && L.dataset.tex && !L.dataset.split) {
      const two = splitRel(L.dataset.tex);
      if (two) { L.dataset.split = 1; kt(L, prep(two, this.P.vars), !L.dataset.inline); if (L.marks) L.marks(); this.fitLine(L); }
    }
  }

  async doDerive(a, kind) {
    const id = a.derive || a.answer;
    const had = this.chips.el[id];
    if (!had) this.chips.add(id, a.value, kind, a.unit); else { this.chips.setValue(id, a.value, kind, a.unit); this.chips.reveal(this.chips.el[id]); }
    if (a.fig) Object.assign(this.state, a.fig);
    if (this.instant) { this.fillHoles(id); if (this.fig) this.fig.draw(this.state); return; }
    this.fillHoles(id);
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

  // ---------------- the plan map: why each formula, and why in this order
  async doPlan() {          // built backwards (what is asked, then what each unknown needs), then numbered forwards
    const P = this.P, M = P.plan, box = mk("div", "plan", this.grp);
    this.planBox = box;
    const anim = !this.instant;
    for (const r of M.rows) {
      const c = M.cards[r.n - 1];
      const row = mk("div", "prow" + (r.depth ? " child" : "") + (r.ref ? " ref" : ""), box);
      row.style.setProperty("--d", r.depth);
      if (r.via) {                                   // the hole this row fills in the formula above it
        const v = mk("span", "pvia", row);
        kt(mk("span", null, v), `\\htmlClass{v v-${r.via} hole}{${P.vars[r.via].tex}}`);
        mk("span", "parr", v, "↑");
      }
      if (r.ref) {                                   // already planned higher up: only its number
        const n = mk("span", "pnum ref" + (anim ? " hid" : ""), row, String(r.n)); n.dataset.go = r.n; n.dataset.n = r.n;
      } else {
        const card = mk("div", "pcard", row); card.dataset.n = c.n; card.dataset.find = c.find;
        const head = mk("div", "phead", card);
        const n = mk("span", "pnum" + (anim ? " hid" : ""), head, String(c.n)); n.dataset.n = c.n;
        if (c.law) mk("span", "plaw", head, c.law);
        if (c.goal) head.insertAdjacentHTML("beforeend", GOAL);
        const f = mk("div", "pf", card);
        f.dataset.tex = c.tex; f.dataset.fs = "1"; f.dataset.inline = "1";
        f.marks = () => {
          c.holes.forEach((id) => $$(`.v-${id}`, f).forEach((e) => e.classList.add("hole")));
          $$(`.v-${c.find}`, f).forEach((e) => e.classList.add("out"));
        };
        kt(f, prep(c.tex, P.vars)); f.marks();
        this.pfs.push(f); this.fitLine(f);
      }
      if (!anim) continue;
      row.classList.add("pop");
      await this.follow();
      await sleep(this.dur(r.ref ? 280 : 420));
      const need = r.ref ? [] : $$(".pf .hole", row);
      if (need.length) { need.forEach((e) => e.classList.add("need")); await sleep(this.dur(380)); }
    }
    if (!anim) return;
    for (const c of M.cards) {                       // the solving order: deepest first, the asked formula last
      const card = $(`.pcard[data-n="${c.n}"]`, box);
      $$(`.pnum[data-n="${c.n}"]`, box).forEach((e) => { e.classList.remove("hid"); e.classList.add("pop"); });
      if (card) card.classList.add("lit");
      await sleep(this.dur(300));
      if (card) card.classList.remove("lit");
    }
  }

  doPurpose(j) {           // a step's first row: its number, the law, what it gives and where that goes
    const P = this.P, c = P.plan.cards[j], row = mk("div", "purpose", this.grp);
    if (P.plan.rows) { const n = mk("span", "pnum", row, String(c.n)); n.dataset.go = c.n; }
    if (c.law) mk("span", "plaw", row, c.law);
    mk("span", "parr", row, "→");
    kt(mk("span", "psym", row), `\\htmlClass{v v-${c.find} hole}{${P.vars[c.find].tex}}`);
    if (c.feeds.length) {
      mk("span", "parr", row, "→");
      c.feeds.forEach((k) => { const e = mk("span", "pnum to", row, String(k)); e.dataset.go = k; });
    }
    if (c.goal) row.insertAdjacentHTML("beforeend", GOAL);
    if (this.planBox) $$(".pcard", this.planBox).forEach((e) => e.classList.toggle("now", +e.dataset.n === c.n));
    if (!this.instant) row.classList.add("pop");
  }

  fillHoles(id) {          // a value is found: its holes in the plan (and in purpose rows) become solid
    $$(`.board .hole.v-${id}`, this.root).forEach((e) => e.classList.add("filled"));
    if (this.planBox) $$(`.pcard[data-find="${id}"]`, this.planBox).forEach((e) => { e.classList.remove("now"); e.classList.add("done"); });
  }

  showCard(n) {            // a step number was tapped: scroll the working back to that card and light it
    const card = this.planBox && $(`.pcard[data-n="${n}"]`, this.planBox);
    if (!card) return;
    const bb = this.boardBox, top = bb.scrollTop + card.getBoundingClientRect().top - bb.getBoundingClientRect().top - 8;
    if (this.stage) bb.scrollTo({ top, behavior: "smooth" }); else card.scrollIntoView({ behavior: "smooth", block: "center" });
    card.classList.remove("lit"); void card.offsetWidth; card.classList.add("lit");
    setTimeout(() => card.classList.remove("lit"), 1400);
  }

  async follow() {         // one screen: the working box follows its newest row
    if (!this.stage || this.instant) return;
    const bb = this.boardBox, top = bb.scrollHeight - bb.clientHeight;
    if (top > bb.scrollTop + 1) { bb.scrollTo({ top, behavior: this.skip ? "auto" : "smooth" }); await sleep(this.dur(260)); }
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
    const box = mk("div", "options", this.grp);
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
    if (this.nav !== "scroll") this.grp.appendChild(c.parentElement);     // the choice ends the working (scroll: it stays in place)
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
    $$(".plan .prow, .purpose", this.root).forEach((r) => {
      if (r.scrollWidth > r.clientWidth + 2) out.push("plan row too wide: " + r.textContent.slice(0, 30));
    });
    if (this.root.classList.contains("solved"))
      $$(".plan .hole:not(.filled)", this.root).forEach((h) => out.push("plan hole never filled: " + varOf(h)));
    $$(".line", this.root).forEach((l) => {
      if (l.scrollWidth > l.clientWidth + 2) out.push("line too wide: " + l.textContent.slice(0, 30));
      const k = $(".katex", l); if (k && k.getBoundingClientRect().bottom > l.getBoundingClientRect().bottom + 2) out.push("line taller than its box: " + l.textContent.slice(0, 30));
    });
    {                                                // the pinned strip must leave room to read the working under it
      if (this.stage) {                              // one screen: the working keeps a third of it; a laptop's left column fits
        const bh = this.boardBox.getBoundingClientRect().height, L = $(".left", this.root);
        if (bh < window.innerHeight * 0.3) out.push(`working area too small (${Math.round(bh)} of ${window.innerHeight} px)`);
        if (this.side() && L.scrollHeight > L.clientHeight + 2) out.push(`left column overflows (${L.scrollHeight} > ${L.clientHeight} px)`);
      } else {
        const ph = this.pin.offsetHeight, max = this.side() ? window.innerHeight : window.innerHeight * 0.62;
        if (ph > max) out.push(`pinned figure too tall (${ph} of ${window.innerHeight} px)`);
      }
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
const GOAL = '<svg class="goal" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="3.5"/></svg>';
const ICONS = {
  plan: '<svg viewBox="0 0 24 24"><rect x="8" y="3" width="8" height="5" rx="1"/><rect x="2" y="16" width="8" height="5" rx="1"/><rect x="14" y="16" width="8" height="5" rx="1"/><path d="M12 8v4M6 12h12M6 12v4M18 12v4"/></svg>',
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
