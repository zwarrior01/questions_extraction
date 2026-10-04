"""Fetch one sample photo per element from images-of-elements.com and record its credit.

The site's images are CC BY 3.0 "unless otherwise noted"; credit is a link to the element page. Each page says in
the caption above its main image when that image is something else:
  "This is only an illustration, not X itself."  -> status "imitation" (never shown as the real element)
  "... the image is public domain" / "photo: public domain"  -> status "external", licence "public domain"
  any other "photo:" / "image:" credit  -> status "external", licence as written (checked by hand in the report)
Elements without a page or without a photo get status "none".

  python experiments/notes_gen/chem/fetch_photos.py            # fetch what is missing, then rebuild photos.json
  python experiments/notes_gen/chem/fetch_photos.py --refresh  # fetch every page again

Writes frontend/notes/data/elements/photos/<Z>-<Sym>.webp (400 px, the site's own size) and
experiments/notes_gen/chem/sources/photos.json (read by build_elements.py).
"""
import html
import io
import json
import re
import sys
import time
from pathlib import Path

import requests
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SRC = HERE / 'sources'
RAW = SRC / 'ioe_pages'                       # cached element pages (HTML)
OUT = ROOT / 'frontend' / 'notes' / 'data' / 'elements' / 'photos'
SITE = 'https://images-of-elements.com/'
UA = {'User-Agent': 'Mozilla/5.0 (QX periodic table, education; credit links back to each element page)'}

# the site's page names where they differ from PubChem's (US) element names
PAGE_NAME = {'Aluminum': 'aluminium', 'Cesium': 'caesium'}


def text_of(fragment):
    fragment = re.sub(r'<script.*?</script>', ' ', fragment, flags=re.S)
    return html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', fragment))).strip()


def parse_page(page, z, sym, name):
    """(main image path, alt, caption). The caption is the text between the page's header line
    ("11 Na Sodium Alkali metal, mass: …, abundance rank …") and the main image."""
    m = re.search(r'<img src="(s/[^"]+\.(?:jpg|png))"[^>]*alt="([^"]*)"', page)
    if not m:
        return None, None, ''
    before = text_of(page[max(0, m.start() - 2500):m.start()])
    head = before.rfind(f'{z} {sym} {name}')
    cap = before[head:] if head >= 0 else before
    for pat in (r'(?i)abundance rank \(earth/space\): \S+', r'(?i)no stable and no natural isotopes\.',
                r'(?i)isotopes?\b[^.]*\.'):
        parts = re.split(pat, cap, maxsplit=1)
        if len(parts) == 2:
            cap = parts[1]
            break
    cap = cap.replace('Click image to magnify.', '').strip()
    return m.group(1), m.group(2), cap


def classify(caption, name, img):
    """(status, licence, usable). Only 'usable' photos may be shown; imitations only as labelled illustrations."""
    c = caption.lower()
    if 'transactinoid' in img:
        return 'none', None, False                     # the site's placeholder logo, not a photo
    if 'only an illustration' in c or 'not ' + name.lower() + ' itself' in c or 'imitation' in c:
        return 'imitation', 'CC BY 3.0', True
    if 'public domain' in c:
        return 'external', 'public domain', True
    m = re.search(r'(cc[- ]by(?:[- ]sa)?[- ]?\d(?:\.\d)?)', c)
    if m:
        return 'external', m.group(1).upper().replace('-', ' '), True
    if '©' in caption or 'copyright' in c or 'courtesy' in c:
        return 'external', 'copyright holder named in the caption: permission not checked', False
    return 'real', 'CC BY 3.0', True


def main():
    refresh = '--refresh' in sys.argv
    RAW.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    rows = json.load(open(SRC / 'pubchem_periodictable.json'))['Table']['Row']
    els = [(int(r['Cell'][0]), r['Cell'][1], r['Cell'][2]) for r in rows]
    s = requests.Session()
    s.headers.update(UA)
    credits = []
    for z, sym, name in els:
        slug = PAGE_NAME.get(name, name.lower())
        cache = RAW / f'{slug}.html'
        page_url = f'{SITE}{slug}.php'
        if refresh or not cache.exists():
            r = s.get(page_url, timeout=40)
            time.sleep(1.0)
            cache.write_text(r.text if r.status_code == 200 else '', encoding='utf8')
        page = cache.read_text(encoding='utf8')
        img, alt, cap = parse_page(page, z, sym, name) if page else (None, None, '')
        rec = {'z': z, 'symbol': sym, 'page': page_url if page else None, 'image_url': None, 'alt': alt,
               'caption': cap, 'status': 'none', 'licence': None, 'usable': False, 'file': None}
        status, lic, usable = classify(cap, name, img) if img else ('none', None, False)
        dest = OUT / f'{z}-{sym}.webp'
        if status == 'none' or not usable:
            dest.unlink(missing_ok=True)               # keep no copy of a picture we may not use
        if img:
            rec.update(image_url=SITE + img, status=status, licence=lic, usable=usable)
        if img and usable:
            if refresh or not dest.exists():
                r = s.get(SITE + img, timeout=40)
                time.sleep(0.5)
                r.raise_for_status()
                im = Image.open(io.BytesIO(r.content)).convert('RGB')
                if im.width > 400:
                    im = im.resize((400, round(im.height * 400 / im.width)), Image.LANCZOS)
                im.save(dest, 'WEBP', quality=80, method=6)
            rec['file'] = f'photos/{dest.name}'
            rec['bytes'] = dest.stat().st_size
        credits.append(rec)
        print(z, sym, rec['status'], rec['licence'] or '', '|', cap[:90])
    json.dump(credits, open(SRC / 'photos.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    from collections import Counter
    print(Counter(c['status'] for c in credits))


if __name__ == '__main__':
    main()
