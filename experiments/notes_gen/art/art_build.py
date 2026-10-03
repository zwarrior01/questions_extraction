"""Turn a flattened SVG (flatten.html / pptx2svg.py: top-level shapes numbered data-i) into figure art for our bases.

    python art_build.py <config name>        (configs below) -> art_<name>.json {art, vb, anchors}

A config: src, vb (crop, source units), drop (ids), parts {part: ids}, fills {id: colour or [stops]} recolours,
copies {id: [(part, region polygon, mode)]} (mode 'fill' keeps the fill only, 'stroke' keeps the outline only, 'both'),
split {id: 'fill'|'stroke'} keeps only one paint on the original, shared {id-range: colour} replaces per-shape gradients,
anchors {part: [[x, y]]} in source units, extra (svg appended), units (scale numbers by 1/units, default 1 = keep).
Ids get '@@' (figure prefix at draw time); parts 'data-figpart="%%part"'."""
import json, re, sys
S = sys.path[0] + '/'


def ids(*spec):
    out = []
    for s in spec:
        if isinstance(s, int): out.append(s)
        else: a, b = s; out += list(range(a, b + 1))
    return out


CONFIGS = {}

# ---- Fig 8.7 mitochondrion (Mariana Ruiz, public domain), recoloured to the book: red-orange outside, pale matrix,
#      olive inner membrane and cristae
CONFIGS['mito'] = dict(
    src='refs/f_mito.svg', vb=[45, 18, 530, 365],
    drop=ids((190, 228), (230, 296)),
    parts={'mitochondrion_outer_membrane': ids(189, 1, 57, 229), 'mitochondrion_intermembrane_space': ids(2),
           'mitochondrion_matrix': ids(4), 'mitochondrion_crista': ids(51, 52), 'mitochondrion_inner_membrane': ids(3),
           'mitochondrion_dna': ids((297, 306)), 'mitochondrion_ribosome': ids((19, 38), 43, 44, (64, 70)),
           'mitochondrion_atp_synthase': ids((71, 188))},
    split={4: 'fill'},
    copies={4: [('mitochondrion_inner_membrane', None, 'stroke'),
                ('mitochondrion_crista', [(175, 160), (340, 140), (360, 330), (190, 330)], 'stroke')]},
    fills={189: ['#F58A62', '#E2552F', '#A8321A'], 1: '#E8603A', 57: '#D9532F', 2: '#FBD9C6', 3: ['#B9BD4E', '#7D8A1E'],
           4: ['#FBEFC2', '#F0D98A'], 51: '#7D8A1E', 52: '#6E7A18'},
    strokes={4: '#6E8A12', 229: '#B5260E'},
    shared={'mitochondrion_atp_synthase': '#F7F3E2', 'mitochondrion_ribosome': '#3E6E1A'},
    anchors={'mitochondrion_outer_membrane': [[262, 141]], 'mitochondrion_intermembrane_space': [[152, 203]],
             'mitochondrion_inner_membrane': [[236, 171]], 'mitochondrion_matrix': [[250, 262]], 'mitochondrion_crista': [[204, 246]],
             'mitochondrion_dna': [[318, 210]], 'mitochondrion_ribosome': [[240, 170]], 'mitochondrion_atp_synthase': [[262, 193]]},
)


# ---- Fig 8.8 chloroplast (Kelvinsong, CC0, Wikimedia Commons): the cut-away only (title, labels and the thylakoid
#      inset dropped); its greens already match the book
_chl_lamella = [24, 35, 42, 45, 47, 48, 49, 51, 53, 54]
CONFIGS['chl'] = dict(
    src='refs/f_chl.svg', vb=[300, 820, 2580, 1700],
    drop=ids(1, 2, (83, 400)),
    parts={'chloroplast_outer_membrane': ids(33, 38, 26), 'chloroplast_inner_membrane': ids(29), 'chloroplast_stroma': ids(3),
           'chloroplast_thylakoid': ids(44), 'chloroplast_stroma_lamella': _chl_lamella,
           'chloroplast_granum': [i for i in ids((8, 23), 27, 30, 31, 34, (39, 41), 43, 36, 46, 52) if i not in _chl_lamella],
           'chloroplast_starch': ids(5, 13, 25, 79, 80), 'chloroplast_lipid': ids(4, 82), 'chloroplast_dna': ids(50, 55)},
    anchors={'chloroplast_outer_membrane': [[656, 1138]], 'chloroplast_inner_membrane': [[1197, 1327]], 'chloroplast_granum': [[1706, 1311]],
             'chloroplast_thylakoid': [[1715, 1204]], 'chloroplast_stroma_lamella': [[1797, 1529]], 'chloroplast_stroma': [[1312, 1580]],
             'chloroplast_starch': [[1883, 1488]], 'chloroplast_lipid': [[1683, 1441]], 'chloroplast_dna': [[2263, 1194]]},
    # the book's tones: yellow-green body, pale stroma, so the darker grana stand out
    fills={33: ['#D3EB95', '#A6D35E', '#6FA834'], 3: ['#F1F8D2', '#D6EBA2', '#B9DA7E'], 26: '#9CCB55'},
    strokes={29: '#5E9E2E', 38: '#7DB23E'},
)


# ---- Fig 8.4 fluid mosaic membrane (Mariana Ruiz, public domain): parts by colour and by position (a protein that
#      spans or sits in the bilayer is integral, one on a face is peripheral); labels, leaders, the cytoskeleton
#      filaments and the side legend dropped
def _mem():
    src = open(S + 'refs/f_membrane.svg', encoding='utf-8').read()
    el = {int(m.group(2)): m.group(0) for m in re.finditer(r'<(\w+)\b[^>]*?data-i="(\d+)"[^>]*?(?:/>|>\s*</\1>)', src)}
    f = lambda i: (re.search(r' fill="([^"]*)"', el[i]) or [None, ''])[1]
    st = lambda i: (re.search(r' stroke="([^"]*)"', el[i]) or [None, ''])[1]
    has = lambda i, *cs: any(f(i).startswith(f'rgb({c})') for c in cs)
    text = [i for i in el if f(i) == 'rgb(0, 0, 0)' or (f(i) == 'none' and st(i) == 'rgb(0, 0, 0)')]
    integral = ids(1275, 1276, (1338, 1341), 1167, 1062, 849, 8, 9, (1134, 1143), (1160, 1166), (1168, 1183))
    peripheral = ids(847, 848, 1220, 1221, 901, 902, (903, 912), 1184, (1192, 1201), 1208, (1185, 1191), 1209, (1202, 1207))
    sugar = [i for i in el if has(i, '125, 255, 0', '15, 64, 0')]
    chol = [i for i in el if has(i, '255, 255, 0') or (f(i).startswith('rgb(73, 1, 1)') and st(i).startswith('rgb(255, 255, 0)'))]
    drop = set(text) | set(ids((1, 7), (1674, 1676), 1714, 1715))
    bilayer = [i for i in el if i not in drop and i not in integral + peripheral + sugar + chol]
    return dict(src='refs/f_membrane.svg', vb=[6, 40, 708, 252], drop=drop,
                parts={'integral_protein': integral, 'peripheral_protein': peripheral, 'sugar': sugar, 'cholesterol': chol, 'bilayer': bilayer},
                anchors={'sugar': [[50, 112]], 'peripheral_protein': [[264, 114]], 'bilayer': [[654, 132]], 'integral_protein': [[376, 211]], 'cholesterol': [[114, 172]]})


CONFIGS['mem'] = _mem()


def _shapes(src):
    s = open(S + src, encoding='utf-8').read()
    el = {int(m.group(2)): m.group(0) for m in re.finditer(r'<(\w+)\b[^>]*?data-i="(\d+)"[^>]*?(?:/>|>\s*</\1>)', s)}
    f = lambda i: (re.search(r' fill="([^"]*)"', el[i]) or [None, ''])[1]
    st = lambda i: (re.search(r' stroke="([^"]*)"', el[i]) or [None, ''])[1]
    return el, f, st


# ---- Fig 8.3 (a) plant cell (Mariana Ruiz, public domain): every book label is a part. The grey bodies are tagged
#      lysosome, the outline of the wall where it meets the neighbouring cells middle lamella; the source's labels,
#      leaders and label boxes are dropped
def _plant():
    el, f, st = _shapes('refs/f_plant.svg')
    text = [i for i in el if f(i) in ('rgb(0, 0, 0)', 'rgb(57, 140, 41)', 'rgb(41, 130, 36)') and i > 246]
    leaders = ids(261, 262, 486, 487, 499, 500, 501, 502, (516, 519), (547, 553), 561, (570, 573))
    dots = [i for i in el if f(i) == 'rgb(35, 31, 32)']
    return dict(src='refs/f_plant.svg', vb=[105, 62, 470, 368], drop=set(text) | set(leaders),
        parts={'cell_wall': ids(3, (6, 39), 188, (25, 30)), 'plasma_membrane': ids(189), 'cytoplasm': ids(4), 'microtubule': ids(5, 74, 75, 76),
               'plasmodesmata': ids(40, (41, 46)), 'chloroplast': ids(49, 50, 221, 222), 'peroxisome': ids(51, 53, 54, 55, 56, 216, 217),
               'lysosome': ids((64, 68)), 'vacuole': ids(69, 70), 'mitochondrion': ids(47, (71, 73), (218, 220)),
               'smooth_er': ids(158, 159, 184, 77, 78, 186, 187), 'rough_er': ids(160, 178, (179, 183)), 'ribosomes': dots,
               'nucleus': ids(161, 163, 164, (166, 168)), 'nucleus_envelope': ids(162, 185, (57, 61), (169, 177)), 'nucleus_nucleolus': ids(165),
               'golgi': ids((228, 246))},
        copies={3: [('middle_lamella', None, 'stroke')]},
        anchors={'middle_lamella': [[486, 126]], 'cell_wall': [[551, 139]], 'plasmodesmata': [[248, 333]], 'plasma_membrane': [[451, 243]], 'cytoplasm': [[289, 295]], 'mitochondrion': [[372, 157]], 'vacuole': [[275, 236]], 'microtubule': [[234, 208]], 'lysosome': [[254, 239]], 'chloroplast': [[251, 191]], 'peroxisome': [[241, 250]], 'rough_er': [[434, 257]], 'smooth_er': [[434, 239]], 'ribosomes': [[438, 243]], 'nucleus_envelope': [[410, 274]], 'nucleus': [[396, 253]], 'nucleus_nucleolus': [[386, 260]], 'golgi': [[310, 295]]})


CONFIGS['plant'] = _plant()

# ---- Fig 8.11 nucleus (Mariana Ruiz, public domain): a sphere with a wedge cut out. The book shows an electron
#      micrograph; this is the labelled 3D diagram of the same parts
CONFIGS['nuc'] = dict(
    src='refs/f_nucleus.svg', vb=[125, 42, 312, 300],
    drop=ids(1, (69, 76)),
    parts={'nucleus_envelope': ids(2, 3), 'nucleus_nucleoplasm': ids(4), 'nucleus_chromatin': ids(31, 32, (35, 68)), 'nucleus_pore': ids((5, 30)),
           'nucleus_nucleolus': ids(33, 34)},
    split={4: 'fill'},
    copies={4: [('nucleus_envelope', None, 'stroke')]},
    anchors={'nucleus_nucleoplasm': [[262, 192]], 'nucleus_nucleolus': [[228, 146]], 'nucleus_pore': [[395, 132]],
             'nucleus_envelope': [[402, 266]], 'nucleus_chromatin': [[315, 160]]},
    # the purples of our cell figures (the book's nucleus in Fig 8.3)
    fills={2: ['#D9C6F0', '#B596DE', '#7F5DB4'], 3: '#9A78CC', 4: ['#F6EFFC', '#E4D5F5'], 33: ['#8A64C0', '#55308E'], 34: ['#C7AEEA', '#8A64C0'], 31: '#A68BD4', 32: '#B49BDC'},
    strokes={3: '#4E2E86', 4: '#5E3A96'},
    recolour_all={'#8cc63f': '#6E4E9A', '#f7931d': '#5E3A96', '#fff200': '#EDE3FA', '#ffc20e': '#C5AEE6', '#967348': '#B9A0E0'},
)


def compact(out):
    """smaller markup, same picture: drop identity transforms and default attributes, hex colours, 1-decimal path
    numbers, and one <g data-figpart> per run of shapes of the same part instead of an attribute on each"""
    out = out.replace(' transform="matrix(1 0 0 1 0 0)"', '')
    out = re.sub(r' stroke-linejoin="miter"| stroke-linecap="butt"| stroke="none"(?= )', '', out)
    out = re.sub(r'rgb\((\d+), (\d+), (\d+)\)', lambda m: '#%02x%02x%02x' % tuple(int(v) for v in m.groups()), out)
    out = re.sub(r'stroke-width="([\d.]+)px"', r'stroke-width="\1"', out)
    out = re.sub(r' (d|points)="([^"]*)"', lambda m: f' {m.group(1)}="' + re.sub(r'(\d+\.\d)\d+', r'\1', m.group(2)).replace(' c', 'c').replace(' C', 'C') + '"', out)
    # runs of the same part -> one group
    toks = re.findall(r'<g\b[^>]*>.*?</g>|<(?:path|ellipse|circle|polygon|polyline|rect|line)\b[^>]*?(?:/>|>\s*</\w+>)', out, re.S)
    if ''.join(toks) != out.replace('\n', ''):           # something we don't tokenise: leave the markup as it is
        return out
    res, cur, buf = '', None, ''
    for t in toks:
        m = re.match(r'<(?:path|ellipse|circle|polygon|polyline|rect|line)\b[^>]*? data-figpart="([^"]+)"', t)
        p = m.group(1) if m else None
        if p: t = t.replace(f' data-figpart="{p}"', '', 1)
        if p != cur:
            res += (f'<g data-figpart="{cur}">{buf}</g>' if cur else buf); buf = ''; cur = p
        buf += t
    res += f'<g data-figpart="{cur}">{buf}</g>' if cur else buf
    return res


def build(name):
    C = CONFIGS[name]
    src = open(S + C['src'], encoding='utf-8').read()
    defs = re.search(r'<defs>(.*?)</defs>', src, re.S).group(1)
    el = {int(m.group(2)): m.group(0) for m in re.finditer(r'<(\w+)\b[^>]*?data-i="(\d+)"[^>]*?(?:/>|>\s*</\1>)', src)}
    part_of = {i: p for p, L in C['parts'].items() for i in L}
    regions, clipdefs = {}, ''

    def recolour(i, e):
        if i in C.get('fills', {}):
            f = C['fills'][i]
            if isinstance(f, list):
                gid = f'@@f{i}'; n = len(f)
                stops = ''.join(f'<stop offset="{k / (n - 1):.2f}" stop-color="{c}"/>' for k, c in enumerate(f))
                regions[gid] = f'<linearGradient id="{gid}" x1="0.2" y1="0" x2="0.8" y2="1">{stops}</linearGradient>'
                f = f'url(#{gid})'
            e = re.sub(r' fill="[^"]*"', f' fill="{f}"', e)
        if i in C.get('strokes', {}):
            e = re.sub(r' stroke="[^"]*"', f' stroke="{C["strokes"][i]}"', e)
        if i in part_of and part_of[i] in C.get('shared', {}):
            e = re.sub(r' fill="url\([^)]*\)"', f' fill="{C["shared"][part_of[i]]}"', e)
        return e

    out = ''
    for i in sorted(el):
        if i in C['drop']: continue
        e = recolour(i, el[i])
        base = e
        if C.get('split', {}).get(i) == 'fill': e = re.sub(r' stroke="[^"]*"', ' stroke="none"', e)
        if C.get('split', {}).get(i) == 'stroke': e = re.sub(r' fill="[^"]*"', ' fill="none"', e)
        if i in part_of: e = e.replace(f'data-i="{i}"', f'data-figpart="%%{part_of[i]}"')
        out += e
        for k, (part, poly, mode) in enumerate(C.get('copies', {}).get(i, [])):
            c = base.replace(f'data-i="{i}"', f'data-figpart="%%{part}"')
            if mode == 'stroke': c = re.sub(r' fill="[^"]*"', ' fill="none"', c)
            if mode == 'fill': c = re.sub(r' stroke="[^"]*"', ' stroke="none"', c)
            if poly:
                cid = f'@@c{i}-{k}'
                clipdefs += f'<clipPath id="{cid}"><path d="M{" L".join(f"{x},{y}" for x, y in poly)} Z"/></clipPath>'
                c = f'<g clip-path="url(#{cid})">{c}</g>'
            out += c
    out = re.sub(r' data-i="\d+"', '', out) + C.get('extra', '')
    # prefix every id and reference
    ids_ = set(re.findall(r'id="([^"]+)"', defs))
    for gid in sorted(ids_, key=len, reverse=True):
        defs = defs.replace(f'id="{gid}"', f'id="@@{gid}"').replace(f'#{gid}"', f'#@@{gid}"').replace(f'#{gid})', f'#@@{gid})')
        out = out.replace(f'url(#{gid})', f'url(#@@{gid})').replace(f'url(&quot;#{gid}&quot;)', f'url(#@@{gid})')
        out = out.replace(f'url("#{gid}")', f'url(#@@{gid})')
    defs = defs.replace('url(#@@@@', 'url(#@@')
    # drop gradients nobody uses any more
    used = set(re.findall(r'#(@@[^)"\s]+)', out + ''.join(regions.values())))
    for _ in range(3):
        used |= set(re.findall(r'href="#(@@[^"]+)"', defs))
        defs = re.sub(r'<(linearGradient|radialGradient|clipPath|pattern|filter)\b[^>]*\bid="(@@[^"]+)"[^>]*?(?:/>|>.*?</\1>)',
                      lambda m: m.group(0) if m.group(2) in used else '', defs, flags=re.S)
    for a_, b_ in C.get('recolour_all', {}).items():
        out = re.sub(re.escape(a_), b_, out, flags=re.I)
        h = a_.lstrip('#'); out = out.replace('rgb(%d, %d, %d)' % tuple(int(h[k:k + 2], 16) for k in (0, 2, 4)), b_)
    out = compact(out)
    art = f'<defs>{defs}{"".join(regions.values())}{clipdefs}</defs>{out}'
    art = re.sub(r'(\d+\.\d{2})\d+', r'\1', art)          # 2 decimals everywhere (source units are px-like)
    art = re.sub(r'\s+', ' ', art)
    json.dump({'art': art, 'vb': C['vb'], 'anchors': C['anchors']}, open(S + f'art_{name}.json', 'w'))
    open(S + f'refs/art_{name}.svg', 'w', encoding='utf-8').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{" ".join(map(str, C["vb"]))}" width="1000" height="{round(1000 * C["vb"][3] / C["vb"][2])}">'
        + art.replace('@@', 'p-').replace('%%', 'p:') + '</svg>')
    print(name, 'art', len(art), 'parts', len(part_of))


if __name__ == '__main__':
    build(sys.argv[1])
