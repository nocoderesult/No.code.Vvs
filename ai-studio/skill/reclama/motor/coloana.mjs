// Coloana sonoră a reclamei: muzica (tăiată pe bătaie și înfundată cât e doar desen) și efectele, puse la reperele scenelor.
import { spawnSync } from 'node:child_process';
import { ffmpeg } from './unelte.mjs';
import { tema } from './tema.mjs';
import {
  SR,
  Banda,
  varf,
  filtru,
  capete,
  semanta,
  lampa,
  creion,
  bum,
  lovitura,
  clinchet,
  sclipire,
  suflu,
  marker,
  obturator,
  bloc,
  clic,
  urcare,
  final,
} from './sunet.mjs';
export const citeste = (f, de, dur) => {
  const q = spawnSync(ffmpeg(), ['-v', 'error', '-ss', de, '-t', dur, '-i', f, '-ac', 2, '-ar', SR, '-f', 'f32le', '-'].map(String), {
    maxBuffer: 1 << 30,
  });
  if (q.status) throw new Error('Nu pot citi ' + f);
  const x = new Float32Array(q.stdout.buffer, q.stdout.byteOffset, q.stdout.length >> 2),
    n = x.length >> 1,
    l = new Float32Array(n),
    r = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    l[i] = x[2 * i];
    r[i] = x[2 * i + 1];
  }
  return { l, r };
};
const lin = (P, t) => {
  if (t <= P[0][0]) return P[0][1];
  for (let i = 1; i < P.length; i++)
    if (t < P[i][0]) {
      const [a, x] = P[i - 1],
        [b, y] = P[i];
      return x + ((y - x) * (t - a)) / (b - a || 1);
    }
  return P.at(-1)[1];
};
// scene: [{tip, t0, dur, repere}] cum le dă pagina
export function coloana({ scene, dur, muzica, start = 0, bataie = 60 / 117, iesire, volum = -9.5, tinta = -14 }) {
  semanta(11);
  const B = new Banda(dur);
  const taie = [[0, Math.log(16000)]],
    tare = [[0, 0]];
  const pr = (t, f) => taie.push([t, Math.log(f)]),
    vo = (t, v) => tare.push([t, v]);
  for (const [k, { tip, t0, dur: D, repere: r = {} }] of scene.entries()) {
    const pune = (t, s, v, p = 0) => B.pune(t0 + t, varf(s, v), 0, p);
    if (tip === 'schita') {
      taie.length = t0 < 0.1 ? 0 : taie.length;
      pr(t0, 420);
      pr(t0 + r.lama - 0.05, 700);
      pr(t0 + r.lama + 0.14, 16000);
      pune(r.creion[0], creion(r.creion[1] - r.creion[0], 11), -15, -0.12);
      pune(r.lama - 0.42, suflu(0.62, 380, 5200, 0.7), -13);
      pune(r.lama + 0.02, lovitura(0.6), -7);
      pune(r.lama + 0.02, sclipire(0.45), -17, 0.2);
    }
    if (tip === 'compas') {
      pr(t0 - 0.01, 16000);
      pr(t0 + 0.02, 520);
      pr(t0 + r.deschide - 0.04, 900);
      pr(t0 + r.deschide + 0.12, 16000);
      pune(r.vine, clic(1900), -13);
      pune(r.vine + 0.05, bloc(120), -13);
      pune(r.trage[0], creion(r.trage[1] - r.trage[0], 3), -15, 0.1);
      pune(r.deschide - 0.34, suflu(0.5, 300, 3800, 0.72), -14);
      pune(r.deschide, lovitura(0.6), -7);
      pune(r.deschide + 0.03, sclipire(0.4), -18);
    }
    if (tip === 'macheta') {
      pr(t0, 16000);
      pune(r.iese, lovitura(0.5), -9);
      pune(r.zbor[0] - 0.16, suflu(r.zbor[1] - r.zbor[0] + 0.32, 180, 2100, 0.56), -9);
      pune((r.zbor[0] + r.zbor[1]) / 2 - 0.1, suflu(0.42, 700, 220, 0.4), -15, -0.5);
      pune(r.ajunge - 0.06, bum(1.6, 40), -7);
      pune(r.ajunge, bloc(78), -9);
      pune(r.ajunge + 0.12, sclipire(0.4), -18, 0.2);
    }
    if (tip === 'lumina') {
      pr(t0 - 0.01, 16000);
      pr(t0 + 0.01, 260);
      vo(t0 - 0.01, 0);
      vo(t0 + 0.01, -13);
      vo(t0 + r.aprinde, -13);
      vo(t0 + r.aprinde + 0.06, 0);
      pr(t0 + r.aprinde, 300);
      pr(t0 + r.trece, 900);
      pr(t0 + r.gata, 16000);
      pune(0, clic(1200), -11);
      pune(r.aprinde, lampa(), -8);
      pune(r.gata - 0.8, urcare(0.8), -15);
      pune(r.gata, lovitura(0.7), -6);
    }
    if (tip === 'beat') {
      pr(t0, 16000);
      r.taie.forEach((t, i) => {
        pune(t, obturator(), -15, i % 2 ? 0.35 : -0.35);
        pune(t, i ? bloc(105) : lovitura(0.7), i ? -14 : -6);
      });
      pune(0.02, sclipire(0.45), -17, 0.2);
    }
    if (tip === 'plansa') {
      pr(t0, 16000);
      for (let i = 0; i < 7; i++) pune(r.apar[0] + (i * (r.apar[1] - r.apar[0])) / 6.5, obturator(), -17 + (i % 2) * 2, ((i % 3) - 1) * 0.4);
      pune(r.cerc, marker(D * 0.2), -14);
      pune(r.intra - 0.1, suflu(D * 0.3, 260, 3000, 0.8), -12);
      pune(D - 0.02, lovitura(0.5), -8);
    }
    if (tip === 'oferta') {
      pr(t0, 16000);
      pune(r.titlu, creion(0.4, 6), -19, -0.2);
      pune(r.titlu + 0.14, sclipire(0.5), -16);
      pune(r.rand, clinchet(1760, 1.2), -20, 0.25);
      if (r.buton) pune(r.buton, clic(1500), -13);
    }
    if (tip === 'aprinde') {
      // întâi se aude ca de afară; când se aprinde lumina, intră tot
      pr(t0, 320);
      pr(t0 + r.aprinde - 0.35, 620);
      pr(t0 + r.aprinde + 0.03, 16000);
      vo(t0, -7);
      vo(t0 + r.aprinde - 0.05, -7);
      vo(t0 + r.aprinde + 0.03, 0);
      pune(r.aprinde - 0.5, urcare(0.5), -19);
      pune(r.aprinde - 0.02, lampa(), -10);
      pune(r.aprinde, lovitura(0.7), -6);
    }
    if (tip === 'aproape') {
      pr(t0, 16000);
      r.taie.forEach((t, i) => {
        pune(t, i ? bloc(98) : lovitura(0.55), i ? -12 : -8);
        pune(t, suflu(0.24, 900, 260, 0.3), -21, i % 2 ? 0.3 : -0.3);
      });
    }
    if (tip === 'afis') {
      pr(t0, 16000);
      pune(0, lovitura(0.6), -7);
      if (r.rand) pune(r.rand, clinchet(1320, 1.1), -24, -0.2);
      if (k === scene.length - 1) {
        // cu ea se termină reclama: muzica se stinge, nu se taie
        vo(t0 + D - 1.1, 0);
        vo(t0 + D - 0.3, -10);
        vo(t0 + D, -34);
      }
    }
    if (tip === 'final') {
      pr(t0 - 0.02, 16000);
      pr(t0 + 0.05, 240);
      vo(t0 - 0.02, 0);
      vo(t0 + 0.1, -9);
      vo(t0 + D * 0.8, -14);
      vo(t0 + D, -40);
      final(B, t0, 2);
    }
  }
  {
    const m = muzica ? citeste(muzica, Math.max(0, start), dur + 0.05) : tema(dur, bataie);
    let e = 0;
    for (const v of m.l) e += v * v;
    const g = 10 ** ((volum - 10 * Math.log10(e / m.l.length + 1e-9) - 3) / 20);
    taie.sort((a, b) => a[0] - b[0]);
    tare.sort((a, b) => a[0] - b[0]);
    let k = 0,
      fc = 16000;
    filtru(
      m,
      'jos',
      (t) => {
        if (k++ % 32 === 0) fc = Math.exp(lin(taie, t));
        return fc;
      },
      0.75,
    );
    for (let i = 0; i < m.l.length; i++) {
      const q = g * 10 ** (lin(tare, i / SR) / 20);
      m.l[i] *= q;
      m.r[i] *= q;
    }
    capete(m, start > 0.01 ? 0.004 : 0.001, 0.12);
    B.pune(0, m);
  }
  return B.scrie(iesire, { tinta, iesire: 0.12 });
}
