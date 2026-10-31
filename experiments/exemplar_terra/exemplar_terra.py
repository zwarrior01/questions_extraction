"""
Exemplar questions straight from the chapter's exemplar PDF, read page by page by Terra (1-page PDF + page image).
Nothing is written to the database: the output is out/<chapter>/pages/pNN.json (one per page, cached) and
out/<chapter>/questions.json (all questions in book order) for a person or Claude to check against the PDF.

python experiments/exemplar_terra/exemplar_terra.py "Motion In A Plane"        # extract
python experiments/exemplar_terra/exemplar_terra.py "Motion In A Plane" --render   # page PNGs to check against
"""
import base64, io, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from dotenv import load_dotenv  # noqa: E402
load_dotenv(os.path.join(ROOT, "backend", ".env")); load_dotenv(os.path.join(ROOT, ".env"))

MODEL = "gpt-5.6-terra"
TRIES = 3

PROMPT = """{nextnote}The attached PDF is page {n} of the NCERT Exemplar problems for the chapter "{chapter}"; the image is the same page.
List EVERY question that STARTS on this page (a page usually has 3 to 8; do not skip the first ones at the top), in order, copying its wording exactly (no shortening, no rewording, no
correcting). Questions are numbered in the book as chapter.question (4.1, 4.10, 4.30: ALWAYS a string, keep the trailing zero) and sit under a section heading such as "MCQ I",
"MCQ II", "VSA", "SA", "LA". A question that continues from the previous page has "continued": true and its number;
give only the text visible on this page.
Return ONLY a JSON object:
{{"section_heading_on_page": "heading text printed on this page, or null",
  "questions": [{{"number": "4.7", "section": "MCQ I", "type": "mcq|mcq_multi|assertion_reason|match|statements|short|long|numerical",
     "text": "the stem, LaTeX between $...$, each statement / (a) (b) line on its own line (\\n)",
     "options": ["option text without the (a)/(i) label"],   // [] when there are none
     "continued": false,
     "has_figure": true, "figure_label": "Fig. 4.1 or null", "figure_note": "what the drawing shows, 1 line"}}]}}
Page 1 of a chapter has a coloured title banner (Chapter N, title) and the first questions sit BELOW it, often under "MCQ I": list those too; the banner is not a question.
Rules: "mcq" = one correct option; "mcq_multi" = the stem says one or more options may be correct; "numerical" = a
short or long question that needs a calculated number. Copy numbers, units, subscripts, vectors (\\mathbf / \\vec),
primes and signs exactly as printed. Do not solve anything. Skip the running header/footer and page number."""
NEXT = "You also get the NEXT page (images 2 and file 2): use it only to finish a question that starts on page {n} and runs onto it (more text, the remaining options, a figure). Never return a question that starts on the next page.\n"


def chapter(name):
    from backend.services.supabase_service import get_supabase_client
    rows = get_supabase_client().table("chapters").select("id,name,exemplar_questions").execute().data
    hit = [r for r in rows if (name.lower() in r["name"].lower() or name in (r.get("exemplar_questions") or "")) and r.get("exemplar_questions") and "/classXI/physics/" in r["exemplar_questions"]]
    if len(hit) != 1:
        sys.exit(f"{len(hit)} chapters match {name!r}: {[r['name'] for r in hit]}")
    return hit[0]


def page_call(client, ch, n, pdf_b64, png_b64, nxt, path):
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    log, rec = [], None
    for a in range(TRIES):
        resp = client.chat.completions.create(
            model=MODEL, reasoning_effort="low", max_completion_tokens=16000,
            messages=[{"role": "user", "content": [
                {"type": "file", "file": {"filename": f"p{n}.pdf", "file_data": "data:application/pdf;base64," + pdf_b64}},
                {"type": "image_url", "image_url": {"url": "data:image/png;base64," + png_b64, "detail": "high"}}]
                + ([{"type": "file", "file": {"filename": f"p{n + 1}.pdf", "file_data": "data:application/pdf;base64," + nxt[0]}},
                    {"type": "image_url", "image_url": {"url": "data:image/png;base64," + nxt[1], "detail": "high"}}] if nxt else [])
                + [{"type": "text", "text": PROMPT.format(n=n, chapter=ch["name"], nextnote=NEXT.format(n=n) if nxt else "")}]}])
        raw = resp.choices[0].message.content or ""
        log.append({"attempt": a + 1, "prompt": resp.usage.prompt_tokens, "completion": resp.usage.completion_tokens})
        try:
            m = re.search(r"\{.*\}", raw, flags=re.S)
            data = json.loads(m.group(0))
            assert isinstance(data.get("questions"), list)
            rec = {"page": n, **data, "log": log}
            break
        except Exception as e:
            log[-1]["error"] = str(e)[:80]
    if rec is None:
        rec = {"page": n, "questions": [], "failed": True, "raw": raw[:2000], "log": log}
    json.dump(rec, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return rec


def main():
    import pypdfium2 as pdfium
    from backend.services.llm_providers import get_chat_client
    name, render = sys.argv[1], "--render" in sys.argv
    ch = chapter(name)
    key = re.sub(r"[^a-z0-9]+", "_", ch["name"].lower()).strip("_")[:40]
    out = os.path.join(HERE, "out", key); os.makedirs(os.path.join(out, "pages_v2"), exist_ok=True)
    pdf = os.path.join(HERE, "pdfs", os.path.basename(ch["exemplar_questions"]))   # e.g. pdfs/keep304.pdf, saved in git
    if not os.path.exists(pdf):   # curl: this machine's Python cannot verify the NCERT certificate chain
        import subprocess
        subprocess.run(["curl", "-sSL", "-o", pdf, ch["exemplar_questions"]], check=True)
    doc = pdfium.PdfDocument(open(pdf, "rb").read())
    N = len(doc); print(f"{ch['name']}: {N} pages")
    jobs = []
    for i in range(N):
        n = i + 1
        buf = io.BytesIO(); dst = pdfium.PdfDocument.new(); dst.import_pages(doc, [i]); dst.save(buf)
        png = io.BytesIO(); doc[i].render(scale=2).to_pil().convert("RGB").save(png, "PNG")
        if render:
            open(os.path.join(out, f"page{n:02d}.png"), "wb").write(png.getvalue())
        jobs.append((n, base64.b64encode(buf.getvalue()).decode(), base64.b64encode(png.getvalue()).decode()))
    if render:
        return
    client = get_chat_client("openai"); t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        recs = list(ex.map(lambda j: page_call(client, ch, j[0], j[1], j[2], ((jobs[j[0]][1], jobs[j[0]][2]) if j[0] < len(jobs) else None), os.path.join(out, "pages_v2", f"p{j[0]:02d}.json")), jobs))
    qs = []
    for r in recs:
        for q in r["questions"]:
            qs.append({"page": r["page"], **q})
    tok = sum(l["prompt"] + l["completion"] for r in recs for l in r["log"])
    json.dump({"chapter": ch["name"], "pages": N, "tokens": tok, "questions": qs}, open(os.path.join(out, "questions_v2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    failed = [r["page"] for r in recs if r.get("failed")]
    print(f"{len(qs)} questions, {tok} tokens, {round(time.time() - t0)}s, failed pages: {failed}")


main()
