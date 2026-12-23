// Unelte comune: deschide tool-ul real la o marime data, pune poza, trage cu pensula in coordonatele pozei.
const { chromium } = require('playwright');
exports.deschide = async (dir, o = {}) => {
  const t0 = Date.now(), log = (...a) => console.log(((Date.now() - t0) / 1000).toFixed(1) + 's', ...a);
  const ctx = await chromium.launchPersistentContext(dir, { headless: true, viewport: o.viewport || { width: 3429, height: 2572 }, deviceScaleFactor: o.dpr || 1, locale: 'en-US' });
  const page = ctx.pages()[0] || await ctx.newPage(), cereri = [], timpi = [];
  page.on('request', r => cereri.push([r.method(), r.url().slice(0, 100), (r.postData() || '').length]));
  page.on('console', m => { const t = m.text(); if (/inpaint_failed|^run:|start download/.test(t)) log('console:', t.slice(0, 140)); });
  await page.goto('https://inpaintweb.lxfater.com/', { waitUntil: 'load', timeout: 45000 });
  await page.waitForFunction(() => /Click or drag|点击/.test(document.body.innerText), null, { timeout: 30000 });
  if (/点击/.test(await page.innerText('body'))) { await page.getByText('en', { exact: true }).first().click(); await page.waitForTimeout(300); }
  const pune = async (f) => { await page.setInputFiles('input[type=file]', f); await page.waitForSelector('canvas'); await page.waitForTimeout(700); const b = await page.evaluate(() => { const r = document.querySelector('canvas').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }); T.X = b[0]; T.Y = b[1]; T.L = b[2]; T.H = b[3]; T.S = b[2] / (o.lat || 2400); log('panza', JSON.stringify(b)); };
  const la = (x, y, s) => page.mouse.move(T.X + x * T.S, T.Y + y * T.S, s);
  const sterge = async (P, pas = 6) => { await la(...P[0]); await page.mouse.down(); for (const p of P.slice(1)) await la(...p, { steps: pas }); return ridica(); };
  const ridica = async () => { const g = page.waitForEvent('console', { predicate: m => /inpaint_processed|inpaint_failed/.test(m.text()), timeout: 50000 }); const t1 = Date.now(); await page.mouse.up(); const m = await g; await page.waitForTimeout(200); const ms = Date.now() - t1 - 200; timpi.push(ms); log(/failed/.test(m.text()) ? 'A CAZUT' : 'sters in', ms, 'ms'); return !/failed/.test(m.text()); };
  const pensula = async v => { await page.evaluate(v => { const i = document.querySelector('input[type=range]'); Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(i, String(v)); i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); }, v); await page.waitForTimeout(150); return page.evaluate(() => document.querySelector('input[type=range]').value); };
  const poza = (f, c, q = 92) => page.screenshot({ path: f, type: 'jpeg', quality: q, clip: c ? { x: T.X + c[0] * T.S, y: T.Y + c[1] * T.S, width: c[2] * T.S, height: c[3] * T.S } : undefined });
  const T = { ctx, page, log, cereri, timpi, pune, la, sterge, ridica, pensula, poza }; return T;
};
