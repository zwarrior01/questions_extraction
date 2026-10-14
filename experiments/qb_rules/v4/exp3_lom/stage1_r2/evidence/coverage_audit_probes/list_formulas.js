const N=require('path').resolve(__dirname,'../../../../../../../frontend/notes')+'/';
const QX=require(N+'qb-core.js'); require(N+'qb-generic.js');
const M=require(N+'math-core.js');
const F=M.qty.FORMULAS;
console.log('n formulas',Object.keys(F).length);
for(const [id,f] of Object.entries(F)) console.log(id,'|',(f.latex||'').slice(0,70),'|',Object.keys(f.solve||{}).join(','));
process.exit(0);
