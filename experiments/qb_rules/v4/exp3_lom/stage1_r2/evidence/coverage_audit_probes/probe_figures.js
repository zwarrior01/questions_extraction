// Throwaway probe: can the figure library draw the stimuli the SL graph rules need, with hints off?
const N=require('path').resolve(__dirname,'../../../../../../../frontend/notes')+'/';
const F=require(N+'figures.js'); require(N+'figures-phys.js');
const FF=globalThis.QXFigures||F;
const T=(label,tool,p)=>{try{const e=FF.validate(tool,p); if(e.length){console.log('INVALID',label,e.slice(0,3));return;} const s=FF.render(tool,p,{id:'t'}); console.log('OK  ',label,'svg chars',s.length,'| has <path:',(s.match(/<path/g)||[]).length);}catch(e){console.log('FAIL',label,e.message.slice(0,200));}};
T('SL-17 x-t graph from x(t)=t^3-6t^2+9t with labelled points','motion_plot',{x:{label:'t (s)',min:0,max:4,ticks:[0,1,2,3,4]},y:{label:'x (m)',min:-1,max:5,ticks:[0,2,4]},curves:[{id:'x',fn:'t^3-6*t^2+9*t',from:0,to:4}],points:[{id:'P',at:[1,4],label:'P'},{id:'Q',at:[2,2],label:'Q'}],hints:false});
T('SL-18 piecewise v-t graph with signed areas','motion_plot',{x:{label:'t (s)',min:0,max:8,ticks:[0,2,4,6,8]},y:{label:'v (m/s)',min:-4,max:6,ticks:[-4,0,2,4,6]},curves:[{id:'v',points:[[0,0],[2,6],[5,6],[8,-3]],smooth:false}],areas:[{id:'a1',curve:'v',from:0,to:6}],hints:false});
T('MP-04 vector_diagram two vectors','vector_diagram',{vectors:[{name:'A',from:[0,0],to:[4,0]},{name:'B',from:[0,0],to:[2,3]}]});
T('UM-08 vernier with zero error','vernier_caliper',{reading:2.34,zero_error:0.03});
T('UM-07 target_shots','target_shots',{kind:'precise'});
process.exit(0);
