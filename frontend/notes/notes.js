/* ==========================================================================
   Study notes renderer (R&D prototype)

   Two layers:
     1. the chapter note (same for every student), data/<note>.json
     2. the personal layer, computed here at view time from the student's
        answers. Nothing about the student is baked into the note, so a test
        taken after the note was made shows up on the next open, with no
        regeneration.

   Nothing is written to any database. Practice answers, drafts, ticks and
   settings live in localStorage under the "qxnotes.v0." prefix.
   ========================================================================== */
(() => {
    'use strict';

    // Same topic written from the same spec + NCERT section by different models (experiments/notes_gen).
    const NOTE_VERSIONS = {
        claude: { label: 'Claude (reference)', url: 'data/phy11-ch2-acceleration.claude.note.json' },
        muse: { label: 'Muse 1.3 contributor', url: 'data/phy11-ch2-acceleration.muse.note.json' },
        nano: { label: 'GPT-5 nano (low)', url: 'data/phy11-ch2-acceleration.nano.note.json' },
        'nano-med': { label: 'GPT-5 nano (medium)', url: 'data/phy11-ch2-acceleration.nano-med.note.json' },
        luna: { label: 'GPT-6 Luna (low)', url: 'data/phy11-ch2-acceleration.luna.note.json' },
        'luna-med': { label: 'GPT-6 Luna (medium)', url: 'data/phy11-ch2-acceleration.luna-med.note.json' },
        // spec v1.1 pipeline (figure tools, required markup, checks + one repair round)
        'muse-v11': { label: 'Muse 1.3 · pipeline v1.1', url: 'data/phy11-ch2-acceleration.muse-v11.note.json' },
        'luna-batch-v11': { label: 'GPT-6 Luna Batch · pipeline v1.1', url: 'data/phy11-ch2-acceleration.luna-batch-v11.note.json' }
    };
    const STUDENT_URLS = { rik: 'data/student-rik.sample.json' };
    const LS = 'qxnotes.v0.';

    const store = {
        get(key, fallback) {
            try { const v = localStorage.getItem(LS + key); return v == null ? fallback : JSON.parse(v); }
            catch (e) { return fallback; }
        },
        set(key, value) { try { localStorage.setItem(LS + key, JSON.stringify(value)); } catch (e) { /* private mode */ } },
        del(key) { try { localStorage.removeItem(LS + key); } catch (e) { /* ignore */ } },
        clearWhere(test) {
            try { Object.keys(localStorage).filter(k => k.startsWith(LS) && test(k.slice(LS.length))).forEach(k => localStorage.removeItem(k)); }
            catch (e) { /* ignore */ }
        }
    };

    const TODAY = new Date().toISOString().slice(0, 10);
    const state = {
        note: null,
        students: {},
        studentKey: store.get('student', 'rik'),
        asOf: null,
        font: store.get('font', 'hand'),
        version: store.get('version', 'claude'),
        mode: store.get('mode', 'notes'),        // notes | revise
        review: false,                            // show Jev verdicts on blocks
        verify: null,                             // data/<version>.verify.json, when present
        open: new Set(),                          // expanded "more" blocks
        pinned: null,
        annotations: [],
        questions: {},
        items: {},
        live: { records: {}, results: {}, busy: {}, chats: {}, recording: null }
    };

    const $ = (sel, root = document) => root.querySelector(sel);
    const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    const fmt = d => new Date(d + 'T00:00:00').toLocaleDateString('en-IN', { day: 'numeric', month: 'short' });
    const who = () => `${state.studentKey || 'anon'}@${state.version}`;
    const student = () => (state.studentKey ? state.students[state.studentKey] : null);

    /* ---------- inline markup ----------
       **keyword**   ==marker highlight==   __hand underline__
       {{figId.part|text}} links text to a part of a diagram
       $...$ / $$...$$ math (left untouched for KaTeX)                       */
    function inline(text) {
        const math = [];
        let s = String(text == null ? '' : text).replace(/\$\$[\s\S]+?\$\$|\$[^$]+?\$/g, m => { math.push(m); return `\u0000${math.length - 1}\u0000`; });
        s = esc(s);
        s = s.replace(/\{\{([\w-]+)\.([\w-]+)\|(.+?)\}\}/g, (_, fig, part, t) =>
            `<span class="fig-link" data-figpart="${fig}:${part}" tabindex="0" role="button" title="Show in the diagram">${t}</span>`);
        s = s.replace(/==(.+?)==/g, '<mark class="mk-hl">$1</mark>');
        s = s.replace(/__(.+?)__/g, '<span class="mk-ul">$1</span>');
        s = s.replace(/\*\*(.+?)\*\*/g, '<strong class="kw">$1</strong>');
        s = s.replace(/\*(.+?)\*/g, '<em>$1</em>');
        return s.replace(/\u0000(\d+)\u0000/g, (_, i) => esc(math[+i]));
    }

    /* ==========================================================================
       Personal layer
       For every concept: take the student's last 3 attempts (up to "as of").
         latest wrong        → slip    (red: careful)
         latest partial      → almost  (amber)
         latest right, but an earlier one in the last 3 wasn't → fixed (green)
         2+ right, no misses → strong  (green)
         1 right             → ok
       ========================================================================== */
    function computeSignals(note, stu, asOf) {
        if (!stu) return null;
        const attempts = [...stu.answers, ...(stu.theory || [])]
            .filter(a => a.d <= asOf)
            .sort((x, y) => x.d.localeCompare(y.d));
        // One answer can test several ideas. A theory answer may be right on one idea and
        // wrong on another, so "cr" (result per concept) overrides the overall result "r".
        const byConcept = {};
        attempts.forEach(a => (a.c || []).forEach(c => {
            const r = (a.cr && a.cr[c]) || a.r;
            (byConcept[c] = byConcept[c] || []).push(r === a.r ? a : Object.assign({}, a, { r, src: a }));
        }));

        const concepts = {};
        Object.entries(byConcept).forEach(([key, list]) => {
            const last3 = list.slice(-3);
            const latest = last3[last3.length - 1];
            let st;
            if (latest.r === 'wrong') st = 'slip';
            else if (latest.r === 'partial') st = 'almost';
            else if (last3.some(a => a.r !== 'correct')) st = 'fixed';
            else if (last3.length >= 2) st = 'strong';
            else st = 'ok';
            concepts[key] = { key, state: st, last3, latest, all: list };
        });

        // concept → subtopic, via the block that teaches it
        const blockSub = {};
        note.subtopics.forEach(s => s.blocks.forEach(b => { blockSub[b.id] = s.key; }));
        const subs = {};
        note.subtopics.forEach(s => {
            const keys = Object.entries(note.concepts).filter(([, c]) => blockSub[c.block] === s.key).map(([k]) => k);
            const sigs = keys.map(k => concepts[k]).filter(Boolean);
            const seen = new Set();
            const answered = [];
            keys.forEach(k => (byConcept[k] || []).forEach(a => { const o = a.src || a; if (!seen.has(o)) { seen.add(o); answered.push(a); } }));
            let status = 'none';
            if (sigs.some(x => x.state === 'slip')) status = 'revise';
            else if (sigs.some(x => x.state === 'almost' || x.state === 'fixed')) status = 'improving';
            else if (sigs.length) status = 'strong';
            subs[s.key] = {
                status,
                total: answered.length,
                right: answered.filter(a => a.r === 'correct').length,
                slips: sigs.filter(x => x.state === 'slip').length
            };
        });

        const theory = {};
        (stu.theory || []).filter(t => t.d <= asOf).forEach(t => { theory[t.key] = t; });

        // new slips since the note was made, per concept: [conceptKey, attempt]
        const fresh = [];
        Object.entries(byConcept).forEach(([k, list]) => list
            .filter(a => a.d > note.generated_on && a.r !== 'correct')
            .forEach(a => fresh.push([k, a])));
        return { concepts, subs, theory, attempts, fresh };
    }

    const STATUS_TEXT = { revise: 'Revise carefully', improving: 'Getting better', strong: 'Strong', none: 'Not tested yet' };

    /* Figures live in figures.js (QXFigures), shared with the diagram lab, questions and the student site. */
    const QF = window.QXFigures;
    const FIG = QF.templates, plotSpec = QF.plotSpec, wireAreaFigure = QF.wire;

    /* ==========================================================================
       Blocks
       ========================================================================== */
    const label = (icon, text) => `<span class="box-label"><i class="fa-solid ${icon}" aria-hidden="true"></i> ${text}</span>`;

    function renderBlock(b, ctx) {
        return `<div class="row" id="blk-${b.id}"><div class="main">${blockMain(b, ctx)}${seeStrip(b)}${reviewChip(b)}</div><div class="side">${ctx.sig ? sideNotes(b, ctx) : ''}</div></div>`;
    }

    /* "See it": optional visual explainers (explainers.js) under the block they explain, closed until tapped.
       b.see = [{type: 'word_roots'|'timeline'|'part_whole'|'sort', data: {...}, label?}]. The text never depends on them. */
    function seeStrip(b) {
        if (!b.see || !b.see.length || !window.QXExplain) return '';
        const chips = b.see.map((v, i) => {
            const k = QXExplain.kinds[v.type] || { icon: 'fa-eye', label: 'See it' };
            return `<button type="button" class="see-chip" data-see="${b.id}:${i}" aria-expanded="false"><i class="fa-solid ${k.icon}" aria-hidden="true"></i>${esc(v.label || k.label)}</button>`;
        }).join('');
        const panels = b.see.map((v, i) => `<div class="see-panel" data-see-panel="${b.id}:${i}" hidden></div>`).join('');
        return `<div class="see-strip">${chips}</div>${panels}`;
    }
    function toggleSee(btn) {
        const [bid, i] = btn.dataset.see.split(':');
        const panel = btn.closest('.main').querySelector(`[data-see-panel="${CSS.escape(btn.dataset.see)}"]`);
        const blk = [state.note.intro || [], ...state.note.subtopics.map(s => s.blocks)].flat().find(x => x.id === bid);
        if (!panel || !blk) return;
        const open = panel.hidden;
        if (open && !panel.dataset.drawn) {
            const v = blk.see[+i];
            panel.innerHTML = QXExplain.render(v.type, v.data, { inline });
            renderMath(panel);
            QXExplain.wire(panel);
            panel.dataset.drawn = '1';
        }
        panel.hidden = !open;
        btn.classList.toggle('on', open);
        btn.setAttribute('aria-expanded', String(open));
    }

    /* "more" blocks (examples, traps, hooks, topper, check…) collapse into a strip of chips.
       A chip turns red when the student slipped on an idea that block teaches. */
    const CHIP = {
        example: ['fa-pen', () => 'Worked example'],
        trap: ['fa-triangle-exclamation', b => 'Trap: ' + plainStart(b.text, 6)],
        hook: ['fa-lightbulb', () => 'Memory hook'],
        tip: ['fa-star', () => 'Exam tip'],
        topper: ['fa-arrow-trend-up', () => 'How a topper writes it'],
        check: ['fa-circle-question', b => `Check yourself (${(b.questions || []).length}${b.explain ? ' + explain' : ''})`],
        practice: ['fa-book-open', b => `${b.source || 'Practice'} (${(b.questions || []).length + (b.written || []).length})`],
        formula: ['fa-square-root-variable', b => b.name || 'Formula'],
        definition: ['fa-book', b => b.term || 'Definition'],
        figure: ['fa-chart-line', b => 'Figure: ' + plainStart(b.caption, 4)],
        list: ['fa-list-ul', b => b.title || plainStart(listText(b.items && b.items[0]), 5)],
        table: ['fa-table', b => b.title || 'Table'],
        derivation: ['fa-stairs', b => 'Derivation: ' + (b.title || 'step by step')],
        para: ['fa-align-left', b => plainStart(b.text, 6)]
    };
    const listText = it => (it && typeof it === 'object' ? it.text : it) || '';
    /* the first few words of a block, for chips and flashcards; a $math$ span counts as one word and is kept whole */
    // a caption as plain words for a figure's accessible label: no {{links}}, markup or LaTeX
    const GREEK = { theta: 'θ', alpha: 'α', beta: 'β', mu: 'μ', omega: 'ω', Delta: 'Δ', delta: 'δ', lambda: 'λ', tau: 'τ', phi: 'φ', pi: 'π', circ: '°' };
    function plainLabel(text) {
        return String(text || '').replace(/\{\{[\w-]+\.[\w-]+\|(.+?)\}\}/g, '$1').replace(/==|__|\*\*|\*/g, '')
            .replace(/\\([A-Za-z]+)/g, (m, w) => GREEK[w] || '').replace(/[${}^_]/g, '').replace(/\s+/g, ' ').trim();
    }
    function plainStart(text, words) {
        const t = String(text || '').replace(/\{\{[\w-]+\.[\w-]+\|(.+?)\}\}/g, '$1').replace(/==|__|\*\*/g, '').trim();
        const w = t.match(/\$[^$]+\$\S*|\S+/g) || [];
        return w.slice(0, words).join(' ') + (w.length > words ? '…' : '');
    }
    function slipIn(b, ctx) {
        if (!ctx.sig) return null;
        const keys = Object.entries(state.note.concepts).filter(([, c]) => c.block === b.id).map(([k]) => k);
        return keys.map(k => ctx.sig.concepts[k]).find(s => s && (s.state === 'slip' || s.state === 'almost')) || null;
    }
    function renderBlocks(blocks, ctx) {
        let html = '', group = [];
        const flush = () => {
            if (!group.length) return;
            const chips = group.map(b => {
                const [icon, name] = CHIP[b.type] || CHIP.para;
                const slip = slipIn(b, ctx);
                const open = state.open.has(b.id);
                return `<button type="button" class="chip ${b.type === 'check' ? 'chip-check' : ''} ${slip ? 'chip-slip' : ''} ${open ? 'on' : ''}" data-more="${b.id}" aria-expanded="${open}">
                    <i class="fa-solid ${icon}" aria-hidden="true"></i><span>${inline(name(b))}</span>${slip ? '<span class="chip-flag">you slipped here</span>' : ''}</button>`;
            }).join('');
            const bodies = group.map(b => `<div class="more-body" id="blk-${b.id}" ${state.open.has(b.id) ? '' : 'hidden'}>${blockMain(b, ctx)}${seeStrip(b)}${reviewChip(b)}</div>`).join('');
            const side = ctx.sig ? group.map(b => sideNotes(b, ctx)).join('') : '';
            html += `<div class="row more-row"><div class="main"><div class="more-strip">${chips}</div>${bodies}</div><div class="side">${side}</div></div>`;
            group = [];
        };
        blocks.forEach(b => {
            if (b.level === 'more' || b.type === 'check' || b.type === 'practice') group.push(b);
            else { flush(); html += renderBlock(b, ctx); }
        });
        flush();
        return html;
    }

    function blockMain(b, ctx) {
        let main = '';
        switch (b.type) {
            case 'para':
                main = `<p>${inline(b.text)}</p>`; break;
            case 'definition':
                main = `<div class="def"><span class="box-label">Definition</span><span class="term">${inline(b.term)}</span>
                    <p>${inline(b.text)}</p>
                    ${b.latex ? `<div class="def-math">$$${esc(b.latex)}$$</div>` : ''}
                    ${b.own_words ? `<div class="own">${inline(b.own_words)}</div>` : ''}</div>`;
                break;
            case 'formula':
                main = `<div class="formula">${b.name ? `<span class="box-label fname">${inline(b.name)}</span>` : ''}<div class="fx">$$${esc(b.latex)}$$</div>
                    ${b.where ? `<ul>${b.where.map(([s, m]) => `<li><span class="sym">$${esc(s)}$</span> ${inline(m)}</li>`).join('')}</ul>` : ''}
                    ${b.note ? `<p class="fnote">${inline(b.note)}</p>` : ''}</div>`;
                break;
            case 'trap':
                main = `<div class="trap">${label('fa-triangle-exclamation', 'Trap')}<p>${inline(b.text)}</p></div>`; break;
            case 'hook':
                main = `<div class="hook"><span class="box-label">Memory hook</span>${inline(b.text)}</div>`; break;
            case 'example': {
                // solution: a built solution (qx-solution 3.2) plays here with the solution page's own player, mounted
                // after the page is drawn (mountSolutions); its written steps stay in steps for Quick revision
                if (b.solution && window.QXSolution && QXSolution.playable(b.solution)) {
                    main = `<div class="example ex-sol">${label('fa-pen', 'Worked example')}<div class="ex-sol-host" data-ex="${esc(b.id)}"><p class="prob">${inline(b.problem)}</p></div></div>`;
                    break;
                }
                // play: one maths spec (or null) per step: the steps play with the scroll, with moving pictures (worked_steps)
                const play = Array.isArray(b.play) && b.play.length === b.steps.length && QF && QF.families && QF.families.worked_steps;
                // the question goes inside the played example: it stays on screen and numbers are copied from it
                const sol = play ? (QF.renderLive || QF.renderSafe)('worked_steps', { problem: b.problem, steps: b.steps.map((s, i) => (b.play[i] ? { say: typeof s === 'string' ? s : s.say, maths: b.play[i] } : { say: s })), at: 0 }, { id: `ex-${b.id}`, label: plainLabel(b.problem) })
                    : `<p class="prob">${inline(b.problem)}</p><ol>${b.steps.map(s => `<li>${exStep(s)}</li>`).join('')}</ol>`;
                main = `<div class="example${play ? ' ex-play' : ''}">${label('fa-pen', 'Worked example')}${sol}</div>`;
                break;
            }
            case 'lab':
                // a chapter lab (labs-*.js): a bigger self-contained interactive, mounted after the page is drawn (postRender)
                main = `<figure class="lab"><div class="lab-host" data-lab="${esc(b.lab || '')}" data-params="${esc(JSON.stringify(b.params || {}))}"></div>${b.caption ? `<figcaption>${inline(b.caption)}</figcaption>` : ''}</figure>`;
                break;
            case 'figure': {
                // v1.1: {tool, params, fig_id} from the figure library; older notes: template / spec
                const tpl = b.template || b.figure;
                // tools with sliders come with them in the notes (renderLive); a block can narrow them (controls) or turn them off (interactive: false)
                const art = b.tool ? (QF.renderLive || QF.renderSafe)(b.tool, b.params || {}, { id: b.fig_id || `fig-${b.id}`, label: plainLabel(b.caption), controls: b.controls, interactive: b.interactive, animate: b.animate, presets: b.presets, cards: b.cards })
                    : b.spec ? plotSpec(b.spec, b.caption || '') : FIG[tpl] ? FIG[tpl](b.caption || '')
                    : `<p class="fig-missing">Figure "${esc(tpl)}" isn't in the template library.</p>`;
                main = `<figure class="figure">${art}${b.caption ? `<figcaption>${inline(b.caption)}</figcaption>` : ''}</figure>`;
                break;
            }
            case 'list':
                main = renderList(b); break;
            case 'table':
                main = renderTable(b); break;
            case 'derivation':
                main = renderDerivation(b); break;
            case 'contrast':
                main = renderContrast(b); break;
            case 'cards':
                main = renderCards(b); break;
            case 'tip':
                main = `<div class="tipbox">${label('fa-star', 'Exam tip')}<p>${inline(b.text)}</p></div>`; break;
            case 'topper':
                main = renderTopper(b, ctx); break;
            case 'check':
                main = renderCheck(b); break;
            case 'practice':
                main = renderPractice(b); break;
            default:
                main = `<p>${inline(b.text || '')}</p>`;
        }
        return main;
    }

    /* list: bullet / numbered / checklist points; an item may carry one level of sub-points */
    function renderList(b) {
        const tag = b.style === 'number' ? 'ol' : 'ul';
        const items = (b.items || []).map(it => {
            const sub = it && typeof it === 'object' && Array.isArray(it.sub) && it.sub.length
                ? `<ul>${it.sub.map(s => `<li>${inline(s)}</li>`).join('')}</ul>` : '';
            return `<li>${inline(listText(it))}${sub}</li>`;
        }).join('');
        return `<div class="nlist nlist-${esc(b.style || 'bullet')}">${b.title ? `<span class="box-label">${inline(b.title)}</span>` : ''}<${tag}>${items}</${tag}></div>`;
    }

    /* table: comparisons (distance vs displacement, kingdom vs kingdom); cells take inline markup and $math$ */
    function renderTable(b) {
        const head = (b.columns || []).map(c => `<th scope="col">${inline(c)}</th>`).join('');
        const rows = (b.rows || []).map(r => `<tr>${r.map((c, i) => i === 0 && b.row_headers !== false
            ? `<th scope="row">${inline(c)}</th>` : `<td>${inline(c)}</td>`).join('')}</tr>`).join('');
        return `<figure class="ntable">${b.title ? `<span class="box-label">${inline(b.title)}</span>` : ''}
            <div class="ntable-scroll"><table><thead><tr>${head}</tr></thead><tbody>${rows}</tbody></table></div>
            ${b.caption ? `<figcaption>${inline(b.caption)}</figcaption>` : ''}</figure>`;
    }

    /* derivation: one line of maths per step with the reason beside it, ending in the boxed result */
    /* a worked-example step: a plain string (older notes), or {say, math: [lines]}: the words first, then the maths like
       on a board, one line per row with the = signs lined up (each line "lhs &= rhs" or "&= next") */
    function exStep(s) {
        if (typeof s === 'string') return inline(s);
        const say = s.say ? `<div class="st-say">${inline(s.say)}</div>` : '';
        const lines = (s.math || []).filter(Boolean).map(l => (/^\s*\[/.test(l) ? '{}' + l : l));   // a line opening with [ is not a row gap
        const math = lines.length ? `<div class="st-math">${esc('$$\\begin{aligned}' + lines.join('\\\\') + '\\end{aligned}$$')}</div>` : '';
        return say + math;
    }

    function renderDerivation(b) {
        const steps = (b.steps || []).map(s => `<li><div class="d-row"><div class="d-math">${s.latex ? `$$${esc(s.latex)}$$` : ''}</div>
            <div class="d-why">${inline(s.why || '')}</div></div></li>`).join('');
        return `<div class="derive">${label('fa-stairs', 'Derivation' + (b.title ? ': ' + inline(b.title) : ''))}
            ${b.given ? `<p class="d-given"><b>Start from:</b> ${inline(b.given)}</p>` : ''}
            <ol>${steps}</ol>
            ${b.result ? `<div class="d-result">$$${esc(b.result)}$$</div>` : ''}</div>`;
    }

    /* reviewer view: what Jev found missing from the NCERT section, and keyword coverage */
    function renderReviewSummary() {
        const v = state.review && state.verify;
        if (!v) return '';
        const cov = Object.values(v.coverage || {});
        const count = x => cov.filter(c => c.verdict === x).length;
        const gaps = cov.filter(c => c.verdict !== 'covered').sort((a, b) => b.confidence - a.confidence);
        const kwMiss = Object.entries(v.keywords || {}).filter(([, ok]) => !ok).map(([k]) => k);
        const bl = Object.values(v.blocks || {});
        return `<div class="jev-summary"><b><i class="fa-solid fa-scale-balanced"></i> Reviewer view: checked against NCERT 2.3 by Jev (${esc(v.model)})</b><br>
            Source statements: <b>${count('covered')}</b> covered · <b>${count('partly')}</b> partly · <b>${count('missing')}</b> missing · <b>${count('contradicted')}</b> contradicted.
            Note blocks: <b>${bl.filter(b => b.verdict === 'supported').length}</b> supported · <b>${bl.filter(b => b.verdict === 'beyond').length}</b> beyond the book · <b>${bl.filter(b => b.verdict === 'contradicted').length}</b> contradicted.
            Keywords: <b>${Object.values(v.keywords || {}).filter(Boolean).length}/${Object.keys(v.keywords || {}).length}</b>${kwMiss.length ? ` (missing: ${kwMiss.map(esc).join(', ')})` : ''}.
            ${gaps.length ? `<ul>${gaps.map(g => `<li><b>${esc(g.verdict)}</b> (${g.confidence.toFixed(2)}${g.confidence < 0.7 ? ', a human should check' : ''}): ${esc(g.statement.slice(0, 160))}</li>`).join('')}</ul>` : ''}</div>`;
    }

    /* reviewer view: Jev's verdict on whether the NCERT section supports this block */
    function reviewChip(b) {
        if (!state.review || !state.verify) return '';
        const v = (state.verify.blocks || {})[b.id];
        if (!v) return '';
        const cls = v.verdict === 'supported' ? 'ok' : v.verdict === 'contradicted' ? 'bad' : 'warn';
        return `<div class="jev ${cls}" title="Jev: ${esc(JSON.stringify(v.p || {}))}"><i class="fa-solid fa-scale-balanced"></i> Jev: ${esc(v.verdict)} · confidence ${(+v.confidence).toFixed(2)}${v.confidence < 0.7 ? ' · needs a human look' : ''}</div>`;
    }

    function renderTopper(b, ctx) {
        // a model-written note has no theory_key: fall back to the student's theory answer in the same subtopic
        const th = !ctx.sig ? null : b.theory_key ? ctx.sig.theory[b.theory_key]
            : Object.values(ctx.sig.theory).find(t => t.st === ctx.subKey) || null;
        const avg = th
            ? `<div class="col avg mine"><h4>You wrote · ${fmt(th.d)} ${th.sample ? '<span class="sample">SAMPLE</span>' : ''}</h4>
                 <div>“${esc(th.you)}”</div>
                 <ul class="gap">${(th.covered || []).map(x => `<li class="got">${inline(x)}</li>`).join('')}${(th.missed || []).map(x => `<li>${inline(x)}</li>`).join('')}</ul></div>`
            : `<div class="col avg"><h4>An average answer</h4><div>“${inline(b.average)}”</div></div>`;
        return `<div class="topper">${label('fa-arrow-trend-up', 'How a topper writes it')}
            <p class="tq">Q: ${inline(b.prompt)}</p>
            <div class="cols">${avg}<div class="col top"><h4>A topper writes</h4><div>${inline(b.topper)}</div></div></div>
            <p class="why">${inline(b.why)}</p></div>`;
    }

    function renderCheck(b) {
        const qs = (b.questions || []).map(renderQuestion).join('');
        return `<div class="check">${label('fa-circle-question', 'Check yourself')}${qs}${b.explain ? renderExplain(b) : ''}</div>`;
    }

    function renderQuestion(q) {
        const pick = store.get(`check.${who()}.${q.id}`, null);
        const done = pick != null;
        const opts = q.options.map((o, i) => {
            const cls = !done ? '' : i === q.answer ? 'right' : i === pick ? 'wrongpick' : '';
            return `<button type="button" class="opt ${cls}" data-q="${q.id}" data-i="${i}" ${done ? 'disabled' : ''}><span class="lt">${'ABCD'[i]}</span>${inline(o)}</button>`;
        }).join('');
        const fb = !done ? '' : pick === q.answer
            ? `<div class="fb good">✓ Right! ${inline(q.why)}</div>`
            : `<div class="fb bad">✗ Not quite. ${inline(q.why)} <button type="button" class="btn ghost retry" data-retry="${q.id}">Try again</button></div>`;
        return `<div class="cq" id="cq-${q.id}"><p class="qtext">${srcTag(q)}${inline(q.q)}</p><div class="opts">${opts}</div>${fb}${liveExtras(q.id)}</div>`;
    }

    /* practice: questions from the question bank (e.g. NCERT Exemplar) on this subtopic. Options are answered like the
       check; written questions are drafted in the browser and compared with the model answer. */
    const srcTag = q => q.src ? `<span class="src-tag">${esc(q.src)}</span>` : '';
    /* Presentation blocks (2026-11-15).
       contrast: one shared scene (any figure tool, also panels) with two cases side by side under it, each a coloured
         title and its facts, then the one-line verdict: "same speed, different velocity".
         {title?, figure?: {tool, params, fig_id?, presets?, cards?}, sides: [{title, tone, facts: [[label, value]]}] (2), verdict, caption?}
       cards: twin formula cards: each the formula, the story's numbers put in, and the answer large in its colour.
         {title?, cards: [{title, tone, latex: [line, ...], result}] (2-3), caption?}
       tone = the quantity's colour across the topic: blue, green, red, amber. */
    const TONES = new Set(['blue', 'green', 'red', 'amber']);
    const tone = t => (TONES.has(t) ? t : 'blue');
    function renderContrast(b) {
        const f = b.figure || {};
        const fig = f.tool ? `<div class="ct-fig">${(QF.renderLive || QF.renderSafe)(f.tool, f.params || {}, { id: f.fig_id || `ct-${b.id}`, label: plainLabel(b.title || b.verdict), interactive: f.interactive, controls: f.controls, presets: f.presets, cards: f.cards })}</div>` : '';
        const sides = (b.sides || []).map(sd => `<div class="ct-side ct-${tone(sd.tone)}"><div class="ct-name">${inline(sd.title)}</div>
            <dl>${(sd.facts || []).map(([k, v]) => `<div><dt>${inline(k)}</dt><dd>${inline(v)}</dd></div>`).join('')}</dl></div>`).join('');
        return `<div class="contrast">${b.title ? `<span class="box-label">${inline(b.title)}</span>` : ''}${fig}<div class="ct-sides">${sides}</div>
            ${b.verdict ? `<p class="ct-verdict">${inline(b.verdict)}</p>` : ''}${b.caption ? `<p class="ct-cap">${inline(b.caption)}</p>` : ''}</div>`;
    }
    function renderCards(b) {
        const cards = (b.cards || []).map(c => `<div class="fc-card fc-${tone(c.tone)}"><div class="fc-name">${inline(c.title)}</div>
            ${(c.latex || c.lines || []).map(l => `<div class="fc-line">$$${esc(l)}$$</div>`).join('')}
            <div class="fc-result">${inline(c.result)}</div></div>`).join('');
        return `<div class="fcards">${b.title ? `<span class="box-label">${inline(b.title)}</span>` : ''}<div class="fc-row">${cards}</div>
            ${b.caption ? `<p class="fc-cap">${inline(b.caption)}</p>` : ''}</div>`;
    }
    function renderPractice(b) {
        const qs = (b.questions || []).map(renderQuestion).join('');
        const ws = (b.written || []).map(renderWritten).join('');
        return `<div class="check practice">${label('fa-book-open', b.source || 'Practice')}${qs}${ws}</div>`;
    }
    function renderWritten(w) {
        const draft = store.get(`explain.${who()}.${w.id}`, '');
        const shown = store.get(`ansShown.${who()}.${w.id}`, false);
        // signed in: the answer is graded and kept; otherwise it stays in this browser and the student compares it
        const graded = live() && state.live.results[w.id] && !state.live.results[w.id].error;
        const actions = live()
            ? `<div class="ex-actions"><button type="button" class="btn" data-grade="${w.id}">Check my answer</button>${micBtn(w.id)}</div>`
            : shown ? '' : `<div class="ex-actions"><button type="button" class="btn" data-show-ans="${w.id}">Show model answer</button></div>`;
        return `<div class="cq wq" id="wq-${w.id}"><p class="qtext">${srcTag(w)}${inline(w.q)}</p>
            <textarea data-draft="${w.id}" placeholder="${live() ? 'Write or say your answer…' : 'Write your answer…'}" aria-label="Your answer">${esc(draft)}</textarea>
            ${actions}${shown || graded ? `<div class="fb good model"><b>Model answer:</b> ${inline(w.answer)}</div>` : ''}${liveExtras(w.id)}</div>`;
    }

    function renderExplain(b) {
        const ex = b.explain;
        const draft = store.get(`explain.${who()}.${b.id}`, '');
        const shown = store.get(`explainShown.${who()}.${b.id}`, false);
        const ticks = store.get(`ticks.${who()}.${b.id}`, []);
        const n = ex.key_points.filter((_, i) => ticks[i]).length;
        return `<div class="explain" id="ex-${b.id}">
            <p class="qtext"><b>Explain it:</b> ${inline(ex.prompt)}</p>
            <textarea data-draft="${b.id}" placeholder="Write it the way you would in an exam…" aria-label="Your explanation">${esc(draft)}</textarea>
            <div class="ex-actions">
                ${live() ? `<button type="button" class="btn" data-grade="${b.id}">Check my answer</button>${micBtn(b.id)}` : ''}
                ${shown ? '' : `<button type="button" class="btn ${live() ? 'ghost' : ''}" data-reveal="${b.id}">Compare with key points</button>`}
                ${live() ? '' : '<span>Saved in this browser only.</span>'}
            </div>
            ${shown ? `<ul class="kp">${ex.key_points.map((k, i) => `<li><input type="checkbox" id="kp-${b.id}-${i}" data-tick="${b.id}" data-k="${i}" ${ticks[i] ? 'checked' : ''}><label for="kp-${b.id}-${i}">${inline(k)}</label></li>`).join('')}</ul>
                <div class="score" data-score="${b.id}">${n} of ${ex.key_points.length} key points covered${n === ex.key_points.length ? '. Topper level!' : ''}</div>` : ''}
            ${liveExtras(b.id)}
        </div>`;
    }

    /* ==========================================================================
       Answers that count (a signed-in student in the app). Every notes question (practice, check, explain) is graded
       by the main server and remembered: the first answer for good; after a wrong start, the latest answer until a
       correct one. The record shows under the question; a weak written answer opens a short chat with a tutor.
       ========================================================================== */
    const live = () => !!(state.session && state.session.apiBase && state.chapterId);
    const plain = t => String(t || '').replace(/\{\{[\w-]+\.[\w-]+\|(.+?)\}\}/g, '$1').replace(/\*\*|==|__/g, '').replace(/\*([^*]+)\*/g, '$1').trim();
    const VERDICT = { correct: ['good', '✓ Correct'], partially_correct: ['almost', '◐ Partly right'], incorrect: ['bad', '✗ Not yet'] };
    const day = iso => iso ? new Date(iso).toLocaleDateString('en-IN', { day: 'numeric', month: 'short' }) : '';

    // every answerable item of this topic's note: DOM id -> what the server needs
    function buildItems() {
        state.items = {};
        if (!state.chapterId) return;
        const key = id => `${state.chapterId}:${state.version}:${id}`;
        const concepts = Object.values(state.note.concepts || {});
        const tipFor = (s, b) => {
            const c = concepts.find(x => x.block === b.id) || concepts.find(x => s.blocks.some(y => y.id === x.block));
            return c ? plain(c.tip) : '';
        };
        state.note.subtopics.forEach(s => (s.blocks || []).forEach(b => {
            const base = { subtopic_id: s.id, tip: tipFor(s, b), sub: s };
            if (b.type === 'check') {
                (b.questions || []).forEach(q => { state.items[q.id] = { ...base, item_key: key(q.id), kind: 'mcq', question: plain(q.q),
                    options: q.options.map(plain), correct_index: q.answer, why: plain(q.why) }; });
                if (b.explain) state.items[b.id] = { ...base, item_key: key(b.id), kind: 'explain', question: plain(b.explain.prompt),
                    key_points: b.explain.key_points.map(plain) };
            }
            if (b.type === 'practice') {
                (b.questions || []).forEach(q => { state.items[q.id] = { ...base, item_key: q.qid || key(q.id), question_id: q.qid,
                    kind: q.options.length === 2 && q.options[0] === 'True' ? 'tof' : 'mcq', question: plain(q.q),
                    options: q.options.map(plain), correct_index: q.answer, why: plain(q.why) }; });
                (b.written || []).forEach(w => { state.items[w.id] = { ...base, item_key: w.qid || key(w.id), question_id: w.qid,
                    kind: 'written', question: plain(w.q), reference_answer: plain(w.answer) }; });
            }
        }));
    }
    const itemRecord = id => state.items[id] ? state.live.records[state.items[id].item_key] : null;

    async function api(path, body) {
        const s = state.session;
        const r = await fetch(s.apiBase.replace(/\/$/, '') + path, {
            method: body ? 'POST' : 'GET',
            headers: { Authorization: `Bearer ${s.accessToken}`, ...(body ? { 'Content-Type': 'application/json' } : {}) },
            body: body ? JSON.stringify(body) : undefined
        });
        const data = await r.json().catch(() => ({}));
        if (!r.ok) throw new Error(typeof data.detail === 'string' ? data.detail : `Request failed (${r.status})`);
        return data;
    }
    async function loadRecords() {
        if (!live()) return;
        try {
            const { records } = await api(`/api/v1/notes/records?chapter_id=${encodeURIComponent(state.chapterId)}`);
            state.live.records = Object.fromEntries(records.map(r => [r.item_key, r]));
            render();
        } catch (e) { console.warn('[notes] could not load your answers', e); }
    }
    // grade the answer just given; the server updates the record under the rules
    async function submitAnswer(id, answer) {
        const it = state.items[id];
        if (!it || !live()) return;
        state.live.busy[id] = true;
        redrawItem(id);
        try {
            const { sub, ...item } = it;
            const out = await api('/api/v1/notes/attempt', { ...item, ...answer, chapter_id: state.chapterId, topic: state.version });
            state.live.results[id] = out.result;
            state.live.records[it.item_key] = out.record;
        } catch (e) {
            state.live.results[id] = { error: e.message };
        }
        delete state.live.busy[id];
        redrawItem(id);
    }
    function liveExtras(id) {
        if (!live() || !state.items[id]) return '';
        const res = state.live.results[id];
        const it = state.items[id];
        const busy = state.live.busy[id] ? '<div class="lv-busy">Checking your answer…</div>' : '';
        const written = it.kind === 'written' || it.kind === 'explain';
        let now = '';
        if (res && res.error) now = `<div class="fb bad">${esc(res.error)}</div>`;
        else if (res && written) {
            const [cls, word] = VERDICT[res.verdict] || VERDICT.incorrect;
            const f = res.feedback || {};
            now = `<div class="fb ${cls} lv-now"><b>${word}${res.score != null ? ` · ${Math.round(res.score)}%` : ''}</b> ${esc(f.feedback || '')}
                ${f.tip ? `<div class="lv-tip"><b>Tip:</b> ${esc(f.tip)}</div>` : ''}
                ${res.verdict !== 'correct' && !state.live.chats[id] ? `<div class="ex-actions"><button type="button" class="btn ghost" data-chat="${id}">Talk it through</button></div>` : ''}</div>`;
        }
        return busy + now + renderRecord(id) + renderChat(id);
    }
    // the student's own record: the first answer, and after a wrong start the latest one
    function renderRecord(id) {
        const r = itemRecord(id);
        if (!r) return '';
        const it = state.items[id];
        const txt = a => a && a.answer ? esc(a.answer.text || '') : '';
        const tip = a => a && a.feedback && a.feedback.tip ? `<div class="lv-tip"><b>Tip:</b> ${esc(a.feedback.tip)}</div>` : '';
        const fbk = a => a && a.feedback && a.feedback.feedback && (it.kind === 'written' || it.kind === 'explain')
            ? `<div class="lv-fb">${esc(a.feedback.feedback)}</div>` : '';
        const first = r.first.verdict === 'correct'
            ? `<div class="lv-rec good"><span class="lv-h">✓ Your answer · ${day(r.first.at)}</span><div class="lv-ans">${txt(r.first)}</div>${fbk(r.first)}</div>`
            : `<div class="lv-rec bad"><span class="lv-h">✗ Your first answer · ${day(r.first.at)}</span><div class="lv-ans">${txt(r.first)}</div>${fbk(r.first)}${tip(r.first)}</div>`;
        const latest = !r.latest ? '' : `<div class="lv-rec ${r.latest.verdict === 'correct' ? 'good' : 'bad'}"><span class="lv-h">${r.latest.verdict === 'correct'
            ? `✓ Got it right · ${day(r.latest.at)}` : `Latest answer · ${day(r.latest.at)}`}</span><div class="lv-ans">${txt(r.latest)}</div>${fbk(r.latest)}${r.latest.verdict === 'correct' ? '' : tip(r.latest)}</div>`;
        return `<div class="lv-record"><span class="box-label">Your record${r.attempts > 1 ? ` · ${r.attempts} tries` : ''}</span>${first}${latest}</div>`;
    }
    function renderChat(id) {
        const c = state.live.chats[id];
        if (!c) return '';
        const msgs = (c.messages || []).map(m => `<div class="lv-msg ${m.role === 'student' ? 'student' : 'tutor'}">${inline(m.text)}</div>`).join('');
        const end = c.status === 'understood' ? '<div class="lv-end">Now answer the question again above.</div>'
            : c.status === 'limit' ? `<div class="lv-end">${esc(c.reply || 'That is enough chat for now.')}</div>` : '';
        const input = c.status !== 'open' || !c.messages.length ? '' : `<div class="lv-input"><textarea data-chatbox="${id}" rows="2" placeholder="Reply, or ask your doubt…">${esc(store.get(`chat.${who()}.${id}`, ''))}</textarea>
            <div class="ex-actions"><button type="button" class="btn" data-send="${id}" ${c.busy ? 'disabled' : ''}>${c.busy ? 'Thinking…' : 'Send'}</button>${micBtn('chat:' + id)}
            <span>${c.turns_left} ${c.turns_left === 1 ? 'reply' : 'replies'} left</span></div></div>`;
        return `<div class="lv-chat" id="chat-${id}"><span class="box-label">Talk it through</span>${msgs}${c.busy && !c.messages.length ? '<div class="lv-busy">Thinking…</div>' : ''}${end}${input}</div>`;
    }
    function subtopicText(sub) {
        const keep = b => ['para', 'definition', 'list', 'table', 'trap'].includes(b.type);
        return (sub.blocks || []).filter(keep).map(b => plain([b.term, b.text, (b.items || []).map(listText).join('; '),
            (b.rows || []).map(r => r.join(', ')).join('; ')].filter(Boolean).join(' '))).join('\n').slice(0, 6000);
    }
    async function chat(id, message) {
        const it = state.items[id];
        const c = state.live.chats[id] = state.live.chats[id] || { messages: [], status: 'open', turns_left: 0 };
        c.busy = true;
        if (message) c.messages.push({ role: 'student', text: message });
        redrawItem(id);
        try {
            const out = await api('/api/v1/notes/tutor', { item_key: it.item_key, message: message || null, new: !message,
                question: it.question, reference_answer: it.reference_answer, key_points: it.key_points, context: subtopicText(it.sub) });
            Object.assign(c, out);
            store.del(`chat.${who()}.${id}`);
        } catch (e) {
            c.messages.push({ role: 'tutor', text: e.message });
        }
        c.busy = false;
        redrawItem(id);
    }
    function redrawItem(id) {
        const q = state.questions[id], w = state.written && state.written[id];
        const sel = q ? `#cq-${id}` : w ? `#wq-${id}` : `#ex-${id}`;
        const el = $(sel);
        if (!el) return;
        el.outerHTML = q ? renderQuestion(q) : w ? renderWritten(w) : renderExplain(findBlock(id));
        renderMath($(sel));
    }

    /* voice: the app records and transcribes (its speech-to-text) and posts the text back to the page */
    const micBtn = target => state.session && (state.session.capabilities || []).includes('dictate')
        ? `<button type="button" class="btn ghost mic ${state.live.recording === target ? 'on' : ''}" data-mic="${target}" aria-label="Answer by voice"><i class="fa-solid fa-microphone" aria-hidden="true"></i>${state.live.recording === target ? ' Stop' : ''}</button>` : '';
    function onDictation(d) {
        const target = String(d.target || '');
        if (d.state === 'recording') state.live.recording = target;
        else if (state.live.recording === target) state.live.recording = null;
        if (d.text) {
            const chatBox = target.startsWith('chat:');
            const ta = $(chatBox ? `[data-chatbox="${target.slice(5)}"]` : `[data-draft="${target}"]`);
            if (ta) {
                ta.value = (ta.value ? ta.value.trimEnd() + ' ' : '') + d.text;
                store.set(chatBox ? `chat.${who()}.${target.slice(5)}` : `explain.${who()}.${target}`, ta.value);
            }
        }
        if (d.state === 'error' && d.message) console.warn('[notes] voice', d.message);
        $$('[data-mic]').forEach(b => {
            const on = state.live.recording === b.dataset.mic;
            b.classList.toggle('on', on);
            b.innerHTML = '<i class="fa-solid fa-microphone" aria-hidden="true"></i>' + (on ? ' Stop' : '');
        });
    }

    /* margin notes for the concepts this block teaches */
    function sideNotes(b, ctx) {
        const note = state.note;
        return Object.entries(note.concepts)
            .filter(([, c]) => c.block === b.id)
            .map(([k]) => ctx.sig.concepts[k])
            .filter(Boolean)
            .map(s => marginCard(s, note))
            .join('');
    }

    function marginCard(sig, note) {
        const c = note.concepts[sig.key];
        const L = sig.latest;
        const isNew = L.d > note.generated_on && (sig.state === 'slip' || sig.state === 'almost');
        const hist = `<div class="hist">${sig.last3.map(a => `<i class="h ${a.r}" title="${fmt(a.d)}: ${a.r}"></i>`).join('')}<span>last ${sig.last3.length} ${sig.last3.length === 1 ? 'try' : 'tries'}, latest ${fmt(L.d)}</span></div>`;
        const regraded = sig.last3.find(a => a.regraded);
        const flag = regraded ? `<div class="flag"><i class="fa-solid fa-flag"></i> ${esc(regraded.regraded)}</div>` : '';
        // the idea stays on the note; the full question and answers open in a popup
        const qa = () => `<button type="button" class="see-q" data-attempts="${sig.key}"><i class="fa-regular fa-file-lines"></i> See the question${sig.last3.length > 1 ? `s (${sig.last3.length})` : ''}</button>`;
        const sample = L.sample ? ' <span class="sample">SAMPLE</span>' : '';
        const newTag = isNew ? ' <span class="new">NEW</span>' : '';
        const title = `<p class="ctitle">${inline(c.label)}</p>`;
        switch (sig.state) {
            case 'slip':
                return `<aside class="mnote slip"><h5><i class="fa-solid fa-triangle-exclamation"></i> Careful: you slipped here${newTag}${sample}</h5>${title}<p class="fix">${inline(c.tip)}</p>${hist}${qa()}${flag}</aside>`;
            case 'almost':
                return `<aside class="mnote almost"><h5>Almost! Partly right${newTag}${sample}</h5>${title}<p class="fix">${inline(c.tip)}</p>${hist}${qa()}${flag}</aside>`;
            case 'fixed': {
                const bad = [...sig.last3].reverse().find(a => a.r !== 'correct');
                return `<aside class="mnote fixed"><h5>✓ You fixed this</h5>${title}<div>Wrong on ${fmt(bad.d)}, right on ${fmt(L.d)}. Nice! Revise it once more so it sticks.</div>${hist}${qa()}${flag}</aside>`;
            }
            case 'strong':
                return `<aside class="mnote strong"><h5>✓ Strong here</h5>${title}<div>${sig.last3.length} of ${sig.last3.length} right. Just skim this part.</div>${hist}${qa()}${flag}</aside>`;
            default:
                return `<aside class="mnote ok"><h5>✓ Looks good</h5>${title}<div>Right in your only try so far.</div>${hist}${qa()}${flag}</aside>`;
        }
    }

    function renderMap(ctx) {
        const stu = student();
        if (!ctx.sig) return `<div class="map" id="nb-map"><div class="map-head"><h3>Plain notes</h3></div>
            <p class="why-new" style="font-family:var(--f-clean);font-size:13px;color:var(--pencil);margin:6px 0 0">Choose a student at the top to see their personal layer: slips, strengths and what's new since these notes were made.</p></div>`;
        const cards = state.note.subtopics.map((s, i) => {
            const x = ctx.sig.subs[s.key];
            const conf = store.get(`conf.${who()}.${s.key}`, null);
            return `<a class="map-card" href="#sec-${s.key}">
                <span class="pill s-${x.status}">${STATUS_TEXT[x.status]}</span>
                <span class="mc-name">${i + 1}. ${esc(s.name)}</span>
                <span class="mc-stat">${x.total ? `${x.right} of ${x.total} right${x.slips ? ` · ${x.slips} slip${x.slips > 1 ? 's' : ''} to fix` : ''}` : 'No questions answered yet'}</span>
                ${conf ? `<div class="mc-conf">You marked: ${conf === 'got' ? 'Got it' : 'Still unsure'}</div>` : ''}
            </a>`;
        }).join('');
        // group new slips by the idea they belong to (one answer can touch two ideas)
        const groups = new Map();
        ctx.sig.fresh.forEach(([k, a]) => {
            if (!state.note.concepts[k]) return;
            if (!groups.has(k)) groups.set(k, []);
            groups.get(k).push(a);
        });
        const freshList = groups.size ? `<div class="map-new"><h4>New since these notes were made (${fmt(state.note.generated_on)})</h4>
            <p class="why-new">These notes were made once, on ${fmt(state.note.generated_on)}. Since then ${esc(stu.student.name)} answered ${ctx.sig.attempts.filter(a => a.d > state.note.generated_on).length} more questions. Slips in these ideas were added next to the right paragraphs automatically. Nothing was regenerated.</p>
            <ul>${[...groups].map(([k, list]) => {
                const c = state.note.concepts[k];
                const dates = [...new Set(list.map(a => fmt(a.d)))].join(', ');
                const sample = list.some(a => a.sample) ? ', incl. sample' : '';
                const s = ctx.sig.concepts[k];
                const since = s && (s.state === 'fixed' || s.state === 'strong') ? ` <b style="color:var(--green)">✓ fixed on ${fmt(s.latest.d)}</b>` : '';
                return `<li><a href="#blk-${c.block}">${inline(c.label)}</a>: ${list.length} slip${list.length > 1 ? 's' : ''} (${dates}${sample})${since}</li>`;
            }).join('')}</ul></div>` : '';
        return `<div class="map" id="nb-map">
            <div class="map-head"><h3>${esc(stu.student.name)}'s map for this topic</h3>
                <span class="who">Record as of ${fmt(state.asOf)} · last 3 tries per idea · ${ctx.sig.attempts.length} answers used</span></div>
            <div class="map-grid">${cards}</div>
            ${freshList}
            <div class="map-legend">
                <span><i style="background:var(--ink)"></i>blue ink = the notes</span>
                <span><i style="background:var(--marker)"></i>marker = key words</span>
                <span><i style="background:var(--sticky-red)"></i>red note = your slip</span>
                <span><i style="background:var(--sticky-amber)"></i>amber = almost</span>
                <span><i style="background:var(--sticky-green)"></i>green = your strength</span>
            </div></div>`;
    }

    /* how this subtopic connects to the rest of the chapter: subtopic.links = [{dir: 'builds_on'|'leads_to', topic: '1.5',
       sub: '<subtopic key>', text: 'the one-line connection'}]; a tap opens that topic at that subtopic */
    const LINK_HEAD = { builds_on: ['Builds on', 'fa-arrow-turn-up'], leads_to: ['Leads to', 'fa-arrow-turn-down'] };
    function renderLinks(s, dir) {
        const links = (s.links || []).filter(l => l.dir === dir && l.topic && l.text);
        if (!links.length) return '';
        const [head, icon] = LINK_HEAD[dir];
        const ready = state.manifest ? new Set(state.manifest.topics.filter(t => t.status === 'ready').map(t => t.number)) : null;
        const name = l => {
            const t = state.manifest && state.manifest.topics.find(x => x.number === l.topic);
            const sub = t && (t.subtopics || []).find(x => x.key === l.sub);
            return `${l.topic} ${sub ? sub.name : t ? t.name : ''}`.trim();
        };
        return `<div class="row"><div class="main"><div class="xlinks x-${dir}"><span class="xl-head"><i class="fa-solid ${icon}"></i> ${head}</span>
            ${links.map(l => {
                const can = l.topic === state.version || (ready && ready.has(l.topic));
                return `<div class="xl">${can ? `<button type="button" class="xl-go" data-xlink="${esc(l.topic)}|${esc(l.sub || '')}">${esc(name(l))}</button>`
                    : `<b>${esc(name(l))}</b>`} <span class="xl-why">${inline(l.text)}</span></div>`;
            }).join('')}</div></div><div class="side"></div></div>`;
    }
    async function followLink(topic, sub) {
        const other = topic !== state.version;
        if (other) {
            await switchTopic(topic);
            await new Promise(r => setTimeout(r, 350));   // figures and maths settle the new page's layout first
        }
        const el = sub && document.getElementById(`sec-${sub}`);
        if (el) el.scrollIntoView({ behavior: other ? 'auto' : 'smooth', block: 'start' });
    }

    function renderSectionEnd(s) {
        const conf = store.get(`conf.${who()}.${s.key}`, null);
        return `<div class="row"><div class="main"><div class="sec-end" data-sec-end="${s.key}">How do you feel about this part?
            <button type="button" class="conf-btn got ${conf === 'got' ? 'on' : ''}" data-conf="${s.key}" data-v="got"><i class="fa-regular fa-thumbs-up"></i> Got it</button>
            <button type="button" class="conf-btn unsure ${conf === 'unsure' ? 'on' : ''}" data-conf="${s.key}" data-v="unsure"><i class="fa-regular fa-circle-question"></i> Still unsure</button>
        </div></div><div class="side"></div></div>`;
    }

    /* ==========================================================================
       Quick revision: every definition, formula, trap and must-remember line on
       one page, plus flashcards. Weak ideas (from the personal layer) come first.
       ========================================================================== */
    const REV_KIND = { definition: ['Def', 'fa-book'], formula: ['Formula', 'fa-square-root-variable'], trap: ['Trap', 'fa-triangle-exclamation'], para: ['Remember', 'fa-star'], tip: ['Exam tip', 'fa-star'] };
    function revisionItems() {
        return state.note.subtopics.map(s => ({
            s,
            items: s.blocks.filter(b => b.quick || b.type === 'definition' || b.type === 'formula' || b.type === 'trap').map(b => ({
                b, kind: REV_KIND[b.type] ? b.type : 'para',
                text: b.quick || (b.type === 'formula' ? `$${b.latex}$` : b.text || '')
            }))
        }));
    }
    function weakBlocks(ctx) {
        if (!ctx.sig) return [];
        return Object.entries(state.note.concepts)
            .map(([k, c]) => ({ k, c, s: ctx.sig.concepts[k] }))
            .filter(x => x.s && (x.s.state === 'slip' || x.s.state === 'almost'));
    }
    function renderRevision(ctx) {
        const groups = revisionItems();
        const weak = weakBlocks(ctx);
        const nCards = groups.reduce((n, g) => n + g.items.filter(i => i.kind !== 'para').length, 0);
        const weakHtml = weak.length ? `<section class="rev-weak"><h3><i class="fa-solid fa-triangle-exclamation"></i> Revise these first (${weak.length})</h3>
            <p class="rev-sub">Where ${esc(student().student.name)} slipped in the last 3 tries. Each fix is one line.</p>
            <ul>${weak.map(x => `<li><button type="button" class="rev-go" data-goto="${esc(x.c.block)}"><b>${inline(x.c.label)}</b></button> → ${inline(x.c.tip)}</li>`).join('')}</ul></section>` : '';
        const secs = groups.map(({ s, items }, i) => {
            const st = ctx.sig && ctx.sig.subs[s.key] ? ctx.sig.subs[s.key].status : null;
            return `<section class="rev-sec"><h3>${i + 1}. ${esc(s.name)} ${st ? `<span class="pill s-${st}">${STATUS_TEXT[st]}</span>` : ''}</h3>
                <ul>${items.map(it => {
                    const [tag, icon] = REV_KIND[it.kind];
                    const term = it.b.type === 'definition' ? `<b>${inline(it.b.term)}:</b> ` : it.b.type === 'formula' && it.b.name ? `<b>${inline(it.b.name)}:</b> ` : '';
                    return `<li class="rev-item k-${it.kind}"><span class="k"><i class="fa-solid ${icon}"></i> ${tag}</span><span class="rev-text">${term}${inline(it.text)}</span>
                        <button type="button" class="rev-go" data-goto="${esc(it.b.id)}" title="Open in the notes">↗</button></li>`;
                }).join('') || '<li class="rev-empty">Nothing marked for revision in this subtopic.</li>'}</ul></section>`;
        }).join('');
        return `<div class="rev">
            <div class="rev-head"><div><h2>Quick revision</h2><p class="rev-sub">Everything you must know for the exam, on one page. Tap ↗ to open that part of the notes.</p></div>
                <button type="button" class="btn" data-flash><i class="fa-solid fa-layer-group"></i> Flashcards (${nCards})</button></div>
            ${weakHtml}
            <div class="rev-grid">${secs}</div>
            <section class="rev-sec rev-recap"><h3>★ 30-second recap</h3><ol>${state.note.recap.map(r => `<li>${inline(r)}</li>`).join('')}</ol></section>
        </div>`;
    }

    /* flashcards: definitions, formulas and traps; weak ones first */
    function startFlashcards() {
        const ctx = { sig: computeSignals(state.note, student(), state.asOf) };
        const weakIds = new Set(weakBlocks(ctx).map(x => x.c.block));
        const weakSubs = new Set(state.note.subtopics.filter(s => ctx.sig && ctx.sig.subs[s.key] && ctx.sig.subs[s.key].status === 'revise').map(s => s.key));
        const cards = [];
        revisionItems().forEach(({ s, items }) => items.filter(i => i.kind !== 'para').forEach(it => {
            const front = it.b.type === 'definition' ? `Define: <b>${inline(it.b.term)}</b>`
                : it.b.type === 'formula' ? `Write the formula: <b>${inline(it.b.name || 'formula')}</b>`
                : `What's the trap here? <b>${inline(plainStart(it.b.text, 7))}</b>`;
            cards.push({ id: it.b.id, sub: s.name, front, back: inline(it.text), weight: weakIds.has(it.b.id) ? 0 : weakSubs.has(s.key) ? 1 : 2 });
        }));
        cards.sort((a, b) => a.weight - b.weight);
        const deck = { cards, i: 0, shown: false, knew: 0, again: 0 };
        const draw = () => {
            const body = $('#nb-dialog .dlg-body');
            if (deck.i >= deck.cards.length) {
                body.innerHTML = `<h3>Done! 🎉</h3><p>You knew <b>${deck.knew}</b> of ${deck.cards.length}. ${deck.again ? `${deck.again} marked "revise again". They'll come first next time.` : 'Topper level.'}</p>
                    <div class="dlg-actions"><button type="button" class="btn" data-close>Close</button></div>`;
                return;
            }
            const c = deck.cards[deck.i];
            const past = store.get(`fc.${who()}.${state.note.id}.${c.id}`, null);
            body.innerHTML = `<div class="fc-top"><span>${deck.i + 1} / ${deck.cards.length} · ${esc(c.sub)}</span>${c.weight === 0 ? '<span class="chip-flag">you slipped here</span>' : ''}${past ? `<span class="fc-past">last time: ${past === 'knew' ? 'knew it' : 'revise again'}</span>` : ''}</div>
                <div class="fc-card"><div class="fc-front">${c.front}</div>${deck.shown ? `<div class="fc-back">${c.back}</div>` : ''}</div>
                <div class="dlg-actions">${deck.shown
                    ? `<button type="button" class="btn ghost" data-fc="again">Revise again</button><button type="button" class="btn" data-fc="knew">Knew it</button>`
                    : `<button type="button" class="btn" data-fc="show">Show answer</button>`}
                    <button type="button" class="linkish" data-close>Stop</button></div>`;
            renderMath(body);
        };
        deck.act = v => {
            if (v === 'show') deck.shown = true;
            else {
                store.set(`fc.${who()}.${state.note.id}.${deck.cards[deck.i].id}`, v);
                deck[v === 'knew' ? 'knew' : 'again']++;
                deck.i++; deck.shown = false;
            }
            draw();
        };
        state.deck = deck;
        openDialog('');
        draw();
    }

    /* popup: the full questions behind a margin note */
    function showAttempts(conceptKey) {
        const sig = computeSignals(state.note, student(), state.asOf);
        const s = sig && sig.concepts[conceptKey];
        if (!s) return;
        const c = state.note.concepts[conceptKey] || { label: conceptKey, tip: '' };
        const RES = { correct: ['✓ right', 'ok'], wrong: ['✗ wrong', 'bad'], partial: ['◐ partly right', 'warn'] };
        const rows = [...s.last3].reverse().map(a => {
            const [txt, cls] = RES[a.r] || [a.r, ''];
            return `<article class="att">
                <div class="att-meta"><span class="att-res ${cls}">${txt}</span> ${fmt(a.d)} · ${esc(a.a || '')} · ${esc((a.t || 'theory').toUpperCase())}${a.sample ? ' <span class="sample">SAMPLE</span>' : ''}</div>
                <p class="att-q">${inline(a.q)}</p>
                ${a.you ? `<p class="att-you"><b>You:</b> ${inline(a.you)}</p>` : ''}
                ${a.right ? `<p class="att-right"><b>Right:</b> ${inline(a.right)}</p>` : ''}
                ${a.covered && a.covered.length ? `<p class="att-right"><b>Covered:</b> ${a.covered.map(inline).join('; ')}</p>` : ''}
                ${a.missed && a.missed.length ? `<p class="att-you"><b>Missed:</b> ${a.missed.map(inline).join('; ')}</p>` : ''}
                ${a.regraded ? `<p class="flag"><i class="fa-solid fa-flag"></i> ${esc(a.regraded)}</p>` : ''}
            </article>`;
        }).join('');
        openDialog(`<h3>${inline(c.label)}</h3><p class="dlg-sub">Your last ${s.last3.length} ${s.last3.length === 1 ? 'try' : 'tries'} on this idea, newest first.</p>${rows}
            ${c.tip ? `<p class="fix dlg-fix">${inline(c.tip)}</p>` : ''}
            <div class="dlg-actions"><button type="button" class="btn" data-close>Got it</button></div>`);
    }

    function openDialog(html) {
        const dlg = $('#nb-dialog');
        $('.dlg-body', dlg).innerHTML = html;
        renderMath(dlg);
        if (!dlg.open) dlg.showModal();
    }

    /* ==========================================================================
       Page
       ========================================================================== */
    function render() {
        const note = state.note;
        const sig = computeSignals(note, student(), state.asOf);
        const ctx = { sig };
        const page = $('#nb-page');
        state.annotations.forEach(a => { try { a.remove(); } catch (e) { /* ignore */ } });
        state.annotations = [];

        const author = note.author ? `<b>Written by:</b> ${esc(note.author.model || note.author.kind)}` : '';
        const level = { 'class10-75': 'Class 10 student scoring ~75% (baseline)', 'class11-neet': 'Class 11 · CBSE and NEET' }[note.reading_level] || 'simple language, average student';
        const head = `<div class="doc-head">
                <div class="crumb">${esc(note.chapter.subject)} · Class ${note.chapter.class} · Ch ${note.chapter.number} ${esc(note.chapter.name)}</div>
                <h1>${esc(note.topic.number)} ${esc(note.topic.name)}</h1>
                <div class="meta"><b>Source:</b> ${esc(note.source)} · <b>Written for:</b> ${level} · <b>Notes made:</b> ${fmt(note.generated_on)} 2026 · ${author}</div>
            </div>`;

        page.classList.toggle('no-side', !sig || state.mode === 'revise');
        page.classList.toggle('mode-revise', state.mode === 'revise');
        if (state.mode === 'revise') {
            page.innerHTML = head + renderRevision(ctx);
            renderToc(sig);
            $('#nb-bar-heading').textContent = `Quick revision · ${note.topic.number} ${note.topic.name}`;
            postRender(page);
            return;
        }

        const intro = renderBlocks(note.intro, ctx);
        const secs = note.subtopics.map((s, i) => {
            const st = sig && sig.subs[s.key] ? sig.subs[s.key].status : null;
            const sctx = Object.assign({}, ctx, { subKey: s.key });
            const nMore = s.blocks.filter(b => b.level === 'more' || b.type === 'check').length;
            return `<section class="sec" id="sec-${s.key}" data-sec="${s.key}">
                <div class="sec-head"><span class="num">${i + 1}</span><h2 class="sec-title">${esc(s.name)}</h2>${st ? `<span class="pill s-${st}">${STATUS_TEXT[st]}</span>` : ''}
                    ${nMore ? `<button type="button" class="linkish" data-open-sec="${s.key}">open all ${nMore} details</button>` : ''}</div>
                ${renderLinks(s, 'builds_on')}
                ${renderBlocks(s.blocks, sctx)}
                ${renderLinks(s, 'leads_to')}
                ${renderSectionEnd(s)}
            </section>`;
        }).join('');

        page.innerHTML = `${head}
            ${renderReviewSummary()}
            ${renderMap(ctx)}
            <section class="sec" id="sec-intro" data-sec="intro" style="margin-top:34px">${note.intro_title ? `<div class="sec-head"><span class="num">◆</span><h2 class="sec-title">${inline(note.intro_title)}</h2></div>` : ''}${intro}</section>
            ${secs}
            <section class="sec recap" id="sec-recap" data-sec="recap">
                <div class="sec-head"><span class="num">★</span><h2 class="sec-title">30-second recap</h2></div>
                <div class="row"><div class="main"><div class="hook" style="max-width:none;transform:rotate(-.4deg)"><ol>${note.recap.map(r => `<li>${inline(r)}</li>`).join('')}</ol></div></div><div class="side"></div></div>
            </section>
            ${topicNav()}`;

        renderToc(sig);
        $('#nb-bar-heading').textContent = `${note.topic.number} ${note.topic.name} · ${note.chapter.name}`;
        postRender(page);
    }

    function renderToc(sig) {
        const note = state.note;
        const items = [
            `<a href="#sec-intro" data-toc="intro"><span class="dot"></span>Start here</a>`,
            ...note.subtopics.map((s, i) => `<a href="#sec-${s.key}" data-toc="${s.key}"><span class="dot ${sig ? 's-' + sig.subs[s.key].status : ''}"></span>${i + 1}. ${esc(s.name)}</a>`),
            `<a href="#sec-recap" data-toc="recap"><span class="dot"></span>30-second recap</a>`
        ].join('');
        $('#nb-toc').innerHTML = `<h3>${esc(note.topic.number)} ${esc(note.topic.name)}</h3>${items}
            ${sig ? `<div class="toc-legend"><div><span class="dot s-revise"></span>Revise carefully</div><div><span class="dot s-improving"></span>Getting better</div><div><span class="dot s-strong"></span>Strong</div></div>` : ''}`;
    }

    function renderMath(el) {
        if (typeof window.renderMathInElement !== 'function') return;
        window.renderMathInElement(el, {
            delimiters: [{ left: '$$', right: '$$', display: true }, { left: '$', right: '$', display: false }, { left: '\\(', right: '\\)', display: false }],
            throwOnError: false
        });
    }

    // worked examples that carry a built solution: the solution page's player, inline (after the page's own maths is
    // rendered, so the player's KaTeX is never typeset twice)
    async function mountSolutions(page) {
        const hosts = $$('.ex-sol-host', page);
        if (!hosts.length || !window.QXSolution) return;
        const byId = {};
        [...(state.note.intro || []), ...(state.note.subtopics || []).flatMap(s => s.blocks || [])].forEach(b => { byId[b.id] = b; });
        for (const host of hosts) {
            const b = byId[host.dataset.ex];
            if (!b || !b.solution) continue;
            try {
                await QXSolution.ready(b.solution, './');
                if (!host.isConnected) return;
                const inst = QXSolution.mount(host, b.solution, { inline: true });
                state.annotations.push({ remove: () => inst.destroy() });
            } catch (e) { console.error('worked example', b.id, e); }
        }
    }

    // chapter labs: window.QXLabs[name].mount(host, params) builds the lab inside its block
    function mountLabs(page) {
        $$('.lab-host', page).forEach(el => {
            const lab = window.QXLabs && window.QXLabs[el.dataset.lab];
            if (!lab) { el.innerHTML = `<p class="fig-missing">Lab "${esc(el.dataset.lab)}" isn't loaded.</p>`; return; }
            try { lab.mount(el, JSON.parse(el.dataset.params || '{}')); }
            catch (e) { el.innerHTML = '<p class="fig-missing">This lab could not start.</p>'; }
        });
    }

    function postRender(page) {
        renderMath(page);
        renderMath($('#nb-toc'));
        wireAreaFigure(page);
        if (QF.wireLive) QF.wireLive(page);
        mountSolutions(page);
        mountLabs(page);
        watchSections(page);
        initDock(page);
        const annotate = () => {
            if (!window.RoughNotation) return;
            document.body.classList.add('rn-on');
            const css = getComputedStyle(document.documentElement);
            const red = css.getPropertyValue('--red').trim(), ink = css.getPropertyValue('--ink').trim();
            const targets = [
                ...$$('.mk-ul', page).map(el => [el, { type: 'underline', color: red, strokeWidth: 1.7, padding: 2, multiline: true, animationDuration: 550 }]),
                ...$$('.sec-title', page).map(el => [el, { type: 'underline', color: ink, strokeWidth: 2.2, padding: 3, animationDuration: 650 }])
            ];
            const io = new IntersectionObserver(entries => entries.forEach(e => {
                if (!e.isIntersecting) return;
                io.unobserve(e.target);
                const a = window.RoughNotation.annotate(e.target, e.target._rn);
                state.annotations.push(a);
                a.show();
            }), { rootMargin: '0px 0px -12% 0px' });
            targets.forEach(([el, opt]) => { el._rn = opt; io.observe(el); });
            state.annotations.push({ remove: () => io.disconnect() });
        };
        layoutNotes();
        // Late KaTeX fonts, redrawn questions and the map shift the page. Re-place the margin
        // notes, and nudge Rough Notation (it only re-measures on a window resize).
        let t = 0;
        const ro = new ResizeObserver(() => {
            scheduleLayout();
            clearTimeout(t);
            t = setTimeout(() => window.dispatchEvent(new Event('resize')), 140);
        });
        ro.observe(page);
        state.annotations.push({ remove: () => ro.disconnect() });
        // Draw the hand underlines only once the page has stopped moving: after load (KaTeX
        // fonts arrive late), pending fonts, and ~360 ms with no change in page height.
        const loaded = document.readyState === 'complete' ? Promise.resolve() : new Promise(r => window.addEventListener('load', r, { once: true }));
        const settled = () => new Promise(res => {
            let last = page.scrollHeight, still = 0;
            const tick = () => {
                const h = page.scrollHeight;
                if (h === last) { if (++still >= 3) return res(); } else { still = 0; last = h; }
                setTimeout(tick, 120);
            };
            setTimeout(tick, 120);
        });
        loaded.then(() => (document.fonts && document.fonts.ready) || null).then(settled).then(annotate);
    }

    /* Margin notes on wide screens: place each beside its block, never overlapping the
       previous one. On narrow screens they stay inline under the block. */
    const WIDE = window.matchMedia('(min-width: 1081px)');
    function layoutNotes() {
        const page = $('#nb-page');
        if (!page) return;
        const wide = WIDE.matches && !page.classList.contains('no-side');
        page.classList.toggle('float-notes', wide);
        const sides = $$('.row > .side', page).filter(s => s.children.length);
        sides.forEach(s => { s.style.top = ''; });
        if (!wide) { page.style.paddingBottom = ''; return; }
        const pageTop = page.getBoundingClientRect().top;
        let floor = 0;
        sides.forEach(s => {
            const top = Math.max(s.parentElement.getBoundingClientRect().top - pageTop + 4, floor);
            s.style.top = `${Math.round(top)}px`;
            floor = top + s.offsetHeight + 16;
        });
        const overflow = floor - page.scrollHeight;
        page.style.paddingBottom = overflow > 0 ? `${56 + overflow}px` : '';
    }
    let layoutTimer = 0;
    const scheduleLayout = () => { clearTimeout(layoutTimer); layoutTimer = setTimeout(layoutNotes, 60); };

    function watchSections(page) {
        const links = $$('#nb-toc a[data-toc]');
        const io = new IntersectionObserver(entries => {
            entries.forEach(e => {
                if (!e.isIntersecting) return;
                links.forEach(l => l.classList.toggle('current', l.dataset.toc === e.target.dataset.sec));
            });
        }, { rootMargin: '-30% 0px -60% 0px' });
        $$('.sec', page).forEach(s => io.observe(s));
        state.annotations.push({ remove: () => io.disconnect() });
    }

    /* ---------- text ↔ diagram linking ---------- */
    // the figure side is QXFigures.setLit (shared with the figure bank and questions); the text links light here
    function light(fp, on) {
        $$(`.fig-link[data-figpart="${fp}"]`).forEach(el => el.classList.toggle('lit', on));
        const fig = fp.split(':')[0];
        $$(`svg[data-fig="${fig}"]`).forEach(s => window.QXFigures.setLit(s, on ? fp : null));
    }
    function clearLit() {
        $$('.fig-link.lit').forEach(el => el.classList.remove('lit'));
        $$('svg.has-lit').forEach(s => window.QXFigures.setLit(s, null));
    }
    function wireLinks() {
        const partOf = t => t && t.closest && t.closest('[data-figpart]');
        document.addEventListener('mouseover', e => { const p = partOf(e.target); if (p && !state.pinned) light(p.dataset.figpart, true); });
        document.addEventListener('mouseout', e => {
            const p = partOf(e.target);
            const intoPeek = e.relatedTarget && peek.el && peek.el.contains(e.relatedTarget);   // keep the part lit while moving into the preview
            if (p && !state.pinned && !intoPeek && !(e.relatedTarget && p.contains(e.relatedTarget))) light(p.dataset.figpart, false);
        });
        document.addEventListener('focusin', e => { const p = partOf(e.target); if (p && !state.pinned) light(p.dataset.figpart, true); });
        document.addEventListener('focusout', e => { const p = partOf(e.target); if (p && !state.pinned) light(p.dataset.figpart, false); });
        document.addEventListener('click', e => {
            const p = partOf(e.target);
            if (!p) { if (state.pinned) { state.pinned = null; clearLit(); } return; }
            const fp = p.dataset.figpart;
            clearLit();
            if (state.pinned === fp) { state.pinned = null; return; }
            state.pinned = fp;
            // a linked word never scrolls the reader away: if its figure is off screen, the figure dock brings it here
            if (p.classList.contains('fig-link')) {
                const fig = figureOf(fp.split(':')[0]);
                hidePeek(true);   // the click pins the figure beside the text (split view / sheet)
                if (fig && !partInView(fig, fp)) {
                    dock.anchor = p;  // the clicked word keeps its place on screen while the column narrows
                    dockShow(fig, { expand: true, user: true });
                }
                keepInView(p);
            }
            light(fp, true);
        });
        document.addEventListener('keydown', e => {
            const p = partOf(e.target);
            if (p && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); p.click(); }
        });
    }

    /* ---------- figure dock ----------
       A figure keeps its place in the notes. While the reader is on a block that links to a figure that is off screen,
       a copy of the figure appears in the dock: a panel at the bottom right on wide screens, a pill that opens a bottom
       sheet on phones. Words and parts light each other in both copies (the copy keeps the figure's part ids).
       Tapping a linked word opens the dock instead of scrolling the page away. */
    const dock = { el: null, fig: null, visible: new Set(), inBand: new Set(), closed: new Set(), user: false, observers: [] };
    const PHONE = window.matchMedia('(max-width: 720px)');

    function figureOf(figId) {
        const svg = $(`#nb-page svg[data-fig="${(window.CSS && CSS.escape) ? CSS.escape(figId) : figId}"]`);
        return svg ? svg.closest('figure.figure') : null;
    }
    // a figure's caption as one line of plain text: KaTeX keeps a hidden MathML copy with the LaTeX source,
    // so plain textContent would read "B\mathbf{B}B"
    function captionText(fig) {
        const cap = fig.querySelector('figcaption');
        if (!cap) return 'Figure';
        const c = cap.cloneNode(true);
        c.querySelectorAll('.katex-mathml, annotation').forEach(n => n.remove());
        return c.textContent.replace(/\s+/g, ' ').trim();
    }
    function figuresLinkedFrom(el) {
        const out = [];
        $$('.fig-link', el).forEach(l => {
            if (!l.getClientRects().length) return;   // inside a collapsed detail
            const f = figureOf(l.dataset.figpart.split(':')[0]);
            if (f && !out.includes(f) && !el.contains(f)) out.push(f);
        });
        return out;
    }
    function ensureDock() {
        if (dock.el) return dock.el;
        const el = document.createElement('aside');
        el.className = 'fig-dock';
        el.hidden = true;
        el.setAttribute('aria-label', 'Figure for the text you are reading');
        el.innerHTML = `<div class="fd-head">
                <button type="button" class="fd-toggle" aria-expanded="true"><i class="fa-solid fa-image" aria-hidden="true"></i><span class="fd-title"></span><i class="fa-solid fa-chevron-down fd-chev" aria-hidden="true"></i></button>
                <button type="button" class="fd-go" title="Go to the figure in the notes" aria-label="Go to the figure in the notes"><i class="fa-solid fa-arrow-up-right-from-square" aria-hidden="true"></i></button>
                <button type="button" class="fd-close" title="Hide" aria-label="Hide figure"><i class="fa-solid fa-xmark" aria-hidden="true"></i></button>
            </div><div class="fd-body"></div>`;
        el.querySelector('.fd-toggle').addEventListener('click', () => {
            const open = el.classList.contains('collapsed');
            if (open) dock.user = true;
            setDockOpen(open);
        });
        el.querySelector('.fd-close').addEventListener('click', () => { if (dock.fig) dock.closed.add(dock.fig); dockHide(); });
        el.querySelector('.fd-go').addEventListener('click', () => { if (dock.fig) { const f = dock.fig; dockHide(); f.scrollIntoView({ block: 'center', behavior: 'smooth' }); } });
        document.body.appendChild(el);
        dock.el = el;
        return el;
    }
    function setDockOpen(open) {
        dock.el.classList.toggle('collapsed', !open);
        dock.el.querySelector('.fd-toggle').setAttribute('aria-expanded', String(open));
        placeDock();
    }

    /* The dock never covers what is being read. It takes one of four placements:
         gutter  wide screen with free space beside the page: the panel sits in that space; nothing moves
         side    open, but no free space: the page column narrows to leave room for the panel (like a split view)
         tab     collapsed, no free space: a slim vertical tab on the right edge, outside the text
         sheet   phone: a pill or a bottom sheet; the page gets bottom padding of the same height, so text can always
                 scroll above it
       Whenever the layout changes, the line being read keeps its place on screen. */
    const DOCK_W = 400;
    function readingAnchor() {
        // a click anchors on the clicked word itself; otherwise on the first block in the reading zone
        if (dock.anchor && dock.anchor.isConnected) return { el: dock.anchor, top: dock.anchor.getBoundingClientRect().top };
        const rows = $$('#nb-page .row, #nb-page .sec-head');
        const top = Math.max(70, window.innerHeight * 0.22);
        const r = rows.find(el => el.getBoundingClientRect().bottom > top);
        return r ? { el: r, top: r.getBoundingClientRect().top } : null;
    }
    function placeDock() {
        const el = dock.el;
        if (!el) return;
        const shown = !el.hidden;
        const open = shown && !el.classList.contains('collapsed');
        const anchor = readingAnchor();
        const body = document.body;
        let mode = null;
        // phones and tablets: a side panel would squeeze the text too much, so the dock is a bottom sheet
        if (shown && window.innerWidth < 1000) mode = 'sheet';
        else if (shown) {
            // free space beside the page, measured without any space reserved for the dock
            const was = body.classList.contains('dock-side');
            body.classList.remove('dock-side');
            const page = $('#nb-page');
            const gutter = page ? window.innerWidth - page.getBoundingClientRect().right : 0;
            if (was) body.classList.add('dock-side');
            mode = gutter >= DOCK_W + 28 ? 'gutter' : open ? 'side' : 'tab';
        }
        ['gutter', 'side', 'tab', 'sheet'].forEach(m => el.classList.toggle(`at-${m}`, mode === m));
        body.classList.toggle('dock-side', mode === 'side');
        body.classList.toggle('dock-sheet', mode === 'sheet');
        document.documentElement.style.setProperty('--dock-w', `${DOCK_W}px`);
        if (mode === 'sheet') document.documentElement.style.setProperty('--dock-h', `${Math.ceil(el.getBoundingClientRect().height)}px`);
        // keep the reading line where it was (the column width or the bottom padding may just have changed)
        if (anchor && anchor.el.isConnected) {
            const moved = anchor.el.getBoundingClientRect().top - anchor.top;
            if (Math.abs(moved) > 1) window.scrollBy({ top: moved, behavior: 'instant' });
        }
        dock.anchor = null;
        scheduleLayout();
    }
    /* ---------- figure peek (hover) ----------
       Hovering (or keyboard-focusing) a linked word whose figure is off screen shows a floating preview. It is placed
       so that it never covers the word or the words after it: in the free space beside the text if there is any,
       otherwise above the line (over text already read), and below it only when there is no room above.
       It closes when the pointer leaves the word and the preview; "pin" opens the split view, "minimise" leaves the tab.
       A click on the word opens the split view directly (wireLinks). Touch screens have no hover: a tap opens the sheet. */
    const HOVER = window.matchMedia('(hover: hover) and (pointer: fine)');
    const peek = { el: null, fig: null, link: null, showT: 0, hideT: 0 };
    function ensurePeek() {
        if (peek.el) return peek.el;
        const el = document.createElement('div');
        el.className = 'fig-peek';
        el.hidden = true;
        el.setAttribute('role', 'dialog');
        el.setAttribute('aria-label', 'Figure preview');
        el.innerHTML = `<div class="fp-head"><i class="fa-solid fa-image" aria-hidden="true"></i><span class="fp-title"></span>
                <button type="button" class="fp-pin" title="Open beside the text" aria-label="Open the figure beside the text"><i class="fa-solid fa-table-columns" aria-hidden="true"></i></button>
                <button type="button" class="fp-min" title="Minimise" aria-label="Minimise the figure"><i class="fa-solid fa-minus" aria-hidden="true"></i></button>
            </div><div class="fp-body"></div>`;
        el.addEventListener('mouseenter', () => clearTimeout(peek.hideT));
        el.addEventListener('mouseleave', () => schedulePeekHide());
        el.querySelector('.fp-pin').addEventListener('click', e => {
            e.stopPropagation();
            const fig = peek.fig;
            hidePeek(true);
            if (fig) dockShow(fig, { expand: true, user: true });
        });
        el.querySelector('.fp-min').addEventListener('click', e => {
            e.stopPropagation();
            const fig = peek.fig;
            hidePeek(true);
            if (fig) dockShow(fig, { user: true });   // stays as the tab / pill
        });
        document.body.appendChild(el);
        peek.el = el;
        return el;
    }
    // is the part a word names actually readable on screen? (a figure only partly in view, with the part cut off,
    // still needs the preview). Falls back to the whole figure when the part is not found.
    function partInView(fig, fp) {
        const parts = [...fig.querySelectorAll(`[data-figpart="${CSS.escape(fp)}"]`)].filter(n => !n.closest('.fig-label'));
        if (!parts.length) return dock.visible.has(fig);
        const vh = window.innerHeight, sheet = document.body.classList.contains('dock-sheet') && dock.el && !dock.el.hidden ? dock.el.getBoundingClientRect().height : 0;
        const top = 56, bottom = vh - sheet - 8;
        return parts.some(n => { const r = n.getBoundingClientRect(); return r.height > 0 && r.top >= top && r.bottom <= bottom; });
    }
    function showPeek(link) {
        const fig = figureOf(link.dataset.figpart.split(':')[0]);
        // nothing to preview when the named part is on screen, or the figure is already open beside the text
        if (!fig || partInView(fig, link.dataset.figpart) || (dock.fig === fig && dock.el && !dock.el.hidden && !dock.el.classList.contains('collapsed'))) return;
        const el = ensurePeek();
        if (peek.fig !== fig) {
            const body = el.querySelector('.fp-body');
            body.innerHTML = '';
            body.appendChild(cloneFigure(fig, 'peek'));
            el.querySelector('.fp-title').textContent = captionText(fig);
            peek.fig = fig;
        }
        peek.link = link;
        el.hidden = false;
        placePeek(link);
        light(link.dataset.figpart, true);
        requestAnimationFrame(() => el.classList.add('on'));
    }
    function placePeek(link) {
        const el = peek.el, gap = 10, vw = window.innerWidth, vh = window.innerHeight;
        const w = Math.min(380, vw - 24);
        el.style.width = `${w}px`;
        const h = Math.min(el.getBoundingClientRect().height, vh - 24);
        const rects = Array.from(link.getClientRects());
        const word = rects[rects.length - 1] || link.getBoundingClientRect();
        const line = { top: Math.min(...rects.map(r => r.top)), bottom: Math.max(...rects.map(r => r.bottom)) };
        const block = link.closest('p, li, td, th, .def, .formula, .trap, .tipbox, .hook') || link.parentElement;
        const col = (link.closest('.main') || block).getBoundingClientRect();
        const clampY = y => Math.max(12, Math.min(y, vh - h - 12));
        const clampX = x => Math.max(12, Math.min(x, vw - w - 12));
        let left, top;
        if (vw - col.right >= w + 2 * gap) {               // 1. free space right of the text column
            left = col.right + gap; top = clampY(word.top + word.height / 2 - h / 2);
        } else if (col.left >= w + 2 * gap) {              // 2. free space left of it
            left = col.left - gap - w; top = clampY(word.top + word.height / 2 - h / 2);
        } else if (line.top - gap - h >= 12) {             // 3. above the line: covers only text already read
            left = clampX(word.left + word.width / 2 - w / 2); top = line.top - gap - h;
        } else {                                           // 4. below the line, the last resort
            left = clampX(word.left + word.width / 2 - w / 2); top = Math.min(line.bottom + gap, vh - h - 12);
        }
        el.style.left = `${Math.round(left)}px`;
        el.style.top = `${Math.round(top)}px`;
    }
    function schedulePeekHide() {
        clearTimeout(peek.hideT);
        peek.hideT = setTimeout(() => hidePeek(), 320);
    }
    function hidePeek(now) {
        clearTimeout(peek.showT);
        clearTimeout(peek.hideT);
        if (!peek.el || peek.el.hidden) return;
        if (peek.link && !state.pinned) light(peek.link.dataset.figpart, false);
        peek.el.classList.remove('on');
        peek.el.hidden = true;
        peek.link = null;
        if (now) peek.fig = null;
    }
    function wirePeek() {
        const linkOf = t => t && t.closest && t.closest('.fig-link');
        document.addEventListener('mouseover', e => {
            if (!HOVER.matches) return;
            const l = linkOf(e.target);
            if (!l) return;
            clearTimeout(peek.hideT);
            if (peek.link === l) return;
            clearTimeout(peek.showT);
            peek.showT = setTimeout(() => showPeek(l), peek.el && !peek.el.hidden ? 0 : 220);
        });
        document.addEventListener('mouseout', e => {
            const l = linkOf(e.target);
            if (!l || (e.relatedTarget && (l.contains(e.relatedTarget) || (peek.el && peek.el.contains(e.relatedTarget))))) return;
            clearTimeout(peek.showT);
            schedulePeekHide();
        });
        document.addEventListener('focusin', e => { const l = linkOf(e.target); if (l && e.target.matches(':focus-visible')) showPeek(l); });
        document.addEventListener('focusout', e => { if (linkOf(e.target)) schedulePeekHide(); });
        document.addEventListener('keydown', e => { if (e.key === 'Escape') hidePeek(true); });
        window.addEventListener('scroll', () => { if (peek.el && !peek.el.hidden) hidePeek(); }, { passive: true });
    }

    // after a tap: if the tapped word is now under the bottom sheet, scroll it just above
    function keepInView(target) {
        if (!dock.el || dock.el.hidden || !document.body.classList.contains('dock-sheet')) return;
        const limit = window.innerHeight - dock.el.getBoundingClientRect().height - 20;
        const r = target.getBoundingClientRect();
        if (r.bottom > limit) window.scrollBy({ top: r.bottom - limit + 8, behavior: 'smooth' });
    }
    // copy a figure for the dock or the peek: same part ids (so lighting works in all copies), unique SVG ids
    function cloneFigure(fig, suffix = 'dock') {
        const c = fig.cloneNode(true);
        c.querySelectorAll('.lit, .lit-path, .has-lit').forEach(n => n.classList.remove('lit', 'lit-path', 'has-lit'));
        c.querySelectorAll('.fig-area-ctl, .fig-controls').forEach(n => n.remove());
        // live figures: the hover peek shows the drawing only; the dock keeps the sliders (wired again after it is placed)
        c.querySelectorAll('.fig-live').forEach(n => { n.removeAttribute('data-wired'); if (suffix === 'peek') n.querySelector('.fl-panel')?.remove(); });
        const ids = {};
        c.querySelectorAll('[id]').forEach(n => { ids[n.id] = `${n.id}--${suffix}`; n.id = ids[n.id]; });
        c.querySelectorAll('*').forEach(n => Array.from(n.attributes).forEach(a => {
            if (a.value.includes('url(#')) a.value = a.value.replace(/url\(#([^)]+)\)/g, (m, id) => (ids[id] ? `url(#${ids[id]})` : m));
        }));
        c.removeAttribute('id');
        c.classList.add('fd-figure');
        return c;
    }
    function dockShow(fig, { expand = false, user = false } = {}) {
        const el = ensureDock();
        if (user) { dock.closed.delete(fig); dock.user = true; }
        if (dock.fig !== fig) {
            const body = el.querySelector('.fd-body');
            body.innerHTML = '';
            body.appendChild(cloneFigure(fig));
            if (QF.wireLive) QF.wireLive(body);
            el.querySelector('.fd-title').textContent = captionText(fig);
            dock.fig = fig;
        }
        // Shown while scrolling: only the small tab / pill, so the page never re-flows on its own. Once the reader has
        // opened it (a click on a word, the tab or the pin), it stays open and follows the reading to the next figure.
        const open = expand || (!el.hidden && !el.classList.contains('collapsed'));
        const wasHidden = el.hidden;
        el.hidden = false;
        setDockOpen(open);   // also places it
        if (wasHidden) requestAnimationFrame(() => el.classList.add('on'));
    }
    function dockHide() {
        if (!dock.el) return;
        dock.el.classList.remove('on');
        dock.el.hidden = true;
        dock.fig = null;
        dock.user = false;
        placeDock();   // give the page its full width / height back, keeping the reading line in place
    }
    // which figure belongs to what is being read: the first block in the reading band that links to a figure off screen
    function updateDock() {
        if (state.mode !== 'notes') return dockHide();
        const rows = [...dock.inBand].filter(r => r.isConnected && !r.hidden)
            .sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
        let want = null;
        for (const r of rows) {
            const figs = figuresLinkedFrom(r);
            if (figs.length) { want = figs[0]; break; }
        }
        if (dock.user && dock.fig && !dock.visible.has(dock.fig) && (!want || want === dock.fig)) return;   // opened by a tap: keep it
        if (!want || dock.visible.has(want) || dock.closed.has(want)) {
            if (!dock.user || (dock.fig && dock.visible.has(dock.fig))) dockHide();
            return;
        }
        if (want !== dock.fig) dock.user = false;
        dockShow(want);
    }
    function initDock(page) {
        hidePeek(true);
        dockHide();
        dock.visible.clear();
        dock.inBand.clear();
        dock.closed.clear();
        if (state.mode !== 'notes') return;
        const figs = $$('figure.figure', page);
        if (!figs.length) return;
        const figIo = new IntersectionObserver(entries => {
            // "seen" = most of it on screen (70% of the figure, or 80% of the window for a figure taller than that),
            // not a strip at the edge
            entries.forEach(e => {
                const seen = e.intersectionRect.height >= Math.min(e.boundingClientRect.height * 0.7, window.innerHeight * 0.8);
                if (seen) dock.visible.add(e.target); else dock.visible.delete(e.target);
            });
            updateDock();
        }, { threshold: [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1] });
        figs.forEach(f => figIo.observe(f));
        // the reading band: the upper-middle of the screen, where the eye is while reading (above a phone's bottom sheet)
        const bandIo = new IntersectionObserver(entries => {
            entries.forEach(e => { if (e.isIntersecting) dock.inBand.add(e.target); else dock.inBand.delete(e.target); });
            updateDock();
        }, { rootMargin: '-22% 0px -52% 0px' });
        $$('.row', page).forEach(r => { if ($('.fig-link', r)) bandIo.observe(r); });
        // the placement depends on the window: re-place on resize or rotation
        let t = 0;
        const onResize = () => { clearTimeout(t); t = setTimeout(placeDock, 120); };
        window.addEventListener('resize', onResize);
        PHONE.addEventListener('change', onResize);
        state.annotations.push({ remove: () => {
            figIo.disconnect(); bandIo.disconnect(); dockHide();
            window.removeEventListener('resize', onResize); PHONE.removeEventListener('change', onResize);
        } });
    }

    /* ---------- practice interactions (localStorage only) ---------- */
    function wirePractice() {
        const page = $('#nb-page');
        page.addEventListener('click', e => {
            const see = e.target.closest('[data-see]');
            if (see) return toggleSee(see);
            const chip = e.target.closest('[data-more]');
            if (chip) return setOpen([chip.dataset.more], !state.open.has(chip.dataset.more));
            const secBtn = e.target.closest('[data-open-sec]');
            if (secBtn) {
                const s = state.note.subtopics.find(x => x.key === secBtn.dataset.openSec);
                const ids = s.blocks.filter(b => b.level === 'more' || b.type === 'check').map(b => b.id);
                const allOpen = ids.every(id => state.open.has(id));
                setOpen(ids, !allOpen);
                secBtn.textContent = allOpen ? `open all ${ids.length} details` : 'close details';
                return;
            }
            const att = e.target.closest('[data-attempts]');
            if (att) return showAttempts(att.dataset.attempts);
            const go = e.target.closest('[data-goto]');
            if (go) return gotoBlock(go.dataset.goto);
            if (e.target.closest('[data-flash]')) return startFlashcards();
            const jump = e.target.closest('a[href^="#blk-"]');
            if (jump) { e.preventDefault(); return gotoBlock(jump.getAttribute('href').slice(5)); }
            const opt = e.target.closest('.opt');
            if (opt && !opt.disabled) {
                store.set(`check.${who()}.${opt.dataset.q}`, +opt.dataset.i);
                const it = state.items[opt.dataset.q];
                if (live() && it) submitAnswer(opt.dataset.q, { selected_index: +opt.dataset.i, answer_text: it.options[+opt.dataset.i] });
                return redrawQuestion(opt.dataset.q);
            }
            const retry = e.target.closest('[data-retry]');
            if (retry) { store.del(`check.${who()}.${retry.dataset.retry}`); return redrawQuestion(retry.dataset.retry); }
            const g = e.target.closest('[data-grade]');
            if (g) {
                const ta = $(`[data-draft="${g.dataset.grade}"]`);
                if (ta && ta.value.trim()) submitAnswer(g.dataset.grade, { answer_text: ta.value.trim() });
                else if (ta) ta.focus();
                return;
            }
            const ch = e.target.closest('[data-chat]');
            if (ch) return chat(ch.dataset.chat, null);
            const send = e.target.closest('[data-send]');
            if (send) {
                const ta = $(`[data-chatbox="${send.dataset.send}"]`);
                if (ta && ta.value.trim()) chat(send.dataset.send, ta.value.trim());
                return;
            }
            const mic = e.target.closest('[data-mic]');
            if (mic) return tellHost({ type: 'qx-notes:dictate', target: mic.dataset.mic, action: state.live.recording === mic.dataset.mic ? 'stop' : 'start' });
            const ans = e.target.closest('[data-show-ans]');
            if (ans) {
                const id = ans.dataset.showAns;
                store.set(`ansShown.${who()}.${id}`, true);
                const el = $(`#wq-${id}`);
                if (el) { el.outerHTML = renderWritten(state.written[id]); renderMath($(`#wq-${id}`)); }
                return;
            }
            const reveal = e.target.closest('[data-reveal]');
            if (reveal) { store.set(`explainShown.${who()}.${reveal.dataset.reveal}`, true); return redrawExplain(reveal.dataset.reveal); }
            const conf = e.target.closest('[data-conf]');
            if (conf) {
                const key = `conf.${who()}.${conf.dataset.conf}`;
                store.get(key, null) === conf.dataset.v ? store.del(key) : store.set(key, conf.dataset.v);
                const wrap = conf.parentElement;
                $$('[data-conf]', wrap).forEach(b => b.classList.toggle('on', store.get(key, null) === b.dataset.v));
                const map = $('#nb-map');
                if (map) { map.outerHTML = renderMap({ sig: computeSignals(state.note, student(), state.asOf) }); renderMath($('#nb-map')); }
            }
        });
        page.addEventListener('input', e => {
            const ta = e.target.closest('[data-draft]');
            if (ta) store.set(`explain.${who()}.${ta.dataset.draft}`, ta.value);
            const cb = e.target.closest('[data-chatbox]');
            if (cb) store.set(`chat.${who()}.${cb.dataset.chatbox}`, cb.value);
        });
        page.addEventListener('change', e => {
            const cb = e.target.closest('[data-tick]');
            if (!cb) return;
            const key = `ticks.${who()}.${cb.dataset.tick}`;
            const ticks = store.get(key, []);
            ticks[+cb.dataset.k] = cb.checked;
            store.set(key, ticks);
            const block = findBlock(cb.dataset.tick);
            const n = block.explain.key_points.filter((_, i) => ticks[i]).length;
            const score = $(`[data-score="${cb.dataset.tick}"]`);
            if (score) score.textContent = `${n} of ${block.explain.key_points.length} key points covered${n === block.explain.key_points.length ? '. Topper level!' : ''}`;
        });
    }
    function setOpen(ids, open) {
        ids.forEach(id => {
            open ? state.open.add(id) : state.open.delete(id);
            const body = document.getElementById(`blk-${id}`);
            if (body && body.classList.contains('more-body')) body.hidden = !open;
            const chip = $(`[data-more="${id}"]`);
            if (chip) { chip.classList.toggle('on', open); chip.setAttribute('aria-expanded', String(open)); }
        });
        scheduleLayout();
    }
    // open a block in the notes (switching from Quick revision if needed) and scroll to it
    function gotoBlock(id) {
        if (!id) return;
        if (state.mode !== 'notes') { setMode('notes'); }
        const el = document.getElementById(`blk-${id}`);
        if (!el) return;
        if (el.classList.contains('more-body')) setOpen([id], true);
        requestAnimationFrame(() => {
            el.scrollIntoView({ block: 'center', behavior: 'smooth' });
            el.classList.add('flash');
            setTimeout(() => el.classList.remove('flash'), 1600);
        });
    }
    function findBlock(id) {
        for (const b of state.note.intro || []) if (b.id === id) return b;
        for (const s of state.note.subtopics) for (const b of s.blocks) if (b.id === id) return b;
        return null;
    }
    function redrawQuestion(qid) {
        const el = $(`#cq-${qid}`);
        if (!el) return;
        el.outerHTML = renderQuestion(state.questions[qid]);
        renderMath($(`#cq-${qid}`));
    }
    function redrawExplain(blockId) {
        const el = $(`#ex-${blockId}`);
        if (!el) return;
        el.outerHTML = renderExplain(findBlock(blockId));
        renderMath($(`#ex-${blockId}`));
    }

    /* ---------- controls ---------- */
    function applyFont() {
        document.body.classList.toggle('font-clean', state.font === 'clean');
        $$('[data-font]').forEach(b => b.classList.toggle('on', b.dataset.font === state.font));
    }
    function initAsOf() {
        const input = $('#ctl-asof');
        const stu = student();
        const dates = stu ? [...stu.answers, ...(stu.theory || [])].map(a => a.d).sort() : [];
        input.disabled = !stu;
        input.min = dates[0] || '';
        input.max = TODAY;
        state.asOf = TODAY;
        input.value = TODAY;
    }
    function wireControls() {
        const sel = $('#ctl-student');
        sel.value = state.studentKey || '';
        sel.addEventListener('change', async () => {
            state.studentKey = sel.value || null;
            store.set('student', state.studentKey);
            await loadStudent(state.studentKey);
            initAsOf();
            render();
        });
        $('#ctl-asof').addEventListener('change', e => {
            const v = e.target.value;
            if (!v) return;
            state.asOf = v;
            render();
        });
        $$('[data-font]').forEach(b => b.addEventListener('click', () => {
            state.font = b.dataset.font;
            store.set('font', state.font);
            applyFont();
            render();
        }));
        $('#ctl-theme').addEventListener('click', () => {
            const cur = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
            document.documentElement.setAttribute('data-theme', cur);
            try { localStorage.setItem('qx_theme', cur); } catch (e) { /* ignore */ }
            render();
        });
        const ver = $('#ctl-version');
        ver.innerHTML = Object.entries(NOTE_VERSIONS).map(([k, v]) => `<option value="${k}">${esc(v.label)}</option>`).join('');
        ver.value = state.version;
        ver.addEventListener('change', async () => {
            if (await loadNote(ver.value)) { store.set('version', state.version); render(); }
        });
        $$('[data-mode]').forEach(b => {
            b.classList.toggle('on', b.dataset.mode === state.mode);
            b.addEventListener('click', () => setMode(b.dataset.mode));
        });
        $('#ctl-review').addEventListener('click', e => {
            state.review = !state.review;
            e.currentTarget.classList.toggle('on', state.review);
            render();
        });
        // topic buttons live in the topic bar (outside the page) and at the end of each topic
        document.addEventListener('click', e => {
            const t = e.target.closest('[data-topic]');
            if (t) switchTopic(t.dataset.topic);
            const x = e.target.closest('[data-xlink]');
            if (x) { const [topic, sub] = x.dataset.xlink.split('|'); followLink(topic, sub); }
        });
        const dlg = $('#nb-dialog');
        dlg.addEventListener('click', e => {
            if (e.target === dlg || e.target.closest('[data-close]')) return dlg.close();
            const fc = e.target.closest('[data-fc]');
            if (fc && state.deck) state.deck.act(fc.dataset.fc);
        });
        $('#ctl-reset').addEventListener('click', () => {
            if (!confirm('Clear your practice answers, drafts, ticks, "got it" marks and guided-solving progress for these notes? (Only in this browser.)')) return;
            store.clearWhere(k => /^(check|explain|explainShown|ticks|conf|fc|guided)\./.test(k));
            render();
        });
    }

    async function loadJSON(url) {
        const r = await fetch(url, { cache: 'no-store' });
        if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
        return r.json();
    }
    async function loadNote(version) {
        try {
            state.note = await loadJSON(NOTE_VERSIONS[version].url);
        } catch (e) {
            $('#nb-page').innerHTML = `<p class="nb-loading">Could not open the notes (${esc(NOTE_VERSIONS[version].label)}): ${esc(e.message)}</p>`;
            return false;
        }
        state.version = version;
        state.open = new Set();
        state.questions = {};
        const all = [...(state.note.intro || []), ...state.note.subtopics.flatMap(s => s.blocks || [])];
        all.forEach(b => (b.questions || []).forEach(q => { state.questions[q.id] = q; }));
        state.written = {};
        all.forEach(b => (b.written || []).forEach(w => { state.written[w.id] = w; }));
        buildItems();
        state.note.concepts = state.note.concepts || {};
        state.note.recap = state.note.recap || [];
        // Real answers only know their subtopic. Each subtopic is also an "idea" (sub:<id>) whose margin
        // notes sit on the subtopic's first core block, so live data lands in the right section.
        state.note.subtopics.forEach(sub => {
            if (!sub.id || state.note.concepts[`sub:${sub.id}`]) return;
            const first = (sub.blocks || []).find(b => b.level !== 'more' && b.type !== 'check') || (sub.blocks || [])[0];
            if (first) state.note.concepts[`sub:${sub.id}`] = { label: sub.name, block: first.id, auto: true,
                tip: 'Your recent answers in this part had slips. Read it once more, open the traps, then try Check yourself.' };
        });
        const vurl = NOTE_VERSIONS[version].verify || `data/verify/${version}.verify.json`;
        try { state.verify = await loadJSON(vurl); } catch (e) { state.verify = null; }
        const rv = $('#ctl-review');
        if (rv) { rv.disabled = !state.verify; rv.classList.toggle('on', state.review && !!state.verify); rv.title = state.verify ? 'Show Jev checks against the NCERT text' : 'No Jev check for this version yet'; }
        return true;
    }
    function setMode(mode) {
        state.mode = mode;
        store.set('mode', mode);
        $$('[data-mode]').forEach(b => b.classList.toggle('on', b.dataset.mode === mode));
        render();
        window.scrollTo(0, 0);
    }
    async function loadStudent(key) {
        if (!key || state.students[key]) return;
        try { state.students[key] = await loadJSON(STUDENT_URLS[key]); }
        catch (e) { console.warn('[notes] student data unavailable', e); state.studentKey = null; $('#ctl-student').value = ''; }
    }

    async function boot() {
        applyFont();
        // chemistry figures draw atoms from the element data
        if (window.QXFigures && QXFigures.chem && !QXFigures.chem.data()) {
            try { QXFigures.chem.setData(await (await fetch('data/elements.json', { cache: 'no-cache' })).json()); } catch (e) { /* chemistry figures show their own error */ }
        }
        // shareable links: ?version=muse&mode=revise&review=1
        const qp = new URLSearchParams(location.search);
        if (qp.get('version')) state.version = qp.get('version');
        if (qp.get('mode') === 'revise' || qp.get('mode') === 'notes') state.mode = qp.get('mode');
        if (qp.get('review') === '1') state.review = true;
        // chapter mode (the app / student site): ?chapter=<id>&topic=2.4[&student=<id>][&embed=1]
        state.chapterId = qp.get('chapter');
        state.embed = qp.get('embed') === '1' || !!state.chapterId;
        if (state.embed) document.body.classList.add('embed');
        if (state.chapterId) {
            if (!(await loadChapter(state.chapterId, qp.get('topic')))) return;
            const st = qp.get('student');
            state.studentKey = st && STUDENT_URLS[st] ? st : null;
        } else if (!NOTE_VERSIONS[state.version]) state.version = 'claude';
        if (!(await loadNote(state.version))) return;
        await loadStudent(state.studentKey);
        window.addEventListener('message', onHostMessage);
        if (qp.get('dev') === '1' && qp.get('student') && !STUDENT_URLS[qp.get('student')]) {
            // local preview of a real student: the Q-Extract backend hands out the public anon key on localhost only
            loadJSON(`/api/notes/dev-session?student=${encodeURIComponent(qp.get('student'))}`).then(onSession)
                .catch(e => console.warn('[notes] dev session', e));
        }
        wireControls();
        initAsOf();
        wireLinks();
        wirePeek();
        wirePractice();
        wireHostFullscreen();
        window.addEventListener('resize', scheduleLayout);
        renderTopicBar();
        render();
        // features: what this page can do for the host; an app only offers full screen when the page can lead back out
        tellHost({ type: 'qx-notes:ready', topic: state.chapterId ? state.version : null, features: ['exit-fullscreen'] });
    }

    /* ==========================================================================
       Chapter mode: one note per topic, listed in data/chapters/<id>/manifest.json
       ========================================================================== */
    async function loadChapter(chapterId, wantTopic) {
        // published notes come from the database (backend /api/notes); the JSON files are the fallback when the page
        // is hosted without the backend or the chapter is not in the database yet. ?src=files previews local drafts.
        const bases = [`/api/notes/chapters/${encodeURIComponent(chapterId)}/`, `data/chapters/${encodeURIComponent(chapterId)}/`]
            .slice(new URLSearchParams(location.search).get('src') === 'files' ? 1 : 0);
        let base = null;
        for (const b of bases) {
            try { state.manifest = await loadJSON(`${b}manifest.json`); base = b; break; } catch (e) { /* try the next source */ }
        }
        if (!base) {
            $('#nb-page').innerHTML = `<p class="nb-loading">Notes for this chapter aren't ready yet.</p>`;
            tellHost({ type: 'qx-notes:missing', chapter: chapterId });
            return false;
        }
        Object.keys(NOTE_VERSIONS).forEach(k => delete NOTE_VERSIONS[k]);
        state.manifest.topics.filter(t => t.status === 'ready').forEach(t => {
            NOTE_VERSIONS[t.number] = { label: `${t.number} ${t.name}`, url: base + t.file, verify: `${base}verify/${t.number}.verify.json` };
        });
        const keys = Object.keys(NOTE_VERSIONS);
        if (!keys.length) { $('#nb-page').innerHTML = `<p class="nb-loading">Notes for this chapter aren't ready yet.</p>`; return false; }
        const fromHash = (location.hash.match(/topic=([\d.]+)/) || [])[1];
        const want = [wantTopic, fromHash, store.get(`topic.${chapterId}`, null)].find(t => t && NOTE_VERSIONS[t]);
        state.version = want || keys[0];
        document.body.classList.add('chapter-mode');
        return true;
    }
    function renderTopicBar() {
        const bar = $('#nb-topics');
        if (!bar) return;
        if (!state.manifest) { bar.hidden = true; return; }
        bar.hidden = false;
        bar.innerHTML = `<span class="tb-ch">${esc(state.manifest.chapter.name)}</span>` + state.manifest.topics.map(t => t.status === 'ready'
            ? `<button type="button" class="tb-topic ${t.number === state.version ? 'on' : ''}" data-topic="${esc(t.number)}" title="${esc(t.name)}${t.unmapped ? ' (not linked to your practice questions yet)' : ''}"><b>${esc(t.number)}</b> <span>${esc(t.name)}</span></button>`
            : `<span class="tb-topic off" title="${esc(t.note || 'Not available yet')}"><b>${esc(t.number)}</b> <span>${esc(t.name)}</span></span>`).join('');
        const cur = $('.tb-topic.on', bar);
        if (cur) cur.scrollIntoView({ block: 'nearest', inline: 'center' });
    }
    function topicNav() {
        if (!state.manifest) return '';
        const ready = state.manifest.topics.filter(t => t.status === 'ready');
        const i = ready.findIndex(t => t.number === state.version);
        const prev = ready[i - 1], next = ready[i + 1];
        return `<nav class="topic-nav">${prev ? `<button type="button" class="btn ghost" data-topic="${esc(prev.number)}">← ${esc(prev.number)} ${esc(prev.name)}</button>` : '<span></span>'}
            ${next ? `<button type="button" class="btn" data-topic="${esc(next.number)}">${esc(next.number)} ${esc(next.name)} →</button>` : '<span class="rev-sub">End of the chapter. Try Quick revision!</span>'}</nav>`;
    }
    async function switchTopic(num) {
        if (!NOTE_VERSIONS[num] || num === state.version) return;
        if (!(await loadNote(num))) return;
        store.set(`topic.${state.chapterId}`, num);
        history.replaceState(null, '', `${location.pathname}${location.search}#topic=${num}`);
        renderTopicBar();
        render();
        window.scrollTo(0, 0);
        tellHost({ type: 'qx-notes:topic', topic: num });
    }
    // tell the host app (Flutter WebView channel "QXNotesHost", or the parent page of an iframe)
    function tellHost(msg) {
        try { if (window.parent && window.parent !== window) window.parent.postMessage(msg, '*'); } catch (e) { /* ignore */ }
        try { if (window.QXNotesHost && window.QXNotesHost.postMessage) window.QXNotesHost.postMessage(JSON.stringify(msg)); } catch (e) { /* ignore */ }
    }

    /* ==========================================================================
       Live student data. The host app (Flutter WebView / iframe) posts
         {type: 'qx-notes:session', supabaseUrl, anonKey, accessToken, studentId, studentName}
       and the page reads that student's answers with the student's own token (RLS-safe once RLS is on).
       Nothing is written anywhere; the token stays in memory.
       ========================================================================== */
    function onHostMessage(e) {
        let d = e.data;
        if (typeof d === 'string') { try { d = JSON.parse(d); } catch (err) { return; } }
        if (d && d.type === 'qx-notes:session') onSession(d);
        if (d && d.type === 'qx-notes:dictation') onDictation(d);
        if (d && d.type === 'qx-notes:fullscreen') setHostFullscreen(d.on === true);
    }
    /* ---------- the host app's full screen ----------
       The app hides its own bar and asks with {type: 'qx-notes:fullscreen', on}. Its own controls can't sit on top of
       the page (taps over an iframe land in the iframe), so the way back lives here: a floating button, and Escape,
       both answered with {type: 'qx-notes:exit-fullscreen'}. */
    function setHostFullscreen(on) {
        state.hostFullscreen = on;
        document.body.classList.toggle('host-fullscreen', on);
        const b = $('#ctl-exit-fs');
        if (b) b.hidden = !on;
    }
    function wireHostFullscreen() {
        const b = $('#ctl-exit-fs');
        if (b) b.addEventListener('click', () => tellHost({ type: 'qx-notes:exit-fullscreen' }));
        // capture phase: runs before the page's own Escape handlers, so an open peek or dialog closes first
        window.addEventListener('keydown', e => {
            if (e.key !== 'Escape' || !state.hostFullscreen || e.defaultPrevented) return;
            if ((peek.el && !peek.el.hidden) || document.querySelector('dialog[open]')) return;
            tellHost({ type: 'qx-notes:exit-fullscreen' });
        }, true);
    }
    async function onSession(sess) {
        if (!sess || !sess.supabaseUrl || !sess.anonKey || !sess.studentId) return;
        state.session = sess;
        loadRecords();
        try {
            state.students.live = await fetchLive(sess);
            state.studentKey = 'live';
            initAsOf();
            render();
            tellHost({ type: 'qx-notes:personal', answers: state.students.live.answers.length });
        } catch (e) {
            console.warn('[notes] could not load your answers', e);
        }
    }
    async function fetchLive(sess) {
        const base = sess.supabaseUrl.replace(/\/$/, '') + '/rest/v1/';
        const headers = { apikey: sess.anonKey, Authorization: `Bearer ${sess.accessToken || sess.anonKey}` };
        const get = async q => { const r = await fetch(base + q, { headers }); if (!r.ok) throw new Error(`${r.status} ${q.split('?')[0]}`); return r.json(); };
        const topics = state.manifest ? state.manifest.topics : [{ subtopics: state.note.subtopics }];
        // sections the database has no topic for yet carry "new:<num>:<key>" ids; only real subtopic ids can have answers
        const isUuid = id => /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(id || '');
        const subIds = [...new Set(topics.flatMap(t => (t.subtopics || []).map(s => s.id)).filter(isUuid))];
        const sid = encodeURIComponent(sess.studentId);
        const [qs, subs, me] = await Promise.all([
            subIds.length ? get(`questions?select=id,question_text,question_type,subtopic_id&subtopic_id=in.(${subIds.join(',')})`) : Promise.resolve([]),
            get(`submissions?select=id,submitted_at,answers,assignments(title)&student_id=eq.${sid}&order=submitted_at.asc`),
            sess.studentName ? Promise.resolve([{ name: sess.studentName }]) : get(`students?select=name&id=eq.${sid}`).catch(() => [])
        ]);
        const qById = Object.fromEntries(qs.map(q => [q.id, q]));
        const relevant = subs.filter(s => s.answers && Object.keys(s.answers).some(k => qById[k]));
        const correct = {};
        for (let i = 0; i < relevant.length; i += 40) {
            const ids = relevant.slice(i, i + 40).map(s => s.id).join(',');
            (await get(`submission_answers?select=submission_id,question_id,is_correct&submission_id=in.(${ids})`))
                .forEach(r => { correct[`${r.submission_id}:${r.question_id}`] = r.is_correct; });
        }
        const clip = (t, n) => { const s = String(t == null ? '' : t); return s.length > n ? s.slice(0, n - 1) + '…' : s; };
        const answers = [];
        relevant.forEach(s => Object.entries(s.answers).forEach(([qid, v]) => {
            const q = qById[qid];
            if (!q || !v || !v.value) return;
            const text = v.value.text != null ? v.value.text : JSON.stringify(v.value);
            if (text == null || text === '') return;                       // skipped question
            const fb = v.ai_feedback || '';
            let ok = correct[`${s.id}:${qid}`];
            if (ok == null) ok = (v.earned_xp || 0) > 0;
            const part = fb.match(/(\d+) of (\d+)/);
            const r = part && +part[1] < +part[2] ? 'partial' : ok ? 'correct' : 'wrong';
            const right = (fb.match(/(?:right|correct) answer (?:was|is):?\s*(.+)$/i) || [])[1];
            answers.push({ d: (s.submitted_at || '').slice(0, 10) || TODAY, a: s.assignments ? s.assignments.title : '', t: q.question_type,
                st: q.subtopic_id, c: [`sub:${q.subtopic_id}`], r, q: clip(q.question_text, 220), you: clip(text, 200),
                right: right ? clip(right, 160) : undefined });
        }));
        return { schema: 'qx-notes-student/live', student: { name: (me[0] && me[0].name) || 'You' }, answers, theory: [] };
    }

    // the diagram gallery (diagrams.html) reuses the figure renderers without booting the notes page
    window.QXNotes = { plotSpec, FIG, esc };
    if (document.getElementById('nb-page')) {
        document.readyState === 'loading' ? document.addEventListener('DOMContentLoaded', boot) : boot();
    }
})();
