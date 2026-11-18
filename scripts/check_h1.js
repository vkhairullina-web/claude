const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 430, height: 820 }, deviceScaleFactor: 2 });
  await p.goto('file://' + process.argv[2], { waitUntil: 'load' });
  await p.waitForTimeout(800);
  const r = await p.evaluate(() => {
    const q = document.querySelector('.h1-quote');
    const hl = q.querySelector('.hl');
    const rest = document.querySelector('.head-two-part');
    return {
      quote: getComputedStyle(q).color,
      hlInQuote: getComputedStyle(hl).color,
      restOfHeadline: getComputedStyle(rest).color,
      hlInRest: getComputedStyle(rest.querySelector('.hl')).color,
      text: q.textContent.trim().slice(0, 70),
    };
  });
  console.log(r);
  await p.locator('.title_h1').screenshot({ path: process.argv[3] });
  await b.close();
})();
