// Scoate din filmări cadrele de care au nevoie scenele: imaginea și, unde trebuie, desenul în linii.
import fs from 'node:fs';
import path from 'node:path';
import { spawn, spawnSync } from 'node:child_process';
import { ffmpeg } from './unelte.mjs';
export const VIDEO = /\.(mp4|mov|m4v|webm|mkv|avi)$/i,
  POZA = /\.(jpe?g|png|webp|heic)$/i,
  SUNET = /\.(mp3|m4a|wav|aac|ogg|flac)$/i;
// datele filmării, citite din ce spune ffmpeg despre ea: mărime, durată, cadre pe secundă, rotire, HDR
export const info = (f) => {
  const e = String(spawnSync(ffmpeg(), ['-hide_banner', '-i', f]).stderr),
    v = e.split('\n').find((l) => /Stream #.*Video:/.test(l) && !/attached pic/.test(l)),
    m = v?.match(/ (\d{2,5})x(\d{2,5})/);
  if (!m) throw new Error('Nu pot citi filmarea: ' + f);
  const d = e.match(/Duration: (\d+):(\d+):([\d.]+)/),
    fps = +(v.match(/([\d.]+) fps/)?.[1] || v.match(/([\d.]+) tbr/)?.[1] || 30),
    rot = Math.abs(+(e.match(/rotation of (-?[\d.]+)/)?.[1] || 0)) % 180,
    stat = rot > 45 && rot < 135;
  return { w: +m[stat ? 2 : 1], h: +m[stat ? 1 : 2], fps, dur: d ? +d[1] * 3600 + +d[2] * 60 + +d[3] : 0, hdr: /smpte2084|arib-std-b67/.test(v) };
};
const ruleaza = (args) =>
  new Promise((ok, nu) => {
    const p = spawn(ffmpeg(), args.map(String));
    let e = '';
    p.stderr.on('data', (d) => (e += d));
    p.on('error', nu);
    p.on('close', (c) => (c ? nu(new Error('ffmpeg: ' + e.slice(-600))) : ok()));
  });
// linii ca trase cu creionul: diferența dintre două încețoșări, doar unde e mai întunecat decât în jur
const LINII =
  "format=gray,eq=gamma=1.9:contrast=1.15,split[a][b];[a]gblur=sigma=1.15[c];[b]gblur=sigma=2.5[d];[c][d]blend=all_expr='clip((B-A)*25+(A-B)*4,0,255)',gblur=sigma=.55";
// filmarea e redată cadru la cadru la 30 fps (24 → 30 merge cu un sfert mai repede, fără cadre inventate); peste 40 fps se sare câte un cadru
export async function scoate({ film, de = 0, dur, iesire, linii = false, viteza = 1 }) {
  const i = info(film),
    sare = i.fps > 40 ? i.fps / 30 : 1,
    n = POZA.test(film) ? 1 : Math.ceil(dur * 30) + 2,
    D = `${iesire}/f`,
    L = `${iesire}/d`,
    urma = JSON.stringify({ film: path.resolve(film), t: fs.statSync(film).mtimeMs, de, n, linii, viteza, v: 3 }),
    sem = `${iesire}/gata.json`;
  if (fs.existsSync(sem) && fs.readFileSync(sem, 'utf8') === urma) return { ...i, n: fs.readdirSync(D).length };
  fs.rmSync(iesire, { recursive: true, force: true });
  fs.mkdirSync(D, { recursive: true });
  fs.mkdirSync(L, { recursive: true });
  const pas = sare * viteza,
    sel = pas > 1.01 ? `select='not(eq(floor(n/${pas}),floor((n-1)/${pas})))',` : pas < 0.99 ? `setpts=PTS/${viteza},fps=${i.fps},` : '',
    mar = i.w > i.h ? "scale=-2:'min(1440,max(1080,ih))'" : "scale='min(1440,max(1080,iw))':-2",
    cul = i.hdr ? 'zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,' : '';
  const baza = `[0:v]${sel}${cul}${mar}:flags=lanczos`;
  await ruleaza([
    '-y',
    '-v',
    'error',
    ...(POZA.test(film) ? [] : ['-ss', de]),
    '-i',
    film,
    '-filter_complex',
    linii ? `${baza},split[x][y];[x]unsharp=5:5:.55[f];[y]${LINII}[l]` : `${baza},unsharp=5:5:.55[f]`,
    '-map',
    '[f]',
    '-fps_mode',
    'vfr',
    '-frames:v',
    n,
    '-q:v',
    2,
    `${D}/%04d.jpg`,
    ...(linii ? ['-map', '[l]', '-fps_mode', 'vfr', '-frames:v', n, '-q:v', 3, `${L}/%04d.jpg`] : []),
  ]);
  const k = fs.readdirSync(D).length;
  if (!k) throw new Error(`Filmarea ${film} nu are cadre de la secunda ${de}.`);
  fs.writeFileSync(sem, urma);
  return { ...i, n: k };
}
// un singur cadru, micșorat
export const unCadru = (film, t, iesire, lat = 640) =>
  ruleaza([
    '-y',
    '-v',
    'error',
    ...(POZA.test(film) ? [] : ['-ss', Math.max(0, t).toFixed(3)]),
    '-i',
    film,
    '-frames:v',
    1,
    '-vf',
    `scale='if(gt(iw,ih),${lat},-2)':'if(gt(iw,ih),-2,${lat})':flags=lanczos`,
    '-q:v',
    3,
    '-update',
    1,
    iesire,
  ]);
// n cadre luate din toate filmările, cu cel ales la locul lui
export async function planse(filme, n, D, { ales, primul }) {
  fs.rmSync(D, { recursive: true, force: true });
  fs.mkdirSync(D, { recursive: true });
  const L = [];
  for (let i = 0; i < n; i++) {
    const f = filme[(i * 5 + 1) % filme.length],
      d = info(f).dur || 0;
    L.push([f, d * (0.08 + 0.84 * ((i * 0.618) % 1))]);
  }
  await Promise.all(L.map(([f, t], i) => (i === ales ? fs.promises.copyFile(primul, `${D}/${i}.jpg`) : unCadru(f, t, `${D}/${i}.jpg`))));
  return L.map((_, i) => `${i}.jpg`);
}
// unde se taie filmarea (dacă a fost deja montată)
export const taieturi = (film) =>
  new Promise((ok) => {
    const p = spawn(ffmpeg(), [
      '-hide_banner',
      '-nostats',
      '-i',
      film,
      '-an',
      '-vf',
      "scale=320:-2,select='gt(scene,0.34)',showinfo",
      '-f',
      'null',
      '-',
    ]);
    let e = '';
    p.stderr.on('data', (d) => (e += d));
    p.on('close', () => ok([...e.matchAll(/pts_time:([\d.]+)/g)].map((m) => +(+m[1]).toFixed(1))));
    p.on('error', () => ok([]));
  });
