"""Build the wordless solution player: python build.py <out_dir>  (also writes test.html / phone.html for headless QA)."""
import os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
# KaTeX: the copy kept in the repository (vendor/katex), so the player builds on any machine
KX = os.environ.get("KATEX_DIST") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor", "katex")


def main(out):
    os.makedirs(out, exist_ok=True)
    for f in ("engine.js", "figs.js", "problems.js", "index.html"):
        shutil.copy2(os.path.join(HERE, f), out)
    vendor(out)


def vendor(out):
    """KaTeX (woff2 fonts only) and the test pages, next to index.html in out"""
    kd = os.path.join(out, "katex"); os.makedirs(os.path.join(kd, "fonts"), exist_ok=True)
    shutil.copy2(os.path.join(KX, "katex.min.js"), kd)
    css = open(os.path.join(KX, "katex.min.css")).read()
    css = re.sub(r",url\(fonts/[^)]+\.woff\) format\(\"woff\"\),url\(fonts/[^)]+\.ttf\) format\(\"truetype\"\)", "", css)
    open(os.path.join(kd, "katex.min.css"), "w").write(css)
    for f in os.listdir(os.path.join(KX, "fonts")):
        if f.endswith(".woff2"): shutil.copy2(os.path.join(KX, "fonts", f), os.path.join(kd, "fonts"))
    body = open(os.path.join(out, "index.html")).read()
    open(os.path.join(out, "test.html"), "w").write('<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1"></head><body>' + body + "</body></html>")
    open(os.path.join(out, "phone.html"), "w").write("""<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:#333}iframe{border:0;width:390px;height:844px;display:block}</style></head>
<body><iframe id="f"></iframe><script>
document.getElementById("f").src = "test.html" + location.search;
setTimeout(() => { let t = "NO-QA"; try { const e = document.getElementById("f").contentDocument.getElementById("qa"); if (e) t = e.textContent; } catch (x) { t = "ERR " + x; }
  const p = document.createElement("pre"); p.id = "qa"; p.textContent = t; document.body.appendChild(p); }, 7000);
</script></body></html>""")


if __name__ == "__main__":
    main(sys.argv[1])
