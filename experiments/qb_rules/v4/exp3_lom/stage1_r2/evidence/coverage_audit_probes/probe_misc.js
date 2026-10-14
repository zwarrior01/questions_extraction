// Throwaway probe: remaining capability claims (SL-10, SL-14/15, MP-15, MP-20, MP-22, MP-25).
const N=require('path').resolve(__dirname,'../../../../../../../frontend/notes')+'/';
['math-core.js','math-quantity.js','math-formulas.js','math-route.js','math-motion.js'].forEach(f=>require(N+f));
const G=require(N+'solve-guided.js');
const M=globalThis.QXMath, Q=M.qty;
const T=(label,fn)=>{try{console.log('OK  ',label,'->',fn());}catch(e){console.log('FAIL',label,'->',e.message.slice(0,220));}};
T('SL-10 release from balloon rising 5 m/s at 30 m: eq2 t with u=+5, a=-10, s=-30', ()=>M.run('formula',{formula:'eq2',find:'t',given:{u:'5 m/s',a:'-10 m/s^2',s:'-30 m'}}).summary+' (expect 3 s)');
T('SL-14/15 polynomial tools available', ()=>Object.keys(M.poly).join(','));
T('MP-15 max height via eq3 v=0 (uy=12, a=-9.8)', ()=>M.run('formula',{formula:'eq3',find:'s',given:{v:'0 m/s',u:'12 m/s',a:'-9.8 m/s^2'}}).summary);
const run=(data,chain)=>{const o=G.runChain({data,chain},null);return Object.entries(o).map(([k,q])=>k+'='+(+Q.val(q.v).toFixed(4))+' '+q.unit).join(', ');};
T('MP-20 |dp| = m g t via product chain', ()=>run([{sym:'m',value:'0.4 kg'},{sym:'g',value:'10 m/s^2'},{sym:'t',value:'1.5 s'}],[{id:'dp',local:'product',unit:'kg m/s',in:{m:'m',g:'g',t:'t'}}]));
T('MP-25 omega from rpm via product chain (2*pi/60)', ()=>run([{sym:'n',value:'90'},{sym:'k',value:'0.10471975511965977'}],[{id:'w',local:'product',unit:'rad/s',in:{n:'n',k:'k'}}]));
T('MP-25 period formula T = 1/nu', ()=>M.run('formula',{formula:'period',find:'Tp',given:{nu:'5 Hz'}}).summary);
T('MP-22 |dv| needs sin(dtheta/2): is there a formula?', ()=>Object.keys(Q.FORMULAS).filter(k=>/chord|delta_v|dv|ucm/.test(k)).join(',')||'none');
process.exit(0);
