"""
Final exemplar questions: for each page, Terra gets the page and the next page (images + 1-page PDFs), the question
numbers that must start on this page (union of ChatGPT's and Terra's lists) and both earlier versions of each, and
writes ONE exact version per question. Nothing is written to the database.

python experiments/exemplar_terra/reconcile.py <phys11 dir from the ChatGPT branch> [keepNNN ...]
out/<chapter>/final.json + out/final_report.md
"""
import base64, io, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, ROOT)
from dotenv import load_dotenv
load_dotenv(os.path.join(ROOT, "backend", ".env")); load_dotenv(os.path.join(ROOT, ".env"))
import pypdfium2 as pdfium
from backend.services.llm_providers import get_chat_client

MODEL = "gpt-5.6-terra"
MAP = {"302": "units_and_measurement", "303": "motion_in_a_straight_line", "304": "motion_in_a_plane", "305": "laws_of_motion", "306": "work_energy_and_power", "307": "systems_of_particles_and_rotational_moti", "308": "gravitation", "309": "mechanical_properties_of_solids", "310": "mechanical_properties_of_fluids", "311": "thermal_properties_of_matter", "312": "thermodynamics", "313": "kinetic_theory", "314": "oscillations", "315": "waves"}
key = lambda s: int(str(s).split(".")[-1])

PROMPT = """The first PDF and image are page {n} of the NCERT Exemplar problems, chapter "{chapter}"{nxt}.
These questions START on page {n}: {nums}. Write the final, exact version of each one by reading the page image(s)
(the PDF text layer may be broken: figure labels mixed into the text, formulas split). Two earlier drafts are given
for each question; they may be wrong, incomplete or contain text from a figure. Trust the image, never the drafts.
{banner}Return ONLY a JSON object: {{"questions": [{{"number": "4.7", "section": "MCQ I", "type": "mcq|mcq_multi|assertion_reason|match|statements|short|long|numerical",
 "text": "...", "options": [], "options_in_figure": false, "has_figure": false, "figure_label": null, "figure_note": null,
 "unsure": false, "unsure_reason": null}}]}}
Rules: copy the wording, numbers, units and symbols exactly as printed; maths in LaTeX between $...$ (vectors \\mathbf{{A}},
unit vectors \\hat{{i}}); each statement / (a) (b) line on its own line (\\n); options without their (a)/(i) label; the
stem must not include text that belongs to a figure. A question that runs onto the next page is completed from it.
"number" is always a string (4.10, not 4.1). Return exactly the numbers listed, once each, in order. "mcq" = one correct option,
"mcq_multi" = the stem says more than one may be correct, "numerical" = asks for a calculated value. If the options are a
picture, set options_in_figure true and list the letters you can see. For a figure give its label and what it shows
(1 line, include values and labels written in it). Set unsure true, with the reason, when you cannot read something.
Do not solve anything.
DRAFT A (PDF text):
{a}
DRAFT B (earlier image read):
{b}"""


def run(G, k):
    d = MAP[k]; out = os.path.join(HERE, "out", d)
    g = {key(q["number"]): q for q in json.load(open(f"{G}/keep{k}/questions.json"))["questions"]}
    t = {}
    for q in json.load(open(f"{out}/questions_v2.json"))["questions"]:
        try: t.setdefault(key(q["number"]), q)
        except Exception: pass
    nums = sorted(set(g) | set(t)); chap = json.load(open(f"{G}/keep{k}/questions.json"))["chapter"]
    start = {n: min(x["page"] for x in (g.get(n), t.get(n)) if x) for n in nums}
    doc = pdfium.PdfDocument(open(os.path.join(HERE, "pdfs", f"keep{k}.pdf"), "rb").read())
    def enc(i):
        buf = io.BytesIO(); dst = pdfium.PdfDocument.new(); dst.import_pages(doc, [i]); dst.save(buf)
        png = io.BytesIO(); doc[i].render(scale=2).to_pil().convert("RGB").save(png, "PNG")
        return base64.b64encode(buf.getvalue()).decode(), base64.b64encode(png.getvalue()).decode()
    client = get_chat_client("openai")
    ENC = [enc(i) for i in range(len(doc))]   # pdfium is not thread-safe: render here, call the model in threads
    def page(p):
        mine = [n for n in nums if start[n] == p]
        if not mine: return p, []
        labs = {n: (f"{int(k) - 300}.{n}") for n in mine}
        pages = [p - 1] + ([p] if p < len(doc) else [])
        content = []
        for i in pages:
            pdf, png = ENC[i]
            content += [{"type": "file", "file": {"filename": f"p{i + 1}.pdf", "file_data": "data:application/pdf;base64," + pdf}},
                        {"type": "image_url", "image_url": {"url": "data:image/png;base64," + png, "detail": "high"}}]
        fmt = lambda x: json.dumps({"text": x.get("text"), "options": x.get("options")}, ensure_ascii=False)[:1800] if x else "(not found)"
        drafts_a = "\n".join(f"{labs[n]}: {fmt(g.get(n))}" for n in mine); drafts_b = "\n".join(f"{labs[n]}: {fmt(t.get(n))}" for n in mine)
        txt = PROMPT.format(n=p, chapter=chap, nxt=" (the second PDF and image are the next page, only for finishing a question)" if len(pages) > 1 else "",
                            nums=", ".join(labs[n] for n in mine), banner="Page 1 has a title banner; the first questions are below it.\n" if p == 1 else "", a=drafts_a, b=drafts_b)
        for attempt in range(3):
            r = client.chat.completions.create(model=MODEL, reasoning_effort="low", max_completion_tokens=16000,
                                               messages=[{"role": "user", "content": content + [{"type": "text", "text": txt}]}])
            try:
                raw = re.search(r"\{.*\}", r.choices[0].message.content, flags=re.S).group(0)
                try: data = json.loads(raw)
                except ValueError: data = json.loads(re.sub(r'\\(?![\\"/bfnrtu])', r'\\\\', raw))   # LaTeX like \hat the model left with a single backslash
                got = {key(q["number"]): q for q in data["questions"]}
                if set(got) == set(mine):
                    return p, [dict(got[n], page=p, tokens=r.usage.total_tokens) for n in mine]
            except Exception as e:
                last = f"{type(e).__name__}: {str(e)[:150]} | {r.choices[0].message.content[:1500]}"
        return p, [{"number": labs[n], "page": p, "failed": True, "debug": last if 'last' in dir() else '', "unsure": True, "unsure_reason": "reconcile failed after 3 tries"} for n in mine]
    with ThreadPoolExecutor(4) as ex:
        res = dict(ex.map(page, range(1, len(doc) + 1)))
    final = [q for p in sorted(res) for q in res[p]]
    json.dump({"chapter": chap, "questions": final}, open(f"{out}/final.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    bad = [q["number"] for q in final if q.get("unsure") or q.get("failed")]
    badopt = [q["number"] for q in final if q.get("type") in ("mcq", "mcq_multi") and len(q.get("options") or []) != 4 and not q.get("options_in_figure")]
    print(f"keep{k} {chap[:26]:26} union {len(nums)} final {len(final)} unsure {bad} bad-options {badopt}")
    return {"k": k, "chapter": chap, "n": len(final), "unsure": bad, "bad_options": badopt}


if __name__ == "__main__":
    G = sys.argv[1]; ks = [a.replace("keep", "") for a in sys.argv[2:]] or list(MAP)
    rep = [run(G, k) for k in ks]
    json.dump(rep, open(os.path.join(HERE, "out", "final_report.json"), "w"), indent=1)
