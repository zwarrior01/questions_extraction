#!/bin/sh
# flat.sh in.svg out.svg : flatten via _ref/flatten.html in headless Edge
cp "$1" /c/Users/namei/Downloads/projectAntigravity/app2/question_extract/frontend/notes/_ref/_in.svg
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --user-data-dir="$(cygpath -w "$(pwd)/edgeprof")" --no-first-run --disable-gpu --virtual-time-budget=8000 --dump-dom "http://localhost:8010/notes/_ref/flatten.html?f=_in.svg&t=$(date +%s)" 2>/dev/null > _dump.html
python -c "
import html,re,sys
s=open('_dump.html',encoding='utf-8').read(); m=re.search(r'<textarea id=\"out\">(.*?)</textarea>',s,re.S)
open(sys.argv[1],'w',encoding='utf-8').write(re.sub(r's(inkscape|sodipodi|nsd+):[w-]+="[^"]*"','',html.unescape(m.group(1)))); print(sys.argv[1], len(m.group(1)), re.search(r'<title>(.*?)</title>',s).group(1) if '<title>' in s else '')
" "$2"
