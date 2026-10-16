# <python with resvg-py> shoot.py -> out/<key>.png from out/<key>.svg (no browser needed)
# Like exemplar_figs/shoot.py, but a var() with a fallback (e.g. var(--fig-ruler, #EDEFF2)) uses that fallback;
# the old regex turned every unknown variable into dark ink, which hid the scale ticks.
import glob, os, re, resvg_py
HERE = os.path.dirname(os.path.abspath(__file__))
LIGHT = {"ink": "#22357A", "pencil": "#6B6F7A", "paper": "#FCFAF4", "fig-v": "#2B59C3", "fig-a": "#D0442F",
         "amber": "#A86A12", "green": "#1E7B4E", "red": "#C0392B"}
VAR = re.compile(r"var\(--([a-z0-9-]+)\s*(?:,\s*((?:[^()]|\([^()]*\))*))?\)")


def colour(m):
    name, fallback = m.group(1), m.group(2)
    return LIGHT.get(name) or (fallback.strip() if fallback else "#22357A")


for f in sorted(glob.glob(os.path.join(HERE, "figures", "redrawn", "*.svg"))):
    svg = open(f, encoding="utf-8").read().replace("currentColor", "#222")
    if "xmlns=" not in svg[:200]:
        svg = svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" style="background:#fff" ', 1)
    svg = VAR.sub(colour, svg).replace("Caveat, Kalam, cursive", "DejaVu Sans")
    png = resvg_py.svg_to_bytes(svg_string=svg, width=1200, background="white",
                                font_files=["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
                                font_family="DejaVu Sans", skip_system_fonts=True)
    open(f[:-4] + ".png", "wb").write(bytes(png))
    print(os.path.basename(f)[:-4], len(png))
