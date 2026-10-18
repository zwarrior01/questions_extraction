/* Execute in the repo root as:
 * node frontend/notes/test-elasticity-repo.js
 * These assertions load the actual QXFigures libraries, not a mock adapter.
 */
'use strict';
const assert=require('node:assert/strict');
const F=require('./figures.js');
require('./figures-phys.js');
require('./figures-elasticity.js');
const examples=[
['elastic_stress_modes',{mode_index:0,force_N:90,area_m2:0.004,length_m:2,deltaL_m:0.008,shift_m:0.006,volume_m3:0.02,deltaV_m3:-0.0002}],
['tensile_wire_lab',{force_N:100,length_m:2,radius_mm:0.8,youngs_modulus_GPa:200}],
['material_stress_strain',{mode_index:0,stage:3,unloading:true}],
['shear_deformation',{force_N:10000,area_m2:0.01,height_m:0.5,shear_modulus_GPa:30}],
['beam_stiffness',{load_N:900,span_m:2,width_cm:8,depth_cm:16,youngs_modulus_GPa:200,shape:'rectangle'}],
['bulk_compression',{pressure_MPa:20,bulk_modulus_GPa:2.2,volume_L:1}],
['composite_wire',{force_N:150,L1_m:1.5,L2_m:1.5,r1_mm:0.8,r2_mm:0.8,Y1_GPa:200,Y2_GPa:100}]
];
function near(a,b){assert.ok(Math.abs(a-b)<Math.abs(b)*1e-9+1e-15,`${a} vs ${b}`)}
for(const [key,p] of examples){assert.deepEqual(F.validate(key,p),[],`${key}: parameters`);let svg=F.render(key,p,{id:`chk-${key}`});assert.match(svg,/data-figpart=/);assert.match(svg,/<svg/);assert.match(svg,/data-answer-key=/);assert.match(F.render(key,{...p,values:false},{id:`q-${key}`}),/<svg/);assert.match(F.renderLive(key,p,{id:`live-${key}`}),/fig-live|<svg/);}
const [w,sh,b,bulk,comp]=['tensile_wire_lab','shear_deformation','beam_stiffness','bulk_compression','composite_wire'].map(s=>[s,examples.find(x=>x[0]===s)[1]]);
const ew=p=>F.compute(w[0],p).extension_m;near(ew({...w[1],radius_mm:1.6}),ew(w[1])/4);near(ew({...w[1],length_m:4}),ew(w[1])*2);
const es=p=>F.compute(sh[0],p).shift_m;near(es({...sh[1],force_N:20000}),es(sh[1])*2);
const eb=p=>F.compute(b[0],p).deflection_m;near(eb({...b[1],depth_cm:32}),eb(b[1])/8);near(eb({...b[1],span_m:4}),eb(b[1])*8);
assert.ok(F.compute(bulk[0],bulk[1]).volume_strain<0);
const cc=F.compute(comp[0],comp[1]);near(cc.total_extension_m,cc.extension1_m+cc.extension2_m);
console.log('PASS: seven tools registered with the real QXFigures engine, physics, question mode and live mode.');