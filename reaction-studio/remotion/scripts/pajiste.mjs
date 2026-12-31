// Episodul „Cine face MUUU?” (CineFace3D): câte flori, fire de iarbă și ciuperci cad în fâșia prin care trec eroii (pajiste) și de câte ori
// trece o frunză prin fața celui care tocmai a sărit din tufiș (frunza). Trebuie zero la amândouă.
// Mai verifică și dacă eroii trec unul prin altul (ating) și dacă din tufiș se vede botul (botul).
// Rulat de studio/kids_check.py: node scripts/pajiste.mjs → {"inauntru":0,"pe_fata":0,"flori":…,"inainte":…}
import { build } from "esbuild";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const aici = path.resolve(import.meta.dirname, ".."), loc = mkdtempSync(path.join(tmpdir(), "pajiste-")), out = path.join(loc, "p.mjs");
await build({
  stdin: { contents: `export { pajiste, FASIE, RAZE, frunza, FRUNZE, SHOW, PLANURI, OCHI, ivire, leganat, miscari } from "./src/kids/three/CineFace3D"; export { corp, umar } from "./src/kids/three/blupJeleu"; export { makeScatter, BUSH_S, BUSH_Z } from "./src/kids/three/WordsShow3D"; export { CREASTA } from "./src/kids/three/ToyWorld";`, resolveDir: aici, loader: "ts" },
  bundle: true, platform: "node", format: "esm", outfile: out, logLevel: "error", loader: { ".png": "empty", ".jpg": "empty" },
  banner: { js: `import { createRequire } from "node:module"; const require = createRequire(${JSON.stringify(pathToFileURL(path.join(aici, "x.js")).href)});` },
});
const { pajiste, FASIE, RAZE, makeScatter, frunza, FRUNZE, SHOW, PLANURI, OCHI, ivire, leganat, miscari, corp, umar, BUSH_S, BUSH_Z, CREASTA } = await import(pathToFileURL(out).href);
const S = pajiste(4), V = makeScatter(4 * 6.4, [0, 1, 2, 3].map((k) => k * 6.4 + 1.2));
const rau = (Q) => Object.keys(RAZE).reduce((a, k) => a + Q[k].filter((q) => q[1] + RAZE[k](q) > FASIE[0] + 1e-9 && q[1] - RAZE[k](q) < FASIE[1] - 1e-9).length, 0);
// fața, văzută din planurile de după răspuns (B și A la animale, M la cel mic): o frunză mai aproape decât ea, în conul ei, o acoperă
const min = (a, b) => a.map((v, i) => v - b[i]), lung = (a) => Math.hypot(...a), dot = (a, b) => a.reduce((x, v, i) => x + v * b[i], 0);
let peFata = 0;
for (let seed = 1; seed <= 4; seed++) {
  const mic = seed === 4, F = mic ? [SHOW[0], 0.62, SHOW[1] + 0.45] : [SHOW[0], 1.3, SHOW[1] + 0.4], R = mic ? 0.42 : 0.5;
  for (const plan of mic ? ["M"] : ["B", "A"]) for (let f = 11; f <= 30; f++) {
    const C = PLANURI[plan](f / 60).pos, d = min(F, C);
    for (let i = 0; i < FRUNZE; i++) {
      const { pos, s } = frunza(i, f, seed), e = min(pos, C);
      if (lung(e) < lung(d) && Math.acos(dot(d, e) / lung(d) / lung(e)) < Math.asin(R / lung(d)) + Math.asin((0.12 * s) / lung(e))) peFata++;
    }
  }
}
// din tufiș nu se vede ciocul sau botul (ar fi răspunsul înaintea întrebării, GRESELI 2.115 și 2.121), dar ochii se văd la fiecare ivire. La fiecare
// animal, în prima rundă și în celelalte, la fiecare cadru, cu glasul stins și la maximum: din camera adevărată, fiecare punct al botului care
// iese din cap trebuie acoperit de tufiș, oricum s-ar legăna el. CAP și BOT = elipsoidele din Animals3D.tsx: x, y, z, apoi razele
const CAP = { dog: [0, 1.18, 0.05, 0.56, 0.5, 0.52], chicken: [0, 1.2, 0.16, 0.36, 0.36, 0.36], pig: [0, 1.06, 0.2, 0.5, 0.45, 0.47], cow: [0, 1.22, 0.24, 0.47, 0.44, 0.43], cat: [0, 1.1, 0.06, 0.5, 0.43, 0.45],
  duck: [0, 1.13, 0.14, 0.38, 0.38, 0.38], horse: [0, 1.38, 0.4, 0.37, 0.39, 0.38], lion: [0, 1.2, 0.08, 0.43, 0.41, 0.4], elephant: [0, 1.26, 0.25, 0.5, 0.47, 0.46] };
const BOT = { dog: [[0, 1.04, 0.43, 0.28, 0.2, 0.22], [0, 1.14, 0.65, 0.09, 0.063, 0.07]], chicken: [[0, 1.2, 0.5, 0.1, 0.09, 0.2]], pig: [[0, 0.98, 0.63, 0.18, 0.18, 0.1]], cow: [[0, 1.05, 0.57, 0.36, 0.24, 0.22]],
  cat: [[0, 1.03, 0.5, 0.045, 0.032, 0.03], [0, 0.97, 0.44, 0.17, 0.075, 0.075]], duck: [[0, 1.09, 0.52, 0.17, 0.055, 0.19]], horse: [[0, 1.2, 0.73, 0.28, 0.22, 0.22]],
  lion: [[0, 1.15, 0.48, 0.07, 0.05, 0.04], [0, 1.07, 0.41, 0.18, 0.08, 0.08]], elephant: [[0, 1.16, 0.67, 0.085, 0.085, 0.085], [0, 1.0, 0.82, 0.085, 0.085, 0.085], [0, 0.91, 0.9, 0.09, 0.09, 0.09], [0, 1.07, 1.08, 0.09, 0.09, 0.09]] };
const MARE = 0.9, SUS = CREASTA.map(([x, y, z, r]) => ({ c: [x, y, z].map((v) => v * BUSH_S), r: r * BUSH_S }));
const puncteBot = Object.fromEntries(Object.keys(OCHI).map((slug) => [slug, BOT[slug].flatMap((e) => {
  const o = [];
  for (let i = 0; i < 24; i++) for (let j = 0; j <= 6; j++) {
    const a = (i / 24) * 2 * Math.PI, b = (j / 6) * (Math.PI / 2), q = [e[0] + e[3] * Math.cos(b) * Math.cos(a), e[1] + e[4] * Math.sin(b), e[2] + e[5] * Math.cos(b) * Math.sin(a)], k = CAP[slug];
    if (Math.sin(a) >= -0.01 && ((q[0] - k[0]) / k[3]) ** 2 + ((q[1] - k[1]) / k[4]) ** 2 + ((q[2] - k[2]) / k[5]) ** 2 > 1) o.push(q);
  }
  return o;
})]));
// acoperit = dreapta de la cameră la punct trece întâi printr-o bilă de sus a tufișului (rotit cu „rul” în jurul bazei); sub 1 e în bilele de jos
const acoperit = (Cam, Pt, rul) => Pt[1] < 1 || SUS.some(({ c, r }) => {
  const m = [c[0] * Math.cos(rul) - c[1] * Math.sin(rul), c[0] * Math.sin(rul) + c[1] * Math.cos(rul), c[2] + BUSH_Z], d = min(Pt, Cam), L = lung(d), n = d.map((v) => v / L), t = dot(min(m, Cam), n);
  const h2 = r * r - (lung(min(m, Cam)) ** 2 - t * t);
  return h2 > 0 && t - Math.sqrt(h2) < L;
});
let botul = 0, cadreOchi = 99;
const cine = {};
for (const slug of Object.keys(OCHI)) for (const [prima, r] of [[true, { snd: 1, rv: 60 }], [false, { snd: 170, rv: 240 }]]) {
  const vazut = [0, 0, 0];
  for (let f = prima ? 0 : r.snd; f < r.rv; f++) for (const tare of [0, 1]) {
    const i = Math.floor((f - r.rv + 47) / 15), t = i < 0 ? tare : 0, u = Math.max(0, Math.min(1, (f - r.snd) / (r.rv - r.snd))), Cam = PLANURI.Q(u * u * (3 - 2 * u)).pos;
    const a = ivire(slug, f, r, 15, prima, t), rul = 0.05 * leganat(f, r, 15, t), lume = ([x, y, z]) => [a.x + MARE * (x * Math.cos(a.rot) + z * Math.sin(a.rot)), a.y + MARE * y, a.z + MARE * (z * Math.cos(a.rot) - x * Math.sin(a.rot))];
    const afara = puncteBot[slug].filter((q) => [-rul, 0, rul].some((R) => !acoperit(Cam, lume(q), R))).length;
    if (afara) { botul++; cine[slug] = [...(cine[slug] ?? []), `${f}:${afara}`].slice(-4); }
    if (!tare && i >= 0) vazut[Math.min(2, i)] += [-0.17, 0.17].some((x) => !acoperit(Cam, lume([x, OCHI[slug] + 0.03, CAP[slug][2] + 0.4]), 0));
  }
  if (Math.min(...vazut) < cadreOchi) { cadreOchi = Math.min(...vazut); cine.ochi = `${slug}: ${vazut}`; }
}
// nimeni nu trece prin nimeni (GRESELI 2.123): la fiecare cadru, la toate animalele, puncte de pe trupul, capul, botul și urechile fiecăruia față de
// trupul lui Blup (chiar formula lui) și față de trupurile și capetele celorlalți. Se numără doar ce se vede în cadru.
const TRUP = { dog: [0, 0.5, -0.1, 0.42, 0.4, 0.47], chicken: [0, 0.64, -0.05, 0.56, 0.55, 0.6], pig: [0, 0.58, -0.12, 0.58, 0.5, 0.64], cow: [0, 0.64, -0.12, 0.6, 0.53, 0.68], cat: [0, 0.47, -0.08, 0.4, 0.44, 0.42],
  duck: [0, 0.56, -0.05, 0.5, 0.45, 0.58], horse: [0, 0.66, -0.1, 0.5, 0.43, 0.62], lion: [0, 0.5, -0.1, 0.42, 0.42, 0.5], elephant: [0, 0.66, -0.15, 0.6, 0.54, 0.7] };
const MARGINI = { elephant: [[-0.62, 1.3, 0.1, 0.36, 0.42, 0.06], [0.62, 1.3, 0.1, 0.36, 0.42, 0.06]], lion: [[0, 1.2, -0.02, 0.66, 0.64, 0.2]] };
const MIC = [0, 0.86, 0, 0.93, 0.86, 0.86], MIC_S = 0.5, BLUP = { z: 1.0, s: 0.82, m: 0.92 };
const forme = (slug) => (slug === "mic" ? [MIC] : [TRUP[slug], CAP[slug], ...BOT[slug], ...(MARGINI[slug] ?? [])]);
const sfera = Array.from({ length: 11 }, (_, i) => Array.from({ length: 16 }, (_, j) => [Math.sin((i / 10) * Math.PI) * Math.cos((j / 16) * 2 * Math.PI), Math.cos((i / 10) * Math.PI), Math.sin((i / 10) * Math.PI) * Math.sin((j / 16) * 2 * Math.PI)])).flat();
// momentele rundelor vin din kids_cine_face.runde(): [[s, snd, rv, ex], …, total]
const DATE = JSON.parse(process.argv[2] ?? "[[0,1,60,120],[120,170,240,300],[300,350,420,480],[480,530,600,690],810]"), TOTAL = DATE.at(-1);
const RUNDE = DATE.slice(0, -1).map(([s, snd, rv, ex], i) => ({ s, snd, rv, name: rv + 6, again: rv + (i < 3 ? 34 : 6), ex }));
const sunet = { audio: "", duration: 1, amp: Array(60).fill(0.5) };
const vede = (P, cam) => {
  const d = min(cam.at, cam.pos), L = lung(d), w = d.map((v) => v / L), h = Math.hypot(w[0], w[2]), r = [-w[2] / h, 0, w[0] / h], q = min(P, cam.pos), z = dot(q, w), T = Math.tan((19 * Math.PI) / 180);
  return z > 0 && Math.abs(dot(q, r)) < z * T * (9 / 16) && Math.abs(q[1] - (z / L) * d[1]) < z * T;
};
let ating = 0, mana = 0;
const unde = {};
for (const trei of [["cow", "dog", "horse"], ["dog", "cat", "elephant"], ["cat", "duck", "lion"], ["duck", "pig", "chicken"], ["pig", "cow", "dog"], ["cow", "horse", "cat"], ["dog", "elephant", "duck"], ["cat", "lion", "pig"], ["duck", "chicken", "cow"], ["pig", "elephant", "horse"], ["duck", "horse", "elephant"]]) {
  const rounds = [...trei, "mic"].map((slug, i) => ({ ...RUNDE[i], slug, sound: sunet, again_t: sunet })), end = RUNDE.at(-1).ex, total = TOTAL;
  for (let f = 0; f < total; f++) {
    const m = miscari({ rounds, end, total, beat: 15, blup: [] }, f), aer = Math.sin(Math.PI * m.hop), cad = m.hop > 0.85 ? Math.sin(((m.hop - 0.85) / 0.15) * Math.PI) : 0, sy = (1 + 0.1 * aer - 0.15 * cad) * m.turtit, K = BLUP.s * BLUP.m, [cy, ty, cl, tl] = [Math.cos(m.yaw), Math.sin(m.yaw), Math.cos(m.lean), Math.sin(m.lean)], sus = BLUP.s * 0.9 * m.salt * aer * aer;
    // din lume în corpul lui Blup (aplecat, apoi întors) și înapoi; în formule, y e adâncimea, iar fața e spre y negativ
    const inBlup = ([X, Y, Z]) => { const dx = X - m.bX, x1 = dx * cl - Y * tl, y1 = dx * tl + Y * cl, z1 = Z - BLUP.z; return corp((x1 * cy - z1 * ty) / (K / Math.sqrt(sy)), -(x1 * ty + z1 * cy) / (K / Math.sqrt(sy)), (y1 - sus) / (K * sy)) < -0.03; };
    const dinBlup = ([x, y, z]) => { const a = (K / Math.sqrt(sy)) * x, b = -(K / Math.sqrt(sy)) * y, h = K * sy * z + sus, x1 = a * cy + b * ty; return [m.bX + x1 * cl + h * tl, h * cl - x1 * tl, BLUP.z + b * cy - a * ty]; };
    const plan = (P) => { const w0 = min(m.cam.at, m.cam.pos), L = lung(w0), w = w0.map((v) => v / L), h = Math.hypot(w[0], w[2]), r = [-w[2] / h, 0, w[0] / h], s = [r[1] * w[2] - r[2] * w[1], r[2] * w[0] - r[0] * w[2], r[0] * w[1] - r[1] * w[0]], q = min(P, m.cam.pos), z = dot(q, w); return [dot(q, r) / z, dot(q, s) / z, z]; };
    const maini = [-1, 1].map((s, i) => umar(s, m.brate[i]).map((P) => plan(dinBlup(P))));
    const peMana = (P) => { const [x, y, z] = plan(P); return maini.some(([A, B]) => { const d = [B[0] - A[0], B[1] - A[1]], t = Math.max(0.35, Math.min(1, ((x - A[0]) * d[0] + (y - A[1]) * d[1]) / (d[0] ** 2 + d[1] ** 2))); return B[2] < z && Math.hypot(x - A[0] - t * d[0], y - A[1] - t * d[1]) < ((0.175 * K) / B[2]) * 1.05; }); };
    const lume = rounds.map((r, j) => {
      const a = m.who(j);
      if (!a) return null;
      const S = r.slug === "mic" ? MIC_S : MARE, c = Math.cos(a.rot), s = Math.sin(a.rot);
      const du = ([x, y, z]) => [a.pos[0] + S * a.s[0] * (x * c + z * s), a.pos[1] + S * a.s[1] * y, a.pos[2] + S * a.s[2] * (z * c - x * s)];
      const din = (P) => { const X = (P[0] - a.pos[0]) / S / a.s[0], Z = (P[2] - a.pos[2]) / S / a.s[2]; return [X * c - Z * s, (P[1] - a.pos[1]) / S / a.s[1], X * s + Z * c]; };
      return { pct: forme(r.slug).flatMap((e) => sfera.map((q) => du([e[0] + e[3] * q[0], e[1] + e[4] * q[1], e[2] + e[5] * q[2]]))), are: (P) => { const q = din(P); return forme(r.slug).slice(0, 2).some((e) => ((q[0] - e[0]) / e[3]) ** 2 + ((q[1] - e[1]) / e[4]) ** 2 + ((q[2] - e[2]) / e[5]) ** 2 < 0.94); } };
    });
    lume.forEach((A, j) => {
      if (!A) return;
      const nota = (cu, nr) => { ating++; const k = `${trei.concat("mic")[j]}–${cu}`; unde[k] = [...(unde[k] ?? []), `${f}:${nr}`]; };
      const b = A.pct.filter((P) => inBlup(P) && vede(P, m.cam)).length;
      if (b) nota("Blup", b);
      const gura = rounds[j].slug === "mic" || f < rounds[j].rv || f > end + 38 ? [] : BOT[rounds[j].slug].flatMap((e) => sfera.map((q) => [e[0] + e[3] * q[0], e[1] + e[4] * q[1], e[2] + e[5] * q[2]])), S = MARE, W = m.who(j), co = Math.cos(W.rot), si = Math.sin(W.rot);
      const pe = gura.map(([x, y, z]) => [W.pos[0] + S * W.s[0] * (x * co + z * si), W.pos[1] + S * W.s[1] * y, W.pos[2] + S * W.s[2] * (z * co - x * si)]).filter((P) => vede(P, m.cam) && peMana(P)).length;
      if (pe) { mana++; const k = `mâna la gura: ${rounds[j].slug}`; unde[k] = [...(unde[k] ?? []), `${f}:${pe}`]; }
      lume.forEach((B, i) => { if (B && i !== j) { const nr = A.pct.filter((P) => B.are(P) && vede(P, m.cam)).length; if (nr) nota(trei.concat("mic")[i], nr); } });
    });
  }
}
console.log(JSON.stringify({ botul, ochi: cadreOchi, ating, mana, unde: Object.fromEntries(Object.entries(unde).map(([k, v]) => [k, `${v.length} cadre: ${v[0]} … ${v[v.length - 1]}`])), cine, inauntru: rau(S), pe_fata: peFata, inainte_inauntru: rau(V), flori: S.flowers.length, inainte: V.flowers.length }));
rmSync(loc, { recursive: true });
