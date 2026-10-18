/* SadhanaPath / QXFigures — Mechanical Properties of Solids (NCERT XI §8).
 * Reusable parametric physics figure tools for notes and question mode.
 * Browser: load AFTER figures.js + figures-phys.js.
 * Node: require('./figures.js'); require('./figures-phys.js'); require('./figures-elasticity.js').
 * Visual distortions are deliberately exaggerated for teaching, never to scale.
 */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.kit || !F.register) throw new Error('Elasticity figures require QXFigures figures.js');
    const { esc, num, checkParams, defs } = F.kit;
    const PI = Math.PI;
    const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
    const n = (x, d = 1) => num(x, d);
    const physFmt = (v, unit = '') => {
        if (!Number.isFinite(v)) return '—';
        const a = Math.abs(v), s = (a !== 0 && (a < 0.01 || a >= 1e5)) ? v.toExponential(2).replace('e+', ' × 10^').replace('e-', ' × 10^-') : n(v, a >= 100 ? 0 : a >= 10 ? 2 : 4);
        return s + (unit ? ' ' + unit : '');
    };
    const S = (x, y, t, opts = '') => `<text x="${n(x)}" y="${n(y)}" font-size="19" style="fill:var(--ink)" ${opts}>${esc(t)}</text>`;
    const L = (a, b, c, d, color = 'ink', w = 2, dash = '') => `<line x1="${n(a)}" y1="${n(b)}" x2="${n(c)}" y2="${n(d)}" style="stroke:var(--${color === 'v' ? 'fig-v' : color === 'a' ? 'fig-a' : color});stroke-width:${w}"${dash ? ` stroke-dasharray="${dash}"` : ''}/>`;
    const G = (id, name, code) => `<g data-figpart="${esc(id)}:${esc(name)}">${code}</g>`;
    const rect = (x, y, w, h, fill = 'var(--sticky)') => `<rect x="${n(x)}" y="${n(y)}" width="${n(w)}" height="${n(h)}" rx="3" style="fill:${fill};stroke:var(--ink)" stroke-width="2.1"/>`;
    const path = (d, color = 'v', width = 2.7, dash = '') => `<path d="${d}" style="fill:none;stroke:var(--fig-${color},var(--ink));stroke-width:${width}" stroke-linecap="round" stroke-linejoin="round"${dash ? ` stroke-dasharray="${dash}"` : ''}/>`;
    const linePath = (coords, color, width) => path('M' + coords.map(([x, y]) => `${n(x)},${n(y)}`).join(' L'), color, width);
    const arr = (id, x1, y1, x2, y2, color = 'a', width = 3) => `<line x1="${n(x1)}" y1="${n(y1)}" x2="${n(x2)}" y2="${n(y2)}" style="stroke:var(--${color === 'a' ? 'fig-a' : color === 'v' ? 'fig-v' : color});stroke-width:${width}" marker-end="url(#${esc(id)}-${esc(color)})"/>`;
    const svg = (id, w, h, art, label, parts = []) => `<svg data-fig="${esc(id)}" class="fig-phys fig-elasticity" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(label)}" font-family="Caveat, Kalam, cursive">${defs(id)}<metadata data-answer-key="${esc(JSON.stringify(parts.map((p, i) => ({n: i + 1, part: p[0], text: p[1]}))))}"></metadata>${art}</svg>`;
    const reg = (name, definition) => F.register(name, { subjects: ['Physics'], pack: 'phys', ...definition });
    const opt = { type: 'boolean', desc: 'false: hide numeric given-value annotations in fixed question figures' };
    const vl = p => p.values !== false;
    const annotate = (id, s) => {
        const words = s.split(' '), lines = [''];
        for (const word of words) { let i = lines.length - 1; if ((lines[i] + ' ' + word).length > 64) { lines.push(word); } else lines[i] += (lines[i] ? ' ' : '') + word; }
        return G(id, 'schematic-note', lines.slice(0, 2).map((line, i) => `<text x="22" y="${307 + i*17}" font-size="14" style="fill:var(--pencil)">${esc(line)}</text>`).join(''));
    };
    const xx = (x, y, w, h) => `M${x},${y} h${w} v${h} h${-w} Z`;

    // 1 — NCERT Fig 8.1 (tension, compression, shearing and hydraulic stress)
    const modenames = ['tension', 'compression', 'shear', 'hydraulic'];
    const modeOf = p => p.mode || modenames[p.mode_index == null ? 0 : Math.round(p.mode_index)] || 'tension';
    reg('elastic_stress_modes', {
        title: 'How forces deform a solid',
        use_when: 'Types of stress/strain in NCERT Fig. 8.1: tensile, compressive, shearing, hydraulic.',
        params: {
            mode: { type: 'string', enum: modenames }, mode_index: { type: 'number', min: 0, max: 3, desc: '0=tension,1=compression,2=shear,3=hydraulic; for live mode selector' },
            force_N: { type: 'number', required: true, min: 0 }, area_m2: { type: 'number', required: true, min: 1e-12 },
            length_m: { type: 'number', min: 1e-9 }, deltaL_m: { type: 'number', min: 0 }, shift_m: { type: 'number', min: 0 },
            volume_m3: { type: 'number', min: 1e-12 }, deltaV_m3: { type: 'number' }, values: opt
        },
        parts: 'body, forces, original, deformed, strain, schematic-note',
        example: { mode_index: 0, force_N: 90, area_m2: 0.004, length_m: 2, deltaL_m: 0.008, shift_m: 0.006, volume_m3: 0.02, deltaV_m3: -0.0002 },
        controls: [
            { param: 'mode_index', label: 'Stress mode', min: 0, max: 3, step: 1, names: ['Tension', 'Compression', 'Shear', 'Hydraulic'] },
            { param: 'force_N', label: 'Applied force', min: 0, max: 200, step: 10, unit: 'N' },
            { param: 'deltaL_m', label: 'Change in length', min: 0, max: 0.025, step: 0.001, unit: 'm' }
        ],
        validate(p) {
            const errors = checkParams(this.params, p);
            if (p.mode && p.mode_index != null) errors.push('specify mode OR mode_index, not both');
            if (modeOf(p) !== 'hydraulic' && !p.length_m) errors.push('length_m is needed for linear/shear strain');
            if (modeOf(p) === 'hydraulic' && !p.volume_m3) errors.push('volume_m3 is needed for volume strain');
            return errors;
        },
        compute(p) {
            const mode = modeOf(p), stress_Pa = p.force_N / p.area_m2;
            const strain = mode === 'hydraulic' ? (p.deltaV_m3 || 0) / p.volume_m3 : mode === 'shear' ? (p.shift_m || 0) / p.length_m : ((mode === 'compression' ? -1 : 1) * (p.deltaL_m || 0)) / p.length_m;
            return { mode, stress_Pa, strain, compressive: mode === 'compression' || mode === 'hydraulic' };
        },
        readout(p) {
            const c = this.compute(p);
            return [['Mode', c.mode], ['Applied stress / pressure', physFmt(c.stress_Pa, 'Pa')], ['Relevant strain', physFmt(c.strain)], ['Note', c.mode === 'hydraulic' ? 'volume strain ΔV/V is negative under compression' : 'linear/shear deformation is schematic', 'note']];
        },
        render(p, id, label) {
            const m = modeOf(p), v = vl(p); let s = '';
            const header = { tension: 'Longitudinal tension', compression: 'Longitudinal compression', shear: 'Tangential shear', hydraulic: 'All-round pressure' }[m];
            s += S(24, 32, header, 'font-size="25" font-weight="700"');
            const cx = 290, cy = 160, x = 214, y = 92, bw = 152, bh = 124;
            if (m === 'hydraulic') {
                s += G(id, 'original', `<circle cx="${cx}" cy="${cy}" r="79" style="fill:none;stroke:var(--pencil)" stroke-width="2" stroke-dasharray="7 6"/>`);
                s += G(id, 'deformed', `<circle cx="${cx}" cy="${cy}" r="62" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2.5"/>`);
                for (let k = 0; k < 8; k++) { const a = 2 * PI * k / 8, xa = cx + 115 * Math.cos(a), ya = cy + 115 * Math.sin(a), xb = cx + 84 * Math.cos(a), yb = cy + 84 * Math.sin(a); s += G(id, 'forces', arr(id, xa, ya, xb, yb, 'a', 2.5)); }
                s += G(id, 'strain', S(410, 104, 'ΔV < 0') + S(390, 138, 'V decreases'));
            } else {
                s += G(id, 'original', `<rect x="${x}" y="${y}" width="${bw}" height="${bh}" style="fill:none;stroke:var(--pencil)" stroke-width="2" stroke-dasharray="7 6"/>`);
                if (m === 'shear') {
                    const shift = clamp((p.shift_m || 0) * 6000, 14, 52);
                    s += G(id, 'deformed', `<polygon points="${x+shift},${y} ${x+bw+shift},${y} ${x+bw},${y+bh} ${x},${y+bh}" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2.5"/>`);
                    s += G(id, 'forces', arr(id, x + bw/2 + shift, y-26, x+bw+shift+45,y-26,'a') + arr(id,x+bw/2,y+bh+25,x+20,y+bh+25,'a'));
                    s += G(id, 'strain', S(x+bw+shift+50,y+14,'Δx') + S(42,260,'γ ≈ Δx/L'));
                } else {
                    const delta = clamp((p.deltaL_m || 0) * 1600, 10, 48);
                    const nx = m === 'tension' ? x - delta / 2 : x + delta / 2, nw = m === 'tension' ? bw + delta : bw - delta;
                    s += G(id, 'deformed', rect(nx, y, nw, bh));
                    const d = m === 'tension' ? 1 : -1;
                    s += G(id, 'forces', arr(id, x - 18 - d*14, cy, x - 18 - d*65, cy,'a') + arr(id,x+bw+18+d*14,cy,x+bw+18+d*65,cy,'a'));
                    s += G(id, 'strain', S(34,264,`ε = ΔL / L`) + S(380,83,m === 'tension' ? 'length increases' : 'length decreases'));
                }
            }
            s += G(id, 'body', S(24,57, v ? `F = ${n(p.force_N, 0)} N` : 'F', 'font-size="18"'));
            s += annotate(id, 'Deformation is magnified; visual distances are not to scale.');
            return svg(id, 580, 350, s, label || header, [['original','initial outline'],['deformed','body under stress'],['forces','applied force'],['strain','change in dimension']]);
        }
    });

    // 2 — Young's modulus lab: direct numerical computation; drawn wire exaggerates extension.
    reg('tensile_wire_lab', {
        title: 'Stretch a wire — Young’s modulus',
        use_when: 'Young’s modulus, stress = F/A, strain = ΔL/L, ΔL = FL/(πr²Y); student-controlled wire comparisons.',
        params: {
            force_N: { type: 'number', required: true, min: 0 }, length_m: { type: 'number', required: true, min: 0.01 },
            radius_mm: { type: 'number', required: true, min: 0.1 }, youngs_modulus_GPa: { type: 'number', required: true, min: 1 }, values: opt
        },
        parts: 'support, wire, original, extension, force, radius, schematic-note',
        example: { force_N: 100, length_m: 2, radius_mm: 0.8, youngs_modulus_GPa: 200 },
        controls: [
            { param: 'force_N', label: 'Force', min: 0, max: 240, step: 10, unit: 'N' },
            { param: 'length_m', label: 'Original length', min: 0.5, max: 4, step: 0.25, unit: 'm' },
            { param: 'radius_mm', label: 'Wire radius', min: 0.4, max: 1.6, step: 0.1, digits: 1, unit: 'mm' },
            { param: 'youngs_modulus_GPa', label: 'Young’s modulus', min: 40, max: 220, step: 10, unit: 'GPa' }
        ],
        validate(p) { return checkParams(this.params, p); },
        compute(p) {
            const r = p.radius_mm / 1000, Y = p.youngs_modulus_GPa * 1e9;
            const A = PI * r * r, sigma = p.force_N / A, epsilon = sigma / Y;
            return { area_m2: A, stress_Pa: sigma, strain: epsilon, extension_m: epsilon * p.length_m };
        },
        readout(p) {
            const c = this.compute(p);
            return [['A = πr²', physFmt(c.area_m2, 'm²')], ['σ = F/A', physFmt(c.stress_Pa / 1e6, 'MPa')], ['ε = σ/Y', physFmt(c.strain)], ['ΔL = FL/AY', physFmt(c.extension_m * 1000, 'mm')]];
        },
        render(p,id,label) {
            const c=this.compute(p), v=vl(p), cx=280, y0=65, y1=220;
            const px = clamp(c.extension_m * 30000, 0, 46);
            let s=S(20,32,'Young’s modulus: stretch a wire','font-size="26" font-weight="700"');
            s+=G(id,'support',`<rect x="218" y="49" width="124" height="16" rx="3" style="fill:var(--pencil)"/>`);
            s+=G(id,'original',L(cx-17,y0+4,cx-17,y1,'pencil',2,'5 5') + S(cx-28,245,'original','font-size="16" text-anchor="end"'));
            s+=G(id,'wire',L(cx,y0+4,cx,y1+px,'ink',clamp(p.radius_mm*3,2,7)));
            s+=G(id,'force',arr(id,cx,y1+px+12,cx,y1+px+55,'a')+S(cx+19,y1+px+49,v?`F = ${n(p.force_N,0)} N`:'F'));
            s+=G(id,'extension',L(cx+42,y1,cx+42,y1+px,'amber',2)+S(cx+58,y1+px+8,'ΔL','font-size="22"'));
            s+=G(id,'radius',`<circle cx="450" cy="146" r="41" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2"/>${L(450,146,491,146,'v',2.8)}${S(450,137,'cross-section','font-size="17" text-anchor="middle"')}${S(461,170,v?`r=${n(p.radius_mm,1)} mm`:'r','font-size="17"')}`);
            s+=G(id,'wire',S(53,110,v?`L = ${n(p.length_m,2)} m`:'L')+S(53,142,v?`Y = ${n(p.youngs_modulus_GPa,0)} GPa`:'Y'));
            s+=annotate(id,'Extension drawn larger than actual (not to scale). Linear elastic range assumed.');
            return svg(id,580,332,s,label||'Tensile wire under load',[['wire','wire'],['force','applied load'],['extension','elongation'],['radius','cross-sectional radius']]);
        }
    });

    // 3 — NCERT §§8.4 & 8.5 metal, soft tissue, and exercise curve comparisons.
    const pointsMetal=[[0,0],[0.22,0.38],[0.36,0.6],[0.50,0.62],[0.72,0.86],[1,0.56]];
    reg('material_stress_strain', {
        title: 'Stress–strain curve and unloading',
        use_when: 'Elastic, yield, plastic, ultimate strength and fracture (Fig. 8.2); nonlinear tissue and graph exercise comparisons.',
        params: {
            mode: { type: 'string', enum: ['metal','tissue','compare'], desc: 'metal | tissue (qualitative) | compare two specimens' },
            mode_index: { type: 'number', min: 0, max: 2, desc: '0=metal,1=tissue,2=compare: live selection' },
            stage: { type: 'number', min: 0, max: 5, desc: 'which metal curve stage to highlight' },
            unloading: { type: 'boolean', desc: 'show elastic unloading from the plastic region' },
            values: opt
        },
        parts: 'axes, curve, linear-region, yield, ultimate, fracture, unloading, permanent-set, schematic-note',
        example: { mode_index: 0, stage: 3, unloading: true },
        controls: [{ param:'mode_index', label:'Curve', min:0,max:2,step:1,names:['Metal','Soft tissue','Compare'] },{ param:'stage',label:'Explore point',min:0,max:5,step:1,names:['Origin','Linear','Elastic limit','Yielding','Maximum stress','Fracture'] }],
        validate(p) { const e=checkParams(this.params,p);if(p.mode!=null&&p.mode_index!=null)e.push('choose mode OR mode_index');return e; },
        compute(p) {
            const mode=p.mode||['metal','tissue','compare'][Math.round(p.mode_index||0)]||'metal';
            return { mode, stage:Math.round(p.stage||0), schematic:true, strain_at_unload:0.42 };
        },
        readout(p) {
            const c=this.compute(p);const terms=['Origin','Proportional (Hooke)','Elastic limit','Plastic yield','Ultimate tensile strength','Fracture'];
            return [['Mode',c.mode],['Selected landmark',c.mode==='metal'?terms[c.stage]:'qualitative curve'],['Important','schematic shape, not experimental material data','note']];
        },
        render(p,id,label) {
            const c=this.compute(p), mode=c.mode, ox=105,oy=259,wx=404,hy=197,X=u=>ox+u*wx,Y=u=>oy-u*hy;
            let s=S(20,31,mode==='metal'?'Ductile metal: load and unload':mode==='tissue'?'Soft tissue: nonlinear elasticity':'Two specimens: compare slopes','font-size="25" font-weight="700"');
            s+=G(id,'axes',arr(id,ox,oy,ox,51,'ink',2)+arr(id,ox,oy,535,oy,'ink',2)+S(13,80,'stress σ','font-size="20"')+S(460,291,'strain ε','font-size="20"'));
            const poly=pts=>linePath(pts.map(([a,b])=>[X(a),Y(b)]),'v',3.6);
            if(mode==='metal') {
                s+=G(id,'curve',poly(pointsMetal));
                const names=['O','A','B','C','D','E'];
                pointsMetal.slice(1).forEach(([u,w],i)=>{ const k=i+1;s+=G(id, k===3?'yield':k===4?'ultimate':k===5?'fracture':'linear-region',`<circle cx="${n(X(u))}" cy="${n(Y(w))}" r="${c.stage===k?8:4.5}" style="fill:var(${k===c.stage?'--amber':'--ink'})"/>${S(X(u)+9,Y(w)-(k===3?19:9),names[k],'font-size="17"')}`);});
                if(p.unloading) {
                    const u0=pointsMetal[3][0], w0=pointsMetal[3][1], residual=0.31;
                    s+=G(id,'unloading',L(X(u0),Y(w0),X(residual),Y(0),'amber',2.3,'7 5'));
                    s+=G(id,'permanent-set',S(X(residual)+9,Y(0)+23,'permanent set','font-size="16"'));
                }
            }else if(mode==='tissue') {
                s+=G(id,'curve',path(`M ${X(0)} ${Y(0)} C ${X(.28)} ${Y(.03)} ${X(.42)} ${Y(.19)} ${X(.55)} ${Y(.38)} S ${X(.83)} ${Y(.87)} ${X(.99)} ${Y(.96)}`,'v',3.7));
                s+=S(292,91,'Nonlinear elastic curve','font-size="19"');
            }else {
                s+=G(id,'curve',path(`M${X(0)},${Y(0)} L${X(.75)},${Y(.83)}`,'v',3.2)+path(`M${X(0)},${Y(0)} L${X(.75)},${Y(.53)}`,'a',3.2));
                s+=S(411,103,'A (steeper)','font-size="18"')+S(420,163,'B','font-size="18"');
            }
            s+=annotate(id,'Qualitative textbook-style graph; axes and shapes are schematic, not calibrated.');
            return svg(id,580,332,s,label||'Stress–strain relationship',[['curve','stress–strain response'],['yield','yield region'],['ultimate','ultimate tensile strength'],['fracture','fracture'],['unloading','unloading'],['permanent-set','permanent extension']]);
        }
    });

    // 4 — shear modulus, Fig 8.5. Fixed-base slab; small-strain γ = Δx/h.
    reg('shear_deformation', {
        title: 'Shear deformation of a slab',
        use_when: 'Tangential stress, shear strain γ = Δx/h, modulus of rigidity G = τ/γ and shear angle.',
        params: { force_N: {type:'number',required:true,min:0},area_m2:{type:'number',required:true,min:1e-10},height_m:{type:'number',required:true,min:0.01},shear_modulus_GPa:{type:'number',required:true,min:0.01},values:opt },
        parts: 'original, slab, base, shear-force, shift, angle, schematic-note',
        example: {force_N:10000,area_m2:0.01,height_m:0.5,shear_modulus_GPa:30},
        controls: [{param:'force_N',label:'Tangential force',min:1000,max:20000,step:1000,unit:'N'}, {param:'area_m2',label:'Sheared area',min:0.005,max:0.03,step:0.005,digits:3,unit:'m²'}, {param:'height_m',label:'Height',min:0.2,max:1,step:0.1,unit:'m'}, {param:'shear_modulus_GPa',label:'Shear modulus',min:5,max:90,step:5,unit:'GPa'}],
        validate(p){return checkParams(this.params,p);},
        compute(p) {const tau=p.force_N/p.area_m2, gamma=tau/(p.shear_modulus_GPa*1e9); return {stress_Pa:tau, strain:gamma, shift_m:gamma*p.height_m, angle_rad:Math.atan(gamma)};},
        readout(p) {const c=this.compute(p);return [['τ = F/A',physFmt(c.stress_Pa,'Pa')],['γ = τ/G',physFmt(c.strain)],['Δx = γh',physFmt(c.shift_m,'m')],['θ ≈ γ',physFmt(c.angle_rad*180/PI,'degrees')]];},
        render(p,id,label) {
            const c=this.compute(p), dx=clamp(c.strain*170000, 16, 58),x=155,y=102,w=215,h=152;
            let s=S(22,33,'Tangential loading: angle and displacement','font-size="25" font-weight="700"');
            s+=G(id,'base',`<rect x="136" y="257" width="254" height="15" style="fill:var(--pencil)"/>`);
            s+=G(id,'original',`<rect x="${x}" y="${y}" width="${w}" height="${h}" style="fill:none;stroke:var(--pencil)" stroke-width="2.1" stroke-dasharray="7 6"/>`);
            s+=G(id,'slab',`<polygon points="${x+dx},${y} ${x+w+dx},${y} ${x+w},${y+h} ${x},${y+h}" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2.5"/>`);
            s+=G(id,'shear-force',arr(id,x+w/2+dx,y-23,x+w/2+dx+85,y-23,'a')+S(x+w/2+dx+93,y-18,vl(p)?`F = ${n(p.force_N,0)} N`:'F'));
            s+=G(id,'shift',L(x,y-5,x+dx,y-5,'amber',2.3)+S(x+10,y-16,'Δx','font-size="18"'));
            s+=G(id,'angle',`<path d="M${x},${y+h-48} Q${x+10},${y+h-56} ${x+16},${y+h-46}" style="stroke:var(--amber);fill:none" stroke-width="2"/>${S(x+24,y+h-57,'θ','font-size="22"')}`);
            s+=S(40,180,vl(p)?`h = ${n(p.height_m,2)} m`:'h');
            s+=annotate(id,'The lateral shift is exaggerated; actual shear angles are usually tiny.');
            return svg(id,580,332,s,label||'Shearing strain of a solid',[['slab','sheared solid'],['shear-force','tangential force'],['shift','lateral displacement'],['angle','shear angle']]);
        }
    });

    // 5 — Beam elastic deflection; for a central point load, δ = F L^3/(48 E I).
    // Rectangular I = b d^3/12. I-section I computed explicitly, not guessed.
    const moments = p => {
        const b=p.width_cm/100,d=p.depth_cm/100;
        if((p.shape||'rectangle')==='i_section') {const tw=clamp((p.web_cm||1)/100,0.0001,b),tf=clamp((p.flange_cm||1)/100,0.0001,d/2*0.98);return (b*d**3-(b-tw)*(d-2*tf)**3)/12;}
        return b*d**3/12;
    };
    reg('beam_stiffness', {
        title: 'Why deep beams resist bending',
        use_when: 'NCERT Figs 8.6–8.7: midspan deflection of simply supported beams; I-sections and moment of inertia.',
        params: {load_N:{type:'number',required:true,min:0},span_m:{type:'number',required:true,min:0.1},width_cm:{type:'number',required:true,min:0.1},depth_cm:{type:'number',required:true,min:0.1},youngs_modulus_GPa:{type:'number',required:true,min:1},shape:{type:'string',enum:['rectangle','i_section']},web_cm:{type:'number',min:0.1},flange_cm:{type:'number',min:0.1},values:opt},
        parts:'supports, beam, load, original, deflection, section, schematic-note',
        example:{load_N:900,span_m:2,width_cm:8,depth_cm:16,youngs_modulus_GPa:200,shape:'rectangle'},
        controls:[{param:'load_N',label:'Central load',min:0,max:2500,step:100,unit:'N'}, {param:'span_m',label:'Beam span',min:1,max:4,step:0.25,unit:'m'}, {param:'depth_cm',label:'Beam depth',min:8,max:30,step:1,unit:'cm'}, {param:'width_cm',label:'Beam width',min:4,max:16,step:1,unit:'cm'}, {param:'youngs_modulus_GPa',label:'Young’s modulus',min:50,max:220,step:10,unit:'GPa'}],
        validate(p){const errors=checkParams(this.params,p);if(p.shape==='i_section'){if(p.web_cm==null||p.flange_cm==null)errors.push('I-section requires web_cm and flange_cm');else{if(p.web_cm>p.width_cm)errors.push('web must fit within width');if(p.flange_cm*2>=p.depth_cm)errors.push('flanges must fit within depth');}}return errors;},
        compute(p){const I=moments(p),E=p.youngs_modulus_GPa*1e9;return {second_moment_m4:I, deflection_m:p.load_N*p.span_m**3/(48*E*I)};},
        readout(p){const c=this.compute(p);return [['I (area second moment)',physFmt(c.second_moment_m4,'m⁴')],['δ = FL³/(48EI)',physFmt(c.deflection_m*1000,'mm')],['Dependence','δ ∝ L³ / (E I)','note']];},
        render(p,id,label) {
            const c=this.compute(p), sag=clamp(c.deflection_m*10000,3,43), lx=84,rx=442,oy=201;
            let s=S(22,30,'Beam under a central point load','font-size="26" font-weight="700"');
            s+=G(id,'supports',`<polygon points="84,212 70,237 98,237" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="1.7"/><polygon points="442,212 428,237 456,237" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="1.7"/>`);
            s+=G(id,'original',L(lx,oy,rx,oy,'pencil',1.8,'6 5'));
            s+=G(id,'beam',path(`M ${lx},${oy} Q ${263},${oy+sag*2} ${rx},${oy}`,'v',4.5));
            s+=G(id,'load',arr(id,263,88,263,oy+sag-6,'a')+S(282,114,vl(p)?`F = ${n(p.load_N,0)} N`:'F'));
            s+=G(id,'deflection',L(263,oy,263,oy+sag,'amber',2.3)+S(284,oy+sag+17,'δ','font-size="21"'));
            const sh=(p.shape||'rectangle')==='i_section';
            s+=G(id,'section',sh?`<rect x="478" y="83" width="73" height="12" style="fill:var(--sticky);stroke:var(--ink)"/><rect x="510" y="94" width="10" height="72" style="fill:var(--sticky);stroke:var(--ink)"/><rect x="478" y="166" width="73" height="12" style="fill:var(--sticky);stroke:var(--ink)"/>`:rect(491,83,60,98));
            s+=S(504,195,sh?'I-section':'rectangle','font-size="16" text-anchor="middle"');
            s+=S(180,272,vl(p)?`L = ${n(p.span_m,2)} m`:'L');
            s+=annotate(id,'Deflection magnified; formula assumes a prismatic elastic Euler–Bernoulli beam.');
            return svg(id,580,332,s,label||'Elastic deflection of a beam',[['supports','simply supported ends'],['beam','deflected beam'],['load','central force'],['deflection','midpoint deflection'],['section','cross-sectional shape']]);
        }
    });

    // 6 — Bulk modulus and compressibility. Volumetric strain is negative for positive pressure increase.
    reg('bulk_compression', {
        title:'Bulk modulus: pressure and volume',
        use_when:'§8.5.3 bulk modulus B = -ΔP /(ΔV/V) and compressibility.',
        params:{pressure_MPa:{type:'number',required:true,min:0},bulk_modulus_GPa:{type:'number',required:true,min:0.01},volume_L:{type:'number',required:true,min:0.01},values:opt},
        parts:'fluid, original, pressure, volume-change, schematic-note',
        example:{pressure_MPa:20,bulk_modulus_GPa:2.2,volume_L:1},
        controls:[{param:'pressure_MPa',label:'Pressure rise',min:0,max:100,step:5,unit:'MPa'},{param:'bulk_modulus_GPa',label:'Bulk modulus',min:0.5,max:15,step:0.5,unit:'GPa'},{param:'volume_L',label:'Initial volume',min:0.5,max:5,step:0.5,unit:'L'}],
        validate(p){const e=checkParams(this.params,p);if(p.pressure_MPa/(1000*p.bulk_modulus_GPa)>0.1)e.push('pressure change too large for the small-strain linear model');return e;},
        compute(p){const eps=-(p.pressure_MPa*1e6)/(p.bulk_modulus_GPa*1e9);return {volume_strain:eps,deltaV_L:p.volume_L*eps,new_volume_L:p.volume_L*(1+eps)};},
        readout(p){const c=this.compute(p);return [['ΔV/V = −ΔP/B',physFmt(c.volume_strain)],['ΔV',physFmt(c.deltaV_L,'L')],['New volume',physFmt(c.new_volume_L,'L')]];},
        render(p,id,label) {
            const c=this.compute(p), cx=292,cy=157,base=84,r=base-clamp(-c.volume_strain*650,0,38);let ar='';
            for(let i=0;i<8;i++){const a=i*PI/4;ar+=G(id,'pressure',arr(id,cx+119*Math.cos(a),cy+119*Math.sin(a),cx+90*Math.cos(a),cy+90*Math.sin(a),'a',2.4));}
            const s=S(22,30,'Hydraulic stress: all-round compression','font-size="24" font-weight="700"')+G(id,'original',`<circle cx="${cx}" cy="${cy}" r="${base}" style="fill:none;stroke:var(--pencil)" stroke-width="2.2" stroke-dasharray="7 5"/>`)+G(id,'fluid',`<circle cx="${cx}" cy="${cy}" r="${n(r)}" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2.3"/>`)+ar+G(id,'volume-change',S(411,151,'ΔV < 0')+S(411,173,'B > 0'))+annotate(id,'Visual compression magnified; pressure is uniform and strain small.');
            return svg(id,580,332,s,label||'Bulk compression under uniform pressure',[['fluid','compressed material'],['pressure','inward normal pressure'],['volume-change','change in volume']]);
        }
    });

    // 7 — Two wires in series, same force with additive elongations (Fig 8.11 exercise).
    reg('composite_wire', {
        title:'Two wires in series: shared force',
        use_when:'Connected wires (e.g. steel and brass): same tension, ΔL_total = Σ FL/(AY).',
        params:{force_N:{type:'number',required:true,min:0},L1_m:{type:'number',required:true,min:0.01},L2_m:{type:'number',required:true,min:0.01},r1_mm:{type:'number',required:true,min:0.1},r2_mm:{type:'number',required:true,min:0.1},Y1_GPa:{type:'number',required:true,min:1},Y2_GPa:{type:'number',required:true,min:1},values:opt},
        parts:'support, wire-one, wire-two, junction, force, schematic-note',
        example:{force_N:150,L1_m:1.5,L2_m:1.5,r1_mm:0.8,r2_mm:0.8,Y1_GPa:200,Y2_GPa:100},
        controls:[{param:'force_N',label:'Tension',min:0,max:250,step:10,unit:'N'}, {param:'L1_m',label:'First length',min:0.5,max:3,step:0.25,unit:'m'},{param:'Y1_GPa',label:'First modulus',min:50,max:220,step:10,unit:'GPa'},{param:'Y2_GPa',label:'Second modulus',min:40,max:220,step:10,unit:'GPa'}],
        validate(p){return checkParams(this.params,p);},
        compute(p){const dx1=p.force_N*p.L1_m/(PI*(p.r1_mm/1000)**2*p.Y1_GPa*1e9),dx2=p.force_N*p.L2_m/(PI*(p.r2_mm/1000)**2*p.Y2_GPa*1e9);return {extension1_m:dx1,extension2_m:dx2,total_extension_m:dx1+dx2};},
        readout(p){const c=this.compute(p);return [['First wire ΔL₁',physFmt(c.extension1_m*1000,'mm')],['Second wire ΔL₂',physFmt(c.extension2_m*1000,'mm')],['Total extension',physFmt(c.total_extension_m*1000,'mm')]];},
        render(p,id,label){
            const c=this.compute(p),x=283;
            let s=S(20,29,'Two wires carry the same tension','font-size="26" font-weight="700"');
            s+=G(id,'support',`<rect x="216" y="52" width="134" height="14" rx="3" style="fill:var(--pencil)"/>`);
            s+=G(id,'wire-one',L(x,68,x,148,'v',6)+S(319,113,vl(p)?`L₁ = ${n(p.L1_m,2)} m`:'L₁'));
            s+=G(id,'junction',`<circle cx="${x}" cy="148" r="7" style="fill:var(--amber);stroke:var(--ink)" stroke-width="1.5"/>`);
            s+=G(id,'wire-two',L(x,155,x,239,'a',6)+S(319,203,vl(p)?`L₂ = ${n(p.L2_m,2)} m`:'L₂'));
            s+=G(id,'force',arr(id,x,241,x,280,'a')+S(x+17,266,vl(p)?`F = ${n(p.force_N,0)} N`:'F'));
            s+=S(66,99,'wire 1')+S(66,131,vl(p)?`Y₁ = ${n(p.Y1_GPa,0)} GPa`:'Y₁');
            s+=S(66,200,'wire 2')+S(66,232,vl(p)?`Y₂ = ${n(p.Y2_GPa,0)} GPa`:'Y₂');
            s+=annotate(id,'Series wires have the same tension; their extensions add. Diagram not to scale.');
            return svg(id,580,332,s,label||'Two wires in series',[['wire-one','upper wire'],['wire-two','lower wire'],['junction','junction'],['force','common tension']]);
        }
    });

    F.elasticity = { version:'1.0.0', tools:['elastic_stress_modes','tensile_wire_lab','material_stress_strain','shear_deformation','beam_stiffness','bulk_compression','composite_wire'] };
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);