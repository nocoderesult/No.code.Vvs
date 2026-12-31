// Episodul „Cine face MUUU?” (CineFace3D): câte flori, fire de iarbă și ciuperci cad în fâșia prin care trec eroii (pajiste) și de câte ori
// trece o frunză prin fața celui care tocmai a sărit din tufiș (frunza). Trebuie zero la amândouă.
// Rulat de studio/kids_check.py: node scripts/pajiste.mjs → {"inauntru":0,"pe_fata":0,"flori":…,"inainte":…}
import { build } from "esbuild";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const aici = path.resolve(import.meta.dirname, ".."), loc = mkdtempSync(path.join(tmpdir(), "pajiste-")), out = path.join(loc, "p.mjs");
await build({
  stdin: { contents: `export { pajiste, FASIE, RAZE, frunza, FRUNZE, SHOW, PLANURI, OCHI, ivire, leganat } from "./src/kids/three/CineFace3D"; export { makeScatter, BUSH_S, BUSH_Z } from "./src/kids/three/WordsShow3D"; export { CREASTA } from "./src/kids/three/ToyWorld";`, resolveDir: aici, loader: "ts" },
  bundle: true, platform: "node", format: "esm", outfile: out, logLevel: "error", loader: { ".png": "empty", ".jpg": "empty" },
  banner: { js: `import { createRequire } from "node:module"; const require = createRequire(${JSON.stringify(pathToFileURL(path.join(aici, "x.js")).href)});` },
});
const { pajiste, FASIE, RAZE, makeScatter, frunza, FRUNZE, SHOW, PLANURI, OCHI, ivire, leganat, BUSH_S, BUSH_Z, CREASTA } = await import(pathToFileURL(out).href);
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
console.log(JSON.stringify({ botul, ochi: cadreOchi, cine, inauntru: rau(S), pe_fata: peFata, inainte_inauntru: rau(V), flori: S.flowers.length, inainte: V.flowers.length }));
rmSync(loc, { recursive: true });
