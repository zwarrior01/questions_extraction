"""
Three-way blind judge (Muse, against the page image): Luna (1 page per call), Terra (4-page batches) and the current
pipeline (stored textbook_chunks + their checked formulas), shuffled as A/B/C per page. Same judge, same pass, so
the three are graded with the same strictness. Cached in out/judge3/.

python experiments/terra_extract/judge3.py gravitation
"""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from judge import JUDGE, old_page, page_image, terra_page  # noqa: E402
from run import CHAPTERS, OUT, ROOT, page_texts, stored_chunks  # noqa: E402

# --terra1: the first transcript is Terra one page per call (out/terra1) instead of Luna (out/luna)
FIRST = "terra1" if "--terra1" in sys.argv else "luna"
J3 = os.path.join(OUT, "judge3" if FIRST == "luna" else "judge3_terra1")
SIDES = (FIRST, "terra", "old")

PROMPT = """You are checking three transcripts of the printed textbook page in the image. Judge ONLY against the image.

A transcript may include extra text from the previous or next page (ignore that) and may repeat some sentences
(ignore that). A transcript may contain "Formulas:" lines: clean versions of formulas in its text; a formula counts
as correct if either its text or its Formulas lines give it correctly.

Ignore: running headers/footers and page numbers, text written inside figures (labels), line breaks, hyphenation,
bold/italic, and notation style (LaTeX vs plain text, \\vec{r} vs \\mathbf{r} vs r for a bold vector are all fine).
Where the printed page itself has an obvious typesetting glitch, accept either the printed or the clearly intended form.

1. EQUATIONS: list EVERY display equation on the page and every inline formula that contains "=" or a fraction.
   For each, grade A, B and C: "correct" (a student reading it gets exactly the printed formula: every symbol,
   subscript, prime, power, sign and fraction structure, and every printed step), "wrong" (readable but something
   differs or is lost - say what), or "missing" (absent).
2. TEXT: sentences or list items of the page body (including figure captions, tables, boxed text, examples,
   exercises) that a transcript is missing entirely, and places where its words differ from the page in a way that
   changes or loses meaning (not formatting). Quote briefly.

Return only JSON:
{"equations": [{"printed": "<LaTeX as printed>", "label": "(7.10) or null",
                "A": "correct|wrong|missing", "A_note": "", "B": "...", "B_note": "", "C": "...", "C_note": ""}],
 "A_missing_text": [], "B_missing_text": [], "C_missing_text": [],
 "A_wrong_text": [{"printed": "...", "transcript": "..."}], "B_wrong_text": [], "C_wrong_text": []}

TRANSCRIPT A:
<<<A>>>

TRANSCRIPT B:
<<<B>>>

TRANSCRIPT C:
<<<C>>>"""


def luna_pages(ch):
    d = os.path.join(OUT, FIRST)
    return {int(f[-7:-5]): json.load(open(os.path.join(d, f), encoding="utf-8"))["text"]
            for f in os.listdir(d) if f.startswith(ch["key"] + "_p") and f.endswith(".json") and ".try" not in f}


def judge_page(ch, n, texts, img):
    path = os.path.join(J3, f"{ch['key']}_p{n:02d}.json")
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    from backend.services.chunk_verification import _parse_json
    from backend.services.llm_providers import get_chat_client
    order = list(SIDES)
    random.Random(f"{ch['key']}{n}3").shuffle(order)   # order[0] is A, order[1] B, order[2] C
    prompt = PROMPT
    for letter, side in zip("ABC", order):
        prompt = prompt.replace(f"<<<{letter}>>>", texts[side] or "(empty)")
    t0, body, resp = time.perf_counter(), None, None
    for _ in range(3):
        try:
            resp = get_chat_client("meta").chat.completions.create(
                model=JUDGE, reasoning_effort="medium", temperature=0,
                messages=[{"role": "user", "content": [
                    {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + img}},
                    {"type": "text", "text": prompt}]}])
            body = _parse_json(resp.choices[0].message.content or "")
            if body:
                break
        except Exception:
            pass
    if not body:
        return {"error": "no JSON from the judge", "page": n}
    m = dict(zip("ABC", order))
    out = {"chapter": ch["key"], "page": n, "order": "".join(s[0] for s in order), "seconds": round(time.perf_counter() - t0, 1),
           "usage": {"prompt": resp.usage.prompt_tokens, "completion": resp.usage.completion_tokens}, "equations": []}
    for e in body.get("equations") or []:
        if isinstance(e, dict):
            row = {"printed": e.get("printed"), "label": e.get("label")}
            for L in "ABC":
                row[m[L]], row[m[L] + "_note"] = e.get(L), e.get(L + "_note")
            out["equations"].append(row)
    for L in "ABC":
        out[m[L] + "_missing_text"] = body.get(f"{L}_missing_text") or []
        out[m[L] + "_wrong_text"] = body.get(f"{L}_wrong_text") or []
    os.makedirs(J3, exist_ok=True)
    json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out


def tally(key):
    rows = [json.load(open(os.path.join(J3, f), encoding="utf-8")) for f in sorted(os.listdir(J3)) if f.startswith(key)]
    rows = [r for r in rows if not r.get("error")]
    eq = sum(len(r["equations"]) for r in rows)
    usd = sum(r["usage"]["prompt"] / 1e6 * 0.10 + r["usage"]["completion"] / 1e6 * 0.20 for r in rows)
    print(f"{key}: pages {len(rows)}  equations {eq}  judge ${usd:.3f}")
    for s in SIDES:
        c = {}
        for r in rows:
            for e in r["equations"]:
                v = (e.get(s) or "?").lower()
                c[v] = c.get(v, 0) + 1
        print(f"  {s:6s} equations {c}  correct {c.get('correct', 0) / max(1, eq):.1%}  "
              f"missing text {sum(len(r[s + '_missing_text']) for r in rows)}  wrong text {sum(len(r[s + '_wrong_text']) for r in rows)}")


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv(os.path.join(ROOT, "backend", ".env"))
    ch = next(c for c in CHAPTERS if c["key"] == next((a for a in sys.argv[1:] if not a.startswith("--")), "gravitation"))
    pdf_path = os.path.join(ROOT, "backend", "data", ch["pdf"] + ".pdf")
    terra = page_texts(json.load(open(os.path.join(OUT, f"{ch['key']}.terrab.json"), encoding="utf-8"))["text"])
    luna, rows = luna_pages(ch), stored_chunks(ch)
    import pypdfium2 as pdfium
    pages = range(1, len(pdfium.PdfDocument(pdf_path)) + 1)
    imgs = {n: page_image(pdf_path, n) for n in pages}
    texts = {n: {FIRST: terra_page(luna, n), "terra": terra_page(terra, n), "old": old_page(rows, n)} for n in pages}
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as pool:
        res = list(pool.map(lambda n: judge_page(ch, n, texts[n], imgs[n]), pages))
    print("judge errors:", [r["page"] for r in res if r.get("error")])
    tally(ch["key"])
