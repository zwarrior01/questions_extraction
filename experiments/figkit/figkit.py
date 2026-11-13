"""figkit: make a figure tool for the QXFigures library to the library's standard, with checks an author (Codex,
Claude, a person) runs again and again until there is nothing left to fix.

    PY=~/manim-test/.venv-shot/bin/python            (has playwright and PIL)
    export LD_LIBRARY_PATH=~/.local/opt/chrome-deps/root/usr/lib/x86_64-linux-gnu

    $PY figkit.py new <tool> --brief briefs/<tool>.json   add the tool's skeleton to frontend/notes/figures-lab.js
    $PY figkit.py check <tool> [--brief briefs/<tool>.json]
         -> out/<tool>/report.md (what to fix), sheet.png (every example at phone and laptop width: LOOK at it),
            gallery.html; exit code 1 while there are errors
    $PY figkit.py gallery <tool> ...                     one review page for several tools (out/gallery/index.html)
    $PY figkit.py calibrate                              the checks on the library's best tools (they must pass)
    $PY figkit.py promote <tool>                         move a reviewed tool from figures-lab.js to figures-phys-ext.js
                                                          (needs reviews/<tool>.json with "verdict": "approved")

Read FIGKIT.md first. The checks cannot see whether the physics is drawn right; the sheet and the review do.
"""
import functools
import http.server
import json
import os
import re
import subprocess
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
NOTES = os.path.join(REPO, "frontend", "notes")
LAB = os.path.join(NOTES, "figures-lab.js")
EXT = os.path.join(NOTES, "figures-phys-ext.js")
OUT = os.path.join(HERE, "out")
WIDTHS = (360, 720)                 # a phone and a laptop column
MARK = "    /* @@TOOLS@@"
# the library's own best tools: the checks must pass them (python figkit.py calibrate)
REFERENCE = ["hanging_wires", "beam_bending", "shear_slab", "stress_strain", "pulley_blocks", "free_body", "spring_block", "rod_forces"]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def node_half(tool, brief):
    r = subprocess.run(["node", os.path.join(HERE, "figkit_node.js"), tool] + ([brief] if brief else []),
                       capture_output=True, text=True, timeout=300)
    if r.returncode or not r.stdout.strip():
        return {"errors": [f"the library did not load: {r.stderr.strip()[-600:]}"], "warnings": [], "examples": [], "info": {}}
    return json.loads(r.stdout)


def browser_half(tool, examples, shots_dir):
    """draw each example at each width in the harness; measure; photograph"""
    from playwright.sync_api import sync_playwright
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=REPO))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_port}/experiments/figkit/harness.html"
    results = []
    os.makedirs(shots_dir, exist_ok=True)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch()
            page = b.new_page(viewport={"width": 760, "height": 1000}, device_scale_factor=2)
            logs = []
            page.on("pageerror", lambda e: logs.append(str(e)))
            page.goto(url)
            page.wait_for_selector("body[data-ready='1']", timeout=30000)
            for i, ex in enumerate(examples):
                for w in WIDTHS:
                    res = page.evaluate("([s, w]) => FK.draw(s, w)", [{"fig": tool, "params": ex["params"]}, w])
                    shot = os.path.join(shots_dir, f"{i:02d}_{w}.png")
                    if not res.get("error"):
                        page.locator("#host").screenshot(path=shot)
                    results.append({"example": ex["name"], "from": ex.get("from"), "width": w, "shot": shot if not res.get("error") else None, **res})
            if logs:
                results.append({"example": "(page)", "width": 0, "problems": [{"kind": "page_error", "severity": "error", "what": l} for l in logs[:5]]})
            b.close()
    finally:
        srv.shutdown()
    return results


def group(msgs):
    """the same problem in several examples or widths -> one line, with where it happens"""
    by = {}
    for m in msgs:
        where, _, what = m.partition(": ") if re.match(r"^[^:]+ at \d+px: ", m) else ("", "", m)
        by.setdefault(what, []).append(where)
    out = []
    for what, wh in by.items():
        wh = [w for w in dict.fromkeys(wh) if w]
        out.append(what if not wh else f"{what}   [{', '.join(wh[:3])}{f' +{len(wh) - 3} more' if len(wh) > 3 else ''}]")
    return out


def contact_sheet(tool, results, path):
    from PIL import Image, ImageDraw
    rows = {}
    for r in results:
        if r.get("shot"):
            rows.setdefault(r["example"], {})[r["width"]] = r["shot"]
    if not rows:
        return None
    colw = {360: 360, 720: 600}
    tiles = []
    for name, by in rows.items():
        ims = []
        for w in WIDTHS:
            if w in by:
                im = Image.open(by[w]).convert("RGB")
                im = im.resize((colw[w], max(1, int(im.height * colw[w] / im.width))))
                ims.append(im)
        h = max(i.height for i in ims) + 26
        tiles.append((name, ims, h))
    W = sum(colw.values()) + 30
    H = sum(t[2] for t in tiles) + 10
    sheet = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(sheet)
    y = 5
    for name, ims, h in tiles:
        d.text((8, y + 4), f"{tool} · {name}", fill=(180, 40, 40))
        x = 10
        for im in ims:
            sheet.paste(im, (x, y + 22))
            d.rectangle([x - 1, y + 21, x + im.width, y + 22 + im.height], outline=(200, 200, 200))
            x += im.width + 10
        y += h
    sheet.save(path)
    return path


def check(tool, brief=None, quiet=False):
    out = os.path.join(OUT, tool)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".png"):
            os.remove(os.path.join(out, f))
    nh = node_half(tool, brief)
    errors, warnings = list(nh["errors"]), list(nh["warnings"])
    results = browser_half(tool, nh["examples"], os.path.join(out, "shots")) if nh["examples"] else []
    parts_seen = set()
    for r in results:
        if r.get("error"):
            errors.append(f"{r['example']} at {r['width']}px: {r['error']}")
        for pr in r.get("problems", []):
            msg = f"{r['example']} at {r['width']}px: {pr['what']}"
            (errors if pr["severity"] == "error" else warnings).append(msg)
        parts_seen.update(r.get("parts", []))
    for pt in nh["info"].get("parts", []):
        pat = re.sub(r"<[^>]+>", r"[\\w-]+", re.escape(pt).replace("\\<", "<").replace("\\>", ">"))
        if not any(re.fullmatch(pat, s) for s in parts_seen):
            (errors if brief else warnings).append(f"part '{pt}' is listed in parts but no example draws it (wrap it in part(id, '{pt}', ...))")
    if brief:                                   # the brief's parts are what the reviewer will look for
        for pt in json.load(open(brief)).get("parts", []):
            if pt not in nh["info"].get("parts", []):
                errors.append(f"the brief's part '{pt}' is not in the tool's parts")
    # a tool that writes no numbers at all (a qualitative figure) needs no values switch
    if not any(re.search(r"\d", t["s"]) for r in results for t in r.get("texts", [])):
        warnings = [w for w in warnings if not w.startswith('no "values" param')]
    errors, warnings = group(errors), group(warnings)
    sheet = contact_sheet(tool, results, os.path.join(out, "sheet.png"))
    report = {"tool": tool, "brief": brief, "errors": errors, "warnings": warnings, "examples": [e["name"] for e in nh["examples"]],
              "info": nh["info"], "sheet": sheet, "results": [{k: v for k, v in r.items() if k != "texts"} for r in results]}
    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1, ensure_ascii=False)
    md = [f"# figkit check: {tool}", "", f"{len(errors)} errors, {len(warnings)} warnings, {len(nh['examples'])} examples drawn at {', '.join(map(str, WIDTHS))} px", ""]
    md += ["## Errors (fix all)", ""] + [f"- {e}" for e in errors] + [""] if errors else ["No errors.", ""]
    md += ["## Warnings (fix, or say in the review why not)", ""] + [f"- {w}" for w in warnings] + [""] if warnings else []
    md += ["## Now look", "", f"Open {sheet} and answer every question of REVIEW.md for every example (write the answers in "
           f"reviews/{tool}.md). The checks above cannot see whether the physics is drawn right.", ""]
    open(os.path.join(out, "report.md"), "w").write("\n".join(md))
    gallery([tool], os.path.join(out, "gallery.html"), {tool: report})
    if not quiet:
        print("\n".join(md))
    return report


def gallery(tools, path, reports=None):
    """a review page: each tool's examples at both widths with its problems"""
    import html
    reports = reports or {t: json.load(open(os.path.join(OUT, t, "report.json"))) for t in tools}
    root = os.path.dirname(path)
    cards = []
    for t in tools:
        rep = reports[t]
        rows = {}
        for r in rep["results"]:
            if r.get("shot"):
                rows.setdefault(r["example"], []).append(os.path.relpath(r["shot"], root))
        imgs = "".join(f'<section><h3>{html.escape(n)}</h3><div class="row">{"".join(f"<img src={chr(34)}{s}{chr(34)} loading=lazy>" for s in ss)}</div></section>' for n, ss in rows.items())
        errs = "".join(f"<li class=e>{html.escape(e)}</li>" for e in rep["errors"]) + "".join(f"<li class=w>{html.escape(w)}</li>" for w in rep["warnings"])
        cards.append(f'<article><h2>{html.escape(t)} <small>{len(rep["errors"])} errors · {len(rep["warnings"])} warnings</small></h2><ul>{errs}</ul>{imgs}</article>')
    open(path, "w").write(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>figkit gallery</title><style>
body{{font:15px/1.5 system-ui,sans-serif;margin:0;padding:16px;background:#f5f6f3;color:#1d2421}}
article{{background:#fff;border:1px solid #dde;border-radius:12px;padding:12px 14px;margin:0 0 18px}}
h2{{margin:0 0 6px}} h2 small{{font-weight:400;color:#667;font-size:.8rem}} h3{{font-size:.9rem;color:#667;margin:12px 0 4px}}
.row{{display:flex;gap:10px;flex-wrap:wrap;align-items:flex-start}} img{{max-width:100%;border:1px solid #e3e3e3;border-radius:6px}}
img[src$="_360.png"]{{width:min(100%,360px)}} img[src$="_720.png"]{{width:min(100%,600px)}}
li.e{{color:#b42318}} li.w{{color:#8a5a00}}
</style></head><body>{"".join(cards)}</body></html>""")
    return path


def new(tool, brief):
    b = json.load(open(brief))
    s = open(LAB).read()
    if re.search(rf"register\(\s*'{re.escape(tool)}'", s):
        sys.exit(f"{tool} is already in figures-lab.js")
    params = b.get("params", {})
    plines = ",\n".join(f"            {k}: {json.dumps(v, ensure_ascii=False)}" for k, v in params.items())
    ex = (b.get("examples") or [{}])[0].get("params", {})
    sk = f"""    /* ======================================================================
       {tool}: {b.get('title', '')}
       brief: experiments/figkit/briefs/{tool}.json
       ====================================================================== */
    D.register('{tool}', {{
        title: {json.dumps(b.get('title', ''), ensure_ascii=False)},
        use_when: {json.dumps(b.get('use_when', ''), ensure_ascii=False)},
        params: {{
{plines}
        }},
        parts: {json.dumps(', '.join(b.get('parts', [])), ensure_ascii=False)},
        example: {json.dumps(ex, ensure_ascii=False)},
        validate(p) {{ return checkParams(this.params, p); }},
        render(p, id, label) {{
            const W = 520, H = 360;
            let body = '';
            // draw from the params with the kit (FIGKIT.md): supports, the apparatus, the loads, then the labels
            return figure(id, W, H, body, label, key([]));
        }}
    }});

"""
    i = s.index(MARK)
    open(LAB, "w").write(s[:i] + sk + s[i:])
    print(f"{tool}: skeleton added to frontend/notes/figures-lab.js; now draw it, then: figkit.py check {tool} --brief {brief}")


def promote(tool):
    rev = os.path.join(HERE, "reviews", f"{tool}.json")
    if not os.path.exists(rev) or json.load(open(rev)).get("verdict") != "approved":
        sys.exit(f"{tool}: not approved (reviews/{tool}.json with \"verdict\": \"approved\" is written by the reviewer)")
    rep = check(tool, json.load(open(rev)).get("brief"), quiet=True)
    if rep["errors"]:
        sys.exit(f"{tool}: {len(rep['errors'])} errors; run check")
    s = open(LAB).read()
    m = re.search(rf"    /\* =+\n       {re.escape(tool)}:.*?\n(?=    /\* =+\n|    /\* @@TOOLS@@)", s, re.S)
    if not m:
        sys.exit(f"{tool}: its block (starting with a '/* ===' banner naming it) was not found in figures-lab.js")
    block = m.group(0)
    e = open(EXT).read()
    i = e.index(MARK)
    head_line = f"     {tool}: {json.load(open(rev)).get('summary', '')}\n"
    e = e[:i] + block + e[i:]
    e = e.replace("   Tools (each line: name, what it draws, where it came from):\n", "   Tools (each line: name, what it draws, where it came from):\n" + head_line, 1)
    open(EXT, "w").write(e)
    open(LAB, "w").write(s.replace(block, ""))
    after = check(tool, json.load(open(rev)).get("brief"), quiet=True)
    if after["errors"]:
        print(f"{tool}: moved, but it FAILS in figures-phys-ext.js: {after['errors'][:3]}")
        sys.exit(1)
    print(f"{tool}: moved to figures-phys-ext.js (the app loads it) and checked there: 0 errors")


def calibrate():
    rows = []
    for t in REFERENCE:
        rep = check(t, quiet=True)
        rows.append((t, len(rep["errors"]), len(rep["warnings"]), rep["errors"][:3]))
        print(f"{t:16s} {len(rep['errors'])} errors  {len(rep['warnings'])} warnings  {rep['errors'][:2]}")
    os.makedirs(os.path.join(OUT, "gallery"), exist_ok=True)
    gallery(REFERENCE, os.path.join(OUT, "gallery", "calibrate.html"))
    return rows


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    opt = lambda k: a[a.index(k) + 1] if k in a else None
    if a[0] == "check":
        rep = check(a[1], opt("--brief"))
        sys.exit(1 if rep["errors"] else 0)
    elif a[0] == "new":
        new(a[1], opt("--brief") or os.path.join(HERE, "briefs", a[1] + ".json"))
    elif a[0] == "gallery":
        os.makedirs(os.path.join(OUT, "gallery"), exist_ok=True)
        print(gallery(a[1:], os.path.join(OUT, "gallery", "index.html")))
    elif a[0] == "calibrate":
        calibrate()
    elif a[0] == "promote":
        promote(a[1])
    else:
        sys.exit(__doc__)
