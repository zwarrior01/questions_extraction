/* QXExplain learning tools for any subject (Claude, Oct 7 2026).

   faded         {title?, problem, steps: [{show, say, ask?: {prompt?, choices: [], answer: i, why?: []}}], result?}
                 a worked example whose later steps ask the student to choose the next move before it is shown
                 (worked example → completion problem); why[i] explains a wrong choice i
   spot_mistake  {title?, problem, lines: [], wrong: i, why, fix}   a full solution with one classic error: tap the wrong line

   Text fields take the notes' inline markup ($maths$, **bold**). Data rules are checked in notes_core.see_problems. */
(function () {
    'use strict';
    const X = window.QXExplain;
    if (!X) return;
    const esc = X.esc;

    /* ---------- faded worked example ---------- */
    function faded(d, inl) {
        const steps = d.steps || [];
        return `<div class="ex ex-faded" data-xl="faded" data-n="${steps.length}">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <p class="ex-problem">${inl(d.problem || '')}</p>
            <ol class="ex-step-list">${steps.map((s, i) => `<li class="ex-step" data-i="${i}" ${i ? 'hidden' : ''}>
                ${s.ask ? `<div class="ex-ask" data-ask><p class="ex-ask-q">${inl(s.ask.prompt || 'What is the next step?')}</p>
                    <div class="ex-choices">${(s.ask.choices || []).map((c, k) => `<button type="button" class="ex-choice" data-k="${k}" data-right="${k === s.ask.answer ? 1 : 0}" data-why="${esc((s.ask.why || [])[k] || '')}">${inl(c)}</button>`).join('')}</div>
                    <p class="ex-feedback" aria-live="polite"></p></div>` : ''}
                <div class="ex-step-body" ${s.ask ? 'hidden' : ''}><div class="ex-step-show">${inl(s.show)}</div><div class="ex-step-say">${inl(s.say)}</div></div></li>`).join('')}</ol>
            ${d.result ? `<div class="ex-step-result" hidden>${inl(d.result)}</div>` : ''}
            <div class="ex-step-bar"><span class="ex-step-count" aria-live="polite"></span><button type="button" class="ex-btn ex-btn-main" data-xl-next>Next step →</button></div></div>`;
    }
    function wireFaded(box) {
        const steps = [...box.querySelectorAll('.ex-step')], n = steps.length;
        const next = box.querySelector('[data-xl-next]'), count = box.querySelector('.ex-step-count'), res = box.querySelector('.ex-step-result');
        let i = 0;
        const open = s => !s.querySelector('[data-ask]') || s.classList.contains('solved');
        const show = () => {
            steps.forEach((s, k) => { s.hidden = k > i; s.classList.toggle('now', k === i); });
            const ready = open(steps[i]);
            next.disabled = !ready || i === n - 1;
            next.textContent = i === n - 1 ? 'Done' : 'Next step →';
            if (res) res.hidden = !(i === n - 1 && ready);
            count.textContent = ready ? `Step ${i + 1} of ${n}` : `Step ${i + 1} of ${n}: your turn`;
        };
        box.addEventListener('click', e => {
            const c = e.target.closest('.ex-choice');
            if (c) {
                const li = c.closest('.ex-step'), fb = li.querySelector('.ex-feedback');
                if (li.classList.contains('solved')) return;
                if (c.dataset.right === '1') {
                    c.classList.add('right'); li.classList.add('solved');
                    fb.className = 'ex-feedback ok'; fb.textContent = 'Right.';
                    li.querySelector('.ex-step-body').hidden = false;
                    show();
                } else {
                    c.classList.remove('wrong'); void c.offsetWidth; c.classList.add('wrong'); c.disabled = true;
                    fb.className = 'ex-feedback bad'; fb.textContent = c.dataset.why || 'Not this one. Try again.';
                }
                return;
            }
            if (e.target.closest('[data-xl-next]') && i < n - 1) { i++; show(); }
        });
        show();
    }

    /* ---------- spot the mistake ---------- */
    function spotMistake(d, inl) {
        const lines = d.lines || [];
        return `<div class="ex ex-spot" data-xl="spot" data-wrong="${+d.wrong}">${d.title ? `<h4 class="ex-title">${inl(d.title)}</h4>` : ''}
            <p class="ex-problem">${inl(d.problem || '')}</p>
            <p class="ex-ask-q">One line of this solution is wrong. Tap it.</p>
            <ol class="ex-spot-lines">${lines.map((l, i) => `<li><button type="button" class="ex-spot-line" data-i="${i}">${inl(l)}</button></li>`).join('')}</ol>
            <p class="ex-feedback" aria-live="polite"></p>
            <div class="ex-spot-why" hidden><p><b>Why it is wrong:</b> ${inl(d.why || '')}</p><p class="ex-spot-fix"><b>Correct:</b> ${inl(d.fix || '')}</p></div>
            <button type="button" class="ex-btn" data-xl-reveal>Show me</button></div>`;
    }
    function wireSpot(box) {
        const wrong = +box.dataset.wrong, fb = box.querySelector('.ex-feedback'), why = box.querySelector('.ex-spot-why');
        let tries = 0;
        const reveal = () => {
            box.querySelectorAll('.ex-spot-line').forEach(b => { b.disabled = true; });
            box.querySelector(`.ex-spot-line[data-i="${wrong}"]`).classList.add('wrong-line');
            why.hidden = false;
            box.querySelector('[data-xl-reveal]').hidden = true;
        };
        box.addEventListener('click', e => {
            const b = e.target.closest('.ex-spot-line');
            if (b && !b.disabled) {
                tries++;
                if (+b.dataset.i === wrong) { fb.className = 'ex-feedback ok'; fb.textContent = tries === 1 ? 'Found it first time.' : 'Found it.'; reveal(); }
                else { b.classList.add('fine'); b.disabled = true; fb.className = 'ex-feedback bad'; fb.textContent = 'That line is correct. Look again.'; }
            } else if (e.target.closest('[data-xl-reveal]')) { fb.textContent = ''; reveal(); }
        });
    }

    function wire(root) {
        root.querySelectorAll('[data-xl]').forEach(box => {
            if (box.dataset.xlWired) return;
            box.dataset.xlWired = '1';
            (box.dataset.xl === 'faded' ? wireFaded : wireSpot)(box);
        });
    }
    X.add('faded', { render: faded, wire, kind: { icon: 'fa-person-chalkboard', label: 'Try the next step' } });
    X.add('spot_mistake', { render: spotMistake, kind: { icon: 'fa-magnifying-glass', label: 'Spot the mistake' } });
})();
