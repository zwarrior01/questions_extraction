"""PowerPoint (DrawingML) -> flat SVG, for vector art decks such as Servier Medical Art (CC BY 4.0).

    python pptx2svg.py deck.pptx 7 out.svg

Every shape comes out as one top-level <path data-i="n"> in slide coordinates (EMU): group transforms, rotations and
flips are baked into the points, arcs and ellipses become cubic Beziers. Fills: solid and gradient colours
(srgbClr/schemeClr/prstClr with lumMod/lumOff/shade/tint/alpha), outlines with their absolute width. Text is skipped
(our figures add their own labels)."""
import colorsys, math, re, sys, zipfile
import xml.etree.ElementTree as ET

NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main', 'p': 'http://schemas.openxmlformats.org/presentationml/2006/main'}
A = '{%s}' % NS['a']; Pn = '{%s}' % NS['p']
THEME = {'dk1': '000000', 'lt1': 'FFFFFF', 'dk2': '1F497D', 'lt2': 'EEECE1', 'accent1': '4F81BD', 'accent2': 'C0504D', 'accent3': '9BBB59',
         'accent4': '8064A2', 'accent5': '4BACC6', 'accent6': 'F79646', 'tx1': '000000', 'bg1': 'FFFFFF', 'tx2': '1F497D', 'bg2': 'EEECE1'}


def color(el):
    if el is None: return None, 1
    t = el.tag[len(A):]
    c = {'srgbClr': el.get('val'), 'schemeClr': THEME.get(el.get('val'), '808080'), 'sysClr': el.get('lastClr') or '000000',
         'prstClr': {'black': '000000', 'white': 'FFFFFF'}.get(el.get('val'), '808080')}.get(t)
    if c is None: return None, 1
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)); op = 1
    for m in el:
        v = int(m.get('val', '100000')) / 100000; k = m.tag[len(A):]
        if k in ('lumMod', 'lumOff'):
            h, l, s = colorsys.rgb_to_hls(r, g, b)
            r, g, b = colorsys.hls_to_rgb(h, max(0, min(1, l * v if k == 'lumMod' else l + v)), s)
        elif k == 'shade': r, g, b = r * v, g * v, b * v
        elif k == 'tint': r, g, b = 1 - (1 - r) * v, 1 - (1 - g) * v, 1 - (1 - b) * v
        elif k == 'alpha': op = v
    return '#%02X%02X%02X' % tuple(round(max(0, min(1, x)) * 255) for x in (r, g, b)), op


# 2x3 affine matrices (a, b, c, d, e, f): x' = a x + c y + e, y' = b x + d y + f
def mul(m, n):
    a, b, c, d, e, f = m; A_, B, C, D, E, F = n
    return (a * A_ + c * B, b * A_ + d * B, a * C + c * D, b * C + d * D, a * E + c * F + e, b * E + d * F + f)


def app(m, p): return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


def rotflip(x, y, cx, cy, rot, fh, fv):
    """rotation (degrees) and flips about the box centre"""
    ox, oy = x + cx / 2, y + cy / 2
    m = (1, 0, 0, 1, -ox, -oy)
    m = mul((-1 if fh else 1, 0, 0, -1 if fv else 1, 0, 0), m)
    if rot:
        t = math.radians(rot); m = mul((math.cos(t), math.sin(t), -math.sin(t), math.cos(t), 0, 0), m)
    return mul((1, 0, 0, 1, ox, oy), m)


def arc_bez(c0, rx, ry, a0, sw):
    """cubic Beziers for an elliptical arc (centre c0, radii, start angle, sweep), radians"""
    out, n = [], max(1, int(math.ceil(abs(sw) / (math.pi / 2))))
    da = sw / n; k = 4 / 3 * math.tan(da / 4)
    for i in range(n):
        t0, t1 = a0 + i * da, a0 + (i + 1) * da
        p0 = (c0[0] + rx * math.cos(t0), c0[1] + ry * math.sin(t0)); p3 = (c0[0] + rx * math.cos(t1), c0[1] + ry * math.sin(t1))
        p1 = (p0[0] - k * rx * math.sin(t0), p0[1] + k * ry * math.cos(t0)); p2 = (p3[0] + k * rx * math.sin(t1), p3[1] - k * ry * math.cos(t1))
        out.append((p1, p2, p3))
    return out


class Conv:
    def __init__(self): self.defs = []; self.n = 0; self.si = 0

    def fill(self, sp):
        if sp.find(A + 'noFill') is not None: return 'none', ''
        sf = sp.find(A + 'solidFill')
        if sf is not None:
            c, op = color(next(iter(sf), None)); return c or 'none', (f' fill-opacity="{op:.2f}"' if op < 1 else '')
        gf = sp.find(A + 'gradFill')
        if gf is not None:
            self.n += 1; gid = f'g{self.n}'; stops = ''
            for gs in gf.iter(A + 'gs'):
                c, op = color(next(iter(gs)))
                stops += f'<stop offset="{int(gs.get("pos")) / 100000:.3f}" stop-color="{c}"' + (f' stop-opacity="{op:.2f}"' if op < 1 else '') + '/>'
            lin = gf.find(A + 'lin')
            if lin is not None:
                t = math.radians(int(lin.get('ang', '0')) / 60000)
                self.defs.append(f'<linearGradient id="{gid}" x1="{0.5 - math.cos(t) / 2:.3f}" y1="{0.5 - math.sin(t) / 2:.3f}" x2="{0.5 + math.cos(t) / 2:.3f}" y2="{0.5 + math.sin(t) / 2:.3f}">{stops}</linearGradient>')
            else:
                self.defs.append(f'<radialGradient id="{gid}" cx="0.5" cy="0.5" r="0.7">{stops}</radialGradient>')
            return f'url(#{gid})', ''
        return None, ''

    def line(self, sp):
        ln = sp.find(A + 'ln')
        if ln is None: return None
        if ln.find(A + 'noFill') is not None: return 'none', 0, ''
        sf = ln.find(A + 'solidFill'); c, op = color(next(iter(sf), None)) if sf is not None else (None, 1)
        return c, int(ln.get('w', '9525')), (f' stroke-opacity="{op:.2f}"' if op < 1 else '')

    def geom(self, spPr, x, y, cx, cy, M):
        """path data in slide coordinates; M maps the shape's own box frame to the slide"""
        P = lambda p: '%d,%d' % app(M, p)
        cg = spPr.find(A + 'custGeom'); d = ''
        if cg is not None:
            for pth in cg.iter(A + 'path'):
                pw = float(pth.get('w') or cx or 1) or 1; ph = float(pth.get('h') or cy or 1) or 1
                L = lambda pt: (x + float(pt.get('x')) * cx / pw, y + float(pt.get('y')) * cy / ph)
                cur = (x, y)
                for cmd in pth:
                    t = cmd.tag[len(A):]; pts = [L(pt) for pt in cmd.iter(A + 'pt')]
                    if t == 'moveTo': d += 'M' + P(pts[0]); cur = pts[0]
                    elif t == 'lnTo': d += 'L' + P(pts[0]); cur = pts[0]
                    elif t == 'cubicBezTo': d += 'C' + ' '.join(P(p) for p in pts); cur = pts[-1]
                    elif t == 'quadBezTo': d += 'Q' + ' '.join(P(p) for p in pts); cur = pts[-1]
                    elif t == 'close': d += 'Z'
                    elif t == 'arcTo':
                        wr, hr = float(cmd.get('wR')) * cx / pw, float(cmd.get('hR')) * cy / ph
                        st, sw = math.radians(float(cmd.get('stAng')) / 60000), math.radians(float(cmd.get('swAng')) / 60000)
                        c0 = (cur[0] - wr * math.cos(st), cur[1] - hr * math.sin(st))
                        for p1, p2, p3 in arc_bez(c0, wr, hr, st, sw): d += 'C' + ' '.join(P(p) for p in (p1, p2, p3)); cur = p3
            return d
        pg = spPr.find(A + 'prstGeom'); kind = pg.get('prst') if pg is not None else None
        if kind == 'ellipse':
            c0 = (x + cx / 2, y + cy / 2); d = 'M' + P((x + cx, y + cy / 2))
            for p1, p2, p3 in arc_bez(c0, cx / 2, cy / 2, 0, 2 * math.pi): d += 'C' + ' '.join(P(p) for p in (p1, p2, p3))
            return d + 'Z'
        if kind in ('rect', 'roundRect'):
            return 'M' + 'L'.join(P(p) for p in ((x, y), (x + cx, y), (x + cx, y + cy), (x, y + cy))) + 'Z'
        return None

    @staticmethod
    def box(xf):
        o, e = xf.find(A + 'off'), xf.find(A + 'ext')
        r = dict(x=int(o.get('x')), y=int(o.get('y')), cx=int(e.get('cx')), cy=int(e.get('cy')),
                 rot=int(xf.get('rot', '0')) / 60000, fh=xf.get('flipH') == '1', fv=xf.get('flipV') == '1')
        co, ce = xf.find(A + 'chOff'), xf.find(A + 'chExt')
        if co is not None: r.update(chx=int(co.get('x')), chy=int(co.get('y')), chcx=int(ce.get('cx')) or 1, chcy=int(ce.get('cy')) or 1)
        return r

    def shape(self, sp, M):
        spPr = sp.find(Pn + 'spPr'); xf = spPr.find(A + 'xfrm') if spPr is not None else None
        if xf is None: return ''
        r = self.box(xf)
        Ms = mul(M, rotflip(r['x'], r['y'], r['cx'], r['cy'], r['rot'], r['fh'], r['fv']))
        d = self.geom(spPr, r['x'], r['y'], r['cx'], r['cy'], Ms)
        if not d: return ''
        f, fx = self.fill(spPr); st = sp.find(Pn + 'style')
        if f is None:
            ref = st.find(A + 'fillRef') if st is not None else None
            f = (color(next(iter(ref), None))[0] if ref is not None and int(ref.get('idx', '0')) > 0 else None) or 'none'; fx = ''
        ln = self.line(spPr)
        if ln is None:
            ref = st.find(A + 'lnRef') if st is not None else None
            ln = (color(next(iter(ref), None))[0], 9525, '') if ref is not None and int(ref.get('idx', '0')) > 0 else ('none', 0, '')
        sc, sw, sx = ln
        scale = math.sqrt(abs(M[0] * M[3] - M[1] * M[2])) or 1      # outline widths are absolute; the slide frame is 1:1
        stroke = f' stroke="{sc}" stroke-width="{sw:.0f}"{sx} stroke-linejoin="round"' if sc and sc != 'none' and sw else ''
        self.si += 1
        return f'<path data-i="{self.si}" d="{d}" fill="{f}"{fx}{stroke}/>'

    def group(self, el, M=(1, 0, 0, 1, 0, 0)):
        out = ''
        for ch in el:
            if ch.tag == Pn + 'sp': out += self.shape(ch, M)
            elif ch.tag == Pn + 'grpSp':
                xf = ch.find(Pn + 'grpSpPr').find(A + 'xfrm'); G = M
                if xf is not None:
                    r = self.box(xf)
                    if 'chx' in r:
                        sx, sy = r['cx'] / r['chcx'], r['cy'] / r['chcy']
                        child = (sx, 0, 0, sy, r['x'] - r['chx'] * sx, r['y'] - r['chy'] * sy)
                        G = mul(mul(M, rotflip(r['x'], r['y'], r['cx'], r['cy'], r['rot'], r['fh'], r['fv'])), child)
                out += self.group(ch, G)
        return out


def slide_svg(path, n):
    z = zipfile.ZipFile(path)
    sz = ET.fromstring(z.read('ppt/presentation.xml')).find(Pn + 'sldSz')
    W, H = int(sz.get('cx')), int(sz.get('cy'))
    root = ET.fromstring(z.read(f'ppt/slides/slide{n}.xml'))
    c = Conv(); body = c.group(root.find(Pn + 'cSld').find(Pn + 'spTree'))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W / 12700 * 2:.0f}" height="{H / 12700 * 2:.0f}"><defs>{"".join(c.defs)}</defs><rect width="100%" height="100%" fill="#fff"/>{body}</svg>'


if __name__ == '__main__':
    open(sys.argv[3], 'w', encoding='utf-8').write(slide_svg(sys.argv[1], int(sys.argv[2])))
    print('ok')
