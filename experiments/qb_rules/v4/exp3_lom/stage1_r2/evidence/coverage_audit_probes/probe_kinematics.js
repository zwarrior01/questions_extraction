// Throwaway probe: what the existing JS solve tools can compute for Motion in a Straight Line rules.
const N=require('path').resolve(__dirname,'../../../../../../../frontend/notes')+'/';
['math-core.js','math-quantity.js','math-formulas.js','math-route.js','math-motion.js'].forEach(f=>require(N+f));
const M=globalThis.QXMath;
const T=(label,fn)=>{try{const r=fn();console.log('OK  ',label,'->',typeof r==='string'?r:JSON.stringify(r).slice(0,300));}catch(e){console.log('FAIL',label,'->',e.message.slice(0,200));}};
// SL-13 position derivatives
T('SL-13 v at t, x=t^3-6t^2+9t, t=2', ()=>M.run('position',{x:'t^3 - 6t^2 + 9t',find:'v',at:'2 s'}).summary);
T('SL-13 a at t', ()=>M.run('position',{x:'t^3 - 6t^2 + 9t',find:'a',at:'2 s'}).summary);
T('SL-01/18 distance 0..4 from x(t)', ()=>M.run('position',{x:'t^3 - 6t^2 + 9t',find:'distance',from:'0 s',to:'4 s'}).summary);
T('SL-01 displacement 0..4', ()=>M.run('position',{x:'t^3 - 6t^2 + 9t',find:'displacement',from:'0 s',to:'4 s'}).summary);
T('turn', ()=>M.run('position',{x:'t^3 - 6t^2 + 9t',find:'turn'}).summary);
T('degree 4 x(t)', ()=>M.run('position',{x:'t^4 - 2t^2',find:'distance',from:'0 s',to:'3 s'}).summary);
T('non-polynomial x(t)=sin', ()=>M.run('position',{x:'3sin(t)',find:'v',at:'1 s'}).summary);
// SL-05 inverse: a from u,v,s via route
T('SL-05 route find a given u,v,s', ()=>{const r=M.route({given:{'u@1':'5 m/s','v@1':'25 m/s','s@1':'150 m'},find:'a@1'});return r.stages.map(s=>s.formula||s.tool).join('>')+' cost '+r.cost;});
T('SL-05 route find t given u,v,s', ()=>{const r=M.route({given:{'u@1':'5 m/s','v@1':'25 m/s','s@1':'150 m'},find:'t@1'});return r.stages.map(s=>s.formula||s.tool).join('>');});
// SL-06 stopping distance two cases, same deceleration
T('SL-06 stopping distance case 2 from case 1', ()=>{const r=M.route({given:{'u@1':'20 m/s','v@1':'0 m/s','s@1':'40 m','u@2':'30 m/s','v@2':'0 m/s'},same:[['a@2','a@1']],find:'s@2'});return r.stages.map(s=>s.formula||s.tool).join('>');});
// SL-12 nth second
T('SL-12 s_nth formula', ()=>M.run('formula',{formula:'s_nth',find:'sn',given:{u:'2 m/s',a:'4 m/s^2',n:'3'}}).summary);
// SL-09 two times at a height: eq2 for t returns smallest positive root only
T('SL-09 eq2 t (u=20,a=-10,s=15)', ()=>M.run('formula',{formula:'eq2',find:'t',given:{u:'20 m/s',a:'-10 m/s^2',s:'15 m'}}).summary);
// SL-07 multiphase by route with cases: phase1 accel from rest, phase2 decel; v@2 start = v@1 end isn't expressible as u@2=v@1?
T('SL-07 two-phase via same u@2=v@1', ()=>{const r=M.route({given:{'u@1':'0 m/s','a@1':'2 m/s^2','t@1':'10 s','v@2':'0 m/s','a@2':'-4 m/s^2'},same:[['u@2','v@1']],find:'s@2'});return r.stages.map(s=>s.formula||s.tool).join('>');});
// SL-04 avg speed
T('SL-04 avg_speed_half', ()=>M.run('formula',{formula:'avg_speed_half',find:'vavg',given:{v1:'40 km/h',v2:'60 km/h'}}).summary);
// SL-11 catch-up with delay: quadratic coupling; simultaneous requires linear
T('SL-11 simultaneous (meeting) attempt', ()=>{const r=M.route({given:{'u@1':'0 m/s','a@1':'2 m/s^2','vs@2':'10 m/s'},same:[['t@1','t@2'],['s@1','d@2']],find:'t@1'});return JSON.stringify(r.stages.map(s=>s.tool||s.formula));});
process.exit(0);
