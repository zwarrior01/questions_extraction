"""A figure from a picture (raster art) that behaves like our SVG figures: every part is an exact cut-out.

    python experiments/notes_gen/art/raster_figure.py figs/<key>.raster.json [--embed]

How: Segment Anything (segment.py) turns a few clicks per part into an exact silhouette; derived parts come from mask
maths; each silhouette becomes a vector outline (clip path). The picture is stored once (WebP, transparent page) and
each part is the same picture cut to its outline (<use> + clip-path), tagged with the part. Lit part = exact glow,
everything else dims (CSS .cutbase / .cut in figures.css and notes.css).

Config (all coordinates in the source picture's px):
  key, image, width (px to store), quality, credit, base (the anatomy base, for label sides)
  masks:  {name: [{pos: [[x, y]...], neg: [...], box: [x0, y0, x1, y1]}, ...]}   one entry per instance; names with
          a leading _ are helpers, not parts
  derive: {part: "a - b + c"   (mask maths; 'organelles' = every non-helper mask; band(name, px) = a band along
                               the edge of a mask)
           | {colour: "#rrggbb", tol: 60, within: [[x, y]...], grow: 2}}   (pixels near a colour, e.g. ribosome dots)
  anchors: {part: [[x, y]]}   optional overrides; otherwise each anchor is placed inside its part on the label's side
Writes work/<key>/masks.png (every part's silhouette)."""
import base64, io, json, re, sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import artlib as L  # noqa: E402


def load(cfg):
    im = Image.open(L.ROOT / cfg['image']).convert('RGB')
    if cfg.get('transparent_bg', True):
        probe = im.copy()
        for c in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
            if min(probe.getpixel(c)) > 235: ImageDraw.floodfill(probe, c, (1, 2, 3), thresh=22)
        alpha = np.where(np.all(np.asarray(probe) == (1, 2, 3), axis=2), 0, 255).astype(np.uint8)
    else:
        alpha = np.full((im.height, im.width), 255, np.uint8)
    return im, alpha


def poly_mask(size, poly):
    m = Image.new('L', size, 0); ImageDraw.Draw(m).polygon([tuple(p) for p in poly], fill=255)
    return np.asarray(m) > 0


def build_masks(cfg, im):
    from segment import Segmenter
    seg = Segmenter(im)
    M = {}
    for name, insts in (cfg.get('masks') or {}).items():
        m = np.zeros((im.height, im.width), bool)
        for inst in insts:
            mi = seg.mask(inst.get('pos', ()), inst.get('neg', ()), inst.get('box'))
            if inst.get('largest'):                                   # keep only the biggest connected piece
                n, lab, st, _ = cv2.connectedComponentsWithStats(mi.astype(np.uint8))
                if n > 1: mi = lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            if inst.get('min_area'):                                  # drop stray specks the model picked up
                n, lab, st, _ = cv2.connectedComponentsWithStats(mi.astype(np.uint8))
                mi = np.isin(lab, [j for j in range(1, n) if st[j, cv2.CC_STAT_AREA] >= inst['min_area']])
            m |= mi
        M[name] = m
    organelles = np.zeros((im.height, im.width), bool)
    for k, v in M.items():
        if not k.startswith('_'): organelles |= v
    M['organelles'] = organelles
    rgb = np.asarray(im).astype(int)
    for part, rule in (cfg.get('derive') or {}).items():
        if isinstance(rule, dict) and 'split' in rule:
            # two touching parts told apart by colour: pixels of their union go to the part whose side of the
            # threshold they are on (metric over r, g, b), smoothed so the boundary follows the drawing
            a_, b_ = rule['split']; u = M[a_] | M[b_]
            if rule.get('poly'):                                       # by area: inside the polygon = the second part
                hi = ~poly_mask(im.size, rule['poly'])
            else:
                r, g, bl = rgb[..., 0], rgb[..., 1], rgb[..., 2]
                v = eval(rule['metric'], {}, {'r': r, 'g': g, 'b': bl})
                hi = ((v > rule['threshold']) & u).astype(np.uint8) * 255
                hi = cv2.medianBlur(cv2.medianBlur(hi, 15), 15) > 127
            M[a_], M[b_] = u & hi, u & ~hi
            continue
        if isinstance(rule, dict):
            if 'colour' in rule:
                c = [int(rule['colour'][i:i + 2], 16) for i in (1, 3, 5)]
                m = np.sqrt(((rgb - c) ** 2).sum(axis=2)) < rule.get('tol', 60)
            else:                                            # an area of an object: inside the polygon AND inside the masks
                m = poly_mask(im.size, rule['within']) if rule.get('within') else np.ones((im.height, im.width), bool)
                for name in rule.get('within_masks', []): m &= M[name]
                for name in rule.get('minus', []): m &= ~M[name]
                M[part] = m; continue
            region = poly_mask(im.size, rule['within']) if rule.get('within') else np.zeros_like(m)
            for name in rule.get('within_masks', []): region |= M[name]
            if rule.get('within') or rule.get('within_masks'): m &= region
            for name in rule.get('minus', []): m &= ~M[name]
            if rule.get('grow'): m = cv2.dilate(m.astype(np.uint8), np.ones((2 * rule['grow'] + 1,) * 2, np.uint8)) > 0
            M[part] = m; continue
        m, op = None, '+'
        for tok in re.findall(r'\w+\(\w+(?:,\s*\d+)?\)|[+-]|\w+', rule):
            if tok in '+-': op = tok; continue
            f = re.match(r'(\w+)\((\w+)(?:,\s*(\d+))?\)', tok)
            if f:
                fn, src, n = f.group(1), M[f.group(2)].astype(np.uint8), int(f.group(3) or 0)
                ker = np.ones((2 * n + 1,) * 2, np.uint8)
                if fn == 'band': v = (src - cv2.erode(src, ker)) > 0                       # a band n px wide inside the edge
                elif fn == 'close': v = cv2.morphologyEx(src, cv2.MORPH_CLOSE, ker) > 0     # bridge gaps up to 2n px
                elif fn == 'fill':                                                          # fill every hole
                    cs, _ = cv2.findContours(src, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                    v = cv2.drawContours(np.zeros_like(src), cs, -1, 1, -1) > 0
                else: raise ValueError(fn)
            else:
                v = M[tok]
            m = v.copy() if m is None else (m | v if op == '+' else m & ~v)
        M[part] = m
    return {k: v for k, v in M.items() if not k.startswith('_') and k != 'organelles'}


def outline(mask, k):
    """an exact vector outline of a mask, scaled by k; holes kept (evenodd)"""
    h, w = mask.shape
    m = cv2.resize(mask.astype(np.uint8) * 255, (round(w * k), round(h * k)), interpolation=cv2.INTER_AREA)
    m = (cv2.GaussianBlur(m, (3, 3), 0.8) > 127).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    d = ''
    for c in cs:
        if cv2.contourArea(c) < 4: continue
        c = cv2.approxPolyDP(c, 0.7, True)[:, 0, :]
        d += 'M' + 'L'.join(f'{x},{y}' for x, y in c) + 'Z'
    return d


def auto_anchor(mask, side):
    dist = cv2.distanceTransform(mask.astype(np.uint8), cv2.DIST_L2, 5)
    if dist.max() == 0: return None
    ys, xs = np.nonzero(dist >= min(8, dist.max() * 0.6))
    key = {'left': -xs, 'right': xs, 'top': -ys, 'bottom': ys}[side]
    n = int(np.argmax(key))
    return [int(xs[n]), int(ys[n])]


def build(cfg, masks, im, alpha, sides):
    W = cfg.get('width') or im.width
    k = W / im.width
    rgba = im.convert('RGBA'); rgba.putalpha(Image.fromarray(alpha))
    if k != 1: rgba = rgba.resize((W, round(im.height * k)), Image.LANCZOS)
    buf = io.BytesIO(); rgba.save(buf, 'WEBP', quality=cfg.get('quality', 80), method=6)
    data = base64.b64encode(buf.getvalue()).decode()
    clips, cuts = '', ''
    for part, m in masks.items():
        d = outline(m, k)
        if not d: continue
        clips += f'<clipPath id="@@cp-{part}"><path d="{d}" clip-rule="evenodd"/></clipPath>'
        cuts += f'<g data-figpart="%%{part}" class="cut"><use href="#@@img" clip-path="url(#@@cp-{part})"/></g>'
    art = (f'<defs><image id="@@img" href="data:image/webp;base64,{data}" width="{rgba.width}" height="{rgba.height}"/>{clips}</defs>'
           f'<use href="#@@img" class="cutbase"/>{cuts}')
    anchors = {}
    for part, m in masks.items():
        a = (cfg.get('anchors') or {}).get(part)
        if a:                                          # a placed anchor is snapped onto the part's nearest pixel
            ys, xs = np.nonzero(m)
            a = [[int(xs[n]), int(ys[n])] for x, y in a for n in [int(np.argmin((xs - x) ** 2 + (ys - y) ** 2))]] if len(xs) else a
        else:
            a = [auto_anchor(m, sides.get(part, 'right'))]
        if a and a[0]: anchors[part] = [[round(x * k, 1), round(y * k, 1)] for x, y in a]
    return art, [0, 0, rgba.width, rgba.height], anchors, len(buf.getvalue())


def masks_sheet(key, im, masks):
    tiles = []
    for part, m in masks.items():
        a = np.asarray(im).copy(); a[~m] = (a[~m] * 0.2 + 200).astype(np.uint8)
        t = Image.fromarray(a); t.thumbnail((400, 360))
        c = Image.new('RGB', (404, 384), 'white'); c.paste(t, (2, 22)); ImageDraw.Draw(c).text((4, 4), part, fill='black'); tiles.append(c)
    if not tiles: return None                                        # a picture with no cut-out parts (background art only)
    cols = 4; rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * 404, rows * 384), '#ddd')
    for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * 404, (i // cols) * 384))
    out = HERE / 'work' / key / 'masks.png'; out.parent.mkdir(parents=True, exist_ok=True); sheet.save(out)
    return out


def main():
    cfg_path = Path(sys.argv[1]); cfg = json.loads(cfg_path.read_text(encoding='utf-8'))
    im, alpha = load(cfg)
    masks = build_masks(cfg, im)
    print('masks:', ', '.join(f'{k} {int(v.sum())}px' for k, v in masks.items()))
    print('mask sheet:', masks_sheet(cfg['key'], im, masks))
    sides = {}
    if cfg.get('base'):
        b = L.base_parts(cfg['base'])
        if b: sides = {p: v[1] for p, v in b['parts'].items()}
    art, vb, anchors, size = build(cfg, masks, im, alpha, sides)
    print(f'image {size // 1024} KB, outlines {sum(len(x) for x in re.findall(r"<clipPath.*?</clipPath>", art)) // 1024} KB, art {len(art) // 1024} KB')
    if '--embed' in sys.argv:
        print('embedded', cfg['key'], L.embed(cfg['key'], art, vb, anchors, cfg.get('credit', '')) // 1024, 'KB')


if __name__ == '__main__':
    main()
