// Află ritmul unei piese și de unde să pornească, ca tăieturile să cadă pe bătaie.
import { spawnSync } from 'node:child_process';
import { ffmpeg } from './unelte.mjs';
const SR = 22050,
  N = 1024,
  HOP = 256;
const fft = (re, im) => {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let b = n >> 1;
    for (; j & b; b >>= 1) j ^= b;
    j ^= b;
    if (i < j) {
      [re[i], re[j]] = [re[j], re[i]];
      [im[i], im[j]] = [im[j], im[i]];
    }
  }
  for (let l = 2; l <= n; l <<= 1) {
    const a = (-2 * Math.PI) / l,
      h = l >> 1;
    for (let k = 0; k < h; k++) {
      const c = Math.cos(a * k),
        s = Math.sin(a * k);
      for (let i = k; i < n; i += l) {
        const j = i + h,
          x = re[j] * c - im[j] * s,
          y = re[j] * s + im[j] * c;
        re[j] = re[i] - x;
        im[j] = im[i] - y;
        re[i] += x;
        im[i] += y;
      }
    }
  }
};
export function ritm(fisier, { bpm: fix = null } = {}) {
  const q = spawnSync(ffmpeg(), ['-v', 'error', '-i', fisier, '-ac', 1, '-ar', SR, '-f', 'f32le', '-'].map(String), { maxBuffer: 1 << 30 });
  if (q.status) throw new Error('Nu pot citi muzica: ' + fisier);
  const x = new Float32Array(q.stdout.buffer, q.stdout.byteOffset, q.stdout.length >> 2),
    F = Math.floor((x.length - N) / HOP);
  if (F < 400) throw new Error('Piesa e prea scurtă.');
  const w = Float32Array.from({ length: N }, (_, i) => 0.5 - 0.5 * Math.cos((2 * Math.PI * i) / N)),
    env = new Float32Array(F),
    jos = new Float32Array(F),
    en = new Float32Array(F);
  let ant = new Float32Array(N / 2);
  const re = new Float32Array(N),
    im = new Float32Array(N);
  for (let f = 0; f < F; f++) {
    let e = 0;
    for (let i = 0; i < N; i++) {
      const v = x[f * HOP + i];
      e += v * v;
      re[i] = v * w[i];
      im[i] = 0;
    }
    en[f] = e / N;
    fft(re, im);
    let s = 0,
      b = 0;
    for (let k = 1; k < N / 2; k++) {
      const l = Math.log1p(20 * Math.hypot(re[k], im[k])),
        d = l - ant[k];
      if (d > 0) {
        s += d;
        if (k < 8) b += d;
      }
      ant[k] = l;
    }
    env[f] = s;
    jos[f] = b;
  }
  const curat = (v) => {
    const o = new Float32Array(F);
    let s = 0;
    const R = 43;
    for (let i = 0; i < Math.min(F, R); i++) s += v[i];
    let n = Math.min(F, R);
    for (let i = 0; i < F; i++) {
      o[i] = Math.max(0, v[i] - s / n);
      if (i + R < F) {
        s += v[i + R];
        n++;
      }
      if (i - R >= 0) {
        s -= v[i - R];
        n--;
      }
    }
    return o;
  };
  const a = curat(env),
    j = curat(jos),
    fps = SR / HOP;
  const at = (v, p) => {
    const i = Math.floor(p),
      k = p - i;
    return i + 1 < v.length ? v[i] * (1 - k) + v[i + 1] * k : 0;
  };
  let bpm = fix;
  if (!bpm) {
    const M = Math.ceil(((fps * 60) / 70) * 8) + 2,
      ac = new Float32Array(M);
    for (let l = 0; l < M; l++) {
      let s = 0;
      for (let i = 0; i + l < F; i += 1) s += a[i] * a[i + l];
      ac[l] = s / (F - l);
    }
    let best = -1;
    for (let b = 78; b <= 172; b += 0.1) {
      const p = (fps * 60) / b;
      let s = 0;
      for (const m of [1, 2, 4, 8]) s += at(ac, p * m) / m ** 0.35;
      s *= Math.exp(-(Math.log2(b / 116) ** 2) / 1.6);
      if (s > best) {
        best = s;
        bpm = b;
      }
    }
  }
  // reglaj fin al ritmului și al primei bătăi, pe toată piesa
  let bun = [-1, bpm, 0];
  for (let b = bpm - 0.4; b <= bpm + 0.4; b += 0.02) {
    const p = (fps * 60) / b;
    for (let f = 0; f < p; f += 0.5) {
      let s = 0;
      for (let t = f; t < F - 1; t += p) s += at(a, t) * 0.6 + at(j, t) * 1.6;
      if (s > bun[0]) bun = [s, b, f];
    }
  }
  bpm = bun[1];
  const p = (fps * 60) / bpm,
    b0 = (bun[2] + N / 2 / HOP) / fps - 0.006;
  // puterea fiecărui grup de 4 bătăi: de aici se alege începutul
  const mas = 240 / bpm,
    G = [];
  for (let k = 0; b0 + (k + 1) * mas < F / fps; k++) {
    const i0 = Math.round((b0 + k * mas) * fps),
      i1 = Math.round((b0 + (k + 1) * mas) * fps);
    let s = 0;
    for (let i = i0; i < i1 && i < F; i++) s += en[i];
    G.push(10 * Math.log10(s / (i1 - i0) + 1e-9));
  }
  const sort = [...G].sort((m, n) => m - n),
    tare = sort[Math.floor(sort.length * 0.7)];
  let st = 0;
  for (let k = 4; k < G.length - 8; k += 1) {
    if (G.slice(k, k + 6).every((v) => v > tare - 2.2)) {
      st = k;
      break;
    }
  }
  return { bpm: +bpm.toFixed(2), bataie: 60 / bpm, start: b0 + st * mas, prima: b0, masuri: G.map((v) => +v.toFixed(1)) };
}
if (process.argv[1]?.endsWith('ritm.mjs') && process.argv[2]) console.log(JSON.stringify(ritm(process.argv[2])));
