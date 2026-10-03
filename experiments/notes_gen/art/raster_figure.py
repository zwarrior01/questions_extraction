"""A figure from a picture (raster art): the image, plus an invisible outline per part so a label lights its part.

    python experiments/notes_gen/art/raster_figure.py figs/<key>.raster.json [--embed]

The config: {"key", "image" (path), "width" (px the image is stored at), "quality", "credit",
             "parts": {part: [shape, ...]}, "anchors": {part: [[x, y]]}}   (all in the image's own px)
A shape is {"poly": [[x, y], ...]} | {"circle": [cx, cy, r]} | {"ellipse": [cx, cy, rx, ry, angle]} |
{"ring": [[x, y], ...], "w": px} (a band along a closed outline, e.g. a membrane).
Outlines are transparent; CSS (.hot.lit) shows them when their label is lit. Writes work/<key>/review.png."""
import base64, io, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import artlib as L  # noqa: E402
from PIL import Image  # noqa: E402


def shape_svg(s, part):
    a = f'class="hot" data-figpart="%%{part}"'
    if 'poly' in s:
        return f'<path {a} d="M{" L".join(f"{x},{y}" for x, y in s["poly"])} Z"/>'
    if 'circle' in s:
        x, y, r = s['circle']; return f'<circle {a} cx="{x}" cy="{y}" r="{r}"/>'
    if 'ellipse' in s:
        x, y, rx, ry, t = s['ellipse']; return f'<ellipse {a} cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" transform="rotate({t} {x} {y})"/>'
    if 'ring' in s:
        return f'<path class="hot ring" data-figpart="%%{part}" stroke-width="{s.get("w", 14)}" d="M{" L".join(f"{x},{y}" for x, y in s["ring"])} Z"/>'
    raise ValueError(s)


def build(cfg):
    im = Image.open(L.ROOT / cfg['image']).convert('RGB')
    alpha = None
    if cfg.get('transparent_bg', True):
        # the white page round the drawing becomes transparent: flood from the corners over near-white pixels
        from PIL import ImageDraw
        probe = im.copy()
        for c in [(0, 0), (im.width - 1, 0), (0, im.height - 1), (im.width - 1, im.height - 1)]:
            if min(probe.getpixel(c)) > 235: ImageDraw.floodfill(probe, c, (1, 2, 3), thresh=22)
        alpha = Image.eval(Image.eval(probe, lambda v: 255).convert('L'), lambda v: v)
        alpha = Image.frombytes('L', im.size, bytes(0 if px == (1, 2, 3) else 255 for px in probe.getdata()))
        im = im.convert('RGBA'); im.putalpha(alpha)
    W = cfg.get('width') or im.width
    k = W / im.width
    if k != 1: im = im.resize((W, round(im.height * k)), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'WEBP', quality=cfg.get('quality', 78), method=6)
    data = base64.b64encode(buf.getvalue()).decode()
    sc = lambda v: round(v * k, 1)
    # outlines in the stored image's px
    def scale(s):
        s = json.loads(json.dumps(s))
        for key in ('poly', 'ring'):
            if key in s: s[key] = [[sc(x), sc(y)] for x, y in s[key]]
        if 'circle' in s: s['circle'] = [sc(v) for v in s['circle']]
        if 'ellipse' in s: s['ellipse'] = [sc(v) for v in s['ellipse'][:4]] + [s['ellipse'][4]]
        if 'w' in s: s['w'] = sc(s['w'])
        return s
    hot = ''.join(shape_svg(scale(s), p) for p, ss in cfg['parts'].items() for s in ss)
    art = (f'<image href="data:image/webp;base64,{data}" x="0" y="0" width="{im.width}" height="{im.height}"/>'
           f'<g fill="#ffc107" fill-opacity="0" stroke="#f59e0b" stroke-opacity="0" stroke-width="3">{hot}</g>')
    anchors = {p: [[sc(x), sc(y)] for x, y in v] for p, v in cfg['anchors'].items()}
    return art, [0, 0, im.width, im.height], anchors, len(buf.getvalue())


def review(key, art, vb, parts):
    W = L.HERE / 'work' / key; W.mkdir(parents=True, exist_ok=True)
    tiles = ''.join(
        f'<div class="t"><b>{p}</b><svg id="t{n}" viewBox="{" ".join(map(str, vb))}"><style>#t{n} [data-figpart="{p}"]{{fill-opacity:.45;stroke-opacity:1}}</style>'
        f'{art.replace("%%", "")}</svg></div>' for n, p in enumerate(parts))
    html = ('<!doctype html><html><head><style>body{margin:0;font:bold 14px sans-serif}.t{display:inline-block;width:300px;margin:2px;border:1px solid #bbb}'
            '.t b{display:block;background:#eee;padding:2px}.t svg{width:300px;display:block}</style></head><body>' + tiles + '</body></html>')
    rows = (len(parts) + 3) // 4
    return L.screenshot(html, W / 'review.png', 4 * 306, rows * (300 * vb[3] // vb[2] + 26) + 10)


def main():
    cfg_path = Path(sys.argv[1]); cfg = json.loads(cfg_path.read_text(encoding='utf-8'))
    art, vb, anchors, size = build(cfg)
    print(f'image {size // 1024} KB; parts {len(cfg["parts"])}; review:', review(cfg['key'], art, vb, list(cfg['parts'])))
    if '--embed' in sys.argv:
        print('embedded', cfg['key'], L.embed(cfg['key'], art, vb, anchors, cfg.get('credit', '')) // 1024, 'KB')


if __name__ == '__main__':
    main()
