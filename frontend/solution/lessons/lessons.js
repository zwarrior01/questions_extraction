/* Lesson pages ("Understand it"): teacher-style lessons written by ChatGPT, one per idea, drawn from JSON.
   Host: tells the app qx-solution:ready | :missing | :done, like the solution pages.
   URL:  lessons/?q=<question uuid or short id>   the lessons that explain this question (first one open)
         lessons/?t=<chapter>/<topic>[&l=<lesson id>]   one topic
         lessons/                                   all chapters
         [&embed=1] (inside the app)  [&theme=dark|light]
   Data: data/q/<bucket>.json, data/<chapter>/<topic>.json, data/index.json (built by scripts/build_lessons.py);
   pictures: LESSON_TEMPLATES (templates.js). Formulas: KaTeX. */
(() => {
    const qp = new URLSearchParams(location.search);
    if (qp.get('embed') === '1') document.body.classList.add('embed');
    const app = document.getElementById('app');
    const ok = (s) => typeof s === 'string' && /^[A-Za-z0-9_\-/]{2,120}$/.test(s);

    // ---- the app around the page (WebView channel QXNotesHost, or the parent window on web) ----
    function tellHost(msg) {
        try { if (window.parent && window.parent !== window) window.parent.postMessage(msg, '*'); } catch (e) { /* ignore */ }
        try { if (window.QXNotesHost && window.QXNotesHost.postMessage) window.QXNotesHost.postMessage(JSON.stringify(msg)); } catch (e) { /* ignore */ }
    }
    let told = false;
    function watchEnd() {   // 'done' once the student has scrolled to the end of a lesson
        const check = () => {
            if (told) return;
            if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 40) { told = true; tellHost({ type: 'qx-solution:done' }); }
        };
        window.addEventListener('scroll', check, { passive: true }); setTimeout(check, 400);
    }

    // ---- text + formulas ----
    const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const tex = (s, display) => {
        try { return window.katex ? katex.renderToString(s, { displayMode: display, throwOnError: false, strict: false }) : esc(s); }
        catch { return esc(s); }
    };
    const md = (s) => String(s ?? '').split(/(\$[^$]+\$)/g).map((part) =>
        part.length > 2 && part.startsWith('$') && part.endsWith('$') ? tex(part.slice(1, -1), false)
            : esc(part).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')).join('');
    const disp = (m, boxed) => `<div class="math${boxed ? ' boxed' : ''}">${tex(m, true)}</div>`;

    // ---- numbers: plain maths in x for sliders, readouts and graphs ----
    function fn(expr) {
        const src = String(expr).replace(/\^/g, '**');
        if (!/^[0-9x+\-*/().\s,a-z]*$/i.test(src) || /[a-wyz]{2,}(?!\()/i.test(src.replace(/sqrt|sin|cos|tan|log|exp|pi|abs/g, ''))) return () => NaN;
        try { return new Function('x', 'const {sqrt,sin,cos,tan,log,exp,abs,PI:pi}=Math; return (' + src + ');'); } catch { return () => NaN; }
    }
    const f2 = (v) => (Math.round(v * 1000) / 1000).toString();

    function picture(b, x) {
        const t = window.LESSON_TEMPLATES && LESSON_TEMPLATES[b.template];
        if (!t) return '';
        try { return t(b.params || {}, b.labels || {}, x); } catch { return ''; }
    }
    function graph(b) {
        const f = fn(b.expr), x0 = b.x.min, x1 = b.x.max, pts = [];
        for (let i = 0; i <= 100; i++) { const x = x0 + ((x1 - x0) * i) / 100, y = f(x); if (isFinite(y)) pts.push([x, y]); }
        if (!pts.length) return '';
        const ys = pts.map((p) => p[1]), y0 = Math.min(0, ...ys), y1 = Math.max(...ys) * 1.1 || 1;
        const X = (x) => 40 + ((x - x0) / (x1 - x0)) * 290, Y = (y) => 170 - ((y - y0) / (y1 - y0)) * 150;
        const t = (x, y, s, a = 'middle', sz = 11) => `<text x="${x}" y="${y}" text-anchor="${a}" style="fill:var(--muted);font-size:${sz}px">${s}</text>`;
        return `<svg class="fig" viewBox="0 0 340 205" role="img" aria-label="${esc(b.y.label)} against ${esc(b.x.label)}">
            <line x1="40" y1="170" x2="332" y2="170" style="stroke:var(--muted)"/><line x1="40" y1="20" x2="40" y2="170" style="stroke:var(--muted)"/>
            <polyline points="${pts.map((p) => X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1)).join(' ')}" style="fill:none;stroke:var(--blue);stroke-width:2.5"/>
            ${t(40, 186, f2(x0))}${t(330, 186, f2(x1))}${t(34, Y(y1 / 1.1) + 4, f2(y1 / 1.1), 'end')}${t(34, 174, f2(y0), 'end')}
            ${t(186, 200, esc(b.x.label), 'middle', 12)}<text x="12" y="95" transform="rotate(-90 12 95)" text-anchor="middle" style="fill:var(--muted);font-size:12px">${esc(b.y.label)}</text></svg>`;
    }

    // ---- blocks ----
    let uid = 0; const after = [];
    function block(b) {
        const T = b.type;
        if (T === 'hook' || T === 'text') return `<div class="blk"><p>${md(b.text)}</p></div>`;
        if (T === 'visual') { const p = picture(b, 0); return p ? `<div class="blk card">${p}${b.caption ? `<div class="cap">${md(b.caption)}</div>` : ''}</div>` : ''; }
        if (T === 'visual_request') return '';   // a picture not drawn yet: the lesson reads fine without it
        if (T === 'compare') return `<div class="blk card"><div class="tbl"><table><tr>${b.columns.map((c) => `<th>${md(c)}</th>`).join('')}</tr>${b.rows.map((r) => `<tr>${r.map((c) => `<td>${md(c)}</td>`).join('')}</tr>`).join('')}</table></div>${b.summary ? `<p class="sum">${md(b.summary)}</p>` : ''}</div>`;
        if (T === 'derive') return `<div class="blk card"><div class="lbl">Prove it</div>${b.intro ? `<p>${md(b.intro)}</p>` : ''}${(b.steps || []).map((s, i) => `<div class="step"><b>Step ${i + 1}: ${md(s.title)}</b>${s.text ? `<span>${md(s.text)}</span>` : ''}${s.math ? disp(s.math, s.boxed) : ''}</div>`).join('')}</div>`;
        if (T === 'apply') return `<div class="blk card"><div class="lbl">Apply it</div>${b.text ? `<p>${md(b.text)}</p>` : ''}${(b.math || []).map((m) => disp(m)).join('')}${b.result ? `<p class="result">${md(b.result)}</p>` : ''}</div>`;
        if (T === 'explore') {
            if (!picture(b, b.slider.start ?? b.slider.min) && !(b.readouts || []).length) return '';
            const id = 'ex' + uid++, sl = b.slider; after.push(() => wireExplore(id, b));
            return `<div class="blk card slider" id="${id}"><div class="lbl">Play with it</div><div class="pic"></div><label>${esc(sl.label)}: <b class="val"></b>
                <input type="range" min="${sl.min}" max="${sl.max}" step="${sl.step || 0.01}" value="${sl.start ?? sl.min}"></label><div class="ros"></div>${b.note ? `<div class="cap">${md(b.note)}</div>` : ''}</div>`;
        }
        if (T === 'graph') { const g = graph(b); return g ? `<div class="blk card"><div class="lbl">See the pattern</div>${g}${b.note ? `<div class="cap">${md(b.note)}</div>` : ''}</div>` : ''; }
        if (T === 'remember') return `<div class="blk card remember"><div class="lbl">Remember for the exam</div><ul>${b.points.map((p) => `<li>${md(p)}</li>`).join('')}</ul></div>`;
        if (T === 'check') {
            const id = 'ck' + uid++; after.push(() => wireCheck(id, b));
            return `<div class="blk card" id="${id}"><div class="lbl">Test yourself</div><p>${md(b.q)}</p><div class="opts">${b.options.map((o, i) => `<button type="button" data-i="${i}">${String.fromCharCode(65 + i)}. ${md(o)}</button>`).join('')}</div><div class="why" hidden>${md(b.why)}</div></div>`;
        }
        if (T === 'takeaway') return `<div class="blk take"><b>Key takeaway:</b> ${md(b.text)}</div>`;
        return '';
    }
    function wireExplore(id, b) {
        const el = document.getElementById(id); if (!el) return;
        const inp = el.querySelector('input'), cols = ['var(--blue)', 'var(--accent)', 'var(--green)', 'var(--muted)'];
        const ros = b.readouts || [];
        const maxes = ros.map((r) => { let m = 0; for (let i = 0; i <= 50; i++) { const v = fn(r.expr)(b.slider.min + ((b.slider.max - b.slider.min) * i) / 50); if (isFinite(v)) m = Math.max(m, v); } return m || 1; });
        const draw = () => {
            const x = +inp.value; el.querySelector('.val').textContent = f2(x);
            el.querySelector('.pic').innerHTML = picture(b, x);
            el.querySelector('.ros').innerHTML = ros.map((r, i) => { const v = fn(r.expr)(x); return `<div class="ro"><div class="row"><span>${esc(r.label)}</span><b>${isFinite(v) ? f2(v) : '–'} ${esc(r.unit || '')}</b></div><div class="bar"><span style="width:${isFinite(v) ? Math.max(0, Math.min(100, (v / maxes[i]) * 100)) : 0}%;background:${cols[i % 4]}"></span></div></div>`; }).join('');
        };
        inp.addEventListener('input', draw); draw();
    }
    function wireCheck(id, b) {
        const el = document.getElementById(id); if (!el) return;
        el.querySelectorAll('.opts button').forEach((btn) => btn.addEventListener('click', () => {
            el.querySelectorAll('.opts button').forEach((x) => { x.classList.remove('ok', 'no'); if (+x.dataset.i === b.answer) x.classList.add('ok'); });
            if (+btn.dataset.i !== b.answer) btn.classList.add('no');
            el.querySelector('.why').hidden = false;
        }));
    }

    // ---- pages ----
    const get = (url) => fetch(url, { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : Promise.reject(r.status)));
    const bucket = (k) => (k.includes('_') ? k.split('_')[0] : k.slice(0, 2)).toLowerCase();
    let index = null;
    const names = async (ch, tp) => {
        try { index = index || await get('data/index.json'); } catch { return [ch, tp]; }
        const c = index.chapters[ch]; const t = c && c.topics.find((x) => x.key === tp);
        return [c ? c.name : ch, t ? t.title : tp];
    };

    async function showTopic(path, mine, startId) {
        const [ch, tp] = path.split('/');
        const data = await get(`data/${ch}/${tp}.json`);
        const [chName, tpName] = await names(ch, tp);
        const L = data.lessons;
        let i = Math.max(0, L.findIndex((x) => x.id === startId));
        const draw = () => {
            const les = L[i]; uid = 0; after.length = 0;
            app.innerHTML = `<div class="crumb"><a href="./">All chapters</a> · ${esc(chName)} · ${esc(tpName)}</div>
                ${L.length > 1 ? `<div class="chips" role="tablist">${L.map((x, k) => `<button type="button" data-k="${k}" class="${mine.includes(x.id) ? 'mine' : ''}" aria-pressed="${k === i}">${k + 1}. ${esc(x.title.length > 34 ? x.title.slice(0, 32) + '…' : x.title)}</button>`).join('')}</div>` : ''}
                <article class="lesson"><div class="doubt">${md(les.doubt)}</div><h1>${md(les.title)}</h1>${les.blocks.map(block).join('')}
                ${(les.also_ask || []).length ? `<div class="card"><div class="lbl">Students also ask</div>${les.also_ask.map((q) => `<details><summary>${md(q.q)}</summary><p>${md(q.a)}</p></details>`).join('')}</div>` : ''}
                ${les.simpler ? `<div class="simpler"><button type="button">Still confused? Explain more simply</button><div class="card" hidden style="margin-top:10px">${md(les.simpler)}</div></div>` : ''}
                <div class="next">${i > 0 ? `<button type="button" data-k="${i - 1}">← ${esc(L[i - 1].title.slice(0, 28))}</button>` : '<span></span>'}${i < L.length - 1 ? `<button type="button" data-k="${i + 1}">${esc(L[i + 1].title.slice(0, 28))} →</button>` : ''}</div></article>`;
            app.querySelectorAll('[data-k]').forEach((btn) => btn.addEventListener('click', () => { i = +btn.dataset.k; draw(); window.scrollTo({ top: 0 }); }));
            const sb = app.querySelector('.simpler button'); if (sb) sb.onclick = () => { sb.nextElementSibling.hidden = false; sb.hidden = true; };
            after.forEach((f) => f());
            const on = app.querySelector('.chips [aria-pressed="true"]'); if (on) on.scrollIntoView({ block: 'nearest', inline: 'center' });
        };
        draw();
    }

    async function showIndex() {
        index = index || await get('data/index.json');
        app.innerHTML = `<h1>Understand it</h1><p class="crumb">Lessons behind every question, one idea at a time.</p><div class="toc">${Object.entries(index.chapters).map(([ch, c]) =>
            `<h2>${esc(c.name)}</h2><ul>${c.topics.map((t) => `<li><a href="?t=${encodeURIComponent(ch + '/' + t.key)}">${esc(t.title)}</a> <span class="crumb">(${t.lessons.length})</span></li>`).join('')}</ul>`).join('')}</div>`;
    }

    async function boot() {
        try {
            const q = qp.get('q'), t = qp.get('t'), l = qp.get('l') || location.hash.slice(1);
            if (q && ok(q)) {
                const m = (await get(`data/q/${bucket(q)}.json`).catch(() => ({})))[q];
                if (!m) { app.innerHTML = '<p class="msg">There is no lesson for this question yet.</p>'; tellHost({ type: 'qx-solution:missing', id: q }); return; }
                await showTopic(m[0], m[1], m[1][0]);
            } else if (t && ok(t) && t.includes('/')) await showTopic(t, [], l);
            else await showIndex();
            tellHost({ type: 'qx-solution:ready', id: qp.get('q') || qp.get('t') || '' });
            watchEnd();
        } catch (e) {
            app.innerHTML = '<p class="msg">Could not load the lesson. Check your connection and try again.</p>';
            tellHost({ type: 'qx-solution:ready', id: '' });
        }
    }
    // KaTeX loads with `defer` before this file, so it is ready here
    boot();
})();
