// Local browser evidence for the independent editorial area. No real analytics calls.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const http=require('node:http');
const path=require('node:path');
const {chromium,webkit}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const site=path.resolve('site'),prefix='/baby-cost-jp/',output='parenting-qa-evidence';
const scienceSlugs=['why-babies-grasp','baby-color-perception','baby-visual-illusion','baby-hears-vowel-sounds','baby-searches-hidden-toys','baby-crawling-to-walking','baby-taking-turns-with-voices','baby-looks-to-caregiver'];
const comicSlugs=['where-is-the-wipe','outing-slippers'];
const careSlugs=['diaper-changing-station','winter-outing-preparation'];
const slugs=[...scienceSlugs,...comicSlugs,...careSlugs];
(async()=>{
  fs.mkdirSync(output,{recursive:true});
  let origin='';
  const server=http.createServer((req,res)=>{
    const u=new URL(req.url,'http://127.0.0.1');
    if(!u.pathname.startsWith(prefix)){res.writeHead(404).end();return;}
    let relative=decodeURIComponent(u.pathname.slice(prefix.length));
    if(!relative||relative.endsWith('/'))relative+='index.html';
    const file=path.resolve(site,relative);
    if(!file.startsWith(site+path.sep)||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404).end();return;}
    const ext=path.extname(file),types={'.css':'text/css','.js':'application/javascript','.webp':'image/webp','.png':'image/png','.svg':'image/svg+xml'};
    let body=fs.readFileSync(file);
    if(ext==='.html')body=Buffer.from(body.toString('utf8').replaceAll('https://stusaurus.github.io/baby-cost-jp/',origin+prefix));
    res.setHeader('Content-Type',types[ext]||'text/html; charset=utf-8');res.end(body);
  });
  await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));origin='http://127.0.0.1:'+server.address().port;
  const results=[];
  try{
    for(const [engine,type] of Object.entries({chromium,webkit})){
      const browser=await type.launch();
      try{
        for(const width of [320,390,1440]){
          const context=await browser.newContext({viewport:{width,height:900},locale:'ja-JP'});
          await context.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort());
          const page=await context.newPage(),errors=[];
          page.on('pageerror',e=>errors.push(e.message));
          await page.goto(origin+prefix,{waitUntil:'networkidle'});
          const entry=page.locator('.editorial-entry a');
          assert.equal(await entry.count(),1);
          assert(await entry.evaluate(el=>el.getBoundingClientRect().height>=44));
          await page.locator('.editorial-entry').screenshot({path:output+'/'+engine+'-'+width+'-home-entry.png'});
          await entry.click();
          assert.equal(new URL(page.url()).pathname,prefix+'parenting/');
          // WebKit can abort decode() if a lazy image's source is initialized by scroll.
          // Wait for actual image load first, then require successful decode and geometry.
          const decodeVisible=async img=>{
            await img.scrollIntoViewIfNeeded();
            await img.evaluate(el=>new Promise((resolve,reject)=>{
              if(el.complete&&el.naturalWidth>0){resolve();return;}
              const timer=setTimeout(()=>reject(new Error("Image did not load after scroll")),10000);
              el.addEventListener("load",()=>{clearTimeout(timer);resolve()},{once:true});
              el.addEventListener("error",()=>{clearTimeout(timer);reject(new Error("Image load failed"))},{once:true});
            }));
            await img.evaluate(el=>el.decode());
          };
          const verify=async()=>{
            assert.equal(await page.locator('h1').count(),1);
            assert.equal(await page.locator('meta[name=robots]').getAttribute('content'),'index,follow');
            assert.equal(await page.locator('link[rel=canonical]').getAttribute('href'),page.url());
            assert(await page.locator('meta[name=description]').getAttribute('content'));
            assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+2),false);
            assert.equal(await page.locator('[data-affiliate]').count(),0);
          };
          await verify();
          assert.equal(await page.locator('.journal-story').count(),slugs.length);
          const cover=page.locator('.journal-cover-art');
          assert.equal(await cover.count(),1);
          await decodeVisible(cover);
          const coverInfo=await cover.evaluate(el=>{const r=el.getBoundingClientRect(),copy=document.querySelector('.journal-cover-copy').getBoundingClientRect();return {complete:el.complete,natural:el.naturalWidth,width:r.width,height:r.height,below:r.top>=copy.bottom-1,beside:r.left>=copy.right-1};});
          assert(coverInfo.complete&&coverInfo.natural>0&&coverInfo.width>0);
          assert(Math.abs(coverInfo.width/coverInfo.height-640/520)<0.04);
          assert(width<=680?coverInfo.below:coverInfo.beside);
          assert.equal(await cover.getAttribute('alt'),'');
          assert.equal(await page.locator('.journal-cover h1').count(),1);

          const nav=page.locator('.journal-magazine-nav a');
          assert.equal(await nav.count(),4);
          for(const id of ['journal-science','journal-comics','journal-care','journal-tools']){
            const link=page.locator('.journal-magazine-nav a[href="#'+id+'"]');
            const target=page.locator('#'+id);
            assert.equal(await target.count(),1);
            assert.equal(await link.count(),1);
            assert(await link.evaluate(el=>el.getBoundingClientRect().height>=44));
            await link.focus();await link.press('Enter');
            assert.equal(new URL(page.url()).hash,'#'+id);
          }
          await page.evaluate(()=>{history.replaceState(null,'',location.pathname);document.documentElement.style.scrollBehavior='auto';document.body.style.scrollBehavior='auto';window.scrollTo(0,0)});
          assert.equal(await page.locator('#journal-science .journal-story').count(),scienceSlugs.length);
          assert.equal(await page.locator('#journal-comics .journal-story').count(),comicSlugs.length);
          assert.equal(await page.locator('#journal-care .journal-story').count(),careSlugs.length);
          assert.equal(await page.locator('#journal-tools .journal-tool-grid > aside').count(),2);

          const thumb=page.locator('.journal-comic-thumb');
          async function checkComicImage(img, label){
            await decodeVisible(img);
            const info=await img.evaluate(el=>{
              const rect=el.getBoundingClientRect();
              return {complete:el.complete,naturalWidth:el.naturalWidth,naturalHeight:el.naturalHeight,width:rect.width,height:rect.height,declaredWidth:el.getAttribute('width'),declaredHeight:el.getAttribute('height'),alt:el.alt};
            });
            console.log('JOURNAL_COMIC_IMAGE_QA '+JSON.stringify({engine,width,label,...info}));
            // SVG intrinsic pixel reporting can differ between browser engines.
            // The static asset test separately enforces the exact viewBox.
            assert(info.complete&&info.naturalWidth>0&&info.naturalHeight>0,label+' must decode to a nonempty image');
            assert.equal(info.declaredWidth,'640');
            assert.equal(info.declaredHeight,'380');
            assert(info.width>0&&info.height>0,label+' must occupy visible space');
            assert(Math.abs(info.width/info.height-640/380)<0.08,label+' must preserve aspect ratio');
            return info;
          }
          assert.equal(await thumb.count(),1);
          await checkComicImage(thumb,'thumbnail');
          const thumbnails=page.locator('.journal-story-thumb');
          assert.equal(await thumbnails.count(),slugs.length-1);
          for(let i=0;i<slugs.length-1;i++){
            const image=thumbnails.nth(i);await decodeVisible(image);
            assert(await image.evaluate(el=>{const r=el.getBoundingClientRect();const w=Number(el.getAttribute('width')),h=Number(el.getAttribute('height'));return el.complete&&el.naturalWidth>0&&el.naturalHeight>0&&r.width>0&&r.height>0&&Math.abs((r.width-2)/(r.height-2)-w/h)<0.12&&el.alt===''}));
          }
          assert.equal(await page.locator('.journal-story img').count(),slugs.length);
          const seasonal=page.locator('.journal-seasonal a');
          assert.equal(await seasonal.count(),1);
          assert.match(await seasonal.getAttribute('href'),/parenting\/winter-outing-preparation\/$/);
          assert(await seasonal.evaluate(el=>el.getBoundingClientRect().height>=44));
          const winterThumb=page.locator('.journal-seasonal-thumb');
          assert.equal(await winterThumb.count(),1);
          await decodeVisible(winterThumb);
          assert(await winterThumb.evaluate(el=>el.complete&&el.naturalWidth>0&&el.naturalHeight>0));
          await seasonal.focus();await seasonal.press('Enter');
          assert.equal(new URL(page.url()).pathname,prefix+'parenting/winter-outing-preparation/');
          await page.locator('.journal-back').click();
          assert.equal(new URL(page.url()).pathname,prefix+'parenting/');

          const daily=page.locator('[data-journal-daily]');
          await page.locator('[data-journal-daily][data-daily-ready="true"]').waitFor();
          assert.equal(await daily.locator('[data-daily-card]').count(),3);
          assert.equal(await daily.locator('[data-daily-card]:visible').count(),1);
          assert.equal(await daily.getAttribute('data-daily-ready'),'true');
          const initial=await daily.locator('[data-daily-card]:visible a').getAttribute('href');
          await page.clock.install({time:new Date('2026-12-02T14:59:00Z')});
          await page.evaluate(()=>document.dispatchEvent(new Event('visibilitychange')));
          const before=await daily.locator('[data-daily-card]:visible a').getAttribute('href');
          await page.clock.setFixedTime(new Date('2026-12-02T15:00:00Z'));
          await page.evaluate(()=>document.dispatchEvent(new Event('visibilitychange')));
          assert.equal(await daily.locator('[data-daily-card]:visible').count(),1);
          const after=await daily.locator('[data-daily-card]:visible a').getAttribute('href');
          assert.notEqual(before,after);
          assert.match(await daily.locator('[data-daily-date]').textContent(),/12月3日/);
          await daily.locator('[data-daily-card]:visible a').click();
          assert.equal(page.url(),after);
          await verify();
          await page.locator('.journal-back').click();
          assert.equal(new URL(page.url()).pathname,prefix+'parenting/');
          await page.locator('[data-journal-daily][data-daily-ready="true"]').waitFor();
          assert.equal(await daily.locator('[data-daily-card]:visible a').getAttribute('href'),after);
          await page.screenshot({path:output+'/'+engine+'-'+width+'-index.png',fullPage:true});
          for(const slug of slugs){
            const link=page.locator('.journal-story[href$="/'+slug+'/"]');
            assert(await link.evaluate(el=>el.getBoundingClientRect().height>=44));
            await link.focus();assert(await link.evaluate(el=>document.activeElement===el));
            await link.press('Enter');
            assert.equal(new URL(page.url()).pathname,prefix+'parenting/'+slug+'/');
            await verify();
            const related=page.locator('.journal-related a');
            assert.equal(await related.count(),3);
            const relatedHrefs=await related.evaluateAll(links=>links.map(el=>el.href));
            assert.equal(new Set(relatedHrefs).size,3);
            assert(!relatedHrefs.includes(page.url()));
            assert.equal(await related.locator('strong').count(),3);
            if(['why-babies-grasp','baby-color-perception','baby-visual-illusion'].includes(slug)){
              assert.equal(await related.nth(0).locator('small').textContent(),'赤ちゃんの科学');
              assert.equal(await related.nth(1).locator('small').textContent(),'赤ちゃんの科学');
            }
            if(['baby-color-perception','baby-visual-illusion'].includes(slug)){
              const figure=page.locator('.journal-science-figure'),img=figure.locator('img');
              assert.equal(await figure.count(),1);
              assert.equal(await figure.locator('.journal-science-steps li').count(),slug==='baby-color-perception'?2:3);
              await decodeVisible(img);
              assert(await img.evaluate(el=>{const r=el.getBoundingClientRect();return el.complete&&el.naturalWidth>0&&el.naturalHeight>0&&el.alt.length>0&&Math.abs(r.width/r.height-960/420)<0.08}));
              assert.match(await figure.locator('figcaption').textContent(),/判定/);
            }
            if(slug==='baby-crawling-to-walking'){
              const figure=page.locator('.journal-science-figure'),img=figure.locator('img');
              await decodeVisible(img);
              assert.match(await img.getAttribute('alt'),/手と膝.*大人がすぐそば/);
              assert.equal(await figure.locator('.journal-science-steps li').count(),2);
              assert(await img.evaluate(el=>{const r=el.getBoundingClientRect();return el.naturalWidth>0&&Math.abs(r.width/r.height-960/420)<0.08}));
              assert.equal(await page.locator('.journal-source a').count(),4);
              assert.match(await page.locator('.journal-disclosure').innerText(),/段差.*勧めたりするものではありません/);
              assert.equal(await page.locator('.play-entry a[href$="/parenting/play/"]').count(),1);
            }
            if(slug==='baby-taking-turns-with-voices'){
              const figure=page.locator('.journal-science-figure'),img=figure.locator('img');
              await decodeVisible(img);
              assert.match(await img.getAttribute('alt'),/赤ちゃんの声、大人の声、また赤ちゃんの声/);
              assert.equal(await figure.locator('.journal-science-steps-two li').count(),2);
              assert(await img.evaluate(el=>{const r=el.getBoundingClientRect();return el.naturalWidth>0&&el.getAttribute('width')==='960'&&el.getAttribute('height')==='420'&&Math.abs(r.width/r.height-960/420)<0.08}));
              assert.equal(await page.locator('.journal-source a').count(),3);
              assert.match(await figure.locator('figcaption').textContent(),/秒数の目安ではありません/);
              assert.equal(await page.locator('.play-entry a[href$="/parenting/play/"]').count(),1);
              if(width===390)await figure.screenshot({path:output+'/'+engine+'-390-voice-turns.png'});
            }
            if(slug==='outing-slippers'){
              assert.equal(await related.locator('xpath=self::a[contains(@href,"winter-outing-preparation/")]').count(),1);
            }
            if(slug==='winter-outing-preparation'){
              assert.equal(await related.locator('xpath=self::a[contains(@href,"outing-slippers/")]').count(),1);
              const img=page.locator('.journal-seasonal-art img');
              assert.equal(await img.count(),1);
              await decodeVisible(img);
              assert(await img.evaluate(el=>el.complete&&el.naturalWidth>0&&el.naturalHeight>0&&el.alt.length>0));
              assert.equal(await page.locator('.journal-policy a[href$="/outing-checklist/"]').count(),1);
              assert.equal(await page.locator('.journal-source').count(),0);
              assert.match(await page.locator('.journal-disclosure').textContent(),/医療・健康/);
            }
            if(slug==='why-babies-grasp'){
              assert.equal(await page.locator('.journal-source a').getAttribute('href'),'https://www.childneuro.jp/about/6438/');
              const figure=page.locator('.journal-science-figure'),img=figure.locator('img');
              assert.equal(await figure.count(),1);
              assert.equal(await figure.locator('.journal-science-steps li').count(),3);
              await decodeVisible(img);
              assert(await img.evaluate(el=>{const r=el.getBoundingClientRect();return el.complete&&el.naturalWidth>0&&el.naturalHeight>0&&el.alt.length>0&&Math.abs(r.width/r.height-960/420)<0.08}));
              assert.match(await figure.locator('figcaption').textContent(),/手順ではありません/);
            }
            if(['where-is-the-wipe','outing-slippers'].includes(slug)){
              assert.match(await page.locator('.journal-disclosure').textContent(),/オリジナルの創作/);
              const panels=page.locator('.journal-comic-panel');
              assert.equal(await panels.count(),3);
              for(let i=0;i<3;i++){
                const panel=panels.nth(i),img=panel.locator('img');
                const info=await checkComicImage(img,'panel-'+(i+1));
                assert(info.alt.length>0);
                assert(await panel.locator('figcaption').textContent());
              }
              // Full page from the top: an element screenshot after scrolling
              // can capture the sticky shop header over the first panel.
              await page.evaluate(()=>{document.activeElement?.blur();document.documentElement.style.scrollBehavior='auto';document.body.style.scrollBehavior='auto';window.scrollTo({top:0,left:0,behavior:'instant'})});
              assert.equal(await page.evaluate(()=>window.scrollY),0);
              await page.screenshot({path:output+'/'+engine+'-'+width+(slug==='outing-slippers'?'-comic-02.png':'-comic.png'),fullPage:true});
            }
            await page.screenshot({path:output+'/'+engine+'-'+width+'-'+slug+'.png',fullPage:true});
            await page.locator('.journal-back').click();
            assert.equal(new URL(page.url()).pathname,prefix+'parenting/');
          }
          const toolLink=page.locator('.journal-tool-entry a');
          assert.equal(await toolLink.count(),1);
          assert(await toolLink.evaluate(el=>el.getBoundingClientRect().height>=44));
          await toolLink.click();
          assert.equal(new URL(page.url()).pathname,prefix+'parenting/outing-checklist/');
          await verify();
          const fields=page.locator('[data-outing-item]');
          assert.equal(await fields.count(),12);
          assert(await fields.evaluateAll(nodes=>nodes.every(el=>el.getBoundingClientRect().height>=44&&el.labels.length>0)));
          const summary=page.locator('[data-outing-summary]');
          const progress=page.locator('[data-outing-progress]');
          const first=fields.first(),second=fields.nth(1);
          assert.match(await summary.innerText(),/未確認 12項目/);
          await first.selectOption('ready');await second.selectOption('skip');
          assert.match(await summary.innerText(),/準備済み 1項目 \/ 今回は不要 1項目 \/ 未確認 10項目/);
          assert.equal(await progress.evaluate(el=>el.value),2);
          await page.reload({waitUntil:'networkidle'});
          assert.equal(await first.inputValue(),'ready');assert.equal(await second.inputValue(),'skip');
          assert.equal(await progress.evaluate(el=>el.value),2);
          const saved=await page.evaluate(()=>JSON.parse(localStorage.getItem('baby-cost-outing-checklist-v1')));
          assert.equal(Object.keys(saved).length,12);
          assert.equal(saved.diapers,'ready');assert.equal(saved.wipes,'skip');
          assert(Object.values(saved).every(v=>['todo','ready','skip'].includes(v)));
          await verify();
          await page.screenshot({path:output+'/'+engine+'-'+width+'-outing-checklist.png',fullPage:true});
          const reset=page.locator('[data-outing-reset]');
          await reset.focus();assert(await reset.evaluate(el=>document.activeElement===el));
          await reset.press('Enter');
          assert.equal(await progress.evaluate(el=>el.value),0);
          assert(await fields.evaluateAll(nodes=>nodes.every(el=>el.value==='todo')));
          await page.reload({waitUntil:'networkidle'});
          assert.match(await summary.innerText(),/未確認 12項目/);
          await page.evaluate(()=>localStorage.setItem('baby-cost-outing-checklist-v1',JSON.stringify({diapers:'ready',wipes:'wrong',private:'discard'})));
          await page.reload({waitUntil:'networkidle'});
          assert.equal(await first.inputValue(),'ready');assert.equal(await second.inputValue(),'todo');
          await reset.click();
          await page.locator('.journal-back').click();
          assert.equal(new URL(page.url()).pathname,prefix+'parenting/');
          const ageLink=page.locator('.journal-age-entry a');
          assert.equal(await ageLink.count(),1);
          assert(await ageLink.evaluate(el=>el.getBoundingClientRect().height>=44));
          await ageLink.click();
          assert.equal(new URL(page.url()).pathname,prefix+'parenting/baby-age/');
          await verify();
          const birth=page.locator('[data-age-birth]'),asOf=page.locator('[data-age-date]');
          const result=page.locator('[data-age-result]');
          assert(await result.isHidden());
          const storageBefore=await page.evaluate(()=>JSON.stringify(Object.entries(localStorage).sort()));
          await birth.fill('2024-02-29');await asOf.fill('2025-02-28');
          assert.equal(await result.locator('[data-age-value="days"]').innerText(),'365日');
          assert.equal(await result.locator('[data-age-value="months"]').innerText(),'12か月 0日');
          assert.equal(await result.locator('[data-age-value="weeks"]').innerText(),'52週 1日');
          await birth.fill('2026-01-31');await asOf.fill('2026-02-28');
          assert.equal(await result.locator('[data-age-value="months"]').innerText(),'1か月 0日');
          await asOf.fill('2026-01-30');assert(await result.isHidden());
          await asOf.fill('2026-03-31');
          assert.equal(await result.locator('[data-age-value="months"]').innerText(),'2か月 0日');
          assert.equal(await page.evaluate(()=>JSON.stringify(Object.entries(localStorage).sort())),storageBefore);
          assert(await page.locator('.age-fields input').evaluateAll(nodes=>nodes.every(el=>el.getBoundingClientRect().height>=44&&el.labels.length>0)));
          await verify();
          await page.screenshot({path:output+'/'+engine+'-'+width+'-baby-age.png',fullPage:true});
          await page.locator('[data-age-clear]').click();assert.equal(await birth.inputValue(),'');assert(await result.isHidden());
          await birth.fill('2024-02-29');await page.reload({waitUntil:'networkidle'});assert.equal(await birth.inputValue(),'');assert(await result.isHidden());
          await page.locator('.journal-back').click();
          assert.equal(new URL(page.url()).pathname,prefix+'parenting/');
          assert.deepEqual(errors,[]);
          results.push({engine,width,pages:slugs.length+3,daily:{cards:3,midnightJST:true,navigation:true},homeEntry:true,keyboard:true,source:true,fictionDisclosure:true,noAffiliate:true,overflow:false,outing:{items:12,persistence:true,reset:true,invalidStateSanitized:true},age:{calendar:true,invalidDates:true,noLocalStorage:true,clear:true},errors});
          console.log('PARENTING_JOURNAL_QA '+JSON.stringify(results.at(-1)));
          await context.close();
        }
      }finally{await browser.close();}
    }
    fs.writeFileSync(output+'/report.json',JSON.stringify(results,null,2));
  }finally{server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
