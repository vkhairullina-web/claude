const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport:{width:390,height:844}, deviceScaleFactor:2 });
  const fails=[];
  p.on('requestfailed', r=>fails.push(r.url().slice(-45)));
  await p.goto('file://'+process.argv[2], {waitUntil:'load'});
  await p.evaluate(()=>document.querySelectorAll('img').forEach(i=>i.loading='eager'));
  await p.waitForTimeout(1500);
  const info = await p.evaluate(()=>{
    const imgs=[...document.images];
    return {
      h: document.body.scrollHeight,
      overflow: document.documentElement.scrollWidth>window.innerWidth+1,
      scrollW: document.documentElement.scrollWidth,
      imgs: imgs.length,
      broken: imgs.filter(i=>!i.complete||i.naturalWidth===0).map(i=>(i.getAttribute('src')||'(без src)').slice(-40)),
      emptyText: [...document.querySelectorAll('p,h1,h2,li,td')].filter(e=>!e.textContent.trim()).length,
    };
  });
  console.log(JSON.stringify(info,null,1));
  console.log('неудачные запросы:', fails.length, fails.slice(0,6));
  const H = info.h;
  for (let i=0;i<8;i++){
    await p.evaluate(y=>window.scrollTo(0,y), Math.round(H*i/8));
    await p.waitForTimeout(400);
    await p.screenshot({ path: `/home/user/claude/review-ba/m${i}.png` });
  }
  await b.close();
})();
