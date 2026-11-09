"""Can another model author a NEW figure tool that matches ours? Same brief, same kit, same QA, side by side.

  python figauthor/run.py kit                              write figauthor/AUTHORING_KIT.md (built from figtools.js)
  python figauthor/run.py ask <tag> <model> <effort>       the model writes each tool in briefs.json -> out/<tag>/<Tool>.js
  python figauthor/run.py claude                           Claude's reference tools (claude/tools.js) -> out/claude/<Tool>.js
  python figauthor/run.py qa <tag> ...                     build one player per tool, headless QA, screenshots -> out/<tag>/
"""
import json
import os
import re
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
BRIEFS = json.load(open(os.path.join(HERE, "briefs.json")))
FIGJS = open(os.path.join(ROOT, "figtools.js")).read()
MANIFEST = json.load(open(os.path.join(ROOT, "figtools.json")))
EXAMPLES = ["Capillary", "HydraulicLift", "Drops"]

RULES = """# Writing a figure tool for the wordless solution player

A figure tool is ONE JavaScript class that draws a schematic textbook figure as SVG. It is reused for every question
of its kind: the solving program binds the question's quantities to the tool's SLOTS (named parts), and the player
colours each slot's part in its quantity's colour, writes its label ("r = 8 m", "h = ?") and lights it up together
with the same quantity everywhere on the page. You write the drawing once; it must look like the examples below.

## The contract
- `class <Name> extends FigBase { constructor(host, P) { super(host, P, W, H); } draw(s) { ... } }` with the W, H of
  the brief (SVG user units; the player scales it).
- `draw(s)` starts with `this.begin(); if (!s.show) return this.end();` and ends with `this.end();`.
  `s` is the state: `this.on(s, slot)` is true when that slot is bound and shown.
- Draw with `sv(tag, attrs, this.g)` (SVG elements), and the helpers of FigBase: `this.arrow(x1, y1, x2, y2, cls, width,
  head, color)`, `this.dim(x1, y1, x2, y2, cls)` (a dimension line with two arrow heads), `this.dashed(x1, y1, x2, y2,
  color, opacity)`, `this.liquid(x, y, w, h, color, opacity)`, `this.walls(points, width)`. `P2(points)` makes an
  SVG points string. `this.num(s, slot)` is the number a slot shows, or null while unknown (use it only when the
  geometry must follow a value, e.g. which energy level).
- A slot's part: draw it when `this.on(s, slot)`, with `class: this.cls(slot)` and `"var(--c)"` as its stroke or fill
  (that is its quantity's colour). Parts that belong to no slot use the neutral colours below.
- EVERY slot gets exactly one label call, next to its part: `this.lab(s, slot, x, y, ax, ay)` (x, y = the anchor in
  user units; ax, ay = where the anchor sits on the label in %: -50, -50 centres it; 0, -50 puts the label to the
  right of the anchor; -100, -50 to the left). Labels are KaTeX and are moved automatically to avoid overlaps and
  stay inside the figure, but put them where they belong and where there is room.
- Never write values or quantity names as SVG text: labels do that. Small fixed marks that are part of the drawing
  (an axis letter, "n = 1") may be `sv("text", ...)` with fill MUTE, font-size 15 to 18.

## The look
- Dark background (#161a23): strokes and walls in WALL (#c9ced6) 2–4 wide; muted parts in MUTE (#8a8f98); ink INK
  (#e8e8e8); water WATER/WATERE, oil OIL (all are global constants). No gradients, filters, images, fonts or CSS.
- Schematic and clean like a textbook figure: few shapes, generous spacing, nothing touching the edges (keep 16
  units of margin), parts big enough to see on a phone (the figure is about 360 px wide there).
- Deterministic: no Math.random (use fixed sequences such as (i * 0.7548776662) % 1 for scattered particles).
- Geometry is fixed (values are shown by labels), unless the brief says the drawing must follow a value.

## The shared base class (already loaded; do not repeat it)
```javascript
{base}
```

## Three finished tools (match this quality and style)
{examples}

## Your answer
Only the JavaScript class, in one ```javascript code block. No other text.
"""


def section(name):
    m = re.search(r"// -{10,} " + name + r"\n(class " + name + r" .*?\n})\n", FIGJS, re.S)
    return m.group(1)


def kit():
    base = FIGJS[FIGJS.index("const NS"): FIGJS.index("// ---------------------------------------------------------------- Cylinder")].strip()
    ex = []
    for name in EXAMPLES:
        slots = {k: f"{v['label']} ({v['unit'] or 'no unit'})" for k, v in MANIFEST["tools"][name]["slots"].items()}
        ex.append(f"### {name}: {MANIFEST['tools'][name]['summary']}\nslots: " + json.dumps(slots, ensure_ascii=False) +
                  "\n```javascript\n" + section(name) + "\n```\n")
    text = RULES.replace("{base}", base).replace("{examples}", "\n".join(ex))
    open(os.path.join(HERE, "AUTHORING_KIT.md"), "w").write(text)
    return text


def brief_text(b):
    slots = "\n".join(f"- `{k}`: {v['label']} ({v['unit'] or 'no unit'}), e.g. label \"{v['symbol']} = {v['value']}\"" for k, v in b["slots"].items())
    return (f"Write the figure tool `{b['tool']}`: {b['summary']}.\nCanvas: W = {b['size'][0]}, H = {b['size'][1]}.\n"
            f"What to draw: {b['draw']}\nSlots (every one gets a part and a label):\n{slots}")


def extract_js(txt, name):
    m = re.search(r"```(?:javascript|js)?\s*\n(.*?)```", txt, re.S)
    code = (m.group(1) if m else txt).strip()
    return code if ("class " + name) in code else None


def ask(tag, model, effort):
    sys.path.insert(0, os.path.expanduser("~/projects/questions_extraction"))
    from dotenv import load_dotenv
    load_dotenv(os.path.expanduser("~/projects/questions_extraction/.env"))
    load_dotenv(os.path.expanduser("~/projects/questions_extraction/backend/.env"))
    from backend.services.llm_providers import get_chat_client
    k = kit()
    out = os.path.join(HERE, "out", tag)
    os.makedirs(out, exist_ok=True)
    meta = model.startswith(("muse", "llama"))

    def one(b):
        t0 = time.perf_counter()
        try:
            r = get_chat_client("meta" if meta else "openai").chat.completions.create(
                model=model, reasoning_effort=effort, max_completion_tokens=32000,
                messages=[{"role": "system", "content": k}, {"role": "user", "content": brief_text(b)}])
            txt, usage = r.choices[0].message.content or "", {"in": r.usage.prompt_tokens, "out": r.usage.completion_tokens}
        except Exception as e:
            txt, usage = "", {"error": f"{type(e).__name__}: {str(e)[:200]}"}
        usage["s"] = round(time.perf_counter() - t0, 1)
        open(os.path.join(out, b["tool"] + ".raw.txt"), "w").write(txt)
        js = extract_js(txt, b["tool"])
        if js:
            open(os.path.join(out, b["tool"] + ".js"), "w").write(js)
        return b["tool"], bool(js), usage
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(one, BRIEFS))
    json.dump({t: {"code": ok, **u} for t, ok, u in res}, open(os.path.join(out, "usage.json"), "w"), indent=1)
    for t, ok, u in res:
        print(tag, t, "code" if ok else "NO CODE", u)


def claude():
    src = open(os.path.join(HERE, "claude", "tools.js")).read()
    out = os.path.join(HERE, "out", "claude")
    os.makedirs(out, exist_ok=True)
    for b in BRIEFS:
        open(os.path.join(out, b["tool"] + ".js"), "w").write(section_from(src, b["tool"]))


def section_from(src, name):
    m = re.search(r"(class " + name + r" .*?\n})\n", src, re.S)
    return m.group(1)


def spec(b):
    from wsp.colors import PALETTE
    from wsp.units import unit_tex
    cols = list(PALETTE.values())
    vars_, given, bind, st = {}, {}, {}, {"show": 1, "labels": 1}
    for i, (slot, m) in enumerate(b["slots"].items()):
        qid = "q" + str(i)
        vars_[qid] = {"tex": m["symbol"], "color": cols[i % len(cols)], "unit": unit_tex(m["unit"]), "part": None}
        given[qid] = [m["value"], unit_tex(m["unit"])]
        bind[slot] = qid
        st["show_" + slot] = 1
        st["val_" + qid] = m["value"]
    return {"id": b["tool"], "subject": "figure", "tabTex": b["tool"], "question": b["summary"], "marks": [], "vars": vars_,
            "given": given, "figure": {"type": b["tool"], "bind": bind, "state": {}},
            "steps": [{"icon": "given", "hold": 500, "acts": [{"chips": list(vars_)}, {"fig": st, "dur": 10}]}], "answers": {}}


def qa(tag):
    import build as B
    from wsp.qa import check_problem, shot
    res = {}
    for b in BRIEFS:
        name = b["tool"]
        out = os.path.join(HERE, "out", tag, name)
        jsf = os.path.join(HERE, "out", tag, name + ".js")
        if not os.path.exists(jsf):
            res[name] = {"problems": ["no code"]}
            continue
        os.makedirs(out, exist_ok=True)
        for f in ("engine.js", "index.html"):
            shutil.copy2(os.path.join(ROOT, f), out)
        open(os.path.join(out, "figtools.js"), "w").write(FIGJS + "\n" + open(jsf).read() + f"\nFIGS.{name} = {name};\n")
        open(os.path.join(out, "problems.js"), "w").write("const PROBLEMS = " + json.dumps([spec(b)], ensure_ascii=False) + ";\n")
        B.vendor(out)
        r = check_problem(out, name, 1)
        shot(out, f"p={name}&step=0", os.path.join(HERE, "out", tag, name + ".png"), budget=9000)
        shot(out, f"p={name}&step=0", os.path.join(HERE, "out", tag, name + ".phone.png"), w=600, h=860, budget=14000, phone=True)
        res[name] = {"problems": r["problems"]}
        print(tag, name, "OK" if not r["problems"] else "QA: " + "; ".join(r["problems"])[:400])
    json.dump(res, open(os.path.join(HERE, "out", tag, "qa.json"), "w"), indent=1)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "kit":
        print(len(kit()), "characters")
    elif cmd == "ask":
        ask(*sys.argv[2:5])
    elif cmd == "claude":
        claude()
    elif cmd == "qa":
        for t in sys.argv[2:]:
            qa(t)
