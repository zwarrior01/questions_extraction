import sys
from PIL import Image, ImageDraw
# grid.py in out scale step [x0 y0 x1 y1]
src, out, sc, step = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
im = Image.open(src).convert('RGB')
box = list(map(int, sys.argv[5:9])) if len(sys.argv) > 5 else [0, 0, im.width, im.height]
im = im.crop(box); x0, y0 = box[:2]
im = im.resize((round(im.width*sc), round(im.height*sc)))
d = ImageDraw.Draw(im)
for v in range((x0//step)*step, box[2]+1, step):
    if v < x0: continue
    X = (v-x0)*sc; major = v % (step*2) == 0
    d.line([(X,0),(X,im.height)], fill=(255,0,0) if major else (255,170,170), width=1)
    if major: d.text((X+2,2), str(v), fill=(200,0,0))
for v in range((y0//step)*step, box[3]+1, step):
    if v < y0: continue
    Y = (v-y0)*sc; major = v % (step*2) == 0
    d.line([(0,Y),(im.width,Y)], fill=(0,0,255) if major else (170,170,255), width=1)
    if major: d.text((2,Y+2), str(v), fill=(0,0,200))
im.save(out)
