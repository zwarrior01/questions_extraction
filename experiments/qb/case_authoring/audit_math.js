const fs=require('fs'),path=require('path');
const root=path.resolve(__dirname,'../../..');
const katex=process.env.QB_KATEX_DIR?require(path.join(process.env.QB_KATEX_DIR,'katex.js')):require('katex');
require(path.join(root,'frontend/notes/figures.js'));require(path.join(root,'frontend/notes/llm-case-flow.js'));
const bank=require(path.resolve(__dirname,process.argv[2]||'bank.reviewed.json'));let count=0,errors=[];
function add(tex){try{katex.renderToString(tex,{throwOnError:true,trust:c=>c.command==='\\htmlClass',strict:'ignore'});count++;}catch(e){errors.push({tex,error:e.message});}}
function inspect(i){
 for(const x of [...i.problem.matchAll(/\$([^$]+)\$/g)])add(x[1]);
 for(const m of i.flow.moves)for(const s of [m.text,m.say,m.ask?.prompt,...(m.lines||[]),...(m.ask?.choices||[]),...(m.ask?.hints||[])].filter(Boolean)){
  const hits=[...s.matchAll(/\$([^$]+)\$/g)];if(hits.length)hits.forEach(x=>add(x[1]));else if(m.lines?.includes(s))add(s);
 }
}
for(const f of bank.families){
 if(f.kind==='decision'){for(const item of f.items)inspect(QXLLMCaseFlow.compileDecision(f,item));continue;}
 for(const c of f.cases)for(const v of f.variants){
 const i=QXLLMCaseFlow.compile(f,c,v.id);
 inspect(i);
 for(const o of c.options[v.id])add(QXLLMCaseFlow.fill(o.working,c.values));
}
}
fs.writeFileSync(path.resolve(__dirname,process.argv[3]||'math-audit.json'),JSON.stringify({expressions:count,errors},null,2)+'\n');
console.log(JSON.stringify({expressions:count,error_count:errors.length}));process.exitCode=errors.length?1:0;
