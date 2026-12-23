import React from "react";
import { OffthreadVideo, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { SpeechTrack, Viseme } from "../character/types";

// Max 2.5D — tipul cool, în stilul nostru (contur gros, culori plate), cu designul ales după varianta GPT:
// păr ciufulit cu șuviță albă, ochelari de soare dreptunghiulari mereu pe ochi, cercel, geacă bomber turcoaz cu
// dungi crem, tricou crem, insignă cu lăbuță. Tehnica: rig 2.5D făcut din cod — fiecare trăsătură are adâncime (z),
// capul se rotește cu adevărat (yaw / pitch), conturul feței se recalculează din volume 3D la fiecare cadru.
// Finisaj „Spider-Verse”: animație pe doi (12–15 desene/s), linii care „fierb”, umbre cu puncte de benzi desenate.
// În ochelari se reflectă clipul la care se uită.

export type Expr25 = "smirk" | "talk" | "watch" | "skeptic" | "shock" | "laugh" | "aww" | "cringe" | "deadpan";
export const EXPRS25: Expr25[] = ["smirk", "talk", "watch", "skeptic", "shock", "laugh", "aww", "cringe", "deadpan"];

export const C = {
  out: "#1B1820",
  skin: "#E2A47C", skinShade: "#C8855E", skinDots: "#B06E49", skinLight: "#F4C9A8",
  hair: "#2B1C17", hairLight: "#563D30", streak: "#F2E8D5", streakShade: "#D2C3A6",
  jacket: "#1F5E62", jacketShade: "#174A4D", jacketDots: "#0F3639", jacketLight: "#2D7B7F",
  rib: "#174649", cream: "#EFE5CF", creamShade: "#D6C9AE",
  tee: "#F2EADB", teeShade: "#DCCFBB",
  lens: "#121318", mouth: "#5E1724", tongue: "#EE6E7C", teeth: "#FFFFFF",
  pin: "#FF6A3D", metal: "#D5DBE2", blush: "#F08A6F",
};
const OUT = C.out;
const SW = 8;

type V3 = [number, number, number];
type V2 = [number, number];
const D = Math.PI / 180;
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const wob = (t: number, s: number) => Math.sin(t * 1.13 + s) * 0.6 + Math.sin(t * 0.71 + s * 2.3) * 0.3 + Math.sin(t * 2.03 + s * 0.7) * 0.1;

// rotația unui punct al capului (yaw = stânga/dreapta, pitch = sus/jos), apoi proiecție cu perspectivă slabă
const rot3 = (p: V3, yaw: number, pitch: number): V3 => {
  const cy = Math.cos(yaw * D);
  const sy = Math.sin(yaw * D);
  const x1 = p[0] * cy + p[2] * sy;
  const z1 = -p[0] * sy + p[2] * cy;
  const cp = Math.cos(pitch * D);
  const sp = Math.sin(pitch * D);
  return [x1, p[1] * cp - z1 * sp, p[1] * sp + z1 * cp];
};
const proj = (p: V3, yaw: number, pitch: number): V2 => {
  const r = rot3(p, yaw, pitch);
  const f = 1700 / (1700 - r[2]);
  return [r[0] * f, r[1] * f];
};

const hull = (pts: V2[]): V2[] => {
  const p = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cross = (o: V2, a: V2, b: V2) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lower: V2[] = [];
  for (const q of p) {
    while (lower.length >= 2 && cross(lower[lower.length - 2], lower[lower.length - 1], q) <= 0) lower.pop();
    lower.push(q);
  }
  const upper: V2[] = [];
  for (let i = p.length - 1; i >= 0; i--) {
    const q = p[i];
    while (upper.length >= 2 && cross(upper[upper.length - 2], upper[upper.length - 1], q) <= 0) upper.pop();
    upper.push(q);
  }
  upper.pop();
  lower.pop();
  return lower.concat(upper);
};

// punctul în care o rază din c iese din poligonul convex
const rayHit = (poly: V2[], c: V2, ang: number): V2 => {
  const dx = Math.cos(ang);
  const dy = Math.sin(ang);
  let best = 0;
  for (let i = 0; i < poly.length; i++) {
    const a = poly[i];
    const b = poly[(i + 1) % poly.length];
    const ex = b[0] - a[0];
    const ey = b[1] - a[1];
    const den = dx * ey - dy * ex;
    if (Math.abs(den) < 1e-9) continue;
    const t = ((a[0] - c[0]) * ey - (a[1] - c[1]) * ex) / den;
    const u = ((a[0] - c[0]) * dy - (a[1] - c[1]) * dx) / den;
    if (t > 0 && u >= -1e-6 && u <= 1 + 1e-6) best = Math.max(best, t);
  }
  return [c[0] + dx * best, c[1] + dy * best];
};

const f1 = (v: number) => v.toFixed(1);
// curbă netedă (Catmull-Rom) prin puncte
const smooth = (pts: V2[], closed = true, k = 1): string => {
  const n = pts.length;
  if (n < 2) return "";
  const P = (i: number) => (closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)]);
  let d = `M ${f1(pts[0][0])} ${f1(pts[0][1])}`;
  const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const p0 = P(i - 1);
    const p1 = P(i);
    const p2 = P(i + 1);
    const p3 = P(i + 2);
    d += ` C ${f1(p1[0] + ((p2[0] - p0[0]) / 6) * k)} ${f1(p1[1] + ((p2[1] - p0[1]) / 6) * k)} ${f1(p2[0] - ((p3[0] - p1[0]) / 6) * k)} ${f1(p2[1] - ((p3[1] - p1[1]) / 6) * k)} ${f1(p2[0])} ${f1(p2[1])}`;
  }
  return closed ? `${d} Z` : d;
};

const SPHERE: V3[] = (() => {
  const out: V3[] = [];
  for (let i = 0; i <= 12; i++) {
    const v = (i / 12) * Math.PI;
    for (let j = 0; j < 24; j++) {
      const u = (j / 24) * 2 * Math.PI;
      out.push([Math.sin(v) * Math.cos(u), Math.cos(v), Math.sin(v) * Math.sin(u)]);
    }
  }
  return out;
})();

// volumele capului (centru, raze): craniu, falcă/obraji, bărbie, pomeți
const FACE: [V3, V3][] = [
  [[0, -26, -4], [114, 122, 116]],
  [[0, 50, 14], [98, 98, 98]],
  [[0, 116, 38], [50, 36, 30]],
  [[-76, 14, 38], [40, 44, 40]],
  [[76, 14, 38], [40, 44, 40]],
];
const HAIR_C: V3 = [0, -88, -26];
const HAIR_R: V3 = [140, 132, 138];
const HAIRLINE: V3[] = [
  [-116, -40, 8], [-106, -74, 14], [-84, -98, 44], [-46, -112, 68], [0, -118, 80], [46, -112, 68], [84, -98, 44], [106, -74, 14], [116, -40, 8],
];
// lungimea vârfurilor de păr de pe contur (de la dreapta, peste creștet, la stânga)
const SPIKES = [12, 26, 36, 44, 56, 48, 62, 50, 40, 22];
const LENS2D: V2[] = [
  [-46, -30], [-8, -32], [28, -33], [48, -31], [53, -21], [51, -2], [45, 14], [30, 26], [8, 30], [-16, 29], [-34, 24], [-45, 12], [-49, -6], [-49, -22],
];

type Pose = {
  yaw: number; pitch: number; roll: number; hx: number; hy: number; sh: number;
  browL: number; browR: number; browIn: number; archL: number; archR: number;
  mOpen: number; mWidth: number; mSmile: number; mAsym: number; mTeeth: number; mTongue: number; mRound: number;
  cheek: number; reflect: number;
};
const BASE: Pose = {
  yaw: 0, pitch: 0, roll: 0, hx: 0, hy: 0, sh: 0,
  browL: 0, browR: 0, browIn: 0, archL: 0, archR: 0,
  mOpen: 0, mWidth: 1, mSmile: 0.3, mAsym: 0, mTeeth: 0, mTongue: 0, mRound: 0, cheek: 0.2, reflect: 0.32,
};
const EXPR: Record<Expr25, Partial<Pose>> = {
  smirk: { mSmile: 0.6, mAsym: 16, cheek: 0.5, browL: 2, browR: 7, archR: 0.4, roll: -2 },
  talk: { mSmile: 0.35, mAsym: 6, browL: 4, browR: 4 },
  watch: { yaw: -7, pitch: 13, hy: -6, mSmile: 0.12, mAsym: 6, browL: 7, browR: 7, reflect: 0.62 },
  skeptic: { yaw: 9, pitch: -2, roll: 6, browL: -7, browR: 24, archR: 1, mSmile: -0.05, mAsym: -18, mWidth: 0.82 },
  shock: { yaw: -4, pitch: 9, hy: -20, sh: 16, browL: 30, browR: 30, browIn: 0.5, mOpen: 0.92, mRound: 0.7, mWidth: 0.96, mTeeth: 0.35, reflect: 0.62, cheek: 0 },
  laugh: { pitch: 17, roll: -7, hy: -10, sh: 12, mOpen: 0.95, mWidth: 1.28, mSmile: 1, mTeeth: 1, mTongue: 0.8, browL: 16, browR: 16, browIn: 0.65, cheek: 1 },
  aww: { yaw: -5, roll: 9, mSmile: 1, mWidth: 0.92, browIn: 0.9, browL: 9, browR: 9, cheek: 0.9 },
  cringe: { mOpen: 0.22, mTeeth: 1, mWidth: 1.2, mSmile: -0.3, browIn: 0.9, browL: 8, browR: 8, sh: 24, roll: -5, hy: 8 },
  deadpan: { yaw: 4, mSmile: 0, mWidth: 0.9, browL: -4, browR: -4, browIn: -0.3, cheek: 0 },
};
const NUM = Object.keys(BASE) as (keyof Pose)[];

const VIS: Record<Viseme, { o: number; w: number; r: number; t: number; g: number }> = {
  X: { o: 0.02, w: 1, r: 0, t: 0, g: 0 }, MBP: { o: 0, w: 0.94, r: 0, t: 0, g: 0 }, AI: { o: 0.8, w: 1.04, r: 0, t: 0.45, g: 0.5 },
  E: { o: 0.42, w: 1.2, r: 0, t: 1, g: 0.2 }, O: { o: 0.66, w: 0.8, r: 0.85, t: 0, g: 0.3 }, U: { o: 0.32, w: 0.62, r: 1, t: 0, g: 0 },
  FV: { o: 0.16, w: 1, r: 0, t: 1, g: 0 }, L: { o: 0.42, w: 1, r: 0, t: 0.7, g: 1 }, CDG: { o: 0.28, w: 1.1, r: 0, t: 0.9, g: 0.2 },
};
const visemeAt = (talk: SpeechTrack, t: number) => {
  const v = talk.visemes;
  if (!v.length || t < v[0].t) return { cur: "X" as Viseme, prev: "X" as Viseme, since: 1 };
  let lo = 0;
  let hi = v.length - 1;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (v[mid].t <= t) lo = mid;
    else hi = mid - 1;
  }
  return { cur: v[lo].v, prev: lo > 0 ? v[lo - 1].v : ("X" as Viseme), since: t - v[lo].t };
};

export type Max25Props = {
  expr: Expr25; prev?: Expr25; start: number;
  talk?: SpeechTrack | null; talkStart?: number;
  seed?: number;
  reflect?: string; // clipul care se reflectă în ochelari (cale în public/)
  onTwos?: boolean;
};

const poseAt = (frame: number, fps: number, p: Max25Props) => {
  const local = frame - p.start;
  const t = Math.max(0, local) / fps;
  const a: Pose = { ...BASE, ...EXPR[p.prev ?? "smirk"] };
  const b: Pose = { ...BASE, ...EXPR[p.expr] };
  const k = local <= 0 ? 0 : spring({ frame: local, fps, config: { damping: 13, stiffness: 150, mass: 0.8 } });
  const pose: Pose = { ...b };
  for (const key of NUM) pose[key] = lerp(a[key], b[key], k);
  const seed = p.seed ?? 1;
  const T = frame / fps;
  if (local > 0 && t < 0.2 && p.prev && p.prev !== p.expr) pose.hy += 8 * Math.sin((Math.PI * t) / 0.2);
  if (p.expr === "laugh") {
    const bb = Math.abs(Math.sin(t * Math.PI * 4.4));
    pose.hy -= 9 * bb;
    pose.sh += 8 * bb;
    pose.mOpen = 0.66 + 0.26 * bb;
    pose.pitch += 3 * bb;
  }
  if (p.expr === "skeptic" && t < 1) pose.browR += 6 * Math.sin(t * Math.PI * 2 * 2.2) * (1 - t);
  // viață: respirație, legănat, capul mereu puțin în mișcare
  pose.yaw += 2.2 * wob(T * 0.55, seed);
  pose.pitch += 1.4 * wob(T * 0.7, seed + 3);
  pose.roll += 1.3 * wob(T * 0.8, seed + 6);
  pose.hy += 3 * Math.sin((T * Math.PI * 2) / 3.4);
  pose.sh += 3 * Math.sin((T * Math.PI * 2) / 3.4);
  let amp = 0;
  if (p.talk && p.talkStart !== undefined) {
    const tf = frame - p.talkStart;
    const tt = tf / fps;
    if (tf >= 0 && tt <= p.talk.duration + 0.1) {
      amp = p.talk.amp[Math.min(p.talk.amp.length - 1, Math.max(0, tf))] ?? 0;
      const { cur, prev, since } = visemeAt(p.talk, tt);
      const k2 = clamp(since / 0.07, 0, 1);
      const A = VIS[prev];
      const B = VIS[cur];
      const o = lerp(A.o, B.o, k2) * (0.4 + 0.9 * amp);
      if (p.expr === "laugh") pose.mOpen = Math.max(pose.mOpen, 0.55 + 0.3 * amp);
      else {
        pose.mOpen = Math.max(o, pose.mOpen * 0.3);
        pose.mWidth = lerp(pose.mWidth, lerp(A.w, B.w, k2), 0.7);
        pose.mRound = lerp(A.r, B.r, k2);
        pose.mTeeth = Math.max(lerp(A.t, B.t, k2), pose.mTeeth * 0.5);
        pose.mTongue = lerp(A.g, B.g, k2);
      }
      pose.pitch += 2.5 * amp * Math.sin(tt * 7.1);
      pose.yaw += 1.5 * amp * Math.sin(tt * 4.3);
      pose.browL += 10 * amp;
      pose.browR += 10 * amp;
    }
  }
  return pose;
};

const bodyPt = (p: V3, yaw: number, sh: number): V2 => {
  const lift = p[1] < -140 ? sh * clamp((-140 - p[1]) / 120, 0, 1) : 0;
  const r = rot3([p[0], p[1] - lift, p[2]], yaw, 0);
  return [r[0], r[1]];
};

export const Max25: React.FC<Max25Props> = (props) => {
  const real = useCurrentFrame();
  const { fps } = useVideoConfig();
  // animație „pe doi”: personajul se desenează de 15 ori pe secundă, ca în filmele de animație
  const frame = props.onTwos === false ? real : real - (real % 2);
  const pose = poseAt(frame, fps, props);
  const before = poseAt(frame - 2, fps, props);
  const id = `m25${props.seed ?? 1}`;
  const { yaw, pitch } = pose;
  const P = (p: V3) => proj(p, yaw, pitch);
  const Z = (p: V3) => rot3(p, yaw, pitch)[2];
  // inerția părului: vârfurile rămân puțin în urma mișcării capului
  const swingX = clamp((before.yaw - pose.yaw) * 2.2 + (before.hx - pose.hx) * 0.6 + (before.roll - pose.roll) * 1.5, -14, 14);
  const swingY = clamp((before.pitch - pose.pitch) * -1.6 + (before.hy - pose.hy) * 0.8, -12, 12);

  // ---------------------------------------------------------------- corpul (geaca)
  const byaw = yaw * 0.3;
  const B = (p: V3) => bodyPt(p, byaw, pose.sh);
  const JACKET: V3[] = [
    [-70, -318, 40], [-178, -284, 12], [-252, -230, -6], [-292, -120, -18], [-304, 140, -24], [-312, 720, -24],
    [312, 720, -24], [304, 140, -24], [292, -120, -18], [252, -230, -6], [178, -284, 12], [70, -318, 40],
  ];
  const jacketD = smooth(JACKET.map(B));
  const edgeL: V3[] = [[-54, -300, 96], [-62, -150, 116], [-74, 100, 120], [-84, 720, 116]];
  const edgeR: V3[] = edgeL.map(([x, y, z]) => [-x, y, z] as V3);
  const neckline: V3[] = [[-54, -300, 96], [-30, -274, 108], [0, -266, 112], [30, -274, 108], [54, -300, 96]];
  const teeD = `${smooth(neckline.map(B), false)} L ${edgeR.map(B).slice(1).map((q) => `${f1(q[0])} ${f1(q[1])}`).join(" L ")} L ${edgeL.map(B).slice(1).reverse().map((q) => `${f1(q[0])} ${f1(q[1])}`).join(" L ")} Z`;
  const collar: V3[] = [[-54, -300, 96], [-80, -330, 50], [-60, -356, -10], [0, -366, -30], [60, -356, -10], [80, -330, 50], [54, -300, 96]];
  const stripeL: V3[] = [[-132, -298, 34], [-222, -258, 4], [-280, -160, -14], [-302, 10, -22], [-310, 200, -24]];
  const stripeR = stripeL.map(([x, y, z]) => [-x, y, z] as V3);
  const creaseL: V3[] = [[-206, -130, 30], [-214, 200, 26], [-222, 720, 22]];
  const creaseR = creaseL.map(([x, y, z]) => [-x, y, z] as V3);
  const pin = B([118, -150, 112]);
  const BX = 540 + pose.hx * 0.35;
  const BY = 1330;
  const bodyRoll = pose.roll * 0.22;

  // ---------------------------------------------------------------- capul
  const HS = 1.3;
  const HX = 540 + pose.hx;
  const HY = 770 + pose.hy - pose.sh * 0.45;
  const facePts: V2[] = [];
  for (const [c, r] of FACE) for (const s of SPHERE) facePts.push(P([c[0] + r[0] * s[0], c[1] + r[1] * s[1], c[2] + r[2] * s[2]]));
  const faceHull = hull(facePts);
  const fc = P([0, 30, 20]);
  const faceRing: V2[] = [];
  for (let i = 0; i < 64; i++) faceRing.push(rayHit(faceHull, fc, (i / 64) * 2 * Math.PI));
  const faceD = smooth(faceRing);

  // păr: linia frunții (în față) + conturul volumului de păr, cu vârfuri
  const hairPts: V2[] = [];
  for (const s of SPHERE) if (s[1] < 0.32) hairPts.push(P([HAIR_C[0] + HAIR_R[0] * s[0], HAIR_C[1] + HAIR_R[1] * s[1], HAIR_C[2] + HAIR_R[2] * s[2]]));
  const hairHull = hull(hairPts);
  const hc = P([0, -62, -10]);
  const hl = HAIRLINE.map(P);
  const TL = hl[0];
  const TR = hl[hl.length - 1];
  const aR = Math.atan2(TR[1] - hc[1], TR[0] - hc[0]);
  let aL = Math.atan2(TL[1] - hc[1], TL[0] - hc[0]);
  if (aL > aR) aL -= 2 * Math.PI;
  const NB = SPIKES.length + 1;
  const arc: V2[] = [];
  for (let i = 0; i < NB; i++) arc.push(rayHit(hairHull, hc, lerp(aR, aL, i / (NB - 1))));
  let hairD = smooth(hl, false, 0.9).replace(/ Z$/, "");
  hairD += ` L ${f1(arc[0][0])} ${f1(arc[0][1])}`;
  for (let i = 0; i < NB - 1; i++) {
    const p0 = arc[i];
    const p1 = arc[i + 1];
    const mid: V2 = [(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2];
    let nx = mid[0] - hc[0];
    let ny = mid[1] - hc[1];
    const nl = Math.hypot(nx, ny) || 1;
    nx /= nl;
    ny /= nl;
    let tx = p1[0] - p0[0];
    let ty = p1[1] - p0[1];
    const tl = Math.hypot(tx, ty) || 1;
    tx /= tl;
    ty /= tl;
    const L = SPIKES[i];
    const w = L / 40;
    // șuvița iese în afară și se culcă spre spate (în sensul arcului), cu inerție
    const tip: V2 = [p1[0] + nx * L * 0.85 + tx * L * 0.55 + swingX * w, p1[1] + ny * L * 0.85 + ty * L * 0.55 + swingY * w];
    hairD += ` Q ${f1(p0[0] + nx * L * 0.95)} ${f1(p0[1] + ny * L * 0.95)} ${f1(tip[0])} ${f1(tip[1])}`;
    hairD += ` Q ${f1(p1[0] + nx * L * 0.25 + tx * 4)} ${f1(p1[1] + ny * L * 0.25 + ty * 4)} ${f1(p1[0])} ${f1(p1[1])}`;
  }
  hairD += ` L ${f1(TL[0])} ${f1(TL[1])} Z`;
  // șuvițe care cad pe frunte + șuvița albă
  const lock = (b0: V3, b1: V3, tip: V3, bend: number) => {
    const q0 = P(b0);
    const q1 = P(b1);
    const qt = P(tip);
    const tp: V2 = [qt[0] + swingX * 0.9, qt[1] + swingY * 0.6];
    return `M ${f1(q0[0])} ${f1(q0[1])} Q ${f1(lerp(q0[0], tp[0], 0.5) + bend)} ${f1(lerp(q0[1], tp[1], 0.5))} ${f1(tp[0])} ${f1(tp[1])} Q ${f1(lerp(q1[0], tp[0], 0.5) + bend * 0.6)} ${f1(lerp(q1[1], tp[1], 0.6))} ${f1(q1[0])} ${f1(q1[1])} Z`;
  };
  const lock1 = lock([28, -118, 78], [56, -112, 66], [52, -88, 90], 6);
  const lock2 = lock([58, -110, 64], [82, -100, 46], [88, -82, 62], 5);
  const s0 = P([-20, -118, 80]);
  const s1 = P([-40, -178, 70]);
  const s2 = P([-138, -222, -14]);
  const s3 = P([-112, -150, 30]);
  const s4 = P([-86, -98, 44]);
  const st: V2 = [s2[0] + swingX * 1.1, s2[1] + swingY * 0.8];
  const streakD = `M ${f1(s0[0])} ${f1(s0[1])} Q ${f1(s1[0])} ${f1(s1[1])} ${f1(st[0])} ${f1(st[1])} Q ${f1(s3[0])} ${f1(s3[1])} ${f1(s4[0])} ${f1(s4[1])} Z`;
  const strands: [V3, V3, V3][] = [
    [[34, -118, 80], [14, -168, 62], [-26, -204, 20]],
    [[70, -104, 56], [52, -156, 44], [14, -196, 6]],
    [[100, -80, 24], [96, -136, 20], [64, -186, -6]],
    [[6, -120, 82], [-14, -160, 70], [-50, -192, 40]],
  ];

  // ochelari: lentile curbate pe față (z scade spre margini)
  const lensPts = (sd: -1 | 1): V2[] =>
    LENS2D.map(([lx, ly]) => {
      const X = sd * 56 + sd * lx;
      return P([X, -6 + ly, 124 - (X * X) / 250]);
    });
  const lensL = lensPts(-1);
  const lensR = lensPts(1);
  const lensLD = smooth(lensL, true, 0.8);
  const lensRD = smooth(lensR, true, 0.8);
  const bb = (pts: V2[]) => {
    const xs = pts.map((q) => q[0]);
    const ys = pts.map((q) => q[1]);
    return { x: Math.min(...xs), y: Math.min(...ys), w: Math.max(...xs) - Math.min(...xs), h: Math.max(...ys) - Math.min(...ys) };
  };
  const bridge = [P([-12, -30, 123]), P([0, -36, 125]), P([12, -30, 123])];
  const armSeg = (sd: -1 | 1) => ({ a: P([sd * 104, -28, 82]), b: P([sd * 124, -16, -22]), z: Z([sd * 124, -16, -22]) });
  const gp = ((frame / fps + (props.seed ?? 1) * 0.9) % 4.2) / 0.5;

  // sprâncene groase, pe fruntea de deasupra ochelarilor
  const brow = (sd: -1 | 1) => {
    const raise = sd === -1 ? pose.browL : pose.browR;
    const arch = sd === -1 ? pose.archL : pose.archR;
    const yi = -50 - raise - pose.browIn * 12;
    const ym = -60 - raise - arch * 10;
    const yo = -50 - raise + pose.browIn * 6 + arch * 4;
    const top = [P([sd * 18, yi - 11, 112]), P([sd * 58, ym - 10, 100]), P([sd * 100, yo - 5, 58])];
    const bot = [P([sd * 100, yo + 4, 58]), P([sd * 58, ym + 9, 100]), P([sd * 18, yi + 10, 112])];
    return smooth([...top, ...bot], true, 0.7);
  };

  // gura
  const o = clamp(pose.mOpen, 0, 1.1);
  const mw = 44 * pose.mWidth * (1 - 0.35 * pose.mRound);
  const my = 98;
  const ax = pose.mAsym * 0.3;
  const s = pose.mSmile;
  const mz = (x: number, y: number) => 101 - (x * x) / 180 - ((y - 96) * (y - 96)) / 700;
  const M = (x: number, y: number) => P([x, y, mz(x, y)]);
  const Ly = my - s * 13 + pose.mAsym * 0.25;
  const Ry = my - s * 13 - pose.mAsym * 0.25;
  const up = my - s * 4 - o * 6 - pose.mRound * o * 9;
  const low = my + o * 54 + Math.max(0, s) * 14 + pose.mRound * o * 10 + 3;
  const cL = M(ax - mw, Ly);
  const cR = M(ax + mw, Ry);
  const u1 = M(ax - mw * 0.55, up);
  const u2 = M(ax + mw * 0.55, up);
  const l1 = M(ax + mw * 0.65, low);
  const l2 = M(ax - mw * 0.65, low);
  const mouthD = `M ${f1(cL[0])} ${f1(cL[1])} C ${f1(u1[0])} ${f1(u1[1])} ${f1(u2[0])} ${f1(u2[1])} ${f1(cR[0])} ${f1(cR[1])} C ${f1(l1[0])} ${f1(l1[1])} ${f1(l2[0])} ${f1(l2[1])} ${f1(cL[0])} ${f1(cL[1])} Z`;
  const lineMid1 = M(ax - mw * 0.5, my + s * 16);
  const lineMid2 = M(ax + mw * 0.5, my + s * 16 - pose.mAsym * 0.1);
  const closedD = `M ${f1(cL[0])} ${f1(cL[1])} C ${f1(lineMid1[0])} ${f1(lineMid1[1])} ${f1(lineMid2[0])} ${f1(lineMid2[1])} ${f1(cR[0])} ${f1(cR[1])}`;
  const mb = bb([cL, cR, u1, u2, l1, l2]);
  const gritted = pose.mTeeth > 0.5 && o < 0.35;

  const nose = [P([2, 14, 120]), P([10, 44, 138]), P([6, 56, 132]), P([-8, 60, 124]), P([-20, 54, 114])];
  const ears = ([-1, 1] as const).map((sd) => {
    const c = P([sd * 122, 12, -14]);
    const n = rot3([sd * 0.93, 0, 0.36], yaw, pitch);
    return { sd, c, w: clamp(0.3 + 0.7 * n[2], 0.2, 1) };
  });
  const earring = P([124, 48, -10]);
  const earringVis = rot3([0.93, 0, 0.36], yaw, pitch)[2] > -0.2;
  const neckTop = [P([-44, 96, -24]), P([44, 96, -24])];
  const rollRad = pose.roll * D;
  const toCanvasHead = (q: V2): V2 => [HX + HS * (q[0] * Math.cos(rollRad) - q[1] * Math.sin(rollRad)), HY + HS * (q[0] * Math.sin(rollRad) + q[1] * Math.cos(rollRad))];
  const toCanvasBody = (q: V2): V2 => {
    const r = bodyRoll * D;
    return [BX + q[0] * Math.cos(r) - q[1] * Math.sin(r), BY + q[0] * Math.sin(r) + q[1] * Math.cos(r)];
  };
  const nt = neckTop.map(toCanvasHead);
  const nb = [B([-46, -250, 60]), B([46, -250, 60])].map(toCanvasBody);
  const neckD = `M ${f1(nt[0][0])} ${f1(nt[0][1])} L ${f1(nt[1][0])} ${f1(nt[1][1])} L ${f1(nb[1][0])} ${f1(nb[1][1])} L ${f1(nb[0][0])} ${f1(nb[0][1])} Z`;
  const boilSeed = Math.floor(real / 2) % 3;
  const reflectOpacity = clamp(pose.reflect, 0, 1);

  const glasses = (
    <g>
      {/* umbra ochelarilor pe față */}
      <g clipPath={`url(#${id}face)`} opacity={0.55}>
        <path d={lensLD} transform="translate(8 14)" fill={C.skinShade} />
        <path d={lensRD} transform="translate(8 14)" fill={C.skinShade} />
      </g>
      {[lensLD, lensRD].map((d, i) => (
        <path key={i} d={d} fill={C.lens} stroke={OUT} strokeWidth={17} strokeLinejoin="round" />
      ))}
      {/* reflexia clipului în lentile */}
      {props.reflect ? (
        [lensL, lensR].map((pts, i) => {
          const r = bb(pts);
          return (
            <g key={i} clipPath={`url(#${id}lens${i})`} opacity={reflectOpacity}>
              <foreignObject x={r.x - 6} y={r.y - 6} width={r.w + 12} height={r.h + 12}>
                <div style={{ width: "100%", height: "100%", transform: "scaleX(-1)", filter: "saturate(1.3) contrast(1.15)" }}>
                  <OffthreadVideo src={staticFile(props.reflect!)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                </div>
              </foreignObject>
            </g>
          );
        })
      ) : null}
      {[0, 1].map((i) => (
        <g key={`g${i}`} clipPath={`url(#${id}lens${i})`}>
          <rect x={-200} y={-80} width={400} height={160} fill={`url(#${id}lensGrad)`} />
          {gp <= 1 ? <rect x={-190 + 380 * gp - 14} y={-120} width={24} height={240} fill="#fff" opacity={0.5} transform={`rotate(22 ${-190 + 380 * gp} 0)`} /> : null}
        </g>
      ))}
      {[lensLD, lensRD].map((d, i) => (
        <path key={`o${i}`} d={d} fill="none" stroke={OUT} strokeWidth={17} strokeLinejoin="round" />
      ))}
      {/* reflexe fixe pe lentile */}
      {[lensL, lensR].map((pts, i) => {
        const r = bb(pts);
        return <path key={`h${i}`} d={`M ${f1(r.x + r.w * 0.2)} ${f1(r.y + r.h * 0.22)} L ${f1(r.x + r.w * 0.42)} ${f1(r.y + r.h * 0.18)} L ${f1(r.x + r.w * 0.24)} ${f1(r.y + r.h * 0.7)} Z`} fill="#fff" opacity={0.22} />;
      })}
      <path d={smooth(bridge, false)} stroke={OUT} strokeWidth={15} fill="none" strokeLinecap="round" />
    </g>
  );

  return (
    <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{ overflow: "visible" }}>
      <defs>
        <pattern id={`${id}dSkin`} width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(28)">
          <circle cx="5" cy="5" r="2.3" fill={C.skinDots} />
        </pattern>
        <pattern id={`${id}dJacket`} width="11" height="11" patternUnits="userSpaceOnUse" patternTransform="rotate(28)">
          <circle cx="5.5" cy="5.5" r="2.6" fill={C.jacketDots} />
        </pattern>
        <pattern id={`${id}dHair`} width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(28)">
          <circle cx="4.5" cy="4.5" r="1.6" fill={C.hairLight} />
        </pattern>
        <linearGradient id={`${id}lensGrad`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#3A3F55" stopOpacity="0.35" />
          <stop offset="0.5" stopColor="#000" stopOpacity="0" />
          <stop offset="1" stopColor="#6A7390" stopOpacity="0.25" />
        </linearGradient>
        <filter id={`${id}boil`} x="-5%" y="-5%" width="110%" height="110%">
          <feTurbulence type="fractalNoise" baseFrequency="0.028" numOctaves="2" seed={boilSeed} result="n" />
          <feDisplacementMap in="SourceGraphic" in2="n" scale="4.5" xChannelSelector="R" yChannelSelector="G" />
        </filter>
      </defs>
      <ellipse cx={540} cy={1900} rx={420} ry={30} fill="#000" opacity={0.08} />
      <g filter={`url(#${id}boil)`}>
        {/* ---------------------------------------------- geaca (spate) */}
        <g transform={`translate(${BX} ${BY}) rotate(${bodyRoll})`}>
          <defs>
            <clipPath id={`${id}jacket`}>
              <path d={jacketD} />
            </clipPath>
            <mask id={`${id}jShadeMask`}>
              <path d={jacketD} fill="#fff" />
              <path d={jacketD} transform="translate(-58 10)" fill="#000" />
            </mask>
          </defs>
          <path d={jacketD} fill={C.jacketShade} />
          <g clipPath={`url(#${id}jacket)`}>
            <path d={jacketD} transform="translate(-58 10)" fill={C.jacket} />
            <rect x={-400} y={-400} width={800} height={1200} fill={`url(#${id}dJacket)`} mask={`url(#${id}jShadeMask)`} opacity={0.55} />
            {[creaseL, creaseR].map((c, i) => (
              <path key={i} d={smooth(c.map(B), false)} stroke={OUT} strokeWidth={6} fill="none" strokeLinecap="round" />
            ))}
          </g>
          <path d={jacketD} fill="none" stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
          {/* gulerul de jur împrejurul gâtului (partea din spate rămâne sub gât) */}
          <path d={smooth(collar.map(B), false)} stroke={OUT} strokeWidth={36 + SW * 2} fill="none" strokeLinecap="round" />
          <path d={smooth(collar.map(B), false)} stroke={C.rib} strokeWidth={36} fill="none" strokeLinecap="round" />
        </g>
        {/* ---------------------------------------------- gâtul */}
        <defs>
          <clipPath id={`${id}neck`}>
            <path d={neckD} />
          </clipPath>
        </defs>
        <path d={neckD} fill={C.skin} />
        <g clipPath={`url(#${id}neck)`}>
          <g transform={`translate(${f1(HX)} ${f1(HY)}) rotate(${f1(pose.roll)}) scale(${HS}) translate(0 30)`}>
            <path d={faceD} fill={C.skinShade} />
            <path d={faceD} fill={`url(#${id}dSkin)`} opacity={0.8} />
          </g>
        </g>
        <path d={`M ${f1(nt[0][0])} ${f1(nt[0][1])} L ${f1(nb[0][0])} ${f1(nb[0][1])} M ${f1(nt[1][0])} ${f1(nt[1][1])} L ${f1(nb[1][0])} ${f1(nb[1][1])}`} stroke={OUT} strokeWidth={SW} />
        {/* ---------------------------------------------- geaca (față) */}
        <g transform={`translate(${BX} ${BY}) rotate(${bodyRoll})`}>
          <path d={teeD} fill={C.tee} stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
          <path d={smooth(neckline.map(B), false)} stroke={C.teeShade} strokeWidth={12} fill="none" strokeLinecap="round" />
          <path d={smooth(neckline.map(B), false)} stroke={OUT} strokeWidth={SW} fill="none" strokeLinecap="round" />
          {[edgeL, edgeR].map((e, i) => {
            const d = smooth(e.map(B), false);
            return (
              <g key={i}>
                <path d={d} stroke={OUT} strokeWidth={34 + SW * 2} fill="none" strokeLinecap="round" />
                <path d={d} stroke={i === 0 ? C.jacket : C.jacketShade} strokeWidth={34} fill="none" strokeLinecap="round" />
                <path d={d} stroke={C.metal} strokeWidth={6} fill="none" strokeDasharray="5 6" transform={`translate(${i === 0 ? 11 : -11} 0)`} />
              </g>
            );
          })}
          {[stripeL, stripeR].map((sp, i) => {
            const d = smooth(sp.map(B), false);
            return (
              <g key={i} clipPath={`url(#${id}jacket)`}>
                <path d={d} stroke={OUT} strokeWidth={46 + SW * 2} fill="none" strokeLinecap="round" />
                <path d={d} stroke={i === 0 ? C.cream : C.creamShade} strokeWidth={46} fill="none" strokeLinecap="round" />
              </g>
            );
          })}
          {/* insigna cu lăbuță */}
          <g transform={`translate(${f1(pin[0])} ${f1(pin[1])}) rotate(-8)`}>
            <circle r={31} fill={C.pin} stroke={OUT} strokeWidth={SW} />
            <g fill="#fff" transform="scale(1.25)">
              <ellipse cx={0} cy={6} rx={9} ry={7.5} />
              <ellipse cx={-9.5} cy={-5} rx={3.6} ry={4.6} />
              <ellipse cx={-3.4} cy={-10} rx={3.6} ry={4.6} />
              <ellipse cx={3.4} cy={-10} rx={3.6} ry={4.6} />
              <ellipse cx={9.5} cy={-5} rx={3.6} ry={4.6} />
            </g>
            <circle cx={-12} cy={-14} r={5} fill="#fff" opacity={0.45} />
          </g>
        </g>
        {/* ---------------------------------------------- capul */}
        <g transform={`translate(${f1(HX)} ${f1(HY)}) rotate(${f1(pose.roll)}) scale(${HS})`}>
          <defs>
            <clipPath id={`${id}face`}>
              <path d={faceD} />
            </clipPath>
            <clipPath id={`${id}lens0`}>
              <path d={lensLD} />
            </clipPath>
            <clipPath id={`${id}lens1`}>
              <path d={lensRD} />
            </clipPath>
            <clipPath id={`${id}hair`}>
              <path d={hairD} />
            </clipPath>
            <mask id={`${id}fShadeMask`}>
              <path d={faceD} fill="#fff" />
              <path d={faceD} transform="translate(-30 -12)" fill="#000" />
            </mask>
          </defs>
          {/* brațele ochelarilor din partea care se întoarce în spate */}
          {([-1, 1] as const).map((sd) => {
            const a = armSeg(sd);
            return a.z < 0 ? <line key={sd} x1={a.a[0]} y1={a.a[1]} x2={a.b[0]} y2={a.b[1]} stroke={OUT} strokeWidth={10} strokeLinecap="round" /> : null;
          })}
          {/* urechi (în spatele feței; se vede doar ce iese din contur) */}
          {ears.map(({ sd, c, w }) => (
            <g key={sd} transform={`translate(${f1(c[0])} ${f1(c[1])}) scale(${f1(w)} 1)`}>
              <ellipse cx={sd * 6} cy={0} rx={26} ry={34} fill={C.skin} stroke={OUT} strokeWidth={SW / Math.max(w, 0.5)} />
              <path d={`M ${sd * 10} -16 Q ${sd * 22} 0 ${sd * 8} 18`} stroke={C.skinShade} strokeWidth={7} fill="none" strokeLinecap="round" />
            </g>
          ))}
          {earringVis ? <circle cx={earring[0]} cy={earring[1] + 10} r={10} fill="none" stroke={OUT} strokeWidth={9} /> : null}
          {earringVis ? <circle cx={earring[0]} cy={earring[1] + 10} r={10} fill="none" stroke={C.metal} strokeWidth={4.5} /> : null}
          {/* fața: lumină din stânga sus, umbră plată + puncte pe partea dreaptă */}
          <path d={faceD} fill={C.skinShade} />
          <g clipPath={`url(#${id}face)`}>
            <path d={faceD} transform="translate(-30 -12)" fill={C.skin} />
            <rect x={-200} y={-250} width={400} height={500} fill={`url(#${id}dSkin)`} mask={`url(#${id}fShadeMask)`} opacity={0.75} />
            {/* umbra părului pe frunte */}
            <path d={smooth(hl, false)} transform="translate(4 14)" stroke={C.skinShade} strokeWidth={26} fill="none" strokeLinecap="round" />
            {/* obraji */}
            {([-1, 1] as const).map((sd) => {
              const q = P([sd * 78, 52, 84]);
              return <ellipse key={sd} cx={q[0]} cy={q[1]} rx={30} ry={16} fill={C.blush} opacity={0.18 + 0.35 * clamp(pose.cheek, 0, 1)} />;
            })}
          </g>
          <path d={faceD} fill="none" stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
          {/* bărbia */}
          {(() => {
            const a = P([-14, 134, 66]);
            const b2 = P([0, 140, 70]);
            const c = P([14, 134, 66]);
            return <path d={`M ${f1(a[0])} ${f1(a[1])} Q ${f1(b2[0])} ${f1(b2[1] + 4)} ${f1(c[0])} ${f1(c[1])}`} stroke={C.skinShade} strokeWidth={6} fill="none" strokeLinecap="round" />;
          })()}
          {/* nasul */}
          <path d={smooth(nose, false)} stroke={OUT} strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" />
          {(() => {
            const q = P([18, 56, 120]);
            return <ellipse cx={q[0]} cy={q[1]} rx={12} ry={7} fill={`url(#${id}dSkin)`} />;
          })()}
          {/* gura */}
          {o < 0.05 ? (
            <path d={closedD} stroke={OUT} strokeWidth={9} fill="none" strokeLinecap="round" />
          ) : (
            <g>
              <defs>
                <clipPath id={`${id}mouth`}>
                  <path d={mouthD} />
                </clipPath>
              </defs>
              <path d={mouthD} fill={C.mouth} />
              <g clipPath={`url(#${id}mouth)`}>
                {pose.mTeeth > 0.05 ? <rect x={mb.x - 8} y={mb.y - 30} width={mb.w + 16} height={30 + 16 * pose.mTeeth} rx={6} fill={C.teeth} /> : null}
                {pose.mTongue > 0.05 ? <ellipse cx={mb.x + mb.w / 2} cy={mb.y + mb.h - 2} rx={mb.w * 0.32} ry={10 + 18 * o * pose.mTongue} fill={C.tongue} /> : null}
                {gritted ? (
                  <>
                    <rect x={mb.x - 8} y={mb.y + mb.h / 2} width={mb.w + 16} height={40} fill={C.teeth} />
                    <line x1={mb.x} y1={mb.y + mb.h / 2} x2={mb.x + mb.w} y2={mb.y + mb.h / 2} stroke="#CBD3DC" strokeWidth={4} />
                  </>
                ) : null}
              </g>
              <path d={mouthD} fill="none" stroke={OUT} strokeWidth={7} strokeLinejoin="round" />
            </g>
          )}
          {/* gropița de la colțul ridicat (zâmbet strâmb) */}
          {pose.mSmile > 0.3 && o < 0.4 ? (
            <path d={`M ${f1(cR[0] + 4)} ${f1(cR[1] - 12)} q 10 8 2 18`} stroke={OUT} strokeWidth={5} fill="none" strokeLinecap="round" opacity={clamp((pose.mSmile - 0.3) * 2, 0, 1)} />
          ) : null}
          {([-1, 1] as const).map((sd) => {
            const a = armSeg(sd);
            return a.z >= 0 ? <line key={sd} x1={a.a[0]} y1={a.a[1]} x2={a.b[0]} y2={a.b[1]} stroke={OUT} strokeWidth={10} strokeLinecap="round" /> : null;
          })}
          {glasses}
          {/* părul */}
          <path d={hairD} fill={C.hair} />
          <g clipPath={`url(#${id}hair)`}>
            <path d={hairD} transform="translate(26 18)" fill={`url(#${id}dHair)`} opacity={0.0} />
            {strands.map((sp, i) => (
              <path key={i} d={smooth(sp.map(P), false)} stroke={C.hairLight} strokeWidth={7} fill="none" strokeLinecap="round" />
            ))}
          </g>
          <path d={hairD} fill="none" stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
          <path d={lock1} fill={C.hair} stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
          <path d={lock2} fill={C.hair} stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
          <path d={streakD} fill={C.streak} stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
          <path d={`M ${f1(lerp(s0[0], s4[0], 0.5))} ${f1(lerp(s0[1], s4[1], 0.5))} Q ${f1(s3[0] + 6)} ${f1(s3[1] - 6)} ${f1(lerp(s3[0], st[0], 0.6))} ${f1(lerp(s3[1], st[1], 0.6))}`} stroke={C.streakShade} strokeWidth={6} fill="none" strokeLinecap="round" />
          {/* sprâncenele peste păr (convenție de desen animat: trebuie să se vadă mereu) */}
          <path d={brow(-1)} fill={OUT} />
          <path d={brow(1)} fill={OUT} />
        </g>
      </g>
    </svg>
  );
};
