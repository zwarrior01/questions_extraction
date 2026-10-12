"""Make a textbook figure from openly licensed vector art, end to end.

    python experiments/notes_gen/art/make_figure.py <key> --base <base> --src <source> [options]

  <key>      the art's name (ART.<key> in frontend/notes/figures-bio-art.js; figs/<key>.json keeps its settings)
  --base     the anatomy base whose parts/labels the art must carry (its part list comes from the figure scripts)
  --src      commons:File:Name.svg  (downloaded, licence checked)  |  path/to/file.svg  |  path/to/deck.pptx --slide N
  --credit   credit line for CC BY art (filled in automatically for Commons files)
  --book     path to the book's figure (image), shown to the LLM and in the review
  --relabel  ask the LLM again even if figs/<key>.json already has a mapping
  --embed    write the art into figures-bio-art.js

Steps: flatten the source and measure every shape (headless Edge) -> drop its own text, label lines and background
-> group shapes by colour (near shades merged) and split a colour into clusters when its shapes are far apart ->
one LLM call (Muse, vision) names each group with a part of the base (or 'none'/'drop'), reading the source's own
labels in the picture -> tag, compact, crop -> place each label's anchor on visible pixels of its part -> review
sheet (every part lit on its own) in work/<key>/review.png. Decisions are saved in figs/<key>.json; edit it
('groups', 'shapes', 'recolour', 'anchors') and rerun to fix anything without another LLM call.
"""
import argparse, base64, io, json, re, sys, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import artlib as L  # noqa: E402

FIGS, WORK, SRC = HERE / 'figs', HERE / 'work', HERE / 'src'
NAMERS = {'muse': ('meta', 'muse-spark-1.3-contributor'), 'luna': ('openai', 'gpt-6-luna')}   # 'claude': name the groups in the session

# ---- 1. flatten and measure (in the browser: transforms, gradients and bounding boxes need a renderer) --------
MEASURE = r'''<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0"><div id="h"></div><pre id="out"></pre><pre id="err"></pre><script>
try {
const SRC = __SRC__;
const cv = document.createElement('canvas').getContext('2d');
const hex = c => { if (!c || c === 'none' || c.startsWith('url')) return null; cv.fillStyle = '#000'; cv.fillStyle = c; const v = cv.fillStyle;
  if (v.startsWith('#')) return v; const m = v.match(/[\d.]+/g); if (m && m.length > 3 && +m[3] === 0) return null; return m ? '#' + m.slice(0, 3).map(x => (+x | 0).toString(16).padStart(2, '0')).join('') : null; };
const h = document.getElementById('h'); h.innerHTML = SRC.replace(/<\?xml[^>]*\?>/g, '').replace(/<!DOCTYPE[^>]*>/ig, '');
const sv = h.querySelector('svg');
const V = sv.viewBox.baseVal;
let vb = V && V.width ? [V.x, V.y, V.width, V.height] : [0, 0, parseFloat(sv.getAttribute('width')) || 800, parseFloat(sv.getAttribute('height')) || 600];
sv.setAttribute('viewBox', vb.join(' ')); sv.setAttribute('width', 1200); sv.setAttribute('height', 1200 * vb[3] / vb[2]);
const root = sv.getScreenCTM().inverse();
const grad = id => { let g = sv.querySelector('#' + CSS.escape(id)), k = 0;
  while (g && !g.querySelector('stop') && k++ < 6) { const hr = g.getAttribute('href') || g.getAttribute('xlink:href'); g = hr ? sv.querySelector('#' + CSS.escape(hr.slice(1))) : null; }
  if (!g) return null; const cs = [...g.querySelectorAll('stop')].map(s => hex(getComputedStyle(s).stopColor)).filter(Boolean);
  if (!cs.length) return null; const avg = [0, 1, 2].map(j => Math.round(cs.reduce((a, c) => a + parseInt(c.slice(1 + 2 * j, 3 + 2 * j), 16), 0) / cs.length));
  return '#' + avg.map(v => v.toString(16).padStart(2, '0')).join(''); };
const paint = p => { if (!p || p === 'none') return [null, false]; const m = p.match(/url\("?#([^")]+)"?\)/); return m ? [grad(m[1]), true] : [hex(p), false]; };
const defs = [...sv.querySelectorAll('defs, linearGradient, radialGradient, pattern, clipPath, mask, filter, symbol, marker')]
  .filter(d => !d.parentElement.closest('defs, linearGradient, radialGradient, pattern, clipPath, mask, filter, symbol, marker'))
  .map(d => d.tagName === 'defs' ? d.innerHTML : d.outerHTML).join('');
const skip = e => e.closest('defs, clipPath, mask, pattern, marker, symbol, text, metadata, title');
let i = 0, flat = ''; const shapes = [];
sv.querySelectorAll('path, circle, ellipse, rect, polygon, polyline, line').forEach(e => {
  if (skip(e)) return; const st = getComputedStyle(e); if (st.display === 'none' || st.visibility === 'hidden') return;
  const m = root.multiply(e.getScreenCTM()); let op = 1; for (let a = e; a && a !== sv; a = a.parentElement) { const o = parseFloat(getComputedStyle(a).opacity); if (!isNaN(o)) op *= o; }
  if (op < 0.02) return;
  const [fill, fg] = paint(st.fill), [stroke, sg] = paint(st.stroke);
  if (!fill && !stroke) return;
  const P = (x, y) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f];
  let bb; try { bb = e.getBBox(); } catch (er) { return; }
  const cs = [P(bb.x, bb.y), P(bb.x + bb.width, bb.y), P(bb.x, bb.y + bb.height), P(bb.x + bb.width, bb.y + bb.height)];
  const box = [Math.min(...cs.map(c => c[0])), Math.min(...cs.map(c => c[1])), Math.max(...cs.map(c => c[0])), Math.max(...cs.map(c => c[1]))];
  const k = Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) || 1, sw = stroke ? parseFloat(st.strokeWidth) * k : 0;
  let ends = null, len = 0;
  if (!fill && e.getTotalLength) { try { len = e.getTotalLength(); const a = e.getPointAtLength(0), b = e.getPointAtLength(len); ends = [P(a.x, a.y), P(b.x, b.y)]; len *= k; } catch (er) {} }
  const segs = e.tagName === 'path' ? ((e.getAttribute('d') || '').match(/[MLHVCSQTAZmlhvcsqtaz]/g) || []).length : e.tagName === 'line' ? 1 : e.tagName.startsWith('poly') ? (e.getAttribute('points') || '').trim().split(/[\s,]+/).length / 2 : 8;
  const c = e.cloneNode(false); ['transform', 'style', 'class', 'id', 'opacity', 'clip-path', 'mask', 'filter'].forEach(a => c.removeAttribute(a));
  [...c.attributes].forEach(a => { if (/^(inkscape|sodipodi|ns\d+|data-)/.test(a.name)) c.removeAttribute(a.name); });
  c.setAttribute('fill', st.fill); c.setAttribute('stroke', st.stroke);
  if (st.stroke !== 'none') { c.setAttribute('stroke-width', st.strokeWidth); c.setAttribute('stroke-linejoin', st.strokeLinejoin); c.setAttribute('stroke-linecap', st.strokeLinecap); if (st.strokeDasharray !== 'none') c.setAttribute('stroke-dasharray', st.strokeDasharray); }
  if (st.fillRule === 'evenodd') c.setAttribute('fill-rule', 'evenodd');
  if (parseFloat(st.fillOpacity) < 1) c.setAttribute('fill-opacity', st.fillOpacity); if (parseFloat(st.strokeOpacity) < 1) c.setAttribute('stroke-opacity', st.strokeOpacity);
  if (op < 1) c.setAttribute('opacity', op.toFixed(3));
  c.setAttribute('transform', `matrix(${[m.a, m.b, m.c, m.d, m.e, m.f].map(v => +v.toFixed(4)).join(' ')})`);
  c.setAttribute('data-i', ++i);
  flat += c.outerHTML.replace(/ xmlns="[^"]*"/, '');
  shapes.push({ i, tag: e.tagName, fill, fg, stroke, sg, sw: +sw.toFixed(3), box: box.map(v => +v.toFixed(2)), ends: ends && ends.map(p => p.map(v => +v.toFixed(2))), len: +len.toFixed(2), segs,
    clipped: !!(e.closest('[clip-path]') && e.closest('[clip-path]') !== e) });
});
document.getElementById('out').textContent = JSON.stringify({ vb, defs: defs.replace(/\s(inkscape|sodipodi|ns\d+):[\w-]+="[^"]*"/g, ''), flat, shapes });
} catch (er) { document.getElementById('err').textContent = er.stack; }
</script></body></html>'''


def measure(svg_text):
    return L.run_page(MEASURE.replace('__SRC__', L.js_string(svg_text)))


# ---- 2. what to drop: the source's own text, its label lines and boxes, a page background ---------------------
def find_drops(M):
    W, H = M['vb'][2], M['vb'][3]
    S = {s['i']: s for s in M['shapes']}
    hh = lambda s: s['box'][3] - s['box'][1]
    ww = lambda s: s['box'][2] - s['box'][0]
    cy = lambda s: (s['box'][1] + s['box'][3]) / 2
    drop = {}
    # background: covers nearly everything, pale, painted first
    for s in M['shapes'][:3]:
        if s['fill'] and ww(s) * hh(s) > 0.85 * W * H and L.lum(s['fill']) > 0.9: drop[s['i']] = 'background'
    # text: glyph-sized solid shapes of one colour standing in rows
    cand = [s for s in M['shapes'] if s['fill'] and not s['fg'] and (not s['stroke'] or s['stroke'] == s['fill'])
            and 0.007 * H < hh(s) < 0.06 * H and ww(s) < 0.09 * W]
    by_fill = {}
    for s in cand: by_fill.setdefault(s['fill'], []).append(s)
    rows = []
    for f, ss in by_fill.items():
        ss = sorted(ss, key=lambda s: s['box'][0])
        used = set()
        for s in ss:
            if s['i'] in used: continue
            row, last = [s], s
            for t in ss:
                if t['i'] in used or t is s or t['box'][0] < last['box'][0]: continue
                h0 = max(hh(last), hh(t))
                if abs(cy(t) - cy(last)) < 0.45 * h0 and t['box'][0] - last['box'][2] < 1.3 * h0:
                    row.append(t); last = t
            if len(row) >= 3:
                for t in row: used.add(t['i']); drop[t['i']] = 'text'
                rows.append([min(t['box'][0] for t in row), min(t['box'][1] for t in row), max(t['box'][2] for t in row), max(t['box'][3] for t in row)])
    # whole-word outlines: one wide, short, many-segment solid shape
    for s in cand:
        if s['i'] not in drop and ww(s) > 2.5 * hh(s) and s['segs'] > 25 and hh(s) < 0.04 * H:
            drop[s['i']] = 'text'; rows.append(s['box'])
    # dots of i and j, punctuation: tiny same-colour shapes inside a text row's box
    for s in cand:
        if s['i'] in drop: continue
        for r in rows:
            g = 0.4 * (r[3] - r[1])
            if r[0] - g <= s['box'][0] and s['box'][2] <= r[2] + g and r[1] - g <= s['box'][1] and s['box'][3] <= r[3] + g:
                drop[s['i']] = 'text'; break
    # label lines and boxes: unfilled strokes with an end at a text row (or a box round one)
    near = lambda p, r, g: r[0] - g <= p[0] <= r[2] + g and r[1] - g <= p[1] <= r[3] + g
    g = 0.03 * (W * W + H * H) ** 0.5
    for s in M['shapes']:
        if s['i'] in drop or s['fill'] or not s['stroke']: continue
        if s['ends'] and s['segs'] <= 6 and any(near(p, r, g) for p in s['ends'] for r in rows):
            drop[s['i']] = 'label line'
        elif any(s['box'][0] <= r[0] and s['box'][1] <= r[1] and r[2] <= s['box'][2] and r[3] <= s['box'][3] for r in rows) and s['segs'] <= 8:
            drop[s['i']] = 'label box'
    # a second pass for forked leaders: strokes that end on a dropped label line
    lines = [S[i] for i, why in drop.items() if why == 'label line']
    for s in M['shapes']:
        if s['i'] in drop or s['fill'] or not s['stroke'] or not s['ends'] or s['segs'] > 6: continue
        if any(near(p, l['box'], 0.01 * W) for p in s['ends'] for l in lines if l['stroke'] == s['stroke']):
            drop[s['i']] = 'label line'
    return drop


# ---- 3. groups: colour (near shades merged), split into clusters when a colour's shapes are far apart -----------
def make_groups(M, drop, max_groups=56):
    W, H = M['vb'][2], M['vb'][3]
    kept = [s for s in M['shapes'] if s['i'] not in drop]
    key = lambda s: ('f', s['fill']) if s['fill'] else ('s', s['stroke'])
    shades = []                                   # [(kind, representative hex, [shapes])]
    for s in kept:
        k, c = key(s)
        for sh in shades:
            if sh[0] == k and L.delta_e(sh[1], c) < 7:
                sh[2].append(s); break
        else:
            shades.append((k, c, [s]))
    diag = (W * W + H * H) ** 0.5

    def clusters(ss):
        if len(ss) < 2: return [ss]
        areas = sorted((s['box'][2] - s['box'][0]) * (s['box'][3] - s['box'][1]) for s in ss)
        med = areas[len(areas) // 2]
        if med < 0.0004 * W * H: return [ss]          # scattered specks (ribosomes, granules): one group
        # a repeated motif: several small look-alikes of one colour (DNA rings, pores, granules) stay one group
        if len(ss) >= 3 and med < 0.006 * W * H and areas[-1] < 4 * med and areas[0] > med / 4: return [ss]
        par = list(range(len(ss)))
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        g = 0.012 * diag
        for a in range(len(ss)):
            for b in range(a + 1, len(ss)):
                A, B = ss[a]['box'], ss[b]['box']
                if A[0] - g <= B[2] and B[0] - g <= A[2] and A[1] - g <= B[3] and B[1] - g <= A[3]: par[find(a)] = find(b)
        out = {}
        for a, s in enumerate(ss): out.setdefault(find(a), []).append(s)
        return list(out.values())

    groups = [(k, c, cl) for k, c, ss in shades for cl in clusters(ss)]
    if len(groups) > max_groups:                  # too many: keep colours whole
        groups = [(k, c, ss) for k, c, ss in shades]
    groups.sort(key=lambda g: min(s['i'] for s in g[2]))
    return [{'g': f'G{n + 1}', 'kind': 'fill' if k == 'f' else 'outline', 'colour': c, 'name': L.colour_name(c), 'ids': [s['i'] for s in ss],
             'box': [round(min(s['box'][0] for s in ss), 1), round(min(s['box'][1] for s in ss), 1),
                     round(max(s['box'][2] for s in ss), 1), round(max(s['box'][3] for s in ss), 1)]}
            for n, (k, c, ss) in enumerate(groups)]


# ---- 4. pictures: the source as it is, and one tile per group ---------------------------------------------------
def svg_doc(M, body, vb=None, extra_style=''):
    vb = vb or M['vb']
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{" ".join(map(str, vb))}">'
            f'<style>{extra_style}</style><defs>{M["defs"]}</defs>{body}</svg>')


def tag_groups(M, groups):
    gid = {i: g['g'] for g in groups for i in g['ids']}
    return re.sub(r'data-i="(\d+)"', lambda m: f'data-i="{m.group(1)}"' + (f' data-g="{gid[int(m.group(1))]}"' if int(m.group(1)) in gid else ' data-g="X"'), M['flat'])


TILES = r'''<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:#fff;font:bold 15px sans-serif}
.t{display:inline-block;width:__TW__px;margin:2px;border:1px solid #bbb;vertical-align:top}.t b{display:block;padding:2px 4px;background:#eee}
.t img{width:__TW__px;height:__TH__px;object-fit:contain;display:block}</style></head><body><div id="g"></div><script>
const SVG = __SVG__, TILES = __TILES__;
const g = document.getElementById('g');
TILES.forEach(([title, css, box]) => { let s = SVG.replace('<style>', '<style>' + css);
  if (box) { const vb = SVG.match(/viewBox="([^"]+)"/)[1].split(/\s+/).map(Number), m = Math.max(vb[2], vb[3]) * 0.012, w = Math.max(vb[2], vb[3]) * 0.006;
    s = s.replace(/<\/svg>\s*$/, `<rect x="${box[0] - m}" y="${box[1] - m}" width="${box[2] - box[0] + 2 * m}" height="${box[3] - box[1] + 2 * m}" fill="none" stroke="#e00" stroke-width="${w}" stroke-dasharray="${3 * w} ${2 * w}"/></svg>`); } const u = URL.createObjectURL(new Blob([s], {type: 'image/svg+xml'}));
  const d = document.createElement('div'); d.className = 't'; d.innerHTML = '<b></b><img>'; d.querySelector('b').textContent = title; d.querySelector('img').src = u; g.appendChild(d); });
</script></body></html>'''


def tiles_png(svg, tiles, out, cols=6, tw=250):
    vbw, vbh = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()[2:4]]
    th = int(tw * min(1.0, vbh / vbw)) + 10
    rows = (len(tiles) + cols - 1) // cols
    html = (TILES.replace('__TW__', str(tw)).replace('__TH__', str(th))
            .replace('__TILES__', json.dumps(tiles).replace('</', '<\\/')).replace('__SVG__', L.js_string(svg)))
    return L.screenshot(html, out, cols * (tw + 6) + 4, rows * (th + 30) + 4)


def full_png(svg, out, w=1100):
    vbw, vbh = [float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split()[2:4]]
    h = int(w * vbh / vbw)
    html = f'<!doctype html><html><body style="margin:0;background:#fff">{svg.replace("<svg ", f"<svg width=\"{w}\" height=\"{h}\" ", 1)}</body></html>'
    return L.screenshot(html, out, w, h)


# ---- 5. the LLM names the groups --------------------------------------------------------------------------------
def ask_llm(parts, groups, src_png, sheets, book_png=None, note='', namer='muse', prompt_only=False):
    sys.path.insert(0, str(L.ROOT))
    from dotenv import load_dotenv
    load_dotenv(L.ROOT / 'backend' / '.env')
    from backend.services.llm_providers import get_chat_client
    img = lambda p: {'type': 'image_url', 'image_url': {'url': 'data:image/png;base64,' + base64.b64encode(Path(p).read_bytes()).decode()}}
    plist = '\n'.join(f'- {k}: {v[0].replace(chr(10), " ").strip("*")}' for k, v in parts.items())
    gtab = '\n'.join(f"{g['g']}: {g['name']} {g['kind']} ({g['colour']}), {len(g['ids'])} shape(s), box {g['box']}" for g in groups)
    prompt = f"""You label a scientific illustration for a textbook figure.

Image 1 is the source illustration as published (its own labels are visible and name its parts; use them).
Images {'2' if not book_png else '3'} onwards are sheets of numbered tiles: each tile shows the illustration with ONE group of shapes in full
colour and everything else faded. Groups were made by colour (near shades merged) and position.{' Image 2 is the textbook figure we must match.' if book_png else ''}

In image 1 each of the source's labels has a line ending ON the shape it names: follow those lines. Tiles have a dashed
red box round the group, so small groups are easy to find. Assign every group to exactly one of these parts (use the id), or:
- "none" if it is part of the drawing but none of the parts (background tissue, neighbouring cells, decoration),
- "drop" if it must not appear (leftover label text or lines, legend, insets, or structures absent from the textbook figure).
Parts:
{plist}

Groups:
{gtab}
{note}
Some parts are not a colour of their own but an area of a larger shape (a crista is a fold of the inner membrane, a
septum is part of a wall): list those under "regions" with the group that contains them and a polygon round the area
in the illustration's coordinates (groups' boxes use them).
Answer JSON only: {{"groups": {{"G1": "<part id|none|drop>", ...}}, "regions": {{"<part id>": {{"group": "G5", "poly": [[x, y], ...]}}}},
"missing": [part ids no group or region shows], "doubtful": [group ids you are unsure of]}}"""
    if prompt_only: return prompt
    content = [{'type': 'text', 'text': prompt}, img(src_png)] + ([img(book_png)] if book_png else []) + [img(p) for p in sheets]
    provider, model = NAMERS[namer]
    kw = {'reasoning_effort': 'low'} if namer == 'muse' else {}
    r = get_chat_client(provider).chat.completions.create(model=model, messages=[{'role': 'user', 'content': content}],
                                                          response_format={'type': 'json_object'}, **kw)
    txt = r.choices[0].message.content
    print('LLM usage:', r.usage.prompt_tokens, 'in,', r.usage.completion_tokens, 'out')
    return json.loads(re.search(r'\{.*\}', txt, re.S).group(0))


# ---- 6. anchors on visible pixels of each part ------------------------------------------------------------------
ANCHOR = r'''<!doctype html><html><body style="margin:0"><div id="h"></div><pre id="out"></pre><pre id="err"></pre><script>
try {
const h = document.getElementById('h'); h.innerHTML = __SVG__; const sv = h.querySelector('svg'); sv.setAttribute('width', 1000);
const vb = sv.viewBox.baseVal; sv.setAttribute('height', 1000 * vb.height / vb.width);
const SIDES = __SIDES__, inv = sv.getScreenCTM().inverse(), R = sv.getBoundingClientRect(), hits = {};
for (let y = R.top + 1; y < R.bottom; y += 3) for (let x = R.left + 1; x < R.right; x += 3) {
  const e = document.elementFromPoint(x, y), g = e && e.closest('[data-figpart]'); if (!g) continue; (hits[g.getAttribute('data-figpart')] = hits[g.getAttribute('data-figpart')] || []).push([x, y]); }
const res = {};
for (const [k, pts] of Object.entries(hits)) {
  const set = new Set(pts.map(p => p.join(','))), score = ([x, y]) => { let n = 0; for (let dx = -6; dx <= 6; dx += 3) for (let dy = -6; dy <= 6; dy += 3) if (set.has((x + dx) + ',' + (y + dy))) n++; return n; };
  const inner = pts.filter(p => score(p) >= 22), P = inner.length ? inner : pts, side = SIDES[k] || 'right';
  const v = ([x, y]) => side === 'left' ? -x : side === 'right' ? x : side === 'top' ? -y : y;
  const best = P.reduce((a, b) => v(b) > v(a) ? b : a), p = sv.createSVGPoint(); p.x = best[0]; p.y = best[1]; const q = p.matrixTransform(inv);
  res[k] = [[+q.x.toFixed(1), +q.y.toFixed(1)]];
}
document.getElementById('out').textContent = JSON.stringify(res);
} catch (er) { document.getElementById('err').textContent = er.stack; }
</script></body></html>'''


# ---- source --------------------------------------------------------------------------------------------------
def fetch_commons(title, allow_sa=False):
    api = 'https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(
        {'action': 'query', 'titles': title, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata', 'format': 'json'})
    ua = {'User-Agent': 'qx-figures/1.0 (educational notes)'}
    page = next(iter(json.load(urllib.request.urlopen(urllib.request.Request(api, headers=ua), timeout=60))['query']['pages'].values()))
    ii = page['imageinfo'][0]; md = ii.get('extmetadata', {})
    v = lambda k: re.sub(r'<[^>]+>', '', (md.get(k) or {}).get('value', '')).strip()
    lic, artist = v('LicenseShortName'), re.sub(r'\s+', ' ', v('Artist'))[:80]
    if re.search(r'\b(NC|ND)\b', lic) or ('SA' in lic and not allow_sa):
        raise SystemExit(f'{title}: licence "{lic}" is not usable (share-alike needs --allow-sa)')
    name = re.sub(r'[^\w.-]+', '_', title.split(':', 1)[1])
    path = SRC / name
    if not path.exists():
        path.write_bytes(urllib.request.urlopen(urllib.request.Request(ii['url'], headers=ua), timeout=120).read())
    free = re.search(r'public domain|cc0', lic, re.I)
    return path, {'title': title, 'url': ii['descriptionurl'] if 'descriptionurl' in ii else ii['url'], 'licence': lic, 'artist': artist,
                  'credit': '' if free else f'Adapted from {artist}, Wikimedia Commons, {lic}'}


def load_source(src, slide=None):
    if src.startswith('commons:'):
        p, meta = fetch_commons(src[len('commons:'):])
        return p.read_text(encoding='utf-8'), meta
    p = Path(src)
    if p.suffix.lower() == '.pptx':
        import pptx2svg
        return pptx2svg.slide_svg(str(p), int(slide)), {'file': str(p), 'slide': slide}
    return p.read_text(encoding='utf-8'), {'file': str(p)}


# ---- main ------------------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('key'); ap.add_argument('--base', required=True); ap.add_argument('--src'); ap.add_argument('--slide')
    ap.add_argument('--credit'); ap.add_argument('--book'); ap.add_argument('--note', default='')
    ap.add_argument('--namer', default='claude', choices=['claude', 'muse', 'luna']); ap.add_argument('--relabel', action='store_true'); ap.add_argument('--embed', action='store_true')
    a = ap.parse_args()
    FIGS.mkdir(exist_ok=True); W = WORK / a.key; W.mkdir(parents=True, exist_ok=True)
    cfg_path = FIGS / f'{a.key}.json'
    cfg = json.loads(cfg_path.read_text(encoding='utf-8')) if cfg_path.exists() else {}
    src = a.src or cfg.get('src'); slide = a.slide or cfg.get('slide')
    if not src: raise SystemExit('--src needed the first time')
    base = L.base_parts(a.base)
    if not base: raise SystemExit(f'no base "{a.base}" in the figure scripts')
    parts = base['parts']

    import time; T0 = time.time(); tick = lambda what: print(f'  [{time.time() - T0:5.0f}s] {what}')
    svg, meta = load_source(src, slide)
    M = measure(svg)
    print(f"source: {len(M['shapes'])} shapes; clipped (clip lost in flattening): {sum(s['clipped'] for s in M['shapes'])}")
    tick('measured'); drop = find_drops(M)
    groups = make_groups(M, drop)
    print(f'dropped {len(drop)} (' + ', '.join(f'{w}: {sum(1 for v in drop.values() if v == w)}' for w in sorted(set(drop.values()))) + f'); {len(groups)} groups')

    full = svg_doc(M, M['flat'])
    full_png(full, W / 'source.png')
    tagged = svg_doc(M, tag_groups(M, groups))
    fade = '[data-i]{opacity:.1}[data-g="X"]{opacity:0}'
    sheets = []
    for n in range(0, len(groups), 24):
        chunk = groups[n:n + 24]
        tiles = [[g['g'], fade + f'[data-g="{g["g"]}"]{{opacity:1}}', g['box']] for g in chunk]
        sheets.append(tiles_png(tagged, tiles, W / f'groups{n // 24 + 1}.png'))
    if drop:
        tiles_png(svg_doc(M, re.sub(r'data-i="(\d+)"', lambda m: f'data-i="{m.group(1)}"' + (' data-g="D"' if int(m.group(1)) in drop else ''), M['flat'])),
                  [['dropped (red)', '[data-i]{opacity:.15}[data-g="D"]{opacity:1;fill:#e00;stroke:#e00}']], W / 'dropped.png', cols=1, tw=700)

    tick('pictures'); # mapping: saved, or from the LLM
    if cfg.get('groups') and not a.relabel and cfg.get('group_count') == len(groups):
        mapping = cfg['groups']; print('using the saved mapping')
    elif a.namer == 'claude':
        # named in the session: the prompt and pictures are written out; the answer goes into figs/<key>.json "groups"
        (W / 'to_name.txt').write_text(ask_llm(parts, groups, W / 'source.png', sheets, a.book, a.note, prompt_only=True), encoding='utf-8')
        cfg.update({'src': src, 'slide': slide, 'base': a.base, 'source': meta, 'group_count': len(groups), 'groups': {},
                    'groups_info': [{k: g[k] for k in ('g', 'name', 'colour', 'kind', 'box')} | {'n': len(g['ids'])} for g in groups]})
        cfg_path.write_text(json.dumps(cfg, indent=1), encoding='utf-8')
        print('to name:', W / 'to_name.txt', '| pictures:', W / 'source.png', *sheets); return
    else:
        ans = ask_llm(parts, groups, W / 'source.png', sheets, a.book, a.note, a.namer)
        cfg['namer'] = a.namer
        mapping = ans.get('groups', {})
        cfg['missing'], cfg['doubtful'] = ans.get('missing', []), ans.get('doubtful', [])
        if ans.get('regions') and not cfg.get('regions'): cfg['regions'] = ans['regions']
    part_of = {}
    for g in groups:
        p = mapping.get(g['g'], 'none')
        for i in g['ids']: part_of[i] = p
    for i, p in (cfg.get('shapes') or {}).items(): part_of[int(i)] = p          # hand fixes, shape by shape
    keep = [s for s in M['shapes'] if s['i'] not in drop and part_of.get(s['i']) != 'drop']

    # art: tagged shapes, recoloured, cropped, compacted, ids prefixed
    body = ''
    for m in re.finditer(r'<(\w+)\b[^>]*?data-i="(\d+)"[^>]*?(?:/>|>\s*</\1>)', M['flat']):
        i = int(m.group(2))
        if i in drop or part_of.get(i) == 'drop': continue
        p = part_of.get(i)
        body += m.group(0).replace(f'data-i="{i}"', f'data-figpart="%%{p}"' if p in parts else '')
    gid_ids = {g['g']: g['ids'] for g in groups}
    clips = ''
    for n, (part, r) in enumerate((cfg.get('regions') or {}).items()):
        src_ids = set(gid_ids.get(r.get('group'), [])) | set(int(i) for i in r.get('shapes', []))
        if not src_ids or not r.get('poly') or part not in parts: continue
        cid = f'rg{n}'
        clips += f'<clipPath id="{cid}" clipPathUnits="userSpaceOnUse"><path d="M{" L".join(f"{x},{y}" for x, y in r["poly"])} Z"/></clipPath>'
        copy = ''.join(re.sub(r' data-(i|figpart)="[^"]*"', '', m.group(0)) for m in re.finditer(r'<(\w+)\b[^>]*?data-i="(\d+)"[^>]*?(?:/>|>\s*</\1>)', M['flat']) if int(m.group(2)) in src_ids)
        if r.get('mode') == 'stroke': copy = re.sub(r' fill="[^"]*"', ' fill="none"', copy)
        body += f'<g clip-path="url(#{cid})"><g data-figpart="%%{part}">{copy}</g></g>'
    body += cfg.get('extra', '')                      # shapes the source lacks, in source units, tagged data-figpart="%%part"
    defs = M['defs'] + clips
    for c0, c1 in (cfg.get('recolour') or {}).items():
        h = c0.lstrip('#'); rgbs = 'rgb(%d, %d, %d)' % tuple(int(h[k:k + 2], 16) for k in (0, 2, 4))
        body = re.sub(re.escape(c0), c1, body.replace(rgbs, c1), flags=re.I); defs = re.sub(re.escape(c0), c1, defs, flags=re.I)
    pad = 0.015 * max(M['vb'][2], M['vb'][3])
    vb = cfg.get('vb') or [round(min(s['box'][0] for s in keep) - pad, 1), round(min(s['box'][1] for s in keep) - pad, 1)]
    if not cfg.get('vb'):
        vb += [round(max(s['box'][2] for s in keep) + pad - vb[0], 1), round(max(s['box'][3] for s in keep) + pad - vb[1], 1)]
    defs, body = L.prefix_ids(defs, L.compact(body))
    art = re.sub(r'\s+', ' ', f'<defs>{defs}</defs>{body}')

    tick('named and built')
    # anchors
    view = art.replace('@@', 'v-').replace('%%', '')
    view_svg = f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{" ".join(map(str, vb))}">{view}</svg>'
    anchors = L.run_page(ANCHOR.replace('__SVG__', L.js_string(view_svg)).replace('__SIDES__', json.dumps({k: v[1] for k, v in parts.items()})))
    anchors.update(cfg.get('anchors') or {})
    shown = set(anchors)
    missing = [p for p in base['labels'] if p not in shown]

    # review: each part lit on its own, plus the source and what was dropped
    tiles = [[f'{k}: {parts[k][0].replace(chr(10), " ")}', f'[data-figpart]{{opacity:.12}}[data-figpart="{k}"]{{opacity:1}}'] for k in parts if k in shown]
    rv = view_svg.replace('<svg ', '<svg ', 1).replace('>', '><style></style>', 1)
    tiles_png(rv, tiles, W / 'review.png', cols=4, tw=300)

    credit = a.credit if a.credit is not None else cfg.get('credit', meta.get('credit', ''))
    cfg.update({'src': src, 'slide': slide, 'base': a.base, 'source': meta, 'credit': credit, 'group_count': len(groups), 'groups': mapping,
                'regions': cfg.get('regions', {}), 'extra': cfg.get('extra', ''), 'vb': cfg.get('vb'), 'shapes': cfg.get('shapes', {}), 'recolour': cfg.get('recolour', {}), 'anchors': cfg.get('anchors', {}),
                'groups_info': [{k: g[k] for k in ('g', 'name', 'colour', 'kind', 'box')} | {'n': len(g['ids'])} for g in groups]})
    cfg_path.write_text(json.dumps(cfg, indent=1), encoding='utf-8')
    (W / 'art.json').write_text(json.dumps({'art': art, 'vb': vb, 'anchors': anchors, 'credit': credit}), encoding='utf-8')
    print(f'art {len(art) // 1024} KB; parts shown {len(shown)}/{len(parts)}; book labels missing: {missing or "none"}')
    if cfg.get('doubtful'): print('LLM unsure about:', cfg['doubtful'])
    print('review:', W / 'review.png', '| groups:', ', '.join(str(p) for p in sheets), '| config:', cfg_path)
    if a.embed:
        if missing: print('NOT embedded: book labels missing (fix figs/<key>.json and rerun)')
        else: print('embedded', a.key, L.embed(a.key, art, vb, anchors, credit) // 1024, 'KB')


if __name__ == '__main__':
    main()
