const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const file = 'file://' + process.argv[2];
  for (const [w,h,tag,dsf] of [[390,844,'mobile',2],[1280,900,'desktop',1]]) {
    const p = await b.newPage({ viewport:{width:w,height:h}, deviceScaleFactor:dsf });
    await p.goto(file,{waitUntil:'load'});
    await p.waitForTimeout(600);
    const r = await p.evaluate(()=>({
      overflow: document.documentElement.scrollWidth > window.innerWidth + 1,
      scrollW: document.documentElement.scrollWidth, winW: window.innerWidth,
      bodyFont: getComputedStyle(document.body).fontSize,
      bodyBg: getComputedStyle(document.body).backgroundColor,
      h1: getComputedStyle(document.querySelector('.head-one-part')||document.body).fontSize,
      h1Color: getComputedStyle(document.querySelector('.head-one-part')||document.body).color,
      height: document.body.scrollHeight,
    }));
    console.log(tag, JSON.stringify(r));
    await p.screenshot({ path: process.argv[3].replace('TAG',tag), fullPage:false });
    await p.setViewportSize({width:w,height:h});
    await p.evaluate(()=>window.scrollTo(0, document.body.scrollHeight*0.45));
    await p.waitForTimeout(300);
    await p.screenshot({ path: process.argv[3].replace('TAG',tag+'-mid') });
    await p.close();
  }
  await b.close();
})();
