const { chromium } = require('/tmp/opencode/tools/node_modules/playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport:{width:1440,height:900} });
  for (const [r,n] of [['/services/apps','apps'],['/work','work'],['/work/wellpaws','wellpaws']]) {
    await p.goto('http://127.0.0.1:8080'+r, { waitUntil:'networkidle' });
    await p.waitForTimeout(2800);
    await p.screenshot({ path:'/tmp/opencode/mirror/work/'+n+'.png' });
  }
  await b.close(); console.log('ok');
})();
