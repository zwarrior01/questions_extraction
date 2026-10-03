"""Restyle the Wikimedia 'Nucleus ER golgi.svg' (CC BY 3.0 / GFDL, Magnus Manske; derivative by Pbrks) into the
NCERT Fig 8.5 look: keep the nucleus + ER geometry, drop the Golgi, vesicles, secretory dots and numbers, recolour.
Writes er_restyled.svg (for preview) in the scratchpad."""
import colorsys, re, sys
import xml.etree.ElementTree as ET

S = sys.path[0] + '/'
NS = {'svg': 'http://www.w3.org/2000/svg', 'xlink': 'http://www.w3.org/1999/xlink'}
ET.register_namespace('', NS['svg']); ET.register_namespace('xlink', NS['xlink'])
tree = ET.parse(S + 'src/wm_nucleus_er_golgi.svg')
root = tree.getroot()
q = lambda t: '{%s}%s' % (NS['svg'], t)
SHAPES = {q(t) for t in ('path', 'circle', 'ellipse', 'rect', 'polygon', 'text')}
parent = {c: p for p in root.iter() for c in p}
shapes = [e for e in root.iter() if e.tag in SHAPES]

DROP = {5} | set(range(30, 91)) | set(range(105, 129)) | set(range(182, 197)) | set(range(200, 241)) | {199, 243, 244, 245}
EDGE = {104}                                   # the rough ER's cut edges (open lines)
TUBE_ENDS = {173, 174, 175, 177, 178, 179, 181}   # smooth ER cut ends
RIBO = set(range(129, 169))
NUCLEO = {198, 199, 243, 244, 245}
ENVELOPE = {103}
INNER = {197}
PORES = {169, 170, 241, 242}

# the figure's parts, so hovering a label lights its part (data-figpart="%%part"; %% becomes "<figure id>:")
PART = {}
for i in list(range(1, 5)) + list(range(172, 182)): PART[i] = 'smooth_er'
for i in list(range(6, 30)) + list(range(91, 103)) + [104, 171]: PART[i] = 'rough_er'
for i in range(129, 169): PART[i] = 'ribosome'
for i in (103, 197, 198): PART[i] = 'nucleus'
for i in (169, 170, 241, 242): PART[i] = 'nucleus_pore'
for i, e in enumerate(shapes):
    if i in PART and i not in DROP: e.set('data-figpart', '%%' + PART[i])

for i in sorted(DROP, reverse=True):
    e = shapes[i]; parent[e].remove(e)

defs = root.find(q('defs'))
grads = {g.get('id'): g for g in defs if g.tag in (q('linearGradient'), q('radialGradient'))}


def ref(v):
    m = re.search(r'url\(#([^)]+)\)', v or '')
    return m.group(1) if m else None


def stops(gid):
    """gradient stops, following xlink:href chains"""
    g = grads.get(gid)
    while g is not None and not list(g):
        g = grads.get((g.get('{%s}href' % NS['xlink']) or '#')[1:])
    return list(g) if g is not None else []


def hexrgb(h):
    h = h.lstrip('#'); h = ''.join(c * 2 for c in h) if len(h) == 3 else h
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def tohex(r, g, b):
    return '#%02X%02X%02X' % tuple(round(max(0, min(1, v)) * 255) for v in (r, g, b))


def brick(c):
    """salmon/pink of the source -> NCERT's brick/salmon, keeping relative lightness"""
    h, l, s = colorsys.rgb_to_hls(*hexrgb(c))
    l2 = 0.30 + (l - 0.55) * 2.6          # spread: darks deeper, lights lighter
    l2 = max(0.26, min(0.86, l2)); return tohex(*colorsys.hls_to_rgb(0.022 + 0.05 * (l2 - 0.26), l2, 0.5 + 0.15 * (l2 - 0.26)))


def stop_color(st):
    sc = st.get('stop-color')
    if not sc:
        m = re.search(r'stop-color:\s*(#[0-9a-fA-F]+)', st.get('style', ''))
        sc = m.group(1) if m else None
    return sc


def set_stop(st, c):
    st.set('stop-color', c)
    if 'stop-color' in st.get('style', ''):
        st.set('style', re.sub(r'stop-color:\s*#[0-9a-fA-F]+', 'stop-color:' + c, st.get('style')))


def fill_of(e):
    f = e.get('fill')
    m = re.search(r'fill:\s*([^;]+)', e.get('style', ''))
    if m: f = m.group(1)
    if not f:   # inherited from the group
        p = parent.get(e)
        while p is not None and not f:
            f = p.get('fill'); p = parent.get(p)
    return f


def set_attr(e, k, v):
    e.set(k, v)
    st = e.get('style', '')
    if k + ':' in st:
        e.set('style', re.sub(k + r':\s*[^;]+', f'{k}:{v}', st))


new_grads = set()


def regrad(e, fn):
    """give e its own copy of its fill gradient with recoloured stops"""
    gid = ref(fill_of(e))
    if not gid: return False
    g = grads[gid]
    ng = ET.SubElement(defs, g.tag, dict(g.attrib)); nid = gid + '-n' + str(len(new_grads)); ng.set('id', nid)
    for st in stops(gid):
        ns = ET.SubElement(ng, q('stop'), dict(st.attrib)); c = stop_color(st)
        if c: set_stop(ns, fn(c))
    if '{%s}href' % NS['xlink'] in ng.attrib: del ng.attrib['{%s}href' % NS['xlink']]
    new_grads.add(nid); set_attr(e, 'fill', f'url(#{nid})')
    return True


INK = '#24160F'
for i, e in enumerate(shapes):
    if i in DROP: continue
    f = fill_of(e)
    if i in RIBO:
        set_attr(e, 'fill', 'url(#qx-ribo)'); e.set('stroke', '#4E6A14'); e.set('stroke-width', '0.5')
        e.set('data-ribo', '1')
    elif i in NUCLEO:
        set_attr(e, 'fill', 'url(#qx-sand)' if i == 198 else 'none')
    elif i in ENVELOPE:
        set_attr(e, 'fill', 'url(#qx-env)')
        e.set('stroke', INK); e.set('stroke-width', '0.6')
    elif i in INNER:
        set_attr(e, 'fill', '#FFF4C0'); e.set('stroke', INK); e.set('stroke-width', '0.6')
    elif i in PORES:
        set_attr(e, 'fill', 'url(#qx-pore)'); set_attr(e, 'stroke', INK); e.set('stroke-width', '0.6')
    elif i in EDGE:
        pass
    elif i in TUBE_ENDS:
        regrad(e, lambda c: tohex(*colorsys.hls_to_rgb(0.03, 0.16 + 0.22 * colorsys.rgb_to_hls(*hexrgb(c))[1], 0.35)))
        set_attr(e, 'stroke', '#FFF6C4'); e.set('stroke-width', '1.6')
        ink = ET.Element(e.tag, dict(e.attrib)); set_attr(ink, 'stroke', INK); ink.set('stroke-width', '2.6'); set_attr(ink, 'fill', 'none')
        p = parent[e]; p.insert(list(p).index(e), ink)
    else:
        if not regrad(e, brick) and f and f.startswith('#') or (f or '').startswith('rgb'):
            if f and f.startswith('#'): set_attr(e, 'fill', brick(f))
        e.set('stroke', INK); e.set('stroke-width', '0.45'); e.set('stroke-linejoin', 'round')
        if e.tag == q('path') and i not in {198, 199}:
            # the shape once in defs, drawn twice: shaded, then hatched (saves repeating the path data)
            sid = f'qx-s{i}'
            ET.SubElement(defs, q('path'), {k: v for k, v in [('id', sid), ('d', e.get('d')), ('transform', e.get('transform'))] if v})
            attrs = {k: v for k, v in e.attrib.items() if k not in ('d', 'transform', 'id')}
            u1 = ET.Element(q('use'), dict(attrs, **{'{%s}href' % NS['xlink']: '#' + sid}))
            u2 = ET.Element(q('use'), {'{%s}href' % NS['xlink']: '#' + sid, 'fill': 'url(#qx-hatch)', 'stroke': 'none'})
            if e.get('data-figpart'): u2.set('data-figpart', e.get('data-figpart'))
            p = parent[e]; k = list(p).index(e); p.remove(e); p.insert(k, u1); p.insert(k + 1, u2)

# the rough ER cut edges: bold cream band with ink on both sides
for i in EDGE:
    e = shapes[i]; p = parent[e]
    st = re.sub(r'stroke(-width)?:[^;]+;?', '', e.get('style', ''))
    e.set('style', st); e.set('fill', 'none')
    ink = ET.Element(e.tag, dict(e.attrib)); ink.set('stroke', INK); ink.set('stroke-width', '3.4'); ink.set('stroke-linecap', 'round'); ink.set('stroke-linejoin', 'round')
    e.set('stroke', '#FFF6C4'); e.set('stroke-width', '2.2'); e.set('stroke-linecap', 'round'); e.set('stroke-linejoin', 'round')
    p.insert(list(p).index(e), ink)
    for g in [p] + [x for x in [parent.get(p)] if x is not None]:
        if g.get('stroke'): del g.attrib['stroke']
        if g.get('stroke-width'): del g.attrib['stroke-width']

defs.append(ET.fromstring('<pattern xmlns="http://www.w3.org/2000/svg" id="qx-hatch" width="1.6" height="1.6" patternUnits="userSpaceOnUse" patternTransform="rotate(-40)"><line x1="0" y1="0" x2="0" y2="1.6" stroke="#FFFFFF" stroke-width="0.35" opacity="0.22"/></pattern>'))
defs.append(ET.fromstring('<linearGradient xmlns="http://www.w3.org/2000/svg" id="qx-env" x1="0" y1="0" x2="1" y2="0.7"><stop offset="0" stop-color="#4A120E"/><stop offset="0.35" stop-color="#7A2418"/><stop offset="0.75" stop-color="#A63C28"/><stop offset="1" stop-color="#C55A3E"/></linearGradient>'))
defs.append(ET.fromstring('<radialGradient xmlns="http://www.w3.org/2000/svg" id="qx-pore" cx="0.6" cy="0.35" r="0.8"><stop offset="0" stop-color="#F4F4F4"/><stop offset="0.6" stop-color="#9A9A9A"/><stop offset="1" stop-color="#4A4A4A"/></radialGradient>'))
defs.append(ET.fromstring('<radialGradient xmlns="http://www.w3.org/2000/svg" id="qx-ribo" cx="0.35" cy="0.3" r="0.75"><stop offset="0" stop-color="#F6FCD8"/><stop offset="0.5" stop-color="#BEDF6A"/><stop offset="1" stop-color="#6E9A2A"/></radialGradient>'))
defs.append(ET.fromstring('<pattern xmlns="http://www.w3.org/2000/svg" id="qx-sand" width="60" height="60" patternUnits="userSpaceOnUse"><rect width="60" height="60" fill="#CDA77A"/><rect width="60" height="60" filter="url(#qx-grain)" opacity="0.9"/><rect width="60" height="60" filter="url(#qx-grain2)" opacity="0.6"/></pattern>'))
defs.append(ET.fromstring('<filter xmlns="http://www.w3.org/2000/svg" id="qx-grain" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="4"/><feColorMatrix values="0 0 0 0 0.42  0 0 0 0 0.28  0 0 0 0 0.14  0 0 0 4 -1.6"/></filter>'))
defs.append(ET.fromstring('<filter xmlns="http://www.w3.org/2000/svg" id="qx-grain2" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="2" seed="9"/><feColorMatrix values="0 0 0 0 0.98  0 0 0 0 0.9  0 0 0 0 0.72  0 0 0 4 -2"/></filter>'))
root.set('viewBox', '0 30 300 470'); root.set('width', '600'); root.set('height', '940')
tree.write(S + 'er_restyled.svg', encoding='utf-8', xml_declaration=True)
print('ok', len(shapes))
