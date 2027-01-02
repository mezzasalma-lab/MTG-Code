const { chromium } = require('playwright');
const fs = require('fs');
const OUT = process.argv[2];
const TXT = fs.readFileSync(process.argv[3], 'utf8');
const T0 = Date.now();
const stamp = () => ((Date.now() - T0) / 1000).toFixed(1);
const note = s => fs.appendFileSync(OUT + '/progress.txt', stamp() + ' ' + s + '\n');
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
  let lastSnap = '', stable = 0, snaps = 0;
  for (let i = 0; i < 160; i++) {
    await page.waitForTimeout(3000);
    const txt = await page.evaluate(() => document.body.innerText);
    const m = txt.match(/GAMES\s*\n?\s*([\d,]+)\s*\n?\s*of\s*([\d,]+)/);
    const testing = /Testing/.test(txt);
    note('gamesbox=' + (m ? m[1] + '/' + m[2] : 'n/a') + ' testing=' + testing + ' len=' + txt.length);
    if (i % 5 === 0) { await page.screenshot({ path: OUT + '/snap_' + String(snaps++).padStart(2, '0') + '.png' }); }
    const sig = txt.length + ':' + testing;
    if (!testing && sig === lastSnap) { stable++; } else { stable = 0; }
    lastSnap = sig;
    if (!testing && stable >= 3 && i > 20) break;
  }
  note('loop finished');
  await page.screenshot({ path: OUT + '/r500_full.png', fullPage: true });
  fs.writeFileSync(OUT + '/r500_text.txt', await page.evaluate(() => document.body.innerText));
  fs.writeFileSync(OUT + '/r500_page.html', await page.content());
  const ls = await page.evaluate(() => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); o[k] = localStorage.getItem(k); } return o; });
  fs.writeFileSync(OUT + '/r500_localstorage.json', JSON.stringify(ls));
  fs.writeFileSync(OUT + '/r500_log.txt', log.join('\n'));
  console.log('finished url=' + page.url());
  await browser.close();
  fs.writeFileSync(OUT + '/DONE', 'ok');
})().catch(e => { console.error('ERR', e.message); fs.writeFileSync(OUT + '/DONE', 'ERR ' + e.message); process.exit(1); });
