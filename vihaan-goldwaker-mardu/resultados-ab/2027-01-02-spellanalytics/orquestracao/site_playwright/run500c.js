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
  let lastSnap = '', stable = 0;
  for (let i = 0; i < 160; i++) {
    await page.waitForTimeout(3000);
    const txt = await page.evaluate(() => document.body.innerText);
    const testing = /Testing/.test(txt);
    const sig = txt.length + ':' + testing;
    if (!testing && sig === lastSnap) stable++; else stable = 0;
    lastSnap = sig;
    if (!testing && stable >= 2 && i > 15) break;
  }
  note('test finished');
  const dump = async (name) => {
    fs.writeFileSync(OUT + '/' + name + '.txt', await page.evaluate(() => document.body.innerText));
    await page.screenshot({ path: OUT + '/' + name + '.png', fullPage: true });
  };
  await dump('c0_after_test');
  const steps = [
    ['c1_show_all_cards', () => page.getByText(/Show all \d+ cards/).first().click()],
    ['c2_wins_details', () => page.getByText('details', { exact: true }).first().click()],
    ['c3_show_all_needs', () => page.getByText(/Show all \d+$/).first().click()],
    ['c4_mana_table', () => page.getByText('as a table').first().click()],
  ];
  for (const [name, fn] of steps) {
    try { await fn(); await page.waitForTimeout(1500); await dump(name); note('ok ' + name); }
    catch (e) { note('FAIL ' + name + ' ' + String(e.message).slice(0, 150)); }
  }
  // Recommendations tab
  try {
    await page.getByText(/RECOMMEN/i).first().click();
    await page.waitForTimeout(6000);
    await dump('c5_recommendations');
    note('ok c5_recommendations');
  } catch (e) { note('FAIL c5 ' + String(e.message).slice(0, 150)); }
  fs.writeFileSync(OUT + '/c_page.html', await page.content());
  const ls = await page.evaluate(() => { const o = {}; for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); o[k] = localStorage.getItem(k); } return o; });
  fs.writeFileSync(OUT + '/c_localstorage.json', JSON.stringify(ls));
  fs.writeFileSync(OUT + '/c_log.txt', log.join('\n'));
  await browser.close();
  fs.writeFileSync(OUT + '/DONE', 'ok');
})().catch(e => { console.error('ERR', e.message); fs.writeFileSync(OUT + '/DONE', 'ERR ' + e.message); process.exit(1); });
