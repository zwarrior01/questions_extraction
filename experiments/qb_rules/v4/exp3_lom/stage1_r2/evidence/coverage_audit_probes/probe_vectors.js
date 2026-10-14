// Throwaway probe: relative motion (SL-21), rotated-axis components (MP-05), angle from components (MP-06/MP-11), via existing tools.
const N=require('path').resolve(__dirname,'../../../../../../../frontend/notes')+'/';
['math-core.js','math-quantity.js','math-formulas.js','math-route.js','math-motion.js'].forEach(f=>require(N+f));
const G=require(N+'solve-guided.js');
const M=globalThis.QXMath, Q=M.qty;
const T=(label,fn)=>{try{console.log('OK  ',label,'->',fn());}catch(e){console.log('FAIL',label,'->',e.message.slice(0,220));}};
T('SL-21 meeting time: rel_opp then speed', ()=>{const r=M.route({given:{'vA@1':'15 m/s','vB@1':'10 m/s','d@2':'500 m'},same:[['vs@2','vr@1']],find:'t@2',formulas:['rel_opp@1','speed@2']});return r.stages.map(s=>s.formula||s.tool).join('>');});
// MP-05: component along an axis rotated by phi: comp_x with theta' = theta - phi through a guided chain
const plan={data:[{sym:'A',value:'10 m'},{sym:'th',value:'50 °'},{sym:'phi',value:'20 °'}],
  chain:[{id:'thp',local:'sum',unit:'°',in:{a:'th',b:'phi'},signs:{a:1,b:-1}},{id:'ax',formula:'comp_x',find:'ux',unit:'m',in:{u:'A',th:'$thp'}}]};
T('MP-05 rotated-axis component via runChain', ()=>{const o=G.runChain(plan,null);return Object.entries(o).map(([k,q])=>k+'='+Q.val(q.v).toFixed(4)+' '+q.unit).join(', ')+'  (expect 10cos30=8.6603)';});
// MP-06/11: angle from components via height_distance (h = x tan th) solved for th
T('MP-06 angle from components: height_distance solve th (x=-3,h=4 -> quadrant?)', ()=>M.run('formula',{formula:'height_distance',find:'th',given:{h:'4 m',xh:'-3 m'}}).summary);
T('MP-06 angle positive comps', ()=>M.run('formula',{formula:'height_distance',find:'th',given:{h:'4 m',xh:'3 m'}}).summary);
T('MP-07 work_angle (dot product in magnitude-angle form)', ()=>M.run('formula',{formula:'work_angle',find:'W',given:{F:'10 N',s:'5 m',th:'120 °'}}).summary);
T('MP-24 resultant_perp for total acceleration (F-dimensioned symbols only?)', ()=>M.run('formula',{formula:'resultant_perp',find:'Fres',given:{F1:'3 m/s^2',F2:'4 m/s^2'}}).summary);
T('MP-24 pythagoras on accelerations', ()=>M.run('formula',{formula:'pythagoras',find:'hyp',given:{la:'3 m/s^2',lb:'4 m/s^2'}}).summary);
process.exit(0);
