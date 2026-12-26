// Sunetul filmului: muzica (înfundată până la reclamă), reclama cu efectele ei, vocea povestitorului, efecte pe ce se vede.
//   node mixaj.mjs LUCRU VOCE MUZICA PLAN(reclama.json, lângă filmări) IESIRE.wav
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const [, , L, VOCE, MUZICA, PLAN, iesire] = process.argv,
  MOTOR = process.env.MOTOR ? 'file://' + path.resolve(process.env.MOTOR) + '/' : new URL('../../../skill/reclama/motor/', import.meta.url).href, // MOTOR: un skill instalat cu npm install
  D = JSON.parse(fs.readFileSync(`${L}/film.json`, 'utf8')),
  M = JSON.parse(fs.readFileSync(new URL('./montaj.json', import.meta.url), 'utf8')),
  { q: Q, bataie: B } = D;
const U = await import(MOTOR + 'sunet.mjs'),
  { coloana, citeste } = await import(MOTOR + 'coloana.mjs'),
  { pregateste } = await import(MOTOR + 'plan.mjs'),
  { server, browser, deschide } = await import(MOTOR + 'randeaza.mjs');
const { SR, Banda, varf, filtru, capete, lampa, creion, bum, lovitura, sclipire, suflu, marker, obturator, bloc, clic, tasta, urcare, sala, final } =
    U,
  cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  db = (v) => 10 ** (v / 20),
  rms = (b) => {
    let e = 0;
    for (let i = 0; i < b.l.length; i++) e += b.l[i] ** 2 + b.r[i] ** 2;
    return 10 * Math.log10(e / (2 * b.l.length) + 1e-12);
  },
  scara = (b, g) => {
    for (const c of [b.l, b.r]) for (let i = 0; i < c.length; i++) c[i] *= g;
    return b;
  };
// 1. reclama: aceleași efecte, la aceleași momente, cu melodia filmului
const rec = `${L}/reclama.wav`;
if (!fs.existsSync(rec)) {
  const { plan, L: W } = await pregateste(PLAN),
    s = await server({ l: W }),
    b = await browser(),
    { p } = await deschide(b, s, '/m/reclama.html'),
    sc = await p.evaluate(() => window.repere());
  await b.close();
  s.inchide();
  coloana({ scene: sc.filter((z) => z.tip !== 'final'), dur: D.reclama, muzica: MUZICA, start: M.start, bataie: B, iesire: rec });
}
// 2. muzica dinainte și de după reclamă, din aceeași piesă, fără săritură
const T = Q.sf,
  fx = new Banda(T),
  vo = new Banda(T),
  mz = new Banda(T);
const lin = (P, t) => {
  if (t <= P[0][0]) return P[0][1];
  for (let i = 1; i < P.length; i++)
    if (t < P[i][0]) {
      const [a, x] = P[i - 1],
        [b, y] = P[i];
      return x + ((y - x) * (t - a)) / (b - a || 1);
    }
  return P.at(-1)[1];
};
const bucata = (de, pana, taie, tare) => {
  const m = citeste(MUZICA, M.start - Q.F + de, pana - de);
  scara(m, db(-17.5 - rms(m)));
  let k = 0,
    f = 1000;
  filtru(
    m,
    'jos',
    (t) =>
      k++ % 32
        ? f
        : (f = Math.exp(
            lin(
              taie.map(([a, b]) => [a, Math.log(b)]),
              t + de,
            ),
          )),
    0.75,
  );
  for (let i = 0; i < m.l.length; i++) {
    const g = db(lin(tare, de + i / SR));
    m.l[i] *= g;
    m.r[i] *= g;
  }
  return capete(m, 0.01, 0.012);
};
mz.pune(
  0,
  bucata(
    0,
    Q.F,
    [
      [0, 500],
      [Q.B, 700],
      [Q.B + 0.1, 380],
      [Q.C, 900],
      [Q.E, 1600],
      [Q.F - 0.45, 5000],
      [Q.F - 0.3, 300],
      [Q.F, 300],
    ],
    [
      [0, 0],
      [Q.F - 0.4, 1],
      [Q.F - 0.28, -12],
      [Q.F, -12],
    ],
  ),
);
mz.pune(Q.F, citeste(rec, 0, D.reclama), 3);
mz.pune(
  Q.G,
  bucata(
    Q.G,
    T,
    [
      [Q.G, 6000],
      [Q.G + 0.3, 520],
      [Q.H, 420],
      [D.run - 0.02, 420],
      [D.run + 0.08, 14000],
      [Q.I - 0.02, 14000],
      [Q.I + 0.06, 240],
      [T, 200],
    ],
    [
      [Q.G, 0],
      [D.run, 0],
      [D.run + 0.05, 0],
      [Q.I - 0.5, 0],
      [Q.I, 2],
      [Q.I + 0.1, -7],
      [T - 0.5, -12],
      [T, -40],
    ],
  ),
);
// 3. efectele
const ef = (t, s, v, p = 0) => fx.pune(t, varf(s, v), 0, p),
  zar = (n) => {
    const s = Math.sin(n * 127.1 + 11.7) * 43758.5453;
    return s - Math.floor(s);
  };
U.semanta(5);
ef(0, bum(1.2, 44), -13);
ef(0.05, suflu(1.4, 260, 900, 0.5), -20);
for (let i = 0; i < 9; i++) ef(0.02 + (i * B) / 3, clic(1500 + 900 * zar(i)), -27 + 4 * zar(i + 4), zar(i + 9) - 0.5);
ef(Q.B - 0.05, suflu(0.72, 3600, 220, 0.35), -10);
for (let i = 0; i < 22; i++) ef(Q.B + 0.04 + i * 0.026, bloc(80 + 90 * zar(i + 3)), -23 + 5 * zar(i), 1.2 * (zar(i + 7) - 0.5));
ef(Q.B + 0.6, lovitura(0.5), -9);
ef(Q.B + 0.6, bum(1, 46), -11);
ef(Q.B + 0.62, sclipire(0.4), -20);
for (let i = 0; i < 4; i++) ef(Q.B + 0.97 + i * 0.07, obturator(), -23, (i - 1.5) * 0.3);
D.taste.forEach((t, i) => ef(t, tasta(), -19 + 4 * zar(i), 0.4 * (zar(i + 2) - 0.5)));
ef(Q.enter, bloc(130), -10);
ef(Q.enter + 0.01, tasta(), -11);
ef(Q.enter + 0.05, suflu(0.36, 500, 2600, 0.7), -17);
ef(Q.C - 0.26, suflu(0.42, 260, 3900, 0.62), -11);
for (let i = 0; i < 4; i++) ef(Q.C + 0.04 + i * 0.11, obturator(), -18 + i, (i % 2) * 0.6 - 0.3);
ef(Q.C + 0.5, marker(0.28), -12);
ef(Q.D - 0.26, suflu(0.4, 300, 2600, 0.6), -13, -0.3);
for (let i = 0; i < 21; i++) ef(Q.D + 0.03 + i * 0.035 + 0.008 * zar(i), tasta(), -25 + 3 * zar(i + 5), 0.3 * (zar(i) - 0.5));
ef(Q.E - 0.26, suflu(0.46, 260, 2200, 0.6), -12, 0.3);
for (let i = 1; i < D.taieturi.length; i++) ef(Q.E + 0.03 + (i * B) / 2, bloc(84 + i * 14), -11, -0.3 + i * 0.15);
ef(Q.F - 0.6, urcare(0.58), -13);
ef(Q.F - 0.36, suflu(0.38, 300, 4800, 0.8), -10);
ef(Q.G - 0.02, suflu(1.0, 2600, 180, 0.3), -9);
ef(Q.G + 0.35, bum(1.8, 36), -9);
for (let i = 0; i < 11; i++) {
  const t = Q.G + 0.42 + (i * B) / 4;
  if (t < Q.H - 0.1) {
    ef(t, clic(1100 + 700 * zar(i)), -15 - i * 0.5, 1.4 * (zar(i + 3) - 0.5));
    if (i < 5) ef(t, lampa(), -24, 1.2 * (zar(i + 6) - 0.5));
  }
}
ef(Q.H - 0.12, suflu(0.72, 240, 1500, 0.7), -14);
ef(D.run - 0.4, creion(0.36, 6), -20);
ef(D.run - 0.02, lampa(), -10);
ef(D.run, lovitura(0.7), -7);
ef(D.run, bum(1.9, 40), -7);
ef(D.run + 0.03, sclipire(0.55), -14);
final(fx, Q.I, 1);
// 4. vocea: curățată, apropiată, cu puțină sală
D.voce.forEach((r, i) => {
  const t = `${L}/v${i}.wav`,
    o = spawnSync('ffmpeg', [
      '-y',
      '-v',
      'error',
      '-i',
      `${VOCE}/${i}.wav`,
      '-af',
      'highpass=f=80,equalizer=f=240:t=q:w=1:g=-2,equalizer=f=3400:t=q:w=1.1:g=2.6,equalizer=f=9500:t=q:w=1:g=1.5,acompressor=threshold=-24dB:ratio=3.2:attack=5:release=90:makeup=3',
      '-ar',
      String(SR),
      '-ac',
      '2',
      t,
    ]);
  if (o.status) throw new Error(String(o.stderr));
  const b = citeste(t, 0, r.dur + 0.2);
  scara(b, db(-14 - rms(b)));
  vo.pune(r.t, b);
  vo.pune(r.t, sala(b, { timp: 0.5, ud: -21, uscat: -90 }), 0);
});
// cât vorbește, restul coboară
const n = vo.b.l.length,
  env = new Float32Array(n);
let e = 0;
for (let i = 0; i < n; i++) {
  const a = Math.max(Math.abs(vo.b.l[i]), Math.abs(vo.b.r[i]));
  e += (a - e) * (a > e ? 1 / (0.012 * SR) : 1 / (0.22 * SR));
  env[i] = cl(e / 0.06);
}
const tot = new Banda(T);
for (const c of ['l', 'r']) for (let i = 0; i < n; i++) tot.b[c][i] = mz.b[c][i] * db(-10.5 * env[i]) + fx.b[c][i] * db(-7 * env[i]) + vo.b[c][i];
const masca = (b) => {
  let s = 0,
    k = 0;
  for (let i = 0; i < n; i++) if (env[i] > 0.6) ((s += b.b.l[i] ** 2), k++);
  return 10 * Math.log10(s / k + 1e-12);
};
const rest = new Banda(T);
for (let i = 0; i < n; i++) rest.b.l[i] = tot.b.l[i] - vo.b.l[i];
console.log(
  'vocea peste restul:',
  (masca(vo) - masca(rest)).toFixed(1),
  'dB; tărie:',
  tot.scrie(iesire, { tinta: -14, iesire: 0.1 }).toFixed(1),
  'LUFS',
);
