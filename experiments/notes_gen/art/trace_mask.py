"""Trace outlines of colour-selected parts of a rendered art, as polygons in the art's own units (for overlay parts).

    from trace_mask import render, mask_near, split_poly
    img, (vx, vy, k) = render(art_json_path, scale=5)          # img: HxWx3 uint8; unit = (px / k + v)
    m = mask_near(img, '#f0e0ad', 18) & box_mask(...)
    poly = outline(m, (vx, vy, k), tol=0.8)

No OpenCV needed: boundary of the largest 4-connected component by square tracing, then Douglas-Peucker."""
import json, os, re, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage

PW = r'''
import sys
from playwright.sync_api import sync_playwright
svg, out, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"]); pg = b.new_page(viewport={"width": w, "height": h})
    pg.set_content('<body style="margin:0;background:#fff">' + open(svg, encoding="utf-8").read() + '</body>')
    pg.wait_for_timeout(300); pg.screenshot(path=out); b.close()
'''


def render(art_json, scale=5, hide_parts=()):
    a = json.load(open(art_json, encoding='utf-8'))
    vx, vy, vw, vh = a['vb']
    art = a['art'].replace('@@', 'v-').replace('%%', '')
    for p in hide_parts:
        art = re.sub(r'<g data-figpart="%s">.*?</g>' % p, '', art)
    W, H = int(vw * scale), int(vh * scale)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="{vx} {vy} {vw} {vh}" '
           f'width="{W}" height="{H}">{art}</svg>')
    d = tempfile.mkdtemp()
    sp, op = os.path.join(d, 'a.svg'), os.path.join(d, 'a.png')
    open(sp, 'w', encoding='utf-8').write(svg)
    subprocess.run([sys.executable, '-c', PW, sp, op, str(W), str(H)], check=True)
    return np.array(Image.open(op).convert('RGB')), (vx, vy, scale)


def mask_near(img, hexcol, tol=16):
    c = np.array([int(hexcol[i:i + 2], 16) for i in (1, 3, 5)])
    return (np.abs(img.astype(int) - c).max(axis=2) <= tol)


def unit_box_mask(shape, frame, x0, y0, x1, y1):
    vx, vy, k = frame
    m = np.zeros(shape[:2], bool)
    m[max(0, int((y0 - vy) * k)):int((y1 - vy) * k), max(0, int((x0 - vx) * k)):int((x1 - vx) * k)] = True
    return m


def at(frame, x, y):
    vx, vy, k = frame
    return int((y - vy) * k), int((x - vx) * k)


def component(m, frame, x, y):
    lab, n = ndimage.label(m)
    r, c = at(frame, x, y)
    l = lab[r, c]
    if l == 0:      # nearest labelled pixel
        rr, cc = np.nonzero(lab)
        i = np.argmin((rr - r) ** 2 + (cc - c) ** 2); l = lab[rr[i], cc[i]]
    return lab == l


def _boundary(m):
    """clockwise boundary pixels of the single component m (square tracing)"""
    H, W = m.shape
    pad = np.zeros((H + 2, W + 2), bool); pad[1:-1, 1:-1] = m
    rr, cc = np.nonzero(pad)
    start = (rr.min(), cc[rr == rr.min()].min())
    D = [(0, 1), (1, 0), (0, -1), (-1, 0)]       # E S W N
    pts, p, d = [], start, 0
    # Moore-neighbour tracing, 8-connected
    N8 = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]
    back = 6                                      # came from the west of start
    cur = start; first = True; guard = 0
    while guard < 400000:
        guard += 1
        found = False
        for i in range(8):
            k = (back + 1 + i) % 8
            nr, nc = cur[0] + N8[k][0], cur[1] + N8[k][1]
            if pad[nr, nc]:
                back = (k + 4) % 8
                cur = (nr, nc); found = True
                break
        if not found: break
        pts.append(cur)
        if cur == start and len(pts) > 2: break
    return [(r - 1, c - 1) for r, c in pts]


def _dp(pts, tol):
    if len(pts) < 3: return pts
    a, b = np.array(pts[0], float), np.array(pts[-1], float)
    ab = b - a; n = np.hypot(*ab) or 1e-9
    v = np.array(pts[1:-1], float) - a
    d = np.abs(ab[0] * v[:, 1] - ab[1] * v[:, 0]) / n
    i = int(np.argmax(d))
    if d[i] > tol:
        return _dp(pts[:i + 2], tol)[:-1] + _dp(pts[i + 1:], tol)
    return [pts[0], pts[-1]]


def outline(m, frame, tol=0.7, smooth=1):
    """polygon (units) of the largest component of mask m; holes ignored; small gaps closed"""
    lab, n = ndimage.label(m)
    if n == 0: raise ValueError('empty mask')
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    comp = lab == (1 + int(np.argmax(sizes)))
    if smooth: comp = ndimage.binary_closing(comp, iterations=smooth + 1)
    comp = ndimage.binary_fill_holes(comp)
    pts = _boundary(comp)
    vx, vy, k = frame
    ring = [(c, r) for r, c in pts]
    if ring[0] == ring[-1]: ring = ring[:-1]
    h = len(ring) // 2
    poly = _dp(ring[:h + 1], tol * k)[:-1] + _dp(ring[h:] + [ring[0]], tol * k)[:-1]
    return [(round(vx + c / k, 1), round(vy + r / k, 1)) for c, r in poly]


def to_path(poly):
    return 'M' + ' L'.join(f'{x},{y}' for x, y in poly) + ' Z'
