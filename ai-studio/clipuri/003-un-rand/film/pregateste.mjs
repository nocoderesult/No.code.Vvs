// Strânge tot ce-i trebuie filmului într-un dosar de lucru.  node pregateste.mjs LUARE(dosarul cu reclama.mp4, reclama.json, vezi-1.jpg) FILMARI VOCE LUCRU
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
const [, , R, FILMARI, VOCE, L] = process.argv,
  AICI = path.dirname(new URL(import.meta.url).pathname),
  ff = (...a) => execFileSync('ffmpeg', ['-y', '-v', 'error', ...a.map(String)]),
  M = JSON.parse(fs.readFileSync(`${AICI}/montaj.json`, 'utf8')),
  B = 60 / 117,
  b = (n) => +(n * B).toFixed(4);
const P = JSON.parse(fs.readFileSync(`${R}/reclama.json`, 'utf8')),
  batai = { schita: 4, compas: 4, macheta: 6, lumina: 5, oferta: 5 },
  S = P.scene.filter((s) => s.tip !== 'final'),
  taieturi = [];
let n = 0;
for (const s of S) {
  taieturi.push(b(n));
  n += s.batai || batai[s.tip];
}
const reclama = b(n);
const q = Object.fromEntries(Object.entries(M.batai).map(([k, v]) => [k, b(v)]));
Object.assign(q, { G: b(M.batai.F + n), H: b(M.batai.F + n + M.concurenta), I: b(M.batai.F + n + M.concurenta + M.run) });
q.sf = +(q.I + M.final).toFixed(4);
// vocea: fiecare replică la locul ei
const vo = JSON.parse(fs.readFileSync(`${VOCE}/voce.json`, 'utf8')),
  loc = [0.1, q.B - 0.04, q.C + 0.04, q.D + 0.04, q.E + 0.04, q.G - 0.12, q.H + B - vo[6].cuv[1][1]];
// terminalul: ecranul după fiecare tastă; scrisul e grăbit cât să intre în replică
const luare = `${AICI}/luari/${M.luare}`,
  st = +fs.readFileSync(luare + '.start', 'utf8'),
  T = fs
    .readFileSync(luare + '.taste', 'utf8')
    .trim()
    .split('\n')
    .map((x) => x - st),
  ta = T.slice(0, -1);
fs.mkdirSync(L, { recursive: true });
execFileSync('node', [`${AICI}/ecran.mjs`, luare, `${L}/ecran.json`, [ta[0] - 0.3, ...ta.map((x) => x + 0.045)].map((x) => x.toFixed(3)).join(',')], {
  stdio: 'inherit',
});
q.t0 = q.B;
q.enter = q.B + M.enter;
const taste = ta.map((x) => +(q.B + M.scris[0] + ((x - ta[0]) / (ta.at(-1) - ta[0])) * (M.scris[1] - M.scris[0])).toFixed(4));
// cadrele reclamei, exact din fișierul ieșit din înregistrare
if (!fs.existsSync(`${L}/r/0001.jpg`)) {
  fs.mkdirSync(`${L}/r`, { recursive: true });
  ff('-i', `${R}/reclama.mp4`, '-t', reclama, '-q:v', 1, '-qmin', 1, `${L}/r/%04d.jpg`);
}
fs.mkdirSync(`${L}/brut`, { recursive: true });
for (const [f, t] of Object.entries(M.brut)) {
  t.forEach((s, i) => ff('-ss', s, '-i', `${FILMARI}/${f}.mp4`, '-frames:v', 1, '-vf', 'scale=720:-2', '-q:v', 2, `${L}/brut/${f}-${i + 1}.jpg`));
  fs.mkdirSync(`${L}/mic/${f}`, { recursive: true });
  ff('-ss', t[1] - 1, '-i', `${FILMARI}/${f}.mp4`, '-frames:v', 70, '-vf', 'fps=30,scale=480:-2', '-q:v', 3, `${L}/mic/${f}/%04d.jpg`);
}
fs.copyFileSync(`${R}/vezi-1.jpg`, `${L}/vezi-1.jpg`);
// unda melodiei, pe bucata care se aude în reclamă
const pcm = spawnSync(
    'ffmpeg',
    ['-v', 'error', '-ss', M.start, '-t', reclama, '-i', M.muzica.replace('$FILMARI', FILMARI), '-ac', 1, '-ar', 12000, '-f', 'f32le', '-'].map(
      String,
    ),
    { maxBuffer: 1 << 28 },
  ).stdout,
  a = new Float32Array(pcm.buffer, pcm.byteOffset, pcm.length >> 2),
  N = 260,
  pas = a.length / N,
  u = Array.from({ length: N }, (_, i) => {
    let s = 0;
    for (let j = Math.floor(i * pas); j < (i + 1) * pas; j++) s += a[j] * a[j];
    return Math.sqrt(s / pas);
  }),
  mx = Math.max(...u);
const { ecrane } = JSON.parse(fs.readFileSync(`${L}/ecran.json`, 'utf8'));
fs.writeFileSync(
  `${L}/film.json`,
  JSON.stringify({
    q,
    bataie: B,
    reclama,
    cadre: fs.readdirSync(`${L}/r`).length,
    taieturi,
    text: S.flatMap((s) => (s.tip === 'oferta' ? [`*${s.titlu}*`, s.rand] : [s.text])), // exact ce a scris Claude în plan
    run: q.H + B,
    cerc: M.cerc,
    taste,
    ecrane,
    unda: u.map((x) => +(x / mx).toFixed(3)),
    voce: loc.map((t, i) => ({ t: +t.toFixed(4), dur: vo[i].dur, cuv: vo[i].cuv })),
  }),
);
console.log('reclama', reclama, 's;', 'repere', q, '\nvocea', loc.map((t, i) => `${t.toFixed(2)}–${(t + vo[i].dur).toFixed(2)}`).join('  '));
