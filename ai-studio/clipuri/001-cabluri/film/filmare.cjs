// Filmarea reala, cadru cu cadru (30 pe secunda): muta mouse-ul in tool, apoi fotografiaza pagina intreaga.
// node filmare.cjs A profilA   -> greseala: pensula mare peste tot, cu turn cu tot, apoi Undo
// node filmare.cjs B profilB   -> varianta buna: pensula mica langa turn, apoi cerul, cutiile si comparatia din tool
const fs = require('fs'); const { deschide } = require('./unelte.cjs');
const [, , CARE, PROFIL] = process.argv; const D = `cadre/${CARE}`; fs.rmSync(D, { recursive: true, force: true }); fs.mkdirSync(D, { recursive: true });
const TR = JSON.parse(fs.readFileSync('trasee.json'));
// traseu cu colturi rotunjite, impartit egal pe lungime, cu tremur mic de mana
function traseu(P, n, r = 42, tremur = 2.2, fk = 1) {
  const Q = [P[0]];
  for (let i = 1; i < P.length - 1; i++) { const [a, b, c] = [P[i - 1], P[i], P[i + 1]], la = Math.hypot(b[0] - a[0], b[1] - a[1]), lc = Math.hypot(c[0] - b[0], c[1] - b[1]), ra = Math.min(r, la / 2), rc = Math.min(r, lc / 2);
    const s = [b[0] + (a[0] - b[0]) * ra / la, b[1] + (a[1] - b[1]) * ra / la], e = [b[0] + (c[0] - b[0]) * rc / lc, b[1] + (c[1] - b[1]) * rc / lc];
    for (let k = 0; k <= 6; k++) { const t = k / 6; Q.push([(1 - t) ** 2 * s[0] + 2 * t * (1 - t) * b[0] + t * t * e[0], (1 - t) ** 2 * s[1] + 2 * t * (1 - t) * b[1] + t * t * e[1]]); } }
  Q.push(P[P.length - 1]); const L = [0]; for (let i = 1; i < Q.length; i++) L.push(L[i - 1] + Math.hypot(Q[i][0] - Q[i - 1][0], Q[i][1] - Q[i - 1][1]));
  const T = L[L.length - 1], out = []; let j = 1;
  for (let k = 0; k < n; k++) { const s = T * k / (n - 1); while (j < Q.length - 1 && L[j] < s) j++; const u = (s - L[j - 1]) / Math.max(1e-6, L[j] - L[j - 1]); const kk = k * fk, w = tremur * Math.sin(kk * .55) * .6 + tremur * Math.sin(kk * .21 + 1) * .5; out.push([Q[j - 1][0] + (Q[j][0] - Q[j - 1][0]) * u, Q[j - 1][1] + (Q[j][1] - Q[j - 1][1]) * u + w]); }
  return out;
}
(async () => {
  const VH = 2290, T = await deschide(PROFIL, { viewport: { width: 2058, height: VH }, lat: 1440 }), p = T.page, cdp = await T.ctx.newCDPSession(p);
  await p.addStyleTag({ content: 'html{font-size:34px}' }); await p.waitForTimeout(250);
  const HP = await p.evaluate(() => document.documentElement.scrollHeight); let n = 0; const M = { care: CARE, pagina: [2058, 0], cadre: [], butoane: {} };
  const foto = async (plan, extra = {}) => { const f = `${String(n).padStart(4, '0')}.jpg`; const r = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 92, captureBeyondViewport: true, clip: { x: 0, y: 0, width: 2058, height: M.pagina[1], scale: 1 } }); fs.writeFileSync(`${D}/${f}`, Buffer.from(r.data, 'base64')); M.cadre.push({ f, plan, ...extra }); n++; };
  M.pagina[1] = HP; await foto('start'); await T.pune('casa45.jpg'); M.pagina[1] = await p.evaluate(() => document.documentElement.scrollHeight); M.panza = [T.X, T.Y, T.L, T.H];
  const but = async () => { M.butoane = { ...M.butoane, ...(await p.evaluate(() => Object.fromEntries([...document.querySelectorAll('[role=button],input[type=range]')].map(e => { const r = e.getBoundingClientRect(); return [(e.innerText || 'slider').trim(), [r.x, r.y, r.width, r.height]]; })))) }; };
  const picteaza = async (plan, w, P, nr, o = {}) => {   // o trasatura = nr cadre + asteptarea reala + rezultatul
    await T.pensula(w); const SUB = 8, Q = traseu(P, nr * SUB, o.r, o.tremur, 1 / SUB); await T.la(...Q[0]); await p.mouse.down(); await T.la(Q[0][0] + 1, Q[0][1]);
    for (let k = 0; k < nr; k++) { let q; for (let j = 0; j < SUB; j++) { q = Q[k * SUB + j]; await T.la(...q); } await foto(plan, { x: q[0], y: q[1], w }); }
    const gata = p.waitForEvent('console', { predicate: m => /inpaint_processed|inpaint_failed/.test(m.text()), timeout: 60000 }); const t1 = Date.now(); await p.mouse.up();
    if (o.asteptare) for (let k = 0; k < o.asteptare; k++) { await foto(plan + '_asteapta'); await p.waitForTimeout(o.pauza || 0); }
    const m = await gata; const ms = Date.now() - t1; T.timpi.push(ms); T.log(plan, /failed/.test(m.text()) ? 'A CAZUT' : 'gata', ms, 'ms'); await p.mouse.move(5, 200); await p.waitForTimeout(260); await foto(plan + '_gata'); };
  await but(); await p.mouse.move(5, 200); await foto('gol');
  if (CARE === 'A') {
    await picteaza('gresit', TR.GRESIT[0], TR.GRESIT[1], 121, { asteptare: 6, pauza: 120, r: 16 }); await but();
    fs.writeFileSync('panza_gresit.png', Buffer.from((await p.evaluate(() => document.querySelector('canvas').toDataURL('image/png'))).split(',')[1], 'base64'));
    const u = M.butoane['Undo']; await p.mouse.move(u[0] + u[2] / 2, u[1] + u[3] / 2); await p.waitForTimeout(350); await foto('undo_peste'); await p.mouse.down(); await p.waitForTimeout(60); await foto('undo_apasat'); await p.mouse.up(); await p.waitForTimeout(350); await foto('undo_gata'); await p.mouse.move(5, 200); await p.waitForTimeout(300); await foto('undo_liber');
  } else {
    // glisorul de marime: tras cu mouse-ul, de la mare la mic
    await T.pensula(92); const s = M.butoane['slider'], xv = v => s[0] + s[3] / 2 + (s[2] - s[3]) * (v - 10) / 190, ys = s[1] + s[3] / 2; await p.mouse.move(xv(92), ys); await p.mouse.down();
    for (let k = 0; k <= 16; k++) { const e = k / 16, v = 92 + (14 - 92) * (e * e * (3 - 2 * e)); await p.mouse.move(xv(v), ys); await p.waitForTimeout(30); await foto('glisor', { px: xv(v), py: ys, val: await p.evaluate(() => +document.querySelector('input[type=range]').value) }); }
    await p.mouse.up(); await p.waitForTimeout(2300);   // cercul de proba dispare singur dupa 2 s
    for (const [i, [w, P]] of TR.MICI.entries()) await picteaza('mic' + i, w, P, i ? 9 : 11, { r: 12, tremur: .4 });
    for (const [i, [w, P]] of TR.ORIZ.entries()) await picteaza('oriz' + i, w, P, 9, { r: 12, tremur: .4 });
    await picteaza('mare', TR.MARE[0], TR.MARE[1], 51, { asteptare: 4, r: 10 });
    await but(); fs.writeFileSync('panza_bun.png', Buffer.from((await p.evaluate(() => document.querySelector('canvas').toDataURL('image/png'))).split(',')[1], 'base64'));
    // comparatia din tool: butonul Original, apoi linia despartitoare trasa cu mouse-ul
    const b = M.butoane['Original']; await p.mouse.move(b[0] + b[2] / 2, b[1] + b[3] / 2); await p.waitForTimeout(300); await foto('orig_peste'); await p.mouse.down(); await p.mouse.up(); await p.waitForTimeout(900); await foto('orig_gata');
    const h = await p.evaluate(() => { const r = document.querySelector('.separator > div').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; }); M.maner = h; await p.mouse.move(h[0], h[1]); await p.mouse.down();
    for (let k = 0; k <= 54; k++) { const e = k / 54, u = e * e * (3 - 2 * e); await p.mouse.move(T.X + 2 + (T.L - 4) * u, h[1]); await p.waitForTimeout(12); await foto('compara', { u }); }
    await p.mouse.up();
  }
  M.timpi = T.timpi; fs.writeFileSync(`${D}/plan.json`, JSON.stringify(M)); T.log('cadre', n, 'pagina', M.pagina, 'panza', M.panza, 'timpi', T.timpi); await T.ctx.close();
})().catch(e => { console.log('EROARE', e.message.slice(0, 400)); process.exit(1); });
