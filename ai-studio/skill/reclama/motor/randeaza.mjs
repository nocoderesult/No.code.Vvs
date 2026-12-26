// Desenează o pagină cu window.seek(t) cadru cu cadru, în mai multe ferestre deodată, și face mp4-ul.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { ffmpeg } from './unelte.mjs';
export const AICI = path.dirname(fileURLToPath(import.meta.url));
const cere = createRequire(import.meta.url),
  TIP = {
    '.html': 'text/html; charset=utf-8',
    '.js': 'text/javascript',
    '.mjs': 'text/javascript',
    '.json': 'application/json',
    '.css': 'text/css',
    '.webp': 'image/webp',
    '.jpg': 'image/jpeg',
    '.png': 'image/png',
    '.svg': 'image/svg+xml',
    '.woff2': 'font/woff2',
  };
export const unde = (nume) => {
  for (const f of [cere, createRequire(path.join(process.cwd(), 'x.js'))]) {
    try {
      for (let d = path.dirname(f.resolve(nume)); path.dirname(d) !== d; d = path.dirname(d)) {
        const j = path.join(d, 'package.json');
        if (fs.existsSync(j) && JSON.parse(fs.readFileSync(j, 'utf8')).name === nume) return d;
      }
    } catch {}
  }
  return process.env[nume.toUpperCase()] || null;
};
export const server = (radacini) =>
  new Promise((ok) => {
    const R = { m: AICI, t: unde('three'), ...radacini };
    const s = http.createServer((q, r) => {
      const [, k, ...z] = decodeURIComponent(q.url.split('?')[0]).split('/'),
        b = R[k] && path.resolve(R[k]),
        f = b && path.normalize(path.join(b, z.join('/')));
      if (!f || !(f + path.sep).startsWith(b + path.sep)) {
        r.writeHead(404);
        return r.end();
      }
      fs.readFile(f, (e, x) => {
        if (e) {
          r.writeHead(404);
          return r.end();
        }
        r.writeHead(200, { 'content-type': TIP[path.extname(f).toLowerCase()] || 'application/octet-stream', 'cache-control': 'max-age=600' });
        r.end(x);
      });
    });
    s.listen(0, '127.0.0.1', () => ok({ adresa: `http://127.0.0.1:${s.address().port}`, inchide: () => s.close() }));
  });
export const browser = async () => {
  let P;
  for (const n of ['playwright', 'playwright-core']) {
    try {
      P = cere(n);
      break;
    } catch {}
    try {
      P = createRequire(path.join(process.cwd(), 'x.js'))(n);
      break;
    } catch {}
  }
  if (!P) throw new Error('Lipsește Playwright: rulează „npm install” în folderul skillului.');
  const L = [
    ...(process.env.RECLAMA_BROWSER ? [{ executablePath: process.env.RECLAMA_BROWSER }] : []),
    {},
    { channel: 'chrome' },
    { channel: 'msedge' },
  ];
  let er;
  for (const o of L) {
    try {
      return await P.chromium.launch({ ...o, args: ['--force-color-profile=srgb', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader'] });
    } catch (e) {
      er = e;
    }
  }
  throw new Error('Nu am găsit un browser. Rulează „npx playwright install chromium”.\n' + String(er).slice(0, 300));
};
export async function deschide(b, s, pagina) {
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const er = [];
  p.on('pageerror', (e) => er.push(String(e.stack || e).slice(0, 700)));
  p.on('console', (m) => m.type() === 'error' && !/favicon|404/.test(m.text()) && er.push(m.text().slice(0, 700)));
  await p.goto(s.adresa + pagina);
  let cade;
  const cazut = new Promise((_, nu) => {
    cade = () => nu(new Error('Pagina nu a pornit: ' + er.join('\n')));
  });
  cazut.catch(() => {});
  p.on('pageerror', cade);
  if (er.length) cade();
  await Promise.race([p.waitForFunction(() => window.gata, null, { timeout: 60000 }), cazut]);
  p.off('pageerror', cade);
  const dur = await p.evaluate(() => window.gata);
  if (er.length) throw new Error(er.join('\n'));
  return { p, dur, er };
}
export const cadru = (p, t, cal = 0.95) =>
  p
    .evaluate(
      async ([t, c]) => {
        await window.seek(t);
        const u = document.getElementById('c').toDataURL('image/jpeg', c);
        return u.slice(u.indexOf(',') + 1);
      },
      [t, cal],
    )
    .then((u) => Buffer.from(u, 'base64'));
export async function randeaza({
  pagina,
  iesire,
  sunet,
  radacini = {},
  pagini = Math.max(2, Math.min(6, os.cpus().length)),
  fps = 30,
  de = 0,
  pana = Infinity,
  spune = () => {},
}) {
  const s = await server(radacini),
    D = fs.mkdtempSync(path.join(os.tmpdir(), 'cadre-')),
    T0 = Date.now();
  let urm = 0,
    gata = 0,
    N = 0,
    N0 = 0,
    dit = 0,
    stop = null;
  const lucru = async () => {
    const b = await browser();
    try {
      const { p, dur, er } = await deschide(b, s, pagina);
      N = Math.min(Math.round(dur * fps), Math.round(pana * fps));
      N0 = Math.round(de * fps);
      if (!urm) urm = N0;
      for (;;) {
        const a = urm;
        urm += 4;
        if (a >= N || stop) break;
        for (let i = a; i < Math.min(N, a + 4); i++) {
          fs.writeFileSync(path.join(D, String(i - N0 + 1).padStart(5, '0') + '.jpg'), await cadru(p, i / fps));
          if (er.length) throw (stop = new Error(er.join('\n')));
          gata++;
          const q = Math.floor((gata / (N - N0)) * 10);
          if (q > dit) {
            dit = q;
            spune(`${gata} din ${N - N0} cadre (${Math.round((Date.now() - T0) / 1000)} s)`);
          }
        }
      }
    } finally {
      await b.close();
    }
  };
  try {
    await Promise.all(Array.from({ length: pagini }, lucru));
  } finally {
    s.inchide();
  }
  fs.mkdirSync(path.dirname(path.resolve(iesire)), { recursive: true });
  const q = spawnSync(
    ffmpeg(),
    [
      '-y',
      '-v',
      'error',
      '-framerate',
      fps,
      '-i',
      path.join(D, '%05d.jpg'),
      ...(sunet ? ['-i', sunet, '-c:a', 'aac', '-b:a', '256k', '-ar', 48000] : []),
      '-vf',
      'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
      '-c:v',
      'libx264',
      '-preset',
      'medium',
      '-crf',
      16,
      '-maxrate',
      '14M',
      '-bufsize',
      '28M',
      '-profile:v',
      'high',
      '-colorspace',
      'bt709',
      '-color_primaries',
      'bt709',
      '-color_trc',
      'bt709',
      '-color_range',
      'tv',
      '-movflags',
      '+faststart',
      '-t',
      ((N - N0) / fps).toFixed(4),
      iesire,
    ].map(String),
  );
  fs.rmSync(D, { recursive: true, force: true });
  if (q.status) throw new Error('ffmpeg: ' + q.stderr);
  return { cadre: N - N0, secunde: (N - N0) / fps, timp: (Date.now() - T0) / 1000 };
}
