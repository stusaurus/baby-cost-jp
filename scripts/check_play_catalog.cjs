const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium,webkit}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const base='https://stusaurus.github.io/baby-cost-jp/';
const stages=['0-2-months','3-5-months','6-8-months','9-11-months','1-2-years'];
const key='baby_cost_age_navigation_v1';
(async()=>{
  const evidence='play-catalog-evidence';fs.mkdirSync(evidence,{recursive:true});
  for(const [name,engine] of [['chromium',chromium],['webkit',webkit]]){
    const browser=await engine.launch();
    try {
      for(const width of [320,390,1440]){
        const page=await browser.newPage({viewport:{width,height:900}});
        try {
          const errors=[];page.on('pageerror',e=>errors.push(e.message));
          await page.route(base+'**',async route=>{
            let file=path.resolve('site',new URL(route.request().url()).pathname.replace('/baby-cost-jp/',''));
            if(fs.existsSync(file)&&fs.statSync(file).isDirectory())file=path.join(file,'index.html');
            if(fs.existsSync(file))await route.fulfill({path:file});else await route.abort();
          });
          await page.goto(base+'parenting/play/');
          assert.equal(await page.locator('.play-tile:visible').count(),65);
          assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
          await page.screenshot({path:path.join(evidence,name+'-'+width+'-cover.jpg')});
          await page.evaluate(k=>localStorage.setItem(k,'6-8-months'),key);
          await page.reload();
          assert.equal(await page.locator('.play-tile:visible').count(),13);
          assert((await page.locator('[data-play-today-card] a').getAttribute('href')).includes('/6-8-months/'));
          await page.locator('#play-no-tools').check();await page.locator('#play-short').check();
          const first=page.locator('.play-tile:visible').first();
          const id=await first.getAttribute('data-play-id');
          await first.locator('button').click();await page.locator('#play-saved').check();
          assert.equal(await page.locator('.play-tile:visible').count(),1);
          await first.locator('a').click();
          assert(page.url().endsWith('#'+id));
          assert.equal(await page.locator('#'+id+' button[aria-pressed="true"]').getAttribute('aria-pressed'),'true');
          await page.locator('#'+id+' button').click();
          await page.goto(base+'parenting/play/');
          await page.locator('#play-saved').check();
          assert(await page.locator('[data-play-empty]').isVisible());
          await page.locator('[data-play-reset]').click();
          assert.equal(await page.locator('.play-tile:visible').count(),65);
          for (const stage of stages) {
            const cards=page.locator('.play-tile[data-stage="'+stage+'"]');
            assert.equal(await cards.count(),13);
            for (const card of await cards.all()) {
              const id=await card.getAttribute('data-play-id');
              assert.equal(await card.locator('a').getAttribute('href'),base+'parenting/play/'+stage+'/#'+id);
            }
          }
          for(const stage of stages){
            await page.goto(base+'parenting/play/'+stage+'/');
            assert.equal(await page.locator('.play-chapter').count(),13);
            assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
            for(const img of await page.locator('.play-chapter img').all()){await img.evaluate(e=>{e.loading="eager";return e.decode()});assert(await img.evaluate(e=>e.naturalWidth>0));}
            const added=await page.locator('.play-chapter').all();
            for (const chapter of added.slice(-2)) {
              await chapter.scrollIntoViewIfNeeded();
              assert(await chapter.getByRole('heading',{name:'安全のポイント'}).isVisible());
              assert.equal(await chapter.locator('ol li').count(),3);
            }
            await page.screenshot({path:path.join(evidence,name+'-'+width+'-'+stage+'.jpg')});
          }
          assert.deepEqual(errors,[]);
        } finally { await page.close(); }
      }
    } finally { await browser.close(); }
  }
  console.log('Play catalog: 36 pages (index + 5 stages × 6 browser-width combinations), filters and persistence passed');
})().catch(e=>{console.error(e);process.exitCode=1});
