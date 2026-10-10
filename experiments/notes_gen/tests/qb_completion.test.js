'use strict';
const test=require('node:test'), assert=require('node:assert/strict'),fs=require('fs'),path=require('path');
const N=path.resolve(__dirname,'../../../frontend/notes'),R=path.join(N,'data/qb');
const QX=require(path.join(N,'qb-core.js'));require(path.join(N,'qb-generic.js'));
const G=require(path.join(N,'solve-guided.js')),Q=globalThis.QXMath.qty;
const read=p=>JSON.parse(fs.readFileSync(p,'utf8')),clone=x=>JSON.parse(JSON.stringify(x));
const names=['vec_basics','motion_statements','vec_products','disp_2d','graph_vyt','proj_synthesis','proj_incline','relative_frames','ucm_transfer'];
const T=n=>read(path.join(R,'templates',`phys11.mip.${n}.v1.json`));const P=n=>read(path.join(R,'instances',`phys11.mip.${n}.v1.json`));
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-8,`${a} != ${b}`);
function local(op,unit,x,y){return G.runChain({data:[],chain:[{id:'r',local:op,unit,in:op==='sqrt'?{q:x}:{x,y}}]}).r;}
test('named vector operations convert units and reject invalid dimensions and directions',()=>{
 near(Q.val(local('norm2','m','300 cm','4 m').v),5);
 near(Q.val(local('angle2','°','-1 m','1 m').v),135);
 near(Q.val(local('sqrt','m','250000 cm^2').v),5);
 assert.throws(()=>local('norm2','m','3 s','4 m'));
 assert.throws(()=>local('sqrt','m','4 m'));
 assert.throws(()=>local('sqrt','m','-4 m^2'));
 assert.throws(()=>local('angle2','°','0 m','0 m'));
});
test('all new families validate and each stored instance regenerates with no failed checks',()=>{
 for(const n of names){const t=T(n);assert.deepEqual(QX.validateTemplate(t),[]);assert.equal(t.status,'in_review');
 for(const i of P(n).instances){assert.deepEqual(QX.checkInstance(t,i).filter(c=>!c.ok),[],i.id);const {checks,fresh_check,...stored}=i;
 assert.deepEqual(JSON.parse(JSON.stringify(QX.generate(t,i.variant,i.context,i.seed))),stored,i.id);}}
});
test('matching has three separately judged shuffled rows with four distinct calculated values',()=>{
 for(const i of P('vec_products').instances.filter(i=>i.variant==='matching')){
 const pp=i.steps.flatMap(s=>s.parts);assert.equal(pp.length,3);
 for(const p of pp){assert.equal(p.kind,'choice');assert.equal(new Set(p.options.map(o=>o.tex)).size,4);assert.equal(p.options.filter(o=>o.correct).length,1);
 const right=p.options.find(o=>o.correct);assert.equal(QX.judgeChoice(p,right.id).kind,'right');
 assert.notEqual(QX.judgeChoice(p,p.options.find(o=>!o.correct).id).kind,'right');}}
});
test('calculated MCQs reject duplicate displayed options, tolerate no numerical near miss',()=>{
 const t=T('graph_vyt'),i=clone(P('graph_vyt').instances.find(i=>i.variant==='height_mcq')),p=i.steps.at(-1).parts[0];
 p.options[1].tex=p.options[0].tex;assert.ok(QX.checkInstance(t,i).some(c=>c.id==='calculated_options_four'&&!c.ok));
 assert.ok(P('graph_vyt').instances.filter(i=>i.variant==='height_mcq').every(i=>i.steps.at(-1).parts[0].tolerance===undefined));
});
test('new schema fields reject malformed operations, reflections and answer formats',()=>{
 for(const mutate of [t=>t.chain.find(s=>s.local==='norm2').in={q:'ax'},t=>t.variants.unit.reflection={prompt:'Why?'},t=>t.variants.unit.answer_format='eval',t=>t.figure.only_variants=['missing']]){const t=clone(T('vec_basics'));mutate(t);assert.ok(QX.validateTemplate(t).length);}
});
test('closed routes have zero average velocity and nonzero average speed',()=>{
 for(const i of P('disp_2d').instances.filter(i=>i.variant==='return_trip')){const pp=i.steps[0].parts;assert.equal(pp[0].value,0);assert.ok(pp[1].value>0);assert.equal(i.figure.close,true);}
});
test('vector algebra includes all quadrants, scalar classification and zero-product cases',()=>{
 const rows=P('vec_basics').instances;assert.ok(rows.some(i=>i.params.ax.startsWith('-')));assert.ok(rows.some(i=>i.params.ay.startsWith('-')));
 assert.equal(rows.filter(i=>i.variant==='classify').length,6);
 const t=T('vec_products');const p={...t.reference_cases[0].params,ax:'1 m',ay:'0 m',bx:'0 m',by:'1 m'};
 const i=QX.generate(t,'products',Object.keys(t.contexts)[0],123,p);near(i.steps[0].parts[0].value,0);near(i.steps[1].parts[0].value,1);
});
test('inverse rain reconstructs both observations and permits either ground horizontal sign',()=>{
 for(const i of P('relative_frames').instances.filter(i=>i.variant==='inverse_rain')){const pp=i.steps[0].parts,d=pp[0].value,x=pp[1].value,V=parseFloat(i.params.observer);near((x+V)/d,parseFloat(i.params.ta));near((V-x)/d,parseFloat(i.params.tb));}
});
test('minimum-speed projectile has a repeated target root and optimum incline beats nearby angles',()=>{
 for(const i of P('proj_synthesis').instances.filter(i=>i.variant==='minimum')){const [up,ang]=i.steps[0].parts,u=up.value,a=ang.value*Math.PI/180,D=parseFloat(i.params.D),h=parseFloat(i.params.hWall);near(D*Math.tan(a)-10*D**2/(2*u**2*Math.cos(a)**2),h);}
 for(const i of P('proj_incline').instances.filter(i=>i.variant==='optimal')){const [ap,lp]=i.steps[0].parts,a=ap.value*Math.PI/180,u=parseFloat(i.params.u),s=i.params.slope==='gentle'?.28:.6,c=i.params.slope==='gentle'?.96:.8,alpha=Math.atan2(s,c);
 const range=a=>2*u*u*Math.cos(a)*Math.sin(a-alpha)/(10*c*c);near(range(a),lp.value);assert.ok(range(a-.04)<lp.value&&range(a+.04)<lp.value);}
});
test('finite-interval average acceleration differs from instantaneous centripetal acceleration',()=>{
 for(const i of P('ucm_transfer').instances.filter(i=>i.variant==='average')){const pp=i.steps[1].parts;near(pp[0].value,-pp[1].value);assert.notEqual(pp[2].value,pp[3].value);}
});
test('three-line error analysis preserves old XY v1 and faults more than one position',()=>{
 const rows=read(path.join(R,'instances/phys11.mip.xy_const.v2.json')).instances.filter(i=>i.variant==='spot_error');assert.ok(rows.every(i=>i.worklines.length===3));assert.ok(new Set(rows.map(i=>i.fault.line)).size>1);
 assert.ok(read(path.join(R,'instances/index.json')).retired.some(p=>p.template==='phys11.mip.xy_const@1'));
});
test('whole chapter preview uses valid variants, at most two cards, and preserves original text',()=>{
 const real=path.join(N,'data/chapters/0c443508-6b4d-40ed-9b39-957189f55164'),prev=path.join(N,'data/chapters/qb-0c443508'),man=read(path.join(prev,'manifest.json'));assert.equal(man.topics.length,10);
 for(const topic of man.topics){const orig=read(path.join(real,topic.file)),note=read(path.join(prev,topic.file)),all=[];
 note.subtopics.forEach(s=>{s.blocks=s.blocks.filter(b=>{if(b.type==='qb_practice'){all.push(b);return false;}return true;});});assert.deepEqual(note,orig);
 assert.ok(all.length<=2);all.flatMap(b=>[b,...b.more||[]]).forEach(b=>{const [id,v]=b.template.split('@'),t=read(path.join(R,'templates',`${id}.v${v}.json`));assert.ok(t.variants[b.variant]);});}
});
test('every pre-existing template and pool retains its exact Git content hash',()=>{
 const crypto=require('crypto'),root=path.resolve(N,'../..'),snapshot=read(path.join(root,'experiments/qb/completion_compatibility.json'));
 for(const f of snapshot.files){const b=fs.readFileSync(path.join(root,f.path)),h=crypto.createHash('sha1').update(`blob ${b.length}\0`).update(b).digest('hex');assert.equal(h,f.sha,f.path);}
});
test('the historical Stage 2 review includes its retired XY v1 and all 36 original instances',()=>{
 const {stage2ReviewFiles}=require('../../qb/build_pool.js'),files=stage2ReviewFiles({});
 assert.equal(Object.keys(files).length,2);assert.equal(Object.values(files).reduce((n,s)=>n+JSON.parse(s).instances.length,0),36);
 assert.ok(Object.keys(files).every(p=>p.endsWith('.v1.json')));
});
