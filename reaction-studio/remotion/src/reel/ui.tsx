import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Word } from "../character/types";
import { Paw } from "../character/parts";
import { RUBIK } from "../fonts";

// Zonele sigure pentru Instagram Reels (1080x1920): sus ~270px, jos ~670px și dreapta ~230px sunt acoperite
// de interfață (bara de sus, descrierea, butoanele). Tot textul stă în dreptunghiul de mai jos.
export const SAFE = { top: 290, bottom: 1920 - 680, left: 70, right: 1080 - 150 };
export const SAFE_W = SAFE.right - SAFE.left;

const stroke = (px: number): React.CSSProperties => ({
  WebkitTextStroke: `${px}px #120A07`,
  paintOrder: "stroke fill",
});

// Subtitrări cuvânt cu cuvânt (stil TikTok): pagini scurte, cuvântul curent mărit și galben.
export const Captions: React.FC<{ words: Word[]; y?: number }> = ({ words, y = SAFE.top + 20 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const pages: Word[][] = [];
  let cur: Word[] = [];
  words.forEach((w, i) => {
    const prev = words[i - 1];
    const brk = cur.length >= 3 || (prev && (/[.!?:…]$/.test(prev.text) || w.start - prev.end > 0.32));
    if (brk && cur.length) {
      pages.push(cur);
      cur = [];
    }
    cur.push(w);
  });
  if (cur.length) pages.push(cur);
  const idx = pages.findIndex((p, i) => t >= p[0].start - 0.06 && (i === pages.length - 1 || t < pages[i + 1][0].start - 0.06));
  if (idx < 0) return null;
  const page = pages[idx];
  const last = page[page.length - 1];
  if (t > last.end + 0.5) return null;
  const pageIn = spring({ frame: frame - Math.round((page[0].start - 0.06) * fps), fps, config: { damping: 12, stiffness: 220 } });
  const chars = page.reduce((n, w) => n + w.text.length + 1, 0);
  const size = Math.min(100, Math.floor((SAFE_W * 1.55) / Math.max(chars, 8)) + 8);
  return (
    <AbsoluteFill>
      <div
        style={{
          position: "absolute",
          top: y,
          left: SAFE.left,
          width: SAFE_W,
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "4px 34px",
          transform: `scale(${0.85 + 0.15 * pageIn})`,
        }}
      >
        {page.map((w, i) => {
          const active = t >= w.start - 0.03 && (i === page.length - 1 ? t <= w.end + 0.5 : t < page[i + 1].start - 0.03);
          const said = t >= w.start - 0.03;
          const pop = spring({ frame: frame - Math.round(w.start * fps), fps, config: { damping: 9, stiffness: 260 } });
          return (
            <span
              key={i}
              style={{
                fontFamily: RUBIK,
                fontWeight: 900,
                fontSize: size,
                lineHeight: 1.12,
                textTransform: "uppercase",
                color: active ? "#FFE14D" : "#FFFFFF",
                opacity: said ? 1 : 0.55,
                display: "inline-block",
                transform: `scale(${active ? 1 + 0.12 * pop : 1}) rotate(${active ? -2 : 0}deg)`,
                textShadow: "0 8px 0 rgba(0,0,0,0.35)",
                ...stroke(13),
              }}
            >
              {w.text}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// Text de deschidere (cârligul): cutie albă cu text negru, intră cu „pop”, în zona sigură de sus.
export const HookText: React.FC<{ text: string; dur: number }> = ({ text, dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const k = spring({ frame, fps, config: { damping: 10, stiffness: 200 } });
  const out = interpolate(frame, [dur - 6, dur], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (frame > dur) return null;
  return (
    <div
      style={{
        position: "absolute",
        top: SAFE.top + 10,
        left: SAFE.left,
        width: SAFE_W,
        display: "flex",
        justifyContent: "center",
        opacity: out,
        transform: `scale(${0.6 + 0.4 * k}) rotate(${(1 - k) * -4}deg)`,
      }}
    >
      <div
        style={{
          background: "#FFFFFF",
          color: "#111",
          fontFamily: RUBIK,
          fontWeight: 800,
          fontSize: 60,
          lineHeight: 1.18,
          padding: "18px 30px",
          borderRadius: 26,
          textAlign: "center",
          boxShadow: "0 10px 0 rgba(0,0,0,0.25)",
          maxWidth: SAFE_W,
        }}
      >
        {text}
      </div>
    </div>
  );
};

export const CaseBadge: React.FC<{ label: string; n: number }> = ({ label, n }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const k = spring({ frame, fps, config: { damping: 11, stiffness: 200 } });
  return (
    <div
      style={{
        position: "absolute",
        top: SAFE.top + 10,
        left: SAFE.left,
        transform: `translateX(${(1 - k) * -300}px)`,
        background: "#17A898",
        color: "#fff",
        fontFamily: RUBIK,
        fontWeight: 900,
        fontSize: 44,
        padding: "10px 26px",
        borderRadius: 999,
        border: "6px solid #fff",
        boxShadow: "0 8px 0 rgba(0,0,0,0.25)",
        letterSpacing: 2,
      }}
    >
      {label} #{n}
    </div>
  );
};

// Ștampila „DIAGNOSTIC” care se trântește peste cadrul înghețat.
export const Stamp: React.FC<{ label: string; text: string; delay: number }> = ({ label, text, delay }) => {
  const frame = useCurrentFrame() - delay;
  const { fps } = useVideoConfig();
  if (frame < 0) return null;
  const k = spring({ frame, fps, config: { damping: 13, stiffness: 320, mass: 0.9 } });
  const scale = interpolate(k, [0, 1], [2.4, 1]);
  const size = text.length > 22 ? 64 : text.length > 14 ? 76 : 92;
  return (
    <div
      style={{
        position: "absolute",
        top: SAFE.top + 170,
        left: SAFE.left,
        width: SAFE_W,
        display: "flex",
        justifyContent: "center",
        transform: `scale(${scale}) rotate(-7deg)`,
        opacity: Math.min(1, k * 1.6),
      }}
    >
      <div
        style={{
          border: "12px solid #E8283B",
          borderRadius: 22,
          padding: "14px 34px 20px",
          background: "rgba(255,255,255,0.92)",
          textAlign: "center",
          boxShadow: "0 14px 0 rgba(0,0,0,0.25)",
          maxWidth: SAFE_W - 20,
        }}
      >
        <div style={{ fontFamily: RUBIK, fontWeight: 900, fontSize: 40, color: "#E8283B", letterSpacing: 8 }}>{label}</div>
        <div style={{ fontFamily: RUBIK, fontWeight: 900, fontSize: size, color: "#E8283B", lineHeight: 1.02, textTransform: "uppercase" }}>
          {text}
        </div>
      </div>
    </div>
  );
};

export const Flash: React.FC<{ dur?: number }> = ({ dur = 5 }) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, dur], [0.9, 0], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ background: "#fff", opacity: o }} />;
};

export const SafeOverlay: React.FC = () => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: 270, background: "rgba(255,0,0,0.28)" }} />
    <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: 670, background: "rgba(255,0,0,0.28)" }} />
    <div style={{ position: "absolute", top: 270, bottom: 670, right: 0, width: 150, background: "rgba(255,120,0,0.28)" }} />
  </AbsoluteFill>
);

// Cabinetul veterinar din spatele lui Doc Max.
export const Clinic: React.FC = () => (
  <AbsoluteFill>
    <svg viewBox="0 0 1080 1920" width="100%" height="100%">
      <defs>
        <linearGradient id="wall" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#A9DDD5" />
          <stop offset="1" stopColor="#E7F6F2" />
        </linearGradient>
        <radialGradient id="glow" cx="0.5" cy="0.45" r="0.6">
          <stop offset="0" stopColor="#ffffff" stopOpacity="0.55" />
          <stop offset="1" stopColor="#ffffff" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect width="1080" height="1920" fill="url(#wall)" />
      <rect width="1080" height="1920" fill="url(#glow)" />
      {Array.from({ length: 22 }).map((_, i) => (
        <Paw key={i} x={(i * 263) % 1080} y={120 + ((i * 397) % 1300)} s={1.7} fill="#8FCFC4" />
      ))}
      <path d="M 0 0 L 420 0 L 120 1500 L 0 1500 Z" fill="#fff" opacity="0.12" />
      <rect x="0" y="1480" width="1080" height="440" fill="#8CCBBF" />
      <rect x="0" y="1470" width="1080" height="22" fill="#6FB5A8" />
      {/* diploma */}
      <g transform="translate(70 640) rotate(-3)">
        <rect width="210" height="160" rx="10" fill="#C98B5A" stroke="#2A1A14" strokeWidth="8" />
        <rect x="18" y="18" width="174" height="124" fill="#FFFBEF" />
        <rect x="40" y="40" width="130" height="10" rx="5" fill="#C9B79A" />
        <rect x="40" y="62" width="100" height="10" rx="5" fill="#C9B79A" />
        <circle cx="150" cy="108" r="20" fill="#E8283B" />
        <Paw x={150} y={108} s={0.9} fill="#FFD9DD" />
      </g>
      {/* ceas-os */}
      <g transform="translate(905 760)">
        <circle r="86" fill="#fff" stroke="#2A1A14" strokeWidth="9" />
        <line x1="0" y1="0" x2="0" y2="-52" stroke="#2A1A14" strokeWidth="9" strokeLinecap="round" />
        <line x1="0" y1="0" x2="36" y2="18" stroke="#2A1A14" strokeWidth="9" strokeLinecap="round" />
        <circle r="10" fill="#17A898" />
      </g>
    </svg>
  </AbsoluteFill>
);

export const Desk: React.FC = () => (
  <AbsoluteFill>
    <svg viewBox="0 0 1080 1920" width="100%" height="100%">
      <rect x="-20" y="1770" width="1120" height="200" fill="#C7864F" stroke="#2A1A14" strokeWidth="10" />
      <rect x="-20" y="1770" width="1120" height="26" fill="#E0A26A" />
      <g transform="translate(110 1610)">
        <rect x="0" y="20" width="150" height="150" rx="24" fill="#DFF4FF" stroke="#2A1A14" strokeWidth="9" opacity="0.95" />
        <rect x="-8" y="0" width="166" height="34" rx="12" fill="#FF7E86" stroke="#2A1A14" strokeWidth="8" />
        <circle cx="45" cy="110" r="16" fill="#C7864F" />
        <circle cx="95" cy="125" r="14" fill="#A86C40" />
        <circle cx="70" cy="80" r="13" fill="#C7864F" />
      </g>
      <g transform="translate(880 1745) rotate(-12)">
        <rect x="-70" y="-14" width="140" height="28" rx="14" fill="#FFF4E0" stroke="#2A1A14" strokeWidth="8" />
        {[-70, 70].map((x) => (
          <g key={x}>
            <circle cx={x} cy={-14} r={22} fill="#FFF4E0" stroke="#2A1A14" strokeWidth="8" />
            <circle cx={x} cy={14} r={22} fill="#FFF4E0" stroke="#2A1A14" strokeWidth="8" />
          </g>
        ))}
        <rect x="-70" y="-12" width="140" height="24" fill="#FFF4E0" />
      </g>
    </svg>
  </AbsoluteFill>
);
