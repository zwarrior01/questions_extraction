/* SadhanaPath / QXFigures — Class XI, Mechanical Properties of Solids (§8).
 * NCERT figure coverage: Fig. 8.1 elastic_stress_modes; Figs. 8.2–8.3
 * material_stress_strain; Fig. 8.5 shear_deformation; Figs. 8.6–8.7
 * beam_stiffness. tensile_wire_lab, bulk_compression and composite_wire
 * are additional teaching/solution tools (no unverified NCERT figure claims).
 * Load after figures.js and figures-phys.js. All drawings are schematic;
 * physical outputs, never diagram pixel coordinates, carry quantitative meaning.
 */
(function (root) {
    'use strict';
    const F = root.QXFigures || (typeof module !== 'undefined' && typeof require === 'function' ? require('./figures.js') : null);
    if (!F || !F.kit || !F.register || !F.phys) throw new Error('figures-elasticity.js requires figures.js and figures-phys.js');
    const { checkParams, esc, num } = F.kit;
    const { fmt, given, figure, tx, ln, arr, dim, arc, box, ball, part, poly, ceiling, key, VALUES, frame } = F.phys;
    const PI = Math.PI;
    const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
    const reg = (name, family) => F.register(name, { subjects: ['Physics'], pack: 'phys', ...family });
    const vl = p => p.values !== false;
    // House fmt intentionally rounds below 5×10⁻⁴ to zero; never use it for tiny strains.
    const sup = { '-':'⁻', '0':'⁰', '1':'¹', '2':'²', '3':'³', '4':'⁴', '5':'⁵', '6':'⁶', '7':'⁷', '8':'⁸', '9':'⁹' };
    const exp = n => String(n).split('').map(c => sup[c]).join('');
    function sci(v, unit = '') {
        if (!Number.isFinite(v)) return '—';
        if (v === 0) return '0' + (unit ? ' ' + unit : '');
        const a = Math.abs(v), e = Math.floor(Math.log10(a));
        const mantissa = Number((v / 10**e).toPrecision(3));
        // Carry possible rounding to 10.0 into the next exponent.
        const carry = Math.abs(mantissa) >= 10;
        const m = carry ? mantissa / 10 : mantissa;
        return (e === 0 && !carry ? String(m) : `${m} × 10${exp(e + (carry ? 1 : 0))}`).replace(/-/g, '−') + (unit ? ' ' + unit : '');
    }
    const val = (p, symbol, number, unit) => vl(p) ? `${symbol} = ${fmt(number, unit)}` : symbol;
    const caption = (id, value = 'Diagram is schematic; displacement magnified, not to scale.') =>
        part(id, 'schematic-note', tx(20, 312, value, { size: 14, color: 'pencil' }));
    const mag = (x, reference, scale, max) => x <= 0 ? 0 : clamp(scale * Math.log10(1 + x / reference), 0, max);
    const visible = (id, body) => `<g filter="url(#${id}-rough)">${body}</g>`;
    // No extra SVG/arrow/line helper definitions: all primitives above come from F.phys.

    // 1. NCERT Fig. 8.1 — tension, compression, shear and hydraulic pressure.
    const modes = ['tension','compression','shear','hydraulic'];
    const modeOf = p => p.mode || modes[Math.round(p.mode_index == null ? 0 : p.mode_index)];
    reg('elastic_stress_modes', {
        title: 'Four types of elastic stress and deformation',
        use_when: 'Fig. 8.1: visualize tension, compression, shearing and hydraulic loading; strain determined by F/A and the relevant modulus.',
        params: { mode: { type:'string', enum:modes }, mode_index: { type:'number', min:0,max:3 },
            force_N: { type:'number',required:true,min:0 }, area_m2:{ type:'number',required:true,min:1e-12 },
            length_m: {type:'number', min:1e-9}, volume_m3:{type:'number',min:1e-12},
            modulus_GPa:{type:'number',required:true,min:0.01}, values:VALUES },
        parts: 'body, forces, original, deformed, strain, schematic-note',
        example: { mode_index:0,force_N:100,area_m2:0.004,length_m:2,volume_m3:0.02,modulus_GPa:15 },
        controls: [
            {param:'mode_index',label:'Stress mode',min:0,max:3,step:1,names:['Tension','Compression','Shear','Hydraulic']},
            {param:'force_N',label:'Applied force',min:0,max:200,step:10,unit:'N'},
            {param:'modulus_GPa',label:'Elastic modulus',min:1,max:200,step:1,unit:'GPa'}
        ],
        validate(p) { const e=checkParams(this.params,p); if(p.mode && p.mode_index != null)e.push('use mode or mode_index');
            if(modeOf(p)!=='hydraulic' && !(p.length_m>0))e.push('length_m required');
            if(modeOf(p)==='hydraulic' && !(p.volume_m3>0))e.push('volume_m3 required'); return e; },
        compute(p) {const mode=modeOf(p), stress_Pa=p.force_N/p.area_m2, a=stress_Pa/(p.modulus_GPa*1e9);
            const strain=(mode==='compression'||mode==='hydraulic')?-a:a;
            return {mode,stress_Pa,strain,linear_change_m:mode==='hydraulic'?null:strain*p.length_m,
                    volume_change_m3:mode==='hydraulic'?strain*p.volume_m3:null};},
        readout(p){const c=this.compute(p);return [['Loading',c.mode],['Stress / pressure',fmt(c.stress_Pa,'Pa')],
            ['Signed strain',sci(c.strain)],['Modulus',fmt(p.modulus_GPa,'GPa')],
            ['Model','small-strain linear elasticity; shape exaggerated','note']];},
        render(p,id,label) {
            const c=this.compute(p),m=c.mode,cx=284,cy=166,x=211,y=99,w=146,h=124;
            let s=tx(20,31,({tension:'Longitudinal tension',compression:'Longitudinal compression',shear:'Tangential shear',hydraulic:'Uniform hydraulic pressure'})[m],{size:25,weight:700});
            if(m==='hydraulic') {
                const shrink=mag(-c.strain,1e-6,28,36),r=74-shrink;
                s+=part(id,'original',`<circle cx="${cx}" cy="${cy}" r="74" style="fill:none;stroke:var(--pencil)" stroke-width="2" stroke-dasharray="6 5"/>`);
                s+=part(id,'deformed',visible(id,`<circle cx="${cx}" cy="${cy}" r="${num(r,2)}" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2.4"/>`));
                for(let i=0;i<8;i++){let a=i*PI/4;s+=part(id,'forces',arr(id,cx+120*Math.cos(a),cy+120*Math.sin(a),cx+78*Math.cos(a),cy+78*Math.sin(a),'a',2.5));}
                s+=part(id,'strain',tx(400,115,c.strain===0?'ΔV / V = 0':'ΔV / V < 0',{size:19})+tx(404,142,'Volume decreases',{size:17}));
            } else {
                s+=part(id,'original',`<rect x="${x}" y="${y}" width="${w}" height="${h}" style="fill:none;stroke:var(--pencil)" stroke-width="2" stroke-dasharray="6 5"/>`);
                if(m==='shear'){
                    const shift=mag(c.strain,1e-6,26,57);
                    s+=part(id,'deformed',visible(id,`<polygon points="${num(x+shift,2)},${y} ${num(x+w+shift,2)},${y} ${x+w},${y+h} ${x},${y+h}" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2.5"/>`));
                    s+=part(id,'forces',arr(id,x+45+shift,y-21,x+136+shift,y-21,'a',3)+arr(id,x+w-12,y+h+21,x+28,y+h+21,'a',2.5));
                    s+=part(id,'strain',tx(40,270,'γ ≈ Δx/L',{size:21}));
                }else {
                    const delta=mag(Math.abs(c.strain),5e-7,25,45),nX=m==='tension'?x-delta/2:x+delta/2,nW=m==='tension'?w+delta:w-delta;
                    s+=part(id,'deformed',visible(id,box(nX,y,nW,h,'var(--sticky)')));
                    // Tension begins exactly at each exposed face; compression arrowheads end at the exposed faces.
                    if(m==='tension')s+=part(id,'forces',arr(id,nX,cy,nX-82,cy,'a',3)+arr(id,nX+nW,cy,nX+nW+82,cy,'a',3));
                    else s+=part(id,'forces',arr(id,nX-87,cy,nX,cy,'a',3)+arr(id,nX+nW+87,cy,nX+nW,cy,'a',3));
                    s+=part(id,'strain',tx(30,268,'ε = ΔL/L',{size:21})+tx(394,108,m==='tension'?'Length increases':'Length decreases',{size:18}));
                }
            }
            s+=part(id,'body',tx(20,57,val(p,'F',p.force_N,'N'),{size:18}));
            s+=caption(id);
            return figure(id,580,338,s,label||'Stress and elastic deformation',key([['original','unloaded outline'],['deformed','loaded shape'],['forces','applied forces'],['strain','strain definition']]));
        }
    });

    // 2. Young's modulus teaching lab (reusable; not a claim of a numbered NCERT figure).
    reg('tensile_wire_lab', {
        title:'Young’s modulus: tensile wire lab',
        use_when:'Explore F/A, ΔL/L, E and ΔL = FL/(πr²E) with a hanging load.',
        params:{force_N:{type:'number',required:true,min:0},length_m:{type:'number',required:true,min:.01},radius_mm:{type:'number',required:true,min:.1},youngs_modulus_GPa:{type:'number',required:true,min:1},values:VALUES},
        parts:'support, wire, original, extension, force, radius, schematic-note',
        example:{force_N:100,length_m:2,radius_mm:.8,youngs_modulus_GPa:200},
        controls:[{param:'force_N',label:'Applied load',min:0,max:240,step:10,unit:'N'},
            {param:'length_m',label:'Original length',min:.5,max:4,step:.25,unit:'m'},
            {param:'radius_mm',label:'Wire radius',min:.4,max:1.6,step:.1,digits:1,unit:'mm'},
            {param:'youngs_modulus_GPa',label:'Young’s modulus',min:40,max:220,step:10,unit:'GPa'}],
        validate(p){return checkParams(this.params,p);},
        compute(p){const r=p.radius_mm/1000,Y=p.youngs_modulus_GPa*1e9,A=PI*r*r,stress_Pa=p.force_N/A,strain=stress_Pa/Y;
            return {area_m2:A,stress_Pa,strain,extension_m:strain*p.length_m};},
        readout(p){const c=this.compute(p);return [['A = πr²',sci(c.area_m2,'m²')],['σ = F/A',fmt(c.stress_Pa/1e6,'MPa')],
            ['ε = σ/Y',sci(c.strain)],['ΔL = FL/(AY)',sci(c.extension_m*1000,'mm')]];},
        render(p,id,label){const c=this.compute(p),cx=268,y0=70,y1=219,px=mag(c.extension_m,2e-7,15,44);
            let s=tx(20,30,'Young’s modulus: stretch a wire',{size:26,weight:700});
            s+=part(id,'support',ceiling(208,328,63));
            s+=part(id,'original',ln(cx-18,y0,cx-18,y1,'pencil',1.6,'5 5')+ln(cx-30,y1,cx+19,y1,'pencil',1.4,'5 5'));
            s+=part(id,'wire',visible(id,ln(cx,y0,cx,y1+px,'ink',clamp(p.radius_mm*3,2,7)))+tx(52,111,val(p,'L',p.length_m,'m'),{size:19})+
                tx(52,143,val(p,'Y',p.youngs_modulus_GPa,'GPa'),{size:18}));
            s+=part(id,'force',arr(id,cx,y1+px+8,cx,y1+px+43,'a',3)+tx(cx+20,y1+px+42,val(p,'F',p.force_N,'N'),{size:17}));
            s+=part(id,'extension',ln(cx+34,y1,cx+34,y1+px,'amber',2.1)+tx(cx+47,y1+px/2+6,'ΔL',{size:21,color:'amber'}));
            s+=part(id,'radius',`<circle cx="462" cy="156" r="43" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2"/>`+
                ln(462,156,505,156,'v',2.6)+tx(462,87,'Wire cross-section',{size:18,anchor:'middle'})+
                tx(462,232,vl(p)?`r = ${fmt(p.radius_mm,'mm')}`:'radius r',{size:18,anchor:'middle'}));
            s+=caption(id,'Extension is magnified; elastic limit must not be exceeded.');
            return figure(id,580,338,s,label||'Young’s modulus tensile wire',key([['wire','wire under tensile stress'],['force','applied load'],['extension','gap between original and extended ends'],['radius','cross-sectional radius']]));}
    });

    // 3. NCERT Figs. 8.2–8.3, and compatible fixed stress–strain questions.
    const metal=[[0,0],[.22,.38],[.36,.6],[.5,.62],[.72,.86],[1,.56]];
    const modesCurve=['metal','tissue','compare'];
    reg('material_stress_strain', {
        title:'Stress–strain and plastic unloading',
        use_when:'Figs 8.2–8.3: elastic slope, yield, fracture and nonlinear tissue. Can compare two schematic specimens.',
        params:{mode:{type:'string',enum:modesCurve},mode_index:{type:'number',min:0,max:2},stage:{type:'number',min:0,max:5},unloading:{type:'boolean'},values:VALUES},
        parts:'axes, curve, linear-region, elastic-limit, yield, ultimate, fracture, unloading, permanent-set, schematic-note',
        example:{mode_index:0,stage:3,unloading:true},
        controls:[{param:'mode_index',label:'Curve mode',min:0,max:2,step:1,names:['Metal','Soft tissue','Compare']},
            {param:'stage',label:'Inspect point',min:0,max:5,step:1,names:['Origin','Proportional','Elastic limit','Yield','Ultimate','Fracture']}],
        validate(p){const e=checkParams(this.params,p);if(p.mode && p.mode_index!=null)e.push('use mode or mode_index');return e;},
        compute(p){return {mode:p.mode||modesCurve[Math.round(p.mode_index||0)],stage:Math.round(p.stage||0),schematic:true};},
        readout(p){const c=this.compute(p),names=['Origin','Proportional (OA)','Elastic limit B','Plastic yield C','Maximum stress D','Fracture E'];
            return [['Graph',c.mode],['Landmark',c.mode==='metal'?names[c.stage]:'qualitative curve'],['Reference','Schematically shaped, not calibrated data','note']];},
        render(p,id,label){const c=this.compute(p),mode=c.mode,ox=106,oy=258,wx=400,hy=195,X=x=>ox+x*wx,Y=y=>oy-y*hy;
            let s=tx(20,30,mode==='metal'?'Ductile metal: loading and unloading':mode==='tissue'?'Soft tissue: nonlinear elasticity':'Two materials: compare slopes',{size:24,weight:700});
            s+=part(id,'axes',arr(id,ox,oy,ox,52,'ink',2.2)+arr(id,ox,oy,536,oy,'ink',2.2)+tx(18,66,'Stress σ',{size:20})+tx(457,290,'Strain ε',{size:20}));
            if(mode==='metal') {
                // OA is strictly straight. Remaining transitions are smooth cubic Beziers.
                const d=`M${X(0)},${Y(0)} L${X(.22)},${Y(.38)} `+
                  `C${X(.265)},${Y(.46)} ${X(.32)},${Y(.59)} ${X(.36)},${Y(.6)} `+
                  `C${X(.405)},${Y(.61)} ${X(.455)},${Y(.61)} ${X(.5)},${Y(.62)} `+
                  `C${X(.57)},${Y(.69)} ${X(.65)},${Y(.86)} ${X(.72)},${Y(.86)} `+
                  `C${X(.83)},${Y(.84)} ${X(.96)},${Y(.64)} ${X(1)},${Y(.56)}`;
                s+=part(id,'curve',visible(id,`<path d="${d}" style="fill:none;stroke:var(--fig-v)" stroke-width="3.4" stroke-linecap="round"/>`));
                const labels=['O','A','B','C','D','E'];
                metal.slice(1).forEach(([u,w],i)=>{const k=i+1,partName=['','linear-region','elastic-limit','yield','ultimate','fracture'][k];
                    s+=part(id,partName,`<circle cx="${num(X(u),1)}" cy="${num(Y(w),1)}" r="${c.stage===k?7:4.5}" style="fill:var(${c.stage===k?'--amber':'--ink'})"/>`+
                        tx(X(u)+8,Y(w)-(k===3?16:9),labels[k],{size:18}));});
                if(p.unloading){const [u0,w0]=metal[3],residual=u0-w0*(metal[1][0]/metal[1][1]);
                    s+=part(id,'unloading',ln(X(u0),Y(w0),X(residual),Y(0),'amber',2.4,'6 5'));
                    s+=part(id,'permanent-set',tx(X(residual)+9,Y(0)+23,'residual strain',{size:16}));}
            }else if(mode==='tissue') {
                s+=part(id,'curve',visible(id,`<path d="M${X(0)},${Y(0)} C${X(.28)},${Y(.025)} ${X(.42)},${Y(.16)} ${X(.57)},${Y(.4)} S${X(.84)},${Y(.89)} ${X(.99)},${Y(.96)}" style="fill:none;stroke:var(--fig-v)" stroke-width="3.6"/>`));
                s+=tx(286,100,'Qualitative nonlinear curve',{size:19});
            }else {
                s+=part(id,'curve',visible(id,ln(X(0),Y(0),X(.75),Y(.82),'v',3.2)+ln(X(0),Y(0),X(.75),Y(.52),'a',3.2)));
                s+=tx(416,97,'A (steeper)',{size:18})+tx(421,160,'B',{size:18});
            }
            s+=caption(id,'Axes and regions schematic; no measured scale implied.');
            return figure(id,580,338,s,label||'Stress–strain behaviour',key([['curve','stress–strain path'],['linear-region','initial proportional region'],['elastic-limit','point B, elastic limit'],['yield','plastic yield'],['ultimate','ultimate tensile strength'],['fracture','fracture point'],['unloading','elastic unloading parallel to OA'],['permanent-set','residual strain']]));}
    });

    // 4. NCERT Fig. 8.5: shearing of a solid slab.
    reg('shear_deformation', {
        title:'Shear strain and modulus of rigidity',
        use_when:'Fig. 8.5: tangential force, gamma = Δx/h = τ/G; positive shear angle.',
        params:{force_N:{type:'number',required:true,min:0},area_m2:{type:'number',required:true,min:1e-10},height_m:{type:'number',required:true,min:.01},shear_modulus_GPa:{type:'number',required:true,min:.01},values:VALUES},
        parts:'original, slab, base, shear-force, shift, angle, schematic-note',
        example:{force_N:10000,area_m2:.01,height_m:.5,shear_modulus_GPa:30},
        controls:[{param:'force_N',label:'Tangential force',min:1000,max:20000,step:1000,unit:'N'},
            {param:'area_m2',label:'Sheared area',min:.005,max:.03,step:.005,digits:3,unit:'m²'},
            {param:'height_m',label:'Height',min:.2,max:1,step:.1,unit:'m'},
            {param:'shear_modulus_GPa',label:'Shear modulus',min:5,max:90,step:5,unit:'GPa'}],
        validate(p){return checkParams(this.params,p);},
        compute(p){const stress_Pa=p.force_N/p.area_m2,strain=stress_Pa/(p.shear_modulus_GPa*1e9);
            return {stress_Pa,strain,shift_m:strain*p.height_m,angle_rad:Math.atan(strain)};},
        readout(p){const c=this.compute(p);return [['τ = F/A',fmt(c.stress_Pa,'Pa')],['γ = τ/G',sci(c.strain)],
            ['Δx = γh',sci(c.shift_m,'m')],['θ ≈ γ',`${sci(c.angle_rad,'rad')} (${sci(c.angle_rad*180/PI)}°)`]];},
        render(p,id,label){const c=this.compute(p),dx=mag(c.strain,1e-6,24,74),x=152,y=106,w=213,h=148;
            let s=tx(20,31,'Tangential shear: force and displacement',{size:24,weight:700});
            s+=part(id,'base',`<rect x="130" y="255" width="256" height="15" style="fill:var(--pencil)"/>`);
            s+=part(id,'original',`<rect x="${x}" y="${y}" width="${w}" height="${h}" style="fill:none;stroke:var(--pencil)" stroke-width="2" stroke-dasharray="6 5"/>`);
            s+=part(id,'slab',visible(id,`<polygon points="${num(x+dx,2)},${y} ${num(x+w+dx,2)},${y} ${x+w},${y+h} ${x},${y+h}" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2.5"/>`));
            s+=part(id,'shear-force',arr(id,x+82+dx,y-25,x+171+dx,y-25,'a',3)+tx(x+200+dx,y-19,val(p,'F',p.force_N,'N'),{size:17}));
            s+=part(id,'shift',ln(x,y-9,x+dx,y-9,'amber',2.4)+tx(x+dx/2,y-18,'Δx',{size:18,anchor:'middle'}));
            s+=part(id,'angle',arc(x,y+h,35,90-Math.atan2(dx,h)*180/PI,90,'amber',2)+tx(x+33,y+h-53,'θ',{size:22,color:'amber'}));
            s+=tx(26,172,val(p,'h',p.height_m,'m'),{size:18});
            s+=caption(id,'Lateral displacement is strongly magnified for teaching.');
            return figure(id,580,338,s,label||'Tangential shear',key([['slab','sheared block'],['shear-force','tangential force'],['shift','lateral displacement'],['angle','shear angle']]));}
    });

    // 5. NCERT Figs. 8.6–8.7: beam deflection and I-beam section.
    function moment(p){const b=p.width_cm/100,d=p.depth_cm/100;
        if((p.shape||'rectangle')==='i_section') {const t=p.web_cm/100,fl=p.flange_cm/100;
            return (b*d**3-(b-t)*(d-2*fl)**3)/12;}
        return b*d**3/12;}
    reg('beam_stiffness', {
        title:'Beam stiffness: load, span, depth and section',
        use_when:'Figs. 8.6–8.7: center-loaded simply supported beam, comparison of rectangle and I-section.',
        params:{load_N:{type:'number',required:true,min:0},span_m:{type:'number',required:true,min:.1},width_cm:{type:'number',required:true,min:.1},depth_cm:{type:'number',required:true,min:.1},
            youngs_modulus_GPa:{type:'number',required:true,min:1},shape:{type:'string',enum:['rectangle','i_section']},web_cm:{type:'number',min:.1},flange_cm:{type:'number',min:.1},values:VALUES},
        parts:'supports, beam, load, original, deflection, section, schematic-note',
        example:{load_N:900,span_m:2,width_cm:8,depth_cm:16,youngs_modulus_GPa:200,shape:'rectangle'},
        controls:[{param:'load_N',label:'Central load',min:0,max:2500,step:100,unit:'N'},
            {param:'span_m',label:'Beam span',min:1,max:4,step:.25,unit:'m'},
            {param:'depth_cm',label:'Beam depth',min:8,max:30,step:1,unit:'cm'},
            {param:'width_cm',label:'Beam width',min:4,max:16,step:1,unit:'cm'},
            {param:'youngs_modulus_GPa',label:'Young’s modulus',min:50,max:220,step:10,unit:'GPa'}],
        validate(p){const e=checkParams(this.params,p);if(p.shape==='i_section'){
            if(p.web_cm==null||p.flange_cm==null)e.push('I-section requires web and flange');
            else {if(p.web_cm>p.width_cm)e.push('web cannot exceed width');if(p.flange_cm*2>=p.depth_cm)e.push('flanges overlap');}}
            return e;},
        compute(p){const I=moment(p),E=p.youngs_modulus_GPa*1e9;return {second_moment_m4:I,deflection_m:p.load_N*p.span_m**3/(48*E*I)};},
        readout(p){const c=this.compute(p);return [['I (second moment)',sci(c.second_moment_m4,'m⁴')],
            ['δ = FL³/(48EI)',sci(c.deflection_m*1000,'mm')],['Dependence','δ ∝ L³/(EI)','note']];},
        render(p,id,label){const c=this.compute(p),sag=mag(c.deflection_m,1e-6,22,67),lx=78,rx=435,oy=190,mid=(lx+rx)/2;
            let s=tx(18,30,'Deflection of a centrally loaded beam',{size:24,weight:700});
            s+=part(id,'supports',`<polygon points="78,201 64,225 92,225" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="1.7"/>`+
                `<polygon points="435,201 421,225 449,225" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="1.7"/>`);
            s+=part(id,'original',ln(lx,oy,rx,oy,'pencil',2,'6 5'));
            s+=part(id,'beam',visible(id,`<path d="M${lx},${oy} Q${mid},${oy+2*sag} ${rx},${oy}" style="fill:none;stroke:var(--fig-v)" stroke-width="4.6" stroke-linecap="round"/>`));
            s+=part(id,'load',arr(id,mid,70,mid,oy+sag-6,'a',3)+tx(mid+16,104,val(p,'F',p.load_N,'N'),{size:18}));
            s+=part(id,'deflection',ln(mid,oy,mid,oy+sag,'amber',2.4)+tx(mid+18,oy+sag/2+12,'δ',{size:22,color:'amber'}));
            const ishape=(p.shape||'rectangle')==='i_section';
            s+=part(id,'section',ishape?
                `<rect x="477" y="90" width="70" height="12" style="fill:var(--sticky);stroke:var(--ink)"/>`+
                `<rect x="507" y="101" width="10" height="77" style="fill:var(--sticky);stroke:var(--ink)"/>`+
                `<rect x="477" y="178" width="70" height="12" style="fill:var(--sticky);stroke:var(--ink)"/>`:
                box(486,94,60,92,'var(--sticky)'));
            s+=tx(513,228,ishape?'I-section':'Rectangle',{size:17,anchor:'middle'});
            s+=tx(155,274,val(p,'Span L',p.span_m,'m'),{size:19});
            s+=caption(id,'Sag exaggerated (log scale); formula assumes small elastic deflection.');
            return figure(id,580,338,s,label||'Beam deflection',key([['supports','simply-supported ends'],['beam','deflected beam'],['load','central load'],['deflection','midspan sag'],['section','section shape']]));}
    });

    // 6. Bulk compression: reusable teaching tool for §8.5.3.
    reg('bulk_compression', {
        title:'Bulk modulus and compressibility',
        use_when:'Pressure increase gives negative volume strain; B = −ΔP/(ΔV/V).',
        params:{pressure_MPa:{type:'number',required:true,min:0},bulk_modulus_GPa:{type:'number',required:true,min:1},volume_L:{type:'number',required:true,min:.01},values:VALUES},
        parts:'fluid, original, pressure, volume-change, schematic-note',
        example:{pressure_MPa:20,bulk_modulus_GPa:2.2,volume_L:1},
        controls:[{param:'pressure_MPa',label:'Pressure rise',min:0,max:100,step:5,unit:'MPa'},
            {param:'bulk_modulus_GPa',label:'Bulk modulus',min:1,max:15,step:.5,unit:'GPa'},
            {param:'volume_L',label:'Initial volume',min:.5,max:5,step:.5,unit:'L'}],
        validate(p){const e=checkParams(this.params,p);
            if(e.length)return e;
            if(p.pressure_MPa/(1000*p.bulk_modulus_GPa)>0.1+1e-12)e.push('pressure exceeds 10% linear strain bound');return e;},
        compute(p){const eps=-p.pressure_MPa/(1000*p.bulk_modulus_GPa);
            return {volume_strain:eps,deltaV_L:p.volume_L*eps,new_volume_L:p.volume_L*(1+eps)};},
        readout(p){const c=this.compute(p);return [['ΔV/V = −ΔP/B',sci(c.volume_strain)],['Volume change ΔV',sci(c.deltaV_L,'L')],['New volume',fmt(c.new_volume_L,'L')]];},
        render(p,id,label){const c=this.compute(p),cx=282,cy=166,r=77-mag(-c.volume_strain,1e-4,9,34);
            let s=tx(20,31,'Uniform pressure: bulk modulus',{size:25,weight:700});
            s+=part(id,'original',`<circle cx="${cx}" cy="${cy}" r="77" style="fill:none;stroke:var(--pencil)" stroke-width="2.1" stroke-dasharray="6 5"/>`);
            s+=part(id,'fluid',visible(id,`<circle cx="${cx}" cy="${cy}" r="${num(r,2)}" style="fill:var(--sticky);stroke:var(--ink)" stroke-width="2.4"/>`));
            for(let i=0;i<8;i++){let a=i*PI/4;s+=part(id,'pressure',arr(id,cx+120*Math.cos(a),cy+120*Math.sin(a),cx+81*Math.cos(a),cy+81*Math.sin(a),'a',2.5));}
            s+=part(id,'volume-change',tx(404,146,'ΔV < 0',{size:20})+tx(404,172,'B > 0',{size:20}));
            s+=caption(id,'Compression exaggerated; uniform-pressure model.');
            return figure(id,580,338,s,label||'Bulk compression',key([['fluid','compressed substance'],['pressure','inward hydrostatic pressure'],['volume-change','negative change in volume']]));}
    });

    // 7. Two wires in series: an independent teaching tool; book-figure claim deliberately omitted.
    reg('composite_wire', {
        title:'Two elastic wires in series',
        use_when:'Same tensile force in both wire sections: ΔLtotal = ΔL₁ + ΔL₂.',
        params:{force_N:{type:'number',required:true,min:0},L1_m:{type:'number',required:true,min:.01},L2_m:{type:'number',required:true,min:.01},
            r1_mm:{type:'number',required:true,min:.1},r2_mm:{type:'number',required:true,min:.1},Y1_GPa:{type:'number',required:true,min:1},Y2_GPa:{type:'number',required:true,min:1},values:VALUES},
        parts:'support, wire-one, wire-two, junction, force, schematic-note',
        example:{force_N:150,L1_m:1.5,L2_m:1.5,r1_mm:.8,r2_mm:.8,Y1_GPa:200,Y2_GPa:100},
        controls:[{param:'force_N',label:'Tension',min:0,max:250,step:10,unit:'N'},
            {param:'L1_m',label:'Length 1',min:.5,max:3,step:.25,unit:'m'},
            {param:'Y1_GPa',label:'Modulus 1',min:50,max:220,step:10,unit:'GPa'},
            {param:'Y2_GPa',label:'Modulus 2',min:40,max:220,step:10,unit:'GPa'}],
        validate(p){return checkParams(this.params,p);},
        compute(p){const one=p.force_N*p.L1_m/(PI*(p.r1_mm/1000)**2*p.Y1_GPa*1e9),
            two=p.force_N*p.L2_m/(PI*(p.r2_mm/1000)**2*p.Y2_GPa*1e9);
            return {extension1_m:one,extension2_m:two,total_extension_m:one+two};},
        readout(p){const c=this.compute(p);return [['Wire 1 extension',sci(c.extension1_m*1000,'mm')],
            ['Wire 2 extension',sci(c.extension2_m*1000,'mm')],['Total extension',sci(c.total_extension_m*1000,'mm')]];},
        render(p,id,label){const x=283;
            let s=tx(20,30,'Two wires carry the same tension',{size:25,weight:700});
            s+=part(id,'support',ceiling(215,350,69));
            s+=part(id,'wire-one',visible(id,ln(x,71,x,154,'v',5.5))+tx(323,115,val(p,'L₁',p.L1_m,'m'),{size:18}));
            s+=part(id,'junction',`<circle cx="${x}" cy="154" r="6.5" style="fill:var(--amber);stroke:var(--ink)"/>`);
            s+=part(id,'wire-two',visible(id,ln(x,161,x,241,'a',5.5))+tx(323,209,val(p,'L₂',p.L2_m,'m'),{size:18}));
            s+=part(id,'force',arr(id,x,241,x,282,'a',3)+tx(x+17,270,val(p,'F',p.force_N,'N'),{size:18}));
            s+=tx(50,116,val(p,'Y₁',p.Y1_GPa,'GPa'),{size:19})+tx(50,214,val(p,'Y₂',p.Y2_GPa,'GPa'),{size:19});
            s+=caption(id,'Both segments carry the same tensile force; extensions add.');
            return figure(id,580,338,s,label||'Two wires in series',key([['wire-one','upper wire'],['wire-two','lower wire'],['junction','connection'],['force','common tension']]));}
    });

    F.elasticity = {version:'2.0.0', tools:['elastic_stress_modes','tensile_wire_lab','material_stress_strain',
        'shear_deformation','beam_stiffness','bulk_compression','composite_wire']};
    if (typeof module !== 'undefined' && module.exports) module.exports = F;
})(typeof window !== 'undefined' ? window : globalThis);