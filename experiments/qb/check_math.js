/* Optional strict KaTeX audit. Install KaTeX 0.16.8 outside production, then:
   KATEX_MODULE=/absolute/path/to/katex/dist/katex.js node experiments/qb/check_math.js
   Does not write or publish anything. */
'use strict';
const fs=require('fs'),path=require('path');
const katex=require(process.env.KATEX_MODULE || 'katex');
const N=path.resolve(__dirname,'../../frontend/notes'),index=JSON.parse(fs.readFileSync(path.join(N,'data/qb/instances/index.json')));
let count=0;const errors=[];
function scan(x,id){
 if(typeof x==='string'){
  if(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/.test(x))errors.push({id,error:'unexpected control character'});
  for(const m of x.matchAll(/\$([^$]+)\$/g)){count++;try{katex.renderToString(m[1],{throwOnError:true,strict:'error'});}catch(e){errors.push({id,error:e.message});}}
 }else if(x && typeof x==='object')Object.values(x).forEach(y=>scan(y,id));
}
for(const p of index.pools){const j=JSON.parse(fs.readFileSync(path.join(N,p.file)));j.instances.forEach(i=>scan(i,i.id));}
console.log(JSON.stringify({expressions:count,errors},null,2));process.exitCode=errors.length?1:0;
