"""Shared helpers for turning openly licensed vector art into figure art: headless browser runs, markup compaction,
id prefixing, colour maths, and writing entries into frontend/notes/figures-bio-art.js."""
import colorsys, html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ART_JS = ROOT / 'frontend' / 'notes' / 'figures-bio-art.js'
EDGE = os.getenv('EDGE') or next((p for p in [r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
                                               r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
                                               r'C:\Program Files\Google\Chrome\Application\chrome.exe'] if os.path.exists(p)),
                                              shutil.which('chromium') or shutil.which('google-chrome') or 'msedge')
PROFILE = Path(tempfile.gettempdir()) / 'qx-art-edge'

PLAYWRIGHT_RUNNER = r'''
const { chromium } = require('playwright');
const fs = require('fs'), { fileURLToPath } = require('url');
(async () => {
  const args = JSON.parse(process.argv[1]), url = process.argv[2];
  const value = name => { const a = args.find(x => x.startsWith(name + '=')); return a ? a.slice(name.length + 1) : null; };
  const wh = (value('--window-size') || '1400,1100').split(',').map(Number);
  const browser = await chromium.launch({headless: true, executablePath: process.env.QX_CHROMIUM || '/usr/bin/chromium',
    args: ['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu']});
  const page = await browser.newPage({viewport: {width: wh[0], height: wh[1]}, deviceScaleFactor: +(value('--force-device-scale-factor') || 1)});
  const html = url.startsWith('file:') ? fs.readFileSync(fileURLToPath(url), 'utf8') : null;
  if (html !== null) await page.setContent(html, {waitUntil: 'load'}); else await page.goto(url, {waitUntil: 'load'});
  if (args.includes('--dump-dom')) {
    await page.waitForFunction(() => {
      const out = document.querySelector('#out'), err = document.querySelector('#err');
      return (out && out.textContent.trim()) || (err && err.textContent.trim());
    }, null, {timeout: Math.max(1000, +(value('--virtual-time-budget') || 15000))}).catch(() => {});
    process.stdout.write(await page.content());
  }
  const shot = value('--screenshot');
  if (shot) {
    await page.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.complete ? Promise.resolve() : new Promise(r => { i.onload = i.onerror = r; }))); });
    await page.screenshot({path: shot});
  }
  await browser.close();
})().catch(e => { console.error(e.stack || e); process.exit(1); });
'''


def _py_playwright(args, url):
    """Same job as PLAYWRIGHT_RUNNER, with Python Playwright and its own Chromium (hosts without /usr/bin/chromium or node playwright)."""
    from playwright.sync_api import sync_playwright
    from urllib.parse import unquote, urlparse
    value = lambda n: next((a[len(n) + 1:] for a in args if a.startswith(n + '=')), None)
    w, h = (int(v) for v in (value('--window-size') or '1400,1100').split(','))
    out = b''
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=['--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu'])
        pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=float(value('--force-device-scale-factor') or 1))
        if url.startswith('file:'):
            pg.set_content(Path(unquote(urlparse(url).path)).read_text('utf-8'), wait_until='load')
        else:
            pg.goto(url, wait_until='load')
        if '--dump-dom' in args:
            try:
                pg.wait_for_function("() => { const o = document.querySelector('#out'), e = document.querySelector('#err');"
                                     " return (o && o.textContent.trim()) || (e && e.textContent.trim()); }",
                                     timeout=max(1000, int(value('--virtual-time-budget') or 15000)))
            except Exception:
                pass
            out = pg.content().encode('utf-8')
        shot = value('--screenshot')
        if shot:
            pg.evaluate("async () => { await document.fonts.ready; await Promise.all([...document.images].map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))); }")
            pg.screenshot(path=shot)
        b.close()
    return subprocess.CompletedProcess(args, 0, out, b'')


def _browser(args, url, timeout=180):
    if sys.platform != 'win32' and (os.getenv('QX_PY_PLAYWRIGHT') or (not shutil.which(EDGE) and not os.path.exists(EDGE))):
        return _py_playwright(args, url)
    if sys.platform != 'win32' and Path(EDGE).name in ('chromium', 'chromium-browser', 'google-chrome', 'google-chrome-stable'):
        return subprocess.run(['node', '-e', PLAYWRIGHT_RUNNER, json.dumps(args), url], capture_output=True, timeout=timeout)
    prof = Path(tempfile.mkdtemp(prefix='qx-edge-'))          # own profile per run, so runs can go in parallel
    cmd = [EDGE, '--headless=new', f'--user-data-dir={prof}', '--no-first-run', '--disable-gpu', '--hide-scrollbars',
           '--allow-file-access-from-files'] + args + [url]
    try:
        return subprocess.run(cmd, capture_output=True, timeout=timeout)
    finally:
        shutil.rmtree(prof, ignore_errors=True)


def run_page(html_text, w=1400, h=1100, budget=15000):
    """load a page headlessly; its script leaves a JSON result in <pre id="out">; returns the parsed result"""
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(html_text); p = Path(f.name)
    try:
        r = _browser([f'--window-size={w},{h}', f'--virtual-time-budget={budget}', '--dump-dom'], p.as_uri())
        dom = r.stdout.decode('utf-8', 'replace')
        m = re.search(r'<pre id="out">(.*?)</pre>', dom, re.S)
        if not m or not m.group(1).strip():
            raise RuntimeError('page produced no result: ' + (re.search(r'<pre id="err">(.*?)</pre>', dom, re.S) or [None, dom[-400:]])[1])
        return json.loads(html.unescape(m.group(1)))
    finally:
        p.unlink(missing_ok=True)


def screenshot(html_text, out, w, h, scale=1.0, budget=8000):
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(html_text); p = Path(f.name)
    try:
        _browser([f'--window-size={w},{h}', f'--force-device-scale-factor={scale}', f'--virtual-time-budget={budget}',
                  f'--screenshot={Path(out).resolve()}'], p.as_uri())
    finally:
        p.unlink(missing_ok=True)
    return out


def js_string(s):
    """a JSON string literal safe to put inside <script>"""
    return json.dumps(s).replace('</', '<\\/')


# ---- colour ------------------------------------------------------------------------------------------------------
def rgb(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def lab(h):
    def lin(c): return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb(h))
    x, y, z = (r * .4124 + g * .3576 + b * .1805) / .95047, r * .2126 + g * .7152 + b * .0722, (r * .0193 + g * .1192 + b * .9505) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def delta_e(a, b):
    return sum((p - q) ** 2 for p, q in zip(lab(a), lab(b))) ** 0.5


def lum(h):
    return colorsys.rgb_to_hls(*rgb(h))[1]


def colour_name(h):
    """a rough English name, for the LLM's table"""
    hh, l, s = colorsys.rgb_to_hls(*rgb(h))
    if l > 0.93: return 'white'
    if l < 0.12: return 'black'
    if s < 0.12: return 'grey' if 0.25 < l < 0.8 else ('dark grey' if l <= 0.25 else 'light grey')
    names = [(15, 'red'), (40, 'orange'), (65, 'yellow'), (160, 'green'), (195, 'teal'), (250, 'blue'), (290, 'purple'), (335, 'pink'), (360, 'red')]
    n = next(nm for deg, nm in names if hh * 360 <= deg)
    return ('light ' if l > 0.72 else 'dark ' if l < 0.3 else '') + n


# ---- markup ------------------------------------------------------------------------------------------------------
def compact(out):
    """smaller markup, same picture: identity transforms and default attributes out, hex colours, 1-decimal path
    numbers, and one <g data-figpart> per run of shapes of the same part instead of an attribute on each"""
    out = out.replace(' transform="matrix(1 0 0 1 0 0)"', '')
    out = re.sub(r' stroke-linejoin="miter"| stroke-linecap="butt"| stroke="none"(?= )', '', out)
    out = re.sub(r'rgb\((\d+), (\d+), (\d+)\)', lambda m: '#%02x%02x%02x' % tuple(int(v) for v in m.groups()), out)
    out = re.sub(r'stroke-width="([\d.]+)px"', r'stroke-width="\1"', out)
    out = re.sub(r' (d|points)="([^"]*)"', lambda m: f' {m.group(1)}="' + re.sub(r'(\d*\.\d)\d+', r'\1', m.group(2)) + '"', out)
    out = re.sub(r'matrix\(([^)]*)\)', lambda m: 'matrix(' + re.sub(r'(\d*\.\d{3})\d+', r'\1', m.group(1)) + ')', out)
    toks = re.findall(r'<(?:path|ellipse|circle|polygon|polyline|rect|line)\b[^>]*?(?:/>|>\s*</\w+>)', out, re.S)
    if ''.join(toks) != re.sub(r'>\s+<', '><', out).strip():
        return out
    res, cur, buf = '', None, ''
    for t in toks:
        m = re.search(r' data-figpart="([^"]+)"', t)
        p = m.group(1) if m else None
        if p: t = t.replace(m.group(0), '', 1)
        if p != cur:
            res += f'<g data-figpart="{cur}">{buf}</g>' if cur else buf
            buf, cur = '', p
        buf += t
    return res + (f'<g data-figpart="{cur}">{buf}</g>' if cur else buf)


def prefix_ids(defs, body):
    """'@@' before every id and reference (the figure's id prefix goes there at draw time); drop unused defs"""
    for gid in sorted(set(re.findall(r'id="([^"]+)"', defs)), key=len, reverse=True):
        rep = lambda s: (s.replace(f'id="{gid}"', f'id="@@{gid}"').replace(f'#{gid}"', f'#@@{gid}"').replace(f'#{gid})', f'#@@{gid})')
                         .replace(f'url("#{gid}")', f'url(#@@{gid})').replace(f'url(&quot;#{gid}&quot;)', f'url(#@@{gid})'))
        defs, body = rep(defs), rep(body)
    used = set(re.findall(r'#(@@[^)"\s]+)', body))
    for _ in range(4):
        used |= set(re.findall(r'href="#(@@[^"]+)"', defs))
        defs = re.sub(r'<(linearGradient|radialGradient|clipPath|pattern|filter|mask)\b[^>]*\bid="(@@[^"]+)"[^>]*?(?:/>|>.*?</\1>)',
                      lambda m: m.group(0) if m.group(2) in used else '', defs, flags=re.S)
    return defs, body


def embed(key, art, vb, anchors, credit):
    """write ART.<key> into figures-bio-art.js (replacing an earlier entry)"""
    js = ART_JS.read_text(encoding='utf-8')
    a = art.replace('\\', '\\\\').replace("'", "\\'")
    assert '`' not in a and '${' not in a
    entry = (f"    /*ART:{key}*/ART.{key} = {{ vb: {json.dumps(vb)}, credit: {json.dumps(credit)}, anchors: {json.dumps(anchors, separators=(',', ':'))},\n"
             f"        art: '{a}' }};/*END:{key}*/\n")
    pat = re.compile(r'    /\*ART:' + key + r'\*/.*?/\*END:' + key + r'\*/\n', re.S)
    js = pat.sub(lambda m: entry, js) if pat.search(js) else js.replace('/*ENTRIES*/', '/*ENTRIES*/\n' + entry.rstrip('\n'), 1)
    ART_JS.write_text(js, encoding='utf-8')
    return len(a)


def base_parts(base):
    """{part: [label, side]} and title of a base drawing, read from the figure scripts"""
    src = ("const p=require('path'),r=process.argv[1];const F=require(p.join(r,'frontend/notes/figures.js'));"
           "['figures-bio.js','figures-bio-diversity.js','figures-bio-physiology.js','figures-bio-art.js','figures-bio-cell.js']"
           ".forEach(f=>require(p.join(r,'frontend/notes',f)));const b=F.bio.bases[process.argv[2]];"
           "console.log(JSON.stringify(b?{title:b.title,parts:b.parts,labels:b.default_labels}:null));")
    r = subprocess.run(['node', '-e', src, str(ROOT), base], capture_output=True, text=True, encoding='utf-8')
    return json.loads(r.stdout or 'null')
