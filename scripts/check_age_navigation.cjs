const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium,webkit}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const stages=['0-2-months','3-5-months','6-8-months','9-11-months','1-2-years'];
const base='https://stusaurus.github.io/baby-cost-jp/';
const key='baby_cost_age_navigation_v1';
(async()=>{
  const evidence='age-navigation-evidence';
  fs.mkdirSync(evidence,{recursive:true});
  const report=[];
  for(const [name,engine] of [['chromium',chromium],['webkit',webkit]]){
    const browser=await engine.launch({headless:true});
    for(const width of [320,390,1440]){
      const page=await browser.newPage({viewport:{width,height:900}});
      const errors=[];
      page.on('pageerror',e=>errors.push(e.message));
      await page.route(base+'**',async route=>{
        const relative=new URL(route.request().url()).pathname.replace('/baby-cost-jp/','');
        let file=path.resolve('site',relative);
        if(fs.existsSync(file)&&fs.statSync(file).isDirectory())file=path.join(file,'index.html');
        if(fs.existsSync(file))await route.fulfill({path:file});else await route.abort();
      });
      const visible=async()=>{
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
        for(const img of await page.locator('.age-card img,.age-stage-hero img').all()){
          await img.evaluate(el=>el.decode());
          assert(await img.evaluate(el=>el.naturalWidth>0 && el.getBoundingClientRect().width>0));
        }
      };
      await page.goto(base+'parenting/age/');
      assert.equal(await page.locator('.age-card').count(),5);
      await visible();
      await page.screenshot({path:path.join(evidence,`${name}-${width}-index.png`),fullPage:true});
      for(const slug of stages){
        await page.goto(base+'parenting/age/');
        await page.locator(`[data-age-select="${slug}"]`).click();
        assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),slug);
        assert.equal(await page.locator('[data-age-save]').isDisabled(),true);
        assert.equal(await page.locator('.age-stage-nav [aria-current="page"]').count(),1);
        await visible();
        await page.screenshot({path:path.join(evidence,`${name}-${width}-${slug}.png`),fullPage:true});
        await page.goto(base);
        assert(await page.locator('[data-age-resume]').isVisible());
        await page.locator('[data-age-return]').click();
        assert(page.url().endsWith(slug+'/'));
        await page.locator('[data-age-clear]').click();
        assert.equal(await page.evaluate(k=>localStorage.getItem(k),key),null);
        await page.goto(base+'parenting/');
        assert.equal(await page.locator('[data-age-resume]').isVisible(),false);
        report.push({name,width,slug,pass:true});
      }
      await page.goto(base+'parenting/age/');
      await page.evaluate(k=>localStorage.setItem(k,'invalid'),key);
      await page.reload();
      assert.equal(await page.locator('[data-age-resume]').isVisible(),false);
      assert.deepEqual(errors,[]);
      await page.close();
    }
    await browser.close();
  }
  fs.writeFileSync(path.join(evidence,'results.json'),JSON.stringify(report,null,2));
  console.log(`Age navigation: ${report.length} stage/browser/width scenarios passed`);
})().catch(e=>{console.error(e);process.exitCode=1});
