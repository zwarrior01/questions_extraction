import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
from PIL import Image
import raster_figure as R
# mz.py cfg out "part:x0,y0,x1,y1" ...   zoomed overlays (mask tinted, rest faded), tiles side by side
cfg = json.loads(Path(sys.argv[1]).read_text()); im, _ = R.load(cfg); M = R.build_masks(cfg, im)
tiles = []
for spec in sys.argv[3:]:
    part, box = spec.split(':'); box = list(map(int, box.split(',')))
    a = np.asarray(im).copy(); m = M[part]; a[~m] = (a[~m] * 0.25 + 190).astype(np.uint8)
    t = Image.fromarray(a).crop(box); s = 380 / max(t.size); tiles.append(t.resize((round(t.width * s), round(t.height * s))))
W = sum(t.width for t in tiles) + 6 * len(tiles); H = max(t.height for t in tiles)
o = Image.new('RGB', (W, H), 'black'); x = 0
for t in tiles: o.paste(t, (x, 0)); x += t.width + 6
o.save(sys.argv[2])
