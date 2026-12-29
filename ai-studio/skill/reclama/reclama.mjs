#!/usr/bin/env node
// Reclama by S&T: din filmările tale, o reclamă verticală gata de postat.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
const [, , cmd, tinta, ...rest] = process.argv,
  opt = (n) => {
    const i = rest.indexOf('--' + n);
    return i < 0 ? null : (rest[i + 1] ?? true);
  };
const sec = (v) => (Math.round(v * 10) / 10).toString().replace('.', ',') + ' s',
  cale = (f) => path.relative(process.cwd(), f) || f;
const AJUTOR = `Reclama by S&T

  node reclama.mjs stare                   verifică dacă e totul instalat
  node reclama.mjs vezi <folder>           planșe cu cadre din filmările tale (în <folder>/reclama/)
  node reclama.mjs verifica <plan.json>    caută greșeli în plan, fără să randeze
  node reclama.mjs proba <plan.json>       o planșă cu reclama, scenă cu scenă
  node reclama.mjs gata <plan.json>        reclama întreagă, cu sunet: reclama.mp4 lângă plan`;

async function stare() {
  const { ffmpeg } = await import('./motor/unelte.mjs');
  let bun = true;
  const proba = async (n, f) => {
    try {
      console.log('✓', n, (await f()) || '');
    } catch (e) {
      bun = false;
      console.log('✗', n, '-', String(e.message).split('\n')[0]);
    }
  };
  await proba('Node ' + process.versions.node, () => {
    if (+process.versions.node.split('.')[0] < 18) throw new Error('E nevoie de Node 18 sau mai nou.');
  });
  await proba('ffmpeg', () => {
    ffmpeg();
  });
  await proba('three.js', async () => {
    const { unde } = await import('./motor/randeaza.mjs');
    if (!unde('three')) throw new Error('Rulează „npm install” în folderul skillului.');
  });
  await proba('browser', async () => {
    const { browser } = await import('./motor/randeaza.mjs');
    const b = await browser();
    const v = b.version();
    await b.close();
    return v;
  });
  console.log(bun ? 'Totul e gata.' : 'Mai lipsește ce e cu ✗.');
  process.exitCode = bun ? 0 : 1;
}

async function foaie(L, date, iesire) {
  const { server, browser, deschide } = await import('./motor/randeaza.mjs');
  const s = await server({ l: L }),
    b = await browser();
  try {
    const { p } = await deschide(b, s, '/m/foaie.html');
    fs.writeFileSync(iesire, Buffer.from(await p.evaluate((d) => window.foaie(d), date), 'base64'));
  } finally {
    await b.close();
    s.inchide();
  }
  return iesire;
}

async function vezi(folder) {
  const { VIDEO, POZA, SUNET, info, unCadru, taieturi } = await import('./motor/cadre.mjs');
  const D = path.resolve(folder),
    una = fs.statSync(D).isFile(),
    baza = una ? path.dirname(D) : D,
    F = (una ? [path.basename(D)] : fs.readdirSync(D))
      .filter((f) => !f.startsWith('.') && (VIDEO.test(f) || POZA.test(f)))
      .sort((a, b) => a.localeCompare(b, 'ro', { numeric: true }));
  if (!F.length) throw new Error(`În ${folder} nu sunt filmări sau poze.`);
  if (F.length > 40) throw new Error(`Sunt ${F.length} fișiere. Pune în folder doar ce vrei să apară în reclamă, cel mult 40.`);
  const L = fs.mkdtempSync(path.join(os.tmpdir(), 'vezi-')),
    out = path.join(baza, 'reclama');
  fs.mkdirSync(out, { recursive: true });
  for (const f of fs.readdirSync(out)) if (/^vezi-\d+\.jpg$/.test(f)) fs.rmSync(path.join(out, f));
  const R = [],
    necitite = [];
  for (let k = F.length - 1; k >= 0; k--)
    try {
      info(path.join(baza, F[k]));
    } catch {
      necitite.unshift(...F.splice(k, 1));
    }
  if (!F.length) throw new Error(`Nu pot citi nimic din ${folder}: ${necitite.join(', ')}.`);
  let i = 0;
  const lucru = async () => {
    for (;;) {
      const k = i++;
      if (k >= F.length) return;
      const f = path.join(baza, F[k]),
        d = info(f),
        poza = POZA.test(f),
        lat = d.w >= d.h,
        n = poza ? 1 : lat ? 10 : 9,
        t = Array.from({ length: n }, (_, j) => (poza ? 0 : d.dur * (0.02 + (0.95 * j) / (n - 1))));
      const [tai] = await Promise.all([poza ? [] : taieturi(f), ...t.map((q, j) => unCadru(f, q, `${L}/${k}-${j}.jpg`, 560))]);
      R[k] = {
        poza,
        d,
        tai,
        rand: {
          titlu: `${k + 1}. ${F[k]}`,
          detalii: poza
            ? `poză ${d.w}×${d.h}`
            : `${sec(d.dur)} · ${lat ? 'orizontală' : 'verticală'} ${d.w}×${d.h} · ${Math.round(d.fps)} fps${tai.length ? ` · se taie la ${tai.slice(0, 8).map(sec).join(', ')}` : ''}`,
          pe: lat ? 5 : 9,
          semne: true,
          cadre: t.map((q, j) => ({ url: `/l/${k}-${j}.jpg`, text: poza ? 'poză' : sec(q) })),
        },
      };
    }
  };
  await Promise.all(Array.from({ length: Math.min(4, os.cpus().length) }, lucru));
  const grup = [];
  for (let k = 0; k < R.length; k += 3) grup.push(R.slice(k, k + 3).map((q) => q.rand));
  const foi = await Promise.all(grup.map((randuri, k) => foaie(L, { latime: 1960, randuri }, path.join(out, `vezi-${k + 1}.jpg`))));
  fs.rmSync(L, { recursive: true, force: true });
  R.forEach((r) => console.log(r.rand.titlu, '-', r.rand.detalii));
  const muz = fs.readdirSync(baza).filter((f) => SUNET.test(f) && !f.startsWith('.'));
  if (muz.length) console.log(`\nMuzică în folder: ${muz.join(', ')}. Pune-o în plan: "muzica": "../${muz[0]}"`);
  if (necitite.length) console.log(`! Sărite, pentru că nu se pot citi: ${necitite.join(', ')}`);
  console.log('\nDeschide planșele și uită-te la toate:\n' + foi.map((f) => '  ' + cale(f)).join('\n'));
}

async function verifica(f) {
  const { verifica: v, citit } = await import('./motor/plan.mjs');
  const P = JSON.parse(fs.readFileSync(f, 'utf8')),
    { er, av } = v(P, path.dirname(path.resolve(f)));
  er.forEach((e) => console.log('✗ ' + e));
  av.forEach((e) => console.log('! ' + e));
  console.log(`\nCitit cap-coadă: ${citit(P)}`);
  console.log(er.length ? 'Planul are de corectat.' : 'Planul e bun.');
  process.exitCode = er.length ? 1 : 0;
}

const citire = (S) =>
  S.filter((s) => s.text || s.titlu)
    .map((s) => {
      const n = `${s.text || ''} ${s.titlu || ''} ${s.rand || ''}`.trim().split(/\s+/).length,
        apare =
          s.tip === 'beat'
            ? 0.1
            : s.tip === 'aprinde'
              ? 0
              : s.tip === 'afis'
                ? 0.3
                : s.tip === 'macheta'
                  ? s.dur * 0.55
                  : s.tip === 'lumina'
                    ? 0.35
                    : 0.45,
        pleaca = s.tip === 'lumina' ? 0.75 : s.tip === 'plansa' ? s.dur * 0.3 : 0,
        are = s.dur - apare - pleaca,
        cere = 0.45 + 0.2 * n;
      return are < cere
        ? `„${(s.text || s.titlu).replace(/\*/g, '')}” stă doar ${sec(are)} pe ecran; adaugă ${Math.ceil((cere - are) / (s.dur / s.batai))} bătaie/bătăi la scena asta.`
        : null;
    })
    .filter(Boolean);

async function proba(f) {
  const { pregateste, citit } = await import('./motor/plan.mjs'),
    { server, browser, deschide, cadru } = await import('./motor/randeaza.mjs');
  const { plan, L, av } = await pregateste(f, { spune: console.log });
  const s = await server({ l: L }),
    D = `${L}/proba`;
  fs.rmSync(D, { recursive: true, force: true });
  fs.mkdirSync(D, { recursive: true });
  const T = plan.scene.flatMap((q, k) =>
    (q.tip === 'final'
      ? [0.55, 0.97]
      : q.tip === 'macheta'
        ? [0.2, 0.42, 0.72, 0.97]
        : q.tip === 'beat'
          ? q.cadre.map((c) => (c.t0 + c.dur * 0.55) / q.dur)
          : q.tip === 'aproape'
            ? q.detalii.map((c) => (c.t0 + c.dur * 0.5) / q.dur)
            : q.tip === 'aprinde'
              ? [0.01, 0.42, 0.62, 0.92]
              : [0.24, 0.62, 0.97]
    ).map((u) => ({ t: q.t0 + q.dur * u, k })),
  );
  let i = 0;
  const un = async () => {
    const b = await browser();
    try {
      const { p } = await deschide(b, s, '/m/reclama.html');
      for (;;) {
        const k = i++;
        if (k >= T.length) break;
        fs.writeFileSync(`${D}/${k}.jpg`, await cadru(p, T[k].t, 0.9));
      }
    } finally {
      await b.close();
    }
  };
  try {
    await Promise.all(Array.from({ length: Math.max(2, Math.min(4, os.cpus().length)) }, un));
  } finally {
    s.inchide();
  }
  const out = path.join(path.dirname(path.resolve(f)), 'proba.jpg');
  await foaie(L, { latime: 1960, randuri: [{ pe: 7, cadre: T.map((q, k) => ({ url: `/l/proba/${k}.jpg`, text: `${q.k + 1}·${sec(q.t)}` })) }] }, out);
  [...av, ...citire(plan.scene)].forEach((e) => console.log('! ' + e));
  console.log(`Reclama ține ${sec(plan.dur)}. Citită cap-coadă: ${citit(plan)}`);
  console.log('Deschide planșa și verifică fiecare scenă:', cale(out));
}

async function gata(f) {
  const { pregateste } = await import('./motor/plan.mjs'),
    { server, browser, deschide, randeaza } = await import('./motor/randeaza.mjs'),
    { coloana } = await import('./motor/coloana.mjs'),
    { info } = await import('./motor/cadre.mjs');
  const { plan, L, muzica, start, av } = await pregateste(f, { spune: console.log });
  const s = await server({ l: L }),
    b = await browser();
  let sc;
  try {
    const { p } = await deschide(b, s, '/m/reclama.html');
    sc = await p.evaluate(() => window.repere());
  } finally {
    await b.close();
    s.inchide();
  }
  const lufs = coloana({ scene: sc, dur: plan.dur, muzica, start, bataie: plan.bataie, iesire: `${L}/sunet.wav` }),
    out = path.resolve(opt('iesire') || path.join(path.dirname(path.resolve(f)), 'reclama.mp4'));
  const q = await randeaza({
    pagina: '/m/reclama.html',
    iesire: out,
    sunet: `${L}/sunet.wav`,
    radacini: { l: L },
    spune: console.log,
    ...(opt('pagini') ? { pagini: +opt('pagini') } : {}),
  });
  const i = info(out);
  [...av, ...citire(plan.scene)].forEach((e) => console.log('! ' + e));
  console.log(
    `\nGata: ${cale(out)}\n${sec(i.dur)} · ${i.w}×${i.h} · ${i.fps} fps · ${(fs.statSync(out).size / 1e6).toFixed(1)} MB · sunet ${lufs} LUFS · randat în ${Math.round(q.timp)} s`,
  );
}

try {
  if (cmd === 'stare') await stare();
  else if (cmd === 'vezi' && tinta) await vezi(tinta);
  else if (cmd === 'verifica' && tinta) await verifica(tinta);
  else if (cmd === 'proba' && tinta) await proba(tinta);
  else if (cmd === 'gata' && tinta) await gata(tinta);
  else {
    console.log(AJUTOR);
    process.exitCode = cmd ? 1 : 0;
  }
} catch (e) {
  console.error('Nu a mers: ' + (e.code === 'ENOENT' && e.path ? 'nu găsesc ' + e.path : e.message));
  process.exitCode = 1;
}
