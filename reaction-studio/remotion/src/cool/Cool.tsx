import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SpeechTrack, Viseme } from "../character/types";

// „Max” — tipul cool (~20 ani) care comentează clipurile cu animale. Personaj întreg, contur gros, culori plate,
// gest nou pe fiecare frază. Semnături: șapcă corai cu lăbuță, ochelari de soare care alunecă pe nas (privire peste
// ochelari) sau sar pe șapcă la șoc, bucle care ies de sub șapcă, hanorac turcoaz, lănțișor cu os.

export type CoolExpr =
  | "idle" | "talk" | "pointUp" | "pointBoard" | "cross" | "sideeye" | "shock" | "laugh" | "facepalm"
  | "shrug" | "thumbs" | "think" | "aww" | "hip" | "wave";

export const COOL_EXPRS: CoolExpr[] = [
  "idle", "talk", "pointUp", "pointBoard", "cross", "sideeye", "shock", "laugh", "facepalm", "shrug", "thumbs", "think", "aww", "hip", "wave",
];

export const K = {
  out: "#1D1A24",
  skin: "#E3A57C", skinShade: "#C98760", skinLight: "#F4C4A0",
  hair: "#3B2418", hairLight: "#5A3A28",
  cap: "#FF6A3D", capDark: "#E2522A",
  hoodie: "#19A99F", hoodieDark: "#11877F", hoodieLight: "#45C4BA",
  jeans: "#6F90C6", jeansDark: "#5675A8", cuff: "#A8C0E6",
  shoe: "#FFFFFF", shoeShade: "#DCE3EA",
  chain: "#E6EBF0", lens: "#16171D", mouth: "#6B1E2E", tongue: "#F0727F",
  white: "#FFFFFF", iris: "#5A3420", blush: "#FF7A6B", tear: "#8FD3FF",
};
const OUT = K.out;
const SW = 8; // grosimea conturului

type ArmName =
  | "pocket" | "down" | "hip" | "pointUp" | "pointBoard" | "talk" | "cross" | "crossTop" | "head" | "facepalm"
  | "shrug" | "thumb" | "chin" | "belly" | "wave" | "clasp";
type HandType = "hidden" | "open" | "relax" | "point" | "fist" | "thumb";
type Arm = {
  e: [number, number]; w: [number, number]; hand: HandType; rot: number;
  layer?: "back" | "pocket" | "front"; follow?: boolean;
};

// brațul din stânga ecranului (mâna dreaptă a personajului); umărul e la (398, 945)
const ARM_L: Record<ArmName, Arm> = {
  pocket: { e: [356, 1110], w: [470, 1218], hand: "hidden", rot: 0, layer: "pocket" },
  down: { e: [350, 1115], w: [360, 1278], hand: "relax", rot: 0 },
  hip: { e: [280, 1082], w: [372, 1214], hand: "fist", rot: -10 },
  pointUp: { e: [232, 902], w: [228, 738], hand: "point", rot: 0 },
  pointBoard: { e: [300, 800], w: [196, 680], hand: "point", rot: 0 },
  talk: { e: [318, 1102], w: [292, 962], hand: "open", rot: -28 },
  cross: { e: [366, 1098], w: [690, 1040], hand: "hidden", rot: 0, layer: "front" },
  crossTop: { e: [372, 1150], w: [640, 1130], hand: "fist", rot: 0, layer: "front" },
  head: { e: [232, 846], w: [392, 668], hand: "open", rot: 2, layer: "front", follow: true },
  facepalm: { e: [334, 1024], w: [478, 812], hand: "open", rot: 4, layer: "front", follow: true },
  shrug: { e: [288, 1062], w: [198, 962], hand: "open", rot: -48 },
  thumb: { e: [290, 1078], w: [298, 918], hand: "thumb", rot: 0 },
  chin: { e: [372, 1112], w: [502, 926], hand: "fist", rot: 0, layer: "front", follow: true },
  belly: { e: [350, 1112], w: [470, 1178], hand: "open", rot: 40, layer: "front" },
  wave: { e: [246, 880], w: [232, 712], hand: "open", rot: -6 },
  clasp: { e: [380, 1108], w: [516, 948], hand: "fist", rot: 14, layer: "front" },
};
const mirror = (a: Arm): Arm => ({ ...a, e: [1080 - a.e[0], a.e[1]], w: [1080 - a.w[0], a.w[1]], rot: -a.rot });
const ARM_R = Object.fromEntries(Object.entries(ARM_L).map(([k, v]) => [k, mirror(v)])) as Record<ArmName, Arm>;

type Pose = {
  armL: ArmName; armR: ArmName;
  tilt: number; hx: number; hy: number; lean: number; sway: number; squash: number;
  glasses: number; capLift: number;
  open: number; wide: number; pupil: number; lookX: number; lookY: number; eyes: "normal" | "happy" | "sparkle";
  browL: number; browR: number; tilt2: number;
  mOpen: number; mWidth: number; mSmile: number; mRound: number; mAsym: number; mTeeth: number; mTongue: number;
  blush: number;
};

const BASE: Pose = {
  armL: "pocket", armR: "pocket", tilt: 0, hx: 0, hy: 0, lean: 0, sway: 0, squash: 1, glasses: 0, capLift: 0,
  open: 0.95, wide: 1, pupil: 1, lookX: 0, lookY: 0, eyes: "normal", browL: 0, browR: 0, tilt2: 0,
  mOpen: 0, mWidth: 1, mSmile: 0.45, mRound: 0, mAsym: 0, mTeeth: 0, mTongue: 0, blush: 0.25,
};

const EXPR: Record<CoolExpr, Partial<Pose>> = {
  idle: { mAsym: 8 },
  talk: { armL: "talk", mSmile: 0.5, browL: 4, browR: 4 },
  pointUp: { armL: "pointUp", armR: "hip", browL: 12, browR: 12, mSmile: 0.35, tilt: -3 },
  pointBoard: { armL: "pointBoard", armR: "pocket", tilt: -7, hx: -10, mSmile: 0.25, browL: 6, browR: 6 },
  cross: { armL: "cross", armR: "crossTop", glasses: 46, open: 0.55, browL: 18, browR: -4, mSmile: 0.1, mAsym: 22, mWidth: 0.85, tilt: 4 },
  sideeye: { armL: "pocket", armR: "pocket", glasses: 46, open: 0.5, lookX: -0.85, lookY: 0.1, browL: -6, browR: 6, mSmile: -0.1, mWidth: 0.75, mAsym: -14, tilt: 3 },
  shock: { armL: "head", armR: "head", glasses: -168, capLift: 34, wide: 1.22, pupil: 0.45, open: 1, browL: 24, browR: 24, mOpen: 0.95, mRound: 0.9, mWidth: 0.82, mSmile: -0.1, hy: -16, squash: 1.03, blush: 0 },
  laugh: { armL: "belly", armR: "pointBoard", mOpen: 0.75, mWidth: 1.14, mSmile: 1, mTeeth: 1, mTongue: 0.6, tilt: -7, lean: -3, blush: 0.7, browL: 14, browR: 14, tilt2: 0.5 },
  facepalm: { armL: "facepalm", armR: "hip", mSmile: -0.55, mWidth: 0.85, tilt: -9, hy: 14, browL: 4, browR: 8, tilt2: 0.7 },
  shrug: { armL: "shrug", armR: "shrug", browL: 20, browR: 20, tilt2: 0.5, mSmile: -0.2, mAsym: 18, mWidth: 0.85, glasses: 18, open: 0.85, tilt: 7, hy: 8 },
  thumbs: { armL: "thumb", armR: "hip", mOpen: 0.25, mSmile: 1, mTeeth: 1, mWidth: 1.06, tilt: -5, blush: 0.55, browL: 10, browR: 10 },
  think: { armL: "chin", armR: "cross", glasses: 46, open: 0.72, browL: 22, browR: -2, lookX: 0.35, lookY: -0.5, mSmile: -0.1, mAsym: 16, mWidth: 0.8, tilt: 8 },
  aww: { armL: "clasp", armR: "clasp", glasses: -168, eyes: "sparkle", wide: 1.1, open: 1, pupil: 1.2, browL: 14, browR: 14, tilt2: 0.6, mOpen: 0.22, mSmile: 1, blush: 1.25, tilt: 9 },
  hip: { armL: "hip", armR: "hip", mSmile: 0.6, browL: 6, browR: 6, tilt: -3 },
  wave: { armL: "wave", armR: "pocket", mOpen: 0.3, mSmile: 1, mTeeth: 1, blush: 0.45, tilt: -4, browL: 10, browR: 10 },
};

const NUM = Object.keys(BASE).filter((k) => typeof (BASE as any)[k] === "number") as (keyof Pose)[];
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const wob = (t: number, s: number) => Math.sin(t * 1.13 + s) * 0.6 + Math.sin(t * 0.71 + s * 2.3) * 0.3 + Math.sin(t * 2.03 + s * 0.7) * 0.1;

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

export type CoolProps = {
  expr: CoolExpr; prev?: CoolExpr; start: number;
  talk?: SpeechTrack | null; talkStart?: number;
  seed?: number;
};

const poseAt = (frame: number, fps: number, p: CoolProps) => {
  const local = frame - p.start;
  const t = Math.max(0, local) / fps;
  const a: Pose = { ...BASE, ...EXPR[p.prev ?? "idle"] };
  const b: Pose = { ...BASE, ...EXPR[p.expr] };
  const k = local <= 0 ? 0 : spring({ frame: local, fps, config: { damping: 14, stiffness: 150, mass: 0.85 } });
  const pose: Pose = { ...b };
  for (const key of NUM) (pose as any)[key] = lerp(a[key] as number, b[key] as number, k);
  pose.eyes = k > 0.4 ? b.eyes : a.eyes;
  // brațele ajung puțin mai târziu decât capul (acțiune suprapusă)
  const armK = local <= 1 ? 0 : spring({ frame: local - 1, fps, config: { damping: 13, stiffness: 160, mass: 0.8 } });
  const seed = p.seed ?? 1;
  const T = frame / fps;
  let shake = 0;
  if (local > 0 && t < 0.22 && p.prev && p.prev !== p.expr) {
    const d = Math.sin((Math.PI * t) / 0.22);
    pose.hy += 7 * d;
    pose.squash -= 0.016 * d;
  }
  if (p.expr === "shock") {
    if (t < 0.1) { pose.squash = 0.95; pose.hy += 12; }
    shake = 7 * Math.exp(-t * 3);
  }
  let beat = 0;
  if (p.expr === "laugh") {
    const bb = Math.abs(Math.sin(t * Math.PI * 4.2));
    pose.hy -= 7 * bb; pose.mOpen = 0.62 + 0.3 * bb; pose.squash += 0.014 * bb; pose.glasses += 5 * bb;
  }
  if (p.expr === "cross" && t < 1.2) pose.browL += 7 * Math.sin(t * Math.PI * 2 * 2.4);
  if (p.expr === "wave") beat = Math.sin(t * Math.PI * 2 * 1.9);
  // viață: respirație, greutatea de pe un picior pe altul, capul care se leagănă
  pose.squash += 0.008 * Math.sin((T * Math.PI * 2) / 3.3);
  pose.sway += 9 * wob(T * 0.5, seed);
  pose.tilt += 1.8 * wob(T * 0.9, seed + 2);
  pose.hx += 3.5 * wob(T * 0.8, seed + 5);
  pose.hy += 2.5 * wob(T * 1.2, seed + 9);
  const period = 3.2 + (seed % 3) * 0.4;
  const bt = (T + seed * 0.53) % period;
  if (bt < 0.14 && pose.eyes !== "happy") pose.open = Math.min(pose.open, Math.abs(bt / 0.07 - 1));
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
      pose.hy -= 6 * amp;
      pose.tilt += 2 * amp * Math.sin(tt * 6.3);
      pose.browL += 7 * amp;
      pose.browR += 7 * amp;
      beat += amp * Math.sin(tt * 9);
    }
  }
  return { pose, k, armK, shake, t, amp, beat, a, b };
};

// ------------------------------------------------------------------ mâini (încheietura în 0,0, degetele spre -y)
const handParts = (type: HandType) => {
  if (type === "point") return (
    <>
      <rect x={-36} y={-70} width={72} height={74} rx={30} />
      <rect x={-30} y={-148} width={24} height={96} rx={12} />
      <rect x={18} y={-62} width={26} height={44} rx={13} transform="rotate(-28 31 -40)" />
    </>
  );
  if (type === "fist") return (
    <>
      <rect x={-38} y={-74} width={76} height={80} rx={32} />
      <rect x={-34} y={-46} width={50} height={24} rx={12} />
    </>
  );
  if (type === "thumb") return (
    <>
      <rect x={-40} y={-78} width={70} height={86} rx={26} />
      {[-70, -50, -30, -10].map((fy) => (
        <rect key={fy} x={4} y={fy} width={44} height={22} rx={11} />
      ))}
      <rect x={-38} y={-150} width={30} height={92} rx={15} transform="rotate(-8 -23 -104)" />
    </>
  );
  if (type === "relax") return (
    <>
      <rect x={-34} y={-104} width={68} height={110} rx={32} />
      <rect x={22} y={-66} width={24} height={50} rx={12} transform="rotate(-18 34 -40)" />
    </>
  );
  return (
    <>
      <rect x={-38} y={-76} width={76} height={82} rx={32} />
      {[-25.5, -8.5, 8.5, 25.5].map((fx, i) => (
        <rect key={i} x={fx - 8.5} y={-134 + Math.abs(i - 1.5) * 9 + (i === 0 ? 6 : 0)} width={17} height={74} rx={8.5} />
      ))}
      <rect x={26} y={-64} width={24} height={56} rx={12} transform="rotate(-38 38 -36)" />
    </>
  );
};

const Hand: React.FC<{ type: HandType; x: number; y: number; angle: number; flip: number }> = ({ type, x, y, angle, flip }) => {
  if (type === "hidden") return null;
  const a = type === "thumb" ? angle * 0.25 : angle;
  return (
    <g transform={`translate(${x} ${y}) rotate(${a}) scale(${flip * 1.14} 1.14)`}>
      <g fill={OUT} stroke={OUT} strokeWidth={SW * 2} strokeLinejoin="round">{handParts(type)}</g>
      <g fill={K.skin}>{handParts(type)}</g>
      {type === "fist" ? (
        <path d="M -22 -52 L -22 -34 M 0 -56 L 0 -36" stroke={K.skinShade} strokeWidth={5} strokeLinecap="round" />
      ) : null}
    </g>
  );
};

type Pt = [number, number];
const ArmDraw: React.FC<{ side: -1 | 1; from: Arm; to: Arm; k: number; follow: Pt; beat: number; wave: number }> = ({ side, from, to, k, follow, beat, wave }) => {
  const S: Pt = [side === -1 ? 398 : 682, 945];
  const fk = (to.follow ? k : 0) * 1 + (from.follow ? 1 - k : 0);
  const e: Pt = [lerp(from.e[0], to.e[0], k) + follow[0] * fk * 0.5, lerp(from.e[1], to.e[1], k) + follow[1] * fk * 0.5];
  const w: Pt = [lerp(from.w[0], to.w[0], k) + follow[0] * fk, lerp(from.w[1], to.w[1], k) + follow[1] * fk];
  if (to.hand === "open" && !to.layer && beat) {
    w[1] -= 26 * beat;
    w[0] += side * 6 * beat;
  }
  const ang = (Math.atan2(w[0] - e[0], -(w[1] - e[1])) * 180) / Math.PI + lerp(from.rot, to.rot, k) + wave * 16;
  const hand = k > 0.5 ? to.hand : from.hand;
  const cuff: Pt = [e[0] + (w[0] - e[0]) * 0.8, e[1] + (w[1] - e[1]) * 0.8];
  const ln = (a: Pt, b: Pt, wd: number, c: string) => <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={c} strokeWidth={wd} strokeLinecap="round" />;
  return (
    <g>
      {ln(S, e, 80 + SW * 2, OUT)}
      {ln(e, w, 74 + SW * 2, OUT)}
      <Hand type={hand} x={w[0]} y={w[1]} angle={ang} flip={side === -1 ? 1 : -1} />
      {ln(S, e, 80, K.hoodie)}
      {ln(e, cuff, 74, K.hoodie)}
      {ln(cuff, w, 78 + SW * 2, OUT)}
      {ln(cuff, w, 78, K.hoodieDark)}
      {/* cuta de la cot */}
      <path d={`M ${e[0] - 18} ${e[1] - 8} Q ${e[0]} ${e[1] + 6} ${e[0] + 18} ${e[1] - 8}`} stroke={K.hoodieDark} strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.8} />
    </g>
  );
};

// pantoful cu vârful spre -x, glezna în 0,0
const Shoe: React.FC<{ x: number; y: number; flip: number }> = ({ x, y, flip }) => (
  <g transform={`translate(${x} ${y}) scale(${flip} 1)`} strokeLinejoin="round">
    <path d="M -132 40 L 78 40 L 80 64 C 80 74 72 80 62 80 L -122 80 C -142 80 -148 58 -132 40 Z" fill={K.shoe} stroke={OUT} strokeWidth={SW} />
    <path d="M -66 -10 C -64 -30 62 -30 66 -10 L 74 44 L -118 44 C -146 44 -150 16 -122 6 C -102 0 -84 -4 -66 -10 Z" fill={K.shoe} stroke={OUT} strokeWidth={SW} />
    <path d="M -110 40 C -118 26 -110 12 -92 8" stroke={K.shoeShade} strokeWidth={6} fill="none" strokeLinecap="round" />
    <path d="M -46 22 C -16 12 22 14 52 26" stroke={K.cap} strokeWidth={11} fill="none" strokeLinecap="round" />
    {[-36, -16, 4].map((lx) => (
      <line key={lx} x1={lx} y1={-12} x2={lx + 22} y2={-6} stroke={K.shoeShade} strokeWidth={6} strokeLinecap="round" />
    ))}
    <path d="M -132 62 L 80 62" stroke={K.shoeShade} strokeWidth={5} />
  </g>
);

export const Cool: React.FC<CoolProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { pose, armK, shake, beat, a, b } = poseAt(frame, fps, props);
  const before = poseAt(frame - 3, fps, props).pose;
  const swing = clamp((pose.sway - before.sway) * -1.4 + (pose.tilt - before.tilt) * -2.2 + (pose.hy - before.hy) * 0.6, -22, 22);
  const id = `cool${props.seed ?? 1}`;
  const sh = shake * Math.sin(frame * 2.9);
  const bx = pose.sway * 0.45;
  const hx = pose.hx + sh;
  const hy = pose.hy;
  const fromL = ARM_L[a.armL];
  const toL = ARM_L[b.armL];
  const fromR = ARM_R[a.armR];
  const toR = ARM_R[b.armR];
  const waveL = b.armL === "wave" ? beat : 0;
  const arms = (layer: "back" | "pocket" | "front") => {
    const lay = (x: Arm) => x.layer ?? "back";
    // brațul stă pe stratul de plecare în prima jumătate a mișcării, apoi trece pe cel de sosire
    const items: React.ReactNode[] = [];
    const layL = armK < 0.5 ? lay(fromL) : lay(toL);
    const layR = armK < 0.5 ? lay(fromR) : lay(toR);
    if (layL === layer) items.push(<ArmDraw key="l" side={-1} from={fromL} to={toL} k={armK} follow={[hx, hy]} beat={b.armL === "talk" ? beat : 0} wave={waveL} />);
    if (layR === layer) items.push(<ArmDraw key="r" side={1} from={fromR} to={toR} k={armK} follow={[hx, hy]} beat={0} wave={0} />);
    return items;
  };

  // ------------------------------------------------ fața (coordonate locale: 0,0 = mijlocul feței)
  const eye = (side: -1 | 1) => {
    const ex = side * 58;
    const ey = -8;
    if (pose.eyes === "happy") {
      return <path key={side} d={`M ${ex - 30} ${ey + 10} Q ${ex} ${ey - 26} ${ex + 30} ${ey + 10}`} stroke={OUT} strokeWidth={10} fill="none" strokeLinecap="round" />;
    }
    const rx = 34 * pose.wide;
    const ry = 38 * pose.wide;
    const ir = 20 * pose.wide * (0.45 + 0.55 * Math.min(pose.pupil, 1)) * (pose.eyes === "sparkle" ? 1.2 : 1);
    const ix = ex + pose.lookX * (rx - ir - 5);
    const iy = ey + pose.lookY * (ry - ir - 5);
    const top = ey - ry;
    const lid = top + 2 * ry * (1 - clamp(pose.open, 0, 1)) - 3;
    return (
      <g key={side}>
        <defs>
          <clipPath id={`${id}e${side}`}>
            <ellipse cx={ex} cy={ey} rx={rx} ry={ry} />
          </clipPath>
        </defs>
        <ellipse cx={ex} cy={ey} rx={rx} ry={ry} fill={K.white} />
        <g clipPath={`url(#${id}e${side})`}>
          <circle cx={ix} cy={iy} r={ir} fill={K.iris} />
          <circle cx={ix} cy={iy} r={ir * 0.52 * Math.min(1.2, pose.pupil)} fill="#120B07" />
          <circle cx={ix - ir * 0.35} cy={iy - ir * 0.38} r={Math.max(4, ir * 0.3)} fill="#fff" />
          {pose.eyes === "sparkle" ? (
            <>
              <circle cx={ix + ir * 0.38} cy={iy + ir * 0.32} r={ir * 0.17} fill="#fff" />
              <path d={`M ${ix + ir * 0.4} ${iy - ir * 0.95} l 4 10 l 10 4 l -10 4 l -4 10 l -4 -10 l -10 -4 l 10 -4 Z`} fill="#fff" />
            </>
          ) : null}
          {pose.open < 0.995 ? (
            <>
              <path d={`M ${ex - rx - 6} ${top - 8} L ${ex + rx + 6} ${top - 8} L ${ex + rx + 6} ${lid} Q ${ex} ${lid + 12} ${ex - rx - 6} ${lid} Z`} fill={K.skin} />
              <path d={`M ${ex + rx + 6} ${lid} Q ${ex} ${lid + 12} ${ex - rx - 6} ${lid}`} stroke={OUT} strokeWidth={6} fill="none" />
            </>
          ) : null}
        </g>
        <ellipse cx={ex} cy={ey} rx={rx} ry={ry} fill="none" stroke={OUT} strokeWidth={6} />
      </g>
    );
  };
  const o = clamp(pose.mOpen, 0, 1.1);
  const mw = 46 * pose.mWidth * (1 - 0.38 * pose.mRound);
  const my = 96;
  const mx = pose.mAsym * 0.3;
  const s = pose.mSmile;
  const Ly = my - s * 14 + pose.mAsym * 0.22;
  const Ry = my - s * 14 - pose.mAsym * 0.22;
  const up = my - s * 4 - o * 6 - pose.mRound * o * 10;
  const low = my + o * 58 + Math.max(0, s) * 16 + pose.mRound * o * 10 + 3;
  const mouthD = `M ${mx - mw} ${Ly} C ${mx - mw * 0.6} ${up} ${mx + mw * 0.6} ${up} ${mx + mw} ${Ry} C ${mx + mw * 0.7} ${low} ${mx - mw * 0.7} ${low} ${mx - mw} ${Ly} Z`;
  const gl = pose.glasses;
  const onCap = gl < -90;
  // sclipirea care trece peste lentile din când în când
  const gp = ((frame / fps + (props.seed ?? 1) * 0.7) % 4.6) / 0.55;
  const glintX = -170 + 340 * clamp(gp, 0, 1);
  const lens = (sd: -1 | 1) => `M ${sd * 12} -40 L ${sd * 112} -44 Q ${sd * 122} -6 ${sd * 106} 20 Q ${sd * 70} 34 ${sd * 26} 22 Q ${sd * 8} 0 ${sd * 12} -40 Z`;
  const glasses = (
    <g transform={`translate(0 ${gl}) scale(${onCap ? 0.92 : 1})`}>
      <defs>
        <clipPath id={`${id}lens`}>
          <path d={lens(-1)} />
          <path d={lens(1)} />
        </clipPath>
      </defs>
      <path d="M -16 -32 Q 0 -42 16 -32" stroke={OUT} strokeWidth={9} fill="none" />
      {!onCap ? ([-1, 1] as const).map((sd) => (
        <line key={sd} x1={sd * 112} y1={-38} x2={sd * 128} y2={-24} stroke={OUT} strokeWidth={8} strokeLinecap="round" />
      )) : null}
      {([-1, 1] as const).map((sd) => (
        <path key={sd} d={lens(sd)} fill={K.lens} stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
      ))}
      <g clipPath={`url(#${id}lens)`}>
        {([-1, 1] as const).map((sd) => (
          <path key={sd} d={`M ${sd * 34} -36 L ${sd * 58} -38 L ${sd * 34} 8 Z`} fill="#fff" opacity={0.16} />
        ))}
        {gp <= 1 ? <rect x={glintX - 16} y={-80} width={26} height={160} fill="#fff" opacity={0.42} transform={`rotate(24 ${glintX} 0)`} /> : null}
      </g>
    </g>
  );
  const curlsBack = (sd: -1 | 1) =>
    [[-118, -96, 30], [-138, -66, 28], [-146, -34, 25], [-142, -4, 21], [-104, -112, 26]].map(([cx, cy, r], i) => (
      <circle key={`${sd}${i}`} cx={sd * -cx} cy={cy} r={r} />
    ));
  const brow = (sd: -1 | 1) => {
    const raise = sd === -1 ? pose.browL : pose.browR;
    const tl = pose.tilt2 * 14;
    const base = -58 - raise;
    const inner: Pt = [sd * 24, base - tl];
    const outer: Pt = [sd * 98, base + tl * 0.5 + 4];
    return <path key={sd} d={`M ${inner[0]} ${inner[1]} Q ${sd * 62} ${base - 13} ${outer[0]} ${outer[1]}`} stroke={OUT} strokeWidth={17} fill="none" strokeLinecap="round" />;
  };

  return (
    <svg viewBox="0 0 1080 1920" width="100%" height="100%" style={{ overflow: "visible" }}>
      <defs>
        <radialGradient id={`${id}bl`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor={K.blush} stopOpacity="0.75" />
          <stop offset="1" stopColor={K.blush} stopOpacity="0" />
        </radialGradient>
      </defs>
      <ellipse cx={540 + bx * 0.3} cy={1834} rx={250} ry={24} fill="#000" opacity={0.13} />
      {/* ---------------- blugi + adidași */}
      <g strokeLinejoin="round">
        <path d="M 364 1300 L 716 1300 L 712 1748 L 568 1748 L 548 1430 L 532 1430 L 512 1748 L 368 1748 Z" fill={K.jeans} stroke={OUT} strokeWidth={SW} />
        <path d="M 540 1318 L 540 1424" stroke={K.jeansDark} strokeWidth={5} />
        <path d="M 404 1330 L 410 1700 M 676 1330 L 670 1700" stroke={K.jeansDark} strokeWidth={4} opacity={0.7} />
        <path d="M 420 1546 L 432 1538 L 446 1550 L 460 1540 L 470 1552" stroke={K.cuff} strokeWidth={6} fill="none" strokeLinecap="round" />
        <path d="M 418 1560 L 470 1566" stroke={K.cuff} strokeWidth={5} strokeLinecap="round" />
        <path d="M 362 1700 L 516 1700 L 514 1752 L 364 1752 Z M 564 1700 L 718 1700 L 716 1752 L 566 1752 Z" fill={K.cuff} stroke={OUT} strokeWidth={SW} />
      </g>
      <Shoe x={440} y={1760} flip={1} />
      <Shoe x={640} y={1760} flip={-1} />
      {/* ---------------- partea de sus */}
      <g transform={`translate(${bx} 0) translate(540 1310) scale(${1 / Math.sqrt(pose.squash)} ${pose.squash}) rotate(${pose.lean}) translate(-540 -1310)`}>
        {arms("back")}
        {/* gluga din spatele gâtului */}
        <ellipse cx={540} cy={902} rx={112} ry={50} fill={K.hoodieDark} stroke={OUT} strokeWidth={SW} />
        {/* gâtul */}
        <path d="M 504 820 L 576 820 L 580 918 L 500 918 Z" fill={K.skinShade} stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
        {/* hanoracul */}
        <path
          d="M 398 916 C 362 930 346 984 344 1060 C 340 1150 346 1236 358 1300 L 722 1300 C 734 1236 740 1150 736 1060 C 734 984 718 930 682 916 C 640 902 600 926 540 926 C 480 926 440 902 398 916 Z"
          fill={K.hoodie}
          stroke={OUT}
          strokeWidth={SW}
          strokeLinejoin="round"
        />
        <path d="M 372 1000 C 366 1080 366 1180 376 1270" stroke={K.hoodieLight} strokeWidth={10} fill="none" strokeLinecap="round" opacity={0.6} />
        <path d="M 700 1000 C 708 1080 708 1180 700 1270" stroke={K.hoodieDark} strokeWidth={12} fill="none" strokeLinecap="round" opacity={0.6} />
        <rect x={352} y={1284} width={376} height={52} rx={18} fill={K.hoodieDark} stroke={OUT} strokeWidth={SW} />
        {[400, 460, 520, 580, 640].map((x) => (
          <line key={x} x1={x} y1={1296} x2={x} y2={1324} stroke={K.hoodie} strokeWidth={4} opacity={0.6} />
        ))}
        {arms("pocket")}
        {/* buzunarul cangur (acoperă mâinile băgate în buzunar) */}
        <path d="M 432 1146 L 648 1146 C 660 1186 672 1226 684 1266 L 396 1266 C 408 1226 420 1186 432 1146 Z" fill={K.hoodie} stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
        <path d="M 440 1166 L 640 1166" stroke={K.hoodieDark} strokeWidth={5} strokeDasharray="12 9" opacity={0.8} />
        {/* marginea glugii în față */}
        <path d="M 452 916 C 470 966 610 966 628 916" stroke={OUT} strokeWidth={30 + SW} fill="none" strokeLinecap="round" />
        <path d="M 452 916 C 470 966 610 966 628 916" stroke={K.hoodieDark} strokeWidth={30} fill="none" strokeLinecap="round" />
        {/* șireturile glugii, se leagănă */}
        {([-1, 1] as const).map((sd) => (
          <g key={sd} transform={`rotate(${swing} ${540 + sd * 34} 950)`}>
            <line x1={540 + sd * 34} y1={950} x2={540 + sd * 36} y2={1066} stroke={OUT} strokeWidth={14} strokeLinecap="round" />
            <line x1={540 + sd * 34} y1={950} x2={540 + sd * 36} y2={1066} stroke="#F4FAF9" strokeWidth={7} strokeLinecap="round" />
            <rect x={540 + sd * 36 - 8} y={1058} width={16} height={26} rx={6} fill={K.cap} stroke={OUT} strokeWidth={5} />
          </g>
        ))}
        {/* lănțișor cu os */}
        <g transform={`rotate(${swing * 0.5} 540 930)`}>
          <path d="M 476 936 Q 540 1040 604 936" stroke={OUT} strokeWidth={11} fill="none" strokeLinecap="round" />
          <path d="M 476 936 Q 540 1040 604 936" stroke={K.chain} strokeWidth={6} fill="none" strokeDasharray="9 6" strokeLinecap="round" />
          <g transform="translate(540 1004) rotate(-6)">
            <g fill={OUT} stroke={OUT} strokeWidth={10}>
              <rect x={-24} y={-8} width={48} height={16} rx={8} />
              {[-1, 1].map((sd2) => [-1, 1].map((v) => <circle key={`${sd2}${v}`} cx={sd2 * 26} cy={v * 8} r={10} />))}
            </g>
            <g fill={K.chain}>
              <rect x={-24} y={-8} width={48} height={16} rx={8} />
              {[-1, 1].map((sd2) => [-1, 1].map((v) => <circle key={`${sd2}${v}`} cx={sd2 * 26} cy={v * 8} r={10} />))}
            </g>
          </g>
        </g>
        {/* ---------------- capul */}
        <g transform={`translate(${540 + hx} ${716 + hy}) rotate(${pose.tilt} 0 150)`}>
          {/* buclele din spate (se leagănă) */}
          {([-1, 1] as const).map((sd) => (
            <g key={sd} transform={`rotate(${swing * 0.6} ${sd * 120} -100)`}>
              <g fill={OUT} stroke={OUT} strokeWidth={SW * 2}>{curlsBack(sd)}</g>
              <g fill={K.hair}>{curlsBack(sd)}</g>
              <path d={`M ${sd * 140} -60 q ${sd * 10} 10 ${sd * 2} 22 M ${sd * 136} -10 q ${sd * 10} 8 ${sd * 2} 18`} stroke={K.hairLight} strokeWidth={5} fill="none" strokeLinecap="round" />
            </g>
          ))}
          {/* urechi */}
          {([-1, 1] as const).map((sd) => (
            <g key={sd}>
              <ellipse cx={sd * 124} cy={14} rx={22} ry={32} fill={K.skin} stroke={OUT} strokeWidth={SW} />
              <path d={`M ${sd * 122} 0 q ${sd * 8} 14 0 28`} stroke={K.skinShade} strokeWidth={6} fill="none" strokeLinecap="round" />
              {sd === 1 ? <circle cx={128} cy={50} r={9} fill="none" stroke={K.chain} strokeWidth={5} /> : null}
            </g>
          ))}
          {/* fața */}
          <path d="M 0 -128 C 84 -128 124 -84 124 -6 C 124 72 92 132 0 150 C -92 132 -124 72 -124 -6 C -124 -84 -84 -128 0 -128 Z" fill={K.skin} stroke={OUT} strokeWidth={SW} />
          <path d="M 96 40 C 92 92 64 126 20 142" stroke={K.skinShade} strokeWidth={10} fill="none" strokeLinecap="round" opacity={0.55} />
          {/* bucle pe tâmple */}
          {([-1, 1] as const).map((sd) => (
            <g key={sd}>
              <circle cx={sd * 104} cy={-88} r={22} fill={K.hair} stroke={OUT} strokeWidth={SW} />
              <circle cx={sd * 116} cy={-62} r={17} fill={K.hair} stroke={OUT} strokeWidth={SW} />
            </g>
          ))}
          {([-1, 1] as const).map((sd) => (
            <ellipse key={sd} cx={sd * 80} cy={58} rx={34} ry={20} fill={`url(#${id}bl)`} opacity={clamp(pose.blush, 0, 1.3) / 1.1} />
          ))}
          {eye(-1)}
          {eye(1)}
          {/* nasul */}
          <path d="M 4 26 C -14 48 -12 62 8 62" stroke={OUT} strokeWidth={7} fill="none" strokeLinecap="round" />
          {/* gura */}
          {o < 0.05 ? (
            <path d={`M ${mx - mw} ${Ly} C ${mx - mw * 0.6} ${my + s * 20} ${mx + mw * 0.6} ${my + s * 20} ${mx + mw} ${Ry}`} stroke={OUT} strokeWidth={9} fill="none" strokeLinecap="round" />
          ) : (
            <g>
              <defs>
                <clipPath id={`${id}m`}>
                  <path d={mouthD} />
                </clipPath>
              </defs>
              <path d={mouthD} fill={K.mouth} />
              <g clipPath={`url(#${id}m)`}>
                {pose.mTeeth > 0.05 ? <rect x={mx - mw - 6} y={up - 30} width={mw * 2 + 12} height={30 + 14 * pose.mTeeth} rx={6} fill="#fff" /> : null}
                {pose.mTongue > 0.05 ? <ellipse cx={mx} cy={low - 4} rx={mw * 0.6} ry={12 + 20 * o * pose.mTongue} fill={K.tongue} /> : null}
              </g>
              <path d={mouthD} fill="none" stroke={OUT} strokeWidth={7} strokeLinejoin="round" />
            </g>
          )}
          {!onCap ? glasses : null}
          {/* șapca: sare puțin la șoc */}
          <g transform={`translate(0 ${-pose.capLift}) rotate(${-pose.capLift * 0.12} 0 -90)`}>
            <path d="M -132 -86 C -140 -196 -80 -252 0 -254 C 80 -252 140 -196 132 -86 Z" fill={K.cap} stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
            <path d="M 0 -250 L 0 -92 M -66 -232 Q -38 -160 -46 -90 M 66 -232 Q 38 -160 46 -90" stroke={K.capDark} strokeWidth={5} fill="none" opacity={0.7} />
            <circle cx={0} cy={-252} r={11} fill={K.capDark} stroke={OUT} strokeWidth={6} />
            <path d="M -150 -100 C -100 -80 100 -80 150 -100 C 162 -88 154 -66 128 -62 C 60 -52 -60 -52 -128 -62 C -154 -66 -162 -88 -150 -100 Z" fill={K.capDark} stroke={OUT} strokeWidth={SW} strokeLinejoin="round" />
            <g transform="translate(0 -160) scale(1.6)">
              <g fill="#fff" stroke={OUT} strokeWidth={3.5}>
                <ellipse cx={0} cy={8} rx={14} ry={11} />
                <ellipse cx={-14} cy={-8} rx={5.5} ry={7} />
                <ellipse cx={-5} cy={-15} rx={5.5} ry={7} />
                <ellipse cx={5} cy={-15} rx={5.5} ry={7} />
                <ellipse cx={14} cy={-8} rx={5.5} ry={7} />
              </g>
            </g>
          </g>
          {onCap ? <g transform={`translate(0 ${-pose.capLift})`}>{glasses}</g> : null}
          {brow(-1)}
          {brow(1)}
        </g>
        {arms("front")}
      </g>
    </svg>
  );
};
