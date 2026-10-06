"""
Blind page-by-page judge: Muse looks at the printed page image and grades two transcripts of it, shuffled as A/B:
Terra (batched, out/<key>.terrab.json) and the current pipeline (stored textbook_chunks: pdfium text + Muse repairs,
with each chunk's checked `formulas`). Answers are cached per page in out/judge/.

python experiments/terra_extract/judge.py all        # judge every page, then print the tally
python experiments/terra_extract/judge.py --tally    # tally only (free)
"""
import base64
import io
import json
import os
import random
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from run import CHAPTERS, OUT, ROOT, page_texts, stored_chunks  # noqa: E402

JUDGE = "muse-spark-1.3-contributor"
JDIR = os.path.join(OUT, "judge")

PROMPT = """You are checking two transcripts of the printed textbook page in the image. Judge ONLY against the image.

Transcript A and Transcript B may include extra text from the previous or next page (ignore that) and may repeat
some sentences (ignore that). Transcript B may end with "Formulas:" lines: clean versions of formulas in its text; a
formula counts as correct in B if either its text or its Formulas lines give it correctly.

Ignore: running headers/footers and page numbers, text written inside figures (labels), line breaks, hyphenation,
bold/italic, and notation style (LaTeX vs plain text, \\vec{r} vs \\mathbf{r} vs r for a bold vector are all fine).
Where the printed page itself has an obvious typesetting glitch, accept either the printed or the clearly intended form.

1. EQUATIONS: list EVERY display equation on the page and every inline formula that contains "=" or a fraction.
   For each, grade A and B: "correct" (a student reading it gets exactly the printed formula: every symbol,
   subscript, power, sign and fraction structure), "wrong" (readable but some symbol/subscript/power/sign/structure
   differs or is lost - say what), or "missing" (absent).
2. TEXT: sentences or list items of the page body (including figure captions, tables, boxed text, examples,
   exercises) that a transcript is missing entirely, and places where its words differ from the page in a way that
   changes or loses meaning (not formatting). Quote briefly.

Return only JSON:
{"equations": [{"printed": "<LaTeX as printed>", "label": "(7.10) or null",
                "A": "correct|wrong|missing", "A_note": "", "B": "correct|wrong|missing", "B_note": ""}],
 "A_missing_text": ["..."], "B_missing_text": ["..."],
 "A_wrong_text": [{"printed": "...", "transcript": "..."}], "B_wrong_text": [{"printed": "...", "transcript": "..."}]}

TRANSCRIPT A:
<<<A>>>

TRANSCRIPT B:
<<<B>>>"""


def page_image(pdf_path, n):
    import pypdfium2 as pdfium
    img = pdfium.PdfDocument(pdf_path)[n - 1].render(scale=2).to_pil().convert("RGB")
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def terra_page(pages, n):
    """Terra's page n with a little of the neighbouring pages (a sentence may cross the page break)."""
    return (pages.get(n - 1, "")[-300:] + "\n" + pages.get(n, "") + "\n" + pages.get(n + 1, "")[:300]).strip()


def old_page(rows, n):
    parts = []
    for r in rows:
        # stored page numbers drift (mostly one page early), so take the neighbouring pages too
        if int(r["page_start"]) - 1 <= n <= int(r.get("page_end") or r["page_start"]) + 1:
            parts.append(r["chunk_text"])
            if r.get("formulas"):
                parts.append("Formulas: " + "; ".join(f["latex"] for f in r["formulas"]))
    return "\n\n".join(parts)


def judge_page(ch, n, terra_pages, rows, img):
    path = os.path.join(JDIR, f"{ch['key']}_p{n:02d}.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    from backend.services.chunk_verification import _parse_json
    from backend.services.llm_providers import get_chat_client
    terra_is_a = random.Random(f"{ch['key']}{n}").random() < 0.5
    t, o = terra_page(terra_pages, n), old_page(rows, n)
    a, b = (t, o) if terra_is_a else (o, t)
    t0 = time.perf_counter()
    for attempt in range(3):
        try:
            resp = get_chat_client("meta").chat.completions.create(
                model=JUDGE, reasoning_effort="medium", temperature=0,
                messages=[{"role": "user", "content": [
                    {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + img}},
                    {"type": "text", "text": PROMPT.replace("<<<A>>>", a or "(empty)").replace("<<<B>>>", b or "(empty)")}]}])
            body = _parse_json(resp.choices[0].message.content or "")
            if body:
                break
        except Exception as e:
            body, err = None, str(e)[:200]
    if not body:
        return {"error": "no JSON from the judge"}
    # un-blind: rename A/B to terra/old
    m = {"A": "terra" if terra_is_a else "old", "B": "old" if terra_is_a else "terra"}
    out = {"chapter": ch["key"], "page": n, "terra_was": "A" if terra_is_a else "B", "seconds": round(time.perf_counter() - t0, 1),
           "usage": {"prompt": resp.usage.prompt_tokens, "completion": resp.usage.completion_tokens},
           "equations": [{"printed": e.get("printed"), "label": e.get("label"),
                          m["A"]: e.get("A"), m["A"] + "_note": e.get("A_note"), m["B"]: e.get("B"), m["B"] + "_note": e.get("B_note")}
                         for e in body.get("equations") or [] if isinstance(e, dict)]}
    for side in "AB":
        out[m[side] + "_missing_text"] = body.get(f"{side}_missing_text") or []
        out[m[side] + "_wrong_text"] = body.get(f"{side}_wrong_text") or []
    os.makedirs(JDIR, exist_ok=True)
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out


def run_chapter(ch, pool):
    pdf_path = os.path.join(ROOT, "backend", "data", ch["pdf"] + ".pdf")
    terra_pages = page_texts(json.load(open(os.path.join(OUT, f"{ch['key']}.terrab.json"), encoding="utf-8"))["text"])
    rows = stored_chunks(ch)
    import pypdfium2 as pdfium
    n_pages = len(pdfium.PdfDocument(pdf_path))
    imgs = {n: page_image(pdf_path, n) for n in range(1, n_pages + 1)}   # render first: pdfium is not thread-safe
    return list(pool.map(lambda n: judge_page(ch, n, terra_pages, rows, imgs[n]), range(1, n_pages + 1)))


def tally():
    rows = []
    for f in sorted(os.listdir(JDIR)):
        rows.append(json.load(open(os.path.join(JDIR, f), encoding="utf-8")))
    by = {}
    for r in rows:
        if r.get("error"):
            continue
        c = by.setdefault(r["chapter"], {"pages": 0, "eq": 0, "terra": {}, "old": {}, "terra_missing_text": 0, "old_missing_text": 0,
                                         "terra_wrong_text": 0, "old_wrong_text": 0, "usd": 0.0})
        c["pages"] += 1
        c["usd"] += r["usage"]["prompt"] / 1e6 * 0.10 + r["usage"]["completion"] / 1e6 * 0.20
        for e in r["equations"]:
            c["eq"] += 1
            for side in ("terra", "old"):
                v = (e.get(side) or "?").lower()
                c[side][v] = c[side].get(v, 0) + 1
        for side in ("terra", "old"):
            c[side + "_missing_text"] += len(r.get(side + "_missing_text") or [])
            c[side + "_wrong_text"] += len(r.get(side + "_wrong_text") or [])
    total = {}
    for k, c in by.items():
        print(f"{k:15s} pages {c['pages']:3d}  equations {c['eq']:4d}  TERRA {c['terra']}  OLD {c['old']}  "
              f"missing text T/O {c['terra_missing_text']}/{c['old_missing_text']}  wrong text T/O {c['terra_wrong_text']}/{c['old_wrong_text']}  ${c['usd']:.3f}")
        for key in ("pages", "eq", "terra_missing_text", "old_missing_text", "terra_wrong_text", "old_wrong_text", "usd"):
            total[key] = total.get(key, 0) + c[key]
        for side in ("terra", "old"):
            for v, n in c[side].items():
                total.setdefault(side, {})[v] = total.get(side, {}).get(v, 0) + n
    print("TOTAL", json.dumps(total))


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, "backend", ".env"))
    if "--tally" not in sys.argv:
        keys = [a for a in sys.argv[1:] if not a.startswith("--")] or ["gravitation"]
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(8) as pool:
            for ch in [c for c in CHAPTERS if c["key"] in keys or "all" in keys]:
                res = run_chapter(ch, pool)
                print(ch["key"], "pages judged", len(res), "errors", sum(1 for r in res if r.get("error")), flush=True)
    tally()
