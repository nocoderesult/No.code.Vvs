// Desenează filmul.  node randeaza.mjs LUCRU SUNET.wav IESIRE.mp4 [pagini] [de la, până la] [cadre pe secundă]     (MOTOR: folderul motor/ al skillului instalat)
import path from 'node:path';
const [, , L, sunet, iesire, pagini, de, pana, fps] = process.argv,
  aici = path.dirname(new URL(import.meta.url).pathname),
  M = path.resolve(process.env.MOTOR || path.join(aici, '../../../skill/reclama/motor')),
  { randeaza } = await import(`file://${M}/randeaza.mjs`);
const q = await randeaza({
  pagina: '/f/film.html' + (process.env.Q ? '?' + process.env.Q : ''),
  iesire,
  sunet: sunet === '-' ? undefined : sunet,
  radacini: { l: L, f: aici, v: process.env.F004 || path.join(aici, '../../004-pe-beat/film') },
  pagini: +pagini || 4,
  ...(+pana && { de: +de, pana: +pana }),
  ...(+fps && { fps: +fps }),
  spune: console.log,
});
console.log(`${q.cadre} cadre, ${q.secunde.toFixed(2)} s, randat în ${Math.round(q.timp)} s`);
