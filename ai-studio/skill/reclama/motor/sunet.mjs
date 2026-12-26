// Sunetul S&T: totul e făcut aici, din calcule. Fără fișiere luate de undeva, deci fără drepturi de autor.
import { spawnSync } from 'node:child_process';
import { ffmpeg } from './unelte.mjs';
export const SR = 48000;
const TAU = Math.PI * 2,
  cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)),
  db = (v) => 10 ** (v / 20);
let sam = 7;
const zar = () => {
    sam = (sam * 1664525 + 1013904223) >>> 0;
    return sam / 4294967296;
  },
  zg = () => zar() * 2 - 1;
export const semanta = (n) => {
  sam = n;
};
const gol = (d) => ({ l: new Float32Array(Math.round(d * SR)), r: new Float32Array(Math.round(d * SR)) });
export const mono = (d, f) => {
  const b = gol(d);
  for (let i = 0; i < b.l.length; i++) b.l[i] = b.r[i] = f(i / SR, i);
  return b;
};
export const capete = (b, a = 0.002, z = 0.02) => {
  const n = b.l.length,
    na = a * SR,
    nz = z * SR;
  for (let i = 0; i < n; i++) {
    const g = cl(i / na) * cl((n - i) / nz);
    b.l[i] *= g;
    b.r[i] *= g;
  }
  return b;
};
// filtru cu frecvență care se poate mișca: tip 'jos' | 'sus' | 'banda'
export const filtru = (b, tip, f, q = 0.8) => {
  const F = typeof f === 'function' ? f : () => f;
  for (const c of [b.l, b.r]) {
    let s1 = 0,
      s2 = 0;
    for (let i = 0; i < c.length; i++) {
      const g = Math.tan(Math.PI * Math.min(0.45, F(i / SR) / SR)),
        k = 1 / q,
        a1 = 1 / (1 + g * (g + k)),
        v3 = c[i] - s2,
        v1 = a1 * s1 + a1 * g * v3,
        v2 = s2 + g * v1;
      s1 = 2 * v1 - s1;
      s2 = 2 * v2 - s2;
      c[i] = tip === 'jos' ? v2 : tip === 'banda' ? v1 * k : c[i] - k * v1 - v2;
    }
  }
  return b;
};
export const aduna = (...L) => {
  const n = Math.max(...L.map(([b, t = 0]) => b.l.length + Math.round(t * SR))),
    o = { l: new Float32Array(n), r: new Float32Array(n) };
  for (const [b, t = 0, v = 0, p = 0] of L) {
    const k = Math.round(t * SR),
      g = db(v);
    for (let i = 0; i < b.l.length; i++) {
      o.l[i + k] += b.l[i] * g * Math.min(1, 1 - p);
      o.r[i + k] += b.r[i] * g * Math.min(1, 1 + p);
    }
  }
  return o;
};
export const varf = (b, v = -6) => {
  let m = 1e-9;
  for (const c of [b.l, b.r]) for (const x of c) m = Math.max(m, Math.abs(x));
  const g = db(v) / m;
  for (const c of [b.l, b.r]) for (let i = 0; i < c.length; i++) c[i] *= g;
  return b;
};
// sală: 8 linii de întârziere care se hrănesc una pe alta
export const sala = (b, { timp = 1.8, coada = timp, ud = -12, uscat = 0, moale = 0.35, mare = 1 } = {}) => {
  const n = b.l.length + Math.round(coada * SR),
    o = { l: new Float32Array(n), r: new Float32Array(n) },
    D = [29.7, 37.1, 41.1, 43.7, 53.3, 61.7, 67.9, 79.3].map((m) => Math.round((m * mare * SR) / 1000)),
    L = D.map((d) => new Float32Array(d)),
    P = D.map(() => 0),
    G = D.map((d) => 10 ** ((-3 * d) / SR / timp)),
    S = new Float32Array(8),
    A = [
      [225, 0],
      [556, 0],
      [441, 0],
      [341, 0],
    ].map(([d]) => [new Float32Array(d), 0]),
    B = [
      [241, 0],
      [579, 0],
      [463, 0],
      [361, 0],
    ].map(([d]) => [new Float32Array(d), 0]),
    gu = db(ud),
    gd = db(uscat);
  const dif = (x, Q) => {
    for (const q of Q) {
      const y = q[0][q[1]],
        v = x - 0.6 * y;
      q[0][q[1]] = v;
      q[1] = (q[1] + 1) % q[0].length;
      x = y + 0.6 * v;
    }
    return x;
  };
  for (let i = 0; i < n; i++) {
    const a = i < b.l.length ? b.l[i] : 0,
      c = i < b.r.length ? b.r[i] : 0,
      il = dif(a, A),
      ir = dif(c, B),
      v = L.map((q, k) => q[P[k]]);
    let s = 0;
    for (let k = 0; k < 8; k++) {
      S[k] += (v[k] - S[k]) * (1 - moale);
      s += S[k];
    }
    s *= 0.25;
    for (let k = 0; k < 8; k++) {
      L[k][P[k]] = (S[k] - s) * G[k] + (k & 1 ? ir : il) * 0.5;
      P[k] = (P[k] + 1) % D[k];
    }
    o.l[i] = a * gd + (v[0] - v[2] + v[4] - v[6]) * 0.5 * gu;
    o.r[i] = c * gd + (v[1] - v[3] + v[5] - v[7]) * 0.5 * gu;
  }
  return capete(o, 0.0002, 0.08);
};

// ---- sunetele
export const lampa = () => {
  const c = filtru(
      mono(0.09, (t) => zg() * Math.exp(-t * 90)),
      'banda',
      2100,
      1.4,
    ),
    g = mono(0.22, (t) => Math.sin(TAU * (150 * t + 9 * (1 - Math.exp(-t * 40)))) * Math.exp(-t * 26)),
    h = capete(
      mono(
        1.1,
        (t) => (Math.sin(TAU * 100 * t) * 0.5 + Math.sin(TAU * 200 * t) * 0.3 + Math.sin(TAU * 300 * t) * 0.14) * cl(t / 0.12) * Math.exp(-t * 2.4),
      ),
      0.01,
      0.3,
    );
  return sala(aduna([c, 0, -6], [c, 0.055, -11], [g, 0, -3], [h, 0.02, -23]), { timp: 1.3, ud: -9 });
};
export const creion = (d = 0.8, linii = 7) => {
  const E = Array.from({ length: linii }, (_, i) => [
    ((i + zar() * 0.4) * d) / linii,
    (d / linii) * (0.75 + zar() * 0.5),
    0.5 + zar() * 0.5,
    2600 + zar() * 2600,
  ]);
  const b = mono(d, (t) => {
    let e = 0;
    for (const [a, l, v] of E) {
      const u = (t - a) / l;
      if (u > 0 && u < 1) e = Math.max(e, v * Math.sin(Math.PI * u) ** 0.6);
    }
    return zg() * e * (0.7 + 0.3 * Math.sin(TAU * 61 * t + 3 * Math.sin(TAU * 9 * t)));
  });
  filtru(b, 'sus', 1900, 0.7);
  filtru(
    b,
    'banda',
    (t) => {
      let f = 3600;
      for (const [a, l, , q] of E) if (t >= a && t < a + l) f = q * (1 + (0.25 * (t - a)) / l);
      return f;
    },
    0.9,
  );
  return sala(capete(b, 0.004, 0.03), { timp: 0.5, ud: -14 });
};
export const bum = (d = 2.2, f = 36) => {
  const a = mono(d, (t) => Math.sin(TAU * (f * t + 5.2 * (1 - Math.exp(-t * 11)))) * Math.exp(-t * 2.3)),
    n = filtru(
      mono(0.5, (t) => zg() * Math.exp(-t * 13)),
      'jos',
      (t) => 900 * Math.exp(-t * 6) + 90,
    ),
    c = filtru(
      mono(0.03, (t) => zg() * Math.exp(-t * 190)),
      'banda',
      1500,
      0.8,
    );
  const m = mono(
    d,
    (t) =>
      (Math.sin(TAU * (f * 3 * t + 4 * (1 - Math.exp(-t * 14)))) + 0.5 * Math.sin(TAU * (f * 5.02 * t + 3 * (1 - Math.exp(-t * 14))))) *
      Math.exp(-t * 5.5),
  );
  const s = aduna([a, 0, 0], [m, 0, -8], [n, 0, -5], [c, 0, -13]);
  for (const k of [s.l, s.r]) for (let i = 0; i < k.length; i++) k[i] = Math.tanh(k[i] * 1.5) / 1.1;
  return sala(capete(s, 0.0006, 0.3), { timp: 2.2, ud: -15, moale: 0.6 });
};
export const lovitura = (d = 0.55) => {
  const a = mono(d, (t) => Math.sin(TAU * (47 * t + 4.2 * (1 - Math.exp(-t * 26)))) * Math.exp(-t * 7)),
    n = filtru(
      mono(0.2, (t) => zg() * Math.exp(-t * 26)),
      'jos',
      (t) => 2600 * Math.exp(-t * 20) + 160,
    );
  const s = aduna([a, 0, 0], [n, 0, -9]);
  for (const k of [s.l, s.r]) for (let i = 0; i < k.length; i++) k[i] = Math.tanh(k[i] * 1.8) / 1.25;
  return sala(capete(s, 0.0006, 0.08), { timp: 1.1, ud: -17, moale: 0.55 });
};
const partial = (f, d, dec, faza = 0) => mono(d, (t) => Math.sin(TAU * f * t + faza) * Math.exp(-t * dec));
export const clinchet = (f = 2093, d = 1.6) =>
  sala(
    capete(
      aduna(
        [partial(f, d, 3.4), 0, -4],
        [partial(f * 2.76, d, 6), 0, -13],
        [partial(f * 5.4, d * 0.6, 11), 0, -21],
        [partial(f * 0.5, d, 4.2), 0, -15],
      ),
      0.0012,
      0.2,
    ),
    { timp: 2.6, ud: -8, moale: 0.15 },
  );
export const sclipire = (d = 0.7, note = [1174.7, 1396.9, 1760, 2349.3, 2793.8, 3520, 4698.6, 5587.7], n = 16) =>
  sala(
    aduna(
      ...Array.from({ length: n }, (_, i) => {
        const f = note[Math.min(note.length - 1, Math.floor((i / n) * note.length + zar() * 1.6))];
        return [
          capete(aduna([partial(f, 0.8, 7 + zar() * 4, zar() * 6), 0, 0], [partial(f * 2.003, 0.4, 14), 0, -14]), 0.006, 0.05),
          (i / n) * d + zar() * 0.02,
          -10 - zar() * 6,
          zar() * 1.4 - 0.7,
        ];
      }),
    ),
    { timp: 2.4, ud: -7, moale: 0.12 },
  );
export const suflu = (d = 0.5, f0 = 300, f1 = 2400, vf = 0.6) => {
  const b = gol(d);
  for (let i = 0; i < b.l.length; i++) {
    const u = i / b.l.length,
      e = u < vf ? (u / vf) ** 2.2 : (1 - (u - vf) / (1 - vf)) ** 1.8,
      p = u * 1.2 - 0.6;
    b.l[i] = zg() * e * Math.min(1, 1 - p);
    b.r[i] = zg() * e * Math.min(1, 1 + p);
  }
  filtru(
    b,
    'banda',
    (t) => {
      const u = t / d;
      return f0 * (f1 / f0) ** (u < vf ? u / vf : 1 - (0.6 * (u - vf)) / (1 - vf));
    },
    0.9,
  );
  return sala(capete(b, 0.004, 0.02), { timp: 0.9, ud: -13 });
};
export const marker = (d = 0.5) => {
  const b = mono(d, (t) => {
    const u = t / d;
    return zg() * Math.sin(Math.PI * u) ** 0.35 * (0.62 + 0.38 * Math.sin(TAU * (1.4 * u + 0.1)) ** 2);
  });
  filtru(b, 'banda', (t) => 1500 + 1100 * Math.sin((TAU * 1.35 * t) / d + 0.6) ** 2, 1.6);
  return sala(capete(b, 0.01, 0.04), { timp: 0.35, ud: -16 });
};
export const obturator = () => {
  const c = (f, dec) =>
    filtru(
      mono(0.05, (t) => zg() * Math.exp(-t * dec)),
      'banda',
      f,
      1.5,
    );
  return sala(aduna([c(3400, 170), 0, -4], [c(1700, 120), 0.012, -7], [c(2700, 190), 0.058, -6], [partial(210, 0.05, 70), 0.058, -12]), {
    timp: 0.4,
    ud: -16,
  });
};
export const bloc = (f = 92) => {
  const a = mono(0.4, (t) => Math.sin(TAU * (f * t + 0.9 * (1 - Math.exp(-t * 50)))) * Math.exp(-t * 15)),
    n = filtru(
      mono(0.28, (t) => zg() * Math.exp(-t * 20)),
      'jos',
      700,
    );
  return sala(capete(aduna([a, 0, 0], [n, 0, -6]), 0.001, 0.05), { timp: 1.2, ud: -11, moale: 0.5 });
};
export const clic = (f = 2600) =>
  capete(
    aduna(
      [
        filtru(
          mono(0.03, (t) => zg() * Math.exp(-t * 260)),
          'banda',
          f,
          1.8,
        ),
        0,
        0,
      ],
      [partial(f * 0.32, 0.04, 120), 0, -9],
    ),
    0.0003,
    0.01,
  );
export const tasta = () => {
  const f = 1700 + zar() * 1100;
  return capete(
    aduna(
      [
        filtru(
          mono(0.045, (t) => zg() * Math.exp(-t * 150)),
          'banda',
          f,
          1.3,
        ),
        0,
        0,
      ],
      [
        filtru(
          mono(0.03, (t) => zg() * Math.exp(-t * 220)),
          'banda',
          f * 1.9,
          1.5,
        ),
        0.004 + zar() * 0.004,
        -6,
      ],
      [partial(170 + zar() * 60, 0.05, 80), 0, -10],
    ),
    0.0004,
    0.01,
  );
};
export const urcare = (d = 1.2) => {
  const b = gol(d);
  for (let i = 0; i < b.l.length; i++) {
    const u = i / b.l.length,
      e = u ** 2.6;
    b.l[i] = zg() * e;
    b.r[i] = zg() * e;
  }
  filtru(b, 'banda', (t) => 400 * 9 ** (t / d), 1.1);
  const s = mono(d, (t) => {
    const u = t / d;
    return (Math.sin(TAU * (146.8 * t + 146.8 * 0.5 * t * u)) + 0.5 * Math.sin(TAU * 2 * (146.8 * t + 146.8 * 0.5 * t * u) + 1)) * u ** 3;
  });
  return capete(aduna([b, 0, 0], [s, 0, -12]), 0.01, 0.012);
};

// ---- banda pe care se pun toate, la momentele lor
export class Banda {
  constructor(d) {
    this.b = gol(d);
  }
  pune(t, s, v = 0, p = 0) {
    const { l, r } = this.b,
      k = Math.round(t * SR),
      g = db(v),
      gl = g * Math.min(1, 1 - p),
      gr = g * Math.min(1, 1 + p);
    for (let i = Math.max(0, -k); i < s.l.length && i + k < l.length; i++) {
      l[i + k] += s.l[i] * gl;
      r[i + k] += s.r[i] * gr;
    }
    return this;
  }
  scrie(f, { tinta = -14, varf: plafon = -1.2, iesire = 0.05 } = {}) {
    const { l, r } = this.b,
      n = l.length,
      F = new Float32Array(n * 2),
      e = iesire * SR;
    for (let i = 0; i < n; i++) {
      const g = cl((n - i) / e);
      F[2 * i] = l[i] * g;
      F[2 * i + 1] = r[i] * g;
    }
    const masoara = (x) => {
        const q = spawnSync(
          ffmpeg(),
          ['-nostats', '-hide_banner', '-f', 'f32le', '-ar', SR, '-ac', 2, '-i', '-', '-af', 'ebur128', '-f', 'null', '-'].map(String),
          { input: Buffer.from(x.buffer), maxBuffer: 1 << 26 },
        );
        const m = [...q.stderr.toString().matchAll(/I:\s+(-?[\d.]+) LUFS/g)];
        return m.length ? +m[m.length - 1][1] : -70;
      },
      p = db(plafon),
      pr = p * 0.7;
    let lufs = -70;
    for (let z = 0; z < 4; z++) {
      lufs = masoara(F);
      const g = db(cl(tinta - lufs, -30, 30));
      for (let i = 0; i < F.length; i++) {
        const x = F[i] * g,
          a = Math.abs(x);
        F[i] = a > pr ? Math.sign(x) * (pr + (p - pr) * Math.tanh((a - pr) / (p - pr))) : x;
      }
    }
    const q = spawnSync(ffmpeg(), ['-y', '-v', 'error', '-f', 'f32le', '-ar', SR, '-ac', 2, '-i', '-', '-c:a', 'pcm_s16le', f].map(String), {
      input: Buffer.from(F.buffer),
    });
    if (q.status) throw new Error('ffmpeg: ' + q.stderr);
    return masoara(F);
  }
}
// finalul S&T: lampa, creionul, lovitura joasă, aurul, clinchetul de pe T
export const final = (B, t0, v = 0) => {
  B.pune(t0 + 0.03, varf(lampa(), -9), v);
  B.pune(t0 + 0.1, varf(creion(0.8, 9), -16), v, -0.1);
  B.pune(t0 + 0.7, varf(suflu(0.5, 240, 1700, 0.75), -14), v);
  B.pune(t0 + 0.98, varf(bum(), -4), v);
  B.pune(t0 + 0.8, varf(sclipire(0.55), -12), v);
  B.pune(t0 + 1.86, varf(clinchet(), -11), v, 0.35);
  return B;
};
