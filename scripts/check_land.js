const { chromium } = require('playwright');
(async () => {
  const file = process.argv[2];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 420, height: 900 }, deviceScaleFactor: 2 });
  const errs = [];
  p.on('pageerror', e => errs.push('JS: ' + e.message));
  p.on('requestfailed', r => errs.push('FAIL: ' + r.url().slice(0, 80)));
  await p.goto('file://' + file, { waitUntil: 'load' });
  await p.waitForTimeout(2500);
  const info = await p.evaluate(() => {
    const imgs = [...document.images];
    return {
      title: document.title.slice(0, 60),
      height: document.body.scrollHeight,
      imgs: imgs.length,
      broken: imgs.filter(i => !i.complete || i.naturalWidth === 0).length,
      text: document.body.innerText.replace(/\s+/g, ' ').slice(0, 200),
    };
  });
  console.log(JSON.stringify(info, null, 1));
  console.log('ошибки:', errs.length ? errs.slice(0, 5) : 'нет');
  await p.screenshot({ path: process.argv[3] });
  await b.close();
})();
