const { chromium } = require('/tmp/opencode/tools/node_modules/playwright');

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  const errors = [];
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));

  await page.goto('http://127.0.0.1:8080/', { waitUntil: 'load' });
  await page.waitForTimeout(3500);

  const title = await page.title();
  const srOnly = await page.locator('.sr-only').first().innerText().catch(() => '');
  const heroText = await page.locator('.intro__clip--first').innerText().catch(() => '');
  const heroRest = await page.locator('.intro__clip--rest').innerText().catch(() => '');
  const heroBox = await page.locator('.intro__box').innerText().catch(() => '');
  const headerLogo = await page.locator('.header__logo').first().innerText().catch(() => '');
  const footer = await page.locator('footer').first().innerText().catch(() => '');

  await page.screenshot({ path: '/tmp/opencode/mirror/airaa-home.png' });

  console.log('TITLE     :', title);
  console.log('SR-ONLY   :', JSON.stringify(srOnly));
  console.log('HERO FIRST:', JSON.stringify(heroText));
  console.log('HERO BOX  :', JSON.stringify(heroBox));
  console.log('HERO REST :', JSON.stringify(heroRest));
  console.log('HEADER    :', JSON.stringify(headerLogo));
  console.log('FOOTER    :', JSON.stringify(footer.slice(0, 120)));
  console.log('ERRORS    :', errors.length, errors.slice(0, 6));

  await browser.close();
})();
