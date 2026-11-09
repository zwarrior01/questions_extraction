// Lesson player: plays a lesson (lessons.js) line by line. The voice is the clock: each beat fires when the voice
// reaches its cue word (recorded clip + Whisper word times, or the device's own voice via speechSynthesis boundary
// events). Figures are redrawn from state every frame; jumping to any line replays the earlier beats instantly.
"use strict";

const $ = (sel, root = document) => root.querySelector(sel);
const tok = (s) => (s.replace(/-/g, " ").match(/[A-Za-z]+/g) || []).map((w) => w.toLowerCase());
const COLOR = { yellow: "#ffd166", green: "#83c167", ink: "#e8e8e8", blue: "#58c4dd", orange: "#f4a261" };
const STAGES = ["Read", "Given", "Idea", "Work", "Check"];

function tex(el, s, display = false) { katex.render(s, el, { throwOnError: false, displayMode: display }); return el; }
function div(cls, parent, text) { const d = document.createElement("div"); if (cls) d.className = cls; if (text !== undefined) d.textContent = text; if (parent) parent.appendChild(d); return d; }

class Player {
  constructor(root) {
    this.root = root;
    this.audio = new Audio();
    this.audio.preload = "auto";
    this.voice = "recorded";
    this.rate = 1;
    this.playing = false;
    this.L = null;
    this.tweens = [];
    this.last = performance.now();
    this.buildShell();
    requestAnimationFrame((t) => this.frame(t));
    this.audio.addEventListener("ended", () => this.lineDone());
    // equations are measured again whenever their width can change: fonts arriving late (KaTeX, Atkinson), the
    // board resizing (rotation, window), or a jump that rebuilt the board
    this.refit = () => this.root.querySelectorAll(".row .math").forEach((m) => this.fitMath(m));
    window.addEventListener("resize", this.refit);
    if (document.fonts) document.fonts.ready.then(() => this.refit());
    if (window.ResizeObserver) { let w0 = 0; new ResizeObserver((es) => { const w = es[0].contentRect.width; if (Math.abs(w - w0) > 1) { w0 = w; this.refit(); } }).observe(this.root); }
  }

  // ---------------------------------------------------------------- page shell
  buildShell() {
    const r = this.root;
    r.innerHTML = `
      <nav class="tabs" aria-label="Lessons"></nav>
      <section class="lesson">
        <div class="lhead"><span class="chip"></span><h1 class="ltitle"></h1></div>
        <ol class="stages" aria-label="Solving steps"></ol>
        <div class="grid">
          <div class="col-left">
            <div class="qcard" hidden></div>
            <div class="figbox"></div>
            <div class="given" hidden></div>
            <div class="explore" hidden></div>
          </div>
          <div class="board" aria-live="polite"></div>
        </div>
      </section>
      <div class="dock">
        <div class="caption" aria-live="off"></div>
        <div class="controls">
          <button class="btn prev" aria-label="Previous step">⏮</button>
          <button class="btn play" aria-label="Play">▶</button>
          <button class="btn next" aria-label="Next step">⏭</button>
          <span class="pos"></span>
          <div class="progress"><div class="bar"></div></div>
          <select class="speed" aria-label="Speed"><option value="0.8">0.8×</option><option value="1" selected>1×</option><option value="1.25">1.25×</option></select>
          <select class="voice" aria-label="Voice"><option value="recorded">Teacher voice</option><option value="device">Device voice (free, any text)</option><option value="silent">Silent, captions only</option></select>
          <button class="btn explore-btn">Explore</button>
        </div>
      </div>`;
    const tabs = $(".tabs", r);
    LESSONS.forEach((L, i) => {
      const b = document.createElement("button");
      b.className = "tab"; b.id = "tab-" + L.id;
      b.innerHTML = `<span class="tchip">${L.chip}</span><span class="tname">${L.title}</span>`;
      b.onclick = () => { this.open(i); history.replaceState(null, "", "#" + L.id); };
      tabs.appendChild(b);
    });
    $(".play", r).onclick = () => (this.playing ? this.pause() : this.play());
    $(".prev", r).onclick = () => this.jump(this.li - 1, this.playing);
    $(".next", r).onclick = () => this.jump(this.li + 1, this.playing);
    $(".speed", r).onchange = (e) => { this.rate = +e.target.value; this.audio.playbackRate = this.rate; };
    $(".voice", r).onchange = (e) => { const p = this.playing; this.pause(); this.voice = e.target.value; this.jump(this.li, p); };
    $(".explore-btn", r).onclick = () => this.toggleExplore();
    document.addEventListener("keydown", (e) => {
      if (e.target.tagName === "INPUT" || e.target.tagName === "SELECT") return;
      if (e.code === "Space") { e.preventDefault(); this.playing ? this.pause() : this.play(); }
      if (e.code === "ArrowRight") this.jump(this.li + 1, this.playing);
      if (e.code === "ArrowLeft") this.jump(this.li - 1, this.playing);
    });
  }

  // ---------------------------------------------------------------- open / reset a lesson
  open(i) {
    this.pause();
    this.L = LESSONS[i];
    this.lines = LINES[this.L.id];
    document.querySelectorAll(".tab").forEach((t) => t.classList.toggle("on", t.id === "tab-" + this.L.id));
    this.reset();
    this.jump(0, false);
  }

  reset() {
    const L = this.L, r = this.root;
    $(".chip", r).textContent = L.chip;
    $(".ltitle", r).textContent = L.title;
    const st = $(".stages", r);
    st.innerHTML = "";
    st.hidden = L.kind !== "problem";
    if (L.kind === "problem") STAGES.forEach((n) => { const li = document.createElement("li"); li.textContent = n; st.appendChild(li); });
    const q = $(".qcard", r); q.hidden = true; q.textContent = L.question || "";
    const g = $(".given", r); g.hidden = true; g.innerHTML = "";
    const ex = $(".explore", r); ex.hidden = true; ex.innerHTML = "";
    this.board = $(".board", r); this.board.innerHTML = "";
    this.root.classList.toggle("problem", L.kind === "problem");
    this.root.classList.remove("exploring");
    this.fig = new FIGURES[L.figure]($(".figbox", r));
    this.state = this.fig.defaults();
    this.tweens = [];
    this.lastWork = null;
    this.drawFig(0);
  }

  // ---------------------------------------------------------------- timeline
  beatsOf(li) {
    // [{w: word index, acts: [...]}] in order; cue = first match at or after the previous cue
    const words = tok(this.lines[li].text), out = [];
    let from = 0;
    for (const b of this.L.beats[li] || []) {
      const cue = tok(b[0]);
      let w = -1;
      for (let i = from; i <= words.length - cue.length; i++) if (cue.every((c, k) => words[i + k] === c)) { w = i; break; }
      if (w < 0) console.warn("cue not found:", b[0], "in line", li);
      out.push({ w: Math.max(w, from), acts: b.slice(1), done: false });
      if (w >= 0) from = w;
    }
    return out;
  }

  jump(li, autoplay) {
    if (!this.L) return;
    li = Math.max(0, Math.min(this.lines.length - 1, li));
    this.stopVoice();
    this.reset();
    for (let k = 0; k < li; k++) for (const b of this.beatsOf(k)) for (const a of b.acts) this.act(a, true);
    this.li = li;
    this.refit();
    this.beats = this.beatsOf(li);
    this.wordIdx = -1;
    this.showCaption();
    this.updatePos(0);
    if (autoplay) this.startLine(); else this.drawFig(0);
  }

  play() {
    if (!this.L) return;
    if (this.finished) { this.finished = false; this.jump(0, true); return; }
    this.playing = true;
    $(".play", this.root).textContent = "⏸";
    $(".play", this.root).setAttribute("aria-label", "Pause");
    if (this.voice === "recorded" && this.audio.src && this.audio.currentTime > 0 && !this.audio.ended) this.audio.play();
    else if (this.voice === "device" && speechSynthesis.paused) speechSynthesis.resume();
    else if (this.voice === "silent" && this.silentT0 !== undefined) { this.silentT0 = performance.now() / 1000 - this.silentPos; }
    else this.startLine();
  }

  pause() {
    this.playing = false;
    if (this.root) { $(".play", this.root).textContent = "▶"; $(".play", this.root).setAttribute("aria-label", "Play"); }
    this.audio.pause();
    if (window.speechSynthesis && speechSynthesis.speaking) speechSynthesis.pause();
    if (this.silentT0 !== undefined) this.silentPos = performance.now() / 1000 - this.silentT0;
  }

  stopVoice() {
    this.audio.pause();
    this.audio.removeAttribute("src");
    if (window.speechSynthesis) speechSynthesis.cancel();
    this.silentT0 = undefined;
    clearTimeout(this.nextTimer);
  }

  startLine() {
    const line = this.lines[this.li];
    this.playing = true;
    $(".play", this.root).textContent = "⏸";
    this.wordIdx = -1;
    this.lineStart = performance.now() / 1000;
    if (this.voice === "recorded" && line.audio) {
      this.audio.src = line.audio;
      this.audio.playbackRate = this.rate;
      this.audio.play().catch(() => this.pause());
    } else if (this.voice === "device" && window.speechSynthesis) {
      const u = new SpeechSynthesisUtterance(line.text);
      u.rate = this.rate;
      const starts = []; let m; const re = /[A-Za-z]+/g; const txt = line.text.replace(/-/g, " ");
      while ((m = re.exec(txt))) starts.push(m.index);
      u.onboundary = (e) => { let i = 0; while (i + 1 < starts.length && starts[i + 1] <= e.charIndex) i++; this.wordIdx = i; this.gotBoundary = true; };
      u.onend = () => this.lineDone();
      this.gotBoundary = false;
      speechSynthesis.speak(u);
    } else {
      this.silentT0 = performance.now() / 1000; this.silentPos = 0;
    }
  }

  lineDone() {
    this.wordIdx = 1e9;
    this.fireBeats();
    if (!this.playing) return;
    clearTimeout(this.nextTimer);
    this.nextTimer = setTimeout(() => {
      if (!this.playing) return;
      if (this.li + 1 < this.lines.length) { this.li++; this.beats = this.beatsOf(this.li); this.showCaption(); this.startLine(); }
      else { this.finish(); }
    }, 550);
  }

  finish() {
    this.pause();
    this.finished = true;
    $(".play", this.root).textContent = "↺";
    $(".explore-btn", this.root).classList.add("pulse");
  }

  currentWord() {
    const line = this.lines[this.li];
    if (!this.playing && this.wordIdx === 1e9) return 1e9;
    if (this.voice === "recorded" && line.audio && line.words && this.audio.src) {
      const t = this.audio.currentTime + 0.12;
      let i = -1; while (i + 1 < line.words.length && line.words[i + 1][1] <= t) i++;
      return Math.max(i, this.wordIdx === 1e9 ? 1e9 : -1);
    }
    if (this.voice === "device") {
      if (!this.gotBoundary && this.playing) {          // no boundary events on this device: estimate 2.6 words / s
        return Math.floor((performance.now() / 1000 - this.lineStart) * 2.6 * this.rate);
      }
      return this.wordIdx;
    }
    if (this.silentT0 !== undefined) {               // silent: captions at a reading pace, then move on
      const t = (this.playing ? performance.now() / 1000 - this.silentT0 : this.silentPos) * this.rate;
      const n = tok(line.text).length, i = Math.floor(t * 2.4);
      if (i >= n + 2 && this.playing && this.wordIdx !== 1e9) { this.silentT0 = undefined; this.lineDone(); }
      return Math.min(i, n);
    }
    return this.wordIdx;
  }

  fireBeats() {
    const w = this.wordIdx === 1e9 ? 1e9 : this.currentWord();
    for (const b of this.beats || []) if (!b.done && b.w <= w) { b.done = true; for (const a of b.acts) this.act(a, false); }
    return w;
  }

  // ---------------------------------------------------------------- actions
  act(a, instant) {
    const tw = (vals, dur) => {
      if (instant || !dur) { Object.assign(this.state, vals); return; }
      const from = {}; for (const k in vals) from[k] = this.state[k];
      this.tweens.push({ from, to: vals, t0: performance.now() / 1000, dur: dur / this.rate });
    };
    if (a.fig) tw(a.fig, a.dur || 0.5);
    if (a.drop) { this.state.ballT = 0; tw({ ballT: 1 }, a.drop); }
    if (a.stage !== undefined) this.root.querySelectorAll(".stages li").forEach((li, i) => { li.className = i === a.stage ? "on" : i < a.stage ? "done" : ""; });
    if (a.q) { const q = $(".qcard", this.root); q.hidden = false; this.anim(q, instant); }
    if (a.given) this.showGiven(instant);
    if (a.gnote) { const g = $(".given", this.root); const n = div("gnote", g, a.gnote); this.anim(n, instant); }
    if (a.idea) { const row = div("row idea", this.board); if (/\\/.test(a.idea)) tex(row, a.idea); else row.textContent = a.idea; this.addRow(row, instant, false); }
    if (a.work) this.workRow(a, instant);
    if (a.text) { const row = div("row textrow", this.board, a.text); row.style.color = COLOR[a.color] || COLOR.ink; this.addRow(row, instant, true); }
    if (a.card) { const c = div("row card", this.board, a.card); c.style.borderColor = COLOR[a.color] || COLOR.blue; this.addRow(c, instant, false); }
    if (a.answer) { const c = div("row answer", this.board, a.answer); this.addRow(c, instant, false); }
    if (a.terms) this.termsCard(instant);
    if (a.bars) { this.barsOn = true; this.renderBars(); }
    if (a.full) this.fullWorking(instant);
  }

  anim(el, instant) { if (!instant) { el.classList.remove("enter"); void el.offsetWidth; el.classList.add("enter"); } }

  addRow(row, instant, dimOthers) {
    if (dimOthers) this.board.querySelectorAll(".row.work").forEach((r) => r.classList.add("old"));
    this.anim(row, instant);
    this.reveal(row, instant);
  }

  reveal(el, instant) {
    // the board scrolls by itself (wide screens); on a phone the page scrolls just enough to keep the new row above
    // the caption dock. Never scrollIntoView: it moved the whole page and hid the tabs.
    requestAnimationFrame(() => {
      const b = this.board;
      if (b.scrollHeight > b.clientHeight + 2 && getComputedStyle(b).overflowY !== "visible") {
        b.scrollTo({ top: b.scrollHeight, behavior: instant ? "auto" : "smooth" });
      } else if (!instant) {
        const r = el.getBoundingClientRect(), dock = $(".dock", this.root).getBoundingClientRect().top;
        if (r.bottom > dock - 12) window.scrollBy({ top: r.bottom - dock + 24, behavior: "smooth" });
      }
    });
  }

  workRow(a, instant) {
    const row = div("row work", this.board);
    const m = div("math", row); tex(m, a.work, true); m.dataset.tex = a.work;
    if (a.color) m.style.color = COLOR[a.color];
    if (a.box) m.classList.add("boxed");
    for (const n of a.note || []) div("note", row, n);
    this.addRow(row, instant, true);
    row.classList.remove("old");
    this.fitMath(m);
  }

  fitMath(m) {
    // a long equation on a narrow screen: first shrink (to 80 %), then break it at its top-level "=" signs into
    // aligned lines (as a teacher would on a board), then shrink again (to 65 %) - never scroll sideways
    const src = m.dataset.tex;
    if (src && m.dataset.broken) { tex(m, src, true); delete m.dataset.broken; }
    m.style.fontSize = "";
    const shrink = (lo) => { let k = 1; while (m.scrollWidth > m.clientWidth + 1 && k > lo) { k -= 0.05; m.style.fontSize = (k * 100).toFixed(0) + "%"; } };
    shrink(0.81);
    if (m.scrollWidth > m.clientWidth + 1 && src && !/\\begin\{aligned\}/.test(src)) {
      const parts = [], cur = []; let depth = 0;
      for (const ch of src) {
        if (ch === "{") depth++; if (ch === "}") depth--;
        if (ch === "=" && depth === 0) { parts.push(cur.join("")); cur.length = 0; } else cur.push(ch);
      }
      parts.push(cur.join(""));
      if (parts.length > 1) {
        const body = parts[0].trim() === "" ? "&= " + parts.slice(1).join(" \\\\ &= ") : parts[0] + " &= " + parts.slice(1).join(" \\\\ &= ");
        tex(m, "\\begin{aligned}" + body + "\\end{aligned}", true);
        m.dataset.broken = "1";
        m.style.fontSize = "";
        shrink(0.66);
      }
    }
  }

  showGiven(instant) {
    const g = $(".given", this.root), L = this.L;
    g.hidden = false; g.innerHTML = "";
    div("ghead", g, "Given");
    for (const [p, si] of L.given) {
      const r = div("grow", g);
      tex(div("gp", r), p);
      if (si) { div("garrow", r, "→"); tex(div("gsi", r), si); }
    }
    const f = div("grow find", g); div("fl", f, "Find:"); tex(div("gp", f), L.find);
    this.anim(g, instant);
  }

  termsCard(instant) {
    const c = div("row terms", this.board);
    for (const [t, s] of [["P", "pressure"], ["\\tfrac12\\rho v^2", "kinetic energy per unit volume"], ["\\rho g h", "potential energy per unit volume"]]) {
      const r = div("term", c); tex(div("tt", r), t); div("ts", r, s);
    }
    div("tfoot", c, "Faster flow → more ½ρv² → less P. That is why blowing between two sheets of paper pulls them together.");
    this.addRow(c, instant, false);
  }

  fullWorking(instant) {
    this.board.querySelectorAll(".row.work").forEach((r) => r.classList.remove("old"));
    this.board.classList.add("full");
    const h = div("row fullhead", this.board, "Full working: every step above, lit");
    this.addRow(h, instant, false);
  }

  // ---------------------------------------------------------------- Explore mode: sliders drive the live figure
  toggleExplore() {
    const ex = $(".explore", this.root), L = this.L;
    if (!ex.hidden) { ex.hidden = true; this.root.classList.remove("exploring"); return; }
    this.pause();
    if (!this.finished) this.jump(this.lines.length - 1, false);
    for (const b of this.beatsOf(this.lines.length - 1)) for (const a of b.acts) this.act(a, true);
    this.finished = true;
    $(".explore-btn", this.root).classList.remove("pulse");
    this.root.classList.add("exploring");
    ex.hidden = false; ex.innerHTML = "";
    div("exhead", ex, "Explore");
    div("exintro", ex, L.explore.intro);
    if (L.figure === "Wing") Object.assign(this.state, { mass: 3.3e5, speed: 960 });
    if (L.figure === "Syringes") Object.assign(this.state, { x1: 60 });
    for (const s of L.explore.sliders) {
      const row = div("slider", ex);
      const lab = document.createElement("label"); lab.htmlFor = "sl-" + s.key; row.appendChild(lab);
      const name = document.createElement("span"); name.textContent = s.label; lab.appendChild(name);
      const val = document.createElement("b"); lab.appendChild(val);
      const inp = document.createElement("input");
      Object.assign(inp, { type: "range", id: "sl-" + s.key, min: s.min, max: s.max, step: s.step, value: this.state[s.key] });
      row.appendChild(inp);
      const upd = () => { this.state[s.key] = +inp.value; val.textContent = s.fmt(+inp.value); this.readout(); };
      inp.oninput = upd; upd();
    }
    this.readoutEl = div("readout", ex);
    if (L.figure === "BernoulliPipe") { this.state.flow = 1; this.barsOn = true; }
    this.readout();
    if (window.innerWidth < 860) ex.scrollIntoView({ block: "start", behavior: "smooth" });
  }

  readout() {
    const s = this.state, out = this.readoutEl, F = this.L.figure;
    if (!out) return;
    out.innerHTML = "";
    const line = (t) => tex(div("ro", out), t);
    if (F === "BernoulliPipe") {
      const p = this.bernoulli();
      line(`v_2 = v_1\\Big(\\dfrac{A_1}{A_2}\\Big) = ${p.v2.toFixed(2)}\\ \\mathrm{m/s}`);
      line(`P_2 = P_1 + \\tfrac12\\rho(v_1^2 - v_2^2) + \\rho g(h_1 - h_2) = ${(p.P2 / 1000).toFixed(1)}\\ \\mathrm{kPa}`);
      if (p.P2 < 0) div("warn", out, "P₂ is below atmospheric pressure here: water would be sucked in, or air drawn out of solution.");
      this.renderBars();
    }
    if (F === "TorricelliTank") {
      const p = this.fig.physics(s);
      line(`v_1 = \\sqrt{2gh + 2(P-P_a)/\\rho} = ${p.v.toFixed(2)}\\ \\mathrm{m/s}`);
      line(`\\text{open tank only: } \\sqrt{2gh} = ${Math.sqrt(2 * 9.8 * p.h).toFixed(2)}\\ \\mathrm{m/s}`);
    }
    if (F === "Syringes") {
      const r = (s.d2 / 34) ** 2;
      line(`\\dfrac{A_2}{A_1} = \\Big(\\dfrac{d_2}{d_1}\\Big)^2 = ${r.toFixed(2)}`);
      line(`F_2 = 10 \\times ${r.toFixed(2)} = ${(10 * r).toFixed(1)}\\ \\mathrm{N}`);
      line(`x_2 = x_1 \\div ${r.toFixed(2)} = ${(s.x1 / 10 / r).toFixed(2)}\\ \\mathrm{cm}\\quad(x_1 = ${(s.x1 / 10).toFixed(1)}\\ \\mathrm{cm})`);
    }
    if (F === "Wing") {
      const dP = s.mass * 9.8 / 500, v = s.speed / 3.6, f = dP / (1.2 * v * v);
      s.frac = f;
      line(`\\Delta P = \\dfrac{mg}{A} = ${dP.toFixed(0)}\\ \\mathrm{Pa}`);
      line(`\\dfrac{v_2 - v_1}{v_{av}} = \\dfrac{\\Delta P}{\\rho v^2} = ${f.toFixed(3)}\\ \\ (${(100 * f).toFixed(1)}\\,\\%)`);
    }
  }

  bernoulli() {          // water, P1 = 30 kPa gauge at section 1 (height 1 m); 100 px of rise = 1 m
    const s = this.state, rho = 1000, g = 9.8, P1 = 30e3, h1 = 1.0, h2 = 1.0 + s.rise / 100, v2 = s.v1 / (s.ratio ** 2);
    const P2 = P1 + 0.5 * rho * (s.v1 ** 2 - v2 ** 2) + rho * g * (h1 - h2);
    return { P1, P2, v2, K1: 0.5 * rho * s.v1 ** 2, K2: 0.5 * rho * v2 ** 2, U1: rho * g * h1, U2: rho * g * h2 };
  }

  renderBars() {
    if (!this.barsOn || this.L.figure !== "BernoulliPipe") return;
    let host = $(".bars", this.root);
    if (!host) { host = div("bars", $(".col-left", this.root)); }
    const p = this.bernoulli(), tot = p.P1 + p.K1 + p.U1, max = Math.max(tot, p.P2 + p.K2 + p.U2) * 1.05;
    const col = (name, parts) => {
      const c = div("bcol"); div("bname", c, name);
      const stack = div("bstack", c);
      for (const [v, cls, lab] of parts) { const seg = div("seg " + cls, stack); seg.style.height = Math.max(0, 100 * v / max) + "%"; seg.title = lab; }
      div("btot", c, (parts.reduce((a, b) => a + b[0], 0) / 1000).toFixed(1) + " kPa");
      return c;
    };
    host.innerHTML = "";
    div("bhead", host, "Energy per unit volume: the totals match");
    const row = div("brow", host);
    row.appendChild(col("section 1", [[p.U1, "u", "ρgh"], [p.K1, "k", "½ρv²"], [Math.max(p.P1, 0), "p", "P"]]));
    row.appendChild(col("section 2", [[p.U2, "u", "ρgh"], [p.K2, "k", "½ρv²"], [Math.max(p.P2, 0), "p", "P"]]));
    const key = div("bkey", host);
    key.innerHTML = '<span class="p">P</span><span class="k">½ρv²</span><span class="u">ρgh</span>';
  }

  // ---------------------------------------------------------------- per frame
  frame(now, manual) {
    const dt = Math.min(0.05, (now - this.last) / 1000); this.last = now;
    if (this.L) {
      if (this.playing) this.fireBeats();
      // one clock for tweens (performance.now, as when they start) and progress clamped to 0..1: the frame
      // timestamp can lag the moment a beat fired, and a negative progress squared made the syringe fly off
      const t = performance.now() / 1000;
      this.tweens = this.tweens.filter((tw) => {
        const k = Math.max(0, Math.min(1, (t - tw.t0) / tw.dur)), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        for (const key in tw.to) this.state[key] = tw.from[key] + (tw.to[key] - tw.from[key]) * e;
        return k < 1;
      });
      this.drawFig(this.playing || this.root.classList.contains("exploring") || this.state.flow ? dt : 0);
      this.highlightCaption();
      this.updatePos();
    }
    if (!manual) requestAnimationFrame((t) => this.frame(t));
  }

  qa() {
    const out = [], fb = $(".figbox", this.root).getBoundingClientRect();
    const labs = [...this.root.querySelectorAll(".fig-label")].filter((e) => +getComputedStyle(e).opacity > 0.5);
    const R = labs.map((e) => e.getBoundingClientRect());
    for (let i = 0; i < R.length; i++) {
      const a = R[i];
      if (a.left < fb.left - 1 || a.right > fb.right + 1 || a.top < fb.top - 1 || a.bottom > fb.bottom + 1) out.push("outside figure: " + labs[i].textContent.slice(0, 20));
      for (let j = i + 1; j < R.length; j++) {
        const b = R[j], w = Math.min(a.right, b.right) - Math.max(a.left, b.left) + 3, h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) + 2;
        if (w > 0 && h > 0) out.push("overlap: " + labs[i].textContent.slice(0, 16) + " | " + labs[j].textContent.slice(0, 16));
      }
    }
    this.root.querySelectorAll(".row .math").forEach((m) => { if (m.scrollWidth > m.clientWidth + 2) out.push("row scrolls sideways: " + m.textContent.slice(0, 30) + ` [${m.scrollWidth}/${m.clientWidth} fs=${m.style.fontSize} br=${m.dataset.broken || 0}]`); });
    if (document.documentElement.scrollWidth > window.innerWidth + 1) out.push("page scrolls sideways");
    return out;
  }

  drawFig(dt) { this.fig.draw(this.state, dt); this.fig.placeLabels(this.fig.labels(this.state)); }

  showCaption() {
    const c = $(".caption", this.root), line = this.lines[this.li];
    c.innerHTML = "";
    const parts = line.text.split(/([A-Za-z]+)/);
    this.capWords = [];
    for (const p of parts) {
      if (!p) continue;
      const s = document.createElement("span");
      s.textContent = p;
      if (/^[A-Za-z]+$/.test(p)) { s.className = "w"; this.capWords.push(s); }
      c.appendChild(s);
    }
    // the hyphen split: "work-energy" is two words in the timings
  }

  highlightCaption() {
    if (!this.capWords) return;
    const w = this.playing ? this.currentWord() : this.wordIdx;
    if (w === this.lastCap) return;
    this.lastCap = w;
    this.capWords.forEach((s, i) => { s.classList.toggle("said", i <= w && w < 1e9); s.classList.toggle("now", i === w); });
  }

  updatePos() {
    if (!this.lines) return;
    $(".pos", this.root).textContent = `step ${this.li + 1} / ${this.lines.length}`;
    let f = 0;
    if (this.voice === "recorded" && this.audio.duration) f = this.audio.currentTime / this.audio.duration;
    $(".bar", this.root).style.width = (100 * (this.li + f) / this.lines.length) + "%";
  }
}

// ---------------------------------------------------------------- boot (deep link: #bernoulli, #torricelli ...)
window.addEventListener("DOMContentLoaded", () => {
  const P = new Player(document.getElementById("app"));
  window.player = P;
  const id = (location.hash || "").slice(1);
  const i = Math.max(0, LESSONS.findIndex((L) => L.id === id));
  P.open(i);
  // test hook for screenshots (local only): ?lesson=boeing&line=4&explore=1
  const q = new URLSearchParams(location.search);
  if (q.get("lesson")) {
    P.open(LESSONS.findIndex((L) => L.id === q.get("lesson")));
    const li = +(q.get("line") || 0);
    P.jump(li, false);
    if (q.get("end")) for (const b of P.beatsOf(li)) for (const a of b.acts) P.act(a, true);
    if (q.get("explore")) P.toggleExplore();
    const t = q.get("t"); if (t) Object.assign(P.state, JSON.parse(t));
    P.tweens = []; P.drawFig(0);
    if (q.get("autoplay")) {                         // QA: play a whole lesson (silent mode runs on the page clock)
      P.voice = q.get("voice") || "silent"; $(".voice", P.root).value = P.voice;
      P.jump(0, true);
      setInterval(() => P.frame(performance.now(), true), 33);   // timers follow headless virtual time; rAF does not
      const iv = setInterval(() => {
        if (!P.finished) return;
        clearInterval(iv);
        const qa = document.createElement("pre"); qa.id = "qa";
        qa.textContent = JSON.stringify({ finished: true, step: P.li + 1, rows: P.board.querySelectorAll(".row").length,
          work: P.board.querySelectorAll(".row.work").length, pending: P.beats.filter((b) => !b.done).length, problems: P.qa(),
          state: Object.fromEntries(Object.entries(P.state).map(([k, v]) => [k, Math.round(v * 100) / 100])) });
        document.body.appendChild(qa);
      }, 500);
    }
    if (q.get("check")) setTimeout(() => {           // QA: overlapping labels, labels leaving the figure, wide rows
      const qa = document.createElement("pre"); qa.id = "qa"; qa.textContent = JSON.stringify(P.qa()); document.body.appendChild(qa);
    }, 900);
  }
});
