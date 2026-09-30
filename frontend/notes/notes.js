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
        questions: {}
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
        return `<div class="row" id="blk-${b.id}"><div class="main">${blockMain(b, ctx)}${reviewChip(b)}</div><div class="side">${ctx.sig ? sideNotes(b, ctx) : ''}</div></div>`;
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
        formula: ['fa-square-root-variable', b => b.name || 'Formula'],
        definition: ['fa-book', b => b.term || 'Definition'],
        figure: ['fa-chart-line', b => 'Figure: ' + plainStart(b.caption, 4)],
        para: ['fa-align-left', b => plainStart(b.text, 6)]
    };
    function plainStart(text, words) {
        const t = String(text || '').replace(/\{\{[\w-]+\.[\w-]+\|(.+?)\}\}/g, '$1').replace(/\$[^$]*\$/g, '…').replace(/[*=_]{2}/g, '').trim();
        const w = t.split(/\s+/);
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
                    <i class="fa-solid ${icon}" aria-hidden="true"></i><span>${esc(name(b))}</span>${slip ? '<span class="chip-flag">you slipped here</span>' : ''}</button>`;
            }).join('');
            const bodies = group.map(b => `<div class="more-body" id="blk-${b.id}" ${state.open.has(b.id) ? '' : 'hidden'}>${blockMain(b, ctx)}${reviewChip(b)}</div>`).join('');
            const side = ctx.sig ? group.map(b => sideNotes(b, ctx)).join('') : '';
            html += `<div class="row more-row"><div class="main"><div class="more-strip">${chips}</div>${bodies}</div><div class="side">${side}</div></div>`;
            group = [];
        };
        blocks.forEach(b => {
            if (b.level === 'more' || b.type === 'check') group.push(b);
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
                main = `<div class="def"><span class="box-label">Definition</span><span class="term">${esc(b.term)}</span>
                    <p>${inline(b.text)}</p>
                    ${b.latex ? `<div class="def-math">$$${esc(b.latex)}$$</div>` : ''}
                    ${b.own_words ? `<div class="own">${inline(b.own_words)}</div>` : ''}</div>`;
                break;
            case 'formula':
                main = `<div class="formula">${b.name ? `<span class="box-label fname">${esc(b.name)}</span>` : ''}<div class="fx">$$${esc(b.latex)}$$</div>
                    ${b.where ? `<ul>${b.where.map(([s, m]) => `<li><span class="sym">$${esc(s)}$</span> ${inline(m)}</li>`).join('')}</ul>` : ''}
                    ${b.note ? `<p class="fnote">${inline(b.note)}</p>` : ''}</div>`;
                break;
            case 'trap':
                main = `<div class="trap">${label('fa-triangle-exclamation', 'Trap')}<p>${inline(b.text)}</p></div>`; break;
            case 'hook':
                main = `<div class="hook"><span class="box-label">Memory hook</span>${inline(b.text)}</div>`; break;
            case 'example':
                main = `<div class="example">${label('fa-pen', 'Worked example')}
                    <p class="prob">${inline(b.problem)}</p>
                    <ol>${b.steps.map(s => `<li>${inline(s)}</li>`).join('')}</ol></div>`;
                break;
            case 'figure': {
                // v1.1: {tool, params, fig_id} from the figure library; older notes: template / spec
                const tpl = b.template || b.figure;
                const art = b.tool ? QF.renderSafe(b.tool, b.params || {}, { id: b.fig_id || `fig-${b.id}`, label: b.caption || '' })
                    : b.spec ? plotSpec(b.spec, b.caption || '') : FIG[tpl] ? FIG[tpl](b.caption || '')
                    : `<p class="fig-missing">Figure "${esc(tpl)}" isn't in the template library.</p>`;
                main = `<figure class="figure">${art}${b.caption ? `<figcaption>${inline(b.caption)}</figcaption>` : ''}</figure>`;
                break;
            }
            case 'tip':
                main = `<div class="tipbox">${label('fa-star', 'Exam tip')}<p>${inline(b.text)}</p></div>`; break;
            case 'topper':
                main = renderTopper(b, ctx); break;
            case 'check':
                main = renderCheck(b); break;
            default:
                main = `<p>${inline(b.text || '')}</p>`;
        }
        return main;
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
        return `<div class="cq" id="cq-${q.id}"><p class="qtext">${inline(q.q)}</p><div class="opts">${opts}</div>${fb}</div>`;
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
                ${shown ? '' : `<button type="button" class="btn" data-reveal="${b.id}">Compare with key points</button>`}
                <span>Saved in this browser only.</span>
            </div>
            ${shown ? `<ul class="kp">${ex.key_points.map((k, i) => `<li><input type="checkbox" id="kp-${b.id}-${i}" data-tick="${b.id}" data-k="${i}" ${ticks[i] ? 'checked' : ''}><label for="kp-${b.id}-${i}">${inline(k)}</label></li>`).join('')}</ul>
                <div class="score" data-score="${b.id}">${n} of ${ex.key_points.length} key points covered${n === ex.key_points.length ? '. Topper level!' : ''}</div>` : ''}
        </div>`;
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
                    const term = it.b.type === 'definition' ? `<b>${esc(it.b.term)}:</b> ` : it.b.type === 'formula' && it.b.name ? `<b>${esc(it.b.name)}:</b> ` : '';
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
            const front = it.b.type === 'definition' ? `Define: <b>${esc(it.b.term)}</b>`
                : it.b.type === 'formula' ? `Write the formula: <b>${esc(it.b.name || 'formula')}</b>`
                : `What's the trap here? <b>${esc(plainStart(it.b.text, 7))}</b>`;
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
        const level = note.reading_level === 'class10-75' ? 'Class 10 student scoring ~75% (baseline)' : 'simple language, average student';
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
                ${renderBlocks(s.blocks, sctx)}
                ${renderSectionEnd(s)}
            </section>`;
        }).join('');

        page.innerHTML = `${head}
            ${renderReviewSummary()}
            ${renderMap(ctx)}
            <section class="sec" id="sec-intro" data-sec="intro" style="margin-top:34px">${intro}</section>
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

    function postRender(page) {
        renderMath(page);
        renderMath($('#nb-toc'));
        wireAreaFigure(page);
        watchSections(page);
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
            if (p && !state.pinned && !(e.relatedTarget && p.contains(e.relatedTarget))) light(p.dataset.figpart, false);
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
            light(fp, true);
            if (p.classList.contains('fig-link')) {
                const svgEl = $(`svg[data-fig="${fp.split(':')[0]}"]`);
                if (svgEl) {
                    const r = svgEl.getBoundingClientRect();
                    if (r.top < 80 || r.bottom > window.innerHeight) svgEl.scrollIntoView({ block: 'center', behavior: 'smooth' });
                }
            }
        });
        document.addEventListener('keydown', e => {
            const p = partOf(e.target);
            if (p && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); p.click(); }
        });
    }

    /* ---------- practice interactions (localStorage only) ---------- */
    function wirePractice() {
        const page = $('#nb-page');
        page.addEventListener('click', e => {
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
                return redrawQuestion(opt.dataset.q);
            }
            const retry = e.target.closest('[data-retry]');
            if (retry) { store.del(`check.${who()}.${retry.dataset.retry}`); return redrawQuestion(retry.dataset.retry); }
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
        });
        const dlg = $('#nb-dialog');
        dlg.addEventListener('click', e => {
            if (e.target === dlg || e.target.closest('[data-close]')) return dlg.close();
            const fc = e.target.closest('[data-fc]');
            if (fc && state.deck) state.deck.act(fc.dataset.fc);
        });
        $('#ctl-reset').addEventListener('click', () => {
            if (!confirm('Clear your practice answers, drafts, ticks and "got it" marks for these notes? (Only in this browser.)')) return;
            store.clearWhere(k => /^(check|explain|explainShown|ticks|conf|fc)\./.test(k));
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
        wirePractice();
        window.addEventListener('resize', scheduleLayout);
        renderTopicBar();
        render();
        tellHost({ type: 'qx-notes:ready', topic: state.chapterId ? state.version : null });
    }

    /* ==========================================================================
       Chapter mode: one note per topic, listed in data/chapters/<id>/manifest.json
       ========================================================================== */
    async function loadChapter(chapterId, wantTopic) {
        // published notes come from the database (backend /api/notes); the JSON files are the fallback when the page
        // is hosted without the backend or the chapter is not in the database yet
        const bases = [`/api/notes/chapters/${encodeURIComponent(chapterId)}/`, `data/chapters/${encodeURIComponent(chapterId)}/`];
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
    }
    async function onSession(sess) {
        if (!sess || !sess.supabaseUrl || !sess.anonKey || !sess.studentId) return;
        state.session = sess;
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
