// Formele în care se transformă Blup. Fiecare contur e reeșantionat la N puncte (aceeași ordine: în sensul acelor
// de ceasornic, de sus), ca transformarea dintr-o formă în alta să fie o simplă interpolare punct cu punct.
export type V2 = [number, number];
export type ShapeName = "blob" | "truck" | "banana" | "dino" | "rocket";
export const N = 144;

const arc = (cx: number, cy: number, r: number, a0: number, a1: number, steps: number): V2[] =>
  Array.from({ length: steps + 1 }, (_, i) => {
    const a = ((a0 + ((a1 - a0) * i) / steps) * Math.PI) / 180;
    return [cx + r * Math.cos(a), cy + r * Math.sin(a)] as V2;
  });

const area = (p: V2[]) => p.reduce((s, a, i) => s + a[0] * p[(i + 1) % p.length][1] - p[(i + 1) % p.length][0] * a[1], 0);

const resample = (poly: V2[], n: number): V2[] => {
  const pts = area(poly) < 0 ? [...poly].reverse() : poly;
  const seg = pts.map((a, i) => {
    const b = pts[(i + 1) % pts.length];
    return Math.hypot(b[0] - a[0], b[1] - a[1]);
  });
  const total = seg.reduce((s, x) => s + x, 0);
  const out: V2[] = [];
  let i = 0;
  let acc = 0;
  for (let k = 0; k < n; k++) {
    const target = (k / n) * total;
    while (acc + seg[i] < target && i < seg.length - 1) {
      acc += seg[i];
      i++;
    }
    const a = pts[i];
    const b = pts[(i + 1) % pts.length];
    const f = seg[i] ? (target - acc) / seg[i] : 0;
    out.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]);
  }
  return out;
};

// aliniază punctul de start cu forma de bază (blob), ca transformarea să nu se „răsucească”
const align = (base: V2[], p: V2[]): V2[] => {
  let best = 0;
  let bestD = Infinity;
  for (let off = 0; off < p.length; off += 2) {
    let d = 0;
    for (let k = 0; k < p.length; k += 4) {
      const q = p[(k + off) % p.length];
      d += (q[0] - base[k][0]) ** 2 + (q[1] - base[k][1]) ** 2;
    }
    if (d < bestD) {
      bestD = d;
      best = off;
    }
  }
  return p.map((_, k) => p[(k + best) % p.length]);
};

const blobRaw: V2[] = Array.from({ length: 120 }, (_, i) => {
  const a = (i / 120) * 2 * Math.PI - Math.PI / 2;
  const c = Math.cos(a);
  const s = Math.sin(a);
  const n = s > 0 ? 3.2 : 2.0; // fundul mai plat, ca o bomboană de jeleu
  const r = 1 / Math.pow(Math.pow(Math.abs(c), n) + Math.pow(Math.abs(s), n), 1 / n);
  return [178 * c * r, 12 + 166 * s * r] as V2;
});

const truckRaw: V2[] = [
  [-250, -70], [80, -70], [80, -175], [185, -175], [250, -85], [250, 110], [212, 110],
  ...arc(150, 118, 62, 0, 180, 16), [88, 110], [-88, 110], ...arc(-150, 118, 62, 0, 180, 16), [-212, 110], [-250, 110],
];

const bananaRaw: V2[] = (() => {
  const top: V2[] = [];
  const bot: V2[] = [];
  const M = 40;
  for (let i = 0; i <= M; i++) {
    const t = i / M;
    const x = -240 + 480 * t;
    const y = 70 - 130 * Math.pow(2 * t - 1, 2);
    const dx = 480;
    const dy = -130 * 2 * (2 * t - 1) * 2;
    const L = Math.hypot(dx, dy);
    const nx = -dy / L;
    const ny = dx / L;
    const w = 100 * Math.pow(Math.sin(Math.PI * t), 0.55) + 8;
    top.push([x - (nx * w) / 2, y - (ny * w) / 2]);
    bot.push([x + (nx * w) / 2, y + (ny * w) / 2]);
  }
  return [...top, ...bot.reverse()];
})();

const dinoRaw: V2[] = [
  [-60, -95], [40, -100], [95, -70], [140, -150], [168, -215], [205, -238], [252, -226], [262, -200], [238, -182], [200, -178],
  [182, -150], [160, -80], [158, 30], [160, 118], [112, 118], [106, 70], [0, 78], [-60, 78], [-62, 120], [-112, 120], [-114, 62],
  [-190, 40], [-300, 30], [-310, 18], [-200, -20], [-150, -70],
];

const rocketRaw: V2[] = [
  [0, -262], [46, -200], [70, -120], [76, 20], [72, 70], [122, 112], [128, 162], [72, 142], [42, 150], [-42, 150], [-72, 142],
  [-128, 162], [-122, 112], [-72, 70], [-76, 20], [-70, -120], [-46, -200],
];

const BLOB = resample(blobRaw, N);
const prep = (p: V2[]) => align(BLOB, resample(p, N));

export type ShapeDef = {
  pts: V2[];
  eyes: { x: number; y: number; s: number };
  fill: string;
  dark: string;
  light: string;
};

export const SHAPES: Record<ShapeName, ShapeDef> = {
  blob: { pts: BLOB, eyes: { x: 0, y: -40, s: 1 }, fill: "#FF4D6D", dark: "#D61F45", light: "#FF9FB2" },
  truck: { pts: prep(truckRaw), eyes: { x: 138, y: -128, s: 0.52 }, fill: "#FF3B30", dark: "#C1121F", light: "#FF7A70" },
  banana: { pts: prep(bananaRaw), eyes: { x: 0, y: 46, s: 0.5 }, fill: "#FFD93B", dark: "#E0A800", light: "#FFF2A6" },
  dino: { pts: prep(dinoRaw), eyes: { x: 214, y: -206, s: 0.42 }, fill: "#35D07F", dark: "#1E9E5A", light: "#9BF0C2" },
  rocket: { pts: prep(rocketRaw), eyes: { x: 0, y: -84, s: 0.5 }, fill: "#F4F7FB", dark: "#C9D3DF", light: "#FFFFFF" },
};
