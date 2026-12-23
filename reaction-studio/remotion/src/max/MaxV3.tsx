import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SpeechTrack, Viseme } from "../character/types";

// Doc Max v3 — design din studiul de piață: siluetă unică (căciulă cu urechi de câine), plasture pe nas,
// ochelari rotunzi în care se reflectă clipul, 4 culori fixe, fără contururi negre groase, mișcare fluidă.

export type MaxExpr =
  | "neutral"
  | "watch"
  | "talk"
  | "shock"
  | "laugh"
  | "aww"
  | "cringe"
  | "deadpan"
  | "confused"
  | "smug"
  | "horror"
  | "gasp"
  | "facepalm"
  | "proud";

export const MAX_EXPRS: MaxExpr[] = [
  "neutral", "watch", "talk", "shock", "laugh", "aww", "cringe", "deadpan", "confused", "smug", "horror", "gasp", "facepalm", "proud",
];

export const P = {
  skin: "#F1B289",
  skinShade: "#DE9068",
  skinDeep: "#C9764F",
  skinLight: "#FFD2B2",
  hair: "#3A2418",
  coral: "#FF7A45",
  coralDark: "#E85F2C",
  coralDeep: "#C94A1E",
  earBrown: "#8A5A3B",
  earLight: "#B07A52",
  teal: "#14A79B",
  tealDark: "#0C7A71",
  frame: "#1D3B40",
  coat: "#F8FBFB",
  coatShade: "#D9E6E9",
  mouth: "#5E1A26",
  tongue: "#F07482",
  teeth: "#FFFFFF",
  blush: "#FF6F6F",
  iris: "#5B3A25",
  white: "#FFFFFF",
  tear: "#8FD3FF",
};

type Pose = {
  tilt: number; dx: number; dy: number; squash: number; turn: number;
  bodyDy: number; bodySquash: number; lean: number;
  openL: number; openR: number; wide: number; pupil: number; lookX: number; lookY: number;
  eyes: "normal" | "happy" | "closed" | "sparkle" | "squint";
  browL: number; browR: number; tiltL: number; tiltR: number; squeeze: number;
  mOpen: number; mWidth: number; mSmile: number; mRound: number; mAsym: number; mTeeth: number; mTongue: number;
  mouth: "normal" | "grimace" | "wavy";
  blush: number; pale: number; glassesLift: number; glassesSlide: number; earPerk: number;
  hand: "none" | "facepalm" | "mouth" | "cheeks" | "thumb";
};

const BASE: Pose = {
  tilt: 0, dx: 0, dy: 0, squash: 1, turn: 0, bodyDy: 0, bodySquash: 1, lean: 0,
  openL: 0.95, openR: 0.95, wide: 1, pupil: 1, lookX: 0, lookY: 0, eyes: "normal",
  browL: 0, browR: 0, tiltL: 0, tiltR: 0, squeeze: 0,
  mOpen: 0, mWidth: 1, mSmile: 0.45, mRound: 0, mAsym: 0, mTeeth: 0, mTongue: 0, mouth: "normal",
  blush: 0.35, pale: 0, glassesLift: 0, glassesSlide: 0, earPerk: 0, hand: "none",
};

const EXPR: Record<MaxExpr, Partial<Pose>> = {
  neutral: {},
  watch: { lookX: 0.15, lookY: -0.55, browL: 6, browR: 6, mSmile: 0.2, openL: 0.95, openR: 0.95, tilt: -2 },
  talk: { browL: 6, browR: 6, mSmile: 0.4, openL: 0.95, openR: 0.95 },
  shock: { wide: 1.32, pupil: 0.45, openL: 1, openR: 1, browL: 42, browR: 42, tiltL: 0.15, tiltR: 0.15, mOpen: 0.95, mRound: 0.9, mWidth: 0.8, mSmile: -0.1, glassesLift: 60, earPerk: 1, dy: -26, squash: 1.05, blush: 0 },
  laugh: { eyes: "happy", mOpen: 0.75, mWidth: 1.12, mSmile: 1, mTeeth: 1, mTongue: 0.6, browL: 14, browR: 14, blush: 0.9, tilt: -4, earPerk: 0.4 },
  aww: { eyes: "sparkle", wide: 1.12, pupil: 1.25, openL: 1, openR: 1, mOpen: 0.28, mSmile: 1, mWidth: 0.92, mTongue: 0.3, browL: 16, browR: 16, tiltL: 0.5, tiltR: 0.5, blush: 1.3, tilt: 7, hand: "cheeks", earPerk: 0.3 },
  cringe: { eyes: "squint", mouth: "grimace", mOpen: 0.4, mWidth: 1.15, browL: -6, browR: -6, tiltL: 0.7, tiltR: 0.7, squeeze: 1, tilt: 10, dx: 20, pale: 0.3, blush: 0, earPerk: -0.4, bodySquash: 0.96 },
  deadpan: { openL: 0.4, openR: 0.4, pupil: 0.85, browL: -4, browR: -4, mSmile: 0, mWidth: 0.72, glassesSlide: 28, blush: 0, earPerk: -0.2 },
  confused: { browL: 34, browR: -2, tiltL: -0.1, tiltR: 0.25, wide: 0.95, lookX: 0.35, lookY: -0.3, mSmile: -0.15, mAsym: 26, mWidth: 0.8, tilt: 11, openR: 0.7 },
  smug: { openL: 0.5, openR: 0.55, browL: 24, browR: 2, mSmile: 0.75, mAsym: 30, mWidth: 0.85, tilt: -5, lookX: 0.2, blush: 0.5 },
  horror: { wide: 1.18, pupil: 0.28, openL: 1, openR: 1, browL: 18, browR: 18, tiltL: 0.85, tiltR: 0.85, mouth: "wavy", mWidth: 0.6, mSmile: -0.3, pale: 1, blush: 0, earPerk: -0.6, dy: 8 },
  gasp: { wide: 1.25, pupil: 0.6, openL: 1, openR: 1, browL: 32, browR: 32, tiltL: 0.3, tiltR: 0.3, mOpen: 0.55, mRound: 1, dy: -16, hand: "mouth", earPerk: 0.8, blush: 0.5 },
  facepalm: { openL: 0.05, openR: 0.05, browL: 4, browR: 4, tiltL: 0.6, tiltR: 0.6, mSmile: -0.55, mWidth: 0.85, tilt: -6, dy: 18, hand: "facepalm", earPerk: -0.5 },
  proud: { eyes: "happy", mOpen: 0.3, mSmile: 1, mTeeth: 1, mWidth: 1.08, browL: 16, browR: 16, tilt: -5, blush: 0.7, hand: "thumb", earPerk: 0.5 },
};

const NUM = Object.keys(BASE).filter((k) => typeof (BASE as any)[k] === "number") as (keyof Pose)[];
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
// mișcare organică: sumă de sinusuri cu perioade necorelate (nu se repetă vizibil)
const wob = (t: number, s: number) => Math.sin(t * 1.13 + s) * 0.6 + Math.sin(t * 0.71 + s * 2.3) * 0.3 + Math.sin(t * 2.03 + s * 0.7) * 0.1;

const VIS: Record<Viseme, { o: number; w: number; r: number; t: number; g: number }> = {
  X: { o: 0.02, w: 1, r: 0, t: 0, g: 0 },
  MBP: { o: 0, w: 0.94, r: 0, t: 0, g: 0 },
  AI: { o: 0.8, w: 1.04, r: 0, t: 0.45, g: 0.5 },
  E: { o: 0.42, w: 1.2, r: 0, t: 1, g: 0.2 },
  O: { o: 0.66, w: 0.8, r: 0.85, t: 0, g: 0.3 },
  U: { o: 0.32, w: 0.62, r: 1, t: 0, g: 0 },
  FV: { o: 0.16, w: 1, r: 0, t: 1, g: 0 },
  L: { o: 0.42, w: 1, r: 0, t: 0.7, g: 1 },
  CDG: { o: 0.28, w: 1.1, r: 0, t: 0.9, g: 0.2 },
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

export type MaxProps = {
  expr: MaxExpr;
  prev?: MaxExpr;
  start: number; // cadrul la care începe expresia
  talk?: SpeechTrack | null;
  talkStart?: number;
  look?: { x: number; y: number } | null;
  reflect?: string | null; // imagine care se reflectă în lentile (clipul la care se uită)
  seed?: number;
  view?: "full" | "bust" | "head";
};

const poseAt = (frame: number, fps: number, p: MaxProps) => {
  const local = frame - p.start;
  const t = Math.max(0, local) / fps;
  const a: Pose = { ...BASE, ...EXPR[p.prev ?? "neutral"] };
  const b: Pose = { ...BASE, ...EXPR[p.expr] };
  const k = local <= 0 ? 0 : spring({ frame: local, fps, config: { damping: 13, stiffness: 150, mass: 0.85 } });
  const pose: Pose = { ...b };
  for (const key of NUM) (pose as any)[key] = lerp(a[key] as number, b[key] as number, k);
  pose.eyes = k > 0.35 ? b.eyes : a.eyes;
  pose.mouth = k > 0.35 ? b.mouth : a.mouth;
  pose.hand = b.hand !== "none" ? b.hand : k > 0.5 ? "none" : a.hand;
  const handK = b.hand !== "none" ? clamp(k, 0, 1.1) : 1 - clamp(k, 0, 1);
  const seed = p.seed ?? 1;
  const T = frame / fps;
  const ex = { shake: 0, handK, tearsOn: false, laughB: 0, steam: 0 };

  // anticipare, impact, bucle specifice
  if (p.expr === "shock") {
    if (t < 0.09) {
      pose.squash = 0.93;
      pose.dy += 14;
      pose.openL = pose.openR = 0.35;
    }
    pose.glassesLift = 80 * Math.exp(-Math.pow((t - 0.3) / 0.22, 2));
    ex.shake = 8 * Math.exp(-t * 3.2);
  }
  if (p.expr === "laugh") {
    const bb = Math.abs(Math.sin(t * Math.PI * 4.3));
    const f = Math.min(1, t / 0.15);
    pose.dy -= 7 * bb * f;
    pose.bodyDy += 6 * bb * f;
    pose.mOpen = 0.62 + 0.28 * bb;
    pose.tilt += 2.5 * Math.sin(t * Math.PI * 2 * 0.9);
    ex.laughB = bb;
    ex.tearsOn = t > 0.45;
  }
  if (p.expr === "aww") pose.tilt += 5 * Math.sin(t * Math.PI * 2 * 0.65);
  if (p.expr === "cringe") ex.shake = 3;
  if (p.expr === "horror") ex.shake = 1.8;
  if (p.expr === "gasp") ex.shake = 3 * Math.exp(-t * 2);
  if (p.expr === "facepalm" && t > 0.55) pose.tilt += 3 * Math.sin((t - 0.55) * Math.PI * 2 * 1.1);
  if (p.expr === "smug" && t < 1.3) pose.browL += 9 * Math.sin(t * Math.PI * 2 * 2.6);
  if (p.expr === "deadpan") {
    const sb = t - 1.0;
    if (sb > 0 && sb < 0.6) {
      const c = 0.4 * Math.abs(Math.cos((sb / 0.6) * Math.PI));
      pose.openL = Math.min(pose.openL, c);
      pose.openR = Math.min(pose.openR, c);
    }
  }

  // viață: respirație, legănare organică, priviri, clipit cu pleoapă
  const calm = p.expr === "deadpan" ? 0.2 : 1;
  pose.bodySquash += 0.009 * Math.sin(T * Math.PI * 2 / 3.4) * calm;
  pose.tilt += 2.2 * wob(T * 0.9, seed) * calm;
  pose.dx += 6 * wob(T * 0.7, seed + 3) * calm;
  pose.dy += 4 * wob(T * 1.1, seed + 7) * calm;
  if (p.look) {
    pose.lookX = lerp(pose.lookX, p.look.x, 0.85);
    pose.lookY = lerp(pose.lookY, p.look.y, 0.85);
  } else if (pose.eyes === "normal" || pose.eyes === "sparkle") {
    // priviri scurte (sacade): țintă nouă la ~1,3 s, mutare rapidă
    const slot = Math.floor((T + seed) / 1.3);
    const rnd = (n: number) => Math.sin(n * 12.9898 + seed * 78.233) * 43758.5453 % 1;
    const tx = (rnd(slot) - 0.5) * 0.25;
    const ty = (rnd(slot + 99) - 0.5) * 0.18;
    pose.lookX += tx;
    pose.lookY += ty;
  }
  const period = 3.1 + (seed % 3) * 0.45;
  const bt = (T + seed * 0.53) % period;
  if (bt < 0.14 && (pose.eyes === "normal" || pose.eyes === "sparkle") && p.expr !== "deadpan" && p.expr !== "shock") {
    const c = Math.abs(bt / 0.07 - 1);
    pose.openL = Math.min(pose.openL, c);
    pose.openR = Math.min(pose.openR, c);
  }

  // vorbire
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
      if (p.expr === "laugh") {
        pose.mOpen = Math.max(pose.mOpen, 0.55 + 0.3 * amp);
      } else if (pose.mouth === "normal") {
        pose.mOpen = Math.max(o, pose.mOpen * 0.3);
        pose.mWidth = lerp(pose.mWidth, lerp(A.w, B.w, k2), 0.7);
        pose.mRound = lerp(A.r, B.r, k2);
        pose.mTeeth = Math.max(lerp(A.t, B.t, k2), pose.mTeeth * 0.5);
        pose.mTongue = lerp(A.g, B.g, k2);
      } else {
        pose.mOpen = Math.max(pose.mOpen, o * 0.5);
      }
      pose.dy -= 8 * amp;
      pose.tilt += 2.5 * amp * Math.sin(tt * 6.7);
      pose.browL += 8 * amp;
      pose.browR += 8 * amp;
    }
  }
  return { pose, ex, t, amp };
};

// ------------------------------------------------------------------ desen
const FACE = "M 0 -310 C 178 -310 302 -198 306 -40 C 310 124 250 252 150 306 C 94 334 -94 334 -150 306 C -250 252 -310 124 -306 -40 C -302 -198 -178 -310 0 -310 Z";

const Eye: React.FC<{ pose: Pose; side: -1 | 1; id: string; t: number }> = ({ pose, side, id, t }) => {
  const cx = side * 128 + pose.turn * 26;
  const cy = 12;
  if (pose.eyes === "happy") {
    return (
      <g>
        <path d={`M ${cx - 62} ${cy + 18} Q ${cx} ${cy - 56} ${cx + 62} ${cy + 18}`} stroke={P.hair} strokeWidth={17} fill="none" strokeLinecap="round" />
        <path d={`M ${cx - 44} ${cy + 52} Q ${cx} ${cy + 66} ${cx + 44} ${cy + 52}`} stroke={P.skinShade} strokeWidth={10} fill="none" strokeLinecap="round" />
      </g>
    );
  }
  if (pose.eyes === "squint") {
    const o = side === -1 ? 1 : -1;
    return (
      <path d={`M ${cx - o * 52} ${cy - 40} L ${cx + o * 40} ${cy} L ${cx - o * 52} ${cy + 40}`} stroke={P.hair} strokeWidth={17} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    );
  }
  const open = clamp(side === -1 ? pose.openL : pose.openR, 0, 1);
  const rx = 78 * pose.wide;
  const ry = 92 * pose.wide;
  const ir = 45 * pose.wide * (0.42 + 0.58 * Math.min(pose.pupil, 1)) * (pose.eyes === "sparkle" ? 1.18 : 1);
  const pr = 22 * pose.wide * pose.pupil;
  const ix = cx + pose.lookX * (rx - ir - 10);
  const iy = cy + pose.lookY * (ry - ir - 12);
  const top = cy - ry;
  const lid = top + 2 * ry * (1 - open) - 4;
  return (
    <g>
      <defs>
        <clipPath id={`${id}e${side}`}>
          <ellipse cx={cx} cy={cy} rx={rx} ry={ry} />
        </clipPath>
        <radialGradient id={`${id}ig${side}`} cx="0.4" cy="0.35" r="0.7">
          <stop offset="0" stopColor="#8A5B3A" />
          <stop offset="1" stopColor={P.iris} />
        </radialGradient>
      </defs>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill={P.white} />
      <g clipPath={`url(#${id}e${side})`}>
        <ellipse cx={cx} cy={cy - ry * 0.85} rx={rx * 1.1} ry={ry * 0.45} fill="#C9D6E3" opacity={0.55} />
        <circle cx={ix} cy={iy} r={ir} fill={`url(#${id}ig${side})`} />
        <circle cx={ix} cy={iy} r={pr} fill="#1A110B" />
        <circle cx={ix - ir * 0.34} cy={iy - ir * 0.38} r={Math.max(6, ir * 0.3)} fill="#fff" />
        <circle cx={ix + ir * 0.32} cy={iy + ir * 0.3} r={Math.max(3, ir * 0.13)} fill="#fff" opacity={0.9} />
        {pose.eyes === "sparkle" ? (
          <g fill="#fff">
            <circle cx={ix + ir * 0.38} cy={iy - ir * 0.42} r={ir * 0.12} opacity={0.6 + 0.4 * Math.abs(Math.sin(t * 5 + side))} />
            <circle cx={ix - ir * 0.42} cy={iy + ir * 0.36} r={ir * 0.09} opacity={0.5 + 0.5 * Math.abs(Math.sin(t * 4 - side))} />
            <path
              d={`M ${ix + ir * 0.1} ${iy - ir * 0.72} l ${ir * 0.07} ${ir * 0.16} l ${ir * 0.16} ${ir * 0.07} l ${-ir * 0.16} ${ir * 0.07} l ${-ir * 0.07} ${ir * 0.16} l ${-ir * 0.07} ${-ir * 0.16} l ${-ir * 0.16} ${-ir * 0.07} l ${ir * 0.16} ${-ir * 0.07} Z`}
              opacity={0.85}
            />
          </g>
        ) : null}
        {/* pleoapa: o formă curbă din piele, nu un dreptunghi */}
        {open < 0.995 ? (
          <path
            d={`M ${cx - rx - 10} ${top - 12} L ${cx + rx + 10} ${top - 12} L ${cx + rx + 10} ${lid} Q ${cx} ${lid + 26 * (1 - open) + 10} ${cx - rx - 10} ${lid} Z`}
            fill={P.skin}
          />
        ) : null}
      </g>
      {open < 0.995 ? (
        <path d={`M ${cx - rx * 0.98} ${lid + 3} Q ${cx} ${lid + 26 * (1 - open) + 13} ${cx + rx * 0.98} ${lid + 3}`} stroke={P.skinDeep} strokeWidth={6} fill="none" strokeLinecap="round" />
      ) : null}
      <path d={`M ${cx + side * rx * 0.86} ${Math.min(lid, cy - ry * 0.5)} q ${side * 18} ${-12} ${side * 30} ${-12}`} stroke={P.hair} strokeWidth={8} fill="none" strokeLinecap="round" />
    </g>
  );
};

const Mouth: React.FC<{ pose: Pose; id: string }> = ({ pose, id }) => {
  const mx = pose.turn * 30 + pose.mAsym * 0.35;
  const my = 222;
  const w = 96 * pose.mWidth * (1 - 0.38 * pose.mRound);
  const s = pose.mSmile;
  const o = clamp(pose.mOpen, 0, 1.1);
  const asym = pose.mAsym;
  if (pose.mouth === "grimace") {
    const hh = 40 + 40 * o;
    const ww = 104 * pose.mWidth;
    return (
      <g>
        <rect x={mx - ww} y={my - hh / 2} width={ww * 2} height={hh} rx={hh / 2.3} fill={P.mouth} />
        <rect x={mx - ww + 8} y={my - hh / 2 + 6} width={ww * 2 - 16} height={hh - 12} rx={(hh - 12) / 2.3} fill={P.teeth} />
        {[-2, -1, 0, 1, 2].map((i) => (
          <line key={i} x1={mx + i * ww * 0.33} y1={my - hh / 2 + 8} x2={mx + i * ww * 0.33} y2={my + hh / 2 - 8} stroke="#D6DDE3" strokeWidth={4} />
        ))}
        <line x1={mx - ww + 14} y1={my} x2={mx + ww - 14} y2={my} stroke="#D6DDE3" strokeWidth={4} />
      </g>
    );
  }
  if (pose.mouth === "wavy" && o < 0.12) {
    const pts = Array.from({ length: 15 }, (_, i) => {
      const x = mx - w + (2 * w * i) / 14;
      return `${i ? "L" : "M"} ${x} ${my + 8 * Math.sin(i * 1.5)}`;
    }).join(" ");
    return <path d={pts} stroke={P.mouth} strokeWidth={11} fill="none" strokeLinecap="round" strokeLinejoin="round" />;
  }
  // formă unică (aceeași topologie mereu) → se transformă lin între vorbire și emoții
  const Lx = mx - w;
  const Rx = mx + w;
  const Ly = my - s * 30 + asym * 0.3;
  const Ry = my - s * 30 - asym * 0.3;
  const thick = 5 + 4 * (1 - o);
  const up = my - s * 8 - o * 14 - pose.mRound * o * 24;
  const low = my + o * 118 + Math.max(0, s) * 36 + pose.mRound * o * 18 + thick;
  const d = `M ${Lx} ${Ly} C ${Lx + w * 0.4} ${up} ${Rx - w * 0.4} ${up} ${Rx} ${Ry} C ${Rx - w * 0.3} ${low} ${Lx + w * 0.3} ${low} ${Lx} ${Ly} Z`;
  if (o < 0.05) {
    return (
      <path
        d={`M ${Lx} ${Ly} C ${Lx + w * 0.4} ${my + s * 40} ${Rx - w * 0.4} ${my + s * 40} ${Rx} ${Ry}`}
        stroke={P.mouth}
        strokeWidth={12}
        fill="none"
        strokeLinecap="round"
      />
    );
  }
  return (
    <g>
      <defs>
        <clipPath id={`${id}m`}>
          <path d={d} />
        </clipPath>
      </defs>
      <path d={d} fill={P.mouth} />
      <g clipPath={`url(#${id}m)`}>
        {pose.mTeeth > 0.05 ? <rect x={Lx - 10} y={up - 50} width={w * 2 + 20} height={50 + 26 * pose.mTeeth} rx={12} fill={P.teeth} /> : null}
        {pose.mTongue > 0.05 ? <ellipse cx={mx} cy={low - 8} rx={w * 0.62} ry={22 + 36 * o * pose.mTongue} fill={P.tongue} /> : null}
      </g>
      <path d={d} fill="none" stroke={P.skinDeep} strokeWidth={4} opacity={0.5} />
    </g>
  );
};

const Brows: React.FC<{ pose: Pose }> = ({ pose }) => (
  <g>
    {([-1, 1] as const).map((side) => {
      const raise = side === -1 ? pose.browL : pose.browR;
      const tl = (side === -1 ? pose.tiltL : pose.tiltR) * 30;
      const base = -88 - raise;
      const cx = side * (128 - pose.squeeze * 14) + pose.turn * 24;
      const inner: [number, number] = [cx - side * 58, base - tl];
      const outer: [number, number] = [cx + side * 62, base + tl * 0.5];
      const mid: [number, number] = [cx, base - 20 - tl * 0.2];
      return (
        <path key={side} d={`M ${inner[0]} ${inner[1]} Q ${mid[0]} ${mid[1]} ${outer[0]} ${outer[1]}`} stroke={P.hair} strokeWidth={30} fill="none" strokeLinecap="round" />
      );
    })}
  </g>
);

// mâini simple, desenate plat: întâi silueta într-o nuanță mai închisă (contur discret), apoi umplerea
const handShapes = (thumb: boolean) => (
  <>
    <rect x={-70} y={-40} width={140} height={150} rx={60} />
    {[-48, -16, 16, 48].map((fx, i) => (
      <rect key={i} x={fx - 17} y={-122 + Math.abs(i - 1.5) * 11} width={34} height={112} rx={17} />
    ))}
    {thumb ? <rect x={-112} y={-6} width={46} height={98} rx={23} transform="rotate(-32 -89 43)" /> : null}
  </>
);

const Mitten: React.FC<{ x: number; y: number; rot: number; s?: number; thumb?: boolean }> = ({ x, y, rot, s = 1, thumb = true }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <g fill={P.skinDeep} stroke={P.skinDeep} strokeWidth={14} strokeLinejoin="round">
      {handShapes(thumb)}
    </g>
    <g fill={P.skin}>{handShapes(thumb)}</g>
    {[-32, 0, 32].map((fx) => (
      <line key={fx} x1={fx} y1={-96} x2={fx} y2={-34} stroke={P.skinShade} strokeWidth={5} strokeLinecap="round" />
    ))}
    <ellipse cx={8} cy={44} rx={44} ry={28} fill={P.skinShade} opacity={0.35} />
  </g>
);

// pumn cu degetul mare în sus
const Thumb: React.FC<{ x: number; y: number; rot?: number; s?: number }> = ({ x, y, rot = 0, s = 1 }) => {
  const shapes = (
    <>
      <rect x={-72} y={-50} width={144} height={128} rx={48} />
      <rect x={-60} y={-168} width={48} height={140} rx={24} />
    </>
  );
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      <g fill={P.skinDeep} stroke={P.skinDeep} strokeWidth={14} strokeLinejoin="round">{shapes}</g>
      <g fill={P.skin}>{shapes}</g>
      {[-14, 16, 46].map((yy) => (
        <path key={yy} d={`M -8 ${yy} Q 30 ${yy - 8} 66 ${yy}`} stroke={P.skinShade} strokeWidth={5} fill="none" strokeLinecap="round" />
      ))}
      <rect x={-74} y={70} width={148} height={220} rx={50} fill={P.coat} />
      <rect x={-74} y={70} width={148} height={40} rx={20} fill={P.coatShade} />
    </g>
  );
};

export const MaxV3: React.FC<MaxProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { pose, ex, t } = poseAt(frame, fps, props);
  // urechile căciulii: rămân în urma capului (inerție) și revin cu arc
  const p1 = poseAt(frame - 2, fps, props).pose;
  const p2 = poseAt(frame - 5, fps, props).pose;
  const vel = (pose.tilt - p1.tilt) * 1.2 + (pose.tilt - p2.tilt) * 0.6 + (pose.dy - p1.dy) * 0.25;
  const earSwing = clamp(-vel * 2.4, -26, 26);
  const id = `mx${props.seed ?? 1}${props.view ?? "full"}`;
  const sh = ex.shake * Math.sin(frame * 2.7);
  const shy = ex.shake * 0.6 * Math.cos(frame * 3.1);
  const T = frame / fps;
  const vb = props.view === "head" ? "170 380 740 740" : props.view === "bust" ? "100 380 880 880" : "0 0 1080 1920";
  const hx = 540 + pose.dx + sh;
  const hy = 860 + pose.dy + shy;
  const hs = pose.squash;
  return (
    <svg viewBox={vb} width="100%" height="100%" style={{ overflow: "visible" }}>
      <defs>
        <radialGradient id={`${id}bl`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor={P.blush} stopOpacity="0.75" />
          <stop offset="1" stopColor={P.blush} stopOpacity="0" />
        </radialGradient>
        <clipPath id={`${id}face`}>
          <path d={FACE} />
        </clipPath>
        <linearGradient id={`${id}coat`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor={P.coatShade} />
          <stop offset="0.25" stopColor={P.coat} />
          <stop offset="0.75" stopColor={P.coat} />
          <stop offset="1" stopColor={P.coatShade} />
        </linearGradient>
      </defs>
      {/* ---------------- corp */}
      <g transform={`translate(0 ${pose.bodyDy - 40}) translate(540 1960) scale(${1 / Math.sqrt(pose.bodySquash)} ${pose.bodySquash}) translate(-540 -1960)`}>
        <path d="M 455 1100 L 625 1100 L 640 1280 L 440 1280 Z" fill={P.skinShade} />
        <path d="M 120 1960 C 125 1600 210 1420 350 1350 L 470 1300 L 610 1300 L 730 1350 C 870 1420 955 1600 960 1960 Z" fill={`url(#${id}coat)`} />
        <path d="M 470 1300 L 610 1300 L 540 1520 Z" fill={P.teal} />
        <path d="M 498 1300 L 582 1300 L 540 1385 Z" fill={P.skinShade} />
        {([-1, 1] as const).map((s) => (
          <path key={s} d={`M ${540 + s * 72} 1300 L ${540 + s * 170} 1352 L ${540 + s * 118} 1440 L ${540 + s * 30} 1640 L ${540 + s * 6} 1560 Z`} fill={P.coatShade} />
        ))}
        {/* stetoscop corai (accentul de culoare) */}
        <path d="M 478 1305 C 410 1400 420 1520 520 1580 M 602 1305 C 670 1400 660 1520 560 1580" stroke={P.coral} strokeWidth={16} fill="none" strokeLinecap="round" />
        <path d="M 520 1580 Q 540 1594 560 1580 M 540 1588 L 545 1660" stroke={P.coral} strokeWidth={16} fill="none" strokeLinecap="round" />
        <circle cx={546} cy={1690} r={34} fill="#C9D3DA" />
        <circle cx={546} cy={1690} r={18} fill="#9AA6AF" />
        <rect x={668} y={1470} width={190} height={78} rx={20} fill="#fff" />
        <rect x={668} y={1470} width={190} height={78} rx={20} fill="none" stroke={P.coatShade} strokeWidth={4} />
        <g transform="translate(710 1509) scale(1.5)" fill={P.teal}>
          <ellipse cx={0} cy={7} rx={13} ry={10} />
          <ellipse cx={-13} cy={-7} rx={5} ry={6.5} />
          <ellipse cx={-4.5} cy={-14} rx={5} ry={6.5} />
          <ellipse cx={4.5} cy={-14} rx={5} ry={6.5} />
          <ellipse cx={13} cy={-7} rx={5} ry={6.5} />
        </g>
        <text x={738} y={1522} fontFamily="Rubik" fontWeight={900} fontSize={36} fill={P.tealDark}>
          MAX
        </text>
      </g>
      {/* ---------------- cap */}
      <g transform={`translate(${hx} ${hy + 330}) rotate(${pose.tilt}) scale(${1 / Math.sqrt(hs)} ${hs}) translate(0 -330)`}>
        {/* urechi umane */}
        {([-1, 1] as const).map((s) => (
          <g key={s}>
            <ellipse cx={s * 300} cy={48} rx={46} ry={64} fill={P.skin} />
            <ellipse cx={s * 304} cy={50} rx={22} ry={38} fill={P.skinShade} />
          </g>
        ))}
        <path d={FACE} fill={P.skin} />
        <g clipPath={`url(#${id}face)`}>
          <ellipse cx={170} cy={60} rx={150} ry={300} fill={P.skinShade} opacity={0.28} />
          <ellipse cx={0} cy={-170} rx={320} ry={70} fill={P.skinShade} opacity={0.45} />
          <rect x={-320} y={-320} width={640} height={320} fill="#86A8FF" opacity={0.5 * pose.pale} />
        </g>
        {/* obraji */}
        {([-1, 1] as const).map((s) => (
          <ellipse key={s} cx={s * 196 + pose.turn * 20} cy={158} rx={78} ry={46} fill={`url(#${id}bl)`} opacity={clamp(pose.blush, 0, 1.4) / 1.2} />
        ))}
        <Eye pose={pose} side={-1} id={id} t={t} />
        <Eye pose={pose} side={1} id={id} t={t} />
        {/* nas + plasture (semnătura: pacienții îl mai mușcă) */}
        <ellipse cx={pose.turn * 34} cy={122} rx={52} ry={42} fill={P.skinShade} />
        <ellipse cx={pose.turn * 34 - 14} cy={110} rx={16} ry={11} fill={P.skinLight} opacity={0.9} />
        <g transform={`translate(${pose.turn * 34 + 6} 96) rotate(-14)`}>
          <rect x={-68} y={-20} width={136} height={40} rx={20} fill="#F6D7B0" />
          <rect x={-22} y={-15} width={44} height={30} rx={8} fill="#E9BF8E" />
          {[-48, -36, 36, 48].map((x) => (
            <circle key={x} cx={x} cy={0} r={3} fill="#D9A877" />
          ))}
        </g>
        <Mouth pose={pose} id={id} />
        {/* ochelari: sar la șoc, alunecă pe nas la „deadpan”, reflectă clipul */}
        <g transform={`translate(${pose.turn * 22} ${-pose.glassesLift + pose.glassesSlide})`}>
          {([-1, 1] as const).map((s) => (
            <g key={s}>
              <defs>
                <clipPath id={`${id}lens${s}`}>
                  <circle cx={s * 128} cy={12} r={112} />
                </clipPath>
              </defs>
              <circle cx={s * 128} cy={12} r={112} fill="#DFF6FF" opacity={0.12} />
              {props.reflect ? (
                <g clipPath={`url(#${id}lens${s})`} opacity={0.22}>
                  <image href={props.reflect} x={s * 128 - 112} y={-100} width={224} height={224} preserveAspectRatio="xMidYMid slice" transform={`scale(-1 1) translate(${-2 * s * 128} 0)`} />
                </g>
              ) : null}
              <g clipPath={`url(#${id}lens${s})`}>
                <rect x={s * 128 - 160} y={-140} width={70} height={400} fill="#fff" opacity={0.22} transform={`rotate(28 ${s * 128} 12) translate(${((T * 0.35 + s) % 1) * 30} 0)`} />
              </g>
              <circle cx={s * 128} cy={12} r={112} fill="none" stroke={P.frame} strokeWidth={11} />
              <line x1={s * 240} y1={0} x2={s * 296} y2={18} stroke={P.frame} strokeWidth={10} strokeLinecap="round" />
            </g>
          ))}
          <path d="M -18 -8 Q 0 -26 18 -8" stroke={P.frame} strokeWidth={10} fill="none" strokeLinecap="round" />
        </g>
        {/* căciula tricotată, cu urechi de câine */}
        {([-1, 1] as const).map((s) => (
          <g key={`ear${s}`} transform={`rotate(${s * (-6 + pose.earPerk * -16) + earSwing} ${s * 232} -318)`}>
            <path
              d={`M ${s * 200} -330 C ${s * 300} -360 ${s * 400} -300 ${s * 410} -170 C ${s * 418} -60 ${s * 372} 10 ${s * 330} 0 C ${s * 290} -8 ${s * 268} -120 ${s * 240} -250 Z`}
              fill={P.earBrown}
            />
            <path
              d={`M ${s * 236} -300 C ${s * 300} -320 ${s * 362} -270 ${s * 372} -170 C ${s * 378} -90 ${s * 352} -40 ${s * 330} -44 C ${s * 306} -50 ${s * 290} -140 ${s * 266} -240 Z`}
              fill={P.earLight}
              opacity={0.7}
            />
          </g>
        ))}
        <path d="M -334 -150 C -344 -350 -205 -470 0 -474 C 205 -470 344 -350 334 -150 Z" fill={P.coral} />
        {[-240, -160, -80, 0, 80, 160, 240].map((x) => (
          <path key={x} d={`M ${x} -150 Q ${x * 1.06} -320 ${x * 0.7} -448`} stroke={P.coralDark} strokeWidth={9} fill="none" opacity={0.55} strokeLinecap="round" />
        ))}
        <ellipse cx={-120} cy={-380} rx={70} ry={30} fill="#fff" opacity={0.16} transform="rotate(-20 -120 -380)" />
        <rect x={-344} y={-250} width={688} height={110} rx={54} fill={P.coralDark} />
        {Array.from({ length: 21 }).map((_, i) => (
          <rect key={i} x={-330 + i * 32} y={-240} width={12} height={90} rx={6} fill={P.coralDeep} opacity={0.45} />
        ))}
        {/* șuvițe de păr sub căciulă */}
        <path d="M -296 -150 C -300 -90 -286 -40 -262 -10 C -262 -60 -258 -110 -240 -150 Z" fill={P.hair} />
        <path d="M 296 -150 C 300 -90 286 -40 262 -10 C 262 -60 258 -110 240 -150 Z" fill={P.hair} />
        <path d="M -70 -146 C -60 -110 -20 -100 6 -118 C 20 -100 60 -104 72 -146 Z" fill={P.hair} />
        <Brows pose={pose} />
        {/* lacrimi de râs */}
        {ex.tearsOn && pose.eyes === "happy"
          ? ([-1, 1] as const).map((s) => (
              <g key={s} transform={`translate(${s * 212} ${30 + 3 * Math.sin(T * 9 + s)})`}>
                <path d="M 0 -18 C 10 -5 13 3 13 9 C 13 17 7 22 0 22 C -7 22 -13 17 -13 9 C -13 3 -10 -5 0 -18 Z" fill={P.tear} />
                <circle cx={-3} cy={7} r={3.5} fill="#fff" />
              </g>
            ))
          : null}
        {/* transpirație (cringe/groază/icnet) */}
        {props.expr === "cringe" || props.expr === "horror" || props.expr === "gasp"
          ? [0, 1].map((i) => {
              const ph = (t * 0.9 + i * 0.5) % 1;
              return (
                <g key={i} transform={`translate(${250 + i * 30} ${-110 + 230 * ph}) scale(${1 - 0.25 * ph})`} opacity={1 - ph * 0.6}>
                  <path d="M 0 -34 C 18 -8 22 4 22 12 C 22 26 12 34 0 34 C -12 34 -22 26 -22 12 C -22 4 -18 -8 0 -34 Z" fill={P.tear} />
                  <ellipse cx={-6} cy={14} rx={5} ry={7} fill="#fff" opacity={0.8} />
                </g>
              );
            })
          : null}
        {/* linii de groază */}
        {pose.pale > 0.5 ? (
          <g clipPath={`url(#${id}face)`} opacity={(pose.pale - 0.5) * 2}>
            {[-160, -110, -60, -10, 40, 90, 140].map((x, i) => (
              <line key={x} x1={x} y1={-160} x2={x} y2={-60 - (i % 2) * 40} stroke="#6A5ACD" strokeWidth={9} strokeLinecap="round" />
            ))}
          </g>
        ) : null}
        {/* mâini */}
        {pose.hand === "facepalm" ? <Mitten x={70} y={70 + (1 - ex.handK) * 900} rot={-8} s={1.22} /> : null}
        {pose.hand === "mouth" ? <Mitten x={-10} y={300 + (1 - ex.handK) * 800} rot={-62} s={0.9} /> : null}
        {pose.hand === "cheeks"
          ? ([-1, 1] as const).map((s) => <Mitten key={s} x={s * 262} y={262 + (1 - ex.handK) * 800} rot={s * 22} s={0.8} thumb={false} />)
          : null}
        {pose.hand === "thumb" ? <Thumb x={300} y={330 + (1 - ex.handK) * 700} rot={8} s={0.95} /> : null}
      </g>
    </svg>
  );
};
