// Blup din browser (src/kids/three/blupJeleu.ts) față de Blup din filme (blender/blup.py): cifrele lui, scoase în aceleași puncte în care
// studio/kids_check.py le socotește și cu formulele din Blender. Un singur corp peste tot (GRESELI 2.116).
// Rulat de studio/kids_check.py: node scripts/jeleu.mjs → {"puncte":[…],"corp":[…],"gura":{…},"umar":{…},"ochi":…,"inalt":…,"fete":{…}}
import { build } from "esbuild";
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { pathToFileURL } from "node:url";

const aici = path.resolve(import.meta.dirname, ".."), loc = mkdtempSync(path.join(tmpdir(), "jeleu-")), out = path.join(loc, "j.mjs");
await build({
  stdin: { contents: `export * from "./src/kids/three/blupJeleu"; export { FETE } from "./src/kids/three/BlupMesh";`, resolveDir: aici, loader: "ts" },
  bundle: true, platform: "node", format: "esm", outfile: out, logLevel: "error",
  banner: { js: `import { createRequire } from "node:module"; const require = createRequire(${JSON.stringify(pathToFileURL(path.join(aici, "x.js")).href)});` },
});
const J = await import(pathToFileURL(out).href);
const puncte = [];
for (let x = -1.2; x <= 1.21; x += 0.3) for (let y = -1.1; y <= 1.11; y += 0.55) for (let z = -0.2; z <= 2.21; z += 0.3) puncte.push([x, y, z].map((v) => +v.toFixed(3)));
const gura = Object.entries(J.FETE).map(([nume, F]) => ({ nume, F, d: puncte.map(([x, , z]) => J.gura2d(x * 0.3, z, F)) }));
const umar = [[-1, 0.2, 0], [1, 0.84, 0], [1, 0.95, 0.4]].map(([s, lift, fwd]) => ({ s, lift, fwd, p: J.umar(s, { lift, fwd }) }));
const T = J.trup(J.FETE.wow, [{ lift: 0.9, fwd: 0 }, { lift: 0.9, fwd: 0 }]);
// găuri: fiecare muchie a pielii e a exact două triunghiuri; altfel prin gură se vede iarba (GRESELI 2.118)
const muchii = new Map();
for (let i = 0; i < T.ni; i += 3) for (let k = 0; k < 3; k++) {
  const [a, b] = [T.idx[i + k], T.idx[i + ((k + 1) % 3)]], c = a < b ? `${a}_${b}` : `${b}_${a}`;
  muchii.set(c, (muchii.get(c) ?? 0) + 1);
}
console.log(JSON.stringify({ puncte, corp: puncte.map(([x, y, z]) => J.corp(x, y, z)), gura, umar, ochi: J.OCHI, inalt: J.INALT, fete: J.FETE, gauri: [...muchii.values()].filter((n) => n < 2).length, triunghiuri: T.ni / 3 }));
rmSync(loc, { recursive: true });
