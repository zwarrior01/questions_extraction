// Draw figures beside their book crops (and drive live ones) in headless Chromium, to check a tool against the book.
//   node experiments/notes_gen/fig_compare.js <spec.json> [outDir]
// spec: [{name, tool, params, book?: "path/to/crop.png", bookWidth?, width?, title?, frames?: [t, …],
//         live?: [{param, value} | {tap: "<data-act>"}, …]}]
//   frames  draws the figure at each Play time (animations)
//   live    renders the live figure (sliders, Play, taps), applies each step, and prints the readout
// Writes <outDir>/<name>.png (default ./fig_out). Book crops: download image_url from
// backend/data/textbook_figures/<chapter>.json first. Kalam / Google Fonts may be blocked in the sandbox (a fallback
// font is used; the site loads Kalam).
// Needs Playwright: `npm i -D playwright` (no browser download needed with QX_BROWSER=msedge on Windows).
const path = require('path'), fs = require('fs');
const REPO = path.join(__dirname, '..', '..');
const N = f => path.join(REPO, 'frontend', 'notes', f);
const F = require(N('figures.js'));
['figures-bio.js', 'figures-bio-diversity.js', 'figures-bio-physiology.js', 'figures-bio-art.js', 'figures-bio-cell.js', 'figures-phys.js', 'figures-phys-ext.js', 'figures-chem.js'].forEach(f => require(N(f)));
const { chromium } = require('playwright');
const css = () => fs.readFileSync(N('notes.css'), 'utf8') + fs.readFileSync(N('figures.css'), 'utf8');
const scripts = () => ['figures.js', 'figures-phys.js', 'figures-chem.js'].map(f => `<script>${fs.readFileSync(N(f), 'utf8')}</script>`).join('')
    + `<script>QXFigures.chem.setData(${fs.readFileSync(N('data/elements.json'), 'utf8')});</script>`;

(async () => {
    const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
    const out = process.argv[3] || 'fig_out';
    fs.mkdirSync(out, { recursive: true });
    // QX_BROWSER=msedge (or chrome) uses an installed browser instead of Playwright's own Chromium
    const browser = await chromium.launch(process.env.QX_BROWSER ? { channel: process.env.QX_BROWSER } : {});
    for (const f of spec) {
        const errs = F.validate(f.tool, f.params || {});
        if (errs.length) { console.log(f.name, 'INVALID', errs); continue; }
        const page = await browser.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 1.5 });
        const pageErrs = [];
        page.on('pageerror', e => pageErrs.push(e.message));
        const book = f.book ? `<div class="col"><h3>Book</h3><img src="data:image/png;base64,${fs.readFileSync(f.book).toString('base64')}" style="max-width:${f.bookWidth || 560}px"></div>` : '';
        let ours;
        if (f.live) ours = `<div class="col"><h3>${f.title || 'Live'}</h3><div id="live" style="width:${f.width || 560}px"></div></div>`;
        else ours = (f.frames || [null]).map(t => `<div class="col"><h3>${t == null ? (f.title || `Ours (${f.tool})`) : `t = ${t} s`}</h3><div style="width:${f.width || 520}px">${F.render(f.tool, t == null ? f.params : Object.assign({}, f.params, { at: t }), { id: `fig-${f.name}-${t}` })}</div></div>`).join('');
        // a page made with setContent may not read file:// pictures, so pictures the figures link (portraits) go in inline
        ours = ours.replace(/href="(data\/[^"]+\.(jpe?g|png|webp))"/g, (m, rel, ext) => { const fp = N(rel); return fs.existsSync(fp) ? `href="data:image/${ext === 'jpg' ? 'jpeg' : ext};base64,${fs.readFileSync(fp).toString('base64')}"` : m; });
        await page.setContent(`<!doctype html><html><head><meta charset="utf-8"><base href="${require('url').pathToFileURL(N('')).href.replace(/\/?$/, '/')}"><style>${css()}
            body{background:#fff;margin:0;padding:16px;font-family:sans-serif}.row{display:flex;gap:28px;align-items:flex-start}
            h3{font:600 14px sans-serif;color:#555;margin:0 0 8px}.col > div > svg{width:100%;height:auto;display:block}</style>
            ${f.live ? scripts() : ''}</head><body data-theme="light"><div class="row">${book}${ours}</div>
            ${f.live ? `<script>document.getElementById('live').innerHTML = QXFigures.renderLive(${JSON.stringify(f.tool)}, ${JSON.stringify(f.params || {})}, {id: 'live-fig'}); QXFigures.wireLive(document.body);</script>` : ''}</body></html>`, { waitUntil: 'load' });
        for (const step of f.live || []) {
            if (step.tap) await page.locator(`[data-act="${step.tap}"]`).first().click();
            else await page.locator(`input[data-param="${step.param}"]`).evaluate((el, v) => { el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); }, step.value);
            await page.waitForTimeout(120);
        }
        if (f.live) console.log(f.name, 'readout:', (await page.locator('.fl-out').innerText()).replace(/\n/g, ' | '));
        await page.locator('.row').screenshot({ path: path.join(out, `${f.name}.png`) });
        console.log(f.name, '→', path.join(out, `${f.name}.png`), pageErrs.length ? `PAGE ERRORS: ${pageErrs.join('; ')}` : '');
        await page.close();
    }
    await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
