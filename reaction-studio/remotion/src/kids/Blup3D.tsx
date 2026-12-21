import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SpeechTrack, Viseme } from "../character/types";
import { N, SHAPES, V2 } from "./shapes";

// Blup 3D: jeleu lucios ca o bomboană gumată, în același stil cu ilustrațiile 3D (fără contur negru): gradient de
// volum, lumină care trece prin jeleu, reflexe speculare, umbră de contact moale. Fața și brațele au expresii
// (curios, gânditor, entuziasmat, „uau”, râde, „ups”), iar gura urmează vocea.
export type Expr = "happy" | "curious" | "think" | "excited" | "wow" | "laugh" | "oops";
export type Arms = "down" | "cheer" | "point" | "wave" | "hold" | "shrug" | "listen";

const INK = "#3A0A1E";
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const f1 = (v: number) => v.toFixed(1);
const smooth = (pts: V2[]): string => {
  const n = pts.length;
  const P = (i: number) => pts[(i + n) % n];
  let d = `M ${f1(pts[0][0])} ${f1(pts[0][1])}`;
  for (let i = 0; i < n; i++) {
    const p0 = P(i - 1);
    const p1 = P(i);
    const p2 = P(i + 1);
    const p3 = P(i + 2);
    d += ` C ${f1(p1[0] + (p2[0] - p0[0]) / 6)} ${f1(p1[1] + (p2[1] - p0[1]) / 6)} ${f1(p2[0] - (p3[0] - p1[0]) / 6)} ${f1(p2[1] - (p3[1] - p1[1]) / 6)} ${f1(p2[0])} ${f1(p2[1])}`;
  }
  return `${d} Z`;
};

// Sincronizarea gurii ca în desenele animate (formele Preston Blair): fiecare sunet are forma lui de gură, din
// vizemele replicii (studio/voice.py: M/B/P închis, A larg, E lat cu dinții, O rotund, U țuguiat, F/V cu dinții pe
// buză, L cu limba sus, C/D/G cu dinții apropiați), iar cât de deschisă e gura vine din volumul vocii.
const visAt = (tr: SpeechTrack, t: number): Viseme => {
  let v: Viseme = "X";
  for (const q of tr.visemes ?? []) {
    if (q.t > t) break;
    v = q.v;
  }
  return v;
};

const LIP = "#C81E4E";
const TONGUE = "#FF7A95";

// o = deschiderea (0..1, din volum); s = zâmbetul (1 = colțurile gurii în sus, la expresiile vesele).
// Formele sunt exagerate (gură mai mare, deschidere mai largă), ca în desenele pentru cei mici: se citesc de departe.
const MOUTH_K = 1.15;
const talkMouth = (v: Viseme, o: number, s: number, id: string): React.ReactElement => {
  const y0 = 26;
  const big = (el: React.ReactElement) => <g transform={`translate(0 ${y0}) scale(${MOUTH_K}) translate(0 ${-y0})`}>{el}</g>;
  const line = (w: number, bend: number, sw: number) => (
    <path d={`M ${-w} ${y0 + 4} Q 0 ${y0 + 4 + bend} ${w} ${y0 + 4}`} stroke={INK} strokeWidth={sw} fill="none" strokeLinecap="round" />
  );
  // între cuvinte: zâmbetul obișnuit al lui Blup (puțin mai mic), ca să nu sară gura la final
  if (v === "X") return big(line(20 + 8 * s, 3 + 19 * s, 8));
  if (v === "MBP") return big(line(26, 2 + 8 * s, 10));
  if (v === "O" || v === "U") {
    const rx = v === "O" ? 19 + o * 5 : 12 + o * 3;
    const ry = v === "O" ? 17 + o * 19 : 12 + o * 6;
    const cy = y0 + ry * 0.9;
    return big(
      <g>
        <ellipse cx={0} cy={cy} rx={rx} ry={ry} fill={INK} stroke={v === "U" ? LIP : "none"} strokeWidth={5} />
        <ellipse cx={0} cy={cy + ry * 0.55} rx={rx * 0.55} ry={ry * 0.28} fill={TONGUE} />
      </g>,
    );
  }
  const spec: Record<Exclude<Viseme, "X" | "MBP" | "O" | "U">, { w: number; h: number; top: number; bottom: number }> = {
    AI: { w: 35, h: 20 + o * 46, top: 8, bottom: 0 },
    E: { w: 38, h: 14 + o * 28, top: 9, bottom: 0 },
    L: { w: 31, h: 16 + o * 30, top: 7, bottom: 0 },
    FV: { w: 28, h: 13 + o * 4, top: 9, bottom: 0 },
    CDG: { w: 32, h: 12 + o * 12, top: 6, bottom: 5 },
  };
  const { w, h, top, bottom } = spec[v];
  const dip = s * (3 + h * 0.22) - (1 - s) * h * 0.3;
  const d = `M ${-w} ${y0} Q 0 ${y0 + dip} ${w} ${y0} Q ${w * 0.92} ${y0 + h} 0 ${y0 + h + 1} Q ${-w * 0.92} ${y0 + h} ${-w} ${y0} Z`;
  const cid = `${id}mouth`;
  return big(
    <g>
      <defs>
        <clipPath id={cid}>
          <path d={d} />
        </clipPath>
      </defs>
      <path d={d} fill={INK} />
      <g clipPath={`url(#${cid})`}>
        <rect x={-w} y={y0 - 6} width={2 * w} height={top + 6 + Math.max(0, dip)} fill="#fff" />
        {bottom > 0 ? <rect x={-w} y={y0 + h - bottom} width={2 * w} height={bottom + 4} fill="#fff" /> : null}
        {v === "L" ? <ellipse cx={0} cy={y0 + top + 7} rx={12} ry={7} fill={TONGUE} /> : null}
        {v === "AI" || v === "E" ? <ellipse cx={0} cy={y0 + h} rx={w * 0.45} ry={3 + o * 7} fill={TONGUE} /> : null}
      </g>
      {v === "FV" ? (
        <path d={`M ${-w * 0.8} ${y0 + h - 1} Q 0 ${y0 + top + 1} ${w * 0.8} ${y0 + h - 1}`} stroke={LIP} strokeWidth={7} fill="none" strokeLinecap="round" />
      ) : null}
    </g>,
  );
};

export type Blup3DProps = {
  x: number;
  y: number;
  scale: number;
  expr: Expr;
  exprStart: number;
  arms?: Arms;
  talk?: SpeechTrack | null;
  talkStart?: number;
  hop?: number;
  look?: [number, number];
  impacts?: number[];
  id?: string;
  // cadrul după care se mișcă (implicit cadrul clipului); finalul în buclă îl dă pe cel de „dinainte de început”
  frame?: number;
};

export const Blup3D: React.FC<Blup3DProps> = (p) => {
  const cf = useCurrentFrame();
  const frame = p.frame ?? cf;
  const { fps } = useVideoConfig();
  const id = p.id ?? "b3";
  const le = frame - p.exprStart;
  const pop = le >= 0 && le < 12 ? 0.07 * Math.sin((le / 12) * Math.PI) : 0;
  let jig = 0;
  let squash = 0;
  for (const fi of p.impacts ?? []) {
    const d = frame - fi;
    if (d >= 0 && d < 26) {
      jig = Math.max(jig, 7 * Math.exp(-d / 7));
      squash += 0.1 * Math.exp(-d / 5) * Math.cos(d * 0.8);
    }
  }
  const breathe = 0.018 * Math.sin((frame / fps) * Math.PI * 1.2);
  const pts = SHAPES.blob.pts.map((q, i) => {
    const pr = SHAPES.blob.pts[(i - 1 + N) % N];
    const nx = SHAPES.blob.pts[(i + 1) % N];
    const tx = nx[0] - pr[0];
    const ty = nx[1] - pr[1];
    const L = Math.hypot(tx, ty) || 1;
    const w = jig * Math.sin((i / N) * Math.PI * 6 + frame * 0.9);
    return [q[0] + (ty / L) * w, q[1] - (tx / L) * w] as V2;
  });
  const d = smooth(pts);
  const ground = 178;
  // vorbirea: volumul (netezit pe 2 cadre) deschide gura, vizema replicii îi dă forma
  let amp = 0;
  let vis: Viseme = "X";
  let inLine = false;
  if (p.talk && p.talkStart !== undefined) {
    const tf = frame - p.talkStart;
    if (tf >= 0 && tf < p.talk.amp.length) {
      inLine = true;
      const a0 = p.talk.amp[tf] ?? 0;
      amp = 0.65 * a0 + 0.35 * (tf > 0 ? p.talk.amp[tf - 1] ?? a0 : a0);
      vis = visAt(p.talk, tf / fps);
    }
  }
  const talking = amp > 0.05;
  // jeleul se mișcă puțin odată cu vorba (acțiune secundară), ca să nu vorbească doar gura
  const tb = talking ? 0.014 * clamp(amp, 0, 1) : 0;
  const sy = 1 - squash + breathe - pop * 0.4 + tb;
  const sx = 1 + squash * 0.7 - breathe + pop * 0.6 - tb * 0.6;
  const e = p.expr;
  const [lx, ly] = p.look ?? [0, -0.2];
  const blinkT = (frame + 23) % 97;
  const blink = blinkT < 5 && (e === "happy" || e === "curious" || e === "think") && le > 8 ? 1 - Math.abs(blinkT - 2.5) / 2.5 : 0;
  const squint = e === "think" ? 0.1 : e === "excited" ? 0.08 : 0;
  const lid = Math.max(blink, squint);
  const eyeS = e === "wow" ? 1.15 : e === "oops" ? 0.95 : 1;
  const brow = (sd: -1 | 1) => {
    let y = -102;
    let tilt = 0;
    if (e === "wow" || e === "excited") y = -118;
    if (e === "think") {
      y = sd === 1 ? -122 : -98;
      tilt = sd === 1 ? -6 : 4;
    }
    if (e === "oops") tilt = sd * -10;
    if (e === "curious") y = -112;
    return `M ${sd * 22} ${y + tilt} Q ${sd * 46} ${y - 12} ${sd * 70} ${y - tilt * 0.4}`;
  };
  // brațele (cioturi de jeleu). Unghiul e față de „în jos”; semnul -sd le întoarce spre exterior pe fiecare parte.
  const armAng = (sd: -1 | 1): number => {
    const a = p.arms ?? "down";
    const t = frame / fps;
    let ang = 22 + 4 * Math.sin(t * 2 + sd);
    if (a === "cheer") ang = 138 + 16 * Math.sin(t * 14 + sd);
    if (a === "hold") ang = 156 + 4 * Math.sin(t * 3 + sd);
    if (a === "point") ang = sd === 1 ? 128 : 24;
    if (a === "wave") ang = sd === 1 ? 135 + 25 * Math.sin(t * 12) : 24;
    if (a === "shrug") ang = 70 + 8 * Math.sin(t * 7);
    // „te ascult”: o mână ridicată lângă cap (rândul copilului să spună cuvântul)
    if (a === "listen") ang = sd === 1 ? 150 + 4 * Math.sin(t * 5) : 26;
    return -sd * ang;
  };
  const mouth = (() => {
    if (inLine) {
      const o = clamp(amp * 1.15, 0, 1);
      const s = e === "excited" || e === "laugh" || e === "happy" ? 1 : e === "wow" ? 0.3 : 0;
      // vizemele sunt împărțite pe litere, nu pe sunetul real: gura se închide (M/B/P) doar când vocea e încet,
      // iar un sunet tare nu rămâne niciodată cu gura închisă
      const v: Viseme = !talking ? (vis === "MBP" ? "MBP" : "X") : vis === "MBP" ? (o > 0.55 ? "CDG" : "MBP") : vis === "X" ? "E" : vis;
      return talkMouth(v, o, s, id);
    }
    if (e === "wow") return <ellipse cx={0} cy={38} rx={22} ry={28} fill={INK} />;
    if (e === "curious") return <ellipse cx={4} cy={34} rx={11} ry={13} fill={INK} />;
    if (e === "think") return <path d="M -6 36 Q 14 30 30 40" stroke={INK} strokeWidth={8} fill="none" strokeLinecap="round" />;
    if (e === "oops") return <path d="M -26 40 Q -13 30 0 40 Q 13 50 26 40" stroke={INK} strokeWidth={8} fill="none" strokeLinecap="round" />;
    if (e === "excited" || e === "laugh")
      return (
        <g>
          <path d="M -40 22 Q 0 26 40 22 Q 34 76 0 78 Q -34 76 -40 22 Z" fill={INK} />
          <rect x={-30} y={22} width={60} height={12} rx={6} fill="#fff" />
          <ellipse cx={0} cy={62} rx={20} ry={11} fill="#FF7A95" />
        </g>
      );
    return <path d="M -30 26 Q 0 54 30 26" stroke={INK} strokeWidth={9} fill="none" strokeLinecap="round" />;
  })();
  return (
    <g transform={`translate(${f1(p.x)} ${f1(p.y - (p.hop ?? 0))}) scale(${p.scale})`}>
      <defs>
        <radialGradient id={`${id}body`} cx="0.36" cy="0.28" r="0.78">
          <stop offset="0" stopColor="#FFC2D2" />
          <stop offset="0.32" stopColor="#FF6B90" />
          <stop offset="0.72" stopColor="#EC2F62" />
          <stop offset="1" stopColor="#B5103F" />
        </radialGradient>
        <radialGradient id={`${id}core`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FF9DB5" stopOpacity="0.75" />
          <stop offset="1" stopColor="#FF9DB5" stopOpacity="0" />
        </radialGradient>
        <radialGradient id={`${id}eye`} cx="0.4" cy="0.35" r="0.7">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#E3E9F4" />
        </radialGradient>
        <filter id={`${id}blur6`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="6" />
        </filter>
        <filter id={`${id}blur14`} x="-50%" y="-50%" width="200%" height="200%">
          <feGaussianBlur stdDeviation="14" />
        </filter>
        <clipPath id={`${id}clip`}>
          <path d={d} />
        </clipPath>
      </defs>
      {/* umbra de contact */}
      <ellipse cx={0} cy={ground + 10 + (p.hop ?? 0) / p.scale} rx={150 * (1 - Math.min(0.4, (p.hop ?? 0) / 400))} ry={26} fill="#5A0A2A" opacity={0.22} filter={`url(#${id}blur14)`} />
      <g transform={`translate(0 ${ground}) scale(${sx.toFixed(4)} ${sy.toFixed(4)}) translate(0 ${-ground})`}>
        {/* brațele, în spatele corpului */}
        {([-1, 1] as const).map((sd) => (
          <g key={sd} transform={`translate(${sd * 158} 36) rotate(${armAng(sd)})`}>
            <rect x={-26} y={-6} width={52} height={120} rx={26} fill={`url(#${id}body)`} />
            <ellipse cx={-6} cy={20} rx={8} ry={20} fill="#fff" opacity={0.45} />
          </g>
        ))}
        <path d={d} fill={`url(#${id}body)`} />
        <g clipPath={`url(#${id}clip)`}>
          <ellipse cx={10} cy={90} rx={120} ry={80} fill={`url(#${id}core)`} />
          <path d={d} fill="none" stroke="#FFD6E1" strokeWidth={22} opacity={0.28} transform="translate(-8 -10)" filter={`url(#${id}blur6)`} />
        </g>
        <path d={d} fill="none" stroke="#9E0F36" strokeWidth={4} opacity={0.55} />
        {/* reflexe speculare */}
        <ellipse cx={-78} cy={-112} rx={54} ry={28} fill="#fff" opacity={0.85} transform="rotate(-32 -78 -112)" filter={`url(#${id}blur6)`} />
        <circle cx={-118} cy={-70} r={10} fill="#fff" opacity={0.9} />
        <path d="M 150 -30 Q 168 40 140 110" stroke="#fff" strokeWidth={8} fill="none" opacity={0.3} strokeLinecap="round" />
        {/* obraji */}
        {([-1, 1] as const).map((sd) => (
          <ellipse key={sd} cx={sd * 84} cy={6} rx={26} ry={15} fill="#FF3D72" opacity={e === "oops" ? 0.75 : 0.45} filter={`url(#${id}blur6)`} />
        ))}
        {/* ochii */}
        {([-1, 1] as const).map((sd) => {
          if (e === "laugh") return <path key={sd} d={`M ${sd * 46 - 28} -36 Q ${sd * 46} -72 ${sd * 46 + 28} -36`} stroke={INK} strokeWidth={10} fill="none" strokeLinecap="round" />;
          const ex = sd * 46;
          const ey = -42;
          return (
            <g key={sd} transform={`translate(${ex} ${ey}) scale(${eyeS})`}>
              <defs>
                <clipPath id={`${id}e${sd}`}>
                  <ellipse rx={34} ry={42} />
                </clipPath>
              </defs>
              <ellipse rx={34} ry={42} fill={`url(#${id}eye)`} stroke="#9E0F36" strokeWidth={3} />
              <g clipPath={`url(#${id}e${sd})`}>
                <circle cx={lx * 12} cy={ly * 14 + 4} r={20} fill="#231428" />
                <circle cx={lx * 12 - 7} cy={ly * 14 - 4} r={7.5} fill="#fff" />
                <circle cx={lx * 12 + 6} cy={ly * 14 + 11} r={3.2} fill="#fff" />
                {lid > 0 ? <rect x={-40} y={-46} width={80} height={92 * lid} fill="#F2577F" /> : null}
              </g>
            </g>
          );
        })}
        {([-1, 1] as const).map((sd) => (
          <path key={sd} d={brow(sd)} stroke={INK} strokeWidth={8} fill="none" strokeLinecap="round" opacity={0.85} />
        ))}
        {mouth}
        {e === "oops" ? (
          <g transform={`translate(132 ${-128 + Math.min(26, le * 1.6)})`} opacity={le < 30 ? 1 : 0}>
            <path d="M 0 -26 Q 16 -2 14 10 Q 10 26 0 26 Q -10 26 -14 10 Q -16 -2 0 -26 Z" fill="#8FD8FF" stroke="#fff" strokeWidth={4} />
            <ellipse cx={-4} cy={6} rx={4} ry={7} fill="#fff" opacity={0.85} />
          </g>
        ) : null}
      </g>
    </g>
  );
};
