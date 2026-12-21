import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BALOO } from "../fonts";
import { SpeechTrack } from "../character/types";
import { Arms, Blup3D, Expr } from "./Blup3D";
import { Pose, VecFigure, VecHead } from "./friends";

// „Cine se ascunde?” — Primele cuvinte cu Blup (v2). Prima versiune (un cuvânt pe secundă) era o enumerare prea
// rapidă pentru un copil mic. Acum fiecare animal e un mic joc cu sens, după cum învață copiii de 1–3 ani
// (docs/KNOWHOW.md): un animal se ascunde după tufiș și își face sunetul („Muuu!”), Blup întreabă „Cine face așa?”,
// pauză (copilul ghicește; se văd urechile), animalul sare din tufiș, Blup spune cuvântul, „Spune cu mine!”,
// pauză (copilul repetă; literele se aprind pe rând), Blup confirmă, bravo, animalul zboară în raftul de sus.
// Ritm calm, aceeași structură la fiecare animal (previzibilă), text minim: copiii înțeleg și fără să citească.
// v3 (vec): animalele sunt prietenii desenați de noi (friends/), nu ilustrații gata făcute; după ce iese din tufiș,
// animalul își face sunetul încă o dată, cu gura, ca să lege copilul sunetul de animal; abia apoi Blup îi spune numele.

export type HideItem = { img: string; vec?: string; word: string; name: SpeechTrack; sound: SpeechTrack; soundText: string; color: string; bg: string };
export type WordsLines = { hook: SpeechTrack; listen: SpeechTrack; ask: SpeechTrack; say: SpeechTrack; turn: SpeechTrack; outro: SpeechTrack };
export type WordsProps = {
  lang: "ro" | "en";
  items: HideItem[];
  music: { src: string; period: number; offset: number };
  lines: WordsLines;
  text: { header: string; outro: string; badge?: string };
};

const FPS = 30;
const AX = 610; // animalul: ascuns, cu urechile la vedere, afară
const A_HIDE = 1205;
const A_PEEK = 1022;
const A_SHOW = 770;
// prietenii desenați (vec): picioarele lor stau mai jos decât marginea ilustrației, deci ascunși și „cu urechile la
// vedere” au alte înălțimi (ascuns: tot corpul în spatele tufișului; la pândă: creștetul și urechile peste frunze)
const A_HIDE_V = 1115;
const A_PEEK_V = 990;
const A_SHOW_V = 790; // puțin mai jos decât ilustrația: cuvântul de deasupra nu le acoperă urechile
const WY_V = 468;
const WSIZE_V = 124;
const AG = 9; // după ce iese, animalul își face sunetul din nou (după aterizare)
const AS = 400;
const BUSH_X = 610;
const BUSH_Y = 1110;
const BX = 215; // Blup, în stânga tufișului
const BY = 1420;
const BS = 0.92;
const WY = 478; // cuvântul
const SHELF_Y = 352; // raftul cu animalele găsite
const SLOT = 66;
const WIPE = 8;
const OUTRO_BG = "#B9A4F0";
const INK = "#241A4E";
const LETTER = ["#FF4458", "#FF9A1F", "#FFC21A", "#2FCB6B", "#2E9BFF", "#8F5CFF", "#FF4FA3"];
// muzica (normalizată la -20 LUFS): sub voce și în pauzele copilului stă jos, ca să se audă copilul
const MUSIC_BED = 0.78;
const MUSIC_UNDER = 0.2;
const P1 = 26; // pauza „cine e?” (copilul ghicește)
const P2 = 36; // pauza „acum tu!” (copilul repetă cuvântul)
// finalul în buclă: celelalte animale sar în tufiș câte unul (HIDE_STEP cadre între ele, JUMP cadre săritura), apoi vin
// PRE cadre în care primul animal sare și el în tufiș și aterizează cu LAND cadre înainte de început (cadrul 0)
const HIDE_STEP = 5;
const JUMP = 14;
const LAND = -2;
const PRE = 24;
const PARTY_Y = 820;

const sec = (t: SpeechTrack) => Math.round(t.duration * FPS);

type Round = { r0: number; sAt: number; aAt: number; susp: number; rv: number; ag: number; nAt: number; cue: SpeechTrack; cAt: number; pause: number; kAt: number; cheer: number; ex: number; end: number };

export const wordsPlan = (p: WordsProps) => {
  const beat = p.music.period * FPS;
  const off = p.music.offset * FPS;
  const hookAt = 3;
  const listenAt = hookAt + sec(p.lines.hook) + 2;
  let t = 0;
  const rs: Round[] = p.items.map((it, i) => {
    const r0 = t;
    const sAt = i === 0 ? listenAt + sec(p.lines.listen) + 3 : r0 + WIPE + 6;
    const aAt = sAt + sec(it.sound) + 3;
    const susp = aAt + sec(p.lines.ask);
    const rv = susp + P1;
    const ag = it.vec ? rv + AG : -1; // sunetul încă o dată, acum cu gura la vedere
    const nAt = it.vec ? ag + sec(it.sound) + 3 : rv + 4;
    const cue = i === 0 ? p.lines.say : p.lines.turn;
    const cAt = nAt + sec(it.name) + 3;
    const pause = cAt + sec(cue);
    const kAt = pause + P2;
    const cheer = kAt + sec(it.name) + 1;
    const ex = cheer + 14;
    const end = ex + 12;
    t = end;
    return { r0, sAt, aAt, susp, rv, ag, nAt, cue, cAt, pause, kAt, cheer, ex, end };
  });
  const outro = t;
  const outroAt = outro + 8;
  // finalul în buclă (ca la cele mai văzute Shorts): după „Bravo!”, animalele sar înapoi în tufiș unul câte unul, iar
  // ultimele PRE cadre sunt chiar cadrele „de dinainte de început”: primul animal sare în tufiș, i se văd urechile, apare
  // semnul întrebării. Când platforma pornește clipul din nou, nu se vede unde s-a terminat. Lungimea totală e un număr
  // întreg de bătăi, ca muzica să reia pe ritm.
  const backLen = 8 + Math.max(0, p.items.length - 2) * HIDE_STEP + JUMP;
  const minTotal = outro + Math.max(60, sec(p.lines.outro) + 12) + backLen + PRE;
  const total = Math.round(Math.ceil(minTotal / beat) * beat);
  const loopAt = total - PRE;
  const back = loopAt - backLen;
  return { beat, off, hookAt, listenAt, rs, outro, outroAt, back, loopAt, total };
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
const ease = (u: number) => (u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2);
const sp = (f: number, fps: number, damping = 11, stiffness = 190, mass = 0.6) => (f < 0 ? 0 : spring({ frame: f, fps, config: { damping, stiffness, mass } }));

// —— fundalul: studio colorat, raze care se rotesc încet, bule de lumină, podea ——
const Stage: React.FC<{ color: string; f: number; uid: string }> = ({ color: base, f, uid }) => {
  const color = vivid(base, 0.28);
  const light = mix(color, "#FFFFFF", 0.62);
  const deep = mix(color, "#2A1F5C", 0.36);
  const R = rnd(7);
  const bokeh = Array.from({ length: 16 }, () => ({ x: R() * 1080, y: R() * 1920, r: 12 + R() * 36, o: 0.08 + R() * 0.15, v: 0.3 + R() * 0.9 }));
  const cy = BUSH_Y - 260;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${BUSH_X}px ${cy}px, ${light} 0%, ${color} 42%, ${deep} 100%)` }} />
      <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id={`wr-${uid}`} cx="0.5" cy="0.5" r="0.5">
            <stop offset="0" stopColor="#fff" stopOpacity="0.9" />
            <stop offset="1" stopColor="#fff" stopOpacity="0" />
          </radialGradient>
          <mask id={`wm-${uid}`}>
            <circle cx={BUSH_X} cy={cy} r={980} fill={`url(#wr-${uid})`} />
          </mask>
          <linearGradient id={`wf-${uid}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#fff" stopOpacity="0" />
            <stop offset="1" stopColor={deep} stopOpacity="0.6" />
          </linearGradient>
        </defs>
        <g mask={`url(#wm-${uid})`} opacity={0.17}>
          <g transform={`translate(${BUSH_X} ${cy}) rotate(${f * 0.25})`}>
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
        <rect x={0} y={1250} width={1080} height={670} fill={`url(#wf-${uid})`} />
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 55% 45%, transparent 60%, rgba(20,12,50,0.26) 100%)" }} />
    </AbsoluteFill>
  );
};

// —— tufișul: ghemotoace de frunze lucioase (în același stil 3D), câteva flori; tremură când „vorbește” animalul ——
const BACK: [number, number, number][] = [[-262, 52, 118], [-138, -48, 150], [36, -88, 166], [196, -44, 152], [300, 58, 116], [-40, 60, 172], [150, 72, 160]];
const FRONT: [number, number, number][] = [[-290, 128, 108], [-170, 76, 140], [-14, 40, 158], [146, 46, 150], [292, 132, 108], [-70, 152, 140], [112, 160, 140]];
const FLOWERS: [number, number, string][] = [[-196, -30, "#FF7AB6"], [70, -150, "#FFD93B"], [238, 8, "#FF7AB6"], [-40, 92, "#FFFFFF"], [196, 150, "#FFD93B"], [-262, 150, "#FFFFFF"]];
const Bush: React.FC<{ s: number; shake: number; f: number; uid: string }> = ({ s, shake, f, uid }) => {
  if (s <= 0.001) return null;
  const jig = (i: number, a: number) => (shake * a * Math.sin(f * 1.3 + i * 1.7)).toFixed(2);
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <defs>
        <radialGradient id={`bb-${uid}`} cx="0.38" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#5FD27A" />
          <stop offset="0.55" stopColor="#2E9E4F" />
          <stop offset="1" stopColor="#17693A" />
        </radialGradient>
        <radialGradient id={`bf-${uid}`} cx="0.36" cy="0.28" r="0.82">
          <stop offset="0" stopColor="#9BEA8E" />
          <stop offset="0.45" stopColor="#4CC46A" />
          <stop offset="1" stopColor="#23854A" />
        </radialGradient>
      </defs>
      <g transform={`translate(${BUSH_X} ${BUSH_Y}) scale(${s.toFixed(4)})`}>
        <ellipse cx={0} cy={214} rx={350} ry={34} fill="rgba(20,12,50,0.26)" />
        <g transform={`rotate(${(shake * 1.6 * Math.sin(f * 0.9)).toFixed(2)} 0 200)`}>
          {BACK.map(([x, y, r], i) => (
            <circle key={`b${i}`} cx={x} cy={y} r={r} fill={`url(#bb-${uid})`} transform={`translate(${jig(i, 7)} ${jig(i + 3, 4)})`} />
          ))}
          {FRONT.map(([x, y, r], i) => (
            <g key={`f${i}`} transform={`translate(${jig(i + 5, 9)} ${jig(i + 8, 5)})`}>
              <circle cx={x} cy={y} r={r} fill={`url(#bf-${uid})`} />
              <ellipse cx={x - r * 0.32} cy={y - r * 0.42} rx={r * 0.3} ry={r * 0.16} fill="#FFFFFF" opacity={0.28} transform={`rotate(-24 ${x - r * 0.32} ${y - r * 0.42})`} />
            </g>
          ))}
          {FLOWERS.map(([x, y, c], i) => (
            <g key={`fl${i}`} transform={`translate(${x} ${y}) rotate(${(i * 37 + shake * 12 * Math.sin(f * 1.1 + i)).toFixed(2)})`}>
              {[0, 1, 2, 3, 4].map((k) => (
                <ellipse key={k} cx={0} cy={-15} rx={11} ry={16} fill={c} transform={`rotate(${k * 72})`} />
              ))}
              <circle cx={0} cy={0} r={10} fill="#FFB020" />
            </g>
          ))}
        </g>
      </g>
    </svg>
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

const wordSize = (w: string, max = 140) => Math.min(max, Math.floor(860 / (Array.from(w).length * 0.7)));

// cuvântul: literele sar pe rând; „bate” când îl spune Blup; în pauza copilului literele se aprind una câte una
const BigWord: React.FC<{ text: string; at: number; out: number; pulses: number[]; y: number; size: number; shift: number; hiFrom?: number; hiTo?: number }> = ({ text, at, out, pulses, y, size, shift, hiFrom = -1, hiTo = -1 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < at || f >= out) return null;
  const gone = clamp01((f - (out - 5)) / 5);
  let beatK = 1;
  for (const pl of pulses) {
    const lp = f - pl;
    if (lp >= 0 && lp < 10) beatK = Math.max(beatK, 1 + 0.09 * Math.sin((lp / 10) * Math.PI));
  }
  const chars = Array.from(text);
  const hi = hiFrom >= 0 && f >= hiFrom && f < hiTo ? Math.floor(((f - hiFrom) / Math.max(1, hiTo - hiFrom)) * chars.length) : -1;
  return (
    <div style={{ position: "absolute", left: 20, right: 20, top: y - size * 0.62, display: "flex", justifyContent: "center", transform: `scale(${(beatK * (1 - 0.25 * gone)).toFixed(4)})`, opacity: 1 - gone }}>
      {chars.map((ch, i) => {
        const k = sp(f - at - i * 1.6, fps, 9, 250, 0.5);
        if (k <= 0) return <span key={i} style={{ visibility: "hidden" }}><Bubble ch={ch} size={size} color={LETTER[(i + shift) % LETTER.length]} /></span>;
        const wob = Math.sin(f * 0.16 + i * 0.9) * 2.5;
        const lit = i === hi ? 1 : 0;
        return (
          <span key={i} style={{ display: "inline-block", margin: `0 ${(size * 0.022).toFixed(1)}px`, transform: `translateY(${((1 - k) * 70 + wob - 16 * lit).toFixed(1)}px) scale(${((0.25 + 0.75 * k) * (1 + 0.2 * lit)).toFixed(4)}) rotate(${((i % 2 ? 1 : -1) * 10 * (1 - k) + (i % 2 ? 1.5 : -1.5)).toFixed(2)}deg)`, filter: lit ? "brightness(1.12) drop-shadow(0 0 18px rgba(255,255,255,0.9))" : undefined }}>
            <Bubble ch={ch} size={size} color={LETTER[(i + shift) % LETTER.length]} />
          </span>
        );
      })}
    </div>
  );
};

const Sparkles: React.FC<{ at: number; x: number; y: number; color: string; seed: number; n?: number; life?: number; leaves?: boolean; frame?: number }> = ({ at, x, y, color, seed, n = 30, life = 36, leaves, frame }) => {
  const cf = useCurrentFrame();
  const f = frame ?? cf;
  const l = f - at;
  if (l < 0 || l > life) return null;
  const R = rnd(seed);
  const cols = leaves ? ["#4CC46A", "#2E9E4F", "#9BEA8E", "#4CC46A", "#FFD93B"] : ["#FFF6C2", "#FFD93B", color, "#FFFFFF", color];
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      {!leaves ? <circle cx={x} cy={y} r={150 + l * 18} fill="none" stroke="#fff" strokeWidth={Math.max(0, 16 - l * 1.2)} opacity={Math.max(0, 1 - l / 13)} /> : null}
      {Array.from({ length: n }).map((_, i) => {
        const a = leaves ? -Math.PI * (0.1 + 0.8 * R()) : R() * Math.PI * 2;
        const v = 9 + R() * 17;
        const px = x + Math.cos(a) * v * l * (1 - l / 90);
        const py = y + Math.sin(a) * v * l * (1 - l / 90) + 0.4 * l * l;
        const w = 10 + R() * 16;
        const op = l > life - 12 ? (life - l) / 12 : 1;
        const rot = R() * 90 + l * 8;
        if (leaves) return <ellipse key={i} cx={0} cy={0} rx={w * 0.9} ry={w * 0.45} fill={cols[i % cols.length]} transform={`translate(${px} ${py}) rotate(${rot})`} opacity={op} />;
        if (i % 3 === 0) return <path key={i} d="M 0 -1 L 0.28 -0.28 L 1 0 L 0.28 0.28 L 0 1 L -0.28 0.28 L -1 0 L -0.28 -0.28 Z" fill={cols[i % 2]} transform={`translate(${px} ${py}) scale(${w}) rotate(${rot})`} opacity={op} />;
        return <circle key={i} cx={px} cy={py} r={w / 2.4} fill={cols[i % cols.length]} opacity={op} />;
      })}
    </svg>
  );
};

const Confetti: React.FC<{ at: number; seed: number; until?: number }> = ({ at, seed, until }) => {
  const f = useCurrentFrame();
  const l = f - at;
  const fade = until === undefined ? 1 : 1 - clamp01((f - (until - 12)) / 12);
  if (l < 0 || fade <= 0) return null;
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
        return <rect key={i} x={x} y={y} width={w} height={w * 0.6} rx={3} fill={cols[i % cols.length]} transform={`rotate(${rot} ${x + w / 2} ${y + w * 0.3})`} opacity={0.95 * fade} />;
      })}
    </svg>
  );
};

export const WordsShow: React.FC<WordsProps> = (p) => {
  const F = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { beat, off, hookAt, listenAt, rs, outro, outroAt, back, loopAt, total } = wordsPlan(p);
  // finalul în buclă: ultimele PRE cadre sunt cadrele „de dinainte de început” (f < 0), deci se poartă exact ca începutul;
  // de la întoarcerea în tufiș încolo, tot ce se mișcă în cerc (raze, frunze, ritm) merge după fv, ca la reluare să nu
  // se vadă nicio săritură
  const f = F >= loopAt ? F - total : F;
  const fv = F >= back ? F - total : F;
  const n = p.items.length;
  const inOutro = f >= outro;
  const hiding = inOutro && f >= back; // animalele se întorc în tufiș
  const ri = inOutro ? n - 1 : Math.max(0, rs.findIndex((r) => f < r.end));
  const R = rs[ri];
  const it = p.items[ri];
  const phase = (((fv - off) / beat) % 1 + 1) % 1;
  const onBeat = Math.abs(Math.sin(phase * Math.PI)); // 0 pe bătaie, 1 între bătăi (salt pe ritm)

  // finalul: animalele găsite dansează pe un rând, apoi sar înapoi în tufiș, ultimul primul; primul animal sare ultimul,
  // în cadrele de dinainte de început, și rămâne cu urechile la vedere (așa începe clipul)
  const slotX = (j: number) => 540 + (j - (n - 1) / 2) * (SLOT + 22);
  const partyS = n > 4 ? 190 : 220;
  const hideStart = (j: number) => back + 4 + (n - 1 - j) * HIDE_STEP;
  const hideLand = (j: number) => hideStart(j) + JUMP;
  const partyFig = (j: number, g: number, gv: number) => {
    const k = sp(g - outro - 4 - j * 3, fps, 9, 190, 0.55);
    const u = ease(clamp01((g - outro) / 14));
    const cx = 540 + (j - (n - 1) / 2) * (n > 4 ? 190 : 232);
    return {
      x: slotX(j) + (cx - slotX(j)) * u,
      y: SHELF_Y + (PARTY_Y - SHELF_Y) * u + Math.sin(((gv - off) / beat) * Math.PI + j) * 9,
      s: partyS * k,
      rot: 4 * Math.sin(gv * 0.12 + j * 1.3),
      walk: 0.6,
      act: 0.4 + 0.3 * Math.sin(gv * 0.2 + j),
    };
  };
  // săritura în tufiș: din locul de pe rând până în spatele tufișului (sau, pentru primul, cu urechile la vedere)
  const jumpTo = (a: ReturnType<typeof partyFig>, u: number, toY: number) => {
    const e = ease(u);
    return { ...a, x: a.x + (AX - a.x) * e, y: a.y + (toY - a.y) * e - 300 * Math.sin(u * Math.PI), s: a.s + (AS - a.s) * e, rot: a.rot * (1 - e) + 12 * Math.sin(u * Math.PI), walk: a.walk * (1 - e), act: a.act * (1 - e) };
  };
  // aterizările în tufiș, în cadrele de dinainte de început (pentru tremuratul tufișului, continuu la reluare)
  const lands = [LAND, ...Array.from({ length: n - 1 }, (_, j) => hideLand(j + 1) - total)];

  // fundalul: fiecare animal are culoarea lui; noua culoare se deschide ca un cerc din tufiș
  const segBg = (s: number) => (s < n ? p.items[s].bg : s === n ? OUTRO_BG : p.items[0].bg);
  const seg = inOutro ? (hiding ? n + 1 : n) : ri;
  const segStart = inOutro ? (hiding ? back : outro) : R.r0;
  const wipeT = seg === 0 ? 1 : clamp01((f - segStart) / WIPE);
  const wipeR = 1500 * (1 - Math.pow(1 - wipeT, 3));
  const WC: [number, number] = inOutro && !hiding ? [540, 820] : [BUSH_X, BUSH_Y - 120];

  // —— tufișul ——
  const bushS = inOutro ? (hiding ? sp(f - back, fps, 10, 190, 0.6) : 1 - ease(clamp01((f - outro) / 10))) : ri === 0 ? 1 : sp(f - R.r0 - 2, fps, 10, 190, 0.6);
  let shake = 0.12;
  if (hiding) {
    shake = 0.5;
    for (let j = 1; j < n; j++) {
      const l = f - hideLand(j);
      if (l >= 0) shake += 1.7 * Math.exp(-l / 7);
    }
  }
  if (!inOutro) {
    if (ri === 0 && f < R.sAt) {
      // la început (cârligul): primul animal tocmai a sărit în tufiș, tufișul se zgâlțâie din primul cadru
      shake = 0.5;
      for (const L of lands) if (f >= L) shake += 1.7 * Math.exp(-(f - L) / 7);
    }
    const sl = f - R.sAt;
    if (sl >= 0 && sl < sec(it.sound) + 3) shake = Math.max(shake, 0.7 + 1.6 * (it.sound.amp[sl] ?? 0));
    if (f >= R.aAt && f < R.susp) shake = Math.max(shake, 0.45); // cineva se mișcă acolo
    if (f >= R.susp && f < R.rv) shake = Math.max(shake, 0.75);
    const rl = f - R.rv;
    if (rl >= 0 && rl < 18) shake += 2.6 * Math.exp(-rl / 4);
  }

  // —— animalul: ascuns, se văd urechile, sare afară, sare de bucurie, zboară în raft ——
  const animal = (() => {
    if (inOutro) return null;
    const bump = (a: number, b: number) => (f < a || f >= b ? 0 : Math.sin(((f - a) / (b - a)) * Math.PI));
    let peek = 0;
    if (ri === 0) peek = Math.max(peek, f < 22 ? 1 : bump(-22, 44)); // coperta: urechile la vedere
    // „Cine face așa?” și pauza în care copilul ghicește: urechile ies (un indiciu) și rămân, mișcându-se (ceva se mișcă
    // tot timpul, dar fără grabă)
    const pk = f >= R.aAt + 4 && f < R.rv ? clamp01((f - (R.aAt + 4)) / 6) : 0;
    peek = Math.max(peek, pk);
    let x = AX;
    const hide = it.vec ? A_HIDE_V : A_HIDE;
    const peekY = it.vec ? A_PEEK_V : A_PEEK;
    const showY = it.vec ? A_SHOW_V : A_SHOW;
    let y = hide + (peekY - hide) * peek;
    let s = AS;
    let sx = 1;
    let sy = 1;
    let rot = pk * 7 * Math.sin(fv * 0.55);
    if (ri === 0 && f < 30) {
      // primul animal: înainte de început sare în tufiș (doar la reluare), apoi urechile se așază cu un mic arc
      const jl = f - (LAND - JUMP);
      if (f < LAND && it.vec) {
        const a = partyFig(0, F, fv);
        const j = jl < 0 ? a : jumpTo(a, jl / JUMP, peekY);
        return { x: j.x, y: j.y, s: j.s, sx: 1, sy: 1, rot: j.rot, show: true, walk: j.walk, act: j.act };
      }
      const l = f - LAND;
      if (l >= 0) {
        const sq = Math.exp(-l / 5) * Math.cos(l * 0.9) * 0.14;
        sx = 1 + sq;
        sy = 1 - sq;
      }
    }
    if (f >= R.rv) {
      const k = sp(f - R.rv, fps, 8, 210, 0.55);
      y = peekY + (showY - peekY) * k;
      const land = f - R.rv - 7;
      const sq = land >= 0 ? Math.exp(-land / 4) * Math.cos(land * 0.9) * 0.12 : 0;
      sx = 1 + sq;
      sy = 1 - sq;
      rot = 6 * Math.sin(f * 0.09);
      for (const [at, h] of [[R.nAt, 26], [R.kAt, 26], [R.cheer, 54]] as [number, number][]) {
        const l = f - at;
        if (l >= 0 && l < 12) y -= h * Math.sin((l / 12) * Math.PI);
      }
      // dansează pe ritmul muzicii (ca la Hey Bear): mai tare în pauza în care copilul repetă cuvântul
      if (f >= R.rv + 12 && f < R.ex) {
        const big = f >= R.cAt && f < R.kAt;
        y -= (big ? 16 : 8) * onBeat;
        const sq = (big ? 0.06 : 0.03) * Math.exp(-phase * 7);
        sx *= 1 + sq;
        sy *= 1 - sq;
        if (big) rot += 4 * Math.sin(((fv - off) / beat) * Math.PI);
      }
      // își face sunetul: „vorbește” cu tot corpul (ca în paradă)
      const al = f - R.ag;
      if (R.ag >= 0 && al >= 0 && al < sec(it.sound)) {
        const a = it.sound.amp[al] ?? 0;
        sy *= 1 + 0.08 * a;
        sx *= 1 - 0.03 * a;
        rot += 4 * Math.sin(al * 0.9) * a;
      }
    }
    if (f >= R.ex) {
      const u = ease(clamp01((f - R.ex) / (R.end - R.ex)));
      const tx = slotX(ri);
      x = AX + (tx - AX) * u;
      y = showY + (SHELF_Y - showY) * u - 160 * Math.sin(u * Math.PI);
      s = AS + (SLOT - AS) * u;
      rot = 0;
    }
    const hidden = f < R.rv && peek < 0.01 && bushS < 0.97;
    return { x, y, s, sx, sy, rot, show: f < R.end && !hidden, walk: 0, act: 0 };
  })();

  const aPose: Pose = { f, walk: animal?.walk ?? 0, talk: 0, act: animal?.act ?? 0, look: [0, 0.1], seed: ri + 1, id: `wa${ri}` };
  if (!inOutro && it.vec) {
    const sd = sec(it.sound);
    const hl = f - R.sAt; // din tufiș (nu se vede, dar gura merge)
    if (hl >= 0 && hl < sd) aPose.talk = it.sound.amp[hl] ?? 0;
    const al = f - R.ag;
    if (al >= -4) aPose.act = clamp01((al + 4) / 6) * (1 - clamp01((al - sd) / 10));
    if (al >= 0 && al < sd) {
      aPose.talk = it.sound.amp[al] ?? 0;
      aPose.look = [0, 0.05]; // îi spune copilului
    } else if (f >= R.nAt && f < R.cAt) aPose.look = [-0.6, 0.4]; // se uită la Blup, care îi spune numele
    else if (f >= R.cheer && f < R.ex) aPose.look = [0.12 * Math.sin(f * 0.15), -0.05];
    if (f >= R.ex) aPose.look = [Math.max(-0.8, Math.min(0.8, (slotX(ri) - AX) / 300)), -0.7]; // zboară în raft
  }

  // —— Blup: vorbește copilului, ascultă tufișul, se miră, numește animalul, îl lasă pe copil să spună ——
  const blupAt = (g: number): { expr: Expr; arms: Arms } => {
    if (g >= back) return { expr: "excited", arms: "wave" }; // „Hai iar!”: ca la început
    if (g >= outro) return { expr: g - outro < 10 ? "wow" : "excited", arms: "cheer" };
    const Rg = rs[Math.max(0, rs.findIndex((r) => g < r.end))];
    if (Rg === rs[0] && g < Rg.sAt) return { expr: "excited", arms: "wave" };
    if (g < Rg.sAt) return { expr: "happy", arms: "down" };
    if (g < Rg.aAt) return { expr: "curious", arms: g >= Rg.sAt - 4 ? "listen" : "down" }; // mâna la ureche: ascultă sunetul
    if (g < Rg.susp) return { expr: "curious", arms: "shrug" };
    if (g < Rg.rv) return { expr: "curious", arms: "listen" }; // „Tu știi?”: așteaptă răspunsul copilului
    if (g < Rg.rv + 9) return { expr: "wow", arms: "cheer" };
    if (g < Rg.cAt) return { expr: "excited", arms: "point" };
    if (g < Rg.pause) return { expr: "happy", arms: "wave" };
    if (g < Rg.kAt) return { expr: "curious", arms: "listen" };
    if (g < Rg.ex) return { expr: g < Rg.cheer ? "excited" : "laugh", arms: "cheer" };
    return { expr: "happy", arms: "down" };
  };
  const st = blupAt(f);
  let exprStart = f;
  for (let g = f - 1; g >= f - 40 && g >= back - total; g--) {
    if (blupAt(g).expr !== st.expr) break;
    exprStart = g;
  }
  const exprStartV = F >= back && F < loopAt ? exprStart - total : exprStart; // în cadrele lui fv
  // vocea lui Blup (gura) — sunetul animalului vine din tufiș, nu din gura lui Blup
  const voices: [number, SpeechTrack][] = [[hookAt, p.lines.hook], [listenAt, p.lines.listen]];
  rs.forEach((r, i) => {
    voices.push([r.aAt, p.lines.ask], [r.nAt, p.items[i].name], [r.cAt, r.cue], [r.kAt, p.items[i].name]);
  });
  voices.push([outroAt, p.lines.outro]);
  const talking = [...voices].sort((a, b) => b[0] - a[0]).find(([s0, t]) => f >= s0 && f < s0 + t.duration * fps);
  // muzica: jos sub voce, sub sunetul animalului și în pauzele în care copilul răspunde
  const quiet: [number, number][] = voices.map(([s0, t]) => [s0, s0 + t.duration * fps] as [number, number]);
  rs.forEach((r, i) => quiet.push([r.sAt, r.sAt + p.items[i].sound.duration * fps], [r.susp, r.rv], [r.pause, r.kAt]));
  rs.forEach((r, i) => (r.ag >= 0 ? quiet.push([r.ag, r.ag + p.items[i].sound.duration * fps]) : null));
  const duck = (g: number) => {
    let d = 99;
    for (const [a, b] of quiet) {
      if (g >= a - 2 && g <= b + 2) return MUSIC_UNDER;
      d = Math.min(d, g < a ? a - g : g - b);
    }
      // la final muzica nu se stinge (liniștea spune „s-a terminat”): coboară doar la nivelul de la început, sub voce,
    // iar clipul durează un număr întreg de bătăi, deci la reluare ritmul continuă
    const endK = interpolate(g, [total - 14, total - 2], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return MUSIC_UNDER + (MUSIC_BED - MUSIC_UNDER) * clamp01((d - 2) / 8) * endK;
  };

  const back01 = hiding ? clamp01((f - back) / 14) : 0;
  const ou = inOutro ? clamp01((f - outro) / 12) * (1 - back01) : 0;
  const oe = ease(ou);
  const bx = BX + (540 - BX) * oe;
  const by = BY + (1440 - BY) * oe;
  const bs = BS + (1.0 - BS) * oe;
  let hop = 7 * Math.abs(Math.sin(phase * Math.PI));
  if (!inOutro) {
    const cl = f - R.cheer;
    if (cl >= 0 && cl < 26) hop = 46 * Math.abs(Math.sin((cl / 13) * Math.PI)) * Math.exp(-cl / 20);
    const rl = f - R.rv;
    if (rl >= 0 && rl < 10) hop = Math.max(hop, 30 * Math.sin((rl / 10) * Math.PI));
  } else if (hiding) hop = (back01 < 1 ? 60 * Math.sin(back01 * Math.PI) : 0) + (7 + 23 * (1 - back01)) * onBeat;
  else hop = (f - outro < 12 ? 80 * Math.sin(ou * Math.PI) : 0) + 30 * onBeat;
  const eye: [number, number] = [bx, by - 44 * bs];
  const lookAt = (x: number, y: number): [number, number] => {
    const dx = x - eye[0];
    const dy = y - eye[1];
    const L = Math.hypot(dx, dy) || 1;
    return [dx / L, dy / L];
  };
  const toViewer: [number, number] = [0.06, -0.08];
  let look: [number, number] = lookAt(AX, A_SHOW);
  if (hiding) look = toViewer;
  else if (inOutro) look = [0.15 * Math.sin(f * 0.1), -0.22];
  else if (ri === 0 && f < listenAt) look = toViewer;
  else if (f >= R.aAt && f < R.rv) look = toViewer; // întreabă copilul și așteaptă răspunsul
  else if (f >= R.sAt - 10 && f < R.rv) look = lookAt(BUSH_X, BUSH_Y - 170);
  else if (f >= R.cAt && f < R.kAt) look = toViewer;
  const impacts = rs.map((r) => r.rv + 2).concat(rs.map((r) => r.cheer + 2), [outro + 10]);

  // —— raftul de sus: câte un loc pentru fiecare animal; se umple când animalul ajunge acolo ——
  const shelf = (
    <div style={{ position: "absolute", top: SHELF_Y - SLOT / 2, left: 0, right: 0, height: SLOT, opacity: hiding ? clamp01((f - back - 8) / 10) : inOutro ? 1 - clamp01((f - outro) / 8) : 1 }}>
      {p.items.map((x, j) => {
        const arrived = rs[j].end;
        const filled = inOutro ? !hiding : f >= arrived;
        const k = filled ? (inOutro ? 1 : sp(f - arrived, fps, 8, 230, 0.5)) : 0;
        const cur = (hiding ? j === 0 : !inOutro && j === ri) && !filled;
        return (
          <div key={j} style={{ position: "absolute", left: slotX(j) - SLOT / 2, top: 0, width: SLOT, height: SLOT, borderRadius: 22, background: filled ? "rgba(255,255,255,0.92)" : "rgba(255,255,255,0.34)", border: `4px solid ${cur ? "#FFD93B" : "rgba(255,255,255,0.85)"}`, boxShadow: "0 5px 0 rgba(20,12,50,0.18)", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${cur ? 1.08 + 0.04 * Math.sin(fv * 0.2) : 1})` }}>
            {filled && x.vec ? (
              <div style={{ position: "relative", width: SLOT - 8, height: SLOT - 8, borderRadius: 16, overflow: "hidden", transform: `scale(${k.toFixed(4)})` }}>
                <VecHead vec={x.vec} pose={{ f: f + j * 7, walk: 0, talk: 0, act: 0, look: [0, 0.1], seed: j + 5, id: `wh${j}` }} />
              </div>
            ) : filled ? (
              <Img src={staticFile(x.img)} style={{ width: SLOT - 10, height: SLOT - 10, transform: `scale(${k.toFixed(4)})` }} />
            ) : (
              <span style={{ fontFamily: BALOO, fontWeight: 800, fontSize: 40, color: "#FFFFFF", lineHeight: 1, WebkitTextStroke: `5px ${INK}`, paintOrder: "stroke fill" }}>?</span>
            )}
          </div>
        );
      })}
    </div>
  );

  // —— bula cu sunetul animalului (iese din tufiș) și semnul întrebării ——
  const bubbleIn = !inOutro ? sp(f - (R.sAt - 2), fps, 9, 230, 0.5) * (1 - clamp01((f - (R.aAt - 1)) / 5)) : 0;
  const amp = !inOutro ? it.sound.amp[f - R.sAt] ?? 0 : 0;
  const soundLen = Array.from(it.soundText).length;
  const soundSize = Math.min(70, Math.floor(560 / (Math.min(soundLen, 12) * 0.62)));
  const qIn = !inOutro ? (ri === 0 && f < R.sAt ? sp(f + 20, fps, 9, 200, 0.5) * (1 - clamp01((f - (R.sAt - 6)) / 6)) : sp(f - R.aAt, fps, 9, 220, 0.5) * (1 - clamp01((f - (R.rv - 2)) / 4))) : 0;

  const kickL = f - segStart;
  const zoom = seg > 0 && kickL >= 0 && kickL < 14 ? 1 + 0.025 * Math.exp(-kickL / 4.5) : 1;
  const zoomStyle: React.CSSProperties = { transform: `scale(${zoom.toFixed(4)})`, transformOrigin: `${WC[0]}px ${WC[1]}px` };

  const animalImg = (a: NonNullable<typeof animal>) =>
    it.vec ? (
      <VecFigure vec={it.vec} x={a.x} y={a.y + a.s * 0.55} h={a.s * 1.2} rot={a.rot} sx={a.sx} sy={a.sy} shadow={0} pose={aPose} />
    ) : (
    <div style={{ position: "absolute", left: a.x - a.s / 2, top: a.y - a.s / 2, width: a.s, height: a.s, transform: `rotate(${a.rot.toFixed(2)}deg) scale(${a.sx.toFixed(4)}, ${a.sy.toFixed(4)})`, transformOrigin: "50% 90%" }}>
      <Img src={staticFile(it.img)} style={{ width: "100%", height: "100%", filter: "drop-shadow(0 18px 16px rgba(20,12,50,0.3))" }} />
    </div>
  );
  const flying = animal && f >= R.ex;

  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={zoomStyle}>
        {wipeT < 1 ? (
          <>
            <Stage color={segBg(seg - 1)} f={f} uid="a" />
            <AbsoluteFill style={{ clipPath: `circle(${wipeR.toFixed(1)}px at ${WC[0]}px ${WC[1]}px)` }}>
              <Stage color={segBg(seg)} f={fv} uid="b" />
            </AbsoluteFill>
            <div style={{ position: "absolute", left: WC[0] - wipeR, top: WC[1] - wipeR, width: wipeR * 2, height: wipeR * 2, borderRadius: "50%", border: `${(14 * (1 - wipeT)).toFixed(1)}px solid rgba(255,255,255,${(0.85 * (1 - wipeT)).toFixed(3)})` }} />
          </>
        ) : (
          <Stage color={segBg(seg)} f={fv} uid="b" />
        )}
      </AbsoluteFill>
      {/* eticheta de sus: jocul + episodul */}
      <div style={{ position: "absolute", top: 246, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
        <div style={{ position: "relative", padding: "6px 30px 2px", borderRadius: 999, background: "rgba(255,255,255,0.94)", boxShadow: "0 6px 0 rgba(20,12,50,0.16), 0 14px 26px rgba(20,12,50,0.18)", fontFamily: BALOO, fontWeight: 800, fontSize: 44, lineHeight: 1.25, color: INK, letterSpacing: 1 }}>
          {p.text.header}
          {p.text.badge ? (
            <div style={{ position: "absolute", right: -80, top: -22, width: 94, height: 94, borderRadius: "50%", background: "radial-gradient(circle at 35% 30%, #FFF3A6, #FFD93B 55%, #F2B705)", border: "5px solid #FFFFFF", boxShadow: "0 5px 0 rgba(20,12,50,0.2)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", transform: "rotate(10deg)", color: INK, letterSpacing: 0 }}>
              <span style={{ fontSize: 20, lineHeight: 1 }}>EP</span>
              <span style={{ fontSize: p.text.badge.length > 2 ? 32 : 42, lineHeight: 0.92 }}>{p.text.badge}</span>
            </div>
          ) : null}
        </div>
      </div>
      {shelf}
      <AbsoluteFill style={zoomStyle}>
        {animal && animal.show && !flying ? animalImg(animal) : null}
        {/* finalul: toate animalele găsite dansează, „Bravo!”, apoi sar înapoi în tufiș (ultimul primul) */}
        {inOutro && p.items.every((x) => x.vec) ? (
          <AbsoluteFill style={{ filter: "drop-shadow(0 14px 12px rgba(20,12,50,0.28))" }}>
            {p.items.map((x, j) => {
              let a = partyFig(j, f, fv);
              if (hiding && j > 0) {
                if (f >= hideLand(j)) return null;
                if (f >= hideStart(j)) a = jumpTo(a, (f - hideStart(j)) / JUMP, A_HIDE_V);
              }
              if (a.s < 2) return null;
              return <VecFigure key={j} vec={x.vec as string} x={a.x} y={a.y + a.s * 0.55} h={a.s * 1.2} rot={a.rot} shadow={0} pose={{ f: fv + j * 11, walk: a.walk, talk: 0, act: a.act, look: [0, 0.12], seed: j + 1, id: `wo${j}` }} />;
            })}
          </AbsoluteFill>
        ) : null}
        {!inOutro || bushS > 0 ? <Bush s={bushS} shake={!inOutro || hiding ? shake : 0} f={fv} uid="t" /> : null}
        {hiding ? p.items.map((_, j) => (j > 0 ? <Sparkles key={`hl${j}`} at={hideLand(j)} x={BUSH_X} y={BUSH_Y - 200} color="#4CC46A" seed={40 + j} n={12} life={26} leaves /> : null)) : null}
        {!inOutro && ri === 0 && f < 30 ? <Sparkles at={LAND} frame={f} x={BUSH_X} y={BUSH_Y - 200} color="#4CC46A" seed={40} n={14} life={26} leaves /> : null}
        {!inOutro && f >= R.rv ? <Sparkles at={R.rv} x={BUSH_X} y={BUSH_Y - 200} color="#4CC46A" seed={ri + 21} n={18} life={30} leaves /> : null}
        {/* bula cu sunetul, din partea dreaptă a tufișului */}
        {bubbleIn > 0.01 ? (
          <div style={{ position: "absolute", left: 600, top: 640, width: 450, display: "flex", justifyContent: "center", transform: `scale(${(bubbleIn * (1 + 0.08 * amp)).toFixed(4)}) rotate(${(4 * Math.sin(f * 0.6) * amp).toFixed(2)}deg)`, transformOrigin: "30% 100%" }}>
            <div style={{ position: "relative", padding: "14px 34px 8px", borderRadius: 60, background: "#FFFFFF", boxShadow: "0 8px 0 rgba(20,12,50,0.18), 0 18px 30px rgba(20,12,50,0.22)", fontFamily: BALOO, fontWeight: 800, fontSize: soundSize, lineHeight: 1.12, color: INK, textAlign: "center", maxWidth: 440 }}>
              {it.soundText}
              <svg viewBox="0 0 60 50" style={{ position: "absolute", left: 40, bottom: -40, width: 60, height: 50 }}>
                <path d="M 6 0 L 46 0 L 4 48 Z" fill="#FFFFFF" />
              </svg>
            </div>
          </div>
        ) : null}
        {qIn > 0.01 ? (
          <div style={{ position: "absolute", left: BUSH_X - 110, top: 610 - 18 * Math.abs(Math.sin(phase * Math.PI)), width: 220, display: "flex", justifyContent: "center", transform: `scale(${qIn.toFixed(4)}) rotate(${(8 * Math.sin(fv * 0.15)).toFixed(2)}deg)` }}>
            <span style={{ fontFamily: BALOO, fontWeight: 800, fontSize: 210, lineHeight: 1, color: "#FFFFFF", WebkitTextStroke: `30px ${INK}`, paintOrder: "stroke fill", textShadow: "0 14px 0 rgba(20,12,50,0.25)" }}>?</span>
          </div>
        ) : null}
        {!inOutro ? (
          <BigWord key={ri} text={it.word} at={R.nAt - 2} out={R.ex + 6} pulses={[R.nAt, R.kAt]} y={it.vec ? WY_V : WY} size={Math.min(it.vec ? WSIZE_V : 140, wordSize(it.word))} shift={ri * 3} hiFrom={R.pause} hiTo={R.kAt} />
        ) : null}
        {inOutro && !p.items.every((x) => x.vec)
          ? p.items.map((x, j) => {
              const k = sp(f - outro - 4 - j * 3, fps, 9, 190, 0.55);
              const u = ease(clamp01((f - outro) / 14));
              const cx = 540 + (j - (n - 1) / 2) * (n > 4 ? 190 : 232);
              const xx = slotX(j) + (cx - slotX(j)) * u;
              const yy = SHELF_Y + (820 - SHELF_Y) * u + Math.sin(((f - off) / beat) * Math.PI + j) * 9;
              const s = SLOT + ((n > 4 ? 190 : 220) - SLOT) * k;
              return <Img key={j} src={staticFile(x.img)} style={{ position: "absolute", left: xx - s / 2, top: yy - s / 2, width: s, height: s, filter: "drop-shadow(0 14px 12px rgba(20,12,50,0.28))" }} />;
            })
          : null}
        {inOutro ? <BigWord text={p.text.outro} at={outro + 12} out={back + 6} pulses={[outroAt + 10, Math.round(outroAt + 10 + 2 * beat)]} y={560} size={wordSize(p.text.outro, 170)} shift={2} /> : null}
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <Blup3D x={bx} y={by} scale={bs} expr={st.expr} exprStart={exprStartV} arms={st.arms} talk={talking ? talking[1] : null} talkStart={talking ? talking[0] : 0} hop={hop} look={look} impacts={impacts} frame={fv} id="bw" />
        </svg>
        {/* „acum tu!”: unde de sunet lângă mâna ridicată a lui Blup */}
        {!inOutro && f >= R.pause && f < R.kAt ? (
          <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
            {[0, 1, 2].map((k) => {
              const l = ((f - R.pause) / 14 + k / 3) % 1;
              const d = `M ${bx + 158 + 44 * l} ${by - 262 - 46 * l} q ${36 + 30 * l} ${52 + 26 * l} 0 ${104 + 52 * l}`;
              return (
                <g key={k} opacity={(1 - l) * 0.95}>
                  <path d={d} stroke={INK} strokeWidth={20} strokeLinecap="round" fill="none" opacity={0.85} />
                  <path d={d} stroke="#FFFFFF" strokeWidth={11} strokeLinecap="round" fill="none" />
                </g>
              );
            })}
          </svg>
        ) : null}
        {flying && animal ? animalImg(animal) : null}
      </AbsoluteFill>
      {rs.map((r, i) => (
        <React.Fragment key={i}>
          <Sparkles at={r.rv + 1} x={AX} y={A_SHOW} color={p.items[i].color} seed={i + 3} n={26} life={30} />
          <Sparkles at={r.cheer} x={AX} y={A_SHOW - 40} color={p.items[i].color} seed={i + 11} n={34} life={36} />
        </React.Fragment>
      ))}
      <Confetti at={outro + 3} seed={13} until={back + 12} />
      {/* sunetul */}
      <Audio src={staticFile(p.music.src)} volume={duck} />
      {rs.map((r, i) => (
        <React.Fragment key={i}>
          {i > 0 ? <Sequence from={r.r0} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.3} /></Sequence> : null}
          {i > 0 ? <Sequence from={r.r0 + 4} layout="none"><Audio src={staticFile("kids/sfx2/plop_01.wav")} volume={0.45} /></Sequence> : null}
          <Sequence from={r.aAt} layout="none"><Audio src={staticFile("kids/sfx2/question_001.wav")} volume={0.32} /></Sequence>
          {[0, 1, 2].map((k) => (
            <Sequence key={k} from={r.susp + Math.round((P1 * k) / 3)} layout="none"><Audio src={staticFile("kids/sfx2/tick_002.wav")} volume={0.4} /></Sequence>
          ))}
          <Sequence from={r.rv} layout="none"><Audio src={staticFile("sfx/pop.wav")} volume={0.5} /></Sequence>
          <Sequence from={r.rv + 1} layout="none"><Audio src={staticFile("kids/sfx2/confirmation_004.wav")} volume={0.5} /></Sequence>
          <Sequence from={r.rv + 3} layout="none"><Audio src={staticFile("sfx/sparkle.wav")} volume={0.3} /></Sequence>
          <Sequence from={r.cheer} layout="none"><Audio src={staticFile("kids/sfx2/confirmation_002.wav")} volume={0.45} /></Sequence>
          <Sequence from={r.cheer + 2} layout="none"><Audio src={staticFile("kids/sfx2/glass_002.wav")} volume={0.35} /></Sequence>
          <Sequence from={r.ex} layout="none"><Audio src={staticFile("sfx/swoosh_in.wav")} volume={0.3} /></Sequence>
          <Sequence from={r.end - 1} layout="none"><Audio src={staticFile("kids/sfx2/plop_02.wav")} volume={0.4} /></Sequence>
          <Sequence from={r.sAt} layout="none"><Audio src={staticFile(p.items[i].sound.audio)} /></Sequence>
          {r.ag >= 0 ? <Sequence from={r.ag} layout="none"><Audio src={staticFile(p.items[i].sound.audio)} /></Sequence> : null}
        </React.Fragment>
      ))}
      <Sequence from={0} layout="none"><Audio src={staticFile("kids/rustle.wav")} volume={0.5} /></Sequence>
      {rs.map((r, i) => (
        <Sequence key={`ru${i}`} from={r.rv} layout="none"><Audio src={staticFile("kids/rustle.wav")} volume={0.42} /></Sequence>
      ))}
      {p.items.map((_, j) => {
        const st0 = j > 0 ? hideStart(j) : total + LAND - JUMP;
        const ld = j > 0 ? hideLand(j) : total + LAND - 2;
        return (
          <React.Fragment key={`hd${j}`}>
            <Sequence from={st0} layout="none"><Audio src={staticFile("kids/sfx2/spring_03.wav")} volume={0.3} /></Sequence>
            <Sequence from={ld} layout="none"><Audio src={staticFile("kids/rustle.wav")} volume={0.45} /></Sequence>
            <Sequence from={ld} layout="none"><Audio src={staticFile("kids/sfx2/plop_01.wav")} volume={0.3} /></Sequence>
          </React.Fragment>
        );
      })}
      <Sequence from={total - 20} layout="none"><Audio src={staticFile("kids/sfx2/question_003.wav")} volume={0.3} /></Sequence>
      <Sequence from={outro} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.3} /></Sequence>
      <Sequence from={outro + 2} layout="none"><Audio src={staticFile("kids/sfx2/confirmation_002.wav")} volume={0.5} /></Sequence>
      <Sequence from={outro + 3} layout="none"><Audio src={staticFile("kids/confetti.wav")} volume={0.38} /></Sequence>
      <Sequence from={outro + 10} layout="none"><Audio src={staticFile("kids/sfx2/bell_02.wav")} volume={0.3} /></Sequence>
      {voices.map(([s0, t], i) => (
        <Sequence key={`v${i}`} from={s0} layout="none"><Audio src={staticFile(t.audio)} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
