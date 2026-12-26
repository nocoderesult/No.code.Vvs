// Sunetul filmului: melodia, iar peste ea sunete adevărate, puse exact pe ce se vede. Scoate două variante: cu melodia și doar cu efectele.
//   node mixaj.mjs MELODIE.wav FOLDER_SUNETE CU_MELODIE.wav DOAR_EFECTE.wav      (numerele sunetelor sunt cele din SURSE.md)
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const [, , MEL, SFX, ies, iesFx] = process.argv,
  MOTOR = process.env.MOTOR ? 'file://' + path.resolve(process.env.MOTOR) + '/' : new URL('../../../skill/reclama/motor/', import.meta.url).href;
const { SR, Banda, varf, filtru, capete, lampa, bum, lovitura, sclipire, suflu, marker, bloc, clic, tasta, sala, semanta, final } = await import(
    MOTOR + 'sunet.mjs'
  ),
  { citeste } = await import(MOTOR + 'coloana.mjs');
const T = 20.3,
  b = (n) => 0.01 + n * 0.38936,
  db = (v) => 10 ** (v / 20),
  fx = new Banda(T),
  lin = (P, t) => {
    if (t <= P[0][0]) return P[0][1];
    for (let i = 1; i < P.length; i++)
      if (t < P[i][0]) {
        const [a, x] = P[i - 1],
          [c, y] = P[i];
        return x + ((y - x) * (t - a)) / (c - a || 1);
      }
    return P.at(-1)[1];
  },
  taie = (B, P, tip = 'jos') => {
    let k = 0,
      f = 1000;
    const L = P.map(([a, c]) => [a, Math.log(c)]);
    return filtru(B, tip, (t) => (k++ % 32 ? f : (f = Math.exp(lin(L, t)))), 0.75);
  },
  tare = (B, P) => {
    for (let i = 0; i < B.l.length; i++) {
      const g = db(lin(P, i / SR));
      B.l[i] *= g;
      B.r[i] *= g;
    }
    return B;
  },
  rms = (B) => {
    let e = 0;
    for (let i = 0; i < B.l.length; i++) e += B.l[i] ** 2 + B.r[i] ** 2;
    return 10 * Math.log10(e / (2 * B.l.length) + 1e-12);
  };
semanta(4);
// un sunet din folder: de unde, cât, viteza (sub 1 = mai grav), filtre
const ia = (id, { de = 0, dur = 7, rata = 1, sus, jos, z = 0.05 } = {}) => {
  const f = [`${SFX}/${id}.wav`, `${SFX}/${id}.mp3`].find((q) => fs.existsSync(q));
  if (!f) throw new Error('Lipsește sunetul ' + id);
  let s = citeste(f, de, dur);
  if (rata !== 1) {
    const n = Math.floor(s.l.length / rata),
      r = { l: new Float32Array(n), r: new Float32Array(n) };
    for (const c of ['l', 'r'])
      for (let i = 0; i < n; i++) {
        const q = i * rata,
          k = Math.floor(q);
        r[c][i] = s[c][k] + ((s[c][k + 1] || 0) - s[c][k]) * (q - k);
      }
    s = r;
  }
  if (sus) s = taie(s, [[0, sus]], 'sus');
  if (jos) s = taie(s, [[0, jos]]);
  return capete(s, 0.002, z);
};
// clipa în care un sunet scurt chiar lovește: unde crește cel mai repede, cel mult la 80 ms de „bat”
const atac = (s, bat) => {
  const h = 96,
    e = (k) => {
      let m = 1e-4;
      for (let i = Math.max(0, k * h); i < Math.min(s.l.length, (k + 1) * h); i++) m = Math.max(m, Math.abs(s.l[i]), Math.abs(s.r[i]));
      return m;
    },
    k0 = Math.round((bat * SR) / h),
    d = Math.round((0.08 * SR) / h);
  let best = [0, Math.max(0, k0)];
  for (let k = Math.max(0, k0 - d); k <= k0 + d; k++) {
    const q = Math.max(e(k), e(k + 1)) - Math.max(k ? e(k - 1) : 0, k > 1 ? e(k - 2) : 0);
    if (q > best[0]) best = [q, k];
  }
  return (best[1] * h) / SR;
};
// îl pune astfel încât clipa lui să cadă exact la t: „la” = vârful unui șuierat, „bat” = lovitura unui sunet scurt (în secunde din fișier)
const pe = (t, id, v, { la, bat, p = 0, ...o } = {}) => {
    const s = ia(id, o),
      r0 = o.rata || 1,
      q = bat !== undefined ? atac(s, (bat - (o.de || 0)) / r0) : ((la ?? o.de ?? 0) - (o.de || 0)) / r0;
    fx.pune(t - q, varf(s, v), 0, p);
  },
  ef = (t, s, v, p = 0) => fx.pune(t, varf(s, v), 0, p);

// ---- ploaia: pe geam în intro, îngheață odată cu imaginea, revine încet când scrie markerul
const pl = citeste(`${SFX}/1248.wav`, 1, T),
  p2 = citeste(`${SFX}/2393.wav`, 0, 14.9);
for (let i = 0; i < pl.l.length; i++) for (const c of ['l', 'r']) pl[c][i] += 0.5 * p2[c][i % p2.l.length];
tare(pl, [[0, -rms(pl)]]);
taie(pl, [
  [0, 9000],
  [b(14) + 0.02, 9000],
  [b(14) + 0.42, 160],
  [b(17), 160],
  [b(17) + 0.1, 7000],
  [b(33), 7000],
  [b(33) + 0.2, 1300],
  [b(38) - 0.1, 1300],
  [b(38), 9000],
  [T, 5000],
]);
tare(pl, [
  [0, -30],
  [0.05, -20],
  [b(6), -21],
  [b(6) + 0.1, -36],
  [b(13.7), -36],
  [b(14) + 0.02, -17],
  [b(14) + 0.22, -17],
  [b(14) + 0.46, -70],
  [b(17), -70],
  [b(17) + 0.1, -40],
  [b(33), -40],
  [b(33) + 0.25, -21],
  [b(38) - 0.05, -22],
  [b(38) + 0.1, -37],
  [b(46), -38],
  [b(46) + 0.4, -33],
  [T - 0.9, -36],
  [T, -70],
]);
fx.pune(0, pl);

// ---- A: mașina în beznă, markerul scrie, demarorul învârte
// tunetul: unul mare chiar pe primul cadru, apoi câte unul la fulgerele de pe bătăile 2 și 4
pe(0, 1278, -7, { bat: 0, dur: 2.2, z: 1.9 });
pe(b(2), 1704, -15, { bat: 0.2, dur: 1.5, z: 1.1, p: 0.3 });
pe(b(4), 1279, -17, { bat: 0.85, de: 0.6, dur: 1.0, z: 0.6, p: -0.3 });
pe(0.02, 3195, -15, { de: 0.05, p: -0.15 });
pe(0.92, 2376, -15, { de: 0, p: 0.15 });
pe(1.957, 2585, -13, { p: 0.2 });
pe(b(6), 1535, -9, { bat: 1.1, de: 0.08, dur: 3.1, z: 1.1 }); // motorul prinde pe drop
pe(b(6), 790, -15, { la: 2.53 });
// ---- B: farurile
pe(b(6), 1143, -4, { bat: 0.55 });
pe(b(6), 498, -5, { bat: 0.07 });
pe(b(6), 1687, -13, { dur: 2.6, z: 1.2 });
ef(b(6), lampa(), -13);
pe(b(6) + 0.05, 1311, -17, { bat: 0.38, p: 0.2 });
pe(b(7), 833, -13, { bat: 0.12, rata: 0.72, p: 0.15 });
pe(b(7), 2299, -12, { bat: 0.08 });
pe(b(8), 833, -11, { bat: 0.12, rata: 0.56, p: -0.1 });
pe(b(8), 498, -9, { bat: 0.07 });
pe(b(9), 2299, -14, { bat: 0.08 });
pe(b(10), 1491, -8, { la: 0.28 });
// ---- C: mesajul, monitoarele, Enter
pe(4.05, 2538, -13, { de: 0.55, dur: 1.45 });
[11, 12, 13, 14].forEach((n, i) => {
  pe(b(n), 2582, -14 + i, { rata: 0.9 + 0.08 * i, p: -0.5 + 0.33 * i, bat: 0 });
  ef(b(n), bloc(84 + 10 * i), -13, -0.4 + 0.27 * i);
});
pe(b(16), 2533, -5, { rata: 0.9, bat: 0 });
ef(b(16), tasta(), -11);
ef(b(16), bloc(120), -9);
pe(b(16.6), 1489, -11, { la: 0.71 });
pe(b(17), 1492, -11, { la: 1.08 });
pe(b(17), 790, -15, { la: 2.53, de: 1.5 });
// ---- D: trecem prin cadre, filmarea e tăiată, bucățile se lipesc
pe(b(17), 498, -9, { bat: 0.07 });
[17.5, 18.5, 19.5].forEach((n, i) => {
  pe(b(n), 1491, -10, { la: 0.28, rata: 0.9 + i * 0.1, p: i % 2 ? 0.35 : -0.35 });
  pe(b(n), 1438, -16, { bat: 0.12, p: i % 2 ? -0.3 : 0.3 });
});
ef(b(19.5), bum(1.3, 42), -9);
pe(b(19.5), 833, -13, { bat: 0.12, rata: 0.5 });
[20, 20.5, 21, 21.5].forEach((n, i) => {
  pe(b(n), 1476, -15, { la: 0.22, p: i % 2 ? 0.4 : -0.4 });
  pe(b(n), 2160, -10 + 0.7 * i, { bat: 0.03, rata: 0.94 + 0.07 * i, p: i % 2 ? 0.25 : -0.25 });
});
pe(b(22), 1489, -10, { la: 0.71, rata: 1.2 });
pe(b(22), 2299, -8, { bat: 0.08 });
[22.5, 23, 23.5, 24].forEach((n, i) => {
  pe(b(n), 498, -11 + i, { bat: 0.07, rata: 1 + 0.06 * i });
  pe(b(n), 2858, -15, { bat: 0.23, p: i % 2 ? 0.3 : -0.3 });
});
ef(b(23) + 0.01, marker(0.11), -15, 0.3);
ef(b(23) + 0.14, marker(0.11), -15, 0.3);
pe(b(24.55), 1311, -14, { bat: 0.38, p: 0.3 });
pe(b(25), 1492, -10, { la: 1.08 });
// ---- E: reclama; aparatul foto pe fiecare tăietură
ef(b(25), lovitura(0.7), -6);
pe(b(25), 498, -8, { bat: 0.07 });
[25, 25.5, 26.5, 27.5, 28, 29, 30].forEach((n, i) => {
  pe(b(n), [1133, 1438, 1430][i % 3], -13, { bat: [0.19, 0.12, 0.14][i % 3], p: i % 2 ? 0.35 : -0.35 });
  if (i) ef(b(n), bloc(96 + 7 * i), -13);
});
ef(b(25) + 0.02, sclipire(0.45), -17, 0.2);
ef(b(30) - 0.03, suflu(0.95, 2600, 180, 0.3), -10);
ef(b(30) + 0.02, bum(1.7, 38), -8);
pe(b(30.5), 833, -14, { bat: 0.12, rata: 0.8 });
ef(b(30.5), sclipire(0.5), -17, 0.2);
// ---- F: ecranul se stinge, scrie markerul
pe(b(33), 2582, -11, { rata: 1.25, bat: 0 });
ef(b(33), suflu(0.34, 4200, 130, 0.15), -13);
pe(b(33.5), 3195, -10, { la: 0.15, p: -0.1, rata: 1.3 });
pe(b(38), 790, -11, { la: 2.53, de: 1.1 });
// ---- G: farurile din nou, RUN, cercul roșu
pe(b(38), 1143, -4, { bat: 0.55 });
pe(b(38), 498, -5, { bat: 0.07 });
pe(b(38), 1687, -13, { dur: 2.6, z: 1.2 });
pe(b(38), 1535, -11, { bat: 2.86, de: 2.3, dur: 3.2, z: 1.4 });
ef(b(38), lampa(), -13);
pe(b(38), 833, -12, { bat: 0.12, rata: 0.56 });
pe(b(39), 2376, -11, { rata: 1.2, dur: 0.72 });
pe(b(41), 2579, -14, { bat: 0.06 });
pe(b(41), 2299, -13, { bat: 0.08 });
pe(b(43.5), 1180, -19, { bat: 0.38 });
// ---- H: monograma
pe(b(46), 1492, -14, { la: 1.08 });
final(fx, b(46), -4);

// ---- melodia: întreagă, doar cât scrie markerul se aude ca din altă cameră; la sfârșit se stinge în sală
const m = citeste(MEL, 0, T),
  D = m.l.length / SR,
  inf = { l: Float32Array.from(m.l), r: Float32Array.from(m.r) };
taie(inf, [
  [0, 420],
  [b(35.5), 420],
  [b(37.4), 1500],
  [b(37.9), 620],
  [T, 620],
]);
for (let i = 0; i < m.l.length; i++) {
  const t = i / SR,
    k = lin(
      [
        [b(33), 0],
        [b(33) + 0.05, 1],
        [b(38) - 0.012, 1],
        [b(38), 0],
      ],
      t,
    );
  for (const c of ['l', 'r']) m[c][i] = m[c][i] * (1 - k) + inf[c][i] * k * 1.12;
}
const mz = new Banda(T);
mz.pune(0, capete(m, 0.001, 0.05));
const co = citeste(MEL, D - 0.75, 0.75);
mz.pune(D - 0.75, sala(capete(co, 0.2, 0.01), { timp: 2.2, ud: -9, uscat: -90 }), 0);
const tot = new Banda(T),
  FX = db(4);
let env = 0;
for (let i = 0; i < tot.b.l.length; i++) {
  const a = Math.max(Math.abs(fx.b.l[i]), Math.abs(fx.b.r[i]));
  env += (a - env) * (a > env ? 1 / (0.004 * SR) : 1 / (0.13 * SR));
  const jos = db(-5 * Math.min(1, Math.max(0, (env - 0.1) / 0.35)));
  for (const c of ['l', 'r']) {
    fx.b[c][i] *= FX;
    tot.b[c][i] = mz.b[c][i] * jos + fx.b[c][i];
  }
}
const lufs = (B) => {
  const F = new Float32Array(B.l.length * 2);
  for (let i = 0; i < B.l.length; i++) ((F[2 * i] = B.l[i]), (F[2 * i + 1] = B.r[i]));
  const q = spawnSync(
    'ffmpeg',
    ['-nostats', '-hide_banner', '-f', 'f32le', '-ar', String(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
    { input: Buffer.from(F.buffer), maxBuffer: 1 << 26 },
  );
  return +[...q.stderr.toString().matchAll(/I:\s+(-?[\d.]+) LUFS/g)].at(-1)[1];
};
const a = lufs(tot.b),
  f = lufs(fx.b);
console.log('melodia', lufs(mz.b), 'efectele', f, 'împreună', a);
console.log('cu melodia:', tot.scrie(ies, { tinta: -14, iesire: 0.25 }).toFixed(1), 'LUFS');
// doar efectele: la fel de tari ca în varianta întreagă, ca melodia pusă din Instagram să stea la locul ei
if (iesFx) console.log('doar efectele:', fx.scrie(iesFx, { tinta: f - 14 - a, iesire: 0.25 }).toFixed(1), 'LUFS');
