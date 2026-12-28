// Desenează filmul.  node randeaza.mjs LUCRU LITERE SUNET.wav IESIRE.mp4 [pagini] [de la, până la]     (secunde; „-” fără sunet; Q=proba pentru o probă rapidă)
// CADRE=folder păstrează cadrele, iar la următoarea randare le face doar pe cele care lipsesc
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
const [, , lucru, litere, sunet, iesire, pagini = 3, de = 0, pana = 1e9] = process.argv,
  aici = path.dirname(new URL(import.meta.url).pathname),
  M = path.resolve(process.env.MOTOR || path.join(aici, '../../../skill/reclama/motor')),
  { server, browser, deschide } = await import(`file://${M}/randeaza.mjs`),
  FPS = 30,
  D = process.env.CADRE || fs.mkdtempSync(path.join(os.tmpdir(), 'cadre6-')),
  T0 = Date.now(),
  s = await server({ f: aici, l: path.resolve(litere), l6: path.resolve(lucru) });
fs.mkdirSync(D, { recursive: true });
let urm = Math.round(de * FPS),
  N = Infinity,
  gata = 0;
const N0 = urm;
await Promise.all(
  Array.from({ length: +pagini }, async () => {
    const b = await browser();
    try {
      const { p, dur, er } = await deschide(b, s, '/f/film.html' + (process.env.Q ? '?' + process.env.Q : ''));
      N = Math.min(Math.round(dur * FPS), Math.round(pana * FPS));
      while (urm < N) {
        const i = urm++,
          f = path.join(D, String(i - N0 + 1).padStart(5, '0') + '.jpg');
        if (fs.existsSync(f)) continue;
        // calitate întreagă și culoare neînjumătățită: singura pierdere e la codarea finală
        const u = await p.evaluate(async (t) => {
          await window.seek(t);
          return document.getElementById('c').toDataURL('image/jpeg', 1).slice(23);
        }, i / FPS);
        fs.writeFileSync(f, Buffer.from(u, 'base64'));
        if (er.length) throw new Error(er.join('\n'));
        if (++gata % 100 === 0) console.log(`${gata} din ${N - N0} cadre, ${Math.round((Date.now() - T0) / 1000)} s`);
      }
    } finally {
      await b.close();
    }
  }),
);
s.inchide();
const q = spawnSync(
  'ffmpeg',
  `-y -v error -framerate ${FPS} -i ${D}/%05d.jpg`
    .split(' ')
    .concat(sunet === '-' ? [] : ['-i', sunet, '-c:a', 'aac', '-b:a', '320k', '-ar', '48000'])
    .concat(['-vf', 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p'])
    .concat(
      '-c:v libx264 -preset slow -crf 14 -maxrate 20M -bufsize 40M -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart'.split(
        ' ',
      ),
    )
    .concat(['-t', ((N - N0) / FPS).toFixed(4), iesire]),
);
if (!process.env.CADRE) fs.rmSync(D, { recursive: true, force: true });
if (q.status) throw new Error('ffmpeg: ' + q.stderr);
console.log(`${N - N0} cadre, ${((N - N0) / FPS).toFixed(2)} s, randat în ${Math.round((Date.now() - T0) / 1000)} s`);
