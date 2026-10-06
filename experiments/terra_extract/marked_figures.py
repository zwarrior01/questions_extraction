"""
Crops the figures Terra listed in a marked run (out/marked/<key>_pNN.json) with the same generous crop as
terra_page.py, and writes out/terra1/<key>_figures.json + crops, so store_figures.py stores them unchanged.
Also writes a contact sheet per 12 figures for checking by eye. No model calls.

python experiments/terra_extract/marked_figures.py rotation
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run import CHAPTERS, OUT, ROOT  # noqa: E402
from terra_page import FIGS, SCALE, TDIR, crop, label_key, sections_by_page  # noqa: E402

if __name__ == "__main__":
    ch = next(c for c in CHAPTERS if c["key"] == sys.argv[1])
    recs = [json.load(open(os.path.join(OUT, "marked", f), encoding="utf-8"))
            for f in sorted(os.listdir(os.path.join(OUT, "marked"))) if re.fullmatch(rf"{ch['key']}_p\d+\.json", f)]
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(os.path.join(ROOT, "backend", "data", ch["pdf"] + ".pdf"))
    at_fig = sections_by_page(recs)
    figures = []
    for r in recs:
        if not r["figures"]:
            continue
        img = doc[r["page"] - 1].render(scale=SCALE).to_pil().convert("RGB")
        for k, f in enumerate(r["figures"], 1):
            c = crop(ch, r["page"], img, f, k)
            key = re.sub(r"\s", "", label_key(f.get("label"))).lower().replace("fig.", "")
            if not label_key(f.get("label")):   # a drawing with no "Fig." number (e.g. inside an activity box)
                f["label"] = f"Unnumbered figure p{r['page']}" + (f" ({k})" if len(r["figures"]) > 1 else "")
                at_fig[(r["page"], key)] = r["_section_end"]
            figures.append({"page": r["page"], "label": label_key(f.get("label")),
                            "caption": "" if label_key(f.get("caption")) == label_key(f.get("label")) else f.get("caption"),
                            "inner_labels": f.get("inner_labels") or [], "box": f.get("box"),
                            "section_number": at_fig.get((r["page"], key)), **c})
    labels = [f["label"] for f in figures]
    dupes = sorted({l for l in labels if labels.count(l) > 1})
    json.dump(figures, open(os.path.join(TDIR, f"{ch['key']}_figures.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from PIL import Image, ImageDraw
    ok = [f for f in figures if f.get("file")]
    for s in range(0, len(ok), 12):
        tiles = []
        for f in ok[s:s + 12]:
            im = Image.open(os.path.join(FIGS, ch["key"], f["file"]))
            im.thumbnail((430, 430))
            t = Image.new("RGB", (440, 460), "white")
            t.paste(im, (5, 25))
            d = ImageDraw.Draw(t)
            d.rectangle([4, 24, 5 + im.width, 25 + im.height], outline="red")
            d.text((5, 5), f"p{f['page']} {f['label']}", fill="black")
            tiles.append(t)
        sheet = Image.new("RGB", (440 * 4, 460 * ((len(tiles) + 3) // 4)), "white")
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % 4) * 440, (i // 4) * 460))
        sheet.save(os.path.join(TDIR, f"{ch['key']}_sheet{s // 12 + 1}.png"))
    print(f"figures {len(figures)}  cropped {len(ok)}  errors {[(f['page'], f['label'], f.get('error')) for f in figures if f.get('error')]}  "
          f"duplicate labels {dupes}  sheets {(len(ok) + 11) // 12}")
    for f in figures:
        print(f"  p{f['page']:02d} {str(f['label']):<16} sec {f['section_number']}  labels {len(f['inner_labels'])}")
