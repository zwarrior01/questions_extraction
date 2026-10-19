#!/usr/bin/env python3
import io
import fitz
from fontTools.ttLib import TTFont
from chem11_ch4 import download
from pathlib import Path
p=Path("/tmp/font_diag_ncert.pdf");download("https://ncert.nic.in/textbook/pdf/kech104.pdf",p)
with fitz.open(p) as doc:
  for xref in (519,520,511):
    item=doc.extract_font(xref)
    ft=TTFont(io.BytesIO(item[3]))
    gorder=ft.getGlyphOrder()
    best=(ft.getBestCmap() or {}) if 'cmap' in ft else {}
    rev={}
    for k,v in best.items():
      rev.setdefault(v,[]).append(k)
    print("EXTRACT",xref,item[:3],"cmap count",len(best),"name count",len(gorder))
    print("GLYPHS",[(i,v,rev.get(v)) for i,v in enumerate(gorder[:65])],flush=True)
    for c in ['c','C','T','F','o','v','V','a','1','7']:
      try:print("CODE",xref,repr(c),"mapping",best.get(ord(c)),flush=True)
      except:pass
  for i in (0,2,12):
    pg=doc[i]
    print("TRACE_PAGE",i+1,flush=True)
    for s in pg.get_texttrace():
      uu=''.join(chr(c[0]) if 32<=c[0]<0x110000 else '?' for c in s['chars'])
      if any(t in uu for t in ['FoYalent','Fhlorine','CHEMISTRY','7hus','diSole','Fharge','moleFular','the electrovalent','4.1.2']):
        print("TRACE",s["font"],"flags",s["flags"],"text",repr(uu[:150]),"glyphs",[(c[0],c[1]) for c in s["chars"][:35]],flush=True)
