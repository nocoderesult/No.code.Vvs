// Câte flori, fire de iarbă și ciuperci cad în fâșia prin care trec eroii episodului „Cine face MUUU?” (CineFace3D.pajiste). Trebuie zero.
// Rulat de studio/kids_check.py: node scripts/pajiste.mjs → {"inauntru":0,"in_fata":…,"flori":…,"inainte":…}
import { build } from "esbuild";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const aici = path.resolve(import.meta.dirname, ".."), loc = mkdtempSync(path.join(tmpdir(), "pajiste-")), out = path.join(loc, "p.mjs");
await build({
  stdin: { contents: `export { pajiste, FASIE, RAZE } from "./src/kids/three/CineFace3D"; export { makeScatter } from "./src/kids/three/WordsShow3D";`, resolveDir: aici, loader: "ts" },
  bundle: true, platform: "node", format: "esm", outfile: out, logLevel: "error", loader: { ".png": "empty", ".jpg": "empty" },
  banner: { js: `import { createRequire } from "node:module"; const require = createRequire(${JSON.stringify(pathToFileURL(path.join(aici, "x.js")).href)});` },
});
const { pajiste, FASIE, RAZE, makeScatter } = await import(pathToFileURL(out).href);
const S = pajiste(4), V = makeScatter(4 * 6.4, [0, 1, 2, 3].map((k) => k * 6.4 + 1.2));
const rau = (Q) => Object.keys(RAZE).reduce((a, k) => a + Q[k].filter((q) => q[1] + RAZE[k](q) > FASIE[0] + 1e-9 && q[1] - RAZE[k](q) < FASIE[1] - 1e-9).length, 0);
console.log(JSON.stringify({ inauntru: rau(S), inainte_inauntru: rau(V), flori: S.flowers.length, inainte: V.flowers.length }));
rmSync(loc, { recursive: true });
