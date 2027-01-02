const { chromium } = require('playwright');
const fs = require('fs');
const OUT = process.argv[2];
const TXT = fs.readFileSync(process.argv[3], 'utf8');
const T0 = Date.now();
const stamp = () => ((Date.now() - T0) / 1000).toFixed(1);
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 1500, height: 1100 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  const log = [];
  page.on('console', m => log.push(stamp() + ' console:' + m.type() + ':' + m.text().slice(0, 400)));
  page.on('pageerror', e => log.push(stamp() + ' pageerror:' + String(e).slice(0, 400)));
  await page.goto('https://spellanalytics.com/mydecks.html', { waitUntil: 'networkidle', timeout: 90000 });
  await page.fill('#mdsText', TXT);
  await page.getByRole('button', { name: 'Import this deck' }).click();
  let done = false, last = '';
  for (let i = 0; i < 200; i++) {
    await page.waitForTimeout(3000);
    const txt = await page.evaluate(() => document.body.innerText);
    const m = txt.match(/GAMES\s*\n?\s*([\d,]+)\s*\n?\s*of\s*([\d,]+)/);
    const prog = m ? m[1] + '/' + m[2] : 'n/a';
    if (prog !== last) { fs.appendFileSync(OUT + '/progress.txt', stamp() + ' ' + prog + '\n'); last = prog; }
    if (m && m[1] === m[2] && m[1] !== '0') { done = true; await page.waitForTimeout(4000); break; }
  }
  fs.appendFileSync(OUT + '/progress.txt', stamp() + ' done=' + done + '\n');
  await page.screenshot({ path: OUT + '/r500_full.png', fullPage: true });
  fs.writeFileSync(OUT + '/r500_text.txt', await page.evaluate(() => document.body.innerText));
  fs.writeFileSync(OUT + '/r500_page.html', await page.content());
  const ls = await page.evaluate(() => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); o[k] = localStorage.getItem(k); } return o; });
  fs.writeFileSync(OUT + '/r500_localstorage.json', JSON.stringify(ls));
  fs.writeFileSync(OUT + '/r500_log.txt', log.join('\n'));
  console.log('finished done=' + done + ' url=' + page.url());
  await browser.close();
  fs.writeFileSync(OUT + '/DONE', 'ok');
})().catch(e => { console.error('ERR', e.message); fs.writeFileSync(OUT + '/DONE', 'ERR ' + e.message); process.exit(1); });
