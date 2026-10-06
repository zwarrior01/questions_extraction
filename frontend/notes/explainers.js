/* QXExplain: small reusable visual explainers that open under a paragraph ("See it" chips in the notes).
   Every explainer is data only, so a model can fill it and code can check it (notes_core.see_problems):

   word_roots  {word, parts: [{piece, root, lang, meaning}], gloss}        pieces joined = word
   timeline    {title?, events: [{year, to?, when?, label, detail?}], focus?}   year < 0 = BCE; in time order; when = shown
               instead of the year ("6th century CE"); approx / outside_source mark years the check cannot find in the source
   part_whole  {title?, unit, bars: [{label, parts: [{label, value}]}], compare?: part label, note?}
   sort        {prompt, bins: [{id, label}], items: [{text, bin, why?}]}

   QXExplain.render(type, data, {inline}) → HTML;  QXExplain.wire(el) adds the interaction;  QXExplain.kinds = chip labels.
   Text fields may use the notes' inline markup ($maths$, **bold**); the host passes its inline() renderer. */
(function () {
    'use strict';
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const KINDS = {
        word_roots: { icon: 'fa-spell-check', label: 'See the word' },
        timeline: { icon: 'fa-timeline', label: 'See the timeline' },
        part_whole: { icon: 'fa-chart-simple', label: 'See the proportions' },
        sort: { icon: 'fa-shuffle', label: 'Try sorting' }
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

    const RENDER = { word_roots: wordRoots, timeline, part_whole: partWhole, sort: sortTask };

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

    window.QXExplain = { render, wire, kinds: KINDS };
})();
