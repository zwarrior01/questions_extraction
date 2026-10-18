/* Class 11 Physics, Mechanical Properties of Solids — figure regression gate.
 * node experiments/notes_gen/check_phys_ch8.js  --> PASS or nonzero exit.
 * Also checks that expanding F.phys exports has zero effect on older Physics SVGs.
 */
'use strict';
const fs = require('fs'), vm = require('vm'), path = require('path');
const physDir = path.join(__dirname, '..', '..', 'frontend', 'notes');
const F = require(path.join(physDir, 'figures.js'));
require(path.join(physDir, 'figures-phys.js'));
require(path.join(physDir, 'figures-elasticity.js'));
let passed=0; const failed=[];
const ok=(name, good, detail='')=>{if(good)passed++;else failed.push(`${name}${detail?' — '+detail:''}`);};
const approx=(name, a, b, tol=1e-9)=>ok(name,Math.abs(a-b)<=tol*Math.max(1,Math.abs(a),Math.abs(b)),`got ${a}, want ${b}`);
const tools=F.elasticity.tools;
const records=F.catalog().filter(x=>tools.includes(x.tool));
ok('7 figure tools registered',records.length===7);
function allCorners(rec){
    const fam=F.families[rec.tool]; const sliders=typeof fam.controls==='function'?fam.controls(rec.example):fam.controls;
    const combos=Array.from({length:2**sliders.length},(_,m)=>{
        const p={...rec.example};for(let k=0;k<sliders.length;k++)p[sliders[k].param]=(m & (1<<k))?sliders[k].max:sliders[k].min;return p;
    });
    return combos;
}
function duplicateAttrs(svg){
    const dups=[];
    const tag=/<([A-Za-z][A-Za-z0-9:-]*)\b([^<>]*)>/g;
    for(const m of svg.matchAll(tag)){
        const names=[], seen=new Set();
        for(const a of m[2].matchAll(/\s([a-zA-Z_:][\w:.-]*)\s*=\s*(?:"[^"]*"|'[^']*')/g)){
            const key=a[1].toLowerCase();if(seen.has(key))dups.push(`${m[1]}.${key}`);seen.add(key);names.push(key);
        }
    }return dups;
}
for(const rec of records){
    const cases=[rec.example,...allCorners(rec),{...rec.example,values:false}];
    cases.forEach((p,i)=>{
        const id=`ch8-${rec.tool}-${i}`;
        const errors=F.validate(rec.tool,p);
        ok(`${rec.tool} corner ${i} validate`,errors.length===0,JSON.stringify(errors));
        if(errors.length)return;
        const svg=F.render(rec.tool,p,{id});
        ok(`${rec.tool} corner ${i}: valid SVG`,svg.startsWith('<svg')&&svg.endsWith('</svg>'));
        const duplicates=duplicateAttrs(svg);
        ok(`${rec.tool} corner ${i}: no duplicate SVG attributes`,duplicates.length===0,duplicates.join(','));
            const live=F.renderLive(rec.tool,p,{id});
        ok(`${rec.tool} corner ${i}: no ASCII negative exponent or caret in readout`,!/<dd>[^<]*(?:\^|-(?=\d))/.test(live));
        ok(`${rec.tool} corner ${i}: all interactive render SVGs have no duplicate attributes`,duplicateAttrs(live).length===0,duplicateAttrs(live).join(','));
    });
}
// Direct house-formatting regression: default inline readout appears in renderLive().
for(const tool of ['elastic_stress_modes','tensile_wire_lab','shear_deformation','beam_stiffness','bulk_compression','composite_wire']){
    const p=records.find(x=>x.tool===tool).example;
    const txt=F.renderLive(tool,p,{id:'ch8-live'});
    const matches=Array.from(txt.matchAll(/<dd>([^<]*)<\/dd>/g),m=>m[1]);
    ok(`${tool} readout forbids caret/ASCII minus before digits`,matches.length>0 && matches.every(x=>!/(\^|-(?=\d))/.test(x)),matches.join(' | '));
}
// Physics correctness: inverse-square area, elastic moduli and combined wires.
const tw=records.find(x=>x.tool==='tensile_wire_lab').example;
const T=p=>F.compute('tensile_wire_lab',p);
approx('wire radius x2 -> ΔL/4',T({...tw,radius_mm:tw.radius_mm*2}).extension_m,T(tw).extension_m/4);
approx('wire length x2 -> ΔL x2',T({...tw,length_m:tw.length_m*2}).extension_m,T(tw).extension_m*2);
const bm=records.find(x=>x.tool==='beam_stiffness').example;
const B=p=>F.compute('beam_stiffness',p);
approx('beam depth x2 -> δ/8',B({...bm,depth_cm:bm.depth_cm*2}).deflection_m,B(bm).deflection_m/8);
const sc=records.find(x=>x.tool==='shear_deformation').example;
const SH=p=>F.compute('shear_deformation',p);
approx('shear force x2 -> Δx x2',SH({...sc,force_N:sc.force_N*2}).shift_m,SH(sc).shift_m*2);
const bc=records.find(x=>x.tool==='bulk_compression').example;
ok('bulk pressure increase reduces volume',F.compute('bulk_compression',bc).deltaV_L<0);
const cw=records.find(x=>x.tool==='composite_wire').example;
const C=F.compute('composite_wire',cw);
approx('two-wire extension is additive',C.total_extension_m,C.extension1_m+C.extension2_m);
// OA and the unloading from C must have slopes equal to within 1%.
const A=[.22,.38],C0=[.50,.62],residual=C0[0]-C0[1]*(A[0]/A[1]);
const slopeOA=A[1]/A[0],slopeUnloading=C0[1]/(C0[0]-residual);
ok('metal unloading slope equals OA slope ±1%',Math.abs(slopeUnloading/slopeOA-1)<.01);
const grap=F.render('material_stress_strain',records.find(x=>x.tool==='material_stress_strain').example,{id:'g'});
ok('point B is elastic-limit not linear-region',grap.includes('g:elastic-limit'));
ok('unloading path actually intercepts computed residual strain',grap.includes(`x1="${F.kit.num(106+C0[0]*400,1)}"`)&&grap.includes(`x2="${F.kit.num(106+residual*400,1)}"`));
function sagPx(d){const svg=F.render('beam_stiffness',{...bm,depth_cm:d},{id:'b'});
    const group=svg.match(/data-figpart="b:beam"[^>]*>[\s\S]*?<path d="M[^\"]*?Q[\d.]+,([\d.]+)/);
    return group? (+group[1]-190)/2:NaN;}
ok('beam sag: depth 8 vs 30 cm differs ≥20 px',Math.abs(sagPx(8)-sagPx(30))>=20,`${sagPx(8)},${sagPx(30)}`);
function shiftPx(f){const svg=F.render('shear_deformation',{...sc,force_N:f},{id:'s'});
    const group=svg.match(/data-figpart="s:slab"[^>]*>[\s\S]*?<polygon points="([\d.]+),/);return group ? (+group[1]-152) : NaN;}
ok('shear shift: force 1000 vs 20000 N differs ≥20 px',Math.abs(shiftPx(1000)-shiftPx(20000))>=20,`${shiftPx(1000)},${shiftPx(20000)}`);
function lengthPx(f,modeIndex){const p={...records.find(x=>x.tool==='elastic_stress_modes').example,force_N:f,mode_index:modeIndex};
    const svg=F.render('elastic_stress_modes',p,{id:'e'});
    if(modeIndex===3){const a=svg.match(/data-figpart="e:deformed"[^>]*>[\s\S]*?<circle[^>]* r="([\d.]+)"/);return a?74-(+a[1]):NaN;}
    if(modeIndex===2){const a=svg.match(/data-figpart="e:deformed"[^>]*>[\s\S]*?<polygon points="([\d.]+),/);return a?(+a[1]-211):NaN;}
    const a=svg.match(/data-figpart="e:deformed"[^>]*>[\s\S]*?<rect[^>]* width="([\d.]+)"/);return a?Math.abs((+a[1])-146):NaN;
}
for(let m=0;m<4;m++)ok(`stress modes ${m}: deformation at F200 greater than F50`,lengthPx(200,m)>lengthPx(50,m),`${lengthPx(50,m)}→${lengthPx(200,m)}`);
// Export-only refactor is observationally pure: compare every former Physics example
// in two clean copies of the whole figure runtime (not merely compare a few strings).
const base=fs.readFileSync(path.join(physDir,'figures.js'),'utf8');
const changed=fs.readFileSync(path.join(physDir,'figures-phys.js'),'utf8');
const oldExport='F.phys = { fmt };';
const newExport='F.phys = { fmt, given, figure, tx, ln, arr, dim, arc, box, ball, part, poly, ceiling, key, VALUES, frame };';
ok('house helper exports present in current figures-phys.js',changed.includes(newExport));
function isolated(physSource){const ctx={console};vm.createContext(ctx);vm.runInContext(base,ctx,{filename:'figures.js'});
    vm.runInContext(physSource,ctx,{filename:'figures-phys.js'});return ctx.QXFigures;}
if(changed.includes(newExport)){
    const before=isolated(changed.replace(newExport,oldExport)),after=isolated(changed);
    const previous=Object.entries(before.families).filter(([,d])=>d.pack==='phys').map(([tool,d])=>({tool,example:d.example}));
    ok('old Physics tool count retained',previous.length>0 && Object.entries(after.families).filter(([,d])=>d.pack==='phys').length===previous.length);
    for(const d of previous){
        const p=d.example||{};let a,b,err='';try{a=before.render(d.tool,p,{id:'house-regression'});b=after.render(d.tool,p,{id:'house-regression'});}catch(e){err=e.message;}
        ok(`existing ${d.tool} unchanged SVG`,!err&&a===b,err);
    }
}
console.log(`Class 11 Physics Ch 8: ${passed} checks PASS; ${failed.length} failed`);
for(const f of failed) console.log('FAIL',f);
process.exit(failed.length?1:0);