// Cadre de probă, la calitatea filmului.  node cadre.mjs LUCRU FOLDER t1 t2 …     (MOTOR: folderul motor/ al skillului instalat; Q=schita pentru o schiță rapidă)
import fs from 'node:fs';
import path from 'node:path';
const [, , L, out, ...ts] = process.argv,
  aici = path.dirname(new URL(import.meta.url).pathname),
  M = path.resolve(process.env.MOTOR || path.join(aici, '../../../skill/reclama/motor')),
  { server, browser, deschide, cadru } = await import(`file://${M}/randeaza.mjs`),
  s = await server({ l: L, f: aici, v: process.env.F004 || path.join(aici, '../../004-pe-beat/film') }),
  b = await browser();
try {
  const { p, dur, er } = await deschide(b, s, '/f/film.html' + (process.env.Q ? '?' + process.env.Q : ''));
  console.log('durata', dur);
  fs.mkdirSync(out, { recursive: true });
  for (const t of ts) {
    fs.writeFileSync(path.join(out, `${(+t).toFixed(2)}.jpg`), await cadru(p, +t));
    if (er.length) throw new Error(er.join('\n'));
  }
} finally {
  await b.close();
  s.inchide();
}
