/* QXExplain: small reusable visual explainers that open under a paragraph ("See it" chips in the notes).
   Every explainer is data only, so a model can fill it and code can check it (notes_core.see_problems):

   word_roots  {word, parts: [{piece, root, lang, meaning}], gloss}        pieces joined = word
   timeline    {title?, events: [{year, to?, when?, label, detail?}], focus?}   year < 0 = BCE; in time order; when = shown
               instead of the year ("6th century CE"); approx / outside_source mark years the check cannot find in the source
   part_whole  {title?, unit, bars: [{label, parts: [{label, value}]}], compare?: part label, note?}
   sort        {prompt, bins: [{id, label}], items: [{text, bin, why?}]}
   step_through {title?, steps: [{show, say}], result?}                  one step at a time; show = the state, say = why
   unit_chain  {start: {value, unit}, factors: [{num: {value, unit}, den: {value, unit}}], result: {value, unit}}
               units are space-separated tokens with powers ("cm^3", "g mol^-1"); code cancels them and checks the result,
               and the quantity engine (math-quantity.js chainProblems) checks that each factor's top and bottom are equal
   scale       {title?, unit?, items: [{label, value, note?}]}            values > 0 on one powers-of-ten line
   compare     {a, b, only_a: [], both: [], only_b: []}                  what is only A, shared, only B
   mnemonic    {title?, phrase?, items: [{word, stands_for}]}             each word starts with the letter of what it stands for

   QXExplain.render(type, data, {inline}) → HTML;  QXExplain.wire(el) adds the interaction;  QXExplain.kinds = chip labels.
   Text fields may use the notes' inline markup ($maths$, **bold**); the host passes its inline() renderer. */
(function () {
    'use strict';
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const KINDS = {
        word_roots: { icon: 'fa-spell-check', label: 'See the word' },
        timeline: { icon: 'fa-timeline', label: 'See the timeline' },
        part_whole: { icon: 'fa-chart-simple', label: 'See the proportions' },
        sort: { icon: 'fa-shuffle', label: 'Try sorting' },
        step_through: { icon: 'fa-shoe-prints', label: 'Step through it' },
        unit_chain: { icon: 'fa-link', label: 'See the units cancel' },
        scale: { icon: 'fa-ruler-horizontal', label: 'See the scale' },
        compare: { icon: 'fa-code-compare', label: 'Compare' },
        mnemonic: { icon: 'fa-brain', label: 'Memory aid' }
    };
    const N_COLOURS = 6;
    const yearText = y => y < 0 ? `${-y} BCE` : `${y}`;
    const fmtNum = v => {
        const a = Math.abs(v);
        return a !== 0 && (a < 0.01 || a >= 1e6) ? v.toExponential(1).replace('e', '×10^').replace(/\^\+?(-?\d+)/, (m, p) => `<sup>${p}</sup>`) : String(+v.toFixed(3));
    };
    const gcd = (a, b) => b ? gcd(b, a % b) : a;

    /* ---------- word roots: the pieces of a word, what each meant, then the word whole ---------- */
    function wordRoots(d, inl) {
        const parts = d.parts || [];
        const cards = parts.map((p, i) => `${i ? '<span class="ex-plus" aria-hidden="true">+</span>' : ''}
            <div class="ex-root exc${i % N_COLOURS}" style="--i:${i}">
                <span class="ex-piece">${esc(p.piece)}</span>
                <span class="ex-from">from ${p.lang ? `${esc(p.lang)} ` : ''}<i>${esc(p.root || p.piece)}</i></span>
                <span class="ex-mean">“${inl(p.meaning)}”</span>
            </div>`).join('');
        const whole = parts.map((p, i) => `<span class="exc${i % N_COLOURS}">${esc(p.piece)}</span>`).join('');
        return `<div class="ex ex-word" style="--n:${parts.length}">
            <div class="ex-roots">${cards}</div>
            <div class="ex-equals"><span class="ex-eq" aria-hidden="true">=</span><span class="ex-whole">${whole}</span></div>
            ${d.gloss ? `<p class="ex-gloss">${inl(d.gloss)}</p>` : ''}
            <button type="button" class="ex-btn" data-ex-replay>Replay</button>
        </div>`;
    }

    /* ---------- timeline: events in order, with the gap between them; tap one for its detail ---------- */
    function timeline(d, inl) {
        const ev = d.events || [];
        const rows = ev.map((e, i) => {
            const prev = i ? (ev[i - 1].to != null ? ev[i - 1].to : ev[i - 1].year) : null;
            const gap = i ? e.year - prev - (prev < 0 && e.year > 0 ? 1 : 0) : null;   // there is no year 0
            const gapTxt = gap > 0 ? `${gap} year${gap === 1 ? '' : 's'} later` : gap === 0 ? 'same year' : '';
            const when = e.when || (e.to == null ? yearText(e.year)
                : e.year < 0 && e.to < 0 ? `${-e.year}–${-e.to} BCE` : `${yearText(e.year)}–${yearText(e.to)}`);
            return `${gapTxt ? `<li class="ex-gap" aria-hidden="true">${gapTxt}</li>` : ''}
                <li class="ex-ev ${i === d.focus ? 'focus' : ''}" style="--i:${i}">
                    <button type="button" class="ex-ev-btn" data-ex-ev aria-expanded="${i === d.focus}">
                        <span class="ex-year">${esc(when)}</span><span class="ex-dot" aria-hidden="true"></span><span class="ex-label">${inl(e.label)}</span>
                    </button>
                    ${e.detail ? `<div class="ex-detail" ${i === d.focus ? '' : 'hidden'}>${inl(e.detail)}</div>` : ''}
                </li>`;
        }).join('');
        return `<div class="ex ex-time">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}<ol class="ex-line">${rows}</ol>
            ${ev.some(e => e.detail) ? '<p class="ex-hint">Tap an event for more.</p>' : ''}</div>`;
    }

    /* ---------- part of whole: stacked bars on one scale; "compare" picks one part and states its ratio across bars ---------- */
    function partWhole(d, inl) {
        const bars = d.bars || [];
        const labels = [...new Set(bars.flatMap(b => (b.parts || []).map(p => p.label)))];
        const colour = l => labels.indexOf(l) % N_COLOURS;
        const max = Math.max(...bars.map(b => (b.parts || []).reduce((s, p) => s + (+p.value || 0), 0)), 1e-12);
        const unit = d.unit || '';
        const rows = bars.map(b => {
            const total = (b.parts || []).reduce((s, p) => s + (+p.value || 0), 0);
            const segs = (b.parts || []).map(p => {
                const w = Math.max(0, +p.value || 0) / max * 100;
                const share = total ? (+p.value / total * 100) : 0;
                const tip = `${p.label}: ${fmtNum(+p.value)}${unit === '%' ? '%' : unit ? ' ' + unit : ''}${unit !== '%' && bars.length ? ` (${+share.toFixed(1)}% of ${b.label})` : ''}`;
                return `<span class="ex-seg exc${colour(p.label)} ${d.compare && p.label !== d.compare ? 'dim' : ''}" style="--w:${w}%" title="${esc(tip.replace(/<sup>(.*?)<\/sup>/g, '^$1').replace(/<[^>]+>/g, ''))}" data-ex-seg tabindex="0">
                    <span class="ex-seg-txt">${w > 14 ? `${esc(p.label)} ${fmtNum(+p.value)}` : ''}</span></span>`;
            }).join('');
            return `<div class="ex-bar-row"><span class="ex-bar-name">${inl(b.label)}</span><div class="ex-bar">${segs}</div>
                <span class="ex-bar-total">${fmtNum(total)}${unit === '%' ? '%' : unit ? ' ' + esc(unit) : ''}</span></div>`;
        }).join('');
        const legend = labels.map(l => `<span class="ex-key"><i class="exc${colour(l)}"></i>${inl(l)}</span>`).join('');
        let ratio = '';
        if (d.compare && bars.length >= 2) {
            const vals = bars.map(b => +((b.parts || []).find(p => p.label === d.compare) || {}).value || 0);
            const ints = vals.every(v => Math.abs(v - Math.round(v)) < 1e-9 && v > 0);
            const g = ints ? vals.map(Math.round).reduce(gcd) : 0;
            ratio = `<p class="ex-ratio">${inl(d.compare)}: ${vals.map(fmtNum).join(' : ')}${g > 1 ? ` = <b>${vals.map(v => Math.round(v) / g).join(' : ')}</b>` : ''}</p>`;
        }
        return `<div class="ex ex-parts">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}${rows}
            <div class="ex-legend">${legend}</div>${ratio}<p class="ex-readout" aria-live="polite"></p>${d.note ? `<p class="ex-gloss">${inl(d.note)}</p>` : ''}</div>`;
    }

    /* ---------- sort: tap an item, then the group it belongs to (or drag it); wrong picks explain why ---------- */
    function sortTask(d, inl) {
        const items = (d.items || []).map((it, i) => ({ it, i }));
        // a fixed shuffle (same for every student and every redraw), so the answer is not the given order
        items.sort((a, b) => ((a.i * 7 + 3) % 11) - ((b.i * 7 + 3) % 11));
        return `<div class="ex ex-sort" data-ex-sort>
            <p class="ex-prompt">${inl(d.prompt || 'Put each item in its group.')}</p>
            <div class="ex-pool" data-ex-pool>${items.map(({ it, i }) => `<button type="button" class="ex-item" draggable="true" data-ex-item="${i}" data-bin="${esc(it.bin)}" data-why="${esc(it.why || '')}">${inl(it.text)}</button>`).join('')}</div>
            <div class="ex-bins">${(d.bins || []).map((b, k) => `<div class="ex-bin exc${k % N_COLOURS}" data-ex-bin="${esc(b.id)}" tabindex="0" role="button" aria-label="Put the selected item in ${esc(b.label)}">
                <span class="ex-bin-head">${inl(b.label)}</span><div class="ex-bin-items"></div></div>`).join('')}</div>
            <p class="ex-feedback" aria-live="polite"></p>
            <div class="ex-actions"><button type="button" class="ex-btn" data-ex-reveal>Show answers</button><button type="button" class="ex-btn" data-ex-reset>Start again</button></div>
        </div>`;
    }

    /* ---------- step through: one step at a time, earlier steps stay visible, the current one is lit ---------- */
    function stepThrough(d, inl) {
        const steps = d.steps || [];
        return `<div class="ex ex-steps" data-ex-steps data-n="${steps.length}">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <ol class="ex-step-list">${steps.map((s, i) => `<li class="ex-step" data-i="${i}" ${i ? 'hidden' : ''}>
                <div class="ex-step-show">${inl(s.show)}</div><div class="ex-step-say">${inl(s.say)}</div></li>`).join('')}</ol>
            ${d.result ? `<div class="ex-step-result" hidden>${inl(d.result)}</div>` : ''}
            <div class="ex-step-bar"><button type="button" class="ex-btn" data-ex-prev disabled>← Back</button>
                <span class="ex-step-count" aria-live="polite">Step 1 of ${steps.length}</span>
                <button type="button" class="ex-btn ex-btn-main" data-ex-next>${steps.length > 1 ? 'Next step →' : 'Done'}</button></div></div>`;
    }

    /* ---------- unit chain: conversion factors in a row; matching units above and below the line cancel ---------- */
    const parseUnit = u => String(u || '').trim().split(/\s+/).filter(Boolean).map(t => {
        const m = t.match(/^(.+?)(?:\^(-?\d+))?$/);
        return { name: m[1], pow: m[2] ? +m[2] : 1, raw: t };
    });
    const unitHTML = (t, cls) => `<span class="ex-u ${cls || ''}">${esc(t.name)}${t.pow !== 1 ? `<sup>${t.pow}</sup>` : ''}</span>`;
    const fmtVal = v => {
        const lg = Math.log10(Math.abs(v));
        if (v > 0 && Math.abs(lg - Math.round(lg)) < 1e-12 && Math.abs(lg) >= 4) return `10<sup>${Math.round(lg)}</sup>`;
        return Math.abs(v) >= 1e6 || (v !== 0 && Math.abs(v) < 1e-3) ? fmtNum(v) : String(+(+v).toPrecision(10));
    };
    function unitChain(d, inl) {
        // every page checks the chain with the quantity engine (math-core.js + math-quantity.js, loaded before this file),
        // the same check notes_core.see_problems runs; a chain that fails, or cannot be checked, is never drawn as true
        const Q = window.QXMath && window.QXMath.qty;
        if (!Q || !Q.chainProblems) return '<p class="ex-missing">This unit conversion cannot be checked on this page (load math-core.js and math-quantity.js).</p>';
        const faults = Q.chainProblems(d);
        if (faults.length) return `<p class="ex-missing">This unit conversion does not check: ${faults.map(esc).join('; ')}.</p>`;
        const fs = d.factors || [];
        // tokens on top (start + numerators) and below (denominators); each top token cancels one identical token below
        const top = [{ k: 's', toks: parseUnit(d.start && d.start.unit) }, ...fs.map((f, i) => ({ k: 'n' + i, toks: parseUnit(f.num && f.num.unit) }))];
        const bot = fs.map((f, i) => ({ k: 'd' + i, toks: parseUnit(f.den && f.den.unit) }));
        // a token with a negative power counts on the other side (h^-1 on top cancels an h on top, like an h below)
        const slots = [...top.flatMap(g => g.toks.map((t, j) => ({ id: `${g.k}.${j}`, up: t.pow > 0, key: `${t.name}^${Math.abs(t.pow)}` }))),
                       ...bot.flatMap(g => g.toks.map((t, j) => ({ id: `${g.k}.${j}`, up: t.pow < 0, key: `${t.name}^${Math.abs(t.pow)}` })))];
        const struck = new Set();
        slots.filter(s => !s.up).forEach(s => {
            const m = slots.find(x => x.up && x.key === s.key && !struck.has(x.id));
            if (m) { struck.add(m.id); struck.add(s.id); }
        });
        const units = (side, toks) => toks.map((t, j) => unitHTML(t, struck.has(`${side}.${j}`) ? 'cut' : '')).join(' ');
        const frac = (i, f) => `<span class="ex-x" aria-hidden="true">×</span><span class="ex-frac" style="--i:${i}">
            <span class="ex-num">${fmtVal(+f.num.value)} ${units('n' + i, top[i + 1].toks)}</span>
            <span class="ex-den">${fmtVal(+f.den.value)} ${units('d' + i, bot[i].toks)}</span></span>`;
        const product = fs.reduce((p, f) => p * (+f.num.value) / (+f.den.value), +(d.start || {}).value);
        const r = d.result || {};
        return `<div class="ex ex-units" data-ex-units>${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <div class="ex-chain"><span class="ex-start">${fmtVal(+d.start.value)} ${units('s', top[0].toks)}</span>
                ${fs.map((f, i) => frac(i, f)).join('')}
                <span class="ex-x" aria-hidden="true">=</span><span class="ex-res">${fmtVal(+r.value)} ${parseUnit(r.unit).map(t => unitHTML(t)).join(' ')}</span></div>
            <p class="ex-gloss">Each factor equals 1 (top and bottom are the same amount), so the quantity is unchanged; only its unit changes.
                Numbers: ${[fmtVal(+d.start.value), ...fs.map(f => `${fmtVal(+f.num.value)}/${fmtVal(+f.den.value)}`)].join(' × ')} = ${fmtVal(product)}.</p>
            <button type="button" class="ex-btn" data-ex-cancel>Cancel the units</button></div>`;
    }

    /* ---------- scale: items on one powers-of-ten line, smallest first, with how many times bigger each step is ---------- */
    function scaleLine(d, inl) {
        const items = (d.items || []).filter(x => +x.value > 0).slice().sort((a, b) => a.value - b.value);
        if (!items.length) return '';
        const lo = Math.floor(Math.log10(items[0].value)), hi = Math.ceil(Math.log10(items[items.length - 1].value));
        const span = Math.max(hi - lo, 1);
        const pos = v => (Math.log10(v) - lo) / span * 100;
        // ordinary numbers (0.01 to 9999) as they are; others as m × 10^e, or 10^e when m is 1
        const expo = (v, sig = 4) => {
            if (v >= 0.01 && v < 1e4) return String(+v.toPrecision(sig));
            const e = Math.floor(Math.log10(v) + 1e-9), m = v / 10 ** e;
            return `${Math.abs(m - 1) < 1e-6 ? '' : `${+m.toPrecision(sig)} × `}10<sup>${e}</sup>`;
        };
        const ticks = Array.from({ length: span + 1 }, (_, k) => `<i style="left:${k / span * 100}%"></i>`).join('');
        const rows = items.map((x, i) => {
            const prev = items[i - 1];
            const times = prev ? x.value / prev.value : null;
            const exact = times != null && Math.abs(Math.log10(times) - Math.round(Math.log10(times))) < 1e-6;
            const t = times == null ? '' : times < 999.5 ? `${+times.toPrecision(3)} times the one above`
                : `${exact ? '' : 'about '}${expo(times, 2)} times the one above`;
            return `<li class="ex-sc-row" style="--i:${i}"><div class="ex-sc-head"><b>${inl(x.label)}</b><span>${expo(+x.value)}${d.unit ? ' ' + esc(d.unit) : ''}</span></div>
                <div class="ex-sc-track">${ticks}<span class="ex-sc-dot exc${i % N_COLOURS}" style="--p:${pos(+x.value)}%"></span></div>
                ${t || x.note ? `<div class="ex-sc-note">${t}${t && x.note ? ' · ' : ''}${x.note ? inl(x.note) : ''}</div>` : ''}</li>`;
        }).join('');
        return `<div class="ex ex-scale">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}<ol class="ex-sc">${rows}</ol>
            <p class="ex-hint">Each tick is ×10. Equal steps on this line are equal multiplications, not additions.</p></div>`;
    }

    /* ---------- compare: only A | shared | only B ---------- */
    function compare(d, inl) {
        const col = (cls, head, list) => `<div class="ex-cmp-col ${cls}"><h5>${head}</h5><ul>${(list || []).map(x => `<li>${inl(x)}</li>`).join('')}</ul></div>`;
        return `<div class="ex ex-cmp">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}<div class="ex-cmp-grid">
            ${col('exc0 a', `Only ${inl(d.a)}`, d.only_a)}${col('both', 'Both', d.both)}${col('exc1 b', `Only ${inl(d.b)}`, d.only_b)}</div></div>`;
    }

    /* ---------- mnemonic: the phrase with first letters lit; cover the meanings to test recall ---------- */
    function mnemonic(d, inl) {
        const items = d.items || [];
        const phrase = items.map((x, i) => `<span class="ex-mn-w exc${i % N_COLOURS}"><b>${esc(x.word.charAt(0))}</b>${esc(x.word.slice(1))}</span>`).join(' ');
        return `<div class="ex ex-mn" data-ex-mn>${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}<p class="ex-mn-phrase">${phrase}</p>
            <ol class="ex-mn-list">${items.map((x, i) => `<li class="exc${i % N_COLOURS}"><span class="ex-mn-l">${esc(x.word.charAt(0).toUpperCase())}</span>
                <button type="button" class="ex-mn-what" data-ex-mn-item>${inl(x.stands_for)}</button></li>`).join('')}</ol>
            <button type="button" class="ex-btn" data-ex-mn-test>Test yourself</button></div>`;
    }

    const RENDER = { word_roots: wordRoots, timeline, part_whole: partWhole, sort: sortTask, step_through: stepThrough,
        unit_chain: unitChain, scale: scaleLine, compare, mnemonic };

    const EXTRA_WIRES = [];
    /* other files (explainers-chem.js, explainers-learn.js) add tools: QXExplain.add(type, {render, wire?, kind}) */
    function add(type, t) {
        RENDER[type] = t.render;
        if (t.kind) KINDS[type] = t.kind;
        if (t.wire && !EXTRA_WIRES.includes(t.wire)) EXTRA_WIRES.push(t.wire);
    }

    function render(type, data, opts) {
        const inl = (opts && opts.inline) || esc;
        const fn = RENDER[type];
        if (!fn) return `<p class="ex-missing">Unknown explainer "${esc(type)}".</p>`;
        try { return fn(data || {}, inl); } catch (e) { return `<p class="ex-missing">This explainer could not be drawn (${esc(e.message)}).</p>`; }
    }

    /* ---------- interaction ---------- */
    function wire(root) {
        root.querySelectorAll('[data-ex-replay]').forEach(btn => btn.addEventListener('click', () => {
            const ex = btn.closest('.ex');
            ex.classList.remove('play'); void ex.offsetWidth; ex.classList.add('play');
        }));
        root.querySelectorAll('.ex-word, .ex-time, .ex-parts').forEach(ex => requestAnimationFrame(() => ex.classList.add('play')));
        root.querySelectorAll('[data-ex-ev]').forEach(btn => btn.addEventListener('click', () => {
            const det = btn.parentElement.querySelector('.ex-detail');
            if (!det) return;
            det.hidden = !det.hidden;
            btn.setAttribute('aria-expanded', String(!det.hidden));
        }));
        root.querySelectorAll('.ex-parts').forEach(ex => {
            const out = ex.querySelector('.ex-readout');
            ex.querySelectorAll('[data-ex-seg]').forEach(seg => {
                const show = () => { out.textContent = seg.title; };
                seg.addEventListener('mouseenter', show); seg.addEventListener('focus', show); seg.addEventListener('click', show);
            });
        });
        root.querySelectorAll('[data-ex-sort]').forEach(wireSort);
        root.querySelectorAll('[data-ex-steps]').forEach(box => {
            const steps = [...box.querySelectorAll('.ex-step')], n = steps.length;
            const prev = box.querySelector('[data-ex-prev]'), next = box.querySelector('[data-ex-next]');
            const count = box.querySelector('.ex-step-count'), res = box.querySelector('.ex-step-result');
            let i = 0;
            const show = () => {
                steps.forEach((s, k) => { s.hidden = k > i; s.classList.toggle('now', k === i); });
                if (res) res.hidden = i < n - 1;
                prev.disabled = i === 0;
                next.disabled = i === n - 1;
                next.textContent = i === n - 1 ? 'Done' : 'Next step →';
                count.textContent = `Step ${i + 1} of ${n}`;
            };
            prev.addEventListener('click', () => { if (i > 0) { i--; show(); } });
            next.addEventListener('click', () => { if (i < n - 1) { i++; show(); } });
            show();
        });
        root.querySelectorAll('[data-ex-units]').forEach(box => {
            box.querySelector('[data-ex-cancel]').addEventListener('click', e => {
                const on = box.classList.toggle('cancelled');
                e.currentTarget.textContent = on ? 'Show the units again' : 'Cancel the units';
            });
        });
        root.querySelectorAll('.ex-scale').forEach(ex => requestAnimationFrame(() => ex.classList.add('play')));
        root.querySelectorAll('[data-ex-mn]').forEach(box => {
            box.querySelector('[data-ex-mn-test]').addEventListener('click', e => {
                const on = box.classList.toggle('testing');
                box.querySelectorAll('.ex-mn-what').forEach(b => b.classList.remove('shown'));
                e.currentTarget.textContent = on ? 'Show all' : 'Test yourself';
            });
            box.querySelectorAll('[data-ex-mn-item]').forEach(b => b.addEventListener('click', () => b.classList.add('shown')));
        });
        EXTRA_WIRES.forEach(w => w(root));
    }

    function wireSort(box) {
        const pool = box.querySelector('[data-ex-pool]'), fb = box.querySelector('.ex-feedback');
        const total = box.querySelectorAll('.ex-item').length;
        let picked = null, firstTry = 0, placed = 0;
        const tried = new Set();
        const pick = it => {
            box.querySelectorAll('.ex-item.picked').forEach(x => x.classList.remove('picked'));
            picked = it && it !== picked ? it : null;
            if (picked) picked.classList.add('picked');
        };
        const drop = (it, bin) => {
            if (!it || it.classList.contains('done')) return;
            const right = it.dataset.bin === bin.dataset.exBin;
            if (right) {
                if (!tried.has(it.dataset.exItem)) firstTry++;
                it.classList.remove('picked', 'wrong'); it.classList.add('done'); it.draggable = false;
                bin.querySelector('.ex-bin-items').appendChild(it);
                placed++;
                fb.className = 'ex-feedback ok';
                fb.textContent = placed === total ? `All sorted. ${firstTry} of ${total} right on the first try.` : 'Right.';
            } else {
                tried.add(it.dataset.exItem);
                it.classList.remove('wrong'); void it.offsetWidth; it.classList.add('wrong');
                fb.className = 'ex-feedback bad';
                const head = bin.querySelector('.ex-bin-head').textContent.trim();
                fb.innerHTML = `Not ${esc(head)}.${it.dataset.why ? ' ' + esc(it.dataset.why) : ''}`;
            }
            picked = null;
        };
        box.addEventListener('click', e => {
            const it = e.target.closest('.ex-item');
            if (it && !it.classList.contains('done')) return pick(it);
            const bin = e.target.closest('[data-ex-bin]');
            if (bin && picked) drop(picked, bin);
        });
        box.addEventListener('keydown', e => {
            const bin = e.target.closest('[data-ex-bin]');
            if (bin && picked && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); drop(picked, bin); }
        });
        box.addEventListener('dragstart', e => {
            const it = e.target.closest('.ex-item');
            if (!it) return;
            picked = it; e.dataTransfer.setData('text/plain', it.dataset.exItem);
        });
        box.querySelectorAll('[data-ex-bin]').forEach(bin => {
            bin.addEventListener('dragover', e => { e.preventDefault(); bin.classList.add('over'); });
            bin.addEventListener('dragleave', () => bin.classList.remove('over'));
            bin.addEventListener('drop', e => { e.preventDefault(); bin.classList.remove('over'); drop(picked, bin); });
        });
        box.querySelector('[data-ex-reveal]').addEventListener('click', () => {
            box.querySelectorAll('.ex-item:not(.done)').forEach(it => {
                const bin = box.querySelector(`[data-ex-bin="${CSS.escape(it.dataset.bin)}"]`);
                if (bin) { it.classList.add('done', 'shown'); it.draggable = false; bin.querySelector('.ex-bin-items').appendChild(it); }
            });
            fb.className = 'ex-feedback'; fb.textContent = 'Answers shown. Start again to try it yourself.';
        });
        box.querySelector('[data-ex-reset]').addEventListener('click', () => {
            box.querySelectorAll('.ex-item').forEach(it => { it.classList.remove('done', 'shown', 'wrong', 'picked'); it.draggable = true; });
            [...box.querySelectorAll('.ex-item')].sort((a, b) => ((+a.dataset.exItem * 7 + 3) % 11) - ((+b.dataset.exItem * 7 + 3) % 11)).forEach(it => pool.appendChild(it));
            picked = null; firstTry = 0; placed = 0; tried.clear();
            fb.className = 'ex-feedback'; fb.textContent = '';
        });
    }

    window.QXExplain = { render, wire, add, esc, kinds: KINDS, N_COLOURS };
})();
