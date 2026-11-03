/* QA only; runtime index.html has no dependencies. Requires Playwright + Chromium. */
const {chromium}=require('playwright');
const fs=require('fs'),path=require('path'),http=require('http'),assert=require('assert');
const root=__dirname;
(async()=>{
 const server=http.createServer((req,res)=>{res.setHeader('Content-Type','text/html; charset=utf-8');res.end(fs.readFileSync(path.join(root,'index.html')));});
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||'/usr/bin/chromium',headless:true,args:['--no-sandbox']});
 const page=await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});
 const errors=[],external=[];page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error')errors.push(m.text());});page.on('request',r=>{if(!r.url().startsWith('http://127.0.0.1:'))external.push(r.url());});
 const qa=path.join(root,'qa');fs.mkdirSync(qa,{recursive:true});
 try{
  await page.goto(`http://127.0.0.1:${server.address().port}`);await page.waitForFunction(()=>window.chapterQA);
  const sections=await page.locator('.question').count();assert.equal(sections,44);
  await page.screenshot({path:path.join(qa,'opening-light.png')});
  // Physical scroll through the entire page in increments smaller than a phone screen.
  const scrollReport=await page.evaluate(async()=>{
   const seen=new Set();const overflow=[];let maxWidth=0;
   for(let y=0;y<document.documentElement.scrollHeight;y+=550){scrollTo(0,y);await new Promise(requestAnimationFrame);await new Promise(requestAnimationFrame);maxWidth=Math.max(maxWidth,document.documentElement.scrollWidth);for(const q of document.querySelectorAll('.question')){const r=q.getBoundingClientRect();if(r.bottom>62&&r.top<innerHeight)seen.add(q.id);}}
   for(const e of document.querySelectorAll('.question-text,.options li,.term,svg text,.step>p,.answer p')){const r=e.getBoundingClientRect();if(r.left<-.5||r.right>innerWidth+.5)overflow.push({text:e.textContent.slice(0,70),left:r.left,right:r.right,question:e.closest('.question')?.id});}
   return {seen:[...seen],maxWidth,overflow};
  });assert.equal(scrollReport.seen.length,44);assert.equal(scrollReport.maxWidth,390);assert.deepEqual(scrollReport.overflow,[]);
  // Exercise each transition at hidden, merge/roll, landed, complete and reverse positions.
  const motion=await page.evaluate(async()=>{
   const failures=[];let transitions=0,flights=0,merges=0,splits=0,rolls=0,cancellations=0,maxLandingError=0;
   for(const flow of chapterQA.flows){
    const rows=[...flow.element.querySelectorAll('.calcrow')];
    for(let i=1;i<rows.length;i++){
     const row=rows[i],data=flow.data.rows[i];transitions++;
     const sourceCounts={};for(const t of data.tokens){if(t.from.length>1)merges++;for(const id of t.from)sourceCounts[id]=(sourceCounts[id]||0)+1;}splits+=Object.values(sourceCounts).filter(n=>n>1).length;
     const top=row.getBoundingClientRect().top+scrollY;
     for(const progress of [0,.5,.79,1,.5,0,1]){
      scrollTo(0,Math.max(0,top-innerHeight*.8+150*progress));chapterQA.controller.refresh();await new Promise(requestAnimationFrame);
      const actual=+row.dataset.progress;
      if(Math.abs(actual-progress)>.02){failures.push({reason:'progress',actual,progress});continue;}
      if(progress===1&&[...row.querySelectorAll('.term')].some(t=>getComputedStyle(t).opacity!=='1'))failures.push({reason:'not settled',question:row.closest('.question').id});
      if(progress===.79){
       const base=flow.element.getBoundingClientRect();
       for(const g of flow.element.querySelectorAll('.flying-term[data-row="'+i+'"]')){const target=[...row.querySelectorAll('.term')].find(t=>t.dataset.token===g.dataset.target);if(!target)continue;const a=g.getBoundingClientRect(),b=target.getBoundingClientRect();const err=Math.max(Math.abs(a.left+a.width/2-(b.left+b.width/2)),Math.abs(a.top-b.top));maxLandingError=Math.max(maxLandingError,err);flights++;if(err>2)failures.push({reason:'landing',err,source:g.textContent,target:target.textContent});}
       rolls+=flow.element.querySelectorAll('.digit-roll').length;cancellations+=flow.element.querySelectorAll('.cancelled').length;
      }
     }
    }
   }
   return {transitions,flights,merges,splits,rolls,cancellations,maxLandingError,failures};
  });fs.writeFileSync(path.join(qa,'motion-report.json'),JSON.stringify(motion,null,2));assert.deepEqual(motion.failures,[]);assert(motion.merges>0&&motion.splits>0&&motion.rolls>0&&motion.cancellations>0);
  await page.evaluate(()=>{scrollTo(0,0);document.getElementById('all-lines').click();});await page.waitForTimeout(50);
  for(const n of ['2.5','2.32','2.44']){await page.locator(`[id="q-${n}"]`).scrollIntoViewIfNeeded();await page.screenshot({path:path.join(qa,`question-${n}.png`)});}
  await page.evaluate(()=>{scrollTo(0,0);document.getElementById('theme').click();});await page.screenshot({path:path.join(qa,'opening-dark.png')});
  assert.equal(await page.evaluate(()=>document.body.dataset.theme),'dark');
  await page.emulateMedia({reducedMotion:'reduce'});await page.evaluate(()=>{chapterQA.controller.setAll(false);chapterQA.controller.refresh();});
  const hidden=await page.locator('.term').evaluateAll(es=>es.filter(e=>getComputedStyle(e).opacity!=='1').length);assert.equal(hidden,0);
  await page.selectOption('#jump','q-2.44');assert(page.url().endsWith('#q-2.44'));
  await page.setViewportSize({width:320,height:844});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),320);
  await page.setViewportSize({width:768,height:1024});assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),768);
  // No JavaScript: the full chapter and static working remain readable.
  const staticPage=await browser.newPage({javaScriptEnabled:false,viewport:{width:390,height:844}});await staticPage.goto(`http://127.0.0.1:${server.address().port}`);assert.equal(await staticPage.locator('.question').count(),44);assert.equal(await staticPage.locator('.calcrow').count(),400);await staticPage.close();
  assert.deepEqual(errors,[]);assert.deepEqual(external,[]);
  const report={status:'PASS',viewport:'390x844',questions:sections,scroll:scrollReport,motion,consoleErrors:errors,externalRequests:external,reducedMotion:'all lines visible',additionalWidths:[320,768],staticFallback:'44 questions / 400 rows'};
  fs.writeFileSync(path.join(qa,'browser-report.json'),JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify(report,null,2));
 }finally{await browser.close();server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
