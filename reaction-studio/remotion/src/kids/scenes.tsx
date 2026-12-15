import React from "react";
import { OUT } from "./Blup";

// Fundaluri tematice (vector, contur gros ca la personaj), cu straturi care alunecă ușor: adâncime fără să fure
// atenția de la obiectul din centru (culorile rămân pastel, contrastul mare e rezervat obiectului).
export type Theme = "city" | "wild" | "sea" | "food" | "sky" | "space" | "xmas";

const Cloud: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -90 30 Q -110 -10 -60 -20 Q -50 -70 0 -60 Q 40 -90 70 -40 Q 120 -40 100 10 Q 110 40 60 40 L -60 40 Q -100 45 -90 30 Z" fill="#fff" stroke={OUT} strokeWidth={6} strokeLinejoin="round" opacity={0.95} />
  </g>
);

const Sky: React.FC<{ a: string; b: string }> = ({ a, b }) => (
  <>
    <defs>
      <linearGradient id="skyg" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={a} />
        <stop offset="1" stopColor={b} />
      </linearGradient>
    </defs>
    <rect width={1080} height={1920} fill="url(#skyg)" />
  </>
);

const Clouds: React.FC<{ frame: number }> = ({ frame }) => (
  <>
    {[[120, 260, 1], [820, 190, 0.8], [460, 120, 0.6], [980, 420, 0.7]].map(([x, y, s], i) => (
      <Cloud key={i} x={((x + frame * (0.5 + i * 0.15)) % 1400) - 160} y={y} s={s} />
    ))}
  </>
);

export const Scene: React.FC<{ theme: Theme; frame: number }> = ({ theme, frame }) => {
  const f = frame;
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
      {theme === "city" ? (
        <>
          <Sky a="#9FDCFF" b="#E8F7FF" />
          <circle cx={900} cy={250} r={90} fill="#FFE066" stroke={OUT} strokeWidth={7} />
          <Clouds frame={f} />
          {[[-20, 1180, 200, "#FFB4A2"], [170, 1080, 170, "#A0C4FF"], [330, 1240, 160, "#CDB4DB"], [480, 1120, 190, "#FFC8DD"], [660, 1200, 150, "#BDE0FE"], [800, 1060, 180, "#FFD6A5"], [970, 1160, 160, "#CAFFBF"]].map(([x, y, w, c], i) => (
            <g key={i} transform={`translate(${(x as number) - (f * 0.3) % 0} 0)`}>
              <path d={`M ${x} 1600 L ${x} ${(y as number) + 40} Q ${x} ${y} ${(x as number) + 40} ${y} L ${(x as number) + (w as number) - 40} ${y} Q ${(x as number) + (w as number)} ${y} ${(x as number) + (w as number)} ${(y as number) + 40} L ${(x as number) + (w as number)} 1600 Z`} fill={c as string} stroke={OUT} strokeWidth={6} />
              {Array.from({ length: 6 }).map((_, k) => (
                <rect key={k} x={(x as number) + 26 + (k % 2) * ((w as number) / 2 - 10)} y={(y as number) + 50 + Math.floor(k / 2) * 90} width={(w as number) / 2 - 50} height={52} rx={10} fill="#fff" opacity={0.75} />
              ))}
            </g>
          ))}
          <rect x={0} y={1560} width={1080} height={360} fill="#5C6B7A" stroke={OUT} strokeWidth={6} />
          {Array.from({ length: 7 }).map((_, i) => (
            <rect key={i} x={((i * 200 - f * 6) % 1400 + 1400) % 1400 - 160} y={1720} width={110} height={18} rx={9} fill="#FFF4C2" />
          ))}
          <rect x={0} y={1540} width={1080} height={34} fill="#B8C4CF" stroke={OUT} strokeWidth={6} />
        </>
      ) : null}
      {theme === "wild" ? (
        <>
          <Sky a="#B8EBFF" b="#F1FFF0" />
          <circle cx={170} cy={260} r={95} fill="#FFE066" stroke={OUT} strokeWidth={7} />
          <Clouds frame={f} />
          <path d="M -50 1300 Q 200 1050 470 1250 Q 760 1060 1130 1280 L 1130 1920 L -50 1920 Z" fill="#A8E0A0" stroke={OUT} strokeWidth={6} />
          {[[90, 1230], [980, 1250], [300, 1300], [820, 1320]].map(([x, y], i) => (
            <g key={i} transform={`translate(${x} ${y})`}>
              <rect x={-14} y={-10} width={28} height={110} rx={10} fill="#A0703C" stroke={OUT} strokeWidth={6} />
              <circle cx={0} cy={-60} r={80} fill={i % 2 ? "#5DBB63" : "#76C96B"} stroke={OUT} strokeWidth={6} />
              <circle cx={-34} cy={-80} r={18} fill="#fff" opacity={0.25} />
            </g>
          ))}
          <path d="M -50 1500 Q 300 1380 560 1480 Q 820 1380 1130 1500 L 1130 1920 L -50 1920 Z" fill="#7CCB6E" stroke={OUT} strokeWidth={6} />
          {Array.from({ length: 14 }).map((_, i) => (
            <circle key={i} cx={40 + i * 76} cy={1600 + (i % 3) * 70} r={9} fill={["#FF8FAB", "#FFD93B", "#fff"][i % 3]} stroke={OUT} strokeWidth={3} />
          ))}
        </>
      ) : null}
      {theme === "sea" ? (
        <>
          <Sky a="#6EC6FF" b="#1E78C8" />
          {Array.from({ length: 6 }).map((_, i) => (
            <path key={i} d={`M 0 ${200 + i * 240} Q 270 ${180 + i * 240 + 20 * Math.sin(f * 0.05 + i)} 540 ${200 + i * 240} T 1080 ${200 + i * 240}`} stroke="#fff" strokeWidth={4} fill="none" opacity={0.12} />
          ))}
          {Array.from({ length: 16 }).map((_, i) => (
            <circle key={i} cx={(i * 137) % 1080} cy={1800 - ((i * 211 + f * (3 + (i % 3))) % 1700)} r={8 + (i % 4) * 5} fill="none" stroke="#fff" strokeWidth={4} opacity={0.55} />
          ))}
          {[[120, "#2EC4B6"], [300, "#52B788"], [820, "#2EC4B6"], [980, "#52B788"]].map(([x, c], i) => (
            <path key={i} d={`M ${x} 1700 Q ${(x as number) - 40 + 20 * Math.sin(f * 0.08 + i)} 1550 ${x} 1420 Q ${(x as number) + 40 + 20 * Math.sin(f * 0.08 + i + 1)} 1300 ${(x as number) + 10} 1200`} stroke={OUT} strokeWidth={34} fill="none" strokeLinecap="round" />
          ))}
          {[[120, "#2EC4B6"], [300, "#52B788"], [820, "#2EC4B6"], [980, "#52B788"]].map(([x, c], i) => (
            <path key={`s${i}`} d={`M ${x} 1700 Q ${(x as number) - 40 + 20 * Math.sin(f * 0.08 + i)} 1550 ${x} 1420 Q ${(x as number) + 40 + 20 * Math.sin(f * 0.08 + i + 1)} 1300 ${(x as number) + 10} 1200`} stroke={c as string} strokeWidth={22} fill="none" strokeLinecap="round" />
          ))}
          <path d="M -50 1640 Q 300 1580 560 1640 Q 820 1590 1130 1650 L 1130 1920 L -50 1920 Z" fill="#F6D58E" stroke={OUT} strokeWidth={6} />
        </>
      ) : null}
      {theme === "food" ? (
        <>
          <rect width={1080} height={1920} fill="#FFF1E6" />
          {Array.from({ length: 60 }).map((_, i) => (
            <circle key={i} cx={(i % 6) * 200 + ((Math.floor(i / 6) % 2) * 100)} cy={Math.floor(i / 6) * 170 + 60} r={26} fill="#FFD6E0" />
          ))}
          <defs>
            <pattern id="ging" width="120" height="120" patternUnits="userSpaceOnUse" patternTransform="skewX(-12)">
              <rect width="120" height="120" fill="#fff" />
              <rect width="60" height="120" fill="#FF8FA3" opacity="0.55" />
              <rect width="120" height="60" fill="#FF8FA3" opacity="0.55" />
            </pattern>
          </defs>
          <path d="M -20 1430 L 1100 1430 L 1100 1940 L -20 1940 Z" fill="url(#ging)" stroke={OUT} strokeWidth={8} />
          <path d="M -20 1430 Q 140 1470 300 1430 Q 460 1470 620 1430 Q 780 1470 940 1430 Q 1020 1450 1100 1430" stroke="#FF8FA3" strokeWidth={14} fill="none" />
        </>
      ) : null}
      {theme === "sky" ? (
        <>
          <Sky a="#FFD9E8" b="#C9EBFF" />
          <g opacity={0.9}>
            {["#FF6B6B", "#FFB347", "#FFE066", "#7BD389", "#6EC6FF", "#B39DDB"].map((c, i) => (
              <path key={i} d={`M ${-100 + i * 26} 1700 A ${640 - i * 26} ${640 - i * 26} 0 0 1 ${1180 - i * 26} 1700`} stroke={c} strokeWidth={26} fill="none" />
            ))}
          </g>
          <Clouds frame={f} />
          <Cloud x={160} y={1640} s={1.6} />
          <Cloud x={930} y={1660} s={1.5} />
        </>
      ) : null}
      {theme === "space" ? (
        <>
          <Sky a="#151445" b="#3B2C85" />
          {Array.from({ length: 70 }).map((_, i) => (
            <circle key={i} cx={(i * 157) % 1080} cy={(i * 263) % 1920} r={2 + (i % 3)} fill="#fff" opacity={0.4 + 0.6 * Math.abs(Math.sin(f * 0.07 + i))} />
          ))}
          <g transform={`translate(860 380) rotate(-18)`}>
            <circle r={110} fill="#FF9F68" stroke={OUT} strokeWidth={7} />
            <ellipse rx={190} ry={36} fill="none" stroke="#FFD580" strokeWidth={16} />
            <ellipse rx={190} ry={36} fill="none" stroke={OUT} strokeWidth={4} />
          </g>
          <circle cx={170} cy={1520} r={240} fill="#C9C6E8" stroke={OUT} strokeWidth={7} />
          {[[120, 1460, 40], [240, 1580, 28], [150, 1620, 18]].map(([x, y, r], i) => (
            <circle key={i} cx={x} cy={y} r={r} fill="#ACA8D6" />
          ))}
        </>
      ) : null}
      {theme === "xmas" ? (
        <>
          <Sky a="#1C3D7A" b="#5A8BD6" />
          {Array.from({ length: 60 }).map((_, i) => (
            <circle key={i} cx={((i * 173) % 1080) + 20 * Math.sin(f * 0.04 + i)} cy={((i * 97) + f * (2 + (i % 3))) % 1920} r={4 + (i % 4) * 2} fill="#fff" opacity={0.85} />
          ))}
          <path d="M -50 1500 Q 300 1420 560 1490 Q 820 1420 1130 1500 L 1130 1920 L -50 1920 Z" fill="#F4FBFF" stroke={OUT} strokeWidth={6} />
        </>
      ) : null}
    </svg>
  );
};
