"""Put heart_art.json into figures-bio-physiology.js as the heart_section base (Fig 15.2), replacing the hand-drawn one."""
import json, sys
S = sys.path[0] + '/'
J = json.load(open(S + 'heart_art.json'))
p = r'C:/Users/namei/Downloads/projectAntigravity/app2/question_extract/frontend/notes/figures-bio-physiology.js'
js = open(p, encoding='utf-8').read()
a = js.index("    // The drawing: Servier Medical Art's frontal section") if 'HEART_ART' in js else js.index("    const HEART = {")
b0 = js.index("    add('heart_section', {", a)
b = js.index("\n    });\n", b0) + len("\n    });\n")
art = J['art'].replace('\\', '\\\\').replace("'", "\\'")
assert '`' not in art and '${' not in art
vx, vy, vw, vh = J['vb']
anchors = json.dumps(J['anchors'], separators=(',', ':'))
NEW = r'''    // The drawing: Servier Medical Art's frontal section with the conduction system ('Heart (5)', SMART heart
    // physiology kit, CC BY 4.0, credited in the figure), converted from its PowerPoint vectors by pptx2svg.py and tagged
    // part by part by heart_build.py (experiments/notes_gen/art). Shared chamber and wall shapes are split into the
    // chambers and septa with clipped copies; the pulmonary veins are added. Ids get the figure's prefix (@@), parts
    // its id (%%).
    const HEART_ART = '<<ART>>';
    const HV = [<<VB>>], HS = 620 / HV[3], HX = 196, HY = 8;     // art units → figure
    add('heart_section', {
        title: 'Section of the human heart: chambers, valves, great vessels and nodal tissue',
        W: 820, H: 660, cols: { left: 176, right: 676, top: 14, bottom: 650, bottomY: 656 },
        parts: {
            vena_cava: ['Vena cava', 'left'], sa_node: ['Sino-atrial node', 'left'], right_atrium: ['Right atrium', 'left'],
            av_node: ['Atrio-ventricular\nnode', 'left'], chordae_tendineae: ['*Chordae tendineae*', 'left'], right_ventricle: ['Right ventricle', 'left'],
            aorta: ['Aorta', 'right'], pulmonary_artery: ['Pulmonary artery', 'right'], pulmonary_veins: ['Pulmonary veins', 'right'],
            left_atrium: ['Left atrium', 'right'], bundle_of_his: ['Bundle of His', 'right'], left_ventricle: ['Left ventricle', 'right'],
            interventricular_septum: ['Interventricular\nseptum', 'right'], apex: ['Apex', 'right'],
            tricuspid_valve: ['Tricuspid valve', 'left'], bicuspid_valve: ['Bicuspid (mitral)\nvalve', 'right'], semilunar_valves: ['Semilunar valves', 'right'],
            purkinje_fibres: ['Purkinje fibres', 'right'], interatrial_septum: ['Inter-atrial septum', 'right'], av_septum: ['Atrio-ventricular\nseptum', 'left']
        },
        extras: ['purkinje_fibres'],
        default_labels: ['vena_cava', 'sa_node', 'right_atrium', 'av_node', 'chordae_tendineae', 'right_ventricle', 'aorta', 'pulmonary_artery',
            'pulmonary_veins', 'left_atrium', 'bundle_of_his', 'left_ventricle', 'interventricular_septum', 'apex'],
        draw(id, o = {}) {
            const ex = (o && o.extras) || new Set();
            let art = HEART_ART.replace(/@@/g, `${id}-`);
            // the book's figure has no Purkinje fibres: drawn only when asked for
            if (!ex.has('purkinje_fibres')) art = art.replace(/<path data-figpart="%%purkinje_fibres"[^>]*\/>/g, '');
            art = art.replace(/%%/g, `${id}:`);
            const T = ([x, y]) => [HX + (x - HV[0]) * HS, HY + (y - HV[1]) * HS];
            const A = <<ANCHORS>>;
            if (!ex.has('purkinje_fibres')) delete A.purkinje_fibres;
            Object.keys(A).forEach(k => { A[k] = A[k].map(T); });
            const svg = `<g transform="translate(${HX},${HY}) scale(${num(HS, 6)}) translate(${-HV[0]},${-HV[1]})">${art}</g>`
                + `<text x="812" y="654" text-anchor="end" style="font:9px sans-serif;fill:#8A8A8A">Adapted from Servier Medical Art (smart.servier.com), CC BY 4.0</text>`;
            return { svg, anchors: A };
        }
    });
'''.replace('<<ART>>', art).replace('<<VB>>', ', '.join(str(v) for v in J['vb'])).replace('<<ANCHORS>>', anchors)
js = js[:a] + NEW + js[b:]
open(p, 'w', encoding='utf-8').write(js)
print('ok', len(art))
