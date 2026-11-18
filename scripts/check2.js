const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const file of process.argv.slice(2, 4)) {
    const p = await b.newPage({ viewport: { width: 420, height: 900 } });
    const fails = [];
    p.on('requestfailed', r => fails.push(r.url().slice(-40)));
    await p.goto('file://' + file, { waitUntil: 'load' });
    await p.evaluate(() => document.querySelectorAll('img').forEach(i => i.loading = 'eager'));
    await p.evaluate(async () => {
      await Promise.all([...document.images].map(i => i.decode().catch(() => {})));
    });
    const r = await p.evaluate(() => ({
      imgs: document.images.length,
      broken: [...document.images].filter(i => i.naturalWidth === 0).map(i => i.getAttribute('src').slice(0, 40)),
      h: document.body.scrollHeight,
    }));
    console.log(file.split('/').pop(), '| картинок:', r.imgs, '| битых:', r.broken.length, r.broken.slice(0, 3), '| высота:', r.h, '| failed req:', fails.length);
    await p.close();
  }
  await b.close();
})();
