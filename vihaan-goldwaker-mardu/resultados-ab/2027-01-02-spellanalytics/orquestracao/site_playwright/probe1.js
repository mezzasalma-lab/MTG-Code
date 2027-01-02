const { chromium } = require('playwright');
const fs = require('fs');
const OUT = process.argv[2];
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1400, height: 1000 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const log = [];
  page.on('console', m => log.push('console:' + m.type() + ':' + m.text().slice(0, 300)));
  page.on('pageerror', e => log.push('pageerror:' + String(e).slice(0, 300)));
  page.on('requestfailed', r => log.push('reqfail:' + r.url().slice(0, 200) + ' ' + (r.failure() && r.failure().errorText)));
  await page.goto('https://spellanalytics.com/mydecks.html', { waitUntil: 'networkidle', timeout: 90000 });
  await page.screenshot({ path: OUT + '/p1_mydecks.png' });
  const ta = await page.$$eval('textarea', els => els.map(e => ({ id: e.id, name: e.name, ph: e.placeholder })));
  const btns = await page.$$eval('button', els => els.map(e => ({ id: e.id, t: e.textContent.trim().slice(0, 60) })));
  console.log(JSON.stringify({ ta, btns: btns.slice(0, 40) }, null, 1));
  fs.writeFileSync(OUT + '/p1_log.txt', log.join('\n'));
  await browser.close();
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
