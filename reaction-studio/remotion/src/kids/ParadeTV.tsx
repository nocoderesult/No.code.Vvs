import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import { ParadeProps, ParadeShow, TV_H, TV_W, paradePlan } from "./ParadeShow";

// „Marea paradă a lui Blup”: clipul lung pentru televizor (YouTube, 1920×1080). Pe YouTube, clipurile „pentru copii”
// au notificările, comentariile și salvarea în playlist oprite, iar copiii mici se uită mult pe televizor, unde merg
// clipurile lungi. Așa că aici paradele desenate de noi vin una după alta, fiecare întreagă (întrebarea, pauza
// pentru răspunsul copilului, numele, sunetul, „care ți-a plăcut?”), pe lat. Între ele, o trecere moale: un cerc roz
// ca Blup acoperă ecranul și se deschide spre lumea următoare.

export type ParadeTVProps = { lang: "ro" | "en"; parts: ParadeProps[] };

const WIPE = 12; // cadre de o parte și de alta a trecerii

export const tvPlan = (p: ParadeTVProps) => {
  let t = 0;
  const parts = p.parts.map((pp) => {
    const len = paradePlan(pp).total;
    const at = t;
    t += len;
    return { at, len };
  });
  return { parts, total: Math.max(30, t) };
};

const easeIn = (u: number) => u * u * u;
const easeOut = (u: number) => 1 - Math.pow(1 - u, 3);
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

// trecerea: cercul roz crește din mijloc până acoperă tot, apoi se deschide o fereastră rotundă spre partea următoare
const Wipe: React.FC<{ at: number }> = ({ at }) => {
  const f = useCurrentFrame();
  const l = f - at;
  if (l < -WIPE || l > WIPE) return null;
  const R = Math.hypot(TV_W / 2, TV_H / 2) + 40;
  const cx = TV_W / 2;
  const cy = TV_H / 2;
  if (l <= 0) {
    const r = R * easeIn(clamp01((l + WIPE) / WIPE));
    return (
      <svg viewBox={`0 0 ${TV_W} ${TV_H}`} style={{ position: "absolute", inset: 0 }}>
        <circle cx={cx} cy={cy} r={r + 16} fill="#FFFFFF" />
        <circle cx={cx} cy={cy} r={r} fill="#FF8DBE" />
        <circle cx={cx - r * 0.28} cy={cy - r * 0.3} r={r * 0.22} fill="#FFFFFF" opacity={0.18} />
      </svg>
    );
  }
  const r = R * easeOut(clamp01(l / WIPE));
  const hole = `M 0 0 H ${TV_W} V ${TV_H} H 0 Z M ${cx - r} ${cy} a ${r} ${r} 0 1 0 ${2 * r} 0 a ${r} ${r} 0 1 0 ${-2 * r} 0 Z`;
  return (
    <svg viewBox={`0 0 ${TV_W} ${TV_H}`} style={{ position: "absolute", inset: 0 }}>
      <path d={hole} fill="#FF8DBE" fillRule="evenodd" />
      <circle cx={cx} cy={cy} r={r} fill="none" stroke="#FFFFFF" strokeWidth={16} />
    </svg>
  );
};

export const ParadeTV: React.FC<ParadeTVProps> = (p) => {
  const { parts } = tvPlan(p);
  return (
    <AbsoluteFill style={{ backgroundColor: "#8FD3F4", overflow: "hidden" }}>
      {p.parts.map((pp, i) => (
        <Sequence key={i} from={parts[i].at} durationInFrames={parts[i].len}>
          <ParadeShow {...pp} tv />
        </Sequence>
      ))}
      {parts.slice(1).map((pt, i) => (
        <React.Fragment key={`w${i}`}>
          <Wipe at={pt.at} />
          <Sequence from={pt.at - WIPE + 2} layout="none">
            <Audio src={staticFile("sfx/whoosh.wav")} volume={0.32} />
          </Sequence>
        </React.Fragment>
      ))}
    </AbsoluteFill>
  );
};
