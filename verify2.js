const { chromium } = require('/tmp/opencode/tools/node_modules/playwright');
const BASE = 'http://127.0.0.1:8099';
const ROUTES = ['/', '/about', '/contact', '/privacy', '/services',
  '/services/websites', '/services/shopify', '/services/webflow', '/services/apps',
  '/work', '/work/fun-arena', '/work/digital-media-team', '/work/wellpaws',
  '/work/shopm2m', '/work/portfolio'];

(async () => {
  const b = await chromium.launch();
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage();
  let errs = [];
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 120)); });
  p.on('pageerror', e => errs.push('PAGEERROR ' + e.message.slice(0, 120)));

  // warm up: load once, wait for SW to control, then reload
  await p.goto(BASE + '/', { waitUntil: 'load' });
  await p.waitForFunction(() => navigator.serviceWorker.controller, null, { timeout: 15000 }).catch(() => {});
  await p.waitForTimeout(1200);
  await p.goto(BASE + '/', { waitUntil: 'networkidle' }).catch(() => {});
  console.log('SW controlling:', await p.evaluate(() => !!navigator.serviceWorker.controller));

  let totalBroken = 0, totalIssues = 0;
  for (const r of ROUTES) {
    errs = [];
    await p.goto(BASE + r, { waitUntil: 'networkidle', timeout: 30000 });
    await p.evaluate(async () => {
      await new Promise(res => { let y = 0, n = 0; const t = setInterval(() => { window.scrollBy(0, 700); y += 700; n++; if (y > document.body.scrollHeight + 2000 || n > 60) { clearInterval(t); res(); } }, 110); });
    });
    await p.waitForTimeout(2500);
    const imgs = await p.$$eval('img', els => els.map(e => ({ w: e.naturalWidth, s: e.currentSrc || e.src })));
    const broken = imgs.filter(i => i.w === 0 && !/^data:/.test(i.s));
    const h1 = (await p.$$eval('h1', e => e.map(x => x.textContent.trim()))).slice(0, 1).join('');
    totalBroken += broken.length; totalIssues += errs.length;
    console.log(`[${r}] h1="${h1.slice(0, 40)}" imgs=${imgs.length} broken=${broken.length} err=${errs.length}`);
    broken.slice(0, 2).forEach(x => console.log('     BROKEN', x.s.slice(0, 110)));
    errs.slice(0, 2).forEach(x => console.log('     ERR', x));
  }
  console.log(`\nTOTAL broken imgs: ${totalBroken}  console/page errors: ${totalIssues}`);
  await p.goto(BASE + '/', { waitUntil: 'networkidle' }); await p.waitForTimeout(2500);
  await p.screenshot({ path: '/tmp/opencode/mirror/work/verify-home.png', fullPage: false });
  await b.close();
})();
