"""
GPT-5.6 Luna, ONE page per call (the page as an image): exact transcription + a box for every figure, then the
figures are cropped by code and checked for ink touching the crop edge (= probably cut off).
Answers are cached in out/luna/; crops go to out/luna/figs/.

python experiments/terra_extract/luna.py gravitation
"""
import base64
import io
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run import CHAPTERS, OUT, ROOT  # noqa: E402

MODEL = "gpt-5.6-luna"
LDIR = os.path.join(OUT, "luna")
FIGS = os.path.join(LDIR, "figs")
SCALE = 2          # render scale; the boxes are mapped onto this image
PAD = 6            # px added around each box before cropping
EDGE_INK = 0.04    # share of dark pixels on a crop edge above which the figure is probably cut off

PROMPT = """This image is page {n} of an NCERT textbook chapter. Transcribe it EXACTLY, word for word, in reading order
(left column fully, then right column). This is a transcription, NOT a summary: do not shorten, skip, reword,
correct, merge or add anything. Every sentence, example, boxed note, table row, caption and exercise on the page
must appear. Keep every step of every derivation exactly as printed, even if it looks repetitive or wrong.
Rules for "text":
- Numbered headings as "## 7.3 TITLE", sub-headings "### 7.3.1 Title"; SUMMARY, POINTS TO PONDER, EXERCISES as "## ...".
- Every mathematical expression in LaTeX between $...$; display equations between $$...$$ followed by the printed
  equation number if there is one, e.g. $$F = G\\frac{{m_1 m_2}}{{r^2}}$$ (7.5). Keep primes, hats, subscripts,
  powers and signs exactly as printed. Bold vector letters as \\mathbf{{r}}.
- Figures: a line [Figure 7.1: caption text] where the caption is printed. Do NOT transcribe text written inside a
  figure (labels).
- Tables as markdown tables, every row.
- Skip only the running header/footer (chapter name, page number, "Reprint 2026-27").
Rules for "figures": every figure / diagram / photo / graph on the page (not tables, not boxes of text). "box" is the
tight rectangle around the WHOLE drawing including its labels, arrows and axis text, but NOT the caption, as
[x0, y0, x1, y1] in a 0-1000 scale of this image (x from the left edge, y from the top edge).
Return only JSON: {{"text": "...", "figures": [{{"label": "Fig. 7.5", "box": [x0, y0, x1, y1]}}]}}"""


def render(pdf_path, n_pages):
    import pypdfium2 as pdfium
    doc, out = pdfium.PdfDocument(pdf_path), {}
    for n in range(1, n_pages + 1):
        out[n] = doc[n - 1].render(scale=SCALE).to_pil().convert("RGB")
    return out


def luna_page(ch, n, img):
    path = os.path.join(LDIR, f"{ch['key']}_p{n:02d}.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    from backend.services.chunk_verification import _parse_json
    from backend.services.llm_providers import get_chat_client
    buf = io.BytesIO()
    img.save(buf, "PNG")
    t0 = time.perf_counter()
    resp = get_chat_client("openai").chat.completions.create(
        model=MODEL, reasoning_effort="low", max_completion_tokens=16000, response_format={"type": "json_object"},
        messages=[{"role": "user", "content": [
            {"type": "image_url", "image_url": {"url": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(),
                                                "detail": "high"}},
            {"type": "text", "text": PROMPT.format(n=n)}]}])
    body = _parse_json(resp.choices[0].message.content or "") or {}
    rec = {"page": n, "text": body.get("text") or "", "figures": body.get("figures") or [],
           "finish": resp.choices[0].finish_reason, "seconds": round(time.perf_counter() - t0, 1),
           "usage": {"prompt": resp.usage.prompt_tokens, "completion": resp.usage.completion_tokens}}
    os.makedirs(LDIR, exist_ok=True)
    json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rec


def crop_figures(ch, n, img, figures):
    """Crop each box; report ink touching each edge of the crop (a cut-off drawing has ink on its border)."""
    os.makedirs(FIGS, exist_ok=True)
    W, H = img.size
    gray = img.convert("L")
    out = []
    for k, f in enumerate(figures):
        try:
            x0, y0, x1, y1 = [float(v) for v in f["box"]]
        except Exception:
            out.append({"label": f.get("label"), "error": "bad box"})
            continue
        box = (max(0, int(x0 / 1000 * W) - PAD), max(0, int(y0 / 1000 * H) - PAD),
               min(W, int(x1 / 1000 * W) + PAD), min(H, int(y1 / 1000 * H) + PAD))
        if box[2] - box[0] < 20 or box[3] - box[1] < 20:
            out.append({"label": f.get("label"), "error": "box too small", "box": box})
            continue
        name = f"{ch['key']}_p{n:02d}_{k + 1}_{str(f.get('label') or 'fig').replace(' ', '').replace('.', '_')}.png"
        img.crop(box).save(os.path.join(FIGS, name))
        g = gray.crop(box)
        w, h = g.size
        px = g.load()
        edges = {"top": [px[x, 0] for x in range(w)], "bottom": [px[x, h - 1] for x in range(w)],
                 "left": [px[0, y] for y in range(h)], "right": [px[w - 1, y] for y in range(h)]}
        ink = {e: round(sum(v < 160 for v in vals) / len(vals), 3) for e, vals in edges.items()}
        out.append({"label": f.get("label"), "file": name, "box_px": box,
                    "edges_with_ink": [e for e, r in ink.items() if r > EDGE_INK], "edge_ink": ink})
    return out


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, "backend", ".env"))
    ch = next(c for c in CHAPTERS if c["key"] == (sys.argv[1] if len(sys.argv) > 1 else "gravitation"))
    pdf_path = os.path.join(ROOT, "backend", "data", ch["pdf"] + ".pdf")
    import pypdfium2 as pdfium
    imgs = render(pdf_path, len(pdfium.PdfDocument(pdf_path)))
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as pool:
        recs = list(pool.map(lambda n: luna_page(ch, n, imgs[n]), sorted(imgs)))
    crops = []
    for r in recs:
        crops += [{"page": r["page"], **c} for c in crop_figures(ch, r["page"], imgs[r["page"]], r["figures"])]
    json.dump(crops, open(os.path.join(LDIR, f"{ch['key']}_figures.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    pin, pout = sum(r["usage"]["prompt"] for r in recs), sum(r["usage"]["completion"] for r in recs)
    print(f"pages {len(recs)}  empty {[r['page'] for r in recs if len(r['text']) < 200]}  finish {set(r['finish'] for r in recs)}")
    print(f"tokens in {pin} out {pout}  (~${pin / 1e6 * 0.10 + pout / 1e6 * 0.50:.4f} at Luna $0.10/$0.50 per M)")
    print(f"figures {len(crops)}  errors {[c for c in crops if c.get('error')]}")
    for c in crops:
        if not c.get("error"):
            print(f"  p{c['page']:02d} {c['label']:<12} edges with ink: {c['edges_with_ink'] or '-'}")
