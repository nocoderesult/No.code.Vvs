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
  stdin: { contents: `export { pajiste, FASIE, RAZE, frunza, FRUNZE, SHOW } from "./src/kids/three/CineFace3D"; export { makeScatter } from "./src/kids/three/WordsShow3D";`, resolveDir: aici, loader: "ts" },
  bundle: true, platform: "node", format: "esm", outfile: out, logLevel: "error", loader: { ".png": "empty", ".jpg": "empty" },
  banner: { js: `import { createRequire } from "node:module"; const require = createRequire(${JSON.stringify(pathToFileURL(path.join(aici, "x.js")).href)});` },
});
const { pajiste, FASIE, RAZE, makeScatter, frunza, FRUNZE, SHOW } = await import(pathToFileURL(out).href);
const S = pajiste(4), V = makeScatter(4 * 6.4, [0, 1, 2, 3].map((k) => k * 6.4 + 1.2));
const rau = (Q) => Object.keys(RAZE).reduce((a, k) => a + Q[k].filter((q) => q[1] + RAZE[k](q) > FASIE[0] + 1e-9 && q[1] - RAZE[k](q) < FASIE[1] - 1e-9).length, 0);
// fața, văzută din prim-plan (camera A la animale, M la cel mic): o frunză mai aproape decât ea, în conul ei, o acoperă
const min = (a, b) => a.map((v, i) => v - b[i]), lung = (a) => Math.hypot(...a), dot = (a, b) => a.reduce((x, v, i) => x + v * b[i], 0);
let peFata = 0;
for (let seed = 1; seed <= 4; seed++) {
  const mic = seed === 4, F = mic ? [SHOW[0], 0.62, SHOW[1] + 0.45] : [SHOW[0], 1.3, SHOW[1] + 0.4], R = mic ? 0.42 : 0.5;
  for (let f = 11; f <= 30; f++) {
    const u = f / 60, C = mic ? [SHOW[0] - 0.1, 0.95, 4.75 - 0.3 * u] : [SHOW[0] - 0.12, 1.25, 5.75 - 0.35 * u], d = min(F, C);
    for (let i = 0; i < FRUNZE; i++) {
      const { pos, s } = frunza(i, f, seed), e = min(pos, C);
      if (lung(e) < lung(d) && Math.acos(dot(d, e) / lung(d) / lung(e)) < Math.asin(R / lung(d)) + Math.asin((0.12 * s) / lung(e))) peFata++;
    }
  }
}
console.log(JSON.stringify({ inauntru: rau(S), pe_fata: peFata, inainte_inauntru: rau(V), flori: S.flowers.length, inainte: V.flowers.length }));
rmSync(loc, { recursive: true });
