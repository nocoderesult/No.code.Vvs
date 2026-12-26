// Tema S&T: muzica folosită când nu ai o melodie. Făcută toată din calcule, în re minor, deci fără drepturi de autor de plătit.
import { SR, mono, filtru, capete, aduna, sala, semanta } from './sunet.mjs';
const TAU = Math.PI * 2,
  cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
let s0 = 3;
const zar = () => (s0 = (s0 * 1664525 + 1013904223) >>> 0) / 4294967296,
  zg = () => zar() * 2 - 1,
  nota = (m) => 440 * 2 ** ((m - 69) / 12);
const ACORD = [
    [50, 57, 60, 64, 65],
    [50, 57, 60, 65, 69],
    [46, 53, 57, 62, 65],
    [48, 55, 59, 62, 67],
  ],
  BAS = [38, 38, 34, 36],
  PASI = [2, 3, 6, 10, 11, 14],
  ARP = [0, 2, 4, 1, 3, 2, 4, 3, 0, 3, 4, 2, 1, 4, 3, 2];
const fier = (f) => 2 * (f - Math.floor(f + 0.5));
export function tema(dur, B) {
  semanta(23);
  s0 = 3;
  const n = Math.ceil((dur + 0.3) * SR),
    l = new Float32Array(n),
    r = new Float32Array(n),
    D = { l: new Float32Array(n), r: new Float32Array(n) },
    bat = Math.ceil(dur / B) + 1;
  const pune = (o, s, t, g, p = 0) => {
      const k = Math.round(t * SR);
      for (let i = Math.max(0, -k); i < s.l.length && i + k < n; i++) {
        o.l[i + k] += s.l[i] * g * Math.min(1, 1 - p);
        o.r[i + k] += s.r[i] * g * Math.min(1, 1 + p);
      }
    },
    M = { l, r };
  // toba mare, palma, fusul
  const toba = capete(
    mono(
      0.4,
      (t) =>
        Math.tanh(1.7 * Math.sin(TAU * (47 * t + (108 / 36) * (1 - Math.exp(-t * 36)) + 1.5 * (1 - Math.exp(-t * 190)))) * Math.exp(-t * 7.2)) +
        zg() * 0.22 * Math.exp(-t * 420),
    ),
    0.0006,
    0.05,
  );
  const palma = sala(
    capete(
      filtru(
        filtru(
          mono(
            0.22,
            (t) =>
              zg() *
              ((t < 0.01 ? Math.exp(-t * 260) : 0) +
                (t >= 0.01 && t < 0.021 ? Math.exp(-(t - 0.01) * 260) : 0) +
                (t >= 0.021 ? Math.exp(-(t - 0.021) * 27) : 0)),
          ),
          'banda',
          1500,
          0.9,
        ),
        'sus',
        700,
      ),
      0.0005,
      0.03,
    ),
    { timp: 0.9, ud: -13, moale: 0.3 },
  );
  const fus = (d, v) =>
      capete(
        filtru(
          mono(d, (t) => zg() * Math.exp(-t * v)),
          'sus',
          7600,
          0.8,
        ),
        0.0006,
        0.012,
      ),
    inchis = [0, 1, 2].map(() => fus(0.06, 70)),
    deschis = fus(0.19, 17);
  for (let b = 0; b < bat; b++) {
    pune(M, toba, b * B, 0.6);
    if (b % 2) pune(M, palma, b * B, 0.46);
    for (let q = 0; q < 4; q++) {
      const v = [0.055, 0.035, 0, 0.042][q];
      if (v) pune(D, inchis[(b * 3 + q) % 3], (b + q / 4 + (q % 2 ? 0.012 : 0)) * B, v * (0.8 + zar() * 0.4), q % 2 ? 0.25 : -0.2);
    }
    pune(D, deschis, (b + 0.5) * B, 0.115, 0.1);
  }
  // basul: între tobe
  for (let m = 0; m * 4 < bat; m++) {
    const f = nota(BAS[m % 4]);
    for (const p of PASI) {
      const d = B * (p % 4 === 3 ? 0.22 : 0.42),
        s = filtru(
          mono(d + 0.03, (t) => {
            const e = cl(t / 0.006) * cl((d + 0.02 - t) / 0.03);
            return e * (Math.sin(TAU * f * t) * 0.85 + fier(f * t) * 0.62 + Math.sin(TAU * 2 * f * t) * 0.34);
          }),
          'jos',
          (t) => 320 + 1300 * Math.exp(-t * 15),
          1.1,
        );
      pune(D, s, (m * 4 + p / 4) * B, 0.25);
    }
  }
  // fundalul de acorduri și notele rupte, cu ecou
  const P = { l: new Float32Array(n), r: new Float32Array(n) },
    N = { l: new Float32Array(n), r: new Float32Array(n) };
  for (let i = 0; i < n; i++) {
    const t = i / SR,
      m = Math.floor(t / (4 * B)),
      u = t - m * 4 * B,
      A = ACORD[m % 4],
      e = cl(u / 0.05) * cl((4 * B - u) / 0.05);
    let a = 0,
      b = 0;
    for (let v = 0; v < 5; v++) {
      const f = nota(A[v]);
      a += fier(f * 1.0035 * t + v * 0.13) + 0.6 * fier(f * 0.9982 * t + v * 0.37);
      b += fier(f * 0.9965 * t + v * 0.61) + 0.6 * fier(f * 1.0021 * t + v * 0.83);
    }
    P.l[i] = a * e * 0.1;
    P.r[i] = b * e * 0.1;
  }
  filtru(P, 'jos', (t) => 1050 + 560 * Math.sin((TAU * t) / (16 * B) - 1.2), 0.7);
  filtru(P, 'sus', 190, 0.7);
  for (let k = 0; k < bat * 4; k++) {
    if (k % 16 === 7 || k % 16 === 13) continue;
    const A = ACORD[Math.floor(k / 16) % 4],
      f = nota(A[ARP[k % 16]] + 12),
      v = [1, 0.55, 0.8, 0.6][k % 4],
      s = filtru(
        mono(0.34, (t) => (fier(f * t) * 0.5 + Math.sin(TAU * f * t) * 0.6) * Math.exp(-t * 11) * cl(t / 0.003)),
        'jos',
        (t) => 500 + 3600 * Math.exp(-t * 20),
        1.2,
      );
    pune(N, s, (k * B) / 4, 0.16 * v, k % 2 ? 0.35 : -0.35);
  }
  const ec = Math.round(0.75 * B * SR);
  for (let i = ec; i < n; i++) {
    N.l[i] += N.r[i - ec] * 0.4;
    N.r[i] += N.l[i - ec] * 0.36;
  }
  const NS = sala(N, { timp: 1.6, coada: 0.01, ud: -10, moale: 0.4 });
  for (let i = 0; i < n; i++) {
    D.l[i] += P.l[i] * 0.62 + NS.l[i] * 1.2;
    D.r[i] += P.r[i] * 0.62 + NS.r[i] * 1.2;
  }
  // tot ce nu e tobă se dă la o parte când bate toba
  for (let i = 0; i < n; i++) {
    const g = 1 - 0.72 * Math.exp(-((i / SR) % B) * 8.5) * cl(((i / SR) % B) / 0.004);
    l[i] = Math.tanh((l[i] + D.l[i] * g) * 0.8);
    r[i] = Math.tanh((r[i] + D.r[i] * g) * 0.8);
  }
  return M;
}
