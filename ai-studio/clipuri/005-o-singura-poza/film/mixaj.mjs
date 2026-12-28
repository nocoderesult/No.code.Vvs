// Sunetul filmului: melodia tăiată pe bătaie, iar peste ea sunete adevărate, puse exact pe ce se vede. Scoate două variante: cu melodia și doar cu efectele.
//   node mixaj.mjs MELODIE.mp3 FOLDER_SUNETE CU_MELODIE.wav DOAR_EFECTE.wav      (melodia și numerele sunetelor: SURSE.md)
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const [, , MEL, SFX, ies, iesFx] = process.argv,
  MOTOR = process.env.MOTOR ? 'file://' + path.resolve(process.env.MOTOR) + '/' : new URL('../../../skill/reclama/motor/', import.meta.url).href;
const { SR, Banda, varf, filtru, capete, lampa, lovitura, bum, marker, bloc, tasta, urcare, sala, semanta, final } = await import(
    MOTOR + 'sunet.mjs'
  ),
  { citeste } = await import(MOTOR + 'coloana.mjs');
// momentele din film.js
const TB = 0.48,
  b = (n) => TB * (n + 1),
  T1 = b(4),
  T2 = b(17),
  T3 = b(24),
  T4 = b(32),
  T5 = b(35.2),
  TR = b(36),
  TF = b(40),
  RUN = b(22.7),
  T = TF + 2.35,
  DROP = 15.36; // în melodie, aici intră bătaia
const S = {
  friptura: 123, foc: 1333, trosnet: 1330, flacara: 1327, aprinde: 1328, focScurt: 1345, focMoale: 1346, explozie: 1705,
  lovit: 1143, toba: 563, bas: 2299, epic: 2908, adanc: 1686, inima: 498, pumn: 2655, lemn: 2933, ciocan: 2182, umed: 754,
  crocant: 115, rontait: 2244, legume: 136, gelatina: 135, bula: 3000,
  aer: 1489, iute: 1490, sageata: 1491, mic: 166, tunel: 1486, aspira: 1465, cade: 2608, urca: 790,
  hartie: 2380, taie: 2384, pagina: 1104, foaie: 1105, aparat: 1438, taste: 2538, enter: 2533, clic: 2582, pop: 2364, bec: 2585, abur: 1458,
}; // prettier-ignore
const db = (v) => 10 ** (v / 20),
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
  },
  // citește cu viteză care se schimbă: rata(i) = câte mostre se consumă la pasul i
  trage = (s, n, rata) => {
    const o = { l: new Float32Array(n), r: new Float32Array(n) };
    let q = 0;
    for (let i = 0; i < n; i++) {
      const k = Math.floor(q);
      for (const c of ['l', 'r']) o[c][i] = (s[c][k] || 0) + ((s[c][k + 1] || 0) - (s[c][k] || 0)) * (q - k);
      q += rata(i / SR);
    }
    return o;
  };
semanta(5);
// un sunet din folder: de unde, cât, viteza (sub 1 = mai grav), filtre
const ia = (id, { de = 0, dur = 7, rata = 1, sus, jos, z = 0.05 } = {}) => {
  const f = [`${SFX}/${id}.wav`, `${SFX}/${id}.mp3`].find((q) => fs.existsSync(q));
  if (!f) throw new Error('Lipsește sunetul ' + id);
  let s = citeste(f, de, dur);
  if (rata !== 1) s = trage(s, Math.floor(s.l.length / rata), () => rata);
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
const pe = (t, nume, v, { la, bat, p = 0, ...o } = {}) => {
    const s = ia(S[nume], o),
      r0 = o.rata || 1,
      q = bat !== undefined ? atac(s, (bat - (o.de || 0)) / r0) : ((la ?? o.de ?? 0) - (o.de || 0)) / r0;
    fx.pune(t - q, varf(s, v), 0, p);
  },
  ef = (t, s, v, p = 0) => fx.pune(t, varf(s, v), 0, p);

// ---- fundalul: flăcările și carnea care sfârâie, atât cât se văd
const pat = (nume, de, P) => {
  const f = citeste(
      [`${SFX}/${S[nume]}.wav`, `${SFX}/${S[nume]}.mp3`].find((q) => fs.existsSync(q)),
      de,
      T,
    ),
    n = Math.round(T * SR),
    L = f.l.length,
    x = Math.round(0.4 * SR),
    pas = L - x,
    o = { l: new Float32Array(n), r: new Float32Array(n) };
  for (let a = 0; a < n; a += pas)
    for (let i = 0; i < L && a + i < n; i++) {
      const g = Math.sqrt(Math.min(1, a ? i / x : 1) * Math.min(1, (L - i) / x));
      for (const c of ['l', 'r']) o[c][a + i] += f[c][i] * g;
    }
  tare(o, [[0, -rms(o)]]);
  fx.pune(0, tare(o, P));
};
pat('foc', 0.3, [
  [0, -28], [b(0), -26], [T1, -31], [b(5), -46], [b(10), -46], [b(10.4), -24], [b(11.7), -24], [b(12), -30], [T2, -32], [T2 + 0.35, -75],
  [b(29) - 0.01, -75], [b(29) + 0.06, -23], [b(30.5), -27], [T4 - 0.1, -24], [T4, -27], [T5, -32], [b(39.3), -32], [TF - 0.02, -19], [TF + 0.5, -60], [T, -80],
]); // prettier-ignore
pat('friptura', 1, [
  [0, -34], [b(0), -31], [T1, -35], [b(5), -46], [b(6.2), -44], [b(6.5), -33], [b(8), -35], [b(8.4), -46], [b(10), -42], [b(10.45), -21], [b(11.7), -22], [b(12), -30],
  [T2, -33], [T2 + 0.35, -75], [T4 - 0.01, -75], [T4 + 0.05, -30], [T5, -37], [TF, -42], [TF + 0.3, -75], [T, -80],
]); // prettier-ignore

// ---- prăbușirea burgerului: aceeași de trei ori, tot mai tare
const cade = (t, k) => {
  ef(t, lovitura(0.7), -3 + k); // atacul, chiar pe bătaie
  ef(t, bum(1.7, 41), -7 + k);
  pe(t, 'lovit', -7 + k, { la: 0.52, de: 0.52, dur: 3, z: 1.5 });
  pe(t, 'toba', -8 + k, { bat: 0.16, de: 0.13, dur: 2, z: 1 });
  pe(t, 'explozie', -14 + k, { bat: 0.05, de: 0.03, dur: 2.2, z: 1.2 });
  pe(t, 'lemn', -7 + k, { bat: 0 });
  pe(t, 'umed', -13 + k, { bat: 0.02 });
  pe(t + 0.06, 'trosnet', -21, { de: 2.8, dur: 1.3, z: 0.9, sus: 1800 });
};
// ---- A: cade în foc
pe(0, 'flacara', -10, { de: 0.05, dur: 1.2, z: 0.6 });
pe(b(0), 'cade', -11, { la: 0.45 });
pe(b(0), 'urca', -15, { la: 2.53, de: 2.05 });
cade(b(0), 0);
// ---- B: sare în aer și coboară prin ingrediente
pe(T1 + 0.09, 'aer', -7, { la: 0.71 });
pe(T1 + 0.08, 'sageata', -11, { la: 0.29 });
[[4.98, 0], [6.42, -0.15], [8.42, 0.15], [10.42, 0]].forEach(([n, p], i) => {
  pe(b(n), 'bas', -9, { bat: 0.06, p });
  if (i) {
    pe(b(n - 0.2), 'iute', -14, { la: 0.72, p: i % 2 ? 0.3 : -0.3 });
    pe(b(n - 0.2), 'mic', -12, { la: 0.33 });
  }
}); // prettier-ignore
pe(b(5.05), 'trosnet', -20, { de: 4.4, dur: 0.9, z: 0.6, sus: 2600 });
pe(b(6.55), 'crocant', -7, { bat: 0.1, dur: 0.9, z: 0.3 });
pe(b(8.5), 'gelatina', -12, { bat: 0.06, dur: 1.2, rata: 0.85, z: 0.5 });
pe(b(8.5), 'bula', -13, { bat: 0.01, rata: 0.75 });
pe(b(10.45), 'aprinde', -7, { la: 0.93, de: 0.4, dur: 2.2, z: 1 });
pe(b(11.9), 'sageata', -9, { la: 0.29 });
// ---- C: straturile cad la loc, pe bătaie
pe(b(12), 'pumn', -8, { bat: 0.04 });
pe(b(12), 'inima', -10, { bat: 0.07 });
pe(b(12), 'umed', -14, { bat: 0.02 });
pe(b(12.75), 'pumn', -11, { bat: 0.04, rata: 1.2, p: -0.2 });
pe(b(12.75), 'legume', -12, { bat: 0.87, de: 0.8, dur: 0.4, p: -0.2 });
pe(b(13.4), 'pumn', -11, { bat: 0.04, rata: 1.35, p: 0.2 });
pe(b(13.4), 'rontait', -12, { la: 0.28, de: 0.12, dur: 0.45, p: 0.2 });
pe(b(14), 'cade', -11, { la: 0.45 });
cade(b(14), 0.5);
// ---- D: totul se oprește: aparatul foto, poza, întoarcerea ei
pe(T2 + 0.12, 'focMoale', -13, { la: 1.06, de: 0.6, dur: 2, z: 1 });
pe(b(17.6), 'aparat', -7, { bat: 0.12 });
pe(b(18.2), 'ciocan', -13, { bat: 0.05, rata: 0.8 });
pe(9.45, 'taie', -12, { la: 0.1, p: 0.35 });
pe(9.62, 'hartie', -14, { la: 0.42 });
pe(9.8, 'pagina', -11, { bat: 0.14, p: -0.35 });
// ---- E: scrie, apasă RUN, liniile decupează
pe(b(20.2), 'taste', -11, { de: 0.55, dur: 0.95 });
pe(b(22), 'pop', -16, { bat: 0, p: 0.3 });
pe(RUN, 'enter', -4, { rata: 0.9, bat: 0 });
ef(RUN, tasta(), -10);
ef(RUN, bloc(120), -8);
[0, 1, 2, 3].forEach((i) => pe(RUN + 0.07 + i * 0.1, 'taie', -14, { la: 0.1, rata: 1 + 0.16 * i, p: i % 2 ? 0.4 : -0.4 }));
ef(T3 - 0.56, urcare(0.56), -14);
pe(T3, 'aspira', -11, { la: 1.57, de: 1.0 });
pe(T3, 'urca', -13, { la: 2.53, de: 1.9 });
// ---- F: poza se desface în straturi
ef(T3, lovitura(0.6), -5);
pe(T3, 'adanc', -5, { bat: 0.01, dur: 2.4, z: 1.4 });
pe(T3, 'lovit', -9, { la: 0.52, de: 0.52, dur: 3, z: 1.5 });
pe(T3, 'bas', -6, { bat: 0.06 });
pe(T3 + 0.05, 'foaie', -12, { la: 0.32, rata: 0.85 });
pe(T3 + 0.12, 'tunel', -13, { la: 0.62, dur: 3, z: 1.6 });
[0, 1, 2, 3, 4].forEach((i) => pe(b(24.55) + i * 0.07 + 0.05, 'clic', -18, { bat: 0, rata: 1 + 0.09 * i, p: i % 2 ? -0.5 : 0.5 }));
// ---- G: lumină, foc, fum
pe(b(28), 'bec', -7, { bat: 0 });
ef(b(28), lampa(), -9);
pe(b(28), 'inima', -8, { bat: 0.07 });
pe(b(29), 'flacara', -5, { bat: 0.06, de: 0.05, dur: 1.7, z: 0.9 });
pe(b(29), 'explozie', -8, { bat: 0.05, de: 0.03, dur: 2, z: 1.2 });
pe(b(29), 'bas', -7, { bat: 0.06 });
pe(b(30) + 0.06, 'abur', -8, { la: 0.6, dur: 1.5, z: 0.6 });
pe(b(30), 'inima', -10, { bat: 0.07 });
pe(T4, 'aspira', -8, { la: 1.57 });
pe(T4, 'urca', -10, { la: 2.53, de: 1.55 });
// ---- H: se adună
pe(T4, 'epic', -9, { la: 0.42, de: 0.42, dur: 3, z: 1.6 });
cade(T4, 1.5);
// ---- I: comentează RUN
pe(TR - 0.05, 'iute', -13, { la: 0.72 });
ef(TR, lovitura(0.55), -6);
pe(TR, 'bas', -6, { bat: 0.06 });
pe(TR, 'ciocan', -12, { bat: 0.05, rata: 0.7 });
ef(TR + 0.25, marker(0.55), -10);
// ---- J: focul umple cadrul și se stinge peste semnul S&T
pe(TF - 0.03, 'focScurt', -5, { la: 0.68 });
pe(TF, 'adanc', -9, { bat: 0.01, dur: 2, z: 1.4 });
final(fx, TF - 0.5, -3); // aurul se aprinde pe b(41)

// ---- melodia
const mz = new Banda(T),
  bucata = (t0, sursa, d, { a = 0.003, z = 0.006 } = {}) => mz.pune(t0, capete(citeste(MEL, sursa, d), a, z));
bucata(0, DROP - TB, T2, { a: 0.02 }); // intrarea, apoi 17 bătăi
// se oprește ca o casetă
mz.pune(T2, capete(taie(trage(citeste(MEL, DROP - TB + T2, 0.6), Math.round(0.5 * SR), (t) => Math.max(0, 1 - t / 0.5) ** 1.3), [[0, 9000], [0.5, 500]]), 0.001, 0.12)); // prettier-ignore
// cât se vede doar poza: începutul liniștit al melodiei, care duce firesc în a doua intrare
mz.pune(8.95, tare(capete(citeste(MEL, DROP - (T3 - 8.95), T3 - 8.95), 0.5, 0.004), [[0, 17], [2.2, 17], [3.05, 15]])); // prettier-ignore
// a doua intrare: lovește, apoi se înfundă cât poza e desfăcută și se deschide odată cu lumina și cu focul
mz.pune(T3, capete(taie(citeste(MEL, DROP, 7 * TB), [[0, 16000], [0.45, 16000], [0.8, 650], [b(28) - T3 - 0.02, 420], [b(28) - T3, 2600], [b(29) - T3 - 0.02, 3000], [b(29) - T3, 17000]]), 0.002, 0.03)); // prettier-ignore
bucata(T4, DROP + 16 * TB, 8 * TB, { z: 0.02 });
mz.pune(TF - 0.6, sala(capete(citeste(MEL, DROP + 24 * TB - 0.6, 0.6), 0.25, 0.01), { timp: 2.1, ud: -9, uscat: -90 }), 0);

// ---- împreună: înaintea fiecărei lovituri mari e o clipă de liniște, iar efectele fac loc prin melodie
const GOL = [b(0), b(14), T3, T4, TR].flatMap((t) => [[t - 0.09, 0], [t - 0.06, -26], [t - 0.004, -26], [t - 0.001, 0]]); // prettier-ignore
tare(fx.b, GOL);
tare(mz.b, GOL);
const tot = new Banda(T),
  FX = db(+(process.env.FX ?? 2)),
  MZ = db(+(process.env.MZ ?? 0));
let env = 0;
for (let i = 0; i < tot.b.l.length; i++) {
  const a = Math.max(Math.abs(fx.b.l[i]), Math.abs(fx.b.r[i]));
  env += (a - env) * (a > env ? 1 / (0.004 * SR) : 1 / (0.13 * SR));
  const jos = db(-5 * Math.min(1, Math.max(0, (env - 0.1) / 0.35)));
  for (const c of ['l', 'r']) {
    fx.b[c][i] *= FX;
    tot.b[c][i] = mz.b[c][i] * jos * MZ + fx.b[c][i];
  }
}
const lufs = (B) => {
  const F = new Float32Array(B.l.length * 2);
  for (let i = 0; i < B.l.length; i++) ((F[2 * i] = B.l[i]), (F[2 * i + 1] = B.r[i]));
  const q = spawnSync(
    'ffmpeg',
    ['-nostats', '-hide_banner', '-f', 'f32le', '-ar', String(SR), '-ac', '2', '-i', '-', '-af', 'ebur128', '-f', 'null', '-'],
    {
      input: Buffer.from(F.buffer),
      maxBuffer: 1 << 26,
    },
  );
  return +[...q.stderr.toString().matchAll(/I:\s+(-?[\d.]+) LUFS/g)].at(-1)[1];
};
// un limitator fin peste tot: fără el, codarea AAC urcă loviturile cu până la 3 dB
const neted = (f) => {
  const x = f + '.brut.wav';
  fs.renameSync(f, x);
  const q = spawnSync('ffmpeg', [
    '-y',
    '-v',
    'error',
    '-i',
    x,
    '-af',
    'aresample=192000,alimiter=limit=0.72:attack=2:release=50:level=disabled,aresample=48000',
    '-c:a',
    'pcm_s24le',
    f,
  ]);
  if (q.status) throw new Error('ffmpeg: ' + q.stderr);
  fs.unlinkSync(x);
};
const a = lufs(tot.b),
  f = lufs(fx.b);
console.log('melodia', lufs(mz.b), 'efectele', f, 'împreună', a);
console.log('cu melodia:', tot.scrie(ies, { tinta: -14, varf: -2.7, iesire: 0.25 }).toFixed(1), 'LUFS');
neted(ies);
// doar efectele: la fel de tari ca în varianta întreagă, ca melodia pusă din Instagram să stea la locul ei
if (iesFx) {
  console.log('doar efectele:', fx.scrie(iesFx, { tinta: f - 14 - a, varf: -2.7, iesire: 0.25 }).toFixed(1), 'LUFS');
  neted(iesFx);
}
