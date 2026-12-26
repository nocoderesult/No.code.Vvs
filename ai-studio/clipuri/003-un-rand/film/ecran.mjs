// Redă înregistrarea terminalului și scrie ce era pe ecran la momentele cerute.  node ecran.mjs LUARE IESIRE.json t1,t2,…   (fără timpi: arată momentele importante)
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
const cere = createRequire(path.join(process.env.XTERM || process.cwd(), 'x.js')),
  { Terminal } = cere('@xterm/headless'),
  { Unicode11Addon } = cere('@xterm/addon-unicode11');
const [, , L, iesire, ts] = process.argv,
  brut = fs.readFileSync(L + '.log'),
  b = brut.subarray(brut.indexOf(10) + 1),
  start = +fs.readFileSync(L + '.start', 'utf8'),
  taste = fs
    .readFileSync(L + '.taste', 'utf8')
    .trim()
    .split('\n')
    .map((x) => +(x - start).toFixed(3));
let t = 0,
  o = 0;
const E = fs
  .readFileSync(L + '.tim', 'utf8')
  .trim()
  .split('\n')
  .map((l) => {
    const [d, n] = l.split(' ').map(Number);
    t += d;
    o += n;
    return [t, Math.min(o, b.length)];
  });
const term = new Terminal({ cols: 48, rows: 24, allowProposedApi: true, scrollback: 0 });
term.loadAddon(new Unicode11Addon());
term.unicode.activeVersion = '11';
const scrie = (x) => new Promise((ok) => term.write(x, ok));
const cul = (c) => {
  if (c.isFgRGB()) return '#' + c.getFgColor().toString(16).padStart(6, '0');
  return c.isFgPalette() ? c.getFgColor() : null;
};
const ecran = () => {
  const B = term.buffer.active,
    R = [];
  for (let y = 0; y < term.rows; y++) {
    const l = B.getLine(y),
      r = [];
    for (let x = 0; x < term.cols; x++) {
      const c = l.getCell(x);
      if (!c.getWidth()) continue;
      const s = [cul(c), c.isBold() ? 1 : 0, c.isDim() ? 1 : 0, c.isInverse() ? 1 : 0].join('|'),
        q = r.at(-1);
      if (q && q[1] === s) q[0] += c.getChars() || ' ';
      else r.push([c.getChars() || ' ', s]);
    }
    R.push(r);
  }
  return R;
};
if (!ts) {
  console.log(`${E.at(-1)[0].toFixed(1)} s; prima literă la ${taste[0]}, ultima la ${taste.at(-2)}, Enter la ${taste.at(-1)}`);
  process.exit();
}
const O = [];
let k = 0,
  p = 0;
for (const q of ts
  .split(',')
  .map(Number)
  .sort((a, b) => a - b)) {
  while (k < E.length && E[k][0] <= q) {
    await scrie(b.subarray(p, E[k][1]));
    p = E[k++][1];
  }
  O.push({ t: q, rand: ecran() });
}
fs.writeFileSync(iesire, JSON.stringify({ taste, ecrane: O }));
if (process.env.ARATA) for (const e of O) console.log(`--- ${e.t}\n` + e.rand.map((r) => r.map((q) => q[0]).join('')).join('\n'));
