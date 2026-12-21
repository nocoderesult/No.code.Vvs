import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BALOO } from "../fonts";
import { SpeechTrack } from "../character/types";
import { Arms, Blup3D, Expr } from "./Blup3D";
import { Pose, VecFit } from "./friends";

// „Alege umbra” cu Blup (v4). Formatul copiat după cel mai mare outlier din cercetare („Alege Silueta”, 124 mil.,
// de 939× peste media canalului): obiectul colorat + trei umbre, iar copilul caută umbra potrivită.
// Ce adăugăm noi: Blup e jucătorul. Ține obiectul deasupra capului, se gândește, îl aruncă spre o umbră, uneori
// greșește (nu se potrivește, „bonk”, X roșu, „Ups!”) — copilul strigă „NU!” —, apoi îl pune în umbra bună:
// clic perfect, sclipiri, numele obiectului și sunetul lui. Evenimentele importante cad pe bătăile muzicii.
// Stil unitar: ilustrații 3D lucioase, Blup din jeleu lucios, cartonașe albe cu volum, fundal pastel de studio.
// v5 (vec): obiectele sunt prietenii desenați de noi (friends/), nu ilustrații gata făcute; umbrele sunt siluetele
// lor exacte (VecFit cu sil), iar prietenul își mișcă gura când își face sunetul în cartonaș.

export type MatchItem = {
  img: string;
  vec?: string; // prietenul desenat (friends/), în locul ilustrației
  decoyVecs?: string[]; // umbrele-momeală, tot prieteni desenați
  word: string;
  name: SpeechTrack;
  sound?: SpeechTrack | null;
  sfx?: string | null;
  color: string;
  bg: string;
  decoys: string[];
  slot: number;
  tries: number[];
};
export type MatchLines = { hook: SpeechTrack; last: SpeechTrack; outro: SpeechTrack; go: SpeechTrack[]; nope: SpeechTrack[] };
export type MatchProps = {
  lang: "ro" | "en";
  items: MatchItem[];
  music: { src: string; period: number; offset: number };
  lines: MatchLines;
  // badge = numărul episodului din serie; tease = „NEXT TIME...” (doar cu teaser)
  text: { title: string; outro: string; badge?: string; tease?: string };
  // teaserul de la final: silueta obiectului cu care începe episodul următor + „Data viitoare… a cui e umbra asta?”
  tease?: { img: string; vec?: string; line: SpeechTrack } | null;
};

const FPS = 30;
const CX = [222, 540, 858];
const CY = 548;
const CARD = 292;
const SIL = 226;
const HOLD: [number, number] = [540, 962];
const HOLD_S = 300;
const BX = 540;
const BY = 1302;
const BS = 1.05;
const FL = 10; // zborul spre cartonaș
const BACK = 9; // întoarcerea la Blup
// muzica (normalizată la -20 LUFS): între replici ~8 dB sub voce, sub voce ~18 dB sub ea (voce clară, ritm viu)
const MUSIC_BED = 0.85;
const MUSIC_UNDER = 0.26;
const OUTRO_BG = "#B9A4F0";
const WIPE = 10; // cadre pentru tranziția-cerc dintre runde
const WIPE_C = [540, 760]; // centrul cercului: între cartonașe și Blup
const INK = "#241A4E";

type Try = { slot: number; ok: boolean; t0: number; hit: number; back: number; catchF: number };
type Round = {
  r0: number;
  enter: number;
  intro: SpeechTrack | null;
  introAt: number;
  think0: number;
  think1: number;
  go: SpeechTrack;
  goAt: number;
  tries: Try[];
  nope: { at: number; t: SpeechTrack }[];
  win: number;
  nameAt: number;
  sfxAt: number;
  end: number;
};

const sec = (t: SpeechTrack) => Math.round(t.duration * FPS);

export const plan = (p: MatchProps) => {
  const per = p.music.period * FPS;
  const off = p.music.offset * FPS;
  const nextBeat = (f: number) => Math.round(off + Math.ceil((f - off) / per - 1e-6) * per);
  const n = p.items.length;
  let t = 0;
  const rs: Round[] = p.items.map((it, i) => {
    const r0 = t;
    const enter = i === 0 ? -22 : r0;
    const intro = i === 0 ? p.lines.hook : i === n - 1 ? p.lines.last : null;
    const introAt = i === 0 ? 3 : r0 + 6;
    const think0 = intro ? introAt + sec(intro) - 2 : r0 + 14;
    const think1 = think0 + (i === 0 ? 22 : 20);
    const go = p.lines.go[i % p.lines.go.length];
    const goAt = think1 - 4;
    let ready = goAt + Math.max(6, sec(go) - 16);
    const tries: Try[] = [];
    const nope: { at: number; t: SpeechTrack }[] = [];
    [...it.tries, it.slot].forEach((s, j) => {
      const ok = s === it.slot;
      const hit = nextBeat(ready + FL);
      const t0 = hit - FL;
      if (ok) {
        tries.push({ slot: s, ok, t0, hit, back: -1, catchF: -1 });
        return;
      }
      const nt = p.lines.nope[(i + j) % p.lines.nope.length];
      nope.push({ at: hit + 5, t: nt });
      const back = hit + Math.max(14, sec(nt) - 6);
      const catchF = back + BACK;
      tries.push({ slot: s, ok, t0, hit, back, catchF });
      ready = catchF + 2;
    });
    const win = tries[tries.length - 1].hit;
    const nameAt = win + 4;
    const sfxAt = nameAt + sec(it.name) - 5;
    const end = Math.max(it.sound ? sfxAt + sec(it.sound) - 2 : nameAt + sec(it.name) + (it.sfx ? 24 : 6), win + 40);
    t = end;
    return { r0, enter, intro, introAt, think0, think1, go, goAt, tries, nope, win, nameAt, sfxAt, end };
  });
  const outro = t;
  const teaseAt = p.tease ? outro + Math.max(56, sec(p.lines.outro) + 24) : -1;
  const total = p.tease ? teaseAt + 8 + sec(p.tease.line) + 44 : outro + Math.max(96, sec(p.lines.outro) + 40);
  return { rs, outro, teaseAt, total, beat: per, off };
};
// mărimea titlului: cât încape pe lățimea ecranului (titlurile lungi ale cârligelor, ex. „GĂSEȘTE TOATE CELE 5!”)
const titleSize = (t: string, max = 92) => Math.min(max, Math.floor(1000 / Math.max(1, Array.from(t).reduce((a, ch) => a + (ch === " " ? 0.3 : ch === "." ? 0.3 : 0.64), 0))));
export const matchTimeline = (p: MatchProps) => ({ total: plan(p).total });

// —— utilitare ——
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mix = (a: string, b: string, k: number) => {
  const A = hex(a);
  const B = hex(b);
  return `#${A.map((x, i) => Math.round(x + (B[i] - x) * k).toString(16).padStart(2, "0")).join("")}`;
};
// culoare mai saturată (HSL), pentru fundaluri vii dar nu țipătoare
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
const ease = (u: number) => (u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2);
const bez = (a: [number, number], c: [number, number], b: [number, number], u: number): [number, number] => [
  (1 - u) * (1 - u) * a[0] + 2 * u * (1 - u) * c[0] + u * u * b[0],
  (1 - u) * (1 - u) * a[1] + 2 * u * (1 - u) * c[1] + u * u * b[1],
];
const rnd = (seed: number) => {
  let s = (seed * 9301 + 49297) % 233280;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
};
const sp = (f: number, fps: number, damping = 11, stiffness = 190, mass = 0.6) => (f < 0 ? 0 : spring({ frame: f, fps, config: { damping, stiffness, mass } }));

// —— fundalul de studio ——
const Stage: React.FC<{ color: string; f: number; uid?: string }> = ({ color: base, f, uid = "s" }) => {
  const color = vivid(base, 0.28);
  const light = mix(color, "#FFFFFF", 0.58);
  const deep = mix(color, "#2A1F5C", 0.34);
  const R = rnd(5);
  const bokeh = Array.from({ length: 18 }, () => ({ x: R() * 1080, y: R() * 1920, r: 12 + R() * 38, o: 0.08 + R() * 0.16, v: 0.3 + R() * 0.9 }));
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 44%, ${light} 0%, ${color} 46%, ${deep} 100%)` }} />
      <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <defs>
          <radialGradient id={`stg-ray-${uid}`} cx="0.5" cy="0.5" r="0.5">
            <stop offset="0" stopColor="#fff" stopOpacity="0.9" />
            <stop offset="1" stopColor="#fff" stopOpacity="0" />
          </radialGradient>
          <mask id={`stg-mask-${uid}`}>
            <circle cx={540} cy={800} r={900} fill={`url(#stg-ray-${uid})`} />
          </mask>
          <linearGradient id={`stg-floor-${uid}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#fff" stopOpacity="0" />
            <stop offset="1" stopColor={deep} stopOpacity="0.55" />
          </linearGradient>
          <linearGradient id={`stg-pod-${uid}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#FFFFFF" />
            <stop offset="1" stopColor={mix(color, "#FFFFFF", 0.55)} />
          </linearGradient>
          <linearGradient id={`stg-podside-${uid}`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={mix(color, "#2A1F5C", 0.15)} />
            <stop offset="1" stopColor={mix(color, "#2A1F5C", 0.45)} />
          </linearGradient>
        </defs>
        <g mask={`url(#stg-mask-${uid})`} opacity={0.16}>
          <g transform={`translate(540 800) rotate(${f * 0.22})`}>
            {Array.from({ length: 20 }).map((_, i) => {
              const a0 = (i / 20) * Math.PI * 2;
              const a1 = a0 + Math.PI / 20;
              return <path key={i} d={`M 0 0 L ${Math.cos(a0) * 1400} ${Math.sin(a0) * 1400} L ${Math.cos(a1) * 1400} ${Math.sin(a1) * 1400} Z`} fill="#fff" />;
            })}
          </g>
        </g>
        {bokeh.map((b, i) => {
          const y = ((b.y - f * b.v) % 2000 + 2000) % 2000 - 40;
          return <circle key={i} cx={b.x + 18 * Math.sin(f * 0.02 + i)} cy={y} r={b.r} fill="#fff" opacity={b.o} />;
        })}
        <rect x={0} y={1380} width={1080} height={540} fill={`url(#stg-floor-${uid})`} />
        {/* podiumul lui Blup */}
        <path d="M 250 1488 L 250 1548 Q 540 1622 830 1548 L 830 1488 Z" fill={`url(#stg-podside-${uid})`} />
        <ellipse cx={540} cy={1488} rx={290} ry={56} fill={`url(#stg-pod-${uid})`} />
        <ellipse cx={540} cy={1488} rx={290} ry={56} fill="none" stroke="#fff" strokeWidth={5} opacity={0.9} />
        <ellipse cx={540} cy={1486} rx={238} ry={40} fill="none" stroke={mix(color, "#FFFFFF", 0.3)} strokeWidth={4} opacity={0.7} />
      </svg>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 58%, rgba(20,12,50,0.28) 100%)" }} />
    </AbsoluteFill>
  );
};

// —— un cartonaș cu umbră ——
type CardState = { k: number; img: string; vec?: string; pose?: Pose; appear: number; exit: number; shake: number; wrong: number; dim: number; right: number; colored: boolean; focus: number; flash: number; shine: number; shade: string; pulse: number };
const Card: React.FC<CardState> = (c) => {
  const x = CX[c.k] - CARD / 2 + c.shake;
  const s = c.appear * (1 - 0.35 * c.exit) * (1 + 0.05 * c.focus) * (1 + 0.06 * c.pulse);
  const mask = { WebkitMaskImage: `url(${staticFile(c.img)})`, WebkitMaskSize: "100% 100%", maskImage: `url(${staticFile(c.img)})`, maskSize: "100% 100%" } as const;
  const ring = c.right > 0 ? `0 0 0 ${10 * c.right}px #3DDC84, 0 0 ${60 * c.right}px ${14 * c.right}px rgba(61,220,132,0.75), ` : c.wrong > 0 ? `0 0 0 ${9 * Math.min(1, c.wrong)}px #FF4D5E, ` : "";
  return (
    <div style={{ position: "absolute", left: x, top: CY - CARD / 2 - 60 * c.exit, width: CARD, height: CARD, transform: `scale(${s}) rotate(${(c.k - 1) * 2.5 * (1 - c.right)}deg)`, opacity: (1 - c.exit) * (1 - 0.42 * c.dim) }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: 64, background: c.wrong > 0 ? `linear-gradient(180deg, #FFFFFF 0%, ${mix("#FFE1E5", "#F4F1FF", 1 - Math.min(1, c.wrong))} 100%)` : "linear-gradient(180deg, #FFFFFF 0%, #F1EEFF 100%)", boxShadow: `${ring}inset 0 -10px 0 rgba(36,26,78,0.06), inset 0 8px 0 #FFFFFF, 0 16px 0 ${c.shade}, 0 30px 44px rgba(20,12,50,0.32)` }} />
      {c.vec && c.pose ? (
        <VecFit vec={c.vec} x={CARD / 2} y={CARD / 2} size={SIL} pose={c.pose} sil={!c.colored} shine={c.colored ? c.shine : 0} />
      ) : !c.colored ? (
        <div style={{ position: "absolute", left: (CARD - SIL) / 2, top: (CARD - SIL) / 2, width: SIL, height: SIL, background: "linear-gradient(180deg, #4A3C8C 0%, #221A50 70%)", ...mask }} />
      ) : (
        <>
          <Img src={staticFile(c.img)} style={{ position: "absolute", left: (CARD - SIL) / 2, top: (CARD - SIL) / 2, width: SIL, height: SIL }} />
          {c.shine > 0 && c.shine < 1 ? (
            <div style={{ position: "absolute", left: (CARD - SIL) / 2, top: (CARD - SIL) / 2, width: SIL, height: SIL, ...mask, background: `linear-gradient(115deg, transparent ${(c.shine * 2 - 0.65) * 100}%, rgba(255,255,255,0.85) ${(c.shine * 2 - 0.5) * 100}%, transparent ${(c.shine * 2 - 0.35) * 100}%)` }} />
          ) : null}
        </>
      )}
      {c.flash > 0 ? <div style={{ position: "absolute", inset: 0, borderRadius: 64, background: "#fff", opacity: c.flash }} /> : null}
      {c.wrong > 0 ? (
        <svg viewBox="-150 -150 300 300" style={{ position: "absolute", inset: 0, overflow: "visible" }}>
          <g transform={`scale(${Math.min(1.1, c.wrong)}) rotate(${-8 + 8 * Math.min(1, c.wrong)})`}>
            {[45, -45].map((a) => (
              <g key={a} transform={`rotate(${a})`}>
                <rect x={-104} y={-24} width={208} height={48} rx={24} fill="#fff" />
                <rect x={-96} y={-16} width={192} height={32} rx={16} fill="#FF3B4E" />
              </g>
            ))}
          </g>
        </svg>
      ) : null}
      {c.right > 0 ? (
        <svg viewBox="0 0 100 100" style={{ position: "absolute", right: -26, top: -26, width: 104, height: 104, overflow: "visible", transform: `scale(${c.right}) rotate(${-20 + 20 * c.right}deg)` }}>
          <circle cx={50} cy={50} r={46} fill="#3DDC84" stroke="#fff" strokeWidth={8} />
          <path d="M 28 52 L 44 67 L 73 35" stroke="#fff" strokeWidth={12} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      ) : null}
    </div>
  );
};

// —— sclipiri la potrivire ——
const Sparkles: React.FC<{ at: number; x: number; y: number; color: string; seed: number }> = ({ at, x, y, color, seed }) => {
  const f = useCurrentFrame();
  const l = f - at;
  if (l < 0 || l > 40) return null;
  const R = rnd(seed);
  const cols = ["#FFF6C2", "#FFD93B", color, "#FFFFFF", color];
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <circle cx={x} cy={y} r={130 + l * 16} fill="none" stroke="#fff" strokeWidth={Math.max(0, 16 - l * 1.1)} opacity={Math.max(0, 1 - l / 14)} />
      {Array.from({ length: 34 }).map((_, i) => {
        const a = R() * Math.PI * 2;
        const v = 9 + R() * 17;
        const px = x + Math.cos(a) * v * l * (1 - l / 90);
        const py = y + Math.sin(a) * v * l * (1 - l / 90) + 0.45 * l * l;
        const w = 10 + R() * 16;
        const op = l > 26 ? (40 - l) / 14 : 1;
        const rot = R() * 90 + l * 8;
        if (i % 3 === 0) return <path key={i} d="M 0 -1 L 0.28 -0.28 L 1 0 L 0.28 0.28 L 0 1 L -0.28 0.28 L -1 0 L -0.28 -0.28 Z" fill={cols[i % 2]} transform={`translate(${px} ${py}) scale(${w}) rotate(${rot})`} opacity={op} />;
        return <circle key={i} cx={px} cy={py} r={w / 2.4} fill={cols[i % cols.length]} opacity={op} />;
      })}
    </svg>
  );
};

// —— confetti pentru final ——
const Confetti: React.FC<{ at: number; seed: number }> = ({ at, seed }) => {
  const f = useCurrentFrame();
  const l = f - at;
  if (l < 0) return null;
  const R = rnd(seed);
  const cols = ["#FFD93B", "#FF6B90", "#3DDC84", "#7FCBF0", "#B9A4F0", "#FFFFFF"];
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      {Array.from({ length: 90 }).map((_, i) => {
        const x0 = R() * 1080;
        const vy = 6 + R() * 9;
        const y = -60 - R() * 500 + vy * l;
        const x = x0 + 40 * Math.sin(l * 0.12 + i);
        const w = 14 + R() * 14;
        const rot = R() * 360 + l * (5 + R() * 9);
        return <rect key={i} x={x} y={y} width={w} height={w * 0.6} rx={3} fill={cols[i % cols.length]} transform={`rotate(${rot} ${x + w / 2} ${y + w * 0.3})`} opacity={0.95} />;
      })}
    </svg>
  );
};

const Word: React.FC<{ text: string; at: number; out: number; y: number; size: number; color?: string; stroke?: string; whole?: boolean }> = ({ text, at, out, y, size, color = "#FFFFFF", stroke = INK, whole }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < at || f >= out) return null;
  const gone = interpolate(f, [out - 6, out], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (whole) {
    const k = sp(f - at, fps, 8, 240, 0.5);
    return (
      <div style={{ position: "absolute", left: 30, right: 30, top: y - size * 0.62, display: "flex", justifyContent: "center", opacity: gone }}>
        <span style={{ fontFamily: BALOO, fontWeight: 800, fontSize: size, lineHeight: 1.1, color, WebkitTextStroke: `${Math.round(size / 6.5)}px ${stroke}`, paintOrder: "stroke fill", display: "inline-block", whiteSpace: "pre", transform: `scale(${(0.3 + 0.7 * k) * (0.85 + 0.15 * gone)}) rotate(${-4 * (1 - k)}deg)`, textShadow: `0 ${Math.round(size / 11)}px 0 ${stroke}, 0 ${Math.round(size / 6)}px ${Math.round(size / 8)}px rgba(20,12,50,0.35)` }}>
          {text}
        </span>
      </div>
    );
  }
  const chars = Array.from(text);
  return (
    <div style={{ position: "absolute", left: 30, right: 30, top: y - size * 0.62, display: "flex", justifyContent: "center", opacity: gone, transform: `scale(${0.8 + 0.2 * gone})` }}>
      {chars.map((ch, i) => {
        const k = sp(f - at - i * 1.2, fps, 9, 230, 0.5);
        return (
          <span key={i} style={{ fontFamily: BALOO, fontWeight: 800, fontSize: size, lineHeight: 1.1, color, WebkitTextStroke: `${Math.round(size / 6.5)}px ${stroke}`, paintOrder: "stroke fill", display: "inline-block", whiteSpace: "pre", transform: `translateY(${(1 - k) * 40}px) scale(${0.4 + 0.6 * k}) rotate(${(i % 2 ? 1 : -1) * 3 * (1 - k)}deg)`, textShadow: `0 ${Math.round(size / 11)}px 0 ${stroke}, 0 ${Math.round(size / 6)}px ${Math.round(size / 8)}px rgba(20,12,50,0.35)` }}>
            {ch}
          </span>
        );
      })}
    </div>
  );
};

// —— insigna „EP N” (serie: același joc, episoade numerotate) ——
const EpBadge: React.FC<{ n: string; k: number }> = ({ n, k }) => (
  <div style={{ position: "absolute", left: 880 - 47, top: 272 - 47, width: 94, height: 94, borderRadius: "50%", background: "radial-gradient(circle at 35% 30%, #FFF3A6, #FFD93B 55%, #F2B705)", border: "5px solid #FFFFFF", boxShadow: "0 5px 0 rgba(20,12,50,0.2)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", transform: `scale(${k.toFixed(4)}) rotate(10deg)`, color: INK, fontFamily: BALOO, fontWeight: 800 }}>
    <span style={{ fontSize: 20, lineHeight: 1 }}>EP</span>
    <span style={{ fontSize: n.length > 2 ? 32 : 42, lineHeight: 0.92 }}>{n}</span>
  </div>
);

// —— cartonașul-teaser: silueta obiectului din episodul următor, cu un „?” care pulsează ——
const TeaseCard: React.FC<{ img: string; vec?: string; at: number; f: number }> = ({ img, vec, at, f }) => {
  const { fps } = useVideoConfig();
  const k = sp(f - at, fps, 10, 170, 0.55);
  const W = 420;
  const S = 330;
  const mask = { WebkitMaskImage: `url(${staticFile(img)})`, WebkitMaskSize: "100% 100%", maskImage: `url(${staticFile(img)})`, maskSize: "100% 100%" } as const;
  const q = sp(f - at - 10, fps, 8, 220, 0.5);
  return (
    <div style={{ position: "absolute", left: 540 - W / 2, top: 800 - W / 2, width: W, height: W, transform: `scale(${k.toFixed(4)}) rotate(${(3 * Math.sin(f * 0.12)).toFixed(2)}deg)` }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: 80, background: "linear-gradient(180deg, #FFFFFF 0%, #F1EEFF 100%)", boxShadow: "inset 0 -10px 0 rgba(36,26,78,0.06), inset 0 8px 0 #FFFFFF, 0 16px 0 rgba(42,31,92,0.45), 0 30px 44px rgba(20,12,50,0.32)" }} />
      {vec ? (
        <VecFit vec={vec} x={W / 2} y={W / 2} size={S} sil pose={{ f: 0, walk: 0, talk: 0, act: 0, look: [0, 0], seed: 0, id: "tz" }} />
      ) : (
        <div style={{ position: "absolute", left: (W - S) / 2, top: (W - S) / 2, width: S, height: S, background: "linear-gradient(180deg, #4A3C8C 0%, #221A50 70%)", ...mask }} />
      )}
      <div style={{ position: "absolute", right: -34, top: -34, width: 112, height: 112, borderRadius: "50%", background: "#FFD93B", border: "6px solid #FFFFFF", boxShadow: "0 6px 0 rgba(20,12,50,0.2)", display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${(q * (1 + 0.06 * Math.sin(f * 0.3))).toFixed(4)})` }}>
        <span style={{ fontFamily: BALOO, fontWeight: 800, fontSize: 78, lineHeight: 1, color: INK, marginTop: 6 }}>?</span>
      </div>
    </div>
  );
};

export const MatchShow: React.FC<MatchProps> = (p) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { rs, outro, teaseAt, total, beat, off } = plan(p);
  const n = p.items.length;
  const inOutro = f >= outro;
  const inTease = teaseAt > 0 && f >= teaseAt;
  const tq = inTease ? ease(clamp01((f - teaseAt) / 10)) : 0;
  const ri = inOutro ? n - 1 : Math.max(0, rs.findIndex((r) => f < r.end));
  const R = rs[ri];
  const it = p.items[ri];
  const beatPhase = (((f - off) / beat) % 1 + 1) % 1;

  // fundalul: fiecare rundă are culoarea ei; la schimbare, noua scenă se deschide ca un cerc (iris) pe „whoosh”
  const segBg = (i: number) => (i < n ? p.items[i].bg : OUTRO_BG);
  const seg = inOutro ? n : ri;
  const wipeT = seg === 0 ? 1 : clamp01((f - (seg < n ? rs[seg].r0 : outro)) / WIPE);
  const wipeR = 1340 * (1 - Math.pow(1 - wipeT, 3));

  // —— obiectul colorat: în mâinile lui Blup, în zbor, încercând o umbră sau în umbra lui ——
  const held = (): { x: number; y: number; s: number; rot: number; sx: number; sy: number } => ({ x: HOLD[0], y: HOLD[1] + 9 * Math.sin(f * 0.13), s: HOLD_S, rot: 4 * Math.sin(f * 0.07), sx: 1, sy: 1 });
  type O = { x: number; y: number; s: number; rot: number; sx: number; sy: number; inCard: boolean; show: boolean };
  const obj = ((): O => {
    if (inOutro) return { ...held(), inCard: true, show: false };
    const pop = sp(f - (R.enter + 6), fps, 9, 200, 0.55);
    let o: O = { ...held(), s: HOLD_S * pop, inCard: false, show: pop > 0 };
    let catchAt = -999;
    for (const tr of R.tries) {
      if (f < tr.t0) break;
      const card: [number, number] = [CX[tr.slot], CY];
      if (f < tr.hit) {
        const u = ease(clamp01((f - tr.t0) / FL));
        const [x, y] = bez(HOLD, [card[0] + (card[0] - 540) * 0.25, CY - 250], card, u);
        o = { x, y, s: HOLD_S + (SIL - HOLD_S) * u, rot: 18 * Math.sin(u * Math.PI) * (tr.slot === 0 ? -1 : 1), sx: 1 - 0.1 * Math.sin(u * Math.PI), sy: 1 + 0.12 * Math.sin(u * Math.PI), inCard: false, show: true };
        break;
      }
      const l = f - tr.hit;
      if (tr.ok) {
        const pulse = Math.exp(-l / 4) * Math.cos(l * 0.9);
        o = { x: card[0], y: card[1], s: SIL, rot: 0, sx: 1 + 0.14 * pulse, sy: 1 - 0.14 * pulse, inCard: true, show: false };
        break;
      }
      if (f < tr.back) {
        const d = Math.exp(-l / 9);
        o = { x: card[0] + 9 * Math.sin(l * 1.25) * d, y: card[1] - 6 * Math.abs(Math.sin(l * 0.9)) * d, s: SIL * 1.04, rot: 13 * Math.sin(l * 1.05) * d, sx: 1 + 0.16 * Math.exp(-l / 3), sy: 1 - 0.16 * Math.exp(-l / 3), inCard: false, show: true };
        break;
      }
      if (f < tr.catchF) {
        const u = ease(clamp01((f - tr.back) / BACK));
        const [x, y] = bez(card, [(card[0] + 540) / 2, CY - 120], HOLD, u);
        o = { x, y, s: SIL + (HOLD_S - SIL) * u, rot: -25 * Math.sin(u * Math.PI), sx: 1, sy: 1, inCard: false, show: true };
        break;
      }
      catchAt = tr.catchF;
    }
    if (!o.inCard && catchAt > 0 && f >= catchAt) {
      const l = f - catchAt;
      const q = Math.exp(-l / 4) * Math.cos(l * 0.85);
      o = { ...o, sx: 1 + 0.15 * q, sy: 1 - 0.15 * q };
    }
    return o;
  })();

  // prietenul din mâinile lui Blup se uită și el la umbre: la cea la care se gândește Blup, apoi la cea spre care zboară
  const heldPose: Pose = { f, walk: 0, talk: 0, act: 0, look: [0, 0.1], seed: ri, id: `h${ri}` };
  if (!inOutro) {
    const flyTo = R.tries.find((tr) => f >= tr.t0 - 6 && f < (tr.ok ? tr.hit : tr.back));
    if (flyTo) heldPose.look = [Math.max(-0.8, Math.min(0.8, (CX[flyTo.slot] - obj.x) / 260)), -0.6];
    else if (f >= R.think0 && f < R.think1) {
      const k = Math.min(2, Math.floor(((f - R.think0) / (R.think1 - R.think0)) * 3));
      heldPose.look = [(k - 1) * 0.7, -0.6];
    }
  }

  // —— Blup: expresia, brațele, privirea, săriturile ——
  const blupAt = (g: number): { expr: Expr; arms: Arms } => {
    if (teaseAt > 0 && g >= teaseAt) return { expr: g - teaseAt < 8 ? "wow" : "curious", arms: g - teaseAt < 8 ? "cheer" : "shrug" };
    if (g >= outro) return { expr: g - outro < 40 ? "excited" : "laugh", arms: "cheer" };
    const Rg = rs[Math.max(0, rs.findIndex((r) => g < r.end))];
    if (g >= Rg.win) return { expr: g - Rg.win < 9 ? "wow" : g - Rg.win < 40 ? "excited" : "laugh", arms: g - Rg.win < 50 ? "cheer" : "wave" };
    for (const tr of Rg.tries) {
      if (!tr.ok && g >= tr.hit + 3 && g < tr.catchF + 6) return { expr: "oops", arms: "shrug" };
      if (g >= tr.t0 - 3 && g < tr.hit + 3) return { expr: "happy", arms: "point" };
    }
    if (g >= Rg.think0 && g < Rg.think1 + 4) return { expr: "think", arms: "hold" };
    if (g < Rg.think0) return { expr: "curious", arms: "hold" };
    return { expr: "happy", arms: "hold" };
  };
  const st = blupAt(f);
  let exprStart = f;
  for (let g = f - 1; g >= f - 40 && g >= 0; g--) {
    if (blupAt(g).expr !== st.expr) break;
    exprStart = g;
  }
  const eye: [number, number] = [BX, BY - 44 * BS];
  const lookAt = (x: number, y: number): [number, number] => {
    const dx = x - eye[0];
    const dy = y - eye[1];
    const L = Math.hypot(dx, dy) || 1;
    return [dx / L, dy / L];
  };
  let look: [number, number];
  if (inTease) look = lookAt(540, 800);
  else if (inOutro) look = [0.15 * Math.sin(f * 0.1), -0.2];
  else if (f >= R.think0 && f < R.think1 && obj.show && !obj.inCard) {
    const k = Math.min(2, Math.floor(((f - R.think0) / (R.think1 - R.think0)) * 3));
    look = lookAt(CX[k], CY);
  } else if (obj.inCard || !obj.show) look = lookAt(CX[it.slot], CY);
  else look = lookAt(obj.x, obj.y);
  let hop = 0;
  if (inOutro) hop = Math.abs(Math.sin(((f - outro) / beat) * Math.PI)) * 46;
  else if (f >= R.win) hop = Math.abs(Math.sin(((f - R.win) / beat) * Math.PI)) * 58 * Math.exp(-(f - R.win) / 46);
  else
    for (const tr of R.tries)
      if (f >= tr.t0 && f < tr.t0 + 12) hop = 34 * Math.sin(((f - tr.t0) / 12) * Math.PI);
  const impacts: number[] = [];
  rs.forEach((r) => {
    r.tries.forEach((tr) => {
      impacts.push(tr.t0 - 4);
      if (tr.catchF > 0) impacts.push(tr.catchF);
    });
    impacts.push(r.win + Math.round(beat));
  });
  impacts.push(outro + Math.round(beat));

  // —— vocea: cine vorbește acum ——
  const voices: [number, SpeechTrack][] = [];
  rs.forEach((r, i) => {
    if (r.intro) voices.push([r.introAt, r.intro]);
    voices.push([r.goAt, r.go]);
    r.nope.forEach((x) => voices.push([x.at, x.t]));
    voices.push([r.nameAt, p.items[i].name]);
    const snd = p.items[i].sound;
    if (snd) voices.push([r.sfxAt, snd]);
  });
  voices.push([outro + 6, p.lines.outro]);
  if (p.tease && teaseAt > 0) voices.push([teaseAt + 8, p.tease.line]);
  const talking = [...voices].sort((a, b) => b[0] - a[0]).find(([s, t]) => f >= s && f < s + t.duration * fps);
  const duck = (g: number) => {
    let d = 99;
    for (const [s, t] of voices) {
      const e = s + t.duration * fps;
      if (g >= s - 2 && g <= e + 2) return MUSIC_UNDER;
      d = Math.min(d, g < s ? s - g : g - e);
    }
    const fade = interpolate(g, [total - 24, total], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (MUSIC_UNDER + (MUSIC_BED - MUSIC_UNDER) * clamp01((d - 2) / 7)) * fade;
  };

  // —— cartonașele ——
  const cards: CardState[] = [0, 1, 2].map((k) => {
    const decoys = p.items[ri].decoys;
    const di = [0, 1, 2].filter((x) => x !== it.slot).indexOf(k);
    const img = k === it.slot ? it.img : decoys[di] ?? it.img;
    const vec = it.vec ? (k === it.slot ? it.vec : it.decoyVecs?.[di] ?? it.vec) : undefined;
    const appear = sp(f - (R.enter + k * 3), fps, 10, 170, 0.6);
    const exit = inOutro || ri < n - 1 ? clamp01((f - (R.end - 7)) / 7) : clamp01((f - (outro - 7)) / 7);
    let shake = 0;
    let wrong = 0;
    let dim = 0;
    for (const tr of R.tries) {
      if (tr.ok || tr.slot !== k || f < tr.hit) continue;
      const l = f - tr.hit;
      shake = 12 * Math.sin(l * 2.2) * Math.exp(-l / 5);
      wrong = sp(l - 3, fps, 8, 240, 0.5);
      dim = clamp01((l - 20) / 8);
    }
    const right = f >= R.win && k === it.slot ? sp(f - R.win - 1, fps, 8, 220, 0.5) : 0;
    const colored = f >= R.win && k === it.slot;
    const focus = f >= R.think0 && f < R.think1 && Math.min(2, Math.floor(((f - R.think0) / (R.think1 - R.think0)) * 3)) === k ? 1 : 0;
    const flash = colored ? Math.max(0, 1 - (f - R.win) / 6) * 0.9 : 0;
    const shine = colored ? (f - R.win - 8) / 18 : 0;
    const pulse = colored ? Math.exp(-(f - R.win) / 5) * Math.cos((f - R.win) * 0.8) : 0;
    // silueta stă în poza de repaus (f = 0); colorat, prietenul pornește din aceeași poză, apoi trăiește
    const pose: Pose = { f: colored ? f - R.win : 0, walk: 0, talk: 0, act: 0, look: colored ? [0, 0.1] : [0, 0], seed: k, id: `c${ri}${k}` };
    if (colored && it.sound) {
      const sl = f - R.sfxAt;
      const sd = sec(it.sound);
      if (sl >= 0 && sl < sd) pose.talk = it.sound.amp[sl] ?? 0;
      if (sl >= -4) pose.act = clamp01((sl + 4) / 6) * (1 - clamp01((sl - sd) / 10));
    }
    return { k, img, vec, pose, appear, exit, shake, wrong, dim, right, colored, focus, flash, shine, shade: mix(it.bg, "#2A1F5C", 0.35), pulse };
  });

  // —— cadrul: mică zguduitură la potrivire ——
  const kick = !inOutro && f >= R.win && f < R.win + 10 ? Math.exp(-(f - R.win) / 3) : 0;
  const camY = 5 * kick * Math.sin(f * 2.7);
  const camS = 1 + 0.012 * kick;

  const pips = (
    <div style={{ position: "absolute", top: 254, left: 0, right: 0, display: "flex", justifyContent: "center", alignItems: "center", gap: 18 }}>
      {p.items.map((_, i) => {
        const done = inOutro || i < ri || (i === ri && f >= R.win);
        const cur = !inOutro && i === ri;
        const k = cur ? sp(f - R.r0, fps, 9, 200) : 1;
        return (
          <div key={i} style={{ width: cur ? 64 : 36, height: 36, borderRadius: 18, background: done ? "#3DDC84" : cur ? "#FFFFFF" : "rgba(255,255,255,0.45)", border: `5px solid ${done || cur ? "#FFFFFF" : "rgba(255,255,255,0)"}`, boxShadow: done || cur ? "0 5px 0 rgba(20,12,50,0.25)" : "none", transform: `scale(${0.7 + 0.3 * k})` }} />
        );
      })}
    </div>
  );

  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translateY(${camY}px) scale(${camS})` }}>
        {wipeT < 1 ? (
          <>
            <Stage color={segBg(seg - 1)} f={f} uid="a" />
            <AbsoluteFill style={{ clipPath: `circle(${wipeR.toFixed(1)}px at ${WIPE_C[0]}px ${WIPE_C[1]}px)` }}>
              <Stage color={segBg(seg)} f={f} uid="b" />
            </AbsoluteFill>
            <div style={{ position: "absolute", left: WIPE_C[0] - wipeR, top: WIPE_C[1] - wipeR, width: wipeR * 2, height: wipeR * 2, borderRadius: "50%", border: `${(16 * (1 - wipeT)).toFixed(1)}px solid rgba(255,255,255,${(0.9 * (1 - wipeT)).toFixed(3)})`, boxShadow: `0 0 ${(40 * (1 - wipeT)).toFixed(1)}px rgba(255,255,255,${(0.6 * (1 - wipeT)).toFixed(3)})` }} />
          </>
        ) : (
          <Stage color={segBg(seg)} f={f} uid="b" />
        )}
        {/* titlul doar la început, apoi progresul */}
        {f < R.think1 && ri === 0 ? <Word text={p.text.title} at={-30} out={rs[0].think1} y={318} size={titleSize(p.text.title)} /> : pips}
        {p.text.badge && !(f < R.think1 && ri === 0) ? <EpBadge n={p.text.badge} k={sp(f - rs[0].think1, fps, 9, 200, 0.5)} /> : null}
        {!inOutro ? cards.map((c) => <Card key={`${ri}-${c.k}`} {...c} />) : null}
        {!inOutro && f >= R.win + 3 ? <Word text={it.word.toUpperCase()} at={R.win + 3} out={R.end} y={786} size={it.word.length > 16 ? 72 : it.word.length > 12 ? 84 : it.word.length > 8 ? 100 : 122} whole /> : null}
        {/* finalul: toate obiectele găsite, în culori */}
        {inOutro ? (
          <div style={{ position: "absolute", left: 60, right: 60, top: 360, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "26px 38px", opacity: 1 - tq, transform: `translateY(${(-60 * tq).toFixed(1)}px) scale(${(1 - 0.2 * tq).toFixed(4)})` }}>
            {p.items.map((x, i) => {
              const k = sp(f - outro - i * 3, fps, 9, 190, 0.55);
              if (x.vec)
                return (
                  <div key={i} style={{ position: "relative", width: 236, height: 236, transform: `scale(${k}) translateY(${Math.sin(((f - off) / beat) * Math.PI + i) * 8}px)`, filter: "drop-shadow(0 16px 14px rgba(20,12,50,0.3))" }}>
                    <VecFit vec={x.vec} x={118} y={118} size={236} rot={4 * Math.sin(f * 0.12 + i * 1.3)} pose={{ f: f + i * 11, walk: 0.5, talk: 0, act: 0.4 + 0.3 * Math.sin(f * 0.2 + i), look: [0, 0.12], seed: i + 9, id: `o${i}` }} />
                  </div>
                );
              return <Img key={i} src={staticFile(x.img)} style={{ width: 236, height: 236, transform: `scale(${k}) translateY(${Math.sin(((f - off) / beat) * Math.PI + i) * 8}px)`, filter: "drop-shadow(0 16px 14px rgba(20,12,50,0.3))" }} />;
            })}
          </div>
        ) : null}
        {inOutro ? <Word text={p.text.outro} at={outro + 10} out={teaseAt > 0 ? teaseAt + 6 : total + 10} y={1012} size={118} color="#FFD93B" whole /> : null}
        {/* teaserul: „Data viitoare…” + silueta obiectului din episodul următor */}
        {inTease && p.tease ? (
          <>
            <Word text={p.text.tease ?? "NEXT TIME..."} at={teaseAt + 2} out={total + 10} y={404} size={titleSize(p.text.tease ?? "NEXT TIME...", 96)} />
            <TeaseCard img={p.tease.img} vec={p.tease.vec} at={teaseAt + 6} f={f} />
          </>
        ) : null}
        {/* obiectul în mâinile lui Blup sau în zbor */}
        {obj.show ? (
          <div style={{ position: "absolute", left: obj.x - obj.s / 2, top: obj.y - obj.s / 2, width: obj.s, height: obj.s, transform: `rotate(${obj.rot}deg) scale(${obj.sx}, ${obj.sy})` }}>
            {!obj.inCard && Math.hypot(obj.x - HOLD[0], obj.y - HOLD[1]) < 30 ? (
              <div style={{ position: "absolute", left: "8%", right: "8%", bottom: -34, height: 40, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(255,255,255,0.75), rgba(255,255,255,0) 70%)" }} />
            ) : null}
            {it.vec ? (
              <VecFit vec={it.vec} x={obj.s / 2} y={obj.s / 2} size={obj.s} pose={heldPose} style={{ filter: "drop-shadow(0 18px 16px rgba(20,12,50,0.32))" }} />
            ) : (
              <Img src={staticFile(it.img)} style={{ width: "100%", height: "100%", filter: "drop-shadow(0 18px 16px rgba(20,12,50,0.32))" }} />
            )}
          </div>
        ) : null}
        {/* „bonk”: steluțe amețite când nu se potrivește */}
        {!inOutro
          ? R.tries
              .filter((tr) => !tr.ok && f >= tr.hit && f < tr.back)
              .map((tr) => (
                <svg key={tr.hit} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
                  {[0, 1, 2].map((j) => {
                    const a = (f - tr.hit) * 0.35 + (j * Math.PI * 2) / 3;
                    const x = CX[tr.slot] + Math.cos(a) * 110;
                    const y = CY - 140 + Math.sin(a) * 26;
                    return <path key={j} d="M 0 -1 L 0.3 -0.3 L 1 0 L 0.3 0.3 L 0 1 L -0.3 0.3 L -1 0 L -0.3 -0.3 Z" fill="#FFD93B" stroke="#fff" strokeWidth={0.12} transform={`translate(${x} ${y}) scale(26)`} />;
                  })}
                </svg>
              ))
          : null}
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          <Blup3D x={BX} y={BY} scale={BS} expr={st.expr} exprStart={exprStart} arms={st.arms} talk={talking ? talking[1] : null} talkStart={talking ? talking[0] : 0} hop={hop} look={look} impacts={impacts} id="bm" />
        </svg>
      </AbsoluteFill>
      {rs.map((r, i) => (
        <Sparkles key={i} at={r.win} x={CX[p.items[i].slot]} y={CY} color={p.items[i].color} seed={i + 3} />
      ))}
      <Confetti at={outro + 4} seed={11} />
      {/* sunetul: muzica (coborâtă sub voce), efectele de studio, vocea */}
      <Audio src={staticFile(p.music.src)} volume={duck} />
      {rs.map((r, i) => {
        const x = p.items[i];
        return (
          <React.Fragment key={i}>
            {i > 0 ? <Sequence from={r.r0} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.35} /></Sequence> : null}
            <Sequence from={Math.max(0, r.enter + 6)} layout="none"><Audio src={staticFile("kids/sfx2/plop_01.wav")} volume={0.55} /></Sequence>
            {[0, 1, 2].map((j) => (
              <Sequence key={j} from={r.think0 + Math.round(((r.think1 - r.think0) * j) / 3)} layout="none"><Audio src={staticFile("kids/sfx2/tick_002.wav")} volume={0.45} /></Sequence>
            ))}
            {r.tries.map((tr, j) => (
              <React.Fragment key={j}>
                <Sequence from={tr.t0} layout="none"><Audio src={staticFile("kids/sfx2/maximize_006.wav")} volume={0.42} /></Sequence>
                {tr.ok ? (
                  <>
                    <Sequence from={tr.hit} layout="none"><Audio src={staticFile("kids/sfx2/confirmation_004.wav")} volume={0.6} /></Sequence>
                    <Sequence from={tr.hit + 1} layout="none"><Audio src={staticFile("kids/sfx2/glass_002.wav")} volume={0.45} /></Sequence>
                    <Sequence from={tr.hit + 4} layout="none"><Audio src={staticFile("kids/sfx2/pluck_001.wav")} volume={0.35} /></Sequence>
                  </>
                ) : (
                  <>
                    <Sequence from={tr.hit} layout="none"><Audio src={staticFile("kids/sfx2/bong_001.wav")} volume={0.55} /></Sequence>
                    <Sequence from={tr.hit + 3} layout="none"><Audio src={staticFile("kids/sfx2/error_006.wav")} volume={0.4} /></Sequence>
                    <Sequence from={tr.back} layout="none"><Audio src={staticFile("kids/sfx2/spring_05.wav")} volume={0.4} /></Sequence>
                    <Sequence from={tr.catchF} layout="none"><Audio src={staticFile("kids/sfx2/plop_02.wav")} volume={0.45} /></Sequence>
                  </>
                )}
              </React.Fragment>
            ))}
            {x.sfx && !x.sound ? <Sequence from={r.sfxAt} durationInFrames={48} layout="none"><Audio src={staticFile(x.sfx)} volume={(g) => 0.5 * interpolate(g, [34, 48], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} /></Sequence> : null}
          </React.Fragment>
        );
      })}
      <Sequence from={outro} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.3} /></Sequence>
      <Sequence from={outro} layout="none"><Audio src={staticFile("kids/sfx2/confirmation_002.wav")} volume={0.55} /></Sequence>
      <Sequence from={outro + 4} layout="none"><Audio src={staticFile("kids/confetti.wav")} volume={0.4} /></Sequence>
      <Sequence from={outro + 8} layout="none"><Audio src={staticFile("kids/sfx2/bell_02.wav")} volume={0.35} /></Sequence>
      {teaseAt > 0 ? (
        <>
          <Sequence from={teaseAt} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.3} /></Sequence>
          <Sequence from={teaseAt + 6} layout="none"><Audio src={staticFile("kids/sfx2/question_001.wav")} volume={0.35} /></Sequence>
        </>
      ) : null}
      {voices.map(([s, t], i) => (
        <Sequence key={i} from={s} layout="none"><Audio src={staticFile(t.audio)} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
