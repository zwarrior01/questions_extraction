"""
Terra, ONE page per call: the 1-page PDF (keeps its text layer) + the page image (so figure boxes are in image
coordinates). Returns the exact transcription and every figure with label, caption, box and the labels written
inside the drawing. Code gates every page (length vs the PDF text layer, refusals) and retries; figures are cropped
with a generous margin for the SVG pipeline. Cached in out/terra1/; crops in out/terra1/figs/.

python experiments/terra_extract/terra_page.py gravitation
"""
import base64
import io
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run import CHAPTERS, OUT, ROOT, _sub_pdf  # noqa: E402

MODEL = "gpt-5.6-terra"
TDIR = os.path.join(OUT, "terra1")
FIGS = os.path.join(TDIR, "figs")
SCALE = 2
MARGIN = 0.05          # crop margin on every side, share of the page width (generous: these are SVG references)
MIN_RATIO = 0.85       # a page shorter than this share of its PDF text layer is cut off / skipped a column
TRIES = 3
REFUSAL = re.compile(r"(?i)\b(sorry|i can.?t|i cannot|unable to) (provide|transcribe|help)")

PROMPT = """The attached PDF is page {n} of an NCERT textbook chapter; the image is the same page.
1. Transcribe the page EXACTLY, word for word, in reading order (left column fully, then right column). This is a
transcription, NOT a summary: do not shorten, skip, reword, correct, merge or add anything. Every sentence, example,
boxed note, table row, caption and exercise must appear, and every step of every derivation exactly as printed.
- Before the text write the line <<<PAGE {n}>>>.
- Numbered headings as "## 7.3 TITLE", sub-headings "### 7.3.1 Title"; SUMMARY, POINTS TO PONDER, EXERCISES as "## ...".
- All mathematics in LaTeX between $...$; display equations between $$...$$ followed by the printed equation number,
  e.g. $$F = G\\frac{{m_1 m_2}}{{r^2}}$$ (7.5). Keep primes, hats, subscripts, powers and signs exactly as printed.
  Bold vector letters as \\mathbf{{r}}.
- Figures: a line [Figure 7.1: caption text] where the caption is printed. Do not transcribe labels inside figures here.
- Tables as markdown tables, every row. Skip only the running header/footer (chapter name, page number, "Reprint 2026-27").
2. After the transcription write the line <<<FIGURES>>> and then a JSON list of every figure / diagram / photo / graph
on the page (not tables, not text boxes):
[{{"label": "Fig. 7.5", "caption": "caption text without the label", "box": [x0, y0, x1, y1],
   "inner_labels": ["every piece of text written inside the drawing, e.g. S", "Sun", "ΔA", "P′"]}}]
"box" encloses the WHOLE drawing with ALL its labels, arrows and axis text (be generous rather than tight), but not
the caption, as a 0-1000 scale of the image (x from the left edge, y from the top edge). Write [] if there is none."""


def page_len(s):
    return len(re.sub(r"\s|\$|<<<PAGE \d+>>>", "", s or ""))


def parse(raw):
    text, _, figs = (raw or "").partition("<<<FIGURES>>>")
    try:
        m = re.search(r"\[.*\]", figs, flags=re.S)
        figures = json.loads(m.group(0)) if m else []
    except Exception:
        figures = None   # unreadable figure list: a gate problem
    return text.strip(), figures


def gate(text, figures, ref_len):
    problems = []
    if REFUSAL.search(text[-400:] if len(text) > 400 else text):
        problems.append("refused")
    if ref_len > 400 and page_len(text) < MIN_RATIO * ref_len:
        problems.append(f"short ({page_len(text)}/{ref_len} chars)")
    if figures is None:
        problems.append("figure list is not valid JSON")
    return problems


def terra_page(ch, n, pdf_b64, png_b64, ref_len):
    path = os.path.join(TDIR, f"{ch['key']}_p{n:02d}.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    from backend.services.llm_providers import get_chat_client
    client, log, best = get_chat_client("openai"), [], None
    t0 = time.perf_counter()
    for attempt in range(TRIES):
        resp = client.chat.completions.create(
            model=MODEL, reasoning_effort="low", max_completion_tokens=16000,
            messages=[{"role": "user", "content": [
                {"type": "file", "file": {"filename": f"{ch['key']}_p{n}.pdf", "file_data": "data:application/pdf;base64," + pdf_b64}},
                {"type": "image_url", "image_url": {"url": "data:image/png;base64," + png_b64, "detail": "high"}},
                {"type": "text", "text": PROMPT.format(n=n)}]}])
        text, figures = parse(resp.choices[0].message.content)
        problems = gate(text, figures, ref_len)
        log.append({"attempt": attempt + 1, "problems": problems, "prompt": resp.usage.prompt_tokens,
                    "completion": resp.usage.completion_tokens, "chars": page_len(text)})
        if best is None or (not problems and best["problems"]) or page_len(text) > page_len(best["text"]):
            best = {"text": text, "figures": figures or [], "problems": problems}
        if not problems:
            break
    rec = {"page": n, **best, "ref_len": ref_len, "log": log, "seconds": round(time.perf_counter() - t0, 1)}
    os.makedirs(TDIR, exist_ok=True)
    json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rec


def sections_by_page(recs):
    """Section in force at the start of every page and at each figure caption (headings carried across pages)."""
    current, ended, at_fig = None, False, {}
    for r in sorted(recs, key=lambda r: r["page"]):
        for line in r["text"].splitlines():
            h = re.match(r"##\s+\**\s*(\d{1,2}\.\d{1,2})(?![.\d])", line)   # "## 6.10 ..." or "## **6.10 ...**"
            if h and not ended:   # after SUMMARY/EXERCISES "## 7.2 ..." is an exercise number, not a section
                current = h.group(1)
            elif re.match(r"##\s+\**\s*(SUMMARY|POINTS TO PONDER|EXERCISES)", line, flags=re.I):
                current, ended = None, True
            f = re.match(r"\[Figure\s+([^\]:]+)", line)
            if f:
                at_fig[(r["page"], re.sub(r"\s", "", f.group(1)).lower())] = current
        r["_section_end"] = current
    return at_fig


def crop(ch, n, img, fig, k):
    W, H = img.size
    try:
        x0, y0, x1, y1 = [float(v) for v in fig["box"]]
    except Exception:
        return {"error": "bad box"}
    m = int(MARGIN * W)
    px = [max(0, int(x0 / 1000 * W) - m), max(0, int(y0 / 1000 * H) - m), min(W, int(x1 / 1000 * W) + m), min(H, int(y1 / 1000 * H) + m)]
    if px[2] - px[0] < 40 or px[3] - px[1] < 40:
        return {"error": "box too small", "px": px}
    px, widened = widen(img, px)
    label = str(fig.get("label") or f"fig{k}")
    name = f"p{n:02d}_{re.sub(r'[^A-Za-z0-9]+', '_', label).strip('_')}.png"
    os.makedirs(os.path.join(FIGS, ch["key"]), exist_ok=True)
    img.crop(px).save(os.path.join(FIGS, ch["key"], name))
    return {"file": name, "px": px, "page_px": [W, H], "widened": widened}


def label_key(label):
    """'Fig. 7.8(a)' / 'Fig 7.8 (a)' -> 'Fig. 7.8 (a)': one spelling, so textbook_chunks.figures can join on it."""
    m = re.match(r"(?i)\s*fig(?:ure)?\.?\s*(\d+\.\d+)\s*(\([a-z]\))?", str(label or ""))
    return f"Fig. {m.group(1)}" + (f" {m.group(2).lower()}" if m.group(2) else "") if m else str(label or "").strip()


def widen(img, px, step=0.01, most=0.08, ink=200, share=0.01):
    """Grow each side while drawing/label ink still touches it (a label cut by the edge), up to `most` of the page
    width. Body text next to the figure also triggers this; extra margin is harmless for an SVG reference."""
    W, H = img.size
    g = img.convert("L")
    px, grown = list(px), {}
    for side in ("left", "top", "right", "bottom"):
        for _ in range(int(most / step)):
            x0, y0, x1, y1 = px
            line = g.crop((x0, y0, x0 + 1, y1) if side == "left" else (x1 - 1, y0, x1, y1) if side == "right"
                          else (x0, y0, x1, y0 + 1) if side == "top" else (x0, y1 - 1, x1, y1))
            vals = list(line.getdata())
            if sum(v < ink for v in vals) / max(1, len(vals)) <= share:
                break
            d = int(step * W)
            if side == "left" and x0 > 0: px[0] = max(0, x0 - d)
            elif side == "right" and x1 < W: px[2] = min(W, x1 + d)
            elif side == "top" and y0 > 0: px[1] = max(0, y0 - d)
            elif side == "bottom" and y1 < H: px[3] = min(H, y1 + d)
            else:
                break
            grown[side] = grown.get(side, 0) + 1
    return px, grown


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, "backend", ".env"))
    ch = next(c for c in CHAPTERS if c["key"] == (sys.argv[1] if len(sys.argv) > 1 else "gravitation"))
    pdf_path = os.path.join(ROOT, "backend", "data", ch["pdf"] + ".pdf")
    from backend.services.chapter_sources import load_pdf_pages
    raw = load_pdf_pages(pdf_path)
    import pypdfium2 as pdfium
    doc = pdfium.PdfDocument(pdf_path)
    imgs, pdfs, pngs = {}, {}, {}
    for n in range(1, len(doc) + 1):   # all pdfium work first: it is not thread-safe
        imgs[n] = doc[n - 1].render(scale=SCALE).to_pil().convert("RGB")
        buf = io.BytesIO()
        imgs[n].save(buf, "PNG")
        pngs[n] = base64.b64encode(buf.getvalue()).decode()
        pdfs[n] = base64.b64encode(_sub_pdf(pdf_path, n, n)).decode()
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as pool:
        recs = list(pool.map(lambda n: terra_page(ch, n, pdfs[n], pngs[n], page_len(raw[n - 1])), sorted(imgs)))
    at_fig = sections_by_page(recs)
    figures = []
    for r in recs:
        for k, f in enumerate(r["figures"], 1):
            c = crop(ch, r["page"], imgs[r["page"]], f, k)
            key = re.sub(r"\s", "", label_key(f.get("label"))).lower().replace("fig.", "")
            figures.append({"page": r["page"], "label": label_key(f.get("label")), "caption": "" if label_key(f.get("caption")) == label_key(f.get("label")) else f.get("caption"),
                            "inner_labels": f.get("inner_labels") or [], "box": f.get("box"),
                            "section_number": at_fig.get((r["page"], key)), **c})
    json.dump(figures, open(os.path.join(TDIR, f"{ch['key']}_figures.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    pin = sum(l["prompt"] for r in recs for l in r["log"])
    pout = sum(l["completion"] for r in recs for l in r["log"])
    print(f"pages {len(recs)}  tokens in {pin} out {pout} total {pin + pout}")
    print("retried:", {r["page"]: [l["problems"] for l in r["log"]] for r in recs if len(r["log"]) > 1})
    print("still failing:", {r["page"]: r["problems"] for r in recs if r["problems"]})
    for f in figures:
        print(f"  p{f['page']:02d} {str(f['label']):<14} sec {f['section_number']}  labels {len(f['inner_labels'])}  {f.get('error') or f['file']}")
