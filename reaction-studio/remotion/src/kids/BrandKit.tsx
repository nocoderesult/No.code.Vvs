import React from "react";
import { AbsoluteFill, Img, staticFile, useVideoConfig } from "remotion";
import { BALOO } from "../fonts";
import { Arms, Blup3D, Expr } from "./Blup3D";

// Identitatea conturilor Blup: poza de profil, coperta de Facebook și bannerul de YouTube, în același stil cu
// episoadele (scena turcoaz cu raze, cartonașe albe cu umbre bleumarin, Blup pe podiumul de sticlă).
// Randare: npx remotion still src/index.ts BrandAvatar avatar.png (și BrandFb / BrandYt cu --props='{"lang":"ro"}').

const INK = "#241A4E";
const TEAL = "#82C7C5";
const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mix = (a: string, b: string, k: number) => {
  const A = hex(a);
  const B = hex(b);
  return `#${A.map((x, i) => Math.round(x + (B[i] - x) * k).toString(16).padStart(2, "0")).join("")}`;
};
const rnd = (seed: number) => {
  let s = (seed * 9301 + 49297) % 233280;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
};
// aceeași culoare ca scena din episoade după vivid(TEAL, 0.28)
const COLOR = "#6ED6D2";
const LIGHT = mix(COLOR, "#FFFFFF", 0.58);
const DEEP = mix(COLOR, "#2A1F5C", 0.34);

const Stage: React.FC<{ cx: number; cy: number; uid: string; floorY?: number }> = ({ cx, cy, uid, floorY }) => {
  const { width: W, height: H } = useVideoConfig();
  const R = rnd(11);
  const n = Math.max(8, Math.round((W * H) / 115000));
  const bokeh = Array.from({ length: n }, () => ({ x: R() * W, y: R() * H, r: (12 + R() * 38) * Math.max(1, Math.min(W, H) / 1080), o: 0.08 + R() * 0.16 }));
  const L = Math.hypot(W, H);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${(cx / W) * 100}% ${(cy / H) * 100}%, ${LIGHT} 0%, ${COLOR} ${Math.round((Math.max(W, H) / L) * 46)}%, ${DEEP} 100%)` }} />
      <svg viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id={`ray-${uid}`} cx="0.5" cy="0.5" r="0.5">
            <stop offset="0" stopColor="#fff" stopOpacity="0.9" />
            <stop offset="1" stopColor="#fff" stopOpacity="0" />
          </radialGradient>
          <mask id={`mask-${uid}`}>
            <circle cx={cx} cy={cy} r={L * 0.55} fill={`url(#ray-${uid})`} />
          </mask>
          <linearGradient id={`floor-${uid}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#fff" stopOpacity="0" />
            <stop offset="1" stopColor={DEEP} stopOpacity="0.55" />
          </linearGradient>
        </defs>
        <g mask={`url(#mask-${uid})`} opacity={0.16}>
          <g transform={`translate(${cx} ${cy}) rotate(4)`}>
            {Array.from({ length: 20 }).map((_, i) => {
              const a0 = (i / 20) * Math.PI * 2;
              const a1 = a0 + Math.PI / 20;
              return <path key={i} d={`M 0 0 L ${Math.cos(a0) * L} ${Math.sin(a0) * L} L ${Math.cos(a1) * L} ${Math.sin(a1) * L} Z`} fill="#fff" />;
            })}
          </g>
        </g>
        {bokeh.map((b, i) => (
          <circle key={i} cx={b.x} cy={b.y} r={b.r} fill="#fff" opacity={b.o} />
        ))}
        {floorY !== undefined ? <rect x={0} y={floorY} width={W} height={H - floorY} fill={`url(#floor-${uid})`} /> : null}
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 58%, rgba(20,12,50,0.28) 100%)" }} />
    </AbsoluteFill>
  );
};

// podiumul de sticlă al lui Blup (același desen ca în episoade, scalat)
const Pedestal: React.FC<{ cx: number; cy: number; rx: number; uid: string }> = ({ cx, cy, rx, uid }) => {
  const k = rx / 290;
  return (
    <svg style={{ position: "absolute", inset: 0, width: "100%", height: "100%", overflow: "visible" }}>
      <defs>
        <linearGradient id={`pod-${uid}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor={mix(COLOR, "#FFFFFF", 0.55)} />
        </linearGradient>
        <linearGradient id={`podside-${uid}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={mix(COLOR, "#2A1F5C", 0.15)} />
          <stop offset="1" stopColor={mix(COLOR, "#2A1F5C", 0.45)} />
        </linearGradient>
      </defs>
      <g transform={`translate(${cx} ${cy}) scale(${k})`}>
        <path d="M -290 0 L -290 60 Q 0 134 290 60 L 290 0 Z" fill={`url(#podside-${uid})`} />
        <ellipse cx={0} cy={0} rx={290} ry={56} fill={`url(#pod-${uid})`} />
        <ellipse cx={0} cy={0} rx={290} ry={56} fill="none" stroke="#fff" strokeWidth={5} opacity={0.9} />
        <ellipse cx={0} cy={-2} rx={238} ry={40} fill="none" stroke={mix(COLOR, "#FFFFFF", 0.3)} strokeWidth={4} opacity={0.7} />
      </g>
    </svg>
  );
};

// cartonaș cu umbră (sau, dacă e ghicit, colorat cu inel verde și bifă), ca în joc
const Card: React.FC<{ x: number; y: number; size: number; img: string; right?: boolean; rot?: number }> = ({ x, y, size, img, right, rot = 0 }) => {
  const sil = size * (226 / 292);
  const u = size / 292;
  const src = staticFile(`kids/obj512/${img}.png`);
  const mask = { WebkitMaskImage: `url(${src})`, WebkitMaskSize: "100% 100%", maskImage: `url(${src})`, maskSize: "100% 100%" } as const;
  const ring = right ? `0 0 0 ${10 * u}px #3DDC84, 0 0 ${60 * u}px ${14 * u}px rgba(61,220,132,0.75), ` : "";
  return (
    <div style={{ position: "absolute", left: x - size / 2, top: y - size / 2, width: size, height: size, transform: `rotate(${rot}deg)` }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: 64 * u, background: "linear-gradient(180deg, #FFFFFF 0%, #F1EEFF 100%)", boxShadow: `${ring}inset 0 ${-10 * u}px 0 rgba(36,26,78,0.06), inset 0 ${8 * u}px 0 #FFFFFF, 0 ${16 * u}px 0 ${mix(COLOR, "#2A1F5C", 0.35)}, 0 ${30 * u}px ${44 * u}px rgba(20,12,50,0.32)` }} />
      {right ? (
        <Img src={src} style={{ position: "absolute", left: (size - sil) / 2, top: (size - sil) / 2, width: sil, height: sil }} />
      ) : (
        <div style={{ position: "absolute", left: (size - sil) / 2, top: (size - sil) / 2, width: sil, height: sil, background: "linear-gradient(180deg, #4A3C8C 0%, #221A50 70%)", ...mask }} />
      )}
      {right ? (
        <svg viewBox="0 0 100 100" style={{ position: "absolute", right: -26 * u, top: -26 * u, width: 104 * u, height: 104 * u, overflow: "visible" }}>
          <circle cx={50} cy={50} r={46} fill="#3DDC84" stroke="#fff" strokeWidth={8} />
          <path d="M 28 52 L 44 67 L 73 35" stroke="#fff" strokeWidth={12} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      ) : null}
    </div>
  );
};

// titlu în stilul din episoade: Baloo gros, contur bleumarin, umbră plină dedesubt
const Title: React.FC<{ text: string; x: number; y: number; size: number; color?: string; rot?: number }> = ({ text, x, y, size, color = "#FFFFFF", rot = 0 }) => (
  <div style={{ position: "absolute", left: x, top: y - size * 0.62, transform: `translateX(-50%) rotate(${rot}deg)`, whiteSpace: "pre" }}>
    <span style={{ fontFamily: BALOO, fontWeight: 800, fontSize: size, lineHeight: 1.1, color, WebkitTextStroke: `${Math.round(size / 6.5)}px ${INK}`, paintOrder: "stroke fill", display: "inline-block", textShadow: `0 ${Math.round(size / 11)}px 0 ${INK}, 0 ${Math.round(size / 6)}px ${Math.round(size / 8)}px rgba(20,12,50,0.35)` }}>
      {text}
    </span>
  </div>
);

const Pill: React.FC<{ text: string; x: number; y: number; size: number }> = ({ text, x, y, size }) => (
  <div style={{ position: "absolute", left: x, top: y, transform: "translate(-50%, -50%)", whiteSpace: "pre", fontFamily: BALOO, fontWeight: 800, fontSize: size, lineHeight: 1, color: INK, background: "#FFFFFF", padding: `${size * 0.34}px ${size * 0.8}px ${size * 0.26}px`, borderRadius: size, boxShadow: `0 ${size * 0.16}px 0 ${mix(COLOR, "#2A1F5C", 0.35)}, 0 ${size * 0.4}px ${size * 0.6}px rgba(20,12,50,0.25)` }}>
    {text}
  </div>
);

const Blup: React.FC<{ x: number; y: number; scale: number; expr: Expr; arms: Arms; look?: [number, number]; uid: string }> = (b) => {
  const { width: W, height: H } = useVideoConfig();
  return (
    <svg viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <Blup3D x={b.x} y={b.y} scale={b.scale} expr={b.expr} exprStart={-100} arms={b.arms} look={b.look ?? [0, 0.05]} id={b.uid} />
    </svg>
  );
};

export type AvatarProps = { expr: Expr; arms: Arms };

export const BrandAvatar: React.FC<AvatarProps> = ({ expr, arms }) => (
  <AbsoluteFill style={{ overflow: "hidden" }}>
    <Stage cx={540} cy={470} uid="av" />
    <Blup x={540} y={636} scale={2.3} expr={expr} arms={arms} uid="avb" />
  </AbsoluteFill>
);

export type CoverProps = { lang: "en" | "ro"; kind: "fb" | "yt" };

const TXT = {
  en: { l1: "FIND THE", l2: "SHADOW!", one: "FIND THE SHADOW!", pill: "NEW GAME EVERY DAY" },
  ro: { l1: "GĂSEȘTE", l2: "UMBRA!", one: "GĂSEȘTE UMBRA!", pill: "JOC NOU ÎN FIECARE ZI" },
};
// trei umbre, cea din mijloc ghicită: girafa, cu momeli care seamănă puțin
const CARDS = ["elephant", "giraffe", "rocket"];

export const BrandCover: React.FC<CoverProps> = ({ lang, kind }) => {
  const t = TXT[lang];
  if (kind === "fb") {
    // 1640×624; pe telefon Facebook arată doar mijlocul (~1110 px), deci totul important stă între x 280 și 1360
    const tx = 1050;
    return (
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <Stage cx={820} cy={300} uid="fb" floorY={470} />
        <Pedestal cx={520} cy={574} rx={190} uid="fbp" />
        <Blup x={520} y={392} scale={0.98} expr="excited" arms="point" look={[0.35, -0.25]} uid="fbb" />
        <Title text={t.l1} x={tx} y={118} size={112} />
        <Title text={t.l2} x={tx} y={232} size={112} color="#FFD93B" />
        {CARDS.map((c, i) => (
          <Card key={c} x={tx + (i - 1) * 196} y={430} size={168} img={c} right={i === 1} rot={(i - 1) * 3} />
        ))}
      </AbsoluteFill>
    );
  }
  // 2560×1440; zona văzută peste tot (telefon, desktop, TV) e dreptunghiul din mijloc 1546×423 (x 507-2053, y 508-931)
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Stage cx={1280} cy={700} uid="yt" floorY={880} />
      <Pedestal cx={790} cy={884} rx={176} uid="ytp" />
      <Blup x={790} y={718} scale={0.9} expr="excited" arms="point" look={[0.35, -0.25]} uid="ytb" />
      <Title text={t.one} x={1500} y={596} size={116} />
      {CARDS.map((c, i) => (
        <Card key={c} x={1170 + i * 178} y={792} size={152} img={c} right={i === 1} rot={(i - 1) * 3} />
      ))}
      <Pill text={t.pill} x={1836} y={792} size={36} />
    </AbsoluteFill>
  );
};
