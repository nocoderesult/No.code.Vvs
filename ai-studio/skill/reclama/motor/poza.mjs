// Din poza omului scoate ce îi trebuie reclamei: produsul despărțit de fundal, cât de aproape e fiecare punct și fundalul fără produs.
// Totul se face pe calculatorul lui; poza nu pleacă nicăieri. Modelele se descarcă o singură dată, sunt gratuite și se pot folosi comercial.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { ffmpeg } from './unelte.mjs';
import { info } from './cadre.mjs';

const HF = 'https://huggingface.co/onnx-community/';
export const MODELE = {
  // BiRefNet lite, MIT
  decupaj: {
    url: HF + 'BiRefNet_lite-ONNX/resolve/{r}/onnx/model_fp16.onnx',
    r: 'de15b22ba131738a16dff04aab8bdf8dc32e3ac1',
    mb: 115,
    sha: 'd39b897ceb16ae654c1731f3dba0cf9b368d9cae74b5a57459b455cc8bfec402',
  },
  // Depth Anything V2 Small, Apache 2.0 (varianta Base nu e liberă pentru reclame)
  // „basic”: cu toate optimizările, onnxruntime se încurcă la varianta asta pe jumătate de precizie
  adancime: {
    grad: 'basic',
    url: HF + 'depth-anything-v2-small/resolve/{r}/onnx/model_fp16.onnx',
    r: '4472b7362082ad9968fee890ca0f1e5aca36b93d',
    mb: 50,
    sha: '2df6223f206b5164e21f664ace61dabeb9bb6a49b8b5a3e00510b4807d0f5b04',
  },
};
const DOSAR = () => process.env.RECLAMA_MODELE || path.join(os.homedir(), '.cache', 'reclama-st');
async function model(nume, spune) {
  const m = MODELE[nume],
    f = path.join(DOSAR(), `${nume}-${m.sha.slice(0, 8)}.onnx`);
  if (fs.existsSync(f)) return f;
  spune(`Descarc o singură dată modelul pentru ${nume} (${m.mb} MB)…`);
  const r = await fetch(m.url.replace('{r}', m.r));
  if (!r.ok) throw new Error(`descărcarea a dat ${r.status}`);
  const b = Buffer.from(await r.arrayBuffer());
  if (crypto.createHash('sha256').update(b).digest('hex') !== m.sha) throw new Error('fișierul descărcat nu e cel așteptat');
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f + '.nou', b);
  fs.renameSync(f + '.nou', f);
  return f;
}

// ---- imagini ca șiruri de numere
const brut = (f, vf, gri) => {
  const q = spawnSync(ffmpeg(), ['-v', 'error', '-i', f, '-vf', vf, '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', gri ? 'gray' : 'rgb24', '-'], {
    maxBuffer: 1 << 30,
  });
  if (q.status) throw new Error('Nu pot citi poza: ' + String(q.stderr).slice(-200));
  return q.stdout;
};
const scrie = (f, d, w, h, n) => {
  const q = spawnSync(
    ffmpeg(),
    [
      '-y',
      '-v',
      'error',
      '-f',
      'rawvideo',
      '-pix_fmt',
      n === 3 ? 'rgb24' : 'gray',
      '-s',
      `${w}x${h}`,
      '-i',
      '-',
      '-frames:v',
      '1',
      '-update',
      '1',
      f,
    ],
    { input: Buffer.from(Uint8ClampedArray.from(d, (v) => v * 255 + 0.5).buffer), maxBuffer: 1 << 30 },
  );
  if (q.status) throw new Error('ffmpeg: ' + q.stderr);
};
const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
// aceeași imagine la altă mărime (n numere pe punct)
function marime(s, w, h, W, H, n = 1) {
  const o = new Float32Array(W * H * n);
  for (let y = 0; y < H; y++) {
    const fy = cl(((y + 0.5) * h) / H - 0.5, 0, h - 1),
      y0 = fy | 0,
      y1 = Math.min(h - 1, y0 + 1),
      ky = fy - y0;
    for (let x = 0; x < W; x++) {
      const fx = cl(((x + 0.5) * w) / W - 0.5, 0, w - 1),
        x0 = fx | 0,
        x1 = Math.min(w - 1, x0 + 1),
        kx = fx - x0;
      for (let c = 0; c < n; c++)
        o[(y * W + x) * n + c] =
          (s[(y0 * w + x0) * n + c] * (1 - kx) + s[(y0 * w + x1) * n + c] * kx) * (1 - ky) +
          (s[(y1 * w + x0) * n + c] * (1 - kx) + s[(y1 * w + x1) * n + c] * kx) * ky;
    }
  }
  return o;
}
// media pe un pătrat de 2r+1, pe rânduri și apoi pe coloane; la margine se ia doar ce există
function medie(s, w, h, r) {
  const a = new Float32Array(w * h),
    o = new Float32Array(w * h);
  for (let y = 0; y < h; y++) {
    let q = 0,
      n = 0;
    for (let x = -r; x < w; x++) {
      if (x + r < w) ((q += s[y * w + x + r]), n++);
      if (x - r - 1 >= 0) ((q -= s[y * w + x - r - 1]), n--);
      if (x >= 0) a[y * w + x] = q / n;
    }
  }
  const q = new Float64Array(w);
  let n = 0;
  for (let y = -r; y < h; y++) {
    if (y + r < h) {
      n++;
      for (let x = 0; x < w; x++) q[x] += a[(y + r) * w + x];
    }
    if (y - r - 1 >= 0) {
      n--;
      for (let x = 0; x < w; x++) q[x] -= a[(y - r - 1) * w + x];
    }
    if (y >= 0) for (let x = 0; x < w; x++) o[y * w + x] = q[x] / n;
  }
  return o;
}
const moale = (s, w, h, r) => (r < 1 ? s : medie(medie(medie(s, w, h, r), w, h, r), w, h, r));
// filtru ghidat: marginea decupajului se lipește de marginea din poză
function ghidat(I, p, w, h, r, e) {
  const n = w * h,
    f = (fn) => {
      const o = new Float32Array(n);
      for (let i = 0; i < n; i++) o[i] = fn(i);
      return medie(o, w, h, r);
    },
    mI = medie(I, w, h, r),
    mp = medie(p, w, h, r),
    ip = f((i) => I[i] * p[i]),
    ii = f((i) => I[i] * I[i]),
    a = new Float32Array(n),
    b = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    a[i] = (ip[i] - mI[i] * mp[i]) / (ii[i] - mI[i] * mI[i] + e);
    b[i] = mp[i] - a[i] * mI[i];
  }
  const ma = medie(a, w, h, r),
    mb = medie(b, w, h, r);
  return ma.map((v, i) => v * I[i] + mb[i]);
}
// lasă doar bucata cea mai mare
function ceaMare(a, w, h) {
  const e = new Int32Array(w * h),
    st = new Int32Array(w * h);
  let nr = 0,
    bun = 0,
    max = 0;
  for (let i = 0; i < w * h; i++) {
    if (e[i] || a[i] < 0.5) continue;
    e[i] = ++nr;
    let k = 0,
      m = 0;
    st[k++] = i;
    while (k) {
      const j = st[--k],
        x = j % w;
      m++;
      for (const q of [x ? j - 1 : -1, x < w - 1 ? j + 1 : -1, j - w, j + w])
        if (q >= 0 && q < w * h && !e[q] && a[q] >= 0.5) {
          e[q] = nr;
          st[k++] = q;
        }
    }
    if (m > max) ((max = m), (bun = nr));
  }
  return medie(
    Float32Array.from(e, (v) => (v && v === bun ? 1 : 0)),
    w,
    h,
    Math.max(2, Math.round(w / 90)),
  ).map((v) => (v > 0.002 ? 1 : 0));
}
// umple golul lăsat de produs cu ce e în jurul lui, de la apropiat la departe
function umple(s, g, w, h, n) {
  const c = new Float32Array(w * h * n);
  for (let i = 0; i < w * h; i++) for (let k = 0; k < n; k++) c[i * n + k] = s[i * n + k] * g[i];
  if (w < 3 || h < 3) {
    let q = 0;
    const m = new Float32Array(n);
    for (let i = 0; i < w * h; i++) {
      q += g[i];
      for (let k = 0; k < n; k++) m[k] += c[i * n + k];
    }
    for (let i = 0; i < w * h; i++) for (let k = 0; k < n; k++) c[i * n + k] = m[k] / (q || 1);
    return c;
  }
  const W = Math.ceil(w / 2),
    H = Math.ceil(h / 2),
    S = new Float32Array(W * H * n),
    G = new Float32Array(W * H);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = y * w + x,
        j = (y >> 1) * W + (x >> 1);
      G[j] += g[i] / 4;
      for (let k = 0; k < n; k++) S[j * n + k] += c[i * n + k] / 4;
    }
  for (let j = 0; j < W * H; j++) {
    for (let k = 0; k < n; k++) S[j * n + k] /= G[j] || 1;
    G[j] = Math.min(1, G[j] * 4);
  }
  const jos = marime(umple(S, G, W, H, n), W, H, w, h, n);
  for (let i = 0; i < w * h; i++) for (let k = 0; k < n; k++) c[i * n + k] += jos[i * n + k] * (1 - g[i]);
  return c;
}

const M = [0.485, 0.456, 0.406],
  D = [0.229, 0.224, 0.225];
// jumătate de precizie: așa sunt scrise modelele, ca să fie de două ori mai mici
const f16 = (() => {
  const f = new Float32Array(1),
    u = new Uint32Array(f.buffer);
  return (v) => {
    f[0] = v;
    const x = u[0],
      s = (x >>> 16) & 0x8000,
      e = ((x >>> 23) & 255) - 112;
    if (e <= 0) return s;
    if (e >= 31) return s | 0x7c00;
    return (s | (e << 10) | ((x >>> 13) & 1023)) + ((x >>> 12) & 1);
  };
})();
const din16 = (h) => {
  const e = (h >>> 10) & 31,
    m = h & 1023,
    v = e ? 2 ** (e - 15) * (1 + m / 1024) : (m / 1024) * 2 ** -14;
  return h & 0x8000 ? -v : v;
};
async function ruleaza(ort, f, rgb, n, grad = 'all') {
  const s = await ort.InferenceSession.create(f, {
    graphOptimizationLevel: grad,
    intraOpNumThreads: Math.max(1, Math.min(8, os.cpus().length)),
    logSeverityLevel: 3,
  });
  try {
    const [nume] = s.inputNames,
      mic = (s.inputMetadata?.[0]?.type || '').includes('16');
    return await Promise.all(
      rgb.map(async (im) => {
        const x = new Float32Array(3 * n * n);
        for (let c = 0; c < 3; c++) for (let i = 0; i < n * n; i++) x[c * n * n + i] = (im[i * 3 + c] / 255 - M[c]) / D[c];
        const t = mic ? new ort.Tensor('float16', Uint16Array.from(x, f16), [1, 3, n, n]) : new ort.Tensor('float32', x, [1, 3, n, n]),
          o = (await s.run({ [nume]: t }))[s.outputNames[0]];
        return o.type === 'float16' ? Float32Array.from(o.data, o.data instanceof Uint16Array ? din16 : Number) : Float32Array.from(o.data);
      }),
    );
  } finally {
    await s.release?.();
  }
}

// ---- decupajul: o trecere pe toată poza, apoi una doar pe produs, cu de câteva ori mai multe amănunte
async function decupeaza(ort, f, im, W, H, spune) {
  const fis = await model('decupaj', spune),
    N = 1024,
    trece = async (x, y, w, h) => {
      const [a] = await ruleaza(ort, fis, [brut(f, `scale=${W}:${H},crop=${w}:${h}:${x}:${y},scale=${N}:${N}:flags=area`)], N);
      let min = 1e9,
        max = -1e9;
      for (const v of a) ((min = Math.min(min, v)), (max = Math.max(max, v)));
      return min < -0.05 || max > 1.05 ? a.map((v) => 1 / (1 + Math.exp(-v))) : a.map((v) => cl(v));
    };
  const a = await trece(0, 0, W, H);
  let [x0, y0, x1, y1] = cutie(a, N, N);
  if (x1 <= x0) throw new Error('nu văd un produs clar în poză');
  const mx = (x1 - x0) * 0.09 + 12,
    my = (y1 - y0) * 0.09 + 12,
    X0 = Math.floor((Math.max(0, x0 - mx) * W) / N),
    Y0 = Math.floor((Math.max(0, y0 - my) * H) / N),
    w = Math.ceil((Math.min(N, x1 + mx) * W) / N) - X0,
    h = Math.ceil((Math.min(N, y1 + my) * H) / N) - Y0,
    b = marime(await trece(X0, Y0, w, h), N, N, w, h),
    o = new Float32Array(W * H);
  for (let y = 0; y < h; y++) o.set(b.subarray(y * w, y * w + w), (Y0 + y) * W + X0);
  const g = new Float32Array(W * H);
  for (let i = 0; i < W * H; i++) g[i] = (im[3 * i] * 0.299 + im[3 * i + 1] * 0.587 + im[3 * i + 2] * 0.114) / 255;
  const q = ghidat(g, o, W, H, Math.max(4, Math.round(W / 220)), 2e-4).map((v) => cl((v - 0.12) / 0.76)),
    mare = ceaMare(q, W, H);
  return q.map((v, i) => v * mare[i]);
}
export function cutie(a, w, h, prag = 0.5) {
  let x0 = w,
    y0 = h,
    x1 = -1,
    y1 = -1;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++)
      if (a[y * w + x] > prag) {
        if (x < x0) x0 = x;
        if (x > x1) x1 = x;
        if (y < y0) y0 = y;
        y1 = y;
      }
  return [x0, y0, x1 + 1, y1 + 1];
}
async function departe(ort, f, spune) {
  const N = 14 * 74,
    fis = await model('adancime', spune),
    [a, b] = await ruleaza(ort, fis, [brut(f, `scale=${N}:${N}:flags=area`), brut(f, `scale=${N}:${N}:flags=area,hflip`)], N, MODELE.adancime.grad),
    o = new Float32Array(N * N);
  let min = 1e9,
    max = -1e9;
  for (let y = 0; y < N; y++)
    for (let x = 0; x < N; x++) {
      const v = (o[y * N + x] = a[y * N + x] + b[y * N + N - 1 - x]);
      min = Math.min(min, v);
      max = Math.max(max, v);
    }
  return { d: o.map((v) => (v - min) / (max - min || 1)), N };
}

// Scrie în dosarul `ies`: poza.jpg, masca.png, adancime.png, fundal.png, fundal-ad.png și masuri.json.
// `loc` e dreptunghiul produsului, [x0, y0, x1, y1] de la 0 la 1: folosit doar dacă modelele nu pot rula.
export async function pregatestePoza(f, ies, { loc, spune = () => {} } = {}) {
  const urma = JSON.stringify({ f: path.resolve(f), t: fs.statSync(f).mtimeMs, loc, v: 1 }),
    sem = path.join(ies, 'masuri.json');
  if (fs.existsSync(sem)) {
    const m = JSON.parse(fs.readFileSync(sem, 'utf8'));
    if (m.urma === urma) return m;
  }
  fs.rmSync(ies, { recursive: true, force: true });
  fs.mkdirSync(ies, { recursive: true });
  const i = info(f),
    k = Math.min(1, 4096 / Math.max(i.w, i.h)),
    W = Math.round((i.w * k) / 2) * 2,
    H = Math.round((i.h * k) / 2) * 2,
    q = spawnSync(ffmpeg(), [
      '-y',
      '-v',
      'error',
      '-i',
      f,
      '-vf',
      `scale=${W}:${H}:flags=lanczos`,
      '-frames:v',
      '1',
      '-q:v',
      '1',
      '-qmin',
      '1',
      '-update',
      '1',
      `${ies}/poza.jpg`,
    ]);
  if (q.status) throw new Error('Nu pot citi poza: ' + String(q.stderr).slice(-200));
  const m = Math.min(1, 2048 / Math.max(W, H)),
    w = Math.round(W * m),
    h = Math.round(H * m),
    im = brut(f, `scale=${w}:${h}:flags=area`);
  let a, ad, ort, fel;
  const pe = (e) => String(e.message).split('\n')[0].slice(0, 160);
  try {
    const x = await import('onnxruntime-node');
    ort = x.default || x;
    spune('Decupez produsul din poză…');
    a = await decupeaza(ort, f, im, w, h, spune);
    fel = 'model';
  } catch (e) {
    const [x0, y0, x1, y1] = loc || [0.12, 0.2, 0.88, 0.86];
    spune(`! Nu pot decupa produsul (${pe(e)}). Luminez doar zona lui${loc ? '' : ': scrie în plan "loc": [x0, y0, x1, y1]'}.`);
    a = new Float32Array(w * h);
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const u = Math.abs((x / w - (x0 + x1) / 2) / ((x1 - x0) / 2)),
          v = Math.abs((y / h - (y0 + y1) / 2) / ((y1 - y0) / 2)),
          r = (u ** 3 + v ** 3) ** (1 / 3),
          s = cl((1.22 - r) / 0.4);
        a[y * w + x] = s * s * (3 - 2 * s);
      }
    fel = 'zona';
  }
  try {
    ad = await departe(ort, f, spune);
  } catch (e) {
    // fără model de adâncime, produsul se mișcă puțin mai mult decât fundalul și atât
    if (ort) spune(`! Nu pot măsura adâncimea (${pe(e)}). Mișcarea va fi mai simplă.`);
    ad = { N: 256, d: moale(marime(a, w, h, 256, 256), 256, 256, 6).map((v) => 0.3 + 0.35 * v) };
  }
  // fundalul fără produs și cât de departe e el
  const z = Math.min(1, 640 / Math.max(w, h)),
    fw = Math.round(w * z),
    fh = Math.round(h * z),
    af = marime(moale(a, w, h, Math.round(0.5 / z)), w, h, fw, fh),
    larg = medie(
      af.map((v) => (v > 0.03 ? 1 : 0)),
      fw,
      fh,
      Math.max(2, Math.round(fw / 110)),
    ),
    liber = larg.map((v) => (v > 0.01 ? 0 : 1)),
    mic = marime(
      Float32Array.from(im, (v) => v / 255),
      w,
      h,
      fw,
      fh,
      3,
    ),
    plin = umple(mic, liber, fw, fh, 3),
    r = Math.max(2, Math.round(fw / 70)),
    ies3 = new Float32Array(fw * fh * 3);
  for (let c = 0; c < 3; c++) {
    const p = moale(
      Float32Array.from({ length: fw * fh }, (_, j) => plin[j * 3 + c]),
      fw,
      fh,
      r,
    );
    for (let j = 0; j < p.length; j++) ies3[j * 3 + c] = p[j];
  }
  const dm = moale(marime(ad.d, ad.N, ad.N, fw, fh), fw, fh, 1);
  scrie(`${ies}/masca.png`, a, w, h, 1);
  scrie(`${ies}/fundal.png`, ies3, fw, fh, 3);
  scrie(`${ies}/adancime.png`, dm, fw, fh, 1);
  scrie(`${ies}/fundal-ad.png`, moale(umple(dm, liber, fw, fh, 1), fw, fh, r), fw, fh, 1);
  // ce trebuie știut despre lumină: cât de luminos e fundalul lângă produs și între ce limite e produsul
  const lum = (v) => (v <= 0 ? 0 : v ** 2.2),
    B = cutie(a, w, h),
    pr = [];
  let fs1 = 0,
    fn = 0;
  for (let y = 0; y < h; y += 3)
    for (let x = 0; x < w; x += 3) {
      const j = y * w + x,
        l = 0.2126 * lum(im[3 * j] / 255) + 0.7152 * lum(im[3 * j + 1] / 255) + 0.0722 * lum(im[3 * j + 2] / 255);
      if (a[j] > 0.9) pr.push(l);
      else if (a[j] < 0.05) ((fs1 += l), fn++);
    }
  pr.sort((p, s) => p - s);
  const lat = (v) => +v.toFixed(4),
    g = 3 / Math.max(w, h),
    out = {
      urma,
      fel,
      w: W,
      h: H,
      original: [i.w, i.h],
      cutie: [B[0] / w, B[1] / h, B[2] / w, B[3] / h].map(lat),
      atinge: { stanga: B[0] / w < g, sus: B[1] / h < g, dreapta: B[2] / w > 1 - g, jos: B[3] / h > 1 - g },
      fund: lat(fn ? fs1 / fn : 0.2),
      niveluri: [lat(pr[Math.floor(pr.length * 0.01)] || 0), lat(pr[Math.floor(pr.length * 0.985)] || 1)],
    };
  fs.writeFileSync(sem, JSON.stringify(out));
  return out;
}
