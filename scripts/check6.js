const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const dir of process.argv.slice(2)) {
    for (const w of [390, 1280]) {
      const p = await b.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 });
      const fails = [];
      p.on('requestfailed', r => fails.push(r.url().slice(-45)));
      await p.goto('file://' + process.cwd() + '/' + dir + '/index.html', { waitUntil: 'load' });
      await p.evaluate(() => document.querySelectorAll('img').forEach(i => { i.loading = 'eager'; }));
      await p.evaluate(async () => { await Promise.all([...document.images].map(i => i.decode().catch(() => {}))); });
      await p.waitForTimeout(400);
      const r = await p.evaluate(() => {
        const over = [];
        document.querySelectorAll('*').forEach(e => {
          const b = e.getBoundingClientRect();
          if (b.width > 0 && (b.right > window.innerWidth + 2 || b.left < -2)) {
            over.push(e.tagName.toLowerCase() + '.' + (e.className || '').toString().split(' ')[0] + ' w=' + Math.round(b.width));
          }
        });
        return {
          imgs: document.images.length,
          broken: [...document.images].filter(i => i.naturalWidth === 0).map(i => (i.getAttribute('src') || '').slice(0, 45)),
          scrollW: document.documentElement.scrollWidth,
          over: over.slice(0, 6),
          empty: [...document.querySelectorAll('p,h1,h2,h3,li,td,button')].filter(e => !e.textContent.trim() && !e.querySelector('img,svg,input')).length,
          lang: document.documentElement.lang,
          title: document.title.slice(0, 60),
        };
      });
      console.log(dir, w + 'px', '| lang=' + r.lang, '| img', r.imgs, 'битых', r.broken.length, r.broken.slice(0, 2),
        '| scrollW', r.scrollW, '| вылазит', r.over.length, r.over, '| пустых блоков', r.empty, '| failed', fails.length, fails.slice(0, 2));
      await p.close();
    }
  }
  await b.close();
})();
