"""Write art_<name>.json into frontend/notes/figures-bio-art.js as ART.<key> (create the file if needed).

    python art_embed.py <name> <key> "<credit line>"
"""
import json, os, re, sys
S = sys.path[0] + '/'
P = r'C:/Users/namei/Downloads/projectAntigravity/app2/question_extract/frontend/notes/figures-bio-art.js'
name, key, credit = sys.argv[1], sys.argv[2], sys.argv[3]
J = json.load(open(S + f'art_{name}.json'))
HEAD = '''/* ==========================================================================
   Biology figure art adapted from openly licensed sources (public domain, CC0,
   CC BY), restyled to the book's look and tagged part by part. Each entry:
   {vb: [x, y, w, h] in its own units, art: svg markup with '@@' for the
   figure's id prefix and '%%' for its part prefix, anchors: {part: [[x, y]]},
   credit: the line the figure must show (empty for public domain)}.
   Built by experiments/notes_gen/art (art_build.py, art_embed.py); the bases
   that draw them are in figures-bio-cell.js. Load before it.
   ========================================================================== */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F) throw new Error('figures-bio-art.js needs figures.js loaded first');
    F.bio = F.bio || {};
    const ART = F.bio.art = F.bio.art || {};
/*ENTRIES*/
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);
'''
js = open(P, encoding='utf-8').read() if os.path.exists(P) else HEAD
art = J['art'].replace('\\', '\\\\').replace("'", "\\'")
assert '`' not in art and '${' not in art
entry = (f"    /*ART:{key}*/ART.{key} = {{ vb: {json.dumps(J['vb'])}, credit: {json.dumps(credit)}, anchors: {json.dumps(J['anchors'], separators=(',', ':'))},\n"
         f"        art: '{art}' }};/*END:{key}*/\n")
pat = re.compile(r'    /\*ART:' + key + r'\*/.*?/\*END:' + key + r'\*/\n', re.S)
js = pat.sub(lambda m: entry, js) if pat.search(js) else js.replace('/*ENTRIES*/', '/*ENTRIES*/\n' + entry.rstrip('\n'), 1)
open(P, 'w', encoding='utf-8').write(js)
print('ok', key, len(art), 'file', len(js))
