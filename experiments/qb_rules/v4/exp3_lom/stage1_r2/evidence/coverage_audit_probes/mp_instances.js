const N=require('path').resolve(__dirname,'../../../../../../../frontend/notes')+'/';
const QX=require(N+'qb-core.js'); require(N+'qb-generic.js');
const fs=require('fs');
const ids=[['phys11.mip.vec_comp',2],['phys11.mip.vec_resultant',2],['phys11.mip.rel_vel',2],['phys11.mip.proj_height',2],['phys11.mip.proj_compare',2],['phys11.mip.ucm_num',2],['phys11.mip.xy_const',1],['phys11.mip.proj_constrained',1],['phys11.mip.proj_level',3]];
for(const [id,v] of ids){
  const t=JSON.parse(fs.readFileSync(N+`data/qb/templates/${id}.v${v}.json`));
  for(const variant of Object.keys(t.variants)){
    const cid=Object.keys(t.contexts||{variant:1})[0];
    let inst; try{ inst=QX.generate(t,variant,cid,3);}catch(e){console.log(id,variant,'ERR',e.message);continue;}
    const chk=QX.checkInstance(t,inst).filter(c=>!c.ok).map(c=>c.id);
    const choice=(inst.steps||[]).flatMap(s=>s.parts).filter(p=>p.kind==='choice').map(p=>p.options.map(o=>(o.correct?'*':'')+(o.text||o.tex||o.id)).join(' | '));
    console.log(`\n## ${id} ${variant} [fails:${chk}]\nQ: ${(inst.question||{}).text}\nA: ${inst.answer&&inst.answer.display} | wrong: ${(inst.wrong_answers||[]).map(w=>w.id+'='+w.display).join(', ')}\nchoices: ${choice.join(' || ').slice(0,400)}`);
  }
}
process.exit(0);
