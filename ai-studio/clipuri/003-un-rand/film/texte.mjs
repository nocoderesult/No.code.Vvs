// Scrie ce trebuie verificat la filmul gata, pentru ../../../verifica.py.  node texte.mjs LUCRU IESIRE.json
import fs from 'node:fs';
import path from 'node:path';
const [, , L, iesire] = process.argv,
  { server, browser, deschide } = await import(
    'file://' + path.resolve(process.env.MOTOR || new URL('../../../skill/reclama/motor', import.meta.url).pathname) + '/randeaza.mjs'
  ),
  D = JSON.parse(fs.readFileSync(`${L}/film.json`, 'utf8')),
  spus = {
    A: 'Nu știi să montezi?',
    B: 'Uite cum face Claude o reclamă dintr-un singur mesaj.',
    C: 'Alege cadrele.',
    D: 'Scrie textul.',
    E: 'Și le pune pe muzică.',
    G: 'Concurența ta poate face asta diseară.',
    H: 'Comentează RUN și îți trimit skillul.',
  },
  k = (t) => Math.round(t * 30);
const s = await server({ l: L, f: path.dirname(new URL(import.meta.url).pathname) }),
  b = await browser(),
  { p } = await deschide(b, s, '/f/film.html'),
  T = await p.evaluate(() => window.texte());
await b.close();
s.inchide();
const motiv = 'propoziția vine cuvânt cu cuvânt, pe voce; mare e unul singur';
fs.writeFileSync(
  iesire,
  JSON.stringify(
    {
      cadre: k(D.q.sf),
      texte: T.map((t) => [k(t.a), k(t.b), spus[t.k], Math.round(t.sus), Math.round(t.jos), Math.round(t.lat)]),
      ingaduite: Object.fromEntries(Object.values(spus).map((q) => [q, motiv])),
      // zborurile camerei și tăieturile reclamei sunt voite
      schimbari: [
        [k(D.q.B) - 3, k(D.q.B) + 24],
        [k(D.q.C) - 9, k(D.q.C) + 14],
        [k(D.q.D) - 9, k(D.q.D) + 9],
        [k(D.q.E) - 9, k(D.q.E) + 9],
        [k(D.q.F) - 16, k(D.q.F) + 2],
        ...D.taieturi.map((t) => [k(D.q.F + t) - 8, k(D.q.F + t) + 8]),
        [k(D.q.G) - 2, k(D.q.G) + 32],
        [k(D.q.H) - 6, k(D.run) + 6],
        [k(D.q.I) - 2, k(D.q.sf)],
      ],
    },
    null,
    1,
  ),
);
console.log(T.map((t) => `${t.k} ${t.sus.toFixed(0)}–${t.jos.toFixed(0)} lat ${t.lat.toFixed(0)}`).join('\n'));
