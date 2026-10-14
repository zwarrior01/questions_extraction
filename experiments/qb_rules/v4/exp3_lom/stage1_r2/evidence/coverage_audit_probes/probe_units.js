// Throwaway probe: units/angles/conversions in math-quantity.js (UM-03, UM-04, UM-12 relevance)
const N=require('path').resolve(__dirname,'../../../../../../../frontend/notes')+'/';
['math-core.js','math-quantity.js','math-formulas.js'].forEach(f=>require(N+f));
const M=globalThis.QXMath, Q=M.qty;
console.log('n units', Object.keys(Q.UNITS).length);
console.log('angle-ish units', Object.keys(Q.UNITS).filter(k=>/rad|°|deg|arc|'|"|min|sec|sr/.test(k)).join(' '));
console.log('length units', Object.keys(Q.UNITS).filter(k=>{const d=Q.UNITS[k].dim;return d.join(',')===Q.DIM.L.join(',')}).join(' '));
const T=(label,fn)=>{try{console.log('OK  ',label,'->',fn());}catch(e){console.log('FAIL',label,'->',e.message.slice(0,160));}};
T('convert 1 deg to rad', ()=>M.run('convert',{q:'1 °',to:'rad'}).summary);
T('convert 1 arcsec to rad', ()=>M.run('convert',{q:'1 arcsec',to:'rad'}).summary);
T('convert 3 ly to m', ()=>M.run('convert',{q:'3 ly',to:'m'}).summary);
T('convert 2 AU to m', ()=>M.run('convert',{q:'2 AU',to:'m'}).summary);
T('convert 5 g/cm^3 to kg/m^3', ()=>M.run('convert',{q:'5 g/cm^3',to:'kg/m^3'}).summary);
T('convert 7 dyn to N', ()=>M.run('convert',{q:'7 dyn',to:'N'}).summary);
T('convert 1 erg to J', ()=>M.run('convert',{q:'1 erg',to:'J'}).summary);
T('convert 3 fermi', ()=>M.run('convert',{q:'3 fm',to:'m'}).summary);
process.exit(0);
