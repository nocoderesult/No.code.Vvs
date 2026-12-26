// Desenează filmul.  node randeaza.mjs LUCRU SUNET.wav IESIRE.mp4 [pagini] [de la, până la]     (MOTOR: folderul motor/ al skillului instalat)
import path from 'node:path';
const [, , L, sunet, iesire, pagini, de, pana] = process.argv,
  M = path.resolve(process.env.MOTOR || new URL('../../../skill/reclama/motor', import.meta.url).pathname),
  { randeaza } = await import(`file://${M}/randeaza.mjs`);
const q = await randeaza({
  pagina: '/f/film.html',
  iesire,
  sunet,
  radacini: { l: L, f: path.dirname(new URL(import.meta.url).pathname) },
  pagini: +pagini || 4,
  ...(pana && { de: +de, pana: +pana }),
  spune: console.log,
});
console.log(`${q.cadre} cadre, ${q.secunde.toFixed(2)} s, randat în ${Math.round(q.timp)} s`);
