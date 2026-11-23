/* Physics labs: bigger interactive pieces a note can place with a block  {"type": "lab", "lab": "<name>", "params": {...}}.
   Each lab is self-contained: mount(host, params) builds its own controls inside host and draws with the notes' theme
   colours (CSS variables), so light and dark both work. Registry: window.QXLabs[name] = {mount}. */
(function () {
    'use strict';
    const LABS = window.QXLabs = window.QXLabs || {};
    const css = (el, v, fb) => (getComputedStyle(el).getPropertyValue(v) || '').trim() || fb;
    const reduce = () => window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    const h = (tag, attrs, html) => { const e = document.createElement(tag); Object.assign(e, attrs || {}); if (html != null) e.innerHTML = html; return e; };

    /* ------------------------------------------------------------------------------------------------------------
       rolling_race: a ring, a disc and a solid sphere roll (without slipping) down the same ramp from rest.
       a = g sinθ / (1 + I/MR²): mass and radius cancel, only how the mass is spread (I/MR²) decides the winner.
       Energy at the bottom: mgh = ½Mv² (moving) + ½Iω² (spinning); the spinning share is β/(1+β), β = I/MR².
       ------------------------------------------------------------------------------------------------------------ */
    const BODIES = [
        { key: 'ring', name: 'Ring', beta: 1, I: 'MR^2' },
        { key: 'disc', name: 'Disc', beta: 0.5, I: '\\tfrac12 MR^2' },
        { key: 'sphere', name: 'Solid sphere', beta: 0.4, I: '\\tfrac25 MR^2' }
    ];
    const G = 9.8, L = 2.0;   // ramp length (m)

    LABS.rolling_race = {
        mount(host, p) {
            p = p || {};
            let theta = p.theta || 20, heavy = false, big = false, picked = null, t0 = null, raf = 0, done = false, slow = false;
            host.innerHTML = '';
            host.classList.add('lab-race');
            const ask = h('div', { className: 'lab-ask' },
                `<p class="lab-q"><b>Predict first:</b> all three start together from rest at the top of the same ramp. Which reaches the bottom first?</p>`);
            const picks = h('div', { className: 'lab-picks', role: 'group' });
            [...BODIES.map(b => [b.key, b.name]), ['tie', 'All together']].forEach(([k, n]) => {
                const bt = h('button', { type: 'button', className: 'lab-btn', textContent: n });
                bt.dataset.k = k;
                bt.onclick = () => { picked = k; [...picks.children].forEach(c => c.setAttribute('aria-pressed', String(c === bt))); go.disabled = false; };
                bt.setAttribute('aria-pressed', 'false');
                picks.appendChild(bt);
            });
            ask.appendChild(picks);
            const cv = h('canvas', { className: 'lab-canvas' });
            const row = h('div', { className: 'lab-row' });
            const go = h('button', { type: 'button', className: 'lab-btn lab-go', textContent: '▶ Race', disabled: true });
            const again = h('button', { type: 'button', className: 'lab-btn', textContent: '↺ Reset' });
            const slowBt = h('button', { type: 'button', className: 'lab-btn', textContent: 'Slow motion' });
            slowBt.setAttribute('aria-pressed', 'false');
            row.append(go, again, slowBt);
            const ctl = h('div', { className: 'lab-ctl' });
            const angle = h('label', { className: 'lab-slider' }, `<span>Ramp angle θ</span><input type="range" min="10" max="40" step="1" value="${theta}"><b></b>`);
            const tog = h('div', { className: 'lab-toggles' });
            const heavyBt = h('button', { type: 'button', className: 'lab-btn', textContent: 'Make the ring 5× heavier' });
            const bigBt = h('button', { type: 'button', className: 'lab-btn', textContent: 'Make the disc 2× bigger' });
            heavyBt.setAttribute('aria-pressed', 'false'); bigBt.setAttribute('aria-pressed', 'false');
            tog.append(heavyBt, bigBt);
            ctl.append(angle, tog);
            const table = h('div', { className: 'lab-table' });
            const why = h('div', { className: 'lab-why', hidden: true });
            host.append(ask, cv, row, ctl, table, why);

            const accel = b => G * Math.sin(theta * Math.PI / 180) / (1 + b.beta);
            const tEnd = b => Math.sqrt(2 * L / accel(b));
            const order = () => [...BODIES].sort((a, b) => tEnd(a) - tEnd(b));

            function info() {
                const tex = s => (window.katex ? katex.renderToString(s, { throwOnError: false }) : s);
                table.innerHTML = `<table><thead><tr><th>Body</th><th>${tex('I')}</th><th>time</th><th>energy in spin</th></tr></thead><tbody>` +
                    BODIES.map(b => `<tr><th>${b.name}${b.key === 'ring' && heavy ? ' (5× mass)' : ''}${b.key === 'disc' && big ? ' (2× radius)' : ''}</th>
                        <td>${tex(b.I)}</td><td>${tEnd(b).toFixed(2)} s</td>
                        <td><span class="lab-bar"><i style="width:${(100 * b.beta / (1 + b.beta)).toFixed(0)}%"></i></span> ${(100 * b.beta / (1 + b.beta)).toFixed(0)}%</td></tr>`).join('') +
                    `</tbody></table>`;
                angle.querySelector('b').textContent = `${theta}°`;
            }

            function size() {
                const w = Math.min(host.clientWidth || 340, 640), dpr = window.devicePixelRatio || 1;
                cv.width = w * dpr; cv.height = w * 0.62 * dpr; cv.style.width = w + 'px'; cv.style.height = (w * 0.62) + 'px';
                return { w, H: w * 0.62, dpr };
            }

            function draw(t) {
                const { w, H, dpr } = size(), c = cv.getContext('2d');
                c.setTransform(dpr, 0, 0, dpr, 0, 0);
                const ink = css(host, '--ink', '#22357A'), soft = css(host, '--pencil', '#6B6F7A'), paper = css(host, '--paper', '#FCFAF4');
                const col = { ring: css(host, '--red', '#C0392B'), disc: css(host, '--fig-v', '#2B59C3'), sphere: css(host, '--green', '#1E7B4E') };
                c.fillStyle = paper; c.fillRect(0, 0, w, H);
                const th = theta * Math.PI / 180, lanes = 3, laneH = (H - 16) / lanes;
                BODIES.forEach((b, i) => {
                    // each lane: its own copy of the same ramp, drawn at the true angle and scaled to fit the lane
                    const top = 8 + i * laneH, x0 = 14, x1 = w - 14;
                    const run = x1 - x0, rise = Math.min(laneH - 18, run * Math.tan(th));
                    const scaleTan = rise / run;   // drawn slope (steeper angle looks steeper, capped to fit the lane)
                    const yTop = top + 4, yBot = yTop + rise;
                    c.strokeStyle = soft; c.lineWidth = 1.5;
                    c.beginPath(); c.moveTo(x0, yTop); c.lineTo(x1, yBot); c.lineTo(x0, yBot); c.closePath(); c.stroke();
                    c.setLineDash([4, 4]); c.beginPath(); c.moveTo(x1 - 2, yBot - 14); c.lineTo(x1 - 2, yBot); c.stroke(); c.setLineDash([]);
                    const r = (b.key === 'disc' && big ? 2 : 1) * Math.max(6, Math.min(11, laneH * 0.16));
                    const tt = t == null ? 0 : Math.min(t, tEnd(b)), s = 0.5 * accel(b) * tt * tt;   // metres along the ramp
                    const f = s / L, len = Math.hypot(run, rise);
                    const px = x0 + f * run, py = yTop + f * rise;
                    const nx = scaleTan / Math.hypot(1, scaleTan), ny = -1 / Math.hypot(1, scaleTan);   // normal to the slope
                    const cx = px + nx * r, cy = py + ny * r;
                    const turn = (f * len) / r;                     // rolling without slipping: angle = distance / radius
                    c.save(); c.translate(cx, cy); c.rotate(turn);
                    c.strokeStyle = col[b.key]; c.fillStyle = col[b.key]; c.lineWidth = b.key === 'ring' ? 3 : 1.5;
                    c.beginPath(); c.arc(0, 0, r, 0, 2 * Math.PI);
                    if (b.key === 'ring') c.stroke();
                    else { c.globalAlpha = b.key === 'sphere' ? 0.85 : 0.35; c.fill(); c.globalAlpha = 1; c.stroke(); }
                    c.strokeStyle = b.key === 'sphere' ? paper : col[b.key]; c.lineWidth = 1.5;
                    c.beginPath(); c.moveTo(0, 0); c.lineTo(r, 0); c.stroke();   // a spoke, so you can see it spin
                    c.restore();
                    c.fillStyle = ink; c.font = '600 12px system-ui, sans-serif';
                    c.fillText(b.name + (t != null && tt >= tEnd(b) ? `  ${tEnd(b).toFixed(2)} s` : ''), x0 + 2, yBot - 4 > yTop + 26 ? yBot - 4 : yTop + rise + 14);
                });
            }

            function frame(now) {
                if (t0 == null) t0 = now;
                const t = (now - t0) / 1000 * (slow ? 0.35 : 1);
                draw(t);
                if (t < tEnd(order()[2])) raf = requestAnimationFrame(frame);
                else finish();
            }
            function finish() {
                done = true; draw(99);
                const win = order()[0], right = picked === win.key;
                why.hidden = false;
                why.innerHTML = `<p><b>${right ? 'Right!' : 'Not quite.'} The ${win.name.toLowerCase()} wins, then the ${order()[1].name.toLowerCase()}, then the ${order()[2].name.toLowerCase()}.</b></p>
                    <p>All three start with the same height, so the same energy per kilogram. At the bottom that energy is split between <b>moving forward</b> and <b>spinning</b>.
                    The ring keeps all its mass at the rim (${tex2('I=MR^2')}), so half its energy goes into spinning and less is left for speed.
                    The sphere keeps its mass close to the axis (${tex2('I=\\tfrac25MR^2')}), so only 2/7 goes into spin: it wins.</p>
                    <p>Try making the ring heavier or the disc bigger: <b>the times do not change</b>. Mass and radius cancel; only how the mass is spread, ${tex2('I/MR^2')}, decides the race:</p>
                    <p class="lab-eq">${tex2('a=\\dfrac{g\\sin\\theta}{1+I/MR^2}', true)}</p>`;
            }
            const tex2 = (s, d) => (window.katex ? katex.renderToString(s, { throwOnError: false, displayMode: !!d }) : s);
            function reset() { cancelAnimationFrame(raf); t0 = null; done = false; why.hidden = true; draw(null); info(); }

            go.onclick = () => { if (!picked) return; reset(); if (reduce()) { finish(); return; } raf = requestAnimationFrame(frame); };
            again.onclick = reset;
            slowBt.onclick = () => { slow = !slow; slowBt.setAttribute('aria-pressed', String(slow)); };
            angle.querySelector('input').oninput = e => { theta = +e.target.value; reset(); };
            heavyBt.onclick = () => { heavy = !heavy; heavyBt.setAttribute('aria-pressed', String(heavy)); reset(); };
            bigBt.onclick = () => { big = !big; bigBt.setAttribute('aria-pressed', String(big)); reset(); };
            if (window.ResizeObserver) new ResizeObserver(() => { if (!raf || done) draw(done ? 99 : null); }).observe(host);
            reset();
        }
    };
})();
