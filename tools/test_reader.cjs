const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const {pathToFileURL}=require('node:url');
const path=require('node:path');
const fs=require('node:fs');
(async()=>{
 const assets=path.resolve('app/src/main/assets');
 const entries=JSON.parse(fs.readFileSync(path.join(assets,'data.js'),'utf8').replace(/^window\.BOOKS\s*=\s*/,'').trim().replace(/;$/,''));
 assert.equal(entries.length,39);
 assert.equal(entries.filter(x=>x.source).length,26);
 for(const x of entries.filter(x=>x.source))assert.equal(x.text,fs.readFileSync(path.join(assets,'library',x.source),'utf8').replace(/^\uFEFF/,''));
 const browser=await chromium.launch({headless:true});
 try{
  const page=await browser.newPage({viewport:{width:412,height:915},reducedMotion:'reduce'});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto(pathToFileURL(path.join(assets,'index.html')).href);
  await page.locator('.listbox .item').first().click();
  await page.locator('.reading .para').first().waitFor();
  await page.evaluate(()=>window.updateSafeInsets(58,24));
  async function bounds(){return page.evaluate(()=>{const m=document.querySelector('main').getBoundingClientRect();return {top:m.top,bottom:m.bottom,height:innerHeight,header:document.querySelector('.top').getBoundingClientRect().bottom,nav:document.querySelector('#nav').getBoundingClientRect().top}})}
  let b=await bounds();assert.equal(b.top,b.header);assert.equal(b.bottom,b.nav);
  await page.locator('main').evaluate(e=>e.scrollTop=700);
  await page.locator('#focusReader').click();
  await page.evaluate(()=>window.updateSafeInsets(58,24)); // simulate stale cutout or status inset
  b=await bounds();assert.equal(b.top,0);assert.equal(b.bottom,b.height);
  for(const s of ['.top','#nav','#addmark','.progress','.reader-foot'])assert.equal(await page.locator(s).isVisible(),false,s);
  await page.locator('main').evaluate(e=>e.scrollTop+=350);
  b=await bounds();assert.equal(b.top,0);assert.equal(b.bottom,b.height);
  await page.setViewportSize({width:915,height:412});
  b=await bounds();assert.equal(b.top,0);assert.equal(b.bottom,b.height);
  assert.equal(await page.evaluate(()=>window.appBack()),true);
  b=await bounds();assert.equal(b.top,b.header);assert.equal(b.bottom,b.nav);
  await page.setViewportSize({width:412,height:915});
  await page.locator('#topSettings').click();
  await page.locator('select').first().selectOption('dark');
  assert.equal(await page.locator('body').getAttribute('data-theme'),'dark');
  await page.evaluate(()=>window.appBack());
  await page.locator('#focusReader').click();
  b=await bounds();assert.equal(b.top,0);assert.equal(b.bottom,b.height);
  assert.deepEqual(errors,[]);
  console.log('PASS: 26 texts, normal and immersive viewport, stale inset, rotation, settings, back navigation');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
