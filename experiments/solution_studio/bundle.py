"""Copy the studio into one flat folder for a claude.ai Artifact: python3 bundle.py OUT_DIR"""
import pathlib, re, shutil, sys
FRONT = pathlib.Path(__file__).resolve().parents[2] / 'frontend'
out = pathlib.Path(sys.argv[1]); shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
flat = lambda s: s.replace('../shared/', 'shared/').replace('../notes/', 'notes/')
for f in ['studio.css', 'studio.js', 'examples.js', 'boot.js', 'lab.html']:
    (out / f).write_text(flat((FRONT / 'solution_v3' / f).read_text()))
# the page itself is wrapped in a skeleton by the Artifact host: keep only the head contents and the body
page = flat((FRONT / 'solution_v3' / 'index.html').read_text())
head = re.search(r'<head>(.*)</head>', page, re.S).group(1)
head = re.sub(r'<meta charset[^>]*>\s*|<meta name="viewport"[^>]*>\s*', '', head)
head = head.replace('<title>', '<meta name="claude:viewport-fit-sides" content="cover">\n<title>', 1)
body = re.search(r'<body>(.*)</body>', page, re.S).group(1)
title = re.search(r'<title>.*?</title>', head).group(0)
head = head.replace(title, '')
(out / 'index.html').write_text(title + '\n' + head.strip() + '\n' + body.strip() + '\n')
NOTES = ['figures.js', 'math-core.js', 'figures-math.js', 'figures-math2.js', 'figures-math3.js', 'figures-math4.js', 'figures-math5.js',
         'figures-geom.js', 'figures-phys.js', 'figures-sci.js', 'figures.css']
for f in ['shared/qxexpr.js', 'shared/eqmotion.js', 'shared/longdiv.js', 'shared/mathmotion.js', 'shared/vendor/katex/katex.min.js',
          'shared/vendor/katex/katex.min.css'] + ['notes/' + n for n in NOTES]:
    (out / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy(FRONT / f, out / f)
(out / 'shared/vendor/katex/fonts').mkdir(exist_ok=True)
for w in (FRONT / 'shared/vendor/katex/fonts').glob('*.woff2'): shutil.copy(w, out / 'shared/vendor/katex/fonts' / w.name)
print(sum(1 for _ in out.rglob('*') if _.is_file()), 'files in', out)
