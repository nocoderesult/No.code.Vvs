// Corpul lui Blup din filme (blender/blup.py), refăcut la fiecare cadru și aici: aceeași siluetă, aceeași gură scobită cu dinți și
// limbă, aceleași mânuțe topite în corp. Până acum episodul automat avea alt Blup (ochi mici, gură cât un nasture, brațe butuc), iar
// cine îl știa din filme nu-l recunoștea. Tot ce e aici e în coordonatele din Blender: x la dreapta, −y spre privitor, z în sus.
// Doar matematică, fără three.js: se poate verifica și cu node.

export type V3 = [number, number, number];
export type Gura = { open: number; width: number; smile: number; round: number };
export type Brat = { lift: number; fwd: number }; // 0 = atârnă pe lângă corp, 1 = sus, bucuros; fwd = spre privitor
export type Bucata = { pos: Float32Array; nor: Float32Array; idx: Uint32Array; nv: number; ni: number };

export const INALT = 1.95;
const PROF: [number, number][] = [
  [0, 0], [0.62, 0], [0.88, 0.055], [1.02, 0.22], [1.075, 0.5], [1.065, 0.8], [1.0, 1.12], [0.87, 1.42], [0.65, 1.69], [0.35, 1.885], [0, 1.95],
];
const YK = 0.93; // adâncimea față de lățime
export const OCHI = { x: 0.315, z: 1.245, r: [0.255, 0.2, 0.3] as V3 };
const GURA_Z = 0.8;

const c01 = (v: number) => (v < 0 ? 0 : v > 1 ? 1 : v);
const smin = (a: number, b: number, k: number) => {
  const h = c01(0.5 + (0.5 * (b - a)) / k);
  return b + (a - b) * h - k * h * (1 - h);
};
const smax = (a: number, b: number, k: number) => -smin(-a, -b, k);

// ———————————————————— silueta: distanța cu semn în planul (rază, înălțime), pe o grilă fină, ca „_table” ————————————————————
const NR = 95;
const NZ = 155;
const TAB = (() => {
  const p = [[-PROF[1][0], PROF[1][1]], ...PROF, [-PROF[PROF.length - 2][0], PROF[PROF.length - 2][1]]];
  const q: number[][] = [];
  for (let i = 1; i < p.length - 2; i++)
    for (let s = 0; s < 14; s++) {
      const t = s / 14;
      q.push([0, 1].map((k) => 0.5 * (2 * p[i][k] + (-p[i - 1][k] + p[i + 1][k]) * t + (2 * p[i - 1][k] - 5 * p[i][k] + 4 * p[i + 1][k] - p[i + 2][k]) * t * t + (-p[i - 1][k] + 3 * p[i][k] - 3 * p[i + 1][k] + p[i + 2][k]) * t ** 3)));
    }
  q.push(p[p.length - 2]);
  const P = [...q, ...q.slice(1, -1).reverse().map(([x, z]) => [-x, z])];
  const T = new Float32Array(NR * NZ);
  for (let i = 0; i < NR; i++)
    for (let j = 0; j < NZ; j++) {
      const x = i * 0.02;
      const z = -0.5 + j * 0.02;
      let best = 1e9;
      let ins = false;
      for (let k = 0; k < P.length; k++) {
        const [ax, az] = P[k];
        const [bx, bz] = P[(k + 1) % P.length];
        const ex = bx - ax;
        const ez = bz - az;
        const l = ex * ex + ez * ez;
        if (l < 1e-12) continue;
        const t = c01(((x - ax) * ex + (z - az) * ez) / l);
        best = Math.min(best, (x - ax - ex * t) ** 2 + (z - az - ez * t) ** 2);
        if (az > z !== bz > z && x < ((bx - ax) * (z - az)) / (bz - az) + ax) ins = !ins;
      }
      T[i * NZ + j] = (ins ? -1 : 1) * Math.sqrt(best);
    }
  return T;
})();

export const corp = (x: number, y: number, z: number) => {
  const a = Math.min(NR - 1.001, Math.sqrt(x * x + (y / YK) ** 2) / 0.02);
  const b = Math.max(0, Math.min(NZ - 1.001, (z + 0.5) / 0.02));
  const i = a | 0;
  const j = b | 0;
  const u = a - i;
  const v = b - j;
  const k = i * NZ + j;
  return (TAB[k] * (1 - v) + TAB[k + 1] * v) * (1 - u) + (TAB[k + NZ] * (1 - v) + TAB[k + NZ + 1] * v) * u;
};
const elipsoid = (x: number, y: number, z: number, r: V3) => {
  const k0 = Math.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2);
  const k1 = Math.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2);
  return (k0 * (k0 - 1)) / Math.max(k1, 1e-6);
};
const capsula = (x: number, y: number, z: number, a: V3, b: V3, ra: number, rb: number) => {
  const e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
  const t = c01(((x - a[0]) * e[0] + (y - a[1]) * e[1] + (z - a[2]) * e[2]) / (e[0] * e[0] + e[1] * e[1] + e[2] * e[2]));
  return Math.sqrt((x - a[0] - e[0] * t) ** 2 + (y - a[1] - e[1] * t) ** 2 + (z - a[2] - e[2] * t) ** 2) - (ra + (rb - ra) * t);
};

// punctul de pe fața corpului la lățimea x și înălțimea z, cu normala
export const fata = (x: number, z: number): { p: V3; n: V3 } => {
  let lo = 0;
  let hi = 1.3;
  for (let i = 0; i < 26; i++) {
    const m = (lo + hi) / 2;
    if (corp(x, -m, z) < 0) lo = m;
    else hi = m;
  }
  const p: V3 = [x, -lo, z];
  const e = 0.02;
  const g = [corp(x + e, -lo, z) - corp(x - e, -lo, z), corp(x, -lo + e, z) - corp(x, -lo - e, z), corp(x, -lo, z + e) - corp(x, -lo, z - e)];
  const l = Math.hypot(...g);
  return { p, n: g.map((v) => v / l) as V3 };
};

// ———————————————————— gura: distanța (aprox.) la contur, văzută din față ————————————————————
const buze = (x: number, g: Gura) => {
  const u = x / (0.285 * g.width);
  const dep = 0.055 + 0.3 * Math.max(g.open, 0.035);
  const top = GURA_Z + 0.07 + 0.055 * g.smile * u * u;
  return [top, top - dep * Math.sqrt(c01(1 - u * u))];
};
const rotunda = (g: Gura) => {
  const o = Math.max(g.open, 0.035);
  return [0.1 + 0.07 * o, 0.1 + 0.13 * o, GURA_Z - 0.02];
};
export const gura2d = (x: number, z: number, g: Gura) => {
  const [top, bot] = buze(x, g);
  const m = Math.max(z - top, (bot - z) * 0.75, (Math.abs(x) - 0.285 * g.width) * 0.9);
  if (g.round <= 0) return m;
  const [rx, rz, zc] = rotunda(g);
  return m * (1 - g.round) + (Math.sqrt((x / rx) ** 2 + ((z - zc) / rz) ** 2) - 1) * Math.min(rx, rz) * g.round;
};
// aceeași formulă, pentru culoarea gurii: în shader, ca marginea să iasă curată oricât de rară e plasa (uG = deschisă, lățime, zâmbet, rotundă)
export const GLSL_GURA = `
uniform vec4 uG;
float gura(float x, float z) {
  float u = x / (.285 * uG.y), top = ${(GURA_Z + 0.07).toFixed(3)} + .055 * uG.z * u * u, bot = top - (.055 + .30 * max(uG.x, .035)) * sqrt(clamp(1. - u * u, 0., 1.));
  float m = max(max(z - top, (bot - z) * .75), (abs(x) - .285 * uG.y) * .9), o = max(uG.x, .035);
  vec2 r = vec2(.10 + .07 * o, .10 + .13 * o);
  return mix(m, (length(vec2(x, z - ${(GURA_Z - 0.02).toFixed(3)}) / r) - 1.) * min(r.x, r.y), uG.w);
}`;

// ———————————————————— din distanțe, suprafața („surface nets”): câte un punct în fiecare cub pe care îl taie pielea ————————————————————
type Grila = { o: V3; n: V3; h: number; d: Float32Array; des?: [number, number][] }; // „des” = cutia în care se caută cub cu cub (gura): acolo cifrele nu mai sunt distanțe adevărate
const grila = (lim: [number, number][], h: number): Grila => {
  const n = lim.map(([a, b]) => Math.floor((b - a) / h) + 1) as V3;
  return { o: lim.map((l) => l[0]) as V3, n, h, d: new Float32Array(n[0] * n[1] * n[2]) };
};
const umple = (g: Grila, fn: (x: number, y: number, z: number) => number) => {
  let k = 0;
  for (let c = 0; c < g.n[2]; c++) for (let b = 0; b < g.n[1]; b++) for (let a = 0; a < g.n[0]; a++) g.d[k++] = fn(g.o[0] + a * g.h, g.o[1] + b * g.h, g.o[2] + c * g.h);
};
// schimbă distanțele doar într-o cutie (un braț, gura)
const modifica = (g: Grila, lim: [number, number][], fn: (d: number, x: number, y: number, z: number) => number) => {
  const [a0, b0, c0] = lim.map(([v], i) => Math.max(0, Math.floor((v - g.o[i]) / g.h)));
  const [a1, b1, c1] = lim.map(([, v], i) => Math.min(g.n[i] - 1, Math.ceil((v - g.o[i]) / g.h)));
  for (let c = c0; c <= c1; c++)
    for (let b = b0; b <= b1; b++)
      for (let a = a0, k = (c * g.n[1] + b) * g.n[0] + a0; a <= a1; a++, k++) g.d[k] = fn(g.d[k], g.o[0] + a * g.h, g.o[1] + b * g.h, g.o[2] + c * g.h);
};
const proba = (g: Grila, x: number, y: number, z: number) => {
  const u = Math.max(0, Math.min(g.n[0] - 1.001, x));
  const v = Math.max(0, Math.min(g.n[1] - 1.001, y));
  const w = Math.max(0, Math.min(g.n[2] - 1.001, z));
  const i = u | 0;
  const j = v | 0;
  const k = w | 0;
  const a = u - i;
  const b = v - j;
  const c = w - k;
  const X = g.n[0];
  const XY = X * g.n[1];
  const q = k * XY + j * X + i;
  const D = g.d;
  return (
    ((D[q] * (1 - a) + D[q + 1] * a) * (1 - b) + (D[q + X] * (1 - a) + D[q + X + 1] * a) * b) * (1 - c) +
    ((D[q + XY] * (1 - a) + D[q + XY + 1] * a) * (1 - b) + (D[q + XY + X] * (1 - a) + D[q + XY + X + 1] * a) * b) * c
  );
};
// tablourile de lucru, aceleași la fiecare cadru (altfel ar fi câte 6 MB noi de fiecare dată)
const LUCRU: Record<string, Float32Array | Uint32Array | Int32Array> = {};
const lucru = <T extends Float32Array | Uint32Array | Int32Array>(nume: string, C: { new (n: number): T }, n: number): T => {
  const v = LUCRU[nume] as T | undefined;
  return (v && v.length >= n ? v.subarray(0, n) : (LUCRU[nume] = new C(n))) as T;
};
const MUCHII = [0, 1, 0, 2, 0, 4, 1, 3, 1, 5, 2, 3, 2, 6, 3, 7, 4, 5, 4, 6, 5, 7, 6, 7];
export const suprafata = (g: Grila, max: number): Bucata => {
  const [X, Y, Z] = g.n;
  const XY = X * Y;
  const D = g.d;
  const pos = lucru("pos", Float32Array, max * 3);
  const nor = lucru("nor", Float32Array, max * 3);
  const idx = lucru("idx", Uint32Array, max * 7);
  const loc = lucru("loc", Int32Array, D.length).fill(-1);
  const taie = lucru("taie", Int32Array, max);
  const lim = g.h * 2; // mai departe de atât de piele, cubul nu poate fi tăiat
  const cutie = (g.des ?? [[9, -9], [9, -9], [9, -9]]).map(([a, b], i) => [Math.floor((a - g.o[i]) / g.h) - 1, Math.ceil((b - g.o[i]) / g.h) + 1]);
  let nv = 0;
  const col = [0, 1, X, X + 1, XY, XY + 1, XY + X, XY + X + 1];
  for (let c = 0; c < Z - 1; c++)
    for (let b = 0; b < Y - 1; b++)
      for (let a = 0, k = (c * Y + b) * X; a < X - 1; a++, k++) {
        const d0 = D[k];
        // fără „des”, peretele din spate al gurii rămânea cu găuri și prin gură se vedea iarba (GRESELI 2.118)
        if ((d0 > lim || d0 < -lim) && !(a >= cutie[0][0] && a <= cutie[0][1] && b >= cutie[1][0] && b <= cutie[1][1] && c >= cutie[2][0] && c <= cutie[2][1])) continue;
        let m = 0;
        for (let i = 0; i < 8; i++) if (D[k + col[i]] < 0) m |= 1 << i;
        if (m === 0 || m === 255) continue;
        let x = 0;
        let y = 0;
        let z = 0;
        let s = 0;
        for (let e = 0; e < 24; e += 2) {
          const p = MUCHII[e];
          const q = MUCHII[e + 1];
          if (((m >> p) & 1) === ((m >> q) & 1)) continue;
          const dp = D[k + col[p]];
          const t = dp / (dp - D[k + col[q]]);
          x += (p & 1) + ((q & 1) - (p & 1)) * t;
          y += ((p >> 1) & 1) + (((q >> 1) & 1) - ((p >> 1) & 1)) * t;
          z += (p >> 2) + ((q >> 2) - (p >> 2)) * t;
          s++;
        }
        if (nv >= max) throw new Error("blupJeleu: prea multe puncte");
        let px = a + x / s;
        let py = b + y / s;
        let pz = c + z / s;
        // normala din distanțe (la un pas în fiecare parte), apoi punctul e tras exact pe piele
        const gx = proba(g, px + 1, py, pz) - proba(g, px - 1, py, pz);
        const gy = proba(g, px, py + 1, pz) - proba(g, px, py - 1, pz);
        const gz = proba(g, px, py, pz + 1) - proba(g, px, py, pz - 1);
        const l = Math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9;
        const e = Math.max(-0.5, Math.min(0.5, proba(g, px, py, pz) / (l / 2)));
        px -= (gx / l) * e;
        py -= (gy / l) * e;
        pz -= (gz / l) * e;
        pos[nv * 3] = g.o[0] + px * g.h;
        pos[nv * 3 + 1] = g.o[1] + py * g.h;
        pos[nv * 3 + 2] = g.o[2] + pz * g.h;
        nor[nv * 3] = gx / l;
        nor[nv * 3 + 1] = gy / l;
        nor[nv * 3 + 2] = gz / l;
        taie[nv] = k;
        loc[k] = nv++;
      }
  // fiecare muchie tăiată de piele dă un patrulater între cele patru cuburi din jurul ei
  let ni = 0;
  const fete = [[1, X, XY], [X, XY, 1], [XY, 1, X]];
  for (let v = 0; v < nv; v++) {
    const k = taie[v];
    const s0 = D[k] < 0;
    for (const [e, u, w] of fete) {
      if (s0 === D[k + e] < 0) continue;
      const q0 = loc[k];
      const q1 = loc[k - u];
      const q2 = loc[k - u - w];
      const q3 = loc[k - w];
      if (q1 < 0 || q2 < 0 || q3 < 0 || q1 === undefined || q2 === undefined || q3 === undefined) continue;
      if (s0) idx.set([q0, q1, q2, q0, q2, q3], ni);
      else idx.set([q0, q2, q1, q0, q3, q2], ni);
      ni += 6;
    }
  }
  return { pos: pos.slice(0, nv * 3), nor: nor.slice(0, nv * 3), idx: idx.slice(0, ni), nv, ni };
};

// ———————————————————— corpul întreg ————————————————————
const PAS = 0.032;
let _static: Grila | null = null;
const miez = () => {
  if (_static) return _static;
  const g = grila([[-1.66, 1.66], [-1.32, 1.04], [-0.09, 2.18]], PAS);
  const orbite = [-1, 1].map((s) => fata(s * OCHI.x, OCHI.z).p);
  umple(g, (x, y, z) => {
    let d = corp(x, y, z);
    if (d > 0.4 || d < -0.4) return d;
    for (const s of [-1, 1]) d = smin(d, elipsoid(x - s * 0.5, y + 0.7, z - 0.93, [0.24, 0.22, 0.19]), 0.16); // obrajii
    for (const q of orbite) d = smax(d, -elipsoid(x - q[0], y - (q[1] + 0.1), z - q[2], [OCHI.r[0] * 1.1, OCHI.r[1] * 1.1, OCHI.r[2] * 1.1]), 0.05); // orbitele
    return d;
  });
  return (_static = g);
};
export const umar = (s: number, { lift, fwd }: Brat): [V3, V3] => {
  const a = ((-62 + 128 * lift) * Math.PI) / 180;
  const L = 0.56;
  const u: V3 = [s * 0.93, -0.04, 0.74 + 0.1 * lift];
  return [u, [u[0] + s * Math.cos(a) * L, u[1] - 0.1 - 0.42 * fwd, u[2] + Math.sin(a) * L]];
};
export type Trup = Bucata & { ins: Float32Array };
export const trup = (g: Gura, brate: [Brat, Brat]): Trup => {
  const S = miez();
  const cutie: [number, number][] = [[-0.42, 0.42], [-1.2, -0.28], [0.3, 1.1]];
  const G: Grila = { ...S, d: lucru("corp", Float32Array, S.d.length), des: cutie };
  G.d.set(S.d);
  brate.forEach((b, i) => {
    const s = i ? 1 : -1;
    const [p, q] = umar(s, b);
    const lim = [0, 1, 2].map((k) => [Math.min(p[k] - 0.125, q[k] - 0.175) - 0.2, Math.max(p[k] + 0.125, q[k] + 0.175) + 0.2] as [number, number]);
    modifica(G, lim, (d, x, y, z) => smin(d, capsula(x, y, z, p, q, 0.125, 0.175), 0.13));
  });
  modifica(G, cutie, (d, x, y, z) => smax(d, -Math.max(gura2d(x, z, g), -d - 0.24, y + 0.3), 0.028)); // gura, scobită de-adevăratelea
  const m = suprafata(G, 30000);
  const ins = new Float32Array(m.nv);
  for (let i = 0; i < m.nv; i++) ins[i] = corp(m.pos[i * 3], m.pos[i * 3 + 1], m.pos[i * 3 + 2]);
  return { ...m, ins };
};

// dinții de sus (o bandă albă, rotunjită) și limba; null = nu se văd la gura asta
const CUTIE: [number, number][] = [[-0.36, 0.36], [-1.12, -0.55], [0.38, 1.05]];
export const dinti = (g: Gura): Bucata | null => {
  if (g.open <= 0.22 || g.round >= 0.5) return null;
  const G: Grila = { ...grila(CUTIE, 0.017), des: CUTIE };
  umple(G, (x, y, z) => {
    const b = corp(x, y, z);
    return smax(Math.max(gura2d(x, z, g) + 0.012, buze(x, g)[0] - 0.075 - z), Math.max(b + 0.035, -(b + 0.1)), 0.025);
  });
  return suprafata(G, 6000);
};
export const limba = (g: Gura): Bucata | null => {
  if (g.open <= 0.16) return null;
  const w = 0.285 * g.width;
  const [, rz, zc] = rotunda(g);
  const zb = g.round > 0.5 ? zc - rz : buze(0, g)[1];
  const G: Grila = { ...grila(CUTIE, 0.024), des: CUTIE };
  umple(G, (x, y, z) => smax(elipsoid(x, y + 0.8, z - (zb + 0.01), [w * 0.66, 0.2, 0.1 + 0.05 * g.open]), Math.max(gura2d(x, z, g) + 0.01, corp(x, y, z) + 0.055), 0.02));
  return suprafata(G, 4000);
};

// ———————————————————— pleoapele și sprâncenele ————————————————————
const plasa = (R: V3[][], inel = false): Bucata => {
  const nu = R.length;
  const nv = R[0].length;
  const pos = new Float32Array(nu * nv * 3);
  R.forEach((r, i) => r.forEach((p, j) => pos.set(p, (i * nv + j) * 3)));
  const idx: number[] = [];
  for (let i = 0; i < nu - 1; i++)
    for (let j = 0; j < nv - (inel ? 0 : 1); j++) {
      const a = i * nv + j;
      const b = i * nv + ((j + 1) % nv);
      idx.push(a, b, b + nv, a, b + nv, a + nv);
    }
  return { pos, nor: new Float32Array(pos.length), idx: Uint32Array.from(idx), nv: nu * nv, ni: idx.length };
};
const GR = Math.PI / 180;
// o pleoapă, în spațiul ochiului (sferă de rază 1): calotă puțin mai mare decât ochiul, cu buza rotunjită, din spate până la unghiul „edge”
export const pleoapa = (edge: number, sus: boolean): Bucata => {
  const nu = 34;
  const nv = 12;
  const s = sus ? 1 : -1;
  const v1 = edge * GR;
  const rows: [number, number][] = Array.from({ length: nv }, (_, i) => [s * 125 * GR + (v1 - s * 125 * GR) * (i / (nv - 1)), 1.105]);
  rows.push([v1 - s * 0.05, 1.085], [v1 - s * 0.065, 1.05], [v1 - s * 0.05, 1.015], [v1 + s * 0.1, 1.005]);
  const m = plasa(Array.from({ length: nu }, (_, i) => {
    const a = 0.02 + ((Math.PI - 0.04) * i) / (nu - 1);
    return rows.map(([v, r]) => [Math.cos(a) * r, -Math.sin(a) * Math.cos(v) * r, Math.sin(a) * Math.sin(v) * r] as V3);
  }));
  if (sus) for (let i = 0; i < m.ni; i += 3) [m.idx[i + 1], m.idx[i + 2]] = [m.idx[i + 2], m.idx[i + 1]];
  return m;
};
const cross = (a: V3, b: V3): V3 => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const unit = (a: V3): V3 => {
  const l = Math.hypot(...a) + 1e-9;
  return [a[0] / l, a[1] / l, a[2] / l];
};
const tub = (C: V3[], N: V3[], r: number[], nv: number, turtit: number) =>
  plasa(C.map((c, i) => {
    const a = C[Math.max(0, i - 1)];
    const b = C[Math.min(C.length - 1, i + 1)];
    const B = cross(unit([b[0] - a[0], b[1] - a[1], b[2] - a[2]]), N[i]);
    return Array.from({ length: nv }, (_, j) => {
      const u = (2 * Math.PI * j) / nv;
      return c.map((v, k) => v + r[i] * (Math.cos(u) * N[i][k] * turtit + Math.sin(u) * B[k])) as V3;
    });
  }), true);
// linia pleoapei închise, în spațiul ochiului
export const gene = (edge: number, k: number): Bucata => {
  const U = Array.from({ length: 30 }, (_, i) => 0.2 + ((Math.PI - 0.4) * i) / 29);
  const N = U.map((u) => [Math.cos(u), -Math.sin(u) * Math.cos(edge * GR), Math.sin(u) * Math.sin(edge * GR)] as V3);
  return tub(N.map((c) => c.map((v) => v * 1.112) as V3), N, U.map((u) => 0.085 * k * Math.sqrt(c01(Math.sin(((u - 0.2) / (Math.PI - 0.4)) * Math.PI)))), 8, 0.7);
};
export const spranceana = (s: number, sus: number, tilt: number): Bucata => {
  const T = Array.from({ length: 22 }, (_, i) => -1 + (2 * i) / 21);
  const F = T.map((t) => fata(s * (0.335 + t * 0.125), Math.min(1.86, 1.645 + sus * 0.1 + 0.045 * (1 - t * t) - tilt * 0.055 * t)));
  return tub(F.map(({ p, n }) => p.map((v, k) => v + n[k] * 0.018) as V3), F.map((q) => q.n), T.map((t) => 0.036 * Math.sqrt(Math.max(0.0004, 1 - Math.abs(t) ** 5))), 10, 0.75);
};
// unde stă ochiul pe corp: centrul și înclinarea (în jurul lui z, apoi al lui x)
export const ochi = (s: number) => {
  const { p, n } = fata(s * OCHI.x, OCHI.z);
  return { c: [p[0], p[1] + 0.085, p[2]] as V3, rz: Math.atan2(n[0], -n[1]) * 0.75, rx: Math.asin(n[2]) * -0.55 };
};
// marginile pleoapelor (grade): lid 0 = deschis, 1 = închis, sub 0 = larg deschis; happy = ochi închiși de bucurie, ca două arcuri
export const margini = (lid: number, happy = 0): [number, number] => {
  const up = 62 - 100 * lid;
  const lo = -78 + 42 * Math.max(0, lid) * 0.95;
  return [up + (24 - up) * happy, lo + (27 - lo) * happy];
};
