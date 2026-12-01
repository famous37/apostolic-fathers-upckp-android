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
  await page.addInitScript(()=>{window.actionCalls=[];window.FathersAndroid={copy:text=>window.actionCalls.push({action:'copy',text}),share:text=>window.actionCalls.push({action:'share',text}),systemDark:()=>false,theme:()=>{},fullscreen:()=>{}}});
  await page.goto(pathToFileURL(path.join(assets,'index.html')).href);
  assert.deepEqual(await page.locator('#nav button').evaluateAll(bs=>bs.map(b=>b.dataset.view)),['library','search','bookmarks']);
  assert.equal(await page.locator('main h1').textContent(),'Бібліотека');
  const en=JSON.parse(fs.readFileSync(path.join(assets,'data-en.js'),'utf8').replace(/^window\.BOOKS_EN\s*=\s*/,'').trim().replace(/;$/,''));
  assert.equal(en.filter(x=>x.text).length,14);
  assert.equal(new Set(en.map(x=>x.id)).size,en.length);
  await page.evaluate(()=>{window.languageSwitchSentinel=Date.now();window.addEventListener('beforeunload',()=>{window.languageSwitchSentinel=0})});
  const sentinel=await page.evaluate(()=>window.languageSwitchSentinel);
  await page.locator('#language').click();
  await page.waitForFunction(()=>document.documentElement.lang==='en');
  assert.equal(await page.evaluate(()=>window.languageSwitchSentinel),sentinel,'Switch must not reload WebView');
  assert.equal(await page.locator('#nav [data-view=search]').getAttribute('aria-label'),'Search');
  await page.locator('#topSettings').click();
  assert.match(await page.locator('.edition-credits').textContent(),/Lightfoot.*Harmer/);
  await page.locator('#back').click();
  assert.equal(await page.locator('main h1').textContent(),'Library');
  await page.locator('.listbox .item').first().click();
  assert.match(await page.locator('main h1').textContent(),/Didache/);
  assert.match(await page.locator('.reading').textContent(),/two ways/i);
  await page.locator('.reading .para').nth(1).click();
  await page.locator('#addmark').click();
  assert.equal(await page.evaluate(()=>JSON.parse(localStorage.getItem('apostolic-v2-en')).marks.length),1);
  await page.locator('#language').click();
  await page.waitForFunction(()=>document.documentElement.lang==='uk');
  assert.equal(await page.locator('main h1').textContent(),'Бібліотека');
  assert.equal(await page.evaluate(()=>JSON.parse(localStorage.getItem('apostolic-v2')).marks.length),0);
  assert.equal(await page.evaluate(()=>window.languageSwitchSentinel),sentinel);
  assert.equal(await page.locator('#nav [data-view=search]').getAttribute('aria-label'),'Пошук');
  await page.locator('#topSettings').click();
  assert.match(await page.locator('.edition-credits').textContent(),/Lightfoot.*Harmer/);
  await page.locator('#back').click();
  // Repeated switching, persistence and every English work.
  await page.locator('#language').click();
  for(const work of en.filter(x=>x.text)){
    await page.evaluate(id=>go({view:'reader',id},{root:true}),work.id);
    assert.equal(await page.locator('.reader-head h1').textContent(),work.title);
    assert.ok(await page.locator('.reading .para').count()>1);
  }
  await page.locator('#language').click();
  assert.equal(await page.locator('main h1').textContent(),'Бібліотека');
  assert.equal(await page.evaluate(()=>window.languageSwitchSentinel),sentinel);
  await page.locator('#language').click();
  await page.reload();
  assert.equal(await page.locator('main h1').textContent(),'Library');
  assert.equal(await page.evaluate(()=>JSON.parse(localStorage.getItem('apostolic-v2-en')).marks.length),1);
  await page.locator('#language').click();
  assert.equal(await page.locator('main h1').textContent(),'Бібліотека');
  await page.locator('.listbox .item').first().click();
  await page.locator('.reading .para').first().waitFor();
  await page.evaluate(()=>window.updateSafeInsets(58,24));
  async function bounds(){return page.evaluate(()=>{const e=document.querySelector('main'),m=e.getBoundingClientRect(),s=getComputedStyle(e);return {top:m.top,bottom:m.bottom,height:innerHeight,header:document.querySelector('.top').getBoundingClientRect().bottom,nav:document.querySelector('#nav').getBoundingClientRect().top,padTop:parseFloat(s.paddingTop),padBottom:parseFloat(s.paddingBottom),scrollTopPad:parseFloat(s.scrollPaddingTop),scrollBottomPad:parseFloat(s.scrollPaddingBottom)}})}
  let b=await bounds();assert.equal(b.top,0);assert.equal(b.bottom,b.height);assert.ok(b.padTop>=b.header+10&&b.padBottom>=b.height-b.nav+10);assert.ok(b.scrollTopPad>=b.header&&b.scrollBottomPad>=b.height-b.nav);
  assert.equal(await page.locator('.progress,.floating-mark,.reader-position,#reader-position').count(),0);
        assert.equal(await page.getByText(/^Прочитано\s+\d+%$/).count(),0);
  assert.equal(await page.locator('#nav [aria-current=page]').getAttribute('data-view'),'library');
  const glass=await page.evaluate(()=>{const e=document.querySelector('.top'),n=document.querySelector('#nav');return [getComputedStyle(e).backgroundColor,getComputedStyle(n).backgroundColor]});
  assert.ok(glass.every(c=>c.startsWith('rgba(')&&Number(c.split(',').pop().replace(')',''))<1),JSON.stringify(glass));
  await page.locator('main').evaluate(e=>e.scrollTop=700);
  await page.waitForFunction(()=>document.body.classList.contains('is-scrolling'));
  const moving=await page.evaluate(()=>getComputedStyle(document.querySelector('.top')).backgroundColor);
  assert.notEqual(moving,glass[0]);
  await page.locator('#focusReader').click();
  await page.evaluate(()=>window.updateSafeInsets(58,24)); // simulate stale cutout or status inset
  b=await bounds();assert.equal(b.top,0);assert.equal(b.bottom,b.height);
  for(const s of ['.top','#nav','#paragraphActions','.reader-foot'])assert.equal(await page.locator(s).isVisible(),false,s);
  await page.locator('main').evaluate(e=>e.scrollTop+=350);
  b=await bounds();assert.equal(b.top,0);assert.equal(b.bottom,b.height);
  await page.setViewportSize({width:915,height:412});
  b=await bounds();assert.equal(b.top,0);assert.equal(b.bottom,b.height);
  assert.equal(await page.evaluate(()=>window.appBack()),true);
  b=await bounds();assert.equal(b.top,0);assert.equal(b.bottom,b.height);assert.ok(b.padTop>=b.header+10&&b.padBottom>=b.height-b.nav+10);assert.ok(b.scrollTopPad>=b.header&&b.scrollBottomPad>=b.height-b.nav);
  await page.setViewportSize({width:412,height:915});
  await page.locator('#topSettings').click();
  await page.locator('select').first().selectOption('dark');
  assert.equal(await page.locator('body').getAttribute('data-theme'),'dark');
  await page.evaluate(()=>window.appBack());
  await page.locator('#focusReader').click();
  b=await bounds();assert.equal(b.top,0);assert.equal(b.bottom,b.height);
  await page.evaluate(()=>window.appBack());
  await page.locator('#nav [data-view=library]').click();
  assert.equal(await page.locator('main h1').textContent(),'Бібліотека');
  assert.equal(await page.getByText('Продовжити читання',{exact:true}).count(),1);
  await page.locator('.panel .item').first().click();
  await page.locator('.reading .para').first().click();
  const chosen=await page.locator('.reading .para.selected').textContent();
  assert.equal(await page.locator('#paragraphActions button').count(),3);
  assert.deepEqual(await page.locator('#paragraphActions button').evaluateAll(bs=>bs.map(b=>b.textContent)),['','','']);
  await page.locator('#copyParagraph').click();
  await page.locator('#shareParagraph').click();
  assert.deepEqual(await page.evaluate(()=>window.actionCalls),[{action:'copy',text:chosen},{action:'share',text:chosen}]);
  await page.locator('#addmark').click();
  assert.equal(await page.locator('#addmark').getAttribute('aria-pressed'),'true');
  await page.evaluate(()=>window.appBack());
  assert.equal(await page.locator('#paragraphActions').count(),0);
  assert.equal(await page.locator('.reading').count(),1);
  await page.locator('#nav [data-view=bookmarks]').click();
  assert.equal(await page.locator('.bookmark-row').count(),1);
  await page.locator('.bookmark-row .item').click();
  assert.equal(await page.locator('.reading .para.saved').count(),1);
  await page.locator('#nav [data-view=bookmarks]').click();
  await page.locator('.bookmark-row .delete').click();
  assert.equal(await page.locator('.bookmark-row').count(),0);
  await page.locator('#nav [data-view=search]').click();
  await page.locator('.searchbox').fill('Церква');
  await page.locator('.result').first().waitFor();
  await page.locator('.result').first().click();
  assert.ok(await page.locator('.reading mark').count()>0);
  await page.evaluate(()=>window.appBack());
  assert.equal(await page.locator('.searchbox').inputValue(),'Церква');
  for(const theme of ['light','dark','sepia']){
    await page.locator('#topSettings').click();await page.locator('select').first().selectOption(theme);await page.evaluate(()=>window.appBack());
    for(const width of [320,412,915]){
      await page.setViewportSize({width,height:width===915?412:915});
      for(const entry of entries.filter(e=>e.source)){
        await page.evaluate(id=>{go({view:'reader',id},{root:true})},entry.id);
        assert.equal(await page.locator('.reader-head h1').textContent(),entry.title);
        assert.equal(await page.locator('.progress,.floating-mark,.reader-position,#reader-position').count(),0);
        assert.equal(await page.getByText(/^Прочитано\s+\d+%$/).count(),0);
        const g=await page.evaluate(()=>{const m=document.querySelector('main'),h=document.querySelector('.top'),n=document.querySelector('#nav'),title=document.querySelector('.reader-head h1');return {top:m.getBoundingClientRect().top,header:h.getBoundingClientRect().bottom,bottom:m.getBoundingClientRect().bottom,nav:n.getBoundingClientRect().top,wide:m.scrollWidth>m.clientWidth+1,titleWidth:title.getBoundingClientRect().width,mainWidth:m.clientWidth,height:innerHeight,padTop:parseFloat(getComputedStyle(m).paddingTop),padBottom:parseFloat(getComputedStyle(m).paddingBottom)}});
        assert.equal(g.top,0);assert.equal(g.bottom,g.height);assert.ok(g.padTop>=g.header+10&&g.padBottom>=g.height-g.nav+10);
        assert.equal(g.wide,false);
        assert.ok(g.titleWidth<=g.mainWidth);
      }
    }
  }
  assert.deepEqual(errors,[]);
  console.log('PASS: 26 texts x 3 themes x 3 widths, glass opacity and safe scroll padding, three tabs, paragraph actions, bookmarks, search, resume, rotation, fullscreen and back navigation');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
