// Read-only published-snapshot QA. Network analytics and purchase navigation are blocked.
const fs=require('node:fs'),path=require('node:path'),http=require('node:http');
const {spawnSync}=require('node:child_process');
const assert=require('node:assert/strict');
const {JSDOM}=require('jsdom');
const {chromium,webkit}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const base='https://stusaurus.github.io/baby-cost-jp/',route='diapers/pants/m/';
const output=process.env.PURCHASE_QA_OUTPUT||'purchase-planner-evidence';
async function published(file){
 if(process.env.PUBLISHED_SITE_DIR)return fs.readFileSync(path.join(process.env.PUBLISHED_SITE_DIR,file),'utf8');
 const r=await fetch(base+file);assert.equal(r.status,200);return r.text();
}
const money=n=>'¥'+n.toLocaleString('ja-JP');
(async()=>{
 fs.mkdirSync(output,{recursive:true});
 const original=await published(route+'index.html');
 const snapshot=JSON.parse(await published('data/latest.json'));
 assert.equal(snapshot.pricing_scope,'rakuten_postage_included_or_free_shipping');
 const originalDOM=new JSDOM(original),doc=originalDOM.window.document;
 const catalog=snapshot.categories['pants-m'].products;
 assert(catalog.length>=2);
 const buttons=[...doc.querySelectorAll('[data-compare-add]')];
 assert.equal(buttons.length,catalog.length);
 const products=catalog.map((p,i)=>{
  const b=buttons[i];assert.equal(b.dataset.compareId,p.source_id);
  assert.equal(Number(b.dataset.comparePrice),p.price_yen);
  assert.equal(b.dataset.compareUrl,p.affiliate_url);
  assert.equal(Number(b.dataset.compareUnit),p.unit_price);
  assert.equal(b.closest('.product').dataset.sortQuantity,Number(p.quantity.total).toFixed(6));
  // Pre-STEP81 published snapshots have a declared filtered-query scope but no
  // per-product field. That explicit historical provenance is used ONLY in QA.
  // Unknown provenance in application data is never filled by the calculator.
  return {...p,url:p.affiliate_url,image:b.dataset.compareImage,
   shipping_basis:Object.hasOwn(p,'shipping_basis')?p.shipping_basis:'rakuten_postage_filter'};
 });
 const imageCache=new Map();
 await Promise.all(products.map(async p=>{if(!p.image)return;try{const r=await fetch(p.image,{signal:AbortSignal.timeout(15000)});if(r.ok)imageCache.set(p.image,{body:Buffer.from(await r.arrayBuffer()),contentType:r.headers.get('content-type')||'image/jpeg'})}catch(_){}}));
 const marketplace_pairs=[...doc.querySelectorAll('section[id="marketplace-comparison"],section[id^="marketplace-comparison-"]')].map(card=>{
   const panel=card.querySelector('[data-marketplace-plan]');
   const r=card.querySelector('a[data-affiliate="rakuten"]'),y=card.querySelector('a[data-affiliate="yahoo"]');
   assert(panel&&r&&y);assert.equal(r.dataset.productId,y.dataset.productId);
   assert.equal(r.dataset.size,'m');assert.equal(y.dataset.size,'m');
   const pieces=Number(panel.dataset.casePieces),rp=Number(panel.dataset.rakutenPrice),yp=Number(panel.dataset.yahooPrice);
   assert(pieces>0&&rp>0&&yp>0);
   // QA only: reuse a cached actual image only from the identical affiliate destination.
   const destination=url=>{try{return new URL(new URL(url).searchParams.get('pc')).href.replace(/\/$/,'')}catch(_){return ''}};
   const target=destination(r.href);
   const matching=products.filter(p=>target&&destination(p.url)===target&&imageCache.has(p.image));
   const image=card.querySelector('.marketplace-case-photo img')?.getAttribute('src') || (matching.length===1?matching[0].image:'');
   return {jan:r.dataset.productId,size:'m',pieces,title:r.dataset.productName,image,
    rakuten:{price:rp,url:r.href,free:r.parentElement.textContent.includes('API上は送料無料')},
    yahoo:{price:yp,url:y.href,free:y.parentElement.textContent.includes('API上は送料無料')}};
 });
 // Preserve already published verified case photographs in the preview.
 await Promise.all(marketplace_pairs.map(async p=>{
   if(!p.image||imageCache.has(p.image))return;
   try{const r=await fetch(p.image,{signal:AbortSignal.timeout(15000)});if(r.ok)imageCache.set(p.image,{body:Buffer.from(await r.arrayBuffer()),contentType:r.headers.get('content-type')||'image/jpeg'})}catch(_){}
 }));
 const render=spawnSync('python',['scripts/render_purchase_preview.py'],{input:JSON.stringify({products,generated_at:snapshot.generated_at,marketplace_pairs}),encoding:'utf8'});
 assert.equal(render.status,0,render.stderr);
 const after=render.stdout,newDOM=new JSDOM(after);
 const seo=d=>({title:d.title,description:d.querySelector('meta[name=description]').content,
  canonical:d.querySelector('link[rel=canonical]').href,robots:d.querySelector('meta[name=robots]').content,
  h1:d.querySelector('h1').textContent,jsonld:[...d.querySelectorAll('script[type="application/ld+json"]')].map(x=>JSON.parse(x.textContent))});
 const expected=seo(doc);
 expected.title='おむつ パンツMサイズ｜1枚あたり価格・まとめ買い総額比較';
 expected.description='楽天のMサイズ・パンツおむつを送料込み対象の1枚単価で比較。1日の使用枚数・予定日数・手持ち在庫から必要セット数、購入総額、余る枚数を計算できます。ポイント・クーポンは含めません。';
 for(const schema of expected.jsonld.flat())if(schema['@type']==='WebPage'){schema.name=expected.title;schema.description=expected.description;}
 for(const schema of expected.jsonld.flat())if(schema['@type']==='BreadcrumbList'){const current=schema.itemListElement.find(x=>x.item===base+route);assert(current);current.name=expected.title;}
 assert.deepEqual(seo(newDOM.window.document),expected);
 assert.equal(newDOM.window.document.querySelector('[data-purchase-entry]').getAttribute('href'),'#purchase-planner');
 const catalogDOM=d=>[...d.querySelectorAll('[data-compare-add]')].map(x=>({...x.dataset}));
 const beforeCatalog=catalogDOM(doc),afterCatalog=catalogDOM(newDOM.window.document);
 assert.equal(afterCatalog.length,beforeCatalog.length,'Product count must not change');
 for(let i=0;i<beforeCatalog.length;i++){
  const {compareName:beforeDisplay,...beforeEvidence}=beforeCatalog[i];
  const {compareName:afterDisplay,...afterEvidence}=afterCatalog[i];
  // Only the human-facing opening-sale badge may disappear. Preserve raw
  // catalog name, product ID, price, quantity, affiliate URL, image and all
  // data needed for purchase/GA4. Do not disable the original equality gate.
  assert.deepEqual(afterEvidence,beforeEvidence,
   'Product/offer evidence changed beyond the approved display-only edit');
  const expectedDisplay=beforeDisplay.replace(/^【オープン記念セール】\s*/, '').trim() || beforeDisplay;
  assert.equal(afterDisplay,expectedDisplay,
   'Unapproved change to the product name used in the comparison tray');
 }
 fs.writeFileSync(output+'/before.html',original);fs.writeFileSync(output+'/after.html',after);
 const server=http.createServer((req,res)=>{
  const u=new URL(req.url,'http://localhost');let body,type='text/html; charset=utf-8';
  if(u.pathname==='/before/')body=original.replace(/<script\b[^>]*src=[^>]*><\/script>/g,'');
  else if(u.pathname==='/baby-cost-jp/'+route)body=after;
  else if(u.pathname.startsWith('/baby-cost-jp/static/')){
   const name=path.basename(u.pathname);const file=path.join('src/static',name);
   if(!fs.existsSync(file)){res.writeHead(404);res.end();return;}
   body=fs.readFileSync(file);type=name.endsWith('.js')?'text/javascript':name.endsWith('.css')?'text/css':'image/webp';
  }else{
   const file=path.resolve('site','.'+u.pathname.replace('/baby-cost-jp','')+(u.pathname.endsWith('/')?'index.html':''));
   if(!file.startsWith(path.resolve('site')+path.sep)||!fs.existsSync(file)){res.writeHead(404);res.end();return;}
   body=fs.readFileSync(file,'utf8');
  }
  if(typeof body==='string')body=body.replaceAll(base,origin+'/baby-cost-jp/');
  res.setHeader('Content-Type',type);res.end(body);
 });
 await new Promise(r=>server.listen(0,'127.0.0.1',r));
 const origin='http://127.0.0.1:'+server.address().port,url=origin+'/baby-cost-jp/'+route;
 const records=[];
 try{
  for(const [engine,type] of Object.entries({chromium,webkit})){
   const browser=await type.launch({headless:true});
   try{for(const width of [320,390,1440]){
    const context=await browser.newContext({viewport:{width,height:900},locale:'ja-JP'});
    // Only local content is served; synthetic events cannot reach GA4/Rakuten.
    await context.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():imageCache.has(r.request().url())?r.fulfill(imageCache.get(r.request().url())):r.abort());
    await context.addInitScript(()=>{window.__events=[];window.gtag=(...args)=>window.__events.push(args)});
    const page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
    await page.goto(origin+'/before/',{waitUntil:'networkidle'});
    await page.locator('.products').scrollIntoViewIfNeeded();await page.screenshot({path:output+'/'+engine+'-'+width+'-before.png'});
    const beforeShelf=await page.locator('#marketplace-overview').count()?await page.locator('#marketplace-overview').boundingBox():null;
    if(await page.locator('#marketplace-overview').count())await page.locator('#marketplace-overview').screenshot({path:output+'/'+engine+'-'+width+'-shelf-before.png'});
    // Campaign deep link: fixed 14-day usage window, no personal values in URL or GA4.
    await page.goto(url+'?test=1&plan=14d&stock=999#purchase-planner',{waitUntil:'networkidle'});
    assert.equal(await page.locator('[data-purchase-days]').inputValue(),'14');
    assert.equal(await page.locator('[data-purchase-size-days]').inputValue(),'14');
    assert.equal(await page.locator('[data-purchase-stock]').inputValue(),'0');
    assert.equal(await page.locator('.purchase-size').evaluate(el=>el.open),true);
    assert.match(await page.locator('[data-purchase-summary]').innerText(),/必要70枚/);
    assert.equal(await page.locator('[data-purchase-days-choice="14"]').getAttribute('aria-pressed'),'true');
    assert.equal((await page.evaluate(()=>window.__events)).filter(x=>x[1]==='purchase_planner_use').length,0);
    await page.goto(url+'?test=1',{waitUntil:'networkidle'});
    assert.equal(await page.locator('[data-purchase-days]').inputValue(),'30');
    assert.equal(await page.locator('[data-purchase-size-days]').inputValue(),'');
    assert(await page.locator('[data-purchase-entry]').evaluate(el=>el.getBoundingClientRect().height>=44));
    await page.screenshot({path:output+'/'+engine+'-'+width+'-entry.png'});
    await page.locator('[data-purchase-entry]').click();
    assert.equal(new URL(page.url()).hash,'#purchase-planner');
    assert.match(await page.locator('[data-purchase-summary]').innerText(),/必要150枚/);
    assert.equal(await page.locator('[data-purchase-product]').count(),products.length);
    async function verify(daily,days,sizeDays=null,stock=0){
     const actual=await page.locator('.product').evaluateAll(xs=>xs.map(x=>({id:x.querySelector('[data-compare-id]').dataset.compareId,
      sets:x.querySelector('[data-plan-sets]')?.textContent,payment:x.querySelector('[data-plan-payment]')?.textContent,
      surplus:x.querySelector('[data-plan-surplus]')?.textContent,warning:x.querySelector('.purchase-warning')?.textContent||''})));
     const horizon=sizeDays===null?days:Math.min(days,sizeDays);
     const shortage=Math.max(0,daily*horizon-stock);
     for(const a of actual){const p=products.find(p=>p.source_id===a.id);
      const sets=Math.ceil(shortage/p.quantity.total),surplus=sets*p.quantity.total-shortage;
      assert.equal(a.sets,sets.toLocaleString('ja-JP')+'セット');assert.equal(a.payment,money(sets*p.price_yen));
      assert.equal(a.surplus,surplus.toLocaleString('ja-JP')+'枚');
      const sizeSurplus=sizeDays===null?0:Math.max(0,stock+sets*p.quantity.total-daily*sizeDays);
      if(sizeSurplus>0)assert(a.warning.includes(sizeSurplus.toLocaleString('ja-JP')+'枚'));
     }
    }
    await verify(5,30);
    if(marketplace_pairs.length>=2){
      assert.equal(await page.locator('[data-marketplace-overview-plan]').count(),marketplace_pairs.length);
      assert(await page.evaluate(()=>!!(document.querySelector('#purchase-planner').compareDocumentPosition(document.querySelector('#marketplace-overview')) & Node.DOCUMENT_POSITION_FOLLOWING)));
      assert.equal(await page.locator('#marketplace-overview a[href="#purchase-planner"]').count(),1);
      const rows=page.locator('[data-marketplace-overview-plan]');
      const verifyShelf=async(stock)=>{
        const results=await rows.evaluateAll(xs=>xs.map(x=>({pieces:Number(x.dataset.casePieces),r:Number(x.dataset.rakutenPrice),y:Number(x.dataset.yahooPrice),text:x.textContent,hidden:x.hidden})));
        for(const x of results){
          const count=Math.ceil(Math.max(0,150-stock)/x.pieces);
          assert(!x.hidden);assert(x.text.includes(count===0?'買い足し不要・0円':'今回 '+count+'ケース'));
          if(count){assert(x.text.includes('楽天 '+(count*x.r).toLocaleString('ja-JP')+'円'));assert(x.text.includes('Yahoo! '+(count*x.y).toLocaleString('ja-JP')+'円'));}
        }
      };
      await verifyShelf(0);
      const filters=page.locator('[data-marketplace-brand-controls]');
      if(await filters.count()){
        const buttons=filters.locator('button[data-marketplace-brand]');
        const rows=page.locator('[data-marketplace-shelf-brand]');
        const all=filters.locator('[data-marketplace-brand="all"]');
        assert.equal(await rows.count(),marketplace_pairs.length);
        const keys=await buttons.evaluateAll(bs=>bs.map(b=>b.dataset.marketplaceBrand));
        for(const key of keys.filter(k=>k!=='all')){
          const button=filters.locator('button').filter({hasText:key});
          assert.equal(await button.count(),1);
          assert(await button.evaluate(b=>b.getBoundingClientRect().height>=44));
          await button.focus();await page.keyboard.press('Enter');
          assert.equal(await button.getAttribute('aria-pressed'),'true');
          const active=await rows.evaluateAll(rs=>rs.filter(r=>!r.hidden).map(r=>r.dataset.marketplaceShelfBrand));
          assert(active.length>0&&active.every(b=>b===key));
          assert((await filters.locator('[data-marketplace-brand-status]').innerText()).includes(active.length+'規格'));
          const link=page.locator('[data-marketplace-shelf-brand]:visible a.marketplace-shelf-product').first();
          const target=await link.getAttribute('href');
          await link.click();assert.equal(new URL(page.url()).hash,target);
          assert.equal(await page.locator(target).count(),1);
          await page.locator('[data-purchase-stock]').fill('150');await verifyShelf(150);
          assert.equal(await button.getAttribute('aria-pressed'),'true');
          assert.equal(await page.locator('[data-marketplace-shelf-brand]:visible').count(),active.length);
          await page.locator('[data-purchase-stock]').fill('0');
          await all.click();assert.equal(await page.locator('[data-marketplace-shelf-brand]:visible').count(),marketplace_pairs.length);
        }
        console.log('M_SHELF_BRAND_QA '+JSON.stringify({engine,width,brands:keys.length-1,products:marketplace_pairs.length,passed:true}));
      }
      const thumbnails=page.locator('.marketplace-shelf-thumb');
      const photos=page.locator('.marketplace-case-photo img');
      const expectedImages=marketplace_pairs.filter(p=>p.image&&/^https:\/\/(?:thumbnail\.)?image\.rakuten\.co\.jp\/@0_mall\/r-kojima\//.test(p.image)).length;
      assert.equal(await thumbnails.count(),expectedImages);
      assert.equal(await photos.count(),expectedImages);
      for(const images of [thumbnails,photos]){
        for(let i=0;i<await images.count();i++){
          const image=images.nth(i);
          if(imageCache.has(await image.getAttribute('src'))){
            await image.scrollIntoViewIfNeeded();
            await image.evaluate(img=>img.decode());
            assert(await image.evaluate(img=>img.naturalWidth>0&&img.getBoundingClientRect().width>0));
          }else{
            await image.evaluate(img=>img.decode().catch(()=>{}));
            assert(await image.evaluate(img=>!img.naturalWidth&&(img.closest('figure')||img).hidden));
          }
        }
      }
      console.log('M_SHELF_IMAGE_QA '+JSON.stringify({engine,width,expectedImages,rendered:await thumbnails.count()}));
      await page.locator('#marketplace-overview').screenshot({path:output+'/'+engine+'-'+width+'-shelf-after.png'});
      const afterShelf=await page.locator('#marketplace-overview').boundingBox();
      const shelfMetric={engine,width,beforeHeight:Math.round(beforeShelf?.height||0),afterHeight:Math.round(afterShelf.height),ratio:beforeShelf?Number((afterShelf.height/beforeShelf.height).toFixed(3)):null};
      console.log('M_SHELF_LAYOUT '+JSON.stringify(shelfMetric));
      await page.locator('[data-purchase-stock]').fill('150');await verifyShelf(150);
      await page.locator('[data-purchase-stock]').fill('20');await verifyShelf(20);
      await page.locator('[data-purchase-stock]').fill('0');await verifyShelf(0);
      assert(await page.locator('#marketplace-overview').evaluate(el=>el.scrollWidth<=el.clientWidth+2));
    }
    const care=page.locator('.diaper-care-shelf');
    assert.equal(await care.count(),1);
    const careLinks=care.locator('a[data-nav-source="diaper_care_shelf"]');
    assert.equal(await careLinks.count(),2);
    const destinations=await careLinks.evaluateAll(as=>as.map(a=>({path:new URL(a.href).pathname,category:a.dataset.categoryId,height:a.getBoundingClientRect().height})));
    assert.deepEqual(destinations.map(x=>[x.path,x.category]),[['/baby-cost-jp/wipes/','wipes'],['/baby-cost-jp/diaper-bags/','diaper_bags']]);
    assert(destinations.every(x=>x.height>=44));
    assert(await care.evaluate(el=>el.scrollWidth<=el.clientWidth+2));
    await careLinks.first().focus();assert(await careLinks.first().evaluate(el=>document.activeElement===el));
    await care.screenshot({path:output+'/'+engine+'-'+width+'-care-shelf.png'});
    console.log('M_CARE_SHELF_QA '+JSON.stringify({engine,width,links:destinations,passed:true}));
    await page.locator('[data-purchase-planner]').evaluate(el=>el.scrollIntoView({block:'start'}));await page.locator('[data-purchase-planner]').screenshot({path:output+'/'+engine+'-'+width+'-planner.png'});
    await page.locator('[data-usage="8"]').click();await verify(8,30);
    await page.locator('[data-purchase-days-choice="7"]').click();await verify(8,7);
    await page.locator('[data-purchase-daily]').fill('7');await page.locator('[data-purchase-days]').fill('14');await verify(7,14);
    await page.locator('.purchase-size summary').click();await page.locator('[data-purchase-size-days]').fill('7');await verify(7,14,7);
    assert.match(await page.locator('[data-purchase-summary]').innerText(),/必要49枚/);
    await page.locator('[data-purchase-stock]').fill('10');await verify(7,14,7,10);
    await page.locator('[data-purchase-stock]').fill('49');
    assert.match(await page.locator('[data-purchase-summary]').innerText(),/不足0枚/);
    assert.equal(await page.locator('.product [data-plan-payment]').count(),0);
    assert.equal(await page.locator('.product [data-purchase-no-buy]').count(),products.length);
    assert.equal(await page.locator('.product .product-actions .cta:visible').count(),0);
    await page.locator('[data-purchase-stock]').fill('0');await verify(7,14,7);
    await page.locator('.product').first().scrollIntoViewIfNeeded();await page.locator('.product').first().screenshot({path:output+'/'+engine+'-'+width+'-product.png'});
    for(const value of ['','0','1.5','31']){await page.locator('[data-purchase-daily]').fill(value);assert.equal(await page.locator('[data-plan-payment]').count(),0);assert(await page.locator('[data-purchase-error]').isVisible())}
    await page.locator('[data-purchase-daily]').fill('5');await page.locator('[data-purchase-size-days]').fill('');await verify(5,14);
    const first=page.locator('[data-purchase-product]').first(),raw=await first.getAttribute('data-purchase-product');
    await first.evaluate(el=>el.dataset.purchaseProduct='null');await page.locator('[data-purchase-days]').fill('7');assert.equal(await first.locator('[data-plan-payment]').count(),0);
    await first.evaluate((el,raw)=>el.dataset.purchaseProduct=raw,raw);await page.locator('[data-purchase-days]').fill('30');await verify(5,30);
    await page.locator('[data-sort-mode=price]').click();
    assert.match(await page.locator('[data-result-sort-label]').innerText(),/必要枚数分の購入額/);
    async function verifyCheckoutSort(daily,days){
      const ordered=await page.locator('.product').evaluateAll(xs=>xs.map(x=>({
        id:x.querySelector('[data-compare-id]').dataset.compareId,
        badge:x.querySelector('.rank-badge').textContent
      })));
      const expected=[...products].sort((a,b)=>{
        const ap=Math.ceil(daily*days/a.quantity.total)*a.price_yen;
        const bp=Math.ceil(daily*days/b.quantity.total)*b.price_yen;
        return ap-bp||products.indexOf(a)-products.indexOf(b);
      }).map(p=>p.source_id);
      assert.deepEqual(ordered.map(x=>x.id),expected);
      assert.equal(ordered[0].badge,'購入額最小');
    }
    await verify(5,30);await verifyCheckoutSort(5,30);
    await page.locator('[data-purchase-daily]').fill('8');
    await verify(8,30);await verifyCheckoutSort(8,30);
    await page.locator('[data-purchase-days]').fill('7');
    await verify(8,7);await verifyCheckoutSort(8,7);
    await page.locator('[data-purchase-daily]').fill('');
    assert.match(await page.locator('[data-result-sort-label]').innerText(),/購入額未計算/);
    assert.equal(await page.locator('[data-plan-payment]').count(),0);
    await page.locator('[data-purchase-daily]').fill('5');
    await page.locator('[data-purchase-days]').fill('30');
    await verify(5,30);await verifyCheckoutSort(5,30);
    assert.equal((await page.evaluate(()=>window.__events)).filter(x=>x[1]==='comparison_sort'&&x[2].sort_mode==='price').length,1);
    await page.locator('[data-sort-mode=quantity]').click();await verify(5,30);await page.locator('[data-sort-mode=unit]').click();
    await page.locator('[data-save-id]').first().click();await page.locator('[data-saved-only]').click();assert.equal(await page.locator('.product:visible').count(),1);await page.locator('[data-saved-only]').click();
    for(let i=0;i<3;i++)await page.locator('[data-compare-add]').nth(i).click();
    await page.locator('[data-compare-open]').click();assert.equal(await page.locator('.compare-column').count(),3);
    assert.equal(await page.locator('.compare-column [data-plan-payment]').first().textContent(),money(Math.ceil(150/products[0].quantity.total)*products[0].price_yen));
    await page.locator('.compare-column .purchase-card').first().scrollIntoViewIfNeeded();
    await page.screenshot({path:output+'/'+engine+'-'+width+'-tray.png'});
    await page.locator('[data-compare-share]').click();const link=await page.locator('[data-compare-share-url]').inputValue();assert(new URL(link).hash.startsWith('#compare='));
    assert.equal(new URL(link).search,'');assert(!link.includes('daily')&&!link.includes('sizeDays'));
    await page.locator('.compare-buy').first().evaluate(el=>el.addEventListener('click',e=>e.preventDefault()));
    await page.locator('.compare-buy').first().click();
    const sent=await page.evaluate(()=>window.__events);
    assert(sent.some(x=>x[1]==='purchase_planner_use'&&x[2].operator_test==='1'));
    assert.equal(sent.filter(x=>x[1]==='affiliate_click'&&x[2].operator_test==='1').length,1);assert(!sent.some(x=>x[1]==='purchase'));
    assert(!sent.filter(x=>x[1]==='purchase_planner_use').some(x=>'daily'in x[2]||'days'in x[2]||'value'in x[2]));
    await page.locator('.compare-close').click();
    await page.locator('#condition-change summary').click();await page.locator('[data-value=tape]').click();
    assert.equal(await page.locator('.size-chip').first().getAttribute('data-value'),'newborn');
    await page.locator('#diaper-go').click();await page.waitForURL('**/diapers/tape/newborn/');assert.equal(await page.locator('[data-purchase-planner]').count(),0);
    await page.goto(url+'?test=1'+new URL(link).hash,{waitUntil:'networkidle'});assert(await page.locator('[data-compare-modal]').isVisible());
    assert.equal(await page.locator('.compare-column').count(),3);assert.equal(await page.locator('.compare-column [data-plan-payment]').count(),3);
    const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2);assert.equal(overflow,false);assert.deepEqual(errors,[]);
    records.push({engine,width,products:products.length,overflow,errors,calculations:true,invalidCleared:true,sortingSavingAndTray:true,selector:true,attribution:true});
    await context.close();
   }}finally{await browser.close()}
  }
  if(process.env.LIGHTHOUSE_MODULE){
   const {default:lighthouse}=await import(process.env.LIGHTHOUSE_MODULE);
   const {launch}=await import(process.env.CHROME_LAUNCHER_MODULE);
   const chrome=await launch({chromePath:chromium.executablePath(),chromeFlags:['--headless','--no-sandbox']});
   try{for(const formFactor of ['mobile','desktop']){
    const settings=formFactor==='desktop'?{formFactor:'desktop',screenEmulation:{mobile:false,width:1440,height:900,deviceScaleFactor:1,disabled:false}}:{};
    const report=await lighthouse(url+'?test=1',{port:chrome.port,output:'json',logLevel:'error',onlyCategories:['performance','accessibility','best-practices','seo'],blockedUrlPatterns:['*google-analytics.com*','*googletagmanager.com*','*analytics.google.com*'],...settings});
    fs.writeFileSync(output+'/lighthouse-'+formFactor+'.json',report.report);records.push({lighthouse:formFactor,scores:Object.fromEntries(Object.entries(report.lhr.categories).map(([k,v])=>[k,v.score]))});
    assert(report.lhr.categories.seo.score>=.9);assert(report.lhr.categories.accessibility.score>=.9);
   }}finally{await chrome.kill()}
  }
  const result={publishedUrl:base+route,snapshotGeneratedAt:snapshot.generated_at,historicalQueryScope:snapshot.pricing_scope,productImagesCached:imageCache.size,seoPolicyAndCatalogVerified:true,records};
  fs.writeFileSync(output+'/report.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result));
 }finally{server.close();originalDOM.window.close();newDOM.window.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
