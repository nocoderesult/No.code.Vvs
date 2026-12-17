import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BALOO } from "../fonts";
import { SpeechTrack } from "../character/types";
import { Arms, Blup3D, Expr } from "./Blup3D";

// „Primele cuvinte cu Blup”: formatul din referința trimisă de utilizator (personaj care arată spre lucruri, cuvântul
// mare sus din litere colorate care apar una câte una, câte un cuvânt pe secundă, tăieturi pe bătaia muzicii).
// Blup stă în stânga, arată spre animalul care sare în scenă din dreapta și spune cuvântul (gura urmează vocea).
// Ritmul: 2 bătăi pe cuvânt (≈1 s la 122 BPM), ultimul (finalul „magic”) ține 4 bătăi, apoi „Bravo!” cu confetti.

export type WordItem = { img: string; word: string; voice: SpeechTrack; color: string; bg: string };
export type WordsProps = {
  lang: "ro" | "en";
  items: WordItem[];
  music: { src: string; period: number; offset: number };
  cheer: SpeechTrack;
  text: { header: string; outro: string };
  beats?: number;
};

const FPS = 30;
const AX = 646; // centrul animalului
const AY = 984;
const AS = 630;
const BX = 262; // Blup
const BY = 1436;
const BS = 1.0;
const WY = 470; // centrul cuvântului
const WIPE = 6;
const OUTRO_BG = "#B9A4F0";
const INK = "#241A4E";
// literele: fiecare altă culoare, ca în referință (roșu, portocaliu, galben, verde, albastru, mov)
const LETTER = ["#FF4458", "#FF9A1F", "#FFC21A", "#2FCB6B", "#2E9BFF", "#8F5CFF", "#FF4FA3"];
const MUSIC_VOL = 0.6;

export const wordsPlan = (p: WordsProps) => {
  const beat = p.music.period * FPS;
  const off = p.music.offset * FPS;
  const K = p.beats ?? 2;
  const n = p.items.length;
  // primul cuvânt e deja pe ecran la cadrul 0 (prima imagine = coperta: Blup, animalul și cuvântul)
  const cuts = p.items.map((_, i) => (i === 0 ? 0 : Math.round(off + i * K * beat)));
  const outro = Math.round(off + ((n - 1) * K + 4) * beat);
  const total = Math.round(outro + 6 * beat);
  return { beat, off, K, cuts, outro, total };
};
export const wordsTimeline = (p: WordsProps) => ({ total: wordsPlan(p).total });

// —— utilitare (aceleași ca în MatchShow) ——
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mix = (a: string, b: string, k: number) => {
  const A = hex(a);
  const B = hex(b);
  return `#${A.map((x, i) => Math.round(x + (B[i] - x) * k).toString(16).padStart(2, "0")).join("")}`;
};
const vivid = (c: string, k: number) => {
  const [r, g, b] = hex(c).map((x) => x / 255);
  const mx = Math.max(r, g, b);
  const mn = Math.min(r, g, b);
  const l = (mx + mn) / 2;
  const d = mx - mn;
  if (d === 0) return c;
  const s0 = l > 0.5 ? d / (2 - mx - mn) : d / (mx + mn);
  let h = mx === r ? (g - b) / d + (g < b ? 6 : 0) : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  h /= 6;
  const s = Math.min(1, s0 + k);
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
  const pp = 2 * l - q;
  const h2 = (t: number) => {
    const tt = t < 0 ? t + 1 : t > 1 ? t - 1 : t;
    if (tt < 1 / 6) return pp + (q - pp) * 6 * tt;
    if (tt < 1 / 2) return q;
    if (tt < 2 / 3) return pp + (q - pp) * (2 / 3 - tt) * 6;
    return pp;
  };
  return `#${[h2(h + 1 / 3), h2(h), h2(h - 1 / 3)].map((x) => Math.round(x * 255).toString(16).padStart(2, "0")).join("")}`;
};
const rnd = (seed: number) => {
  let s = (seed * 9301 + 49297) % 233280;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
};
const sp = (f: number, fps: number, damping = 11, stiffness = 190, mass = 0.6) => (f < 0 ? 0 : spring({ frame: f, fps, config: { damping, stiffness, mass } }));

// —— fundalul: studio colorat, raze care se rotesc încet, bule de lumină, podea ——
const Stage: React.FC<{ color: string; f: number; uid: string }> = ({ color: base, f, uid }) => {
  const color = vivid(base, 0.28);
  const light = mix(color, "#FFFFFF", 0.62);
  const deep = mix(color, "#2A1F5C", 0.36);
  const R = rnd(7);
  const bokeh = Array.from({ length: 16 }, () => ({ x: R() * 1080, y: R() * 1920, r: 12 + R() * 36, o: 0.08 + R() * 0.15, v: 0.3 + R() * 0.9 }));
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${AX}px ${AY - 80}px, ${light} 0%, ${color} 42%, ${deep} 100%)` }} />
      <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id={`wr-${uid}`} cx="0.5" cy="0.5" r="0.5">
            <stop offset="0" stopColor="#fff" stopOpacity="0.9" />
            <stop offset="1" stopColor="#fff" stopOpacity="0" />
          </radialGradient>
          <mask id={`wm-${uid}`}>
            <circle cx={AX} cy={AY - 60} r={980} fill={`url(#wr-${uid})`} />
          </mask>
          <linearGradient id={`wf-${uid}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#fff" stopOpacity="0" />
            <stop offset="1" stopColor={deep} stopOpacity="0.6" />
          </linearGradient>
        </defs>
        <g mask={`url(#wm-${uid})`} opacity={0.17}>
          <g transform={`translate(${AX} ${AY - 60}) rotate(${f * 0.25})`}>
            {Array.from({ length: 18 }).map((_, i) => {
              const a0 = (i / 18) * Math.PI * 2;
              const a1 = a0 + Math.PI / 18;
              return <path key={i} d={`M 0 0 L ${Math.cos(a0) * 1500} ${Math.sin(a0) * 1500} L ${Math.cos(a1) * 1500} ${Math.sin(a1) * 1500} Z`} fill="#fff" />;
            })}
          </g>
        </g>
        {bokeh.map((b, i) => {
          const y = ((b.y - f * b.v) % 2000 + 2000) % 2000 - 40;
          return <circle key={i} cx={b.x + 18 * Math.sin(f * 0.02 + i)} cy={y} r={b.r} fill="#fff" opacity={b.o} />;
        })}
        <rect x={0} y={1330} width={1080} height={590} fill={`url(#wf-${uid})`} />
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 55% 45%, transparent 60%, rgba(20,12,50,0.26) 100%)" }} />
    </AbsoluteFill>
  );
};

// —— o literă „bulă”: umplutură lucioasă colorată, contur alb gros, margine închisă dedesubt (efect 3D) ——
const Bubble: React.FC<{ ch: string; size: number; color: string }> = ({ ch, size, color }) => {
  const st: React.CSSProperties = { fontFamily: BALOO, fontWeight: 800, fontSize: size, lineHeight: 1.18, whiteSpace: "pre", display: "block" };
  const light = mix(color, "#FFFFFF", 0.42);
  const deep = mix(color, "#3A0F5E", 0.28);
  const rim = mix(color, INK, 0.62);
  const abs: React.CSSProperties = { position: "absolute", left: 0, top: 0 };
  return (
    <span style={{ position: "relative", display: "inline-block" }}>
      <span style={{ ...st, ...abs, color: rim, WebkitTextStroke: `${(size * 0.27).toFixed(1)}px ${rim}`, transform: `translateY(${(size * 0.055).toFixed(1)}px)`, filter: `drop-shadow(0 ${(size * 0.07).toFixed(1)}px ${(size * 0.06).toFixed(1)}px rgba(20,12,50,0.35))` }}>
        {ch}
      </span>
      <span style={{ ...st, ...abs, color: "#FFFFFF", WebkitTextStroke: `${(size * 0.2).toFixed(1)}px #FFFFFF` }}>{ch}</span>
      <span style={{ ...st, position: "relative", backgroundImage: `linear-gradient(180deg, ${light} 18%, ${color} 50%, ${deep} 86%)`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>{ch}</span>
      <span style={{ ...st, ...abs, backgroundImage: "linear-gradient(180deg, rgba(255,255,255,0) 20%, rgba(255,255,255,0.78) 27%, rgba(255,255,255,0.18) 45%, rgba(255,255,255,0) 47%)", WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>
        {ch}
      </span>
    </span>
  );
};

const wordSize = (w: string) => Math.min(214, Math.floor(880 / (Array.from(w).length * 0.7)));

// cuvântul: literele sar pe rând (cu arc), apoi tot cuvântul „bate” pe a doua bătaie
const BigWord: React.FC<{ text: string; at: number; out: number; pulse: number; y: number; size: number; shift: number; instant?: boolean }> = ({ text, at, out, pulse, y, size, shift, instant }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f >= out) return null;
  const gone = clamp01((f - (out - 3)) / 3);
  const lp = f - pulse;
  const beatK = lp >= 0 && lp < 9 ? 1 + 0.085 * Math.sin((lp / 9) * Math.PI) : 1;
  const chars = Array.from(text);
  return (
    <div style={{ position: "absolute", left: 20, right: 20, top: y - size * 0.62, display: "flex", justifyContent: "center", transform: `scale(${(beatK * (1 - 0.25 * gone)).toFixed(4)})`, opacity: 1 - gone }}>
      {chars.map((ch, i) => {
        const k = instant ? 1 : sp(f - at - i * 1.4, fps, 9, 250, 0.5);
        if (k <= 0) return <span key={i} style={{ visibility: "hidden" }}><Bubble ch={ch} size={size} color={LETTER[(i + shift) % LETTER.length]} /></span>;
        const wob = Math.sin(f * 0.16 + i * 0.9) * 2.5;
        return (
          <span key={i} style={{ display: "inline-block", margin: `0 ${(size * 0.022).toFixed(1)}px`, transform: `translateY(${((1 - k) * 70 + wob).toFixed(1)}px) scale(${(0.25 + 0.75 * k).toFixed(4)}) rotate(${((i % 2 ? 1 : -1) * 10 * (1 - k) + (i % 2 ? 1.5 : -1.5)).toFixed(2)}deg)` }}>
            <Bubble ch={ch} size={size} color={LETTER[(i + shift) % LETTER.length]} />
          </span>
        );
      })}
    </div>
  );
};

const Sparkles: React.FC<{ at: number; x: number; y: number; color: string; seed: number; n?: number; life?: number }> = ({ at, x, y, color, seed, n = 30, life = 36 }) => {
  const f = useCurrentFrame();
  const l = f - at;
  if (l < 0 || l > life) return null;
  const R = rnd(seed);
  const cols = ["#FFF6C2", "#FFD93B", color, "#FFFFFF", color];
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <circle cx={x} cy={y} r={150 + l * 18} fill="none" stroke="#fff" strokeWidth={Math.max(0, 16 - l * 1.2)} opacity={Math.max(0, 1 - l / 13)} />
      {Array.from({ length: n }).map((_, i) => {
        const a = R() * Math.PI * 2;
        const v = 9 + R() * 17;
        const px = x + Math.cos(a) * v * l * (1 - l / 90);
        const py = y + Math.sin(a) * v * l * (1 - l / 90) + 0.4 * l * l;
        const w = 10 + R() * 16;
        const op = l > life - 12 ? (life - l) / 12 : 1;
        const rot = R() * 90 + l * 8;
        if (i % 3 === 0) return <path key={i} d="M 0 -1 L 0.28 -0.28 L 1 0 L 0.28 0.28 L 0 1 L -0.28 0.28 L -1 0 L -0.28 -0.28 Z" fill={cols[i % 2]} transform={`translate(${px} ${py}) scale(${w}) rotate(${rot})`} opacity={op} />;
        return <circle key={i} cx={px} cy={py} r={w / 2.4} fill={cols[i % cols.length]} opacity={op} />;
      })}
    </svg>
  );
};

const Confetti: React.FC<{ at: number; seed: number }> = ({ at, seed }) => {
  const f = useCurrentFrame();
  const l = f - at;
  if (l < 0) return null;
  const R = rnd(seed);
  const cols = ["#FFD93B", "#FF6B90", "#3DDC84", "#7FCBF0", "#B9A4F0", "#FFFFFF", "#FF9A1F"];
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      {Array.from({ length: 96 }).map((_, i) => {
        const x0 = R() * 1080;
        const vy = 7 + R() * 9;
        const y = -60 - R() * 520 + vy * l;
        const x = x0 + 40 * Math.sin(l * 0.12 + i);
        const w = 14 + R() * 14;
        const rot = R() * 360 + l * (5 + R() * 9);
        return <rect key={i} x={x} y={y} width={w} height={w * 0.6} rx={3} fill={cols[i % cols.length]} transform={`rotate(${rot} ${x + w / 2} ${y + w * 0.3})`} opacity={0.95} />;
      })}
    </svg>
  );
};

export const WordsShow: React.FC<WordsProps> = (p) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { beat, off, K, cuts, outro, total } = wordsPlan(p);
  const n = p.items.length;
  const inOutro = f >= outro;
  const i = inOutro ? n - 1 : Math.max(0, cuts.findIndex((c, j) => f >= c && (j === n - 1 || f < cuts[j + 1])));
  const it = p.items[i];
  const t0 = cuts[i];
  const end = i < n - 1 ? cuts[i + 1] : outro;
  const last = i === n - 1;
  const voiceAt = (j: number) => (j === 0 ? 3 : cuts[j] + 2);
  const pulseAt = Math.round(t0 + (i === 0 ? off + beat : beat));

  // fundalul: fiecare cuvânt are culoarea lui; noua culoare se deschide ca un cerc din spatele animalului
  const segBg = (s: number) => (s < n ? p.items[s].bg : OUTRO_BG);
  const seg = inOutro ? n : i;
  const segStart = inOutro ? outro : t0;
  const wipeT = seg === 0 ? 1 : clamp01((f - segStart) / WIPE);
  const wipeR = 1500 * (1 - Math.pow(1 - wipeT, 3));
  const WC: [number, number] = inOutro ? [540, 900] : [AX, AY];

  // —— animalul: cade în scenă cu arc, se turtește la aterizare, sare pe a doua bătaie, iese micșorându-se ——
  const animal = (() => {
    if (inOutro) return null;
    const l = i === 0 ? f + 30 : f - t0;
    const k = sp(l, fps, 9, 200, 0.55);
    const land = l - 6;
    const sq = land >= 0 ? Math.exp(-land / 4) * Math.cos(land * 0.9) * 0.16 : 0;
    const lb = f - pulseAt;
    const hop = lb >= 0 && lb < 11 ? Math.sin((lb / 11) * Math.PI) * 46 : 0;
    const pre = lb >= -3 && lb < 0 ? (3 + lb) / 3 : 0; // mică ghemuire înainte de săritură
    const after = lb >= 11 && lb < 19 ? Math.exp(-(lb - 11) / 3) * Math.cos((lb - 11) * 1.1) * 0.1 : 0;
    const out = clamp01((f - (end - 3)) / 3);
    const bob = 7 * Math.sin(f * 0.11);
    const sx = 1 + sq - 0.06 * pre + after;
    const sy = 1 - sq + 0.07 * pre - after + (hop > 0 ? 0.05 * Math.sin((lb / 11) * Math.PI) : 0);
    const s = AS * k * (1 - 0.45 * out) * (last ? 1.06 : 1);
    return { s, sx, sy, y: AY - (1 - k) * 220 - hop + bob, rot: (1 - k) * 14 + (hop > 0 ? -4 * Math.sin((lb / 11) * Math.PI) : 0), op: 1 - out, hop };
  })();

  // —— Blup: arată spre animal și spune cuvântul; dansează pe bătăi; la final sare în mijloc și se bucură ——
  const talkIdx = (() => {
    if (inOutro) return -1;
    const vs = voiceAt(i);
    return f >= vs && f < vs + it.voice.duration * fps ? i : -1;
  })();
  const cheerAt = outro + 5;
  const cheering = inOutro && f >= cheerAt && f < cheerAt + p.cheer.duration * fps;
  let expr: Expr = "happy";
  let arms: Arms = "point";
  if (inOutro) {
    expr = f - outro < 8 ? "wow" : "laugh";
    if (cheering) expr = "excited";
    arms = "cheer";
  } else if (last && f - t0 < 10) expr = "wow";
  else if (talkIdx >= 0) expr = "excited";
  else if (f - t0 < 4 && i > 0) expr = "wow";
  const exprStart = (() => {
    if (inOutro) return f - outro < 8 ? outro : cheering ? cheerAt : cheerAt + Math.round(p.cheer.duration * fps);
    if (talkIdx >= 0) return voiceAt(i);
    return t0;
  })();
  const ou = inOutro ? clamp01((f - outro) / 10) : 0;
  const oe = ou < 0.5 ? 2 * ou * ou : 1 - Math.pow(-2 * ou + 2, 2) / 2;
  const bx = BX + (540 - BX) * oe;
  const by = BY + (1452 - BY) * oe;
  const bs = BS + (1.02 - BS) * oe;
  const phase = (((f - off) / beat) % 1 + 1) % 1;
  let hop = 9 * Math.abs(Math.sin(phase * Math.PI));
  if (inOutro) hop = (f - outro < 10 ? 90 * Math.sin((ou) * Math.PI) : 0) + 34 * Math.abs(Math.sin(phase * Math.PI));
  const eye: [number, number] = [bx, by - 44 * bs];
  const look: [number, number] = inOutro
    ? [0.15 * Math.sin(f * 0.1), -0.25]
    : (() => {
        const dx = AX - eye[0];
        const dy = AY - eye[1];
        const L = Math.hypot(dx, dy) || 1;
        return [dx / L, dy / L] as [number, number];
      })();
  const impacts = cuts.map((c) => c + 6).concat([outro + 10]);

  // muzica: sub voce tot timpul (vocea apare în fiecare secundă, deci fără „pompare”), stinsă la final
  const musicVol = (g: number) => MUSIC_VOL * interpolate(g, [total - 22, total], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  // progresul: câte o bulină pentru fiecare cuvânt
  const dots = (
    <div style={{ position: "absolute", top: 318, left: 0, right: 0, display: "flex", justifyContent: "center", alignItems: "center", gap: 10 }}>
      {p.items.map((_, j) => {
        const done = inOutro || j < i;
        const cur = !inOutro && j === i;
        const k = cur ? sp(f - t0, fps, 9, 220) : 1;
        return <div key={j} style={{ width: cur ? 34 : 18, height: 18, borderRadius: 9, background: done ? "#FFFFFF" : cur ? "#FFD93B" : "rgba(255,255,255,0.38)", boxShadow: done || cur ? "0 3px 0 rgba(20,12,50,0.22)" : "none", transform: `scale(${(0.7 + 0.3 * k).toFixed(3)})` }} />;
      })}
    </div>
  );

  const animalEl = (a: NonNullable<typeof animal>) => (
    <>
      <div style={{ position: "absolute", left: AX - 190 * (a.s / AS) * (1 - Math.min(0.5, a.hop / 120)), top: AY + AS * 0.43 - 22, width: 380 * (a.s / AS) * (1 - Math.min(0.5, a.hop / 120)), height: 44, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(20,12,50,0.32), rgba(20,12,50,0) 70%)", opacity: a.op }} />
      <div style={{ position: "absolute", left: AX - a.s / 2, top: a.y - a.s / 2, width: a.s, height: a.s, opacity: a.op, transform: `rotate(${a.rot.toFixed(2)}deg) scale(${a.sx.toFixed(4)}, ${a.sy.toFixed(4)})`, transformOrigin: "50% 92%" }}>
        <Img src={staticFile(it.img)} style={{ width: "100%", height: "100%", filter: "drop-shadow(0 20px 18px rgba(20,12,50,0.3))" }} />
      </div>
    </>
  );

  // pe fiecare tăietură scena „bate” odată cu muzica: un zoom mic care se stinge repede
  const kickL = f - segStart;
  const zoom = seg > 0 && kickL >= 0 && kickL < 14 ? 1 + 0.03 * Math.exp(-kickL / 4.5) : 1;
  const zoomStyle: React.CSSProperties = { transform: `scale(${zoom.toFixed(4)})`, transformOrigin: `${WC[0]}px ${WC[1]}px` };

  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={zoomStyle}>
        {wipeT < 1 ? (
          <>
            <Stage color={segBg(seg - 1)} f={f} uid="a" />
            <AbsoluteFill style={{ clipPath: `circle(${wipeR.toFixed(1)}px at ${WC[0]}px ${WC[1]}px)` }}>
              <Stage color={segBg(seg)} f={f} uid="b" />
            </AbsoluteFill>
            <div style={{ position: "absolute", left: WC[0] - wipeR, top: WC[1] - wipeR, width: wipeR * 2, height: wipeR * 2, borderRadius: "50%", border: `${(14 * (1 - wipeT)).toFixed(1)}px solid rgba(255,255,255,${(0.85 * (1 - wipeT)).toFixed(3)})` }} />
          </>
        ) : (
          <Stage color={segBg(seg)} f={f} uid="b" />
        )}
      </AbsoluteFill>
      {/* eticheta de sus: ce învățăm */}
      <div style={{ position: "absolute", top: 222, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
        <div style={{ padding: "6px 30px 2px", borderRadius: 999, background: "rgba(255,255,255,0.94)", boxShadow: "0 6px 0 rgba(20,12,50,0.16), 0 14px 26px rgba(20,12,50,0.18)", fontFamily: BALOO, fontWeight: 800, fontSize: 44, lineHeight: 1.25, color: INK, letterSpacing: 1 }}>
          {p.text.header}
        </div>
      </div>
      {dots}
      <AbsoluteFill style={zoomStyle}>
        {animal ? animalEl(animal) : null}
        {!inOutro ? <BigWord key={i} text={it.word} at={t0 + 1} out={end} pulse={pulseAt} y={WY} size={wordSize(it.word)} shift={i * 3} instant={i === 0} /> : null}
        {/* finalul: toate animalele de azi, apoi „Bravo!” */}
        {inOutro ? (
          <div style={{ position: "absolute", left: 120, right: 120, top: 388, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "6px 16px" }}>
            {p.items.map((x, j) => {
              const k = sp(f - outro - 2 - j * 1.2, fps, 9, 200, 0.55);
              return <Img key={j} src={staticFile(x.img)} style={{ width: 158, height: 158, transform: `scale(${k.toFixed(4)}) translateY(${(Math.sin(((f - off) / beat) * Math.PI + j) * 7).toFixed(1)}px)`, filter: "drop-shadow(0 12px 10px rgba(20,12,50,0.28))" }} />;
            })}
          </div>
        ) : null}
        {inOutro ? <BigWord text={p.text.outro} at={outro + 12} out={total + 30} pulse={Math.round(outro + 12 + 2 * beat)} y={1156} size={Math.min(168, wordSize(p.text.outro))} shift={2} /> : null}
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <Blup3D x={bx} y={by} scale={bs} expr={expr} exprStart={exprStart} arms={arms} talk={cheering ? p.cheer : talkIdx >= 0 ? it.voice : null} talkStart={cheering ? cheerAt : voiceAt(i)} hop={hop} look={look} impacts={impacts} id="bw" />
        </svg>
      </AbsoluteFill>
      <Sparkles at={cuts[n - 1] + 4} x={AX} y={AY} color={p.items[n - 1].color} seed={5} n={40} life={44} />
      <Confetti at={outro + 3} seed={13} />
      {/* sunetul */}
      <Audio src={staticFile(p.music.src)} volume={musicVol} />
      {p.items.map((x, j) => (
        <React.Fragment key={j}>
          {j > 0 ? <Sequence from={cuts[j] + 3} layout="none"><Audio src={staticFile("kids/sfx2/plop_01.wav")} volume={0.22} /></Sequence> : null}
          <Sequence from={voiceAt(j)} layout="none"><Audio src={staticFile(x.voice.audio)} /></Sequence>
        </React.Fragment>
      ))}
      <Sequence from={cuts[n - 1] + 3} layout="none"><Audio src={staticFile("sfx/sparkle.wav")} volume={0.45} /></Sequence>
      <Sequence from={outro} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.3} /></Sequence>
      <Sequence from={outro + 2} layout="none"><Audio src={staticFile("kids/sfx2/confirmation_002.wav")} volume={0.5} /></Sequence>
      <Sequence from={outro + 3} layout="none"><Audio src={staticFile("kids/confetti.wav")} volume={0.38} /></Sequence>
      <Sequence from={cheerAt} layout="none"><Audio src={staticFile(p.cheer.audio)} /></Sequence>
    </AbsoluteFill>
  );
};
