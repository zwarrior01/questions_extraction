"""Crop each question of one subject from an NTA JEE Main shift PDF and attach the official key.

    python jm_crops.py <shift.pdf> <keys.json>[,<keys2.json>...] <shift-code> <out-dir> [--first 26 --last 50]

NTA papers are images with a text layer that holds only the headers ("Question Number : n Question Id : ...")
and the option IDs. The crop runs from a question's header to the next header (stitched across a page break).
Physics is Q26-Q50 in the 2026 papers (Maths 1-25, Chemistry 51-75); check the order for other years.
Writes <out-dir>/<shift-code>_qNN.png and <out-dir>/<shift-code>.json with question ID, option IDs in printed
order, the raw key, and key_option_index (0-based position of the correct option as printed).
"""
import json, os, re, sys
import pypdfium2 as p
from PIL import Image

pdf, keyfiles, shift, outdir = sys.argv[1:5]
a = sys.argv
first = int(a[a.index("--first") + 1]) if "--first" in a else 26
last = int(a[a.index("--last") + 1]) if "--last" in a else 50
keys = {}
for f in keyfiles.split(","):
    keys.update(json.load(open(f)))
os.makedirs(outdir, exist_ok=True)
d = p.PdfDocument(pdf)
SCALE = 2.0
HEAD = re.compile(r"Question Number : (\d+) Question Id : (\d+) Question Type : (\w+)")
heads = []
for i in range(len(d)):
    tp = d[i].get_textpage(); H = d[i].get_size()[1]
    for m in HEAD.finditer(tp.get_text_range()):
        heads.append((i, H - tp.get_charbox(m.start())[3], int(m.group(1)), m.group(2), m.group(3)))
alltxt = "\n".join(d[i].get_textpage().get_text_range() for i in range(len(d)))
items = []
for k, (pi, ytop, qno, qid, qtype) in enumerate(heads):
    if not first <= qno <= last:
        continue
    nxt = heads[k + 1] if k + 1 < len(heads) else (len(d) - 1, d[len(d) - 1].get_size()[1], None, None, None)
    seg = alltxt.split(f"Question Id : {qid}", 1)[1]
    seg = re.split(r"Question Number : \d+ Question Id", seg, 1)[0]   # the header itself says "Display Question Number :"
    opt_ids = re.findall(r"(\d{7,})\.\s", seg)
    parts = []
    for pj in range(pi, nxt[0] + 1):
        Hh = d[pj].get_size()[1]
        y0 = ytop - 4 if pj == pi else 30
        y1 = (nxt[1] - 4) if pj == nxt[0] else Hh - 30
        if y1 - y0 < 15:
            continue
        img = d[pj].render(scale=SCALE).to_pil()
        parts.append(img.crop((0, int(y0 * SCALE), img.width, int(y1 * SCALE))))
    canvas = Image.new("RGB", (max(x.width for x in parts), sum(x.height for x in parts)), "white")
    y = 0
    for x in parts:
        canvas.paste(x, (0, y)); y += x.height
    name = f"{shift}_q{qno:02d}.png"
    canvas.save(os.path.join(outdir, name))
    key = keys.get(qid)
    items.append({"shift": shift, "qno": qno, "qid": qid, "type": qtype, "option_ids": opt_ids, "key_raw": key,
                  "key_option_index": opt_ids.index(key) if key in opt_ids else None, "image": name})
json.dump(items, open(os.path.join(outdir, f"{shift}.json"), "w"), indent=1)
missing = [x["qno"] for x in items if x["key_raw"] is None or (x["type"] == "MCQ" and x["key_option_index"] is None)]
print(shift, len(items), "questions; key missing or dropped:", missing)
