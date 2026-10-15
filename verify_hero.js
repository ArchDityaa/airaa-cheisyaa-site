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

  // read glyphs actually drawn by ::before{content:attr(data-char)}
  const heroLines = await page.evaluate(() => {
    return [...document.querySelectorAll('.hero__name .hero__line')].map(line =>
      [...line.querySelectorAll('.kinetic__letter')]
        .map(el => getComputedStyle(el, '::before').content.replace(/^"|"$/g, ''))
        .join(''));
  });
  const srOnly = await page.evaluate(() =>
    [...document.querySelectorAll('.hero__name .sr-only')].map(e => e.textContent.trim()).join(' | '));

  await page.screenshot({ path: '/tmp/opencode/mirror/airaa-hero-fixed.png' });
  console.log('HERO GLYPHS (::before):', JSON.stringify(heroLines));
  console.log('HERO SR-ONLY         :', srOnly);
  console.log('ERRORS               :', errors.length, errors.slice(0, 5));
  await browser.close();
})();
