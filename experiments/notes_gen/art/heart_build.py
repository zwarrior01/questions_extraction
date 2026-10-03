"""Fig 15.2 from Servier Medical Art's 'Heart (5)' slide (CC BY 4.0): tag every shape with our heart_section part
ids, split the shared chamber/wall shapes into regions (clipped copies), add the pulmonary veins, and write
heart_art.json {art, vb, anchors} for figures-bio-physiology.js. Coordinates: the slide's EMU; regions and anchors are
given in px of the 1100-px-wide grid render (x = 4250000 + px*3090.9, y = 1450000 + py*3091.4)."""
import json, re, sys
S = sys.path[0] + '/'
src = open(S + 'refs/heart_s7.svg', encoding='utf-8').read()
defs = re.search(r'<defs>(.*?)</defs>', src, re.S).group(1)
paths = re.findall(r'<path data-i="(\d+)"[^>]*/>', src)
el = {int(m.group(1)): m.group(0) for m in re.finditer(r'<path data-i="(\d+)"[^>]*/>', src)}
X = lambda px: round(4250000 + px * 3090.9)
Y = lambda py: round(1450000 + py * 3091.4)
pt = lambda p: f'{X(p[0])},{Y(p[1])}'


PART = {}
def tag(part, ids):
    for i in ids: PART[i] = part

tag('vena_cava', [2, 3, 4, 6, 7, 33, 55, 112, 56, 57, 107, 108, 115, 117, 118, 120, 155])
tag('aorta', [34, 58, 59, 60, 61, 62, 63, 64, 65, 105, 156])
tag('pulmonary_artery', [39, 103, 104, 106, 157])
tag('semilunar_valves', [40, 46, 47, 109, 110, 111, 158, 159])
tag('right_atrium', [1, 5, 18, 19, 24, 36, 42, 43, 119])
tag('left_atrium', [28, 31])
tag('sa_node', [173, 174, 175])
tag('av_node', [206, 207, 208])
tag('bundle_of_his', [113, 181, 182, 184])
tag('purkinje_fibres', [176, 177, 178, 179, 180, 183] + list(range(185, 206)))
tag('tricuspid_valve', [13, 15, 22, 35, 37, 130, 132, 139, 150, 151])
tag('bicuspid_valve', [14, 26, 27, 30, 131, 137, 138, 146, 147, 148])
tag('chordae_tendineae', list(range(68, 103)))
tag('right_ventricle', [11, 12, 25])
tag('left_ventricle', [10, 20, 21, 23])
tag('apex', [8, 152, 154])
DROP = {217, 218, 219, 220, 221}       # empty text boxes

# regions (grid px) for the parts that share Servier's chamber floor (9), atrial cavity (17) and wall (38)
REG = {
    'right_atrium': [(70, 640), (250, 600), (400, 640), (410, 1040), (90, 1040)],
    'left_atrium': [(630, 420), (900, 430), (900, 720), (630, 740)],
    'right_ventricle': [(200, 1000), (390, 900), (570, 860), (630, 1000), (680, 1180), (700, 1360), (600, 1385), (240, 1340), (195, 1150)],
    'left_ventricle': [(610, 730), (1000, 650), (1040, 1300), (870, 1385), (730, 1385), (690, 1150), (640, 1000), (600, 880)],
    'interventricular_septum': [(565, 870), (615, 865), (665, 995), (715, 1150), (745, 1330), (700, 1345), (665, 1160), (615, 1005)],
    'interatrial_septum': [(400, 560), (640, 560), (640, 740), (410, 740)],
    'av_septum': [(100, 995), (410, 980), (420, 1075), (100, 1075)],
}
COPIES = {9: ['right_atrium', 'left_atrium', 'right_ventricle', 'left_ventricle'], 17: ['right_atrium', 'left_atrium'],
          38: ['interventricular_septum', 'interatrial_septum', 'av_septum']}

# pulmonary veins: two short red stubs entering the left atrium from the right, behind the heart wall
INK = '#494E4E'
def stub(y0, y1):
    a, b, c, d = (860, y0 - 17), (1022, y1 - 17), (1022, y1 + 17), (860, y0 + 17)
    body = f'M{pt(a)} L{pt(b)} C{pt((1034, y1 - 17))} {pt((1034, y1 + 17))} {pt(c)} L{pt(d)} Z'
    cap = f'M{pt((1022, y1 - 17))} C{pt((1012, y1 - 12))} {pt((1012, y1 + 12))} {pt((1022, y1 + 17))}'
    hl = f'M{pt((900, y0 - 8))} L{pt((1015, y1 - 8))}'
    return (f'<path d="{body}" fill="url(#qx-pv)" stroke="{INK}" stroke-width="9525"/>'
            f'<path d="{cap}" fill="none" stroke="{INK}" stroke-width="9525"/>'
            f'<path d="{hl}" fill="none" stroke="#F7A08E" stroke-width="12000" stroke-linecap="round"/>')
VEINS = f'<g data-figpart="%%pulmonary_veins">{stub(470, 458)}{stub(548, 552)}</g>'

out = ''
clips = ''.join(f'<clipPath id="@@r-{k}"><path d="M{" L".join(pt(p) for p in poly)} Z"/></clipPath>' for k, poly in REG.items())
for i in sorted(el):
    if i in DROP: continue
    if i == 8: out += VEINS                       # behind the heart: first heart shape is 8
    e = el[i]
    if i in PART: e = e.replace('<path ', f'<path data-figpart="%%{PART[i]}" ', 1)
    out += e
    for part in COPIES.get(i, []):
        out += f'<g clip-path="url(#@@r-{part})"><g data-figpart="%%{part}">{el[i].replace(f"data-i=\"{i}\" ", "")}</g></g>'
out = re.sub(r' data-i="\d+"', '', out)
# gradients: prefix ids
d2 = re.sub(r'id="(g\d+)"', r'id="@@\1"', defs)
out = re.sub(r'url\(#(g\d+)\)', r'url(#@@\1)', out)
pv = '<linearGradient id="@@qx-pv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F06A4E"/><stop offset="0.6" stop-color="#D52B20"/><stop offset="1" stop-color="#A31A12"/></linearGradient>'
out = out.replace('url(#qx-pv)', 'url(#@@qx-pv)')
art = f'<defs>{d2}{pv}{clips}</defs>{out}'
A = {'vena_cava': [(180, 450)], 'aorta': [(420, 180)], 'pulmonary_artery': [(800, 280)], 'pulmonary_veins': [(1012, 460), (1012, 552)],
     'left_atrium': [(760, 560)], 'sa_node': [(160, 535)], 'right_atrium': [(200, 760)], 'av_node': [(350, 860)], 'bundle_of_his': [(470, 858)],
     'chordae_tendineae': [(420, 1000)], 'right_ventricle': [(380, 1250)], 'left_ventricle': [(880, 1000)], 'interventricular_septum': [(668, 1080)],
     'apex': [(600, 1452)], 'tricuspid_valve': [(300, 940)], 'bicuspid_valve': [(800, 800)], 'semilunar_valves': [(510, 760)],
     'purkinje_fibres': [(1000, 1000)], 'interatrial_septum': [(520, 640)], 'av_septum': [(250, 1040)]}
json.dump({'art': art, 'vb': [4250000, 1450000, 3400000, 4600000], 'anchors': {k: [[X(x), Y(y)] for x, y in v] for k, v in A.items()}},
          open(S + 'heart_art.json', 'w'), indent=0)
print('art', len(art), 'tagged', len(PART))


# shrink: EMU / 1000 with one decimal (the figure scales it anyway)
U = 2500      # EMU per art unit: whole numbers are precise enough at figure size
def k(m): return str(round(int(m.group(0)) / U))
def kw(m): return ('%.1f' % (int(m.group(0)) / U)).rstrip('0').rstrip('.')
J = json.load(open(S + 'heart_art.json'))
a = re.sub(r' d="([^"]*)"', lambda m: ' d="' + re.sub(r'-?\d+', k, m.group(1)) + '"', J['art'])
a = re.sub(r'stroke-width="(\d+)"', lambda m: 'stroke-width="%s"' % kw(re.match(r'\d+', m.group(1))), a)
J['art'] = a
J['vb'] = [v / U for v in J['vb']]
J['anchors'] = {kk: [[round(x / U, 1), round(y / U, 1)] for x, y in v] for kk, v in J['anchors'].items()}
json.dump(J, open(S + 'heart_art.json', 'w'), indent=0)
print('shrunk', len(a))
