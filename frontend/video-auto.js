/* Auto ingest from YouTube captions: multi-URL queue for the selected chapter (see backend/routers/video_auto.py). */
(function () {
    const API = (typeof API_BASE_URL !== 'undefined') ? API_BASE_URL : '';
    const $ = (id) => document.getElementById(id);
    const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
    let pollTimer = null;

    const STATUS = {
        queued: ['#94A3B8', 'Queued'], running: ['#6366F1', 'Running'], done: ['#10B981', 'Ready for review'],
        failed: ['#EF4444', 'Failed'], skipped: ['#F59E0B', 'Skipped'], interrupted: ['#F59E0B', 'Interrupted'],
    };
    const STAGE = { checking: 'Checking', fetched: 'Captions fetched', describe: 'Reading lecture', boundaries: 'Refining topic boundaries', staging: 'Staging', 'ready for review': 'Done' };

    function toast(msg, kind) {
        if (typeof showToast === 'function') showToast(msg, kind || 'info'); else alert(msg);
    }

    function chapterId() { return $('yt-chapter-sel')?.value || ''; }

    function jobHTML(j) {
        let [color, label] = STATUS[j.status] || ['#94A3B8', j.status];
        const rv = j.review;
        let reviewLine = '';
        if (j.status === 'done' && rv) {
            const accepted = (rv.approved || 0) + (rv.merged || 0);
            if (!rv.pending && accepted) [color, label] = ['#0EA5E9', 'Reviewed · saved'];
            else if (!rv.pending && rv.rejected) [color, label] = ['#94A3B8', 'Reviewed · all rejected'];
            reviewLine = `<div style="font-size:11px;margin-top:4px;">Review: <b>${rv.pending || 0}</b> pending · <b>${accepted}</b> approved · ${rv.rejected || 0} rejected · <b>${rv.segments || 0}</b> segment(s) saved to the database</div>`;
        }
        const pct = Math.round((j.progress || 0) * 100);
        const st = j.stats || {};
        const tokens = st.llm_tokens ? Object.values(st.llm_tokens).reduce((a, b) => a + b, 0) : 0;
        const rows = (j.rows || []).map(r => `<span class="pill" style="font-size:10px;">${esc(r.topic)}${r.new_topic ? ' · new' : ''}</span>`).join(' ');
        const props = (j.proposals || []).length ? `<div style="font-size:11px;color:var(--text-muted);margin-top:4px;">Proposed: ${(j.proposals || []).map(p => esc(p.parent_topic_id ? `${p.topic_name} › ${p.subtopic_name}` : `NEW TOPIC ${p.topic_name}`)).join('; ')}</div>` : '';
        const retry = ['failed', 'interrupted'].includes(j.status) ? `<button class="btn btn-outline btn-xs yva-retry" data-id="${esc(j.id)}">Retry</button>` : '';
        const bar = j.status === 'running' ? `<div style="height:4px;background:var(--bg-subtle);border-radius:2px;margin-top:6px;"><div style="height:4px;width:${pct}%;background:${color};border-radius:2px;"></div></div>` : '';
        return `<div style="border:1px solid var(--border-color);border-radius:8px;padding:10px 12px;">
            <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;">
                <span class="pill" style="font-size:10px;background:${color}22;color:${color};border:1px solid ${color}55;">${label}</span>
                <a href="https://youtu.be/${esc(j.video_id)}" target="_blank" rel="noopener" style="font-size:12px;font-family:var(--font-mono,monospace);">${esc(j.video_id || j.url)}</a>
                <span style="font-size:11px;color:var(--text-muted);">${esc(STAGE[j.stage] || j.stage || '')}${j.status === 'running' ? ` · ${pct}%` : ''}</span>
                <span style="flex:1;"></span>${retry}
            </div>${bar}
            ${j.error ? `<div style="font-size:11px;color:#EF4444;margin-top:4px;">${esc(j.error)}</div>` : ''}
            ${j.status === 'done' && (st.undescribed_minutes || 0) > 0 ? `<div style="font-size:11px;color:#F59E0B;margin-top:4px;">⚠ ${st.undescribed_minutes} min could not be read by the model and are missing from the result. Resolve this video's review items, then queue it again with “Reprocess” (finished parts are reused).</div>` : ''}
            ${j.status === 'done' ? `<div style="font-size:11px;color:var(--text-muted);margin-top:4px;">${j.staged_count || 0} item(s) staged · ${st.rows || 0} topic rows · ${st.pieces || 0} pieces · ${tokens.toLocaleString()} tokens · ${Math.round((st.seconds || 0) / 60)} min</div><div style="margin-top:4px;display:flex;gap:4px;flex-wrap:wrap;">${rows}</div>${props}${reviewLine}` : ''}
        </div>`;
    }

    async function refresh() {
        try {
            const res = await fetch(`${API}/api/video-auto/jobs` + (chapterId() ? `?chapter_id=${encodeURIComponent(chapterId())}` : ''));
            const data = await res.json();
            const jobs = data.jobs || [];
            $('yva-jobs-card').style.display = jobs.length ? 'block' : 'none';
            $('yva-jobs').innerHTML = jobs.map(jobHTML).join('');
            const active = jobs.some(j => ['queued', 'running'].includes(j.status));
            clearTimeout(pollTimer);
            if (active) pollTimer = setTimeout(refresh, 5000);
        } catch (e) {
            console.warn('[video-auto] refresh failed', e);
        }
    }

    async function start() {
        const cid = chapterId();
        const urls = ($('yva-urls').value || '').split(/[\s,]+/).map(s => s.trim()).filter(Boolean);
        if (!cid) return toast('Select the chapter first.', 'warning');
        if (!urls.length) return toast('Paste at least one YouTube link.', 'warning');
        const btn = $('yva-start-btn');
        btn.disabled = true;
        try {
            const res = await fetch(`${API}/api/video-auto/jobs`, {
                method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ chapter_id: cid, urls, reprocess: $('yva-reprocess').checked }),
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || `HTTP ${res.status}`);
            const queued = (data.jobs || []).filter(j => j.status === 'queued').length;
            toast(`${queued} video(s) queued` + (queued < urls.length ? `; ${urls.length - queued} skipped (see the list)` : ''), 'success');
            $('yva-urls').value = '';
            refresh();
        } catch (e) {
            toast('Could not queue: ' + e.message, 'danger');
        } finally {
            btn.disabled = false;
        }
    }

    function openReview() {
        const card = $('yt-review-queue-card');
        if (card) { card.style.display = 'block'; card.scrollIntoView({ behavior: 'smooth' }); }
        $('yt-review-queue-refresh-btn')?.click();
    }

    document.addEventListener('DOMContentLoaded', () => {
        if (!$('yva-start-btn')) return;
        $('yva-start-btn').addEventListener('click', start);
        $('yva-open-review-btn').addEventListener('click', openReview);
        $('yva-clear-btn').addEventListener('click', async () => { await fetch(`${API}/api/video-auto/jobs/clear`, { method: 'POST' }); refresh(); });
        $('yva-jobs').addEventListener('click', async (e) => {
            const b = e.target.closest('.yva-retry');
            if (!b) return;
            await fetch(`${API}/api/video-auto/jobs/${encodeURIComponent(b.dataset.id)}/retry`, { method: 'POST' });
            refresh();
        });
        $('yt-chapter-sel')?.addEventListener('change', refresh);
        refresh();
    });
})();
