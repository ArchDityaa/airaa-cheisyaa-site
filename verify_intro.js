const { chromium } = require('/tmp/opencode/tools/node_modules/playwright');
const OUT = '/tmp/opencode/intro-shots';
 require('fs').mkdirSync(OUT, { recursive: true });
const URL = 'http://127.0.0.1:8080/';

const snap = () => ({
  t: Math.round(performance.now()),
  intro: document.documentElement.getAttribute('data-intro'),
  disp: (()=>{const e=document.querySelector('.intro');return e?getComputedStyle(e).display:'-'})(),
  count: document.querySelector('[data-icount]')?.textContent,
  swIntro: sessionStorage.getItem('mw-intro'),
  pending: sessionStorage.getItem('mw-intro-pending'),
  ctrl: !!(navigator.serviceWorker && navigator.serviceWorker.controller),
  grain: (()=>{const e=document.querySelector('.intro__bg');if(!e)return null;
    const c=getComputedStyle(e,'::after');const v=getComputedStyle(e,'::before');
    return {grainOpacity:c.opacity, grainAnim:c.animationName, grainImg:(c.backgroundImage||'').slice(0,24),
            vigOpacity:v.opacity, vigAnim:v.animationName};})(),
});

(async () => {
  const b = await chromium.launch();

  // ---------- 1. fresh visit: intro must be suppressed on the uncontrolled load, then play fully on the controlled reload ----------
  console.log('=== TEST 1: kunjungan pertama (fresh) ===');
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 } });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  let nav = 0; p.on('framenavigated', f => { if (f === p.mainFrame()) nav++; });

  await p.goto(URL, { waitUntil: 'commit' });
  for (let i = 0; i < 22; i++) {
    const s = await p.evaluate(snap).catch(() => ({}));
    console.log(JSON.stringify(s));
    if (i === 2) await p.screenshot({ path: `${OUT}/01-intro-early.png` }).catch(()=>{});
    if (i === 6) await p.screenshot({ path: `${OUT}/02-intro-mid.png` }).catch(()=>{});
    await p.waitForTimeout(200);
  }
  await p.screenshot({ path: `${OUT}/03-after-intro.png` });
  console.log('navigations:', nav, '| errors:', errs.length, errs.slice(0, 3));
  await ctx.close();

  // ---------- 2. once per session: a later page in the SAME context must NOT replay the intro ----------
  console.log('\n=== TEST 2: halaman lain, sesi yang sama (harus TANPA intro) ===');
  const ctx2 = await b.newContext({ viewport: { width: 1200, height: 800 } });
  const p2 = await ctx2.newPage();
  const errs2 = []; p2.on('pageerror', e => errs2.push(e.message));
  p2.on('console', m => { if (m.type() === 'error') errs2.push(m.text()); });
  await p2.goto(URL, { waitUntil: 'load' });
  await p2.waitForTimeout(4000);           // let the first intro finish (sets mw-intro)
  await p2.goto('http://127.0.0.1:8080/about/', { waitUntil: 'load' });
  await p2.waitForTimeout(600);
  console.log('about ->', JSON.stringify(await p2.evaluate(snap)));
  console.log('errors:', errs2.length);
  await ctx2.close();

  // ---------- 3. reduced motion: intro must be skipped ----------
  console.log('\n=== TEST 3: prefers-reduced-motion (harus TANPA intro) ===');
  const ctx3 = await b.newContext({ viewport: { width: 1200, height: 800 }, reducedMotion: 'reduce' });
  const p3 = await ctx3.newPage();
  const errs3 = []; p3.on('pageerror', e => errs3.push(e.message));
  p3.on('console', m => { if (m.type() === 'error') errs3.push(m.text()); });
  await p3.goto(URL, { waitUntil: 'load' });
  await p3.waitForTimeout(700);
  console.log('reduced ->', JSON.stringify(await p3.evaluate(snap)));
  console.log('errors:', errs3.length);
  await ctx3.close();

  // ---------- 4. mobile ----------
  console.log('\n=== TEST 4: mobile 390x844 ===');
  const ctx4 = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  const p4 = await ctx4.newPage();
  const errs4 = []; p4.on('pageerror', e => errs4.push(e.message));
  p4.on('console', m => { if (m.type() === 'error') errs4.push(m.text()); });
  await p4.goto(URL, { waitUntil: 'load' });
  await p4.waitForTimeout(1400);
  await p4.screenshot({ path: `${OUT}/04-mobile-intro.png` });
  console.log('mobile ->', JSON.stringify(await p4.evaluate(snap)));
  console.log('errors:', errs4.length);
  await ctx4.close();

  await b.close();
})();
