"""Add a PDF (Aakash module, PYQ paper; digital or scanned) to a chapter's reference library.

  python tools/pdf_to_refs.py <pdf> --pages 31-64 --subject chemistry --slug chemistry_1_structure_of_atom --name aakash

1. The pages are rendered as images and Luna copies every question from them (the most accurate reader in the
   Structure of Atom test, also for digital PDFs, whose text layer drops √ and the like), with the printed key.
2. A digital PDF's text layer is a free second reader: an option whose numbers are not on the page is flagged.
3. For questions with a diagram, Gemini (Flash, low) boxes the figure on its page ([ymin, xmin, ymax, xmax], 0-1000);
   the figure is cropped and linked to the question (figs/<name>_p<page>_q<no>.png) with Luna's one-line description.
   The crops are for reference (what figures the exam uses, for the judge); our questions draw their own figures.
4. The rows are written as <library>/<name>.csv in the library's format; a file it replaces moves to _replaced/.
References stay outside git (copyright). Each page is read once.
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import auto  # noqa: E402
import pdf_refs  # noqa: E402

LIB = os.path.expanduser("~/projects/qf_refs")
DPI = 150

BOX_TASK = """This image is page {page} of a question book. These questions on it have a diagram:
{items}
For each, give the bounding box of its diagram as box_2d = [ymin, xmin, ymax, xmax] in 0-1000 coordinates of the page
(the figure in the question; if the options are figures, one box around all four option figures). Include the figure's
own labels; leave out the question text and the solution. Open the image with the read_file tool (only that tool: do not
run commands) and look at it yourself. Reply with only a JSON object {{"boxes": [{{"no": "...", "box_2d": [..]}}]}}.
"""


def render(pdf, pages, work):
    os.makedirs(work, exist_ok=True)
    for p in pages:
        out = os.path.join(work, f"p-{p:03d}.png")
        if not os.path.exists(out):
            subprocess.run(["pdftoppm", "-f", str(p), "-l", str(p), "-r", str(DPI), "-png", "-singlefile", pdf, out[:-4]], check=True)
    return {p: os.path.join(work, f"p-{p:03d}.png") for p in pages}


def text_layer(pdf, p):
    return subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), pdf, "-"], capture_output=True, text=True).stdout


def read_pages(pages, imgs, room):
    rows, spent = [], []
    for i in range(0, len(pages), pdf_refs.PER_CALL):
        chunk = pages[i:i + pdf_refs.PER_CALL]
        extra = pages[i + pdf_refs.PER_CALL] if i + pdf_refs.PER_CALL < len(pages) else None
        prompt = pdf_refs.TASK.format(source="The pages are attached as images.", pages=", ".join(map(str, chunk)),
                                      extra=extra or "(none)")
        if not os.environ.get("QF_NO_GATE"):
            auto.gate("codex")
        for _ in (1, 2):
            got, tok = pdf_refs.call_luna(prompt, [imgs[p] for p in chunk + ([extra] if extra else [])], room)
            got = [r for r in got if r.get("page") in chunk]
            if got:
                break
        rows += got
        spent.append({"pages": chunk, "rows": len(got), "tokens": tok})
        print(f"pages {chunk[0]}-{chunk[-1]}: {len(got)} rows", flush=True)
    return rows, spent


NUM = re.compile(r"\d+(?:\.\d+)?")


def cross_check(pdf, rows):
    """digital PDFs: every number in a row's options must be somewhere on its page's text layer"""
    flagged = 0
    for p in sorted({r["page"] for r in rows}):
        t = text_layer(pdf, p)
        if len(t.split()) < 30:                 # a scanned page: no text layer to compare with
            continue
        have = set(NUM.findall(t.replace(" ", "")))
        for r in (x for x in rows if x["page"] == p):
            miss = [n for o in r.get("options", []) for n in NUM.findall(o.replace(" ", "")) if n not in have]
            if miss:
                r.setdefault("problems", []).append(f"numbers not on the page's text layer: {' '.join(miss[:4])}")
                flagged += 1
    return flagged


def box_figures(rows, imgs, figdir, name, room):
    from PIL import Image
    os.makedirs(figdir, exist_ok=True)
    made, spent = 0, []
    for p in sorted({r["page"] for r in rows if r.get("has_figure")}):
        want = [r for r in rows if r["page"] == p and r.get("has_figure")]
        items = "\n".join(f"- question {r['no']}: {r.get('figure') or 'a diagram'}" for r in want)
        shutil.copy2(imgs[p], room)
        if not os.environ.get("QF_NO_GATE"):
            auto.gate("gemini")
        settings = json.dumps({"permissions": {"allow": [f"read_file({room})"]}})
        prompt = BOX_TASK.format(page=p, items=items) + f"\nThe page is the image file {os.path.basename(imgs[p])} in this folder.\n"
        boxes = {}
        for _ in (1, 2):
            pr = subprocess.run(["agy", "--model", os.environ.get("QF_GEMINI_BOX", "gemini-3.8-flash-low"), "--settings", settings,
                                 "--output-format", "json", "-p", prompt], capture_output=True, text=True, timeout=900, cwd=room,
                                env=auto.clean_env())
            for line in pr.stdout.splitlines()[::-1]:
                if line.startswith("{"):
                    try:
                        j = json.loads(line)
                        m = re.search(r"\{[\s\S]*\}", j.get("response") or "")
                        boxes = {str(b["no"]).strip().rstrip("."): b["box_2d"] for b in json.loads(m.group(0)).get("boxes", [])} if m else {}
                        spent.append({"page": p, "tokens": j.get("usage")})
                    except (ValueError, KeyError, TypeError):
                        pass
                    break
            if boxes:
                break
        with Image.open(imgs[p]) as im:
            W, H = im.size
            for r in want:
                b = boxes.get(str(r["no"]).strip().rstrip("."))
                if not b or len(b) != 4:
                    r.setdefault("problems", []).append("figure not boxed")
                    continue
                y0, x0, y1, x1 = (max(0, min(1000, float(v))) for v in b)
                box = (max(0, int(x0 * W / 1000) - 12), max(0, int(y0 * H / 1000) - 12), min(W, int(x1 * W / 1000) + 12), min(H, int(y1 * H / 1000) + 12))
                if box[2] - box[0] < 20 or box[3] - box[1] < 20:
                    r.setdefault("problems", []).append("figure box too small")
                    continue
                f = f"{name}_p{p:03d}_q{str(r['no']).strip().rstrip('.')}.png"
                im.crop(box).save(os.path.join(figdir, f))
                r["figure_file"] = f"figs/{f}"
                made += 1
    return made, spent


COLS = ["canonical_question_id", "section", "question_type", "question_text", "option_1", "option_2", "option_3", "option_4",
        "correct_answer", "has_figure", "figure_file", "figure_note", "page", "check"]


def write_csv(rows, lib, name):
    p = os.path.join(lib, f"{name}.csv")
    if os.path.exists(p):
        os.makedirs(os.path.join(lib, "_replaced"), exist_ok=True)
        shutil.move(p, os.path.join(lib, "_replaced", f"{name}.{time.strftime('%Y%m%d-%H%M')}.csv"))
    with open(p, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        for r in rows:
            ops = (r.get("options") or []) + [""] * 4
            sec = re.search(r"SECTION\s*[-–:]?\s*([A-J])", r.get("section") or "", re.I)
            w.writerow({"canonical_question_id": f"{name.upper()}_P{r['page']:03d}_Q{str(r['no']).strip().rstrip('.')}",
                        "section": sec.group(1).upper() if sec else (r.get("section") or "")[:40],
                        "question_type": "mcq" if len(r.get("options") or []) == 4 else ("integer" if not r.get("options") else "other"),
                        "question_text": r["question"], **{f"option_{i + 1}": ops[i] for i in range(4)},
                        "correct_answer": r.get("answer", ""), "has_figure": "yes" if r.get("has_figure") else "",
                        "figure_file": r.get("figure_file", ""), "figure_note": r.get("figure", ""), "page": r["page"],
                        "check": "; ".join(r.get("problems", []))})
    return p


def main():
    a = sys.argv[1:]
    pdf = os.path.abspath(a[0])
    pages = pdf_refs.pages_of(a[a.index("--pages") + 1])
    subject, slug, name = a[a.index("--subject") + 1], a[a.index("--slug") + 1], a[a.index("--name") + 1]
    lib = os.path.join(LIB, subject, slug)
    os.makedirs(lib, exist_ok=True)
    work = os.path.join(LIB, "_pages", re.sub(r"\W+", "_", os.path.basename(pdf))[:60])
    room = os.path.join(auto.RUNS, "pdf_refs", f"{slug}-{name}")
    shutil.rmtree(room, ignore_errors=True)
    os.makedirs(room)
    t0, u0 = time.time(), auto.usage_line()
    imgs = render(pdf, pages, work)
    rows, read_spent = read_pages(pages, imgs, room)
    for r in rows:
        r["problems"] = pdf_refs.check(r)
    flagged = cross_check(pdf, rows)
    made, box_spent = box_figures(rows, imgs, os.path.join(lib, "figs"), name, room)
    out = write_csv(rows, lib, name)
    json.dump({"pdf": os.path.basename(pdf), "pages": [pages[0], pages[-1]], "rows": len(rows), "flagged_numbers": flagged,
               "figures": made, "minutes": round((time.time() - t0) / 60, 1), "usage_before": u0, "usage_after": auto.usage_line(),
               "read": read_spent, "boxes": box_spent}, open(os.path.join(lib, f"{name}.extract.json"), "w"), indent=1)
    figs = sum(1 for r in rows if r.get("has_figure"))
    print(f"{out}: {len(rows)} questions, {sum(1 for r in rows if not r['problems'])} with no flags; "
          f"{made}/{figs} figures cropped; {flagged} rows with numbers to check; {round((time.time() - t0) / 60, 1)} min")


if __name__ == "__main__":
    main()
