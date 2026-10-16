"""Crop a figure from a rendered page: python crop_figure.py <page.png> x0 y0 x1 y1 <out.png>

Always look at the result: agents' boxes are approximate.
"""
import sys
from PIL import Image

src, x0, y0, x1, y1, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
Image.open(src).crop((x0, y0, x1, y1)).save(out)
print(out)
