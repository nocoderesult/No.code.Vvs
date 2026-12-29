// Pune scenele una după alta, după planul din /l/plan.json. window.gata → durata; window.seek(t) → desenează exact cadrul de la t.
import { W, H, FPS, C, renderer, fonturi, Monograma, finisaj, cl } from '/m/st.js';
import * as S from '/m/scene.js';
import { Aprinde, Aproape, Afis } from '/m/produs.js';
const TIP = {
  schita: S.Schita,
  compas: S.Compasul,
  macheta: S.Macheta,
  lumina: S.Lumina,
  beat: S.Beat,
  plansa: S.Plansa,
  oferta: S.Oferta,
  final: S.FinalST,
  aprinde: Aprinde,
  aproape: Aproape,
  afis: Afis,
};
const v = document.getElementById('c').getContext('2d'),
  gl = document.createElement('canvas'),
  foaie = document.createElement('canvas'),
  x = foaie.getContext('2d'),
  medie = document.createElement('canvas'),
  m = medie.getContext('2d');
for (const c of [foaie, medie]) {
  c.width = W;
  c.height = H;
}
let sc, P, A, r;
window.gata = (async () => {
  [P] = await Promise.all([fetch('/l/plan.json').then((q) => q.json()), fonturi(), S.fontMare()]);
  r = renderer(gl);
  A = { M: new Monograma(await (await fetch('/m/monograma.json')).json()), r, gl, P };
  sc = [];
  for (const d of P.scene) {
    const K = TIP[d.tip];
    if (!K) throw new Error('Scenă necunoscută: ' + d.tip);
    const s = new K(A, d, sc.at(-1));
    s.t0 = d.t0;
    s.dur = d.dur;
    s.tip = d.tip;
    sc.push(s);
  }
  for (const s of sc) {
    await s.f?.masoara();
    await s.pregateste?.();
  }
  return P.dur;
})();
window.repere = () => sc.map((s) => ({ tip: s.tip, t0: s.t0, dur: s.dur, repere: s.repere }));
const una = async (t) => {
  const s = sc.findLast((q) => t >= q.t0 - 1e-6) || sc[0];
  x.globalAlpha = 1;
  x.globalCompositeOperation = 'source-over';
  x.filter = 'none';
  x.setTransform(1, 0, 0, 1, 0, 0);
  x.fillStyle = C.noapte;
  x.fillRect(0, 0, W, H);
  await s.desen(x, gl, r, t - s.t0);
  if (P.semn !== false && !s.farasemn) S.semn(x, A.M, 0.82 * (s.semnul?.(t - s.t0) ?? 1));
  return s;
};
// pe mișcările repezi se desenează mai multe poziții în același cadru, ca la o cameră adevărată
window.seek = async (t) => {
  const s = sc.findLast((q) => t >= q.t0 - 1e-6) || sc[0],
    K = window.schita ? 1 : s.repede?.(t - s.t0) || 1;
  for (let k = 0; k < K; k++) {
    const tt = Math.min(t + (k * 0.5) / K / FPS, s.t0 + s.dur - 1e-4);
    await una(tt);
    m.globalAlpha = 1 / (k + 1);
    m.drawImage(foaie, 0, 0);
  }
  v.globalAlpha = 1;
  v.globalCompositeOperation = 'source-over';
  v.filter = 'none';
  v.drawImage(medie, 0, 0);
  if (!s.farafinisaj) finisaj(v, Math.round(t * FPS));
};
