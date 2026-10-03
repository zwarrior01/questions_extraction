"""Rebuild er_min.svg from er_restyled.svg and swap the ER_ART string in figures-bio-cell.js."""
import re, sys
S = sys.path[0] + '/'
s = open(S + 'er_restyled.svg', encoding='utf-8').read()
s = re.sub(r'<metadata.*?</metadata>', '', s, flags=re.S)
for _ in range(3):
    used = set(re.findall(r'url\(#([^)]+)\)', s)) | set(re.findall(r'href="#([^"]+)"', s))
    s = re.sub(r'<(linearGradient|radialGradient|clipPath|filter|pattern)\b[^>]*\bid="([^"]+)"[^>]*?(/>|>.*?</\1>)',
               lambda m: m.group(0) if m.group(2) in used else '', s, flags=re.S)
# round path data only: transforms and gradient coordinates keep full precision
s = re.sub(r' d="([^"]*)"', lambda m: ' d="' + re.sub(r'(\d*\.\d)\d+', r'\1', m.group(1)) + '"', s)
s = re.sub(r'\s+', ' ', s)
open(S + 'er_min.svg', 'w', encoding='utf-8').write(s)
inner = s[s.index('>', s.index('<svg')) + 1:s.rindex('</svg>')].strip()
inner = re.sub(r'\bxlink:href=', 'href=', inner)
inner = re.sub(r'\bid="([^"]+)"', r'id="@@\1"', inner)
inner = re.sub(r'url\(#([^)]+)\)', r'url(#@@\1)', inner)
inner = re.sub(r'href="#([^"]+)"', r'href="#@@\1"', inner)
inner = re.sub(r'\s(inkscape|sodipodi|ns\d+):[\w-]+="[^"]*"', '', inner)
assert '`' not in inner and '${' not in inner
art = inner.replace('\\', '\\\\').replace("'", "\\'")
p = r'C:/Users/namei/Downloads/projectAntigravity/app2/question_extract/frontend/notes/figures-bio-cell.js'
js = open(p, encoding='utf-8').read()
a = js.index("    const ER_ART = '") + len("    const ER_ART = '")
b = js.index("';\n", a)
js = js[:a] + art + js[b:]
open(p, 'w', encoding='utf-8').write(js)
print('art', len(art))
