import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SpeechTrack } from "../character/types";
import { N, SHAPES, ShapeName, V2 } from "./shapes";

// Blup — jeleul care se transformă în orice. Corp de jeleu (două tonuri, luciu alb, contur gros), ochi mari,
// tremură ca un jeleu la fiecare impact, se turtește și se întinde. În modul siluetă rămân doar ochii albi.

export const OUT = "#1B1820";
const SIL = "#17161F";
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const hex = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
export const mix = (a: string, b: string, k: number) => {
  const A = hex(a);
  const B = hex(b);
  return "#" + A.map((v, i) => Math.round(lerp(v, B[i], clamp(k, 0, 1))).toString(16).padStart(2, "0")).join("");
};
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

export type BlupProps = {
  from: ShapeName;
  to: ShapeName;
  morphStart: number;
  dark: number; // 1 = siluetă, 0 = culori
  impacts?: number[];
  talk?: SpeechTrack | null;
  talkStart?: number;
  x: number;
  y: number;
  scale: number;
  hop?: number;
  driveX?: number;
  tilt?: number;
  seed?: number;
  flame?: boolean;
  siren?: boolean;
};

const Details: React.FC<{ shape: ShapeName; vis: number; dark: number; frame: number; siren?: boolean; flame?: boolean }> = ({ shape, vis, dark, frame, siren, flame }) => {
  if (vis <= 0.01) return null;
  const c = (col: string) => mix(col, SIL, dark);
  const sc = 0.6 + 0.4 * vis;
  const common = { opacity: clamp(vis * 1.4, 0, 1) };
  if (shape === "truck") {
    const blink = siren && Math.floor(frame / 5) % 2 === 0;
    return (
      <g {...common}>
        <rect x={-250} y={6} width={500} height={24} fill={c("#FFFFFF")} opacity={0.92} />
        <g transform={`translate(-100 -95) scale(${sc}) translate(100 95)`}>
          <rect x={-238} y={-108} width={268} height={20} rx={6} fill={c("#D7DEE8")} stroke={OUT} strokeWidth={7} />
          {[-210, -170, -130, -90, -50, -10].map((xx) => (
            <rect key={xx} x={xx} y={-108} width={8} height={20} fill={c("#9AA6B5")} />
          ))}
        </g>
        <rect x={110} y={-198} width={56} height={22} rx={8} fill={c(blink ? "#FF3B30" : "#3B82F6")} stroke={OUT} strokeWidth={7} />
        <rect x={92} y={-162} width={96} height={66} rx={14} fill={c("#E8F6FF")} stroke={OUT} strokeWidth={8} />
        {[-150, 150].map((wx) => (
          <g key={wx} transform={`translate(${wx} 118) rotate(${frame * 9})`}>
            <circle r={56} fill={c("#2B2D35")} stroke={OUT} strokeWidth={8} />
            <circle r={24} fill={c("#C9D3DF")} />
            <rect x={-4} y={-22} width={8} height={18} fill={c("#8A96A6")} />
          </g>
        ))}
        <rect x={238} y={74} width={24} height={36} rx={6} fill={c("#C9D3DF")} stroke={OUT} strokeWidth={6} />
      </g>
    );
  }
  if (shape === "banana") {
    return (
      <g {...common}>
        <g transform="translate(-246 -64) rotate(-38)">
          <rect x={-26} y={-12} width={40} height={22} rx={8} fill={c("#7A4B24")} stroke={OUT} strokeWidth={7} />
        </g>
        <ellipse cx={240} cy={-56} rx={11} ry={9} fill={c("#5A3519")} />
        {[-14, 18].map((o) => (
          <path key={o} d={`M -180 ${-16 + o} Q 0 ${86 + o} 180 ${-16 + o}`} stroke={c("#E3A400")} strokeWidth={7} fill="none" strokeLinecap="round" opacity={0.7} />
        ))}
      </g>
    );
  }
  if (shape === "dino") {
    return (
      <g {...common}>
        {[[-60, -62, 20], [12, -74, 16], [-132, -34, 13], [70, -50, 11]].map(([sx, sy, r], i) => (
          <circle key={i} cx={sx} cy={sy} r={r * sc} fill={c("#1E9E5A")} />
        ))}
        {[-100, -40, 20, 80].map((px, i) => (
          <path key={i} d={`M ${px - 18} ${-96 + Math.abs(px) * 0.02} L ${px} ${-128} L ${px + 18} ${-98}`} fill={c("#FFB020")} stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
        ))}
      </g>
    );
  }
  if (shape === "rocket") {
    const fl = 0.75 + 0.25 * Math.sin(frame * 1.7);
    return (
      <g {...common}>
        {flame && dark < 0.5 ? (
          <g transform={`translate(0 150) scale(1 ${fl})`}>
            <path d="M -36 0 Q 0 150 36 0 Z" fill="#FF9F1C" stroke={OUT} strokeWidth={6} />
            <path d="M -18 0 Q 0 90 18 0 Z" fill="#FFE66D" />
          </g>
        ) : null}
        <path d="M 0 -262 L 46 -200 L 58 -170 L -58 -170 L -46 -200 Z" fill={c("#FF3B30")} />
        <path d="M 72 70 L 122 112 L 128 162 L 72 142 Z" fill={c("#FF3B30")} stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
        <path d="M -72 70 L -122 112 L -128 162 L -72 142 Z" fill={c("#FF3B30")} stroke={OUT} strokeWidth={6} strokeLinejoin="round" />
        <circle cx={0} cy={-84} r={58} fill={c("#9AA6B5")} stroke={OUT} strokeWidth={8} />
        <circle cx={0} cy={-84} r={44} fill={c("#E8F6FF")} />
      </g>
    );
  }
  return null;
};

export const Blup: React.FC<BlupProps> = (p) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const A = SHAPES[p.from];
  const B = SHAPES[p.to];
  const lm = frame - p.morphStart;
  const m = lm <= 0 ? 0 : spring({ frame: lm, fps, config: { damping: 9, stiffness: 120, mass: 0.7 } });
  const mm = clamp(m, 0, 1);
  // tremurul de jeleu: după impacturi și în timpul transformării
  let jig = lm > 0 && lm < 30 ? 14 * Math.exp(-lm / 9) : 0;
  let squash = 0;
  for (const fi of p.impacts ?? []) {
    const d = frame - fi;
    if (d >= 0 && d < 24) {
      jig = Math.max(jig, 16 * Math.exp(-d / 7));
      squash += 0.2 * Math.exp(-d / 4.5) * Math.cos(d * 0.85);
    }
  }
  const breathe = 0.016 * Math.sin((frame / fps) * Math.PI * 1.1);
  const pts: V2[] = A.pts.map((a, i) => {
    const b = B.pts[i];
    return [lerp(a[0], b[0], m), lerp(a[1], b[1], m)];
  });
  // normalele pentru tremur
  const wob = pts.map((q, i) => {
    const pr = pts[(i - 1 + N) % N];
    const nx = pts[(i + 1) % N];
    const tx = nx[0] - pr[0];
    const ty = nx[1] - pr[1];
    const L = Math.hypot(tx, ty) || 1;
    const w = jig * Math.sin((i / N) * Math.PI * 2 * 3 + frame * 0.95);
    return [q[0] + (ty / L) * w, q[1] - (tx / L) * w] as V2;
  });
  const ys = wob.map((q) => q[1]);
  const xs = wob.map((q) => q[0]);
  const ground = Math.max(...ys);
  const bx = { x: Math.min(...xs), y: Math.min(...ys), w: Math.max(...xs) - Math.min(...xs), h: ground - Math.min(...ys) };
  const d = smooth(wob);
  const dark = clamp(p.dark, 0, 1);
  const fill = mix(mix(A.fill, B.fill, mm), SIL, dark);
  const shade = mix(mix(A.dark, B.dark, mm), SIL, dark);
  const light = mix(mix(A.light, B.light, mm), SIL, dark);
  const eyes = { x: lerp(A.eyes.x, B.eyes.x, mm), y: lerp(A.eyes.y, B.eyes.y, mm), s: lerp(A.eyes.s, B.eyes.s, mm) };
  const sy = 1 - squash + breathe;
  const sx = 1 + squash * 0.8 - breathe;
  const id = `blup${p.seed ?? 1}`;
  // gura: zâmbet sau vorbire
  let amp = 0;
  if (p.talk && p.talkStart !== undefined) {
    const tf = frame - p.talkStart;
    if (tf >= 0 && tf < p.talk.amp.length) amp = p.talk.amp[tf] ?? 0;
  }
  const blinkT = (frame + (p.seed ?? 1) * 17) % 110;
  const lid = blinkT < 5 ? 1 - Math.abs(blinkT - 2.5) / 2.5 : 0;
  const es = eyes.s;
  return (
    <g transform={`translate(${f1(p.x + (p.driveX ?? 0))} ${f1(p.y - (p.hop ?? 0))}) scale(${p.scale}) rotate(${p.tilt ?? 0} 0 ${f1(ground)})`}>
      <ellipse cx={0} cy={ground + 8 + (p.hop ?? 0) / p.scale} rx={bx.w * 0.42} ry={22} fill="#000" opacity={0.16 * (1 - dark * 0.5)} />
      <g transform={`translate(0 ${f1(ground)}) scale(${f1(sx)} ${f1(sy)}) translate(0 ${f1(-ground)})`}>
        <defs>
          <clipPath id={`${id}c`}>
            <path d={d} />
          </clipPath>
        </defs>
        <path d={d} fill={shade} />
        <g clipPath={`url(#${id}c)`}>
          <path d={d} transform="translate(-16 -18)" fill={fill} />
          {dark < 0.95 ? (
            <>
              <ellipse cx={bx.x + bx.w * 0.42} cy={bx.y + bx.h * 0.42} rx={bx.w * 0.26} ry={bx.h * 0.22} fill={light} opacity={0.35 * (1 - dark)} />
              <ellipse cx={bx.x + bx.w * 0.26} cy={bx.y + bx.h * 0.2} rx={Math.min(46, bx.w * 0.11)} ry={Math.min(24, bx.h * 0.07)} fill="#fff" opacity={0.85 * (1 - dark)} transform={`rotate(-32 ${bx.x + bx.w * 0.26} ${bx.y + bx.h * 0.2})`} />
              <circle cx={bx.x + bx.w * 0.17} cy={bx.y + bx.h * 0.34} r={Math.min(11, bx.w * 0.03)} fill="#fff" opacity={0.85 * (1 - dark)} />
            </>
          ) : null}
        </g>
        <path d={d} fill="none" stroke={dark > 0.5 ? mix(OUT, "#FFF6D8", (dark - 0.5) * 0.6) : OUT} strokeWidth={10} strokeLinejoin="round" />
        <Details shape={p.from} vis={1 - mm * 1.8} dark={dark} frame={frame} siren={p.siren} flame={p.flame} />
        <Details shape={p.to} vis={(mm - 0.45) / 0.4} dark={dark} frame={frame} siren={p.siren} flame={p.flame} />
        {/* ochii (rămân albi și în siluetă: așa îl recunoști pe Blup) */}
        <g transform={`translate(${f1(eyes.x)} ${f1(eyes.y)}) scale(${f1(es)})`}>
          {[-1, 1].map((sd) => (
            <g key={sd} transform={`translate(${sd * 40} 0)`}>
              <ellipse rx={31} ry={39} fill="#fff" stroke={OUT} strokeWidth={8} />
              <circle cx={sd * 3} cy={4} r={16} fill={OUT} />
              <circle cx={sd * 3 - 6} cy={-3} r={6} fill="#fff" />
              {lid > 0 ? <rect x={-36} y={-44} width={72} height={88 * lid} rx={20} fill={dark > 0.5 ? SIL : fill} /> : null}
            </g>
          ))}
          {dark < 0.6 ? (
            amp > 0.06 ? (
              <ellipse cx={0} cy={62} rx={22 - amp * 4} ry={6 + amp * 22} fill="#6B1530" stroke={OUT} strokeWidth={7} />
            ) : (
              <path d="M -24 54 Q 0 76 24 54" stroke={OUT} strokeWidth={8} fill="none" strokeLinecap="round" />
            )
          ) : null}
          {dark < 0.6 ? (
            <>
              <ellipse cx={-62} cy={44} rx={14} ry={8} fill="#FF7A9C" opacity={0.6} />
              <ellipse cx={62} cy={44} rx={14} ry={8} fill="#FF7A9C" opacity={0.6} />
            </>
          ) : null}
        </g>
      </g>
    </g>
  );
};
