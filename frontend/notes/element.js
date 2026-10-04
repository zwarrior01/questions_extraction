/* ==========================================================================
   Element card: element.html?el=Na[&level=class11]

   Reads data/elements.json (numbers, each with its source) and data/elements/text/<Sym>.json (words, no digits:
   numbers appear as {{fact}} and are filled from the data). Figures come from figures-chem.js, drawn from the same
   data. The level switch only changes how deep the text goes; the data and figures stay the same.
   ========================================================================== */
(function () {
    'use strict';
    const LEVELS = ['anyone', 'class10', 'class11', 'class12', 'beyond'];
    const LABEL = { anyone: 'Anyone', class10: 'Class 10', class11: 'Class 11', class12: 'Class 12', beyond: 'Beyond' };
    const LS = 'qxnotes.v0.';
    const store = {
        get(k, f) { try { const v = localStorage.getItem(LS + k); return v == null ? f : JSON.parse(v); } catch (e) { return f; } },
        set(k, v) { try { localStorage.setItem(LS + k, JSON.stringify(v)); } catch (e) { /* private mode */ } }
    };
    const $ = (s, r = document) => r.querySelector(s);
    const $$ = (s, r = document) => [...r.querySelectorAll(s)];
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

    const q = new URLSearchParams(location.search);
    const SYM = q.get('el') || 'Na';
    let level = LEVELS.includes(q.get('level')) ? q.get('level') : store.get('chem_level', 'class11');
    let F, C, data, text, facts, el, sources;
    const used = new Set();                  // source keys of every number shown, for the sources list

    const FAMILY_VAR = {
        'alkali metal': 'alkali', 'alkaline earth metal': 'alkaline', 'transition metal': 'transition',
        'd-block, not a transition element': 'transition', 'post-transition metal': 'post', 'metalloid': 'metalloid',
        'nonmetal': 'nonmetal', 'halogen': 'halogen', 'noble gas': 'noble', 'lanthanoid': 'lanthanoid', 'actinoid': 'actinoid'
    };

    /* ---- text: which paragraphs a level shows ----
       Anyone: the plain text. Class 10 and up: every level from Class 10 to the chosen one, so depth adds up;
       if a block has nothing at those levels, the plain text stands in. */
    function pick(block) {
        if (!block || typeof block !== 'object') return [];
        if (level === 'anyone') return block.anyone ? [['anyone', block.anyone]] : [];
        const upto = LEVELS.slice(1, LEVELS.indexOf(level) + 1).filter(l => block[l]).map(l => [l, block[l]]);
        if (upto.length && !block.class10 && block.anyone && upto[0][0] !== 'class10') return [['anyone', block.anyone], ...upto];
        return upto.length ? upto : (block.anyone ? [['anyone', block.anyone]] : []);
    }
    function srcText(key) { return key ? (sources[key] || key) : 'derived from the element\'s data'; }
    function factHtml(k, f) {
        if (f.source) used.add(f.source);
        const word = !/\d/.test(f.text);   // a word from the data (alkali metal, one, Ne): underlined, not a number chip
        return `<span class="fact${word ? ' word' : ''}" tabindex="0" data-src="${esc(srcText(f.source))}">${esc(f.text)}</span>`;
    }
    function rich(s) {
        return esc(s)
            .replace(/\{\{eq:(\w+)\}\}/g, (m, k) => (text.equations && text.equations[k] ? `<span class="eq">${esc(text.equations[k])}</span>` : `<span class="missing">⟦eq:${k}⟧</span>`))
            .replace(/\{\{(\w+)\}\}/g, (m, k) => (facts[k] ? factHtml(k, facts[k]) : `<span class="missing">⟦${k}⟧</span>`));
    }
    function paras(block, opts = {}) {
        const list = pick(block);
        // tags say which class a paragraph belongs to; the plain "anyone" text needs none
        return list.map(([lv, s]) => `<p class="lv">${opts.tags === false || lv === 'anyone' ? '' : `<span class="lv-tag ${lv}">${LABEL[lv]}</span>`}${rich(s)}</p>`).join('');
    }
    const hasText = block => pick(block).length > 0;

    /* ---- meters: where this element sits among all elements with a value (a comparison, labelled as one) ---- */
    const METER = {
        size: { field: 'atomic_radius', lo: 'smallest', hi: 'largest' },
        grip: { field: 'ie1', lo: 'weakest', hi: 'strongest' },
        appetite: { field: 'electron_gain_enthalpy', invert: true, lo: 'refuses', hi: 'grabs' },
        pull: { field: 'electronegativity', lo: 'weakest', hi: 'strongest' }
    };
    function meter(kind) {
        const m = METER[kind];
        if (!m || !el[m.field]) return '';
        const sign = m.invert ? -1 : 1;
        const rows = data.elements.filter(e => e[m.field] && typeof e[m.field].value === 'number').map(e => [e.symbol, sign * e[m.field].value]);
        if (rows.length < 10) return '';
        rows.sort((a, b) => a[1] - b[1]);
        const [lo, hi] = [rows[0], rows[rows.length - 1]], v = sign * el[m.field].value;
        const pct = (v - lo[1]) / (hi[1] - lo[1]) * 100;
        const rank = rows.filter(r => r[1] > v).length + 1;
        return `<div class="meter" title="${esc(`${SYM} is number ${rank} of ${rows.length} elements with a value`)}"><div class="bar"><span class="mk" style="left:${pct.toFixed(1)}%"></span></div>`
            + `<div class="ends"><span>${m.lo} (${lo[0]})</span><span>${m.hi} (${hi[0]})</span></div></div>`;
    }

    /* ---- the page ---- */
    function photoHtml() {
        const ph = el.photo || {};
        const name = facts.name.text;
        if (ph.file && (ph.status === 'real' || ph.status === 'external' || ph.status === 'imitation')) {
            const credit = `Photo: <a href="${esc(ph.credit_url)}" target="_blank" rel="noopener">images-of-elements.com</a>, ${esc(ph.licence)}`;
            return `<figure class="el-photo">${ph.status === 'imitation' ? '<span class="ribbon">Illustration, not the real element</span>' : ''}
                <img src="data/${esc(ph.file)}" alt="${esc(ph.alt || name)}: ${esc(ph.caption || '')}" loading="lazy" width="400" height="400">
                <figcaption>${esc(ph.shows ? `Shows ${ph.shows}. ` : '')}${esc(ph.caption || '')}<br>${credit}</figcaption></figure>`;
        }
        return `<figure class="el-photo" style="background:var(--chem-soft);align-items:center;justify-content:center"><p class="el-note" style="padding:20px">No photo: ${esc(ph.reason || 'none found')}.</p></figure>`;
    }

    function skeleton() {
        const fam = String(el.family.value).toLowerCase();
        const famVar = FAMILY_VAR[fam] || 'unknown';
        const chips = [`group ${facts.group.text}`, `period ${facts.period.text}`, `${facts.block.text}-block`, fam, `${el.state.value} at room temperature`, el.metal_type.value];
        return `${text.status ? `<p class="el-draft"><i class="fa-solid fa-pen-ruler" aria-hidden="true"></i> ${esc(text.status)}: ${esc(text.writer)}. Every number below comes from the data file; hover or tap one to see its source.</p>` : ''}
        <section class="el-hero">
            <div class="el-tile" style="--fam:var(--fam-${famVar})"><span class="z">${el.z}</span><span class="sym">${esc(SYM)}</span><span><span class="nm">${esc(facts.name.text)}</span><br><span class="ms">${esc(facts.mass ? facts.mass.text : '')}</span></span></div>
            ${photoHtml()}
        </section>
        <p class="el-oneline" data-t="one_line"></p>
        <ul class="el-chips">${chips.map(c => `<li>${esc(c)}</li>`).join('')}</ul>

        <h2>Meet ${esc(facts.name.text.toLowerCase())}</h2>
        <div data-t="intro"></div>

        <h2>The atom <span class="sub">drawn from its own data</span></h2>
        <div class="el-split">
            <div>
                <div class="el-views" role="tablist" aria-label="Atom view">
                    <button type="button" data-view="shells" class="on">Shells</button><button type="button" data-view="boxes">Orbital boxes</button><button type="button" data-view="scale">True size</button>
                </div>
                <div class="el-fig" id="atomFig"></div>
            </div>
            <div><div data-t="atom"></div><div data-t="scale"></div></div>
        </div>

        <h2>What ${esc(facts.name.text.toLowerCase())} is like</h2>
        <div class="el-props" id="props"></div>

        <section id="whySec"><h2>Why? <span class="sub">the reason underneath</span></h2><div data-t="why"></div></section>

        <h2 data-lab-title="ionization"></h2>
        <div data-t="labs.ionization"></div>
        <div class="el-fig el-lab" id="ieFig"></div>

        <h2 data-lab-title="partner"></h2>
        <div data-t="labs.partner"></div>
        <div class="el-views el-pick" id="pairPick"></div>
        <div class="el-fig el-lab" id="pairFig"></div>
        <div class="el-fig el-lab" id="sizeFig"></div>
        <h2 id="energyTitle" hidden>Why they stop where they do <span class="sub">lab</span></h2>
        <p class="el-note" id="energyNote" hidden>Drag the distance. Closer than the bond length the full shells push back; farther away the charges pull. The bond sits at the bottom of the dip.</p>
        <div class="el-fig el-lab" id="energyFig"></div>

        <h2>The real substance</h2>
        <div data-t="substance"></div>

        <h2>Sources</h2>
        <div id="sources" class="el-sources"></div>`;
    }

    function paintText() {
        used.clear();
        $$('.el-level button').forEach(b => { const on = b.dataset.level === level; b.classList.toggle('on', on); b.setAttribute('aria-checked', on); });
        const one = text.one_line || {};
        $('[data-t="one_line"]').innerHTML = rich(one[level] || one.anyone || '');
        ['intro', 'atom', 'scale', 'why'].forEach(k => { $(`[data-t="${k}"]`).innerHTML = paras(text[k]); });
        $('#whySec').hidden = !hasText(text.why);
        // property tiles
        const P = text.properties || {};
        $('#props').innerHTML = Object.entries(P).map(([k, b]) => {
            const fk = b.fact, f = facts[fk];
            return `<article class="prop"><h3>${esc(b.label)}</h3><div class="big">${f ? factHtml(fk, f) : ''}</div>${meter(k)}${paras(b, { tags: true })}</article>`;
        }).join('');
        // labs
        Object.entries(text.labs || {}).forEach(([k, b]) => {
            const h = $(`[data-lab-title="${k}"]`);
            if (h) h.innerHTML = `${esc(b.title)} <span class="sub">lab</span>`;
            const t = $(`[data-t="labs.${k}"]`);
            if (t) t.innerHTML = paras(b);
        });
        // the real substance
        const S = text.substance || {};
        const uses = pick(S.uses).map(([lv, list]) => (Array.isArray(list) ? list : [list]).map(u => `<li>${rich(u)}</li>`).join('')).join('');
        const row = (k, label) => (facts[k] ? `<dt>${label}</dt><dd>${factHtml(k, facts[k])}</dd>` : '');
        $('[data-t="substance"]').innerHTML = paras(S.looks)
            + `<dl class="el-dl">${row('mp', 'melts at')}${row('bp', 'boils at')}${row('density', 'density')}${row('discovered', 'first isolated')}${row('main_isotope', 'stable isotope')}</dl>`
            + paras(S.where) + (uses ? `<h3 class="el-note" style="text-transform:uppercase;letter-spacing:.05em;margin:14px 0 0">Where you meet it</h3><ul class="el-uses">${uses}</ul>` : '')
            + (hasText(S.safety) ? `<div class="el-safety"><strong>Safety</strong>${paras(S.safety, { tags: false })}</div>` : '')
            + paras(S.flame) + paras(S.name) + paras(S.discovery);
        paintSources();
    }

    function paintSources() {
        ['atomic_radius', 'ie1', 'ionization_enthalpies', 'electron_gain_enthalpy', 'electronegativity', 'configuration'].forEach(k => { if (el[k]) used.add(el[k].source); });
        if (el.photo && el.photo.source) used.add(el.photo.source);
        const list = [...used].filter(Boolean).filter(k => k !== 'computed').sort();
        const flags = (data.meta.flags || []).filter(f => f.z === el.z);
        $('#sources').innerHTML = `<p>Numbers on this card, by source (NCERT values first, so exam answers match the book):</p><ul>${list.map(k => `<li><code>${esc(k)}</code>: ${esc(sources[k] || k)}</li>`).join('')}<li><code>computed</code>: ${esc(sources.computed)}</li></ul>`
            + (flags.length ? `<p>Where the sources disagree, and what this card uses:</p><ul class="el-flags">${flags.map(f => `<li>${esc(f.note)}</li>`).join('')}</ul>` : '')
            + `<p>Element photo: <a href="${esc((el.photo || {}).credit_url || '#')}" target="_blank" rel="noopener">images-of-elements.com</a> (${esc((el.photo || {}).licence || '')}). Drawings: generated by code from the data above.</p>`;
    }

    /* ---- figures (drawn once; the level switch does not reset them) ---- */
    let atomView = 'shells';
    function paintAtom() {
        const box = $('#atomFig');
        const p = { element: SYM, view: atomView };
        box.innerHTML = atomView === 'scale' ? F.renderSafe('atom', p, { id: 'atom-scale' }) : F.renderLive('atom', Object.assign(p, { charge: 0 }), { id: `atom-${atomView}` });
        F.wireLive(box);
        $$('.el-views button').forEach(b => b.classList.toggle('on', b.dataset.view === atomView));
    }
    // partners the atom engine can actually draw with this element (ionic by ΔEN, sizes in the data), best first
    function partnersOf(sym) {
        return data.elements.filter(e => e.symbol !== sym && ['s', 'p'].includes(e.block.value))
            .filter(e => !F.validate('electron_transfer', { metal: sym, nonmetal: e.symbol }).length)
            .map(e => e.symbol);
    }
    function paintPair(partner) {
        $('#pairFig').innerHTML = F.renderLive('electron_transfer', { metal: SYM, nonmetal: partner, at: 0 }, { id: 'lab-pair' });
        const pl = C.planTransfer(SYM, partner);
        $('#sizeFig').innerHTML = F.renderSafe('size_compare', { species: [pl.metal, pl.cation_code, pl.nonmetal, pl.anion_code] }, { id: 'lab-size' });
        const okE = !F.validate('bond_energy', { metal: SYM, nonmetal: partner }).length;
        $('#energyTitle').hidden = $('#energyNote').hidden = !okE;
        $('#energyFig').innerHTML = okE ? F.renderLive('bond_energy', { metal: SYM, nonmetal: partner, r: 2 * (pl.r_cation.pm + pl.r_anion.pm) }, { id: 'lab-energy' }) : '';
        F.wireLive($('#pairFig'));
        F.wireLive($('#energyFig'));
        $$('#pairPick button').forEach(b => b.classList.toggle('on', b.dataset.partner === partner));
    }
    function paintFigures() {
        paintAtom();
        $('#ieFig').innerHTML = F.renderLive('ionization', { element: SYM, removed: 0 }, { id: 'lab-ie' });
        if (text.partner) {
            const others = partnersOf(SYM).filter(s => s !== text.partner).slice(0, 7);
            $('#pairPick').innerHTML = `<span class="el-note">Same engine, another partner:</span> `
                + [text.partner, ...others].map(s => `<button type="button" data-partner="${esc(s)}">${esc(s)}</button>`).join('');
            $$('#pairPick button').forEach(b => b.addEventListener('click', () => paintPair(b.dataset.partner)));
            paintPair(text.partner);
        }
        F.wireLive($('#card'));
    }

    /* ---- tooltips: hover, keyboard focus, tap ---- */
    function wireTips() {
        const tip = $('#tip');
        const show = t => {
            tip.textContent = `Source: ${t.dataset.src}`;
            tip.hidden = false;
            const r = t.getBoundingClientRect(), w = Math.min(320, innerWidth - 20);
            tip.style.left = `${Math.max(10, Math.min(innerWidth - w - 10, r.left))}px`;
            tip.style.top = `${r.bottom + 8 + 60 > innerHeight ? r.top - tip.offsetHeight - 8 : r.bottom + 8}px`;
        };
        const hide = () => { tip.hidden = true; };
        document.addEventListener('mouseover', e => { const t = e.target.closest('.fact'); if (t) show(t); });
        document.addEventListener('mouseout', e => { if (e.target.closest('.fact')) hide(); });
        document.addEventListener('focusin', e => { const t = e.target.closest('.fact'); if (t) show(t); });
        document.addEventListener('focusout', hide);
        document.addEventListener('click', e => { const t = e.target.closest('.fact'); if (t) show(t); else hide(); });
        addEventListener('scroll', hide, { passive: true });
    }

    async function main() {
        F = window.QXFigures;
        C = F.chem;
        try {
            const [d, t] = await Promise.all([fetch('data/elements.json', { cache: 'no-cache' }).then(r => r.json()), fetch(`data/elements/text/${encodeURIComponent(SYM)}.json`, { cache: 'no-cache' }).then(r => (r.ok ? r.json() : null))]);
            data = d;
            C.setData(d);
            el = C.element(SYM);
            if (!el) throw new Error(`no element "${SYM}"`);
            text = t || { one_line: { anyone: '' }, status: 'No text written for this element yet', writer: 'pending (Muse batch, Phase 2)' };
            sources = d.meta.sources;
            facts = C.facts(SYM, text.partner);
        } catch (e) {
            $('#card').innerHTML = `<p class="missing">Could not load the element: ${esc(e.message)}</p>`;
            return;
        }
        document.title = `${facts.name.text} (${SYM}) · element card`;
        $('#card').innerHTML = skeleton();
        paintText();
        paintFigures();
        wireTips();
        $$('.el-level button').forEach(b => b.addEventListener('click', () => { level = b.dataset.level; store.set('chem_level', level); paintText(); }));
        $$('.el-views button').forEach(b => b.addEventListener('click', () => { atomView = b.dataset.view; paintAtom(); }));
        document.body.classList.toggle('font-clean', store.get('font', 'hand') === 'clean');
        $('#fontBtn').addEventListener('click', () => { const c = !document.body.classList.contains('font-clean'); document.body.classList.toggle('font-clean', c); store.set('font', c ? 'clean' : 'hand'); });
        $('#themeBtn').addEventListener('click', () => {
            const cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', cur);
            try { localStorage.setItem('qx_theme', cur); } catch (e) { /* ignore */ }
        });
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', main); else main();
})();
