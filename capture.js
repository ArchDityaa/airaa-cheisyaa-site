// Capture every network asset loaded by the site across all routes.
const { chromium } = require('/tmp/opencode/tools/node_modules/playwright');
const fs = require('fs');
const path = require('path');

const BASE = 'https://mikewilcockdesign.com';
const ROUTES = ['/', '/about', '/contact', '/privacy', '/services',
  '/services/websites', '/services/shopify', '/services/webflow', '/services/apps',
  '/work', '/work/fun-arena', '/work/digital-media-team', '/work/wellpaws',
  '/work/shopm2m', '/work/portfolio'];

const OUT = '/tmp/opencode/mirror/work';
fs.mkdirSync(path.join(OUT, 'next'), { recursive: true });

function localForNext(url) {
  // keep path under /_next/... mapped into work/next/_next/...
  const u = new URL(url);
  return path.join(OUT, 'next', u.pathname);
}

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({
    viewport: { width: 1440, height: 900 },
    userAgent: 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36',
  });
  const seen = new Map();          // url -> {status, type}
  const saved = new Set();
  const page = await ctx.newPage();

  page.on('response', async (res) => {
    const url = res.url();
    if (!url.startsWith(BASE)) { seen.set(url, { status: res.status(), type: res.headers()['content-type'] || '' }); return; }
    seen.set(url, { status: res.status(), type: res.headers()['content-type'] || '' });
    try {
      if (url.includes('/_next/static/')) {
        const dest = localForNext(url.split('?')[0]);
        if (!saved.has(dest)) {
          saved.add(dest);
          const body = await res.body();
          fs.mkdirSync(path.dirname(dest), { recursive: true });
          fs.writeFileSync(dest, body);
        }
      }
    } catch (e) { /* ignore */ }
  });

  for (const r of ROUTES) {
    try {
      await page.goto(BASE + r, { waitUntil: 'networkidle', timeout: 45000 });
      // scroll to trigger lazy content
      await page.evaluate(async () => {
        await new Promise((resolve) => {
          let y = 0; const step = 600; let n = 0;
          const t = setInterval(() => {
            window.scrollBy(0, step); y += step; n++;
            if (y > document.body.scrollHeight + 1500 || n > 60) { clearInterval(t); resolve(); }
          }, 120);
        });
      });
      await page.waitForTimeout(1500);
      console.log('captured', r);
    } catch (e) { console.log('ERR', r, e.message); }
  }

  await browser.close();

  // Write manifests
  const sameOrigin = [];
  const thirdParty = [];
  for (const [u, meta] of seen) {
    (u.startsWith(BASE) ? sameOrigin : thirdParty).push({ url: u, ...meta });
  }
  fs.writeFileSync(path.join(OUT, 'manifest.json'), JSON.stringify({ sameOrigin, thirdParty }, null, 2));
  console.log('same-origin:', sameOrigin.length, 'third-party:', thirdParty.length);
})();
