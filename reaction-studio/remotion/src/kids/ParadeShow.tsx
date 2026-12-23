import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BALOO } from "../fonts";
import { SpeechTrack } from "../character/types";
import { Blup3D } from "./Blup3D";
import { Pose, SCENES, VecFigure, VecHead } from "./friends";

// „10 prieteni cu Blup” — parada personajelor 3D. E formatul cu care a crescut cel mai repede contul studiat
// (docs/KNOWHOW.md, 18 dec.): liste de 10 personaje drăguțe, 3D, foarte colorate, pe o cărare, fiecare cu numele lui
// pe o tăbliță de lemn. La noi fiecare prieten vine pe cărare din depărtare, sare în față, Blup îi spune numele, el își
// face sunetul, apoi pleacă într-o parte. Sus se adună „abțibildurile” celor întâlniți (copilul vrea să-i vadă pe toți).
// La început și la sfârșit toți stau la coadă pe cărare (coperta și o buclă fără cusătură); la final: „Care ți-a plăcut
// cel mai mult?”, o pauză pentru răspunsul copilului, „Pa-pa!”.

export type ParadeItem = {
  img: string;
  aspect: number; // lățime / înălțime (imaginea decupată)
  vec?: string; // prietenul desenat de noi în cod (friends/, cheia „categorie/nume”); are întâietate față de img
  name: string;
  nameLine: SpeechTrack;
  sound?: SpeechTrack | null;
  soundText?: string;
  color: string;
};
export type ParadeProps = {
  lang: "ro" | "en";
  bg: string;
  scene?: string; // fundalul desenat în cod (friends/FarmScene); are întâietate față de bg
  host: { img: string; aspect: number }; // img gol: Blup desenat (vectorial)
  title: string[];
  count: string;
  items: ParadeItem[];
  music: { src: string; period: number; offset: number };
  // ask: întrebarea „Cine vine?” / „Ce e asta?” de dinainte de nume (copilul ghicește, apoi Blup spune „E o vacă!”)
  lines: { intro: SpeechTrack; fav: SpeechTrack; bye: SpeechTrack; ask?: SpeechTrack | null };
  tv?: boolean; // pe lat (1920×1080, pentru televizor): aceeași paradă, văzută printr-o cameră mai largă
  cont?: boolean; // în clipul lung: fără „pa-pa”; după inimioare, trecerea duce direct în parada următoare
};

const FPS = 30;
const WALK = 26; // de la capătul cărării până în față (pași mărunți, nu o alunecare)
const GN = 3; // aterizare → numele
const GS = 5; // numele → sunetul
const HOLD = 10; // după sunet, înainte să plece
const EXIT = 18;
const OVER = 6; // următorul pornește înainte să plece cel din față
const THINK = 42; // pauza „care ți-a plăcut?” (copilul alege)
const ASK_D = 6; // „Cine vine?” începe cât prietenul e încă departe pe cărare (cel dinainte tocmai pleacă)
const PAUSE = 30; // după întrebare: copilul spune ce crede, Blup ascultă (cu mâna la ureche)
// perspectiva cărării din fundal: linia orizontului și locul din față
const HORIZON = 760;
const FRONT_Y = 1372;
const FRONT_X = 584;
const FRONT_H = 610;
const Z_FAR = 4.1;
const HOST_X = 150;
const HOST_H = 300;
const INK = "#2B1A0E";
const LETTER = ["#FF4458", "#FF9A1F", "#FFC21A", "#2FCB6B", "#2E9BFF", "#8F5CFF", "#FF4FA3"];
const MUSIC_BED = 0.62;
const MUSIC_UNDER = 0.26;

const sec = (t: SpeechTrack) => Math.round(t.duration * FPS);
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const easeOut = (u: number) => 1 - Math.pow(1 - u, 2);
const easeInOut = (u: number) => (u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2);
const sp = (f: number, fps: number, damping = 11, stiffness = 190, mass = 0.6) => (f < 0 ? 0 : spring({ frame: f, fps, config: { damping, stiffness, mass } }));
const rnd = (seed: number) => {
  let s = (seed * 9301 + 49297) % 233280;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
};
const hex = (c: string) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
const mix = (a: string, b: string, k: number) => {
  const A = hex(a);
  const B = hex(b);
  return `#${A.map((x, i) => Math.round(x + (B[i] - x) * k).toString(16).padStart(2, "0")).join("")}`;
};

type Round = { e0: number; arr: number; qAt: number; qEnd: number; nAt: number; nEnd: number; sAt: number; sEnd: number; x0: number; x1: number; dir: number };

export const paradePlan = (p: ParadeProps) => {
  const introAt = 4;
  const scatter = introAt + sec(p.lines.intro) + 5;
  let t = scatter + 10;
  const ask = p.lines.ask;
  const rs: Round[] = p.items.map((it, i) => {
    const e0 = t;
    const arr = e0 + WALK;
    // întâi întrebarea și pauza pentru răspunsul copilului, abia apoi numele
    const qAt = ask ? e0 + ASK_D : -1;
    const qEnd = ask ? qAt + sec(ask) : -1;
    const nAt = ask ? Math.max(arr + 12, qEnd + PAUSE) : arr + GN;
    const nEnd = nAt + sec(it.nameLine);
    const sAt = it.sound ? nEnd + GS : -1;
    const sEnd = it.sound ? sAt + sec(it.sound) : nEnd + 12;
    const x0 = sEnd + HOLD;
    const x1 = x0 + EXIT;
    t = x0 - OVER;
    return { e0, arr, qAt, qEnd, nAt, nEnd, sAt, sEnd, x0, x1, dir: i % 2 === 0 ? 1 : -1 };
  });
  const o0 = rs.length ? rs[rs.length - 1].x1 - 2 : t;
  const favAt = o0 + 24;
  const think = favAt + sec(p.lines.fav);
  const byeAt = think + THINK;
  const total = p.cont ? byeAt + 12 : byeAt + sec(p.lines.bye) + 30;
  return { introAt, scatter, rs, o0, favAt, think, byeAt, total };
};
export const paradeTimeline = (p: ParadeProps) => ({ total: paradePlan(p).total });

// —— perspectiva: z = 1 în față, z mare = departe pe cărare ——
const atDepth = (z: number, x: number) => ({ x: 540 + (x - 540) / z, y: HORIZON + (FRONT_Y - HORIZON) / z, h: FRONT_H / z });
// coperta: toți la poză pe cărare, pe două rânduri (în față primii cinci, cu primul la mijloc)
const ROWS = [
  { y: 1268, h: 318, xs: [540, 345, 735, 150, 930] },
  { y: 1018, h: 244, xs: [540, 355, 725, 170, 910] },
];
const HOST_LINE = { x: 540, y: 1590, h: 330 };

// —— așezarea: verticală (Shorts/Reels, 1080×1920) sau pe lat (televizor, 1920×1080) ——
// Pe lat, lumea (fundalul, prietenii, Blup) e aceeași, cu aceleași coordonate, văzută printr-o cameră mai largă (cam);
// doar tăblița cu titlul, abțibildurile și confetti se așază din nou pe ecranul lat. Pe televizor e loc: Blup stă în
// stânga, coada e mai largă, iar cei care pleacă au mai mult de mers până ies din cadru.
type Layout = {
  cam: { x: number; y: number; s: number } | null; // unde ajunge colțul lumii pe ecran și cât de mare e
  hostX: number;
  hostY: number; // unde stă Blup în timpul paradei (pe verticală, la fel de jos ca prietenul din față)
  hostH: number;
  hostLine: { x: number; y: number; h: number }; // Blup în fața cozii (început și sfârșit)
  qx: number; // mijlocul cozii
  rows: { y: number; h: number; xs: number[] }[];
  gap: number; // distanța dintre prieteni când sunt cel mult cinci
  run: number; // cât fug în lateral la început și cât au de venit la sfârșit
  exit: number; // cât merge cel din față până iese din cadru
  view: [number, number]; // marginile lumii care se văd pe orizontală
  bubble: [number, number]; // balonul cu sunetul, față de creștetul prietenului din față
};
const VERT: Layout = { cam: null, hostX: HOST_X, hostY: FRONT_Y, hostH: HOST_H, hostLine: HOST_LINE, qx: 540, rows: ROWS, gap: 195, run: 760, exit: 900, view: [0, 1080], bubble: [90, -128] };
export const TV_W = 1920;
export const TV_H = 1080;
const TV_S = 0.85; // camera de televizor vede 2259 × 1271 din lume
const TV_X0 = 540 - TV_W / TV_S / 2; // cărarea rămâne la mijlocul ecranului
const TV_Y0 = 330; // sus: cerul, cu loc pentru tăbliță și abțibilduri; jos: tăblița cu numele încape întreagă
export const TV_CAM = { x: -TV_X0 * TV_S, y: -TV_Y0 * TV_S, s: TV_S };
const TV: Layout = {
  cam: TV_CAM,
  hostX: -90,
  hostY: 1322,
  hostH: 340,
  hostLine: { x: -150, y: 1340, h: 360 },
  qx: 730,
  rows: [
    { y: 1330, h: 330, xs: [730, 470, 990, 210, 1250] },
    { y: 1085, h: 255, xs: [600, 860, 340, 1120, 1380] },
  ],
  gap: 260,
  run: 1300,
  exit: 1500,
  view: [TV_X0, TV_X0 + TV_W / TV_S],
  bubble: [236, 26], // lângă cap, nu deasupra (sus, pe lat, sunt abțibildurile)
};
const queue = (i: number, n: number, L: Layout) => {
  const row = L.rows[Math.min(1, Math.floor(i / 5))];
  const k = i % 5;
  const x = n <= 5 ? L.qx + (k - (n - 1) / 2) * L.gap : row.xs[k];
  return { x, y: row.y, h: row.h, side: x === L.qx ? (i % 2 === 0 ? -1 : 1) : x < L.qx ? -1 : 1 };
};

// —— personajul: imaginea 3D decupată, cu umbră pe cărare ——
const Figure: React.FC<{ img: string; aspect: number; x: number; y: number; h: number; rot?: number; sx?: number; sy?: number; flip?: boolean; shadow?: number }> = ({ img, aspect, x, y, h, rot = 0, sx = 1, sy = 1, flip, shadow = 1 }) => {
  const w = h * aspect;
  return (
    <>
      <div style={{ position: "absolute", left: x - w * 0.42, top: y - h * 0.045, width: w * 0.84, height: h * 0.09, borderRadius: "50%", background: "radial-gradient(closest-side, rgba(40,26,10,0.42), rgba(40,26,10,0))", opacity: shadow }} />
      <Img
        src={staticFile(img)}
        style={{ position: "absolute", left: x - w / 2, top: y - h, width: w, height: h, transformOrigin: "50% 100%", transform: `rotate(${rot.toFixed(2)}deg) scale(${((flip ? -1 : 1) * sx).toFixed(4)}, ${sy.toFixed(4)})` }}
      />
    </>
  );
};

// —— o literă „bulă” (aceeași rețetă ca în celelalte formate): umplutură lucioasă, contur alb, margine închisă ——
const Bubble: React.FC<{ ch: string; size: number; color: string }> = ({ ch, size, color }) => {
  const st: React.CSSProperties = { fontFamily: BALOO, fontWeight: 800, fontSize: size, lineHeight: 1.18, whiteSpace: "pre", display: "block" };
  const light = mix(color, "#FFFFFF", 0.42);
  const deep = mix(color, "#3A0F5E", 0.28);
  const rim = mix(color, "#241A4E", 0.62);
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

// —— lemnul tăblițelor: scândură caldă, cu fibră, margine închisă și cuie ——
const Wood: React.FC<{ w: number; h: number; seed: number }> = ({ w, h, seed }) => {
  const R = rnd(seed);
  const grain = Array.from({ length: 7 }).map((_, i) => {
    const y = (h * (i + 1)) / 8 + (R() - 0.5) * 8;
    const a = (R() - 0.5) * 10;
    return `M ${18} ${y.toFixed(1)} C ${(w * 0.3).toFixed(1)} ${(y + a).toFixed(1)} ${(w * 0.6).toFixed(1)} ${(y - a).toFixed(1)} ${w - 18} ${(y + a * 0.5).toFixed(1)}`;
  });
  const knots = [0, 1].map(() => [w * (0.18 + R() * 0.64), h * (0.3 + R() * 0.4)]);
  return (
    <svg width={w} height={h + 14} viewBox={`0 0 ${w} ${h + 14}`} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <defs>
        <linearGradient id={`wd${seed}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#E3A25E" />
          <stop offset="0.5" stopColor="#C9803F" />
          <stop offset="1" stopColor="#A9632C" />
        </linearGradient>
      </defs>
      <rect x={0} y={10} width={w} height={h} rx={h * 0.2} fill="#5E3416" opacity={0.55} />
      <rect x={0} y={0} width={w} height={h} rx={h * 0.2} fill={`url(#wd${seed})`} stroke="#6E3E17" strokeWidth={9} />
      {grain.map((d, i) => (
        <path key={i} d={d} stroke="#8F5222" strokeWidth={3} strokeLinecap="round" fill="none" opacity={0.45} />
      ))}
      {knots.map(([x, y], i) => (
        <ellipse key={`k${i}`} cx={x} cy={y} rx={16} ry={7} fill="none" stroke="#8F5222" strokeWidth={3} opacity={0.5} />
      ))}
      <rect x={10} y={8} width={w - 20} height={h * 0.2} rx={h * 0.1} fill="#FFFFFF" opacity={0.16} />
      {[[24, 24], [w - 24, 24], [24, h - 24], [w - 24, h - 24]].map(([x, y], i) => (
        <g key={`n${i}`}>
          <circle cx={x} cy={y} r={8} fill="#5B5F66" />
          <circle cx={x - 2} cy={y - 2} r={3} fill="#D9DDE3" />
        </g>
      ))}
    </svg>
  );
};

const titleSize = (lines: string[]) => {
  const longest = Math.max(...lines.map((l) => Array.from(l).length));
  return Math.min(lines.length > 1 ? 96 : 112, Math.floor(840 / (longest * 0.64)));
};

// pe lat: un singur rând, la mijlocul ecranului lat
const tvTitle = (lines: string[]) => {
  const line = lines.join(" ");
  const size = Math.min(88, Math.floor(1120 / (Array.from(line).length * 0.64)));
  return { lines: [line], size, w: Math.min(1320, Math.round(Array.from(line).length * size * 0.62 + 170)), h: Math.round(size * 1.02 + 54), top: 44 };
};

export const TitleSign: React.FC<{ lines: string[]; count: string; tv?: boolean }> = ({ lines: given, count, tv }) => {
  const f = useCurrentFrame();
  const t = tv ? tvTitle(given) : null;
  const lines = t ? t.lines : given;
  const size = t ? t.size : titleSize(lines);
  const h = t ? t.h : Math.round(lines.length * size * 1.02 + 54);
  const w = t ? t.w : 960;
  const swing = 1.6 * Math.sin(f * 0.07);
  return (
    <div style={{ position: "absolute", left: ((t ? TV_W : 1080) - w) / 2, top: t ? t.top : 236, width: w, height: h, transformOrigin: "50% -60px", transform: `rotate(${swing.toFixed(2)}deg)` }}>
      {/* frânghiile */}
      <svg width={w} height={120} style={{ position: "absolute", left: 0, top: -110, overflow: "visible" }}>
        {[w * 0.2, w * 0.8].map((x, i) => (
          <path key={i} d={`M ${x} 0 L ${x} 118`} stroke="#7A5630" strokeWidth={9} strokeDasharray="14 6" strokeLinecap="round" />
        ))}
      </svg>
      <Wood w={w} h={h} seed={7} />
      <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", paddingTop: 4 }}>
        {lines.map((line, li) => (
          <div key={li} style={{ display: "flex", justifyContent: "center", lineHeight: 1, marginTop: li ? -size * 0.16 : 0 }}>
            {Array.from(line).map((ch, i) => {
              const bob = Math.sin(f * 0.16 + i * 0.8 + li) * 3;
              return (
                <span key={i} style={{ display: "inline-block", margin: `0 ${(size * 0.012).toFixed(1)}px`, transform: `translateY(${bob.toFixed(1)}px) rotate(${(i % 2 ? 2 : -2).toFixed(1)}deg)` }}>
                  {ch === " " ? <span style={{ display: "inline-block", width: size * 0.3 }} /> : <Bubble ch={ch} size={size} color={LETTER[(i + li * 3) % LETTER.length]} />}
                </span>
              );
            })}
          </div>
        ))}
      </div>
      {/* „10”: stea care se rotește încet, în colțul tăbliței */}
      <div style={{ position: "absolute", left: -26, top: -46, width: 150, height: 150, transform: `rotate(${(-12 + 4 * Math.sin(f * 0.11)).toFixed(2)}deg) scale(${(1 + 0.04 * Math.sin(f * 0.21)).toFixed(4)})` }}>
        <svg width={150} height={150} viewBox="-75 -75 150 150" style={{ position: "absolute", inset: 0 }}>
          <path d={Array.from({ length: 24 }).map((_, k) => `${k ? "L" : "M"} ${(Math.cos((k * Math.PI) / 12) * (k % 2 ? 56 : 72)).toFixed(1)} ${(Math.sin((k * Math.PI) / 12) * (k % 2 ? 56 : 72)).toFixed(1)}`).join(" ") + " Z"} fill="#FF3B5C" stroke="#FFFFFF" strokeWidth={8} strokeLinejoin="round" />
        </svg>
        <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: BALOO, fontWeight: 800, fontSize: 62, color: "#FFFFFF", WebkitTextStroke: `9px #7A0F2A`, paintOrder: "stroke fill", paddingTop: 8 }}>{count}</div>
      </div>
    </div>
  );
};

// tăblița cu numele, sub personajul din față; se leagănă puțin când apare
const NameSign: React.FC<{ text: string; num: number; at: number; out: number; reveal?: number }> = ({ text, num, at, out, reveal }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < at || f >= out + 8) return null;
  // până la răspuns tăblița arată „?”, apoi se întoarce (ca o carte) și apare numele
  const hidden = reveal !== undefined && f < reveal;
  const flip = reveal !== undefined && Math.abs(f - reveal) < 5 ? Math.abs(f - reveal) / 5 : 1;
  const k = sp(f - at, fps, 9, 210, 0.55);
  const gone = clamp01((f - out) / 8);
  const chars = Array.from(text);
  const size = Math.min(104, Math.floor(600 / (chars.length * 0.62)));
  const w = Math.max(420, Math.min(760, chars.length * size * 0.66 + 120));
  const h = 150;
  const swing = 5 * Math.exp(-(f - at) / 14) * Math.sin((f - at) * 0.45);
  return (
    <div style={{ position: "absolute", left: FRONT_X - w / 2, top: FRONT_Y + 22, width: w, height: h, transformOrigin: "50% 0%", transform: `translateY(${((1 - k) * 60 + gone * 90).toFixed(1)}px) scale(${(0.4 + 0.6 * k).toFixed(4)}, ${((0.4 + 0.6 * k) * flip).toFixed(4)}) rotate(${swing.toFixed(2)}deg)`, opacity: 1 - gone }}>
      <Wood w={w} h={h} seed={11 + num} />
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", paddingTop: 6 }}>
        {hidden ? (
          <span style={{ fontFamily: BALOO, fontWeight: 800, fontSize: 112, lineHeight: 1, color: "#FFD93B", WebkitTextStroke: "18px #5A2E0E", paintOrder: "stroke fill", textShadow: "0 6px 0 rgba(60,30,8,0.45)", display: "inline-block", transform: `rotate(${(8 * Math.sin(f * 0.25)).toFixed(2)}deg) scale(${(1 + 0.06 * Math.sin(f * 0.5)).toFixed(4)})` }}>?</span>
        ) : (
          <span style={{ fontFamily: BALOO, fontWeight: 800, fontSize: size, lineHeight: 1, color: "#FFFFFF", WebkitTextStroke: `${Math.round(size * 0.17)}px #5A2E0E`, paintOrder: "stroke fill", letterSpacing: 2, textShadow: "0 6px 0 rgba(60,30,8,0.45)" }}>{text}</span>
        )}
      </div>
      {/* numărul (copilul numără cu Blup) */}
      <div style={{ position: "absolute", left: -46, top: -34, width: 96, height: 96, borderRadius: "50%", background: "radial-gradient(circle at 35% 30%, #FFE38A, #FFB020 60%, #E07A00)", border: "7px solid #FFFFFF", boxShadow: "0 6px 0 rgba(60,30,8,0.35)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: BALOO, fontWeight: 800, fontSize: 54, color: "#FFFFFF", WebkitTextStroke: "8px #8A4A00", paintOrder: "stroke fill", paddingTop: 6 }}>
        {num}
      </div>
    </div>
  );
};

// balonul cu sunetul („MUUU!”), lângă capul personajului
const SoundBubble: React.FC<{ text: string; at: number; out: number; amp: number[]; x: number; y: number; view: [number, number] }> = ({ text, at, out, amp, x, y, view }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (f < at || f >= out) return null;
  const k = sp(f - at, fps, 8, 260, 0.5);
  const gone = clamp01((f - (out - 6)) / 6);
  const a = amp[f - at] ?? 0;
  const len = Array.from(text).length;
  const size = Math.min(84, Math.floor(460 / (len * 0.62)));
  const w = len * size * 0.66 + 84; // lățimea estimată a balonului: nu iese din ecran
  const left = Math.max(view[0] + 24, Math.min(x, view[1] - 24 - w));
  return (
    <div style={{ position: "absolute", left, top: y, transformOrigin: "0% 100%", transform: `scale(${((0.3 + 0.7 * k) * (1 + 0.1 * a) * (1 - 0.4 * gone)).toFixed(4)}) rotate(${(-6 + 4 * Math.sin(f * 0.5)).toFixed(2)}deg)`, opacity: 1 - gone }}>
      <div style={{ position: "relative", padding: "16px 34px 8px", borderRadius: 70, background: "#FFFFFF", border: "8px solid #2B1A0E", boxShadow: "0 10px 0 rgba(43,26,14,0.25)", fontFamily: BALOO, fontWeight: 800, fontSize: size, lineHeight: 1.1, color: "#FF4458", whiteSpace: "nowrap" }}>
        {text}
        <svg width={70} height={60} style={{ position: "absolute", left: 18, bottom: -52, overflow: "visible" }}>
          <path d="M 6 0 L 0 52 L 46 0 Z" fill="#FFFFFF" stroke="#2B1A0E" strokeWidth={8} strokeLinejoin="round" />
          <rect x={4} y={-12} width={46} height={14} fill="#FFFFFF" />
        </svg>
      </div>
    </div>
  );
};

// abțibildurile celor întâlniți (sus): un cerc gol cu „?”, apoi personajul care sare înăuntru
const Stickers: React.FC<{ items: ParadeItem[]; rs: Round[]; show: number; cy: number; tv?: boolean }> = ({ items, rs, show, cy, tv }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (show <= 0) return null;
  const n = items.length;
  const S = tv ? 84 : 74;
  const gap = tv ? Math.min(104, 1100 / n) : Math.min(88, 880 / n);
  const x0 = (tv ? TV_W / 2 : 540) - ((n - 1) * gap) / 2;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, width: tv ? TV_W : 1080, height: tv ? TV_H : 1920, opacity: show }}>
      {items.map((it, i) => {
        const r = rs[i];
        const k = sp(f - r.nAt - 2, fps, 9, 220, 0.5); // abțibildul se lipește când aflăm cine e
        const cx = x0 + i * gap;
        return (
          <div key={i} style={{ position: "absolute", left: cx - S / 2, top: cy - S / 2, width: S, height: S }}>
            <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: "rgba(255,255,255,0.55)", border: "5px solid rgba(255,255,255,0.95)", boxShadow: "0 5px 0 rgba(43,26,14,0.22)" }} />
            {k < 0.98 ? <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: BALOO, fontWeight: 800, fontSize: 40, color: "#FFFFFF", WebkitTextStroke: "6px rgba(43,26,14,0.55)", paintOrder: "stroke fill", opacity: 1 - k, paddingTop: 4 }}>?</div> : null}
            {k > 0 ? (
              <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: `radial-gradient(circle at 40% 35%, #FFFFFF, ${mix(it.color, "#FFFFFF", 0.55)})`, border: `5px solid ${mix(it.color, "#FFFFFF", 0.1)}`, transform: `scale(${k.toFixed(4)})`, overflow: "hidden" }}>
                {it.vec ? (
                  <VecHead vec={it.vec} pose={{ f: f + i * 9, walk: 0, talk: 0, act: 0, look: [0, 0.1], seed: i + 3, id: `s${i}` }} />
                ) : (
                  <Img src={staticFile(it.img)} style={{ position: "absolute", left: "50%", bottom: -4, height: "96%", transform: "translateX(-50%)" }} />
                )}
              </div>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

const Sparkles: React.FC<{ at: number; x: number; y: number; color: string; seed: number; n?: number; life?: number }> = ({ at, x, y, color, seed, n = 30, life = 34 }) => {
  const f = useCurrentFrame();
  const l = f - at;
  if (l < 0 || l > life) return null;
  const R = rnd(seed);
  const cols = ["#FFF6C2", "#FFD93B", color, "#FFFFFF", mix(color, "#FFFFFF", 0.4)];
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      <circle cx={x} cy={y} r={140 + l * 17} fill="none" stroke="#fff" strokeWidth={Math.max(0, 15 - l * 1.2)} opacity={Math.max(0, 1 - l / 13)} />
      {Array.from({ length: n }).map((_, i) => {
        const a = R() * Math.PI * 2;
        const v = 9 + R() * 16;
        const px = x + Math.cos(a) * v * l * (1 - l / 90);
        const py = y + Math.sin(a) * v * l * (1 - l / 90) + 0.4 * l * l;
        const w = 10 + R() * 15;
        const op = l > life - 12 ? (life - l) / 12 : 1;
        const rot = R() * 90 + l * 8;
        if (i % 3 === 0) return <path key={i} d="M 0 -1 L 0.28 -0.28 L 1 0 L 0.28 0.28 L 0 1 L -0.28 0.28 L -1 0 L -0.28 -0.28 Z" fill={cols[i % 2]} transform={`translate(${px} ${py}) scale(${w}) rotate(${rot})`} opacity={op} />;
        return <circle key={i} cx={px} cy={py} r={w / 2.4} fill={cols[i % cols.length]} opacity={op} />;
      })}
    </svg>
  );
};

const Confetti: React.FC<{ at: number; seed: number; until: number; tv?: boolean }> = ({ at, seed, until, tv }) => {
  const f = useCurrentFrame();
  const l = f - at;
  if (l < 0 || f >= until) return null;
  const fade = 1 - clamp01((f - (until - 14)) / 14);
  const R = rnd(seed);
  const cols = ["#FFD93B", "#FF6B90", "#3DDC84", "#7FCBF0", "#B9A4F0", "#FFFFFF", "#FF9A1F"];
  return (
    <svg viewBox={tv ? `0 0 ${TV_W} ${TV_H}` : "0 0 1080 1920"} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
      {Array.from({ length: tv ? 120 : 96 }).map((_, i) => {
        const x0 = R() * (tv ? TV_W : 1080);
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

// inimioare care urcă deasupra fiecărui prieten în pauza „care ți-a plăcut?”
const Heart: React.FC<{ x: number; y: number; at: number; size: number }> = ({ x, y, at, size }) => {
  const f = useCurrentFrame();
  const l = f - at;
  if (l < 0 || l > 40) return null;
  const k = clamp01(l / 6);
  const op = l > 28 ? (40 - l) / 12 : 1;
  return (
    <svg width={size} height={size} viewBox="-50 -46 100 92" style={{ position: "absolute", left: x - size / 2, top: y - size / 2 - l * 2.2, transform: `scale(${(0.4 + 0.6 * k).toFixed(3)}) rotate(${(8 * Math.sin(l * 0.3)).toFixed(1)}deg)`, opacity: op }}>
      <path d="M 0 40 C -60 0 -48 -44 -16 -40 C -6 -39 0 -30 0 -24 C 0 -30 6 -39 16 -40 C 48 -44 60 0 0 40 Z" fill="#FF4F7B" stroke="#FFFFFF" strokeWidth={8} />
      <ellipse cx={-20} cy={-22} rx={9} ry={6} fill="#FFFFFF" opacity={0.7} />
    </svg>
  );
};

const DRAW_ORDER = [8, 9, 6, 7, 5, 3, 4, 1, 2, 0];

export const ParadeShow: React.FC<ParadeProps> = (p) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const plan = paradePlan(p);
  const { introAt, scatter, rs, o0, favAt, think, byeAt, total } = plan;
  const n = p.items.length;
  const L = p.tv ? TV : VERT;
  const beat = p.music.period * FPS;
  const phase = (((f - p.music.offset * FPS) / beat) % 1 + 1) % 1;
  const beatHop = Math.pow(Math.max(0, Math.sin(phase * Math.PI)), 3);

  const tvT = p.tv ? tvTitle(p.title) : null;
  const size = titleSize(p.title);
  const signH = Math.round(p.title.length * size * 1.02 + 54);
  const stickersY = tvT ? tvT.top + tvT.h + 66 : 236 + signH + 70;

  // —— fundalul: zoom foarte lent spre capătul cărării ——
  const zoom = 1 + 0.07 * (f / Math.max(1, total));

  // —— coada de pe cărare (început și sfârșit) ——
  const queueFig = (i: number) => {
    const it = p.items[i];
    const q = queue(i, n, L);
    let x = q.x;
    let y = q.y;
    let rot = 0;
    let sy = 1;
    let vis = true;
    const side = q.side;
    // început: stau la coadă, sar pe ritm, apoi o iau la fugă în lateral
    if (f < o0) {
      const l = f - scatter - i * 1.2;
      if (l > 14) vis = false;
      else if (l > 0) {
        const u = clamp01(l / 14);
        x += side * L.run * easeInOut(u);
        y -= 90 * Math.sin(u * Math.PI);
        rot = side * 14 * u;
      } else {
        y -= 14 * beatHop * (q.h / 300);
        sy = 1 - 0.03 * beatHop;
      }
    } else {
      // sfârșit: vin înapoi din lateral, pe rând
      const l = f - o0 - i * 2.4;
      if (l < 0) vis = false;
      else if (l < 16) {
        const u = clamp01(l / 16);
        x += side * L.run * (1 - easeOut(u));
        y -= 110 * Math.sin(u * Math.PI);
        rot = side * 10 * (1 - u);
      } else {
        const lw = f - favAt - i * 4; // valul de sărituri după întrebare
        if (lw >= 0 && lw < 12) y -= 46 * Math.sin((lw / 12) * Math.PI) * (q.h / 300);
        const lb = f - byeAt - i * 1.5; // la „pa-pa!” sar toți
        if (lb >= 0 && lb < 14) y -= 70 * Math.sin((lb / 14) * Math.PI) * (q.h / 300);
        y -= 8 * beatHop * (q.h / 300);
        sy = 1 - 0.025 * beatHop;
      }
    }
    if (!vis) return null;
    if (it.vec) {
      const moving = f < o0 ? f - scatter - i * 1.2 > 0 : f - o0 - i * 2.4 < 16;
      // la coadă se uită spre Blup (jos, la mijloc) și din când în când spre copil
      const glance = Math.sin(f * 0.031 + i * 1.7) > 0.55;
      const look: [number, number] = glance ? [0, 0.1] : [x < L.hostLine.x - 20 ? 0.5 : x > L.hostLine.x + 20 ? -0.5 : 0, 0.45];
      // +30 la cadre: nimeni nu clipește în primele cadre (coperta clipului e cadrul 0)
      return <VecFigure key={`q${i}`} vec={it.vec} x={x} y={y} h={q.h} rot={rot} sy={sy} sx={2 - sy} pose={{ f: f + i * 5 + 30, walk: moving ? 1 : 0, talk: 0, act: 0, look, seed: i, id: `q${i}` }} />;
    }
    return <Figure key={`q${i}`} img={it.img} aspect={it.aspect} x={x} y={y} h={q.h} rot={rot} sy={sy} sx={2 - sy} />;
  };
  const showQueue = f < scatter + 30 || f >= o0;

  // —— prietenul (sau prietenii) de pe cărare în timpul paradei ——
  const walkers: React.ReactNode[] = [];
  rs.forEach((r, i) => {
    if (f < r.e0 || f >= r.x1) return;
    const it = p.items[i];
    let x: number;
    let y: number;
    let h: number;
    let rot = 0;
    let sx = 1;
    let sy = 1;
    // pentru prietenii desenați: mersul (picioarele), gura pe sunet, gestul lui, încotro se uită
    const pose: Pose = { f, walk: 0, talk: 0, act: 0, look: [0, 0.1], seed: i, id: `w${i}` };
    const vecK = it.vec ? 0.4 : 1; // ei pășesc cu picioarele, deci sar mai puțin
    if (f < r.arr) {
      const u = clamp01((f - r.e0) / WALK);
      const z = Z_FAR + (1 - Z_FAR) * easeOut(u);
      const d = atDepth(z, FRONT_X + 40 * Math.sin(u * Math.PI));
      const step = Math.sin(((f - r.e0) / 7) * Math.PI);
      x = d.x;
      h = d.h;
      y = d.y - Math.abs(step) * 26 * (h / FRONT_H) * vecK;
      rot = step * 6 * vecK;
      pose.walk = 1;
    } else if (f < r.x0) {
      x = FRONT_X;
      y = FRONT_Y;
      h = FRONT_H;
      const l = f - r.arr;
      if (l < 12) y -= 80 * Math.sin((l / 12) * Math.PI); // săritura la sosire
      const land = f - r.arr - 12;
      if (land >= 0 && land < 10) {
        const s = Math.sin((land / 10) * Math.PI) * Math.exp(-land / 6);
        sy = 1 - 0.13 * s;
        sx = 1 + 0.09 * s;
      }
      // își face sunetul: „vorbește” cu tot corpul
      if (it.sound && f >= r.sAt && f < r.sEnd) {
        const a = it.sound.amp[f - r.sAt] ?? 0;
        sy *= 1 + 0.08 * a * vecK;
        sx *= 1 - 0.03 * a * vecK;
        rot = 4 * Math.sin((f - r.sAt) * 0.9) * a * vecK;
        pose.talk = a;
        pose.look = [0, 0.05];
      } else if (f >= r.nAt && f < r.nEnd + 4) {
        rot = 2.5 * Math.sin((f - r.nAt) * 0.35); // se prezintă
        pose.look = [-0.75, 0.3]; // se uită la Blup, care îi spune numele
      } else if (r.qAt >= 0 && f >= r.arr + 12 && f < r.nAt) {
        rot = 2 * Math.sin((f - r.arr) * 0.2); // „ghici cine sunt?”: se leagănă și se uită la copil
        pose.look = [0.12 * Math.sin(f * 0.08), 0.05];
      }
      if (it.sound && f >= r.sAt - 4) pose.act = clamp01((f - r.sAt + 4) / 6) * (1 - clamp01((f - r.sEnd) / 10));
      sy *= 1 + 0.012 * Math.sin(f * 0.22);
    } else {
      const u = clamp01((f - r.x0) / EXIT);
      const step = Math.sin(((f - r.x0) / 6) * Math.PI);
      x = FRONT_X + r.dir * L.exit * easeInOut(u);
      h = FRONT_H * (1 - 0.08 * u);
      y = FRONT_Y - Math.abs(step) * 24 * vecK;
      rot = r.dir * 7 * vecK + step * 4 * vecK;
      pose.walk = 1;
      pose.look = [r.dir * 0.8, 0.1];
    }
    walkers.push(it.vec ? <VecFigure key={`w${i}`} vec={it.vec} x={x} y={y} h={h} rot={rot} sx={sx} sy={sy} pose={pose} /> : <Figure key={`w${i}`} img={it.img} aspect={it.aspect} x={x} y={y} h={h} rot={rot} sx={sx} sy={sy} />);
  });
  // cel care pleacă trece prin fața celui care vine
  walkers.reverse();

  // —— Blup: în fața cozii la început/sfârșit, în stânga cărării în timpul paradei ——
  const speaking: [number, SpeechTrack][] = [[introAt, p.lines.intro], ...rs.map((r, i) => [r.nAt, p.items[i].nameLine] as [number, SpeechTrack]), [favAt, p.lines.fav], ...(p.cont ? [] : [[byeAt, p.lines.bye] as [number, SpeechTrack]])];
  const askT = p.lines.ask;
  if (askT) rs.forEach((r) => speaking.push([r.qAt, askT]));
  // întrebarea (arată spre cărare), apoi pauza în care ascultă răspunsul copilului
  const asking = rs.find((r) => r.qAt >= 0 && f >= r.qAt && f < r.nAt);
  const listening = !!asking && f >= asking.qEnd;
  let talkAmp = 0;
  let talking: [number, SpeechTrack] | null = null;
  for (const [at, tr] of speaking) {
    if (f >= at && f < at + sec(tr)) {
      talkAmp = tr.amp[f - at] ?? 0;
      talking = [at, tr];
    }
  }
  const toSide = clamp01((f - scatter) / 14);
  const toFront = clamp01((f - o0 - 6) / 16);
  const sideK = f < o0 ? easeInOut(toSide) : 1 - easeInOut(toFront);
  const hx = L.hostLine.x + (L.hostX - L.hostLine.x) * sideK;
  const hy = L.hostLine.y + (L.hostY - L.hostLine.y) * sideK - 120 * Math.sin(Math.PI * (f < o0 ? toSide : toFront)) * (toSide > 0 && toSide < 1 || toFront > 0 && toFront < 1 ? 1 : 0);
  const hh = L.hostLine.h + (L.hostH - L.hostLine.h) * sideK;
  let hop = 0;
  for (const r of rs) {
    const l = f - (r.qAt >= 0 ? r.nAt : r.arr); // Blup sare de bucurie când aflăm cine e (sau când ajunge)
    if (l >= 0 && l < 12) hop = Math.max(hop, Math.sin((l / 12) * Math.PI));
  }
  const lb = f - byeAt;
  if (lb >= 0 && lb < 16) hop = Math.max(hop, Math.sin((lb / 16) * Math.PI) * 1.3);
  const hostSy = (1 + 0.07 * talkAmp) * (1 - 0.02 * beatHop);
  const hostSx = 1 - 0.035 * talkAmp;
  const hostRot = 3 * Math.sin(f * 0.6) * talkAmp + (sideK > 0.5 ? 4 : 0);

  // muzica stă jos sub voce
  const quiet: [number, number][] = speaking.map(([at, tr]) => [at, at + sec(tr)]);
  rs.forEach((r, i) => {
    const s = p.items[i].sound;
    if (s) quiet.push([r.sAt, r.sAt + sec(s)]);
    if (r.qAt >= 0) quiet.push([r.qEnd, r.nAt]); // liniște pentru răspunsul copilului
  });
  const duck = (g: number) => {
    let d = 99;
    for (const [a, b] of quiet) {
      if (g >= a - 2 && g <= b + 2) return MUSIC_UNDER;
      d = Math.min(d, g < a ? a - g : g - b);
    }
    const fade = interpolate(g, [total - 26, total], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (MUSIC_UNDER + (MUSIC_BED - MUSIC_UNDER) * clamp01((d - 2) / 8)) * fade;
  };

  const cur = rs.findIndex((r) => f >= r.arr && f < r.x0 + 4);
  const stickersOn = f < scatter ? 0 : f < o0 ? clamp01((f - scatter) / 10) : 1 - clamp01((f - o0) / 10);

  // pe lat, lumea se vede prin camera de televizor; pe verticală, direct (fără niciun element în plus)
  const cam = L.cam;
  const world = (key: string, children: React.ReactNode) =>
    cam ? (
      <div key={key} style={{ position: "absolute", left: cam.x, top: cam.y, width: 1080, height: 1920, transform: `scale(${cam.s})`, transformOrigin: "0 0" }}>
        {children}
      </div>
    ) : (
      <React.Fragment key={key}>{children}</React.Fragment>
    );

  return (
    <AbsoluteFill style={{ backgroundColor: "#8FD3F4", overflow: "hidden" }}>
      {world("lume", <>
      <AbsoluteFill style={{ transform: `scale(${zoom.toFixed(5)})`, transformOrigin: "52% 46%" }}>
        {p.scene && SCENES[p.scene] ? React.createElement(SCENES[p.scene], p.tv ? { f, wide: true } : { f }) : <Img src={staticFile(p.bg)} style={{ width: 1080, height: 1920 }} />}
      </AbsoluteFill>
      {/* steluțele de bun venit: în spatele prietenului, ca să nu-i acopere fața */}
      {rs.map((r, i) => (
        <Sparkles key={`sp${i}`} at={r.qAt >= 0 ? r.nAt : r.arr + 11} x={FRONT_X} y={FRONT_Y - FRONT_H * 0.45} color={p.items[i].color} seed={i + 5} n={p.items[i].vec ? 18 : 30} />
      ))}
      {/* coada: din spate în față, ca să se suprapună corect */}
      {showQueue ? DRAW_ORDER.filter((i) => i < n).map((i) => queueFig(i)) : null}
      {walkers}
      {/* Blup */}
      {p.host.img ? (
        <Figure img={p.host.img} aspect={p.host.aspect} x={hx} y={hy - 70 * hop} h={hh} rot={hostRot} sx={hostSx} sy={hostSy} />
      ) : (
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, overflow: cam ? "visible" : undefined }}>
          <Blup3D x={hx} y={hy} scale={hh / 380} expr={hop > 0.2 ? "excited" : listening ? "curious" : "happy"} exprStart={0} arms={hop > 0.2 ? "cheer" : listening ? "listen" : asking ? "point" : talking ? "wave" : "down"} look={listening ? [0.2, -0.1] : asking ? [0.7, -0.2] : undefined} talk={talking ? talking[1] : null} talkStart={talking ? talking[0] : 0} hop={hop} id="bp" />
        </svg>
      )}
      {cur >= 0 ? <NameSign key={`ns${cur}`} text={p.items[cur].name} num={cur + 1} at={rs[cur].arr + 1} out={rs[cur].x0} reveal={rs[cur].qAt >= 0 ? rs[cur].nAt : undefined} /> : null}
      {rs.map((r, i) => (p.items[i].sound && p.items[i].soundText ? <SoundBubble key={`sb${i}`} text={p.items[i].soundText as string} at={r.sAt} out={r.sEnd + 6} amp={p.items[i].sound?.amp ?? []} x={FRONT_X + L.bubble[0]} y={FRONT_Y - FRONT_H + L.bubble[1]} view={L.view} /> : null))}
      </>)}
      <Stickers items={p.items} rs={rs} show={stickersOn} cy={stickersY} tv={p.tv} />
      <TitleSign lines={p.title} count={p.count} tv={p.tv} />
      {world("inimi", f >= think && f < byeAt + 10
        ? p.items.map((_, i) => {
            const q = queue(i, n, L);
            return <Heart key={`h${i}`} x={q.x} y={q.y - q.h - 20} at={think + i * 4} size={Math.max(46, q.h * 0.28)} />;
          })
        : null)}
      {p.cont ? null : <Confetti at={byeAt + 2} seed={21} until={total - 2} tv={p.tv} />}

      {/* —— sunetul —— */}
      <Audio src={staticFile(p.music.src)} volume={duck} />
      <Sequence from={introAt} layout="none"><Audio src={staticFile(p.lines.intro.audio)} /></Sequence>
      <Sequence from={scatter} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.35} /></Sequence>
      {rs.map((r, i) => (
        <React.Fragment key={`a${i}`}>
          <Sequence from={r.e0 + 2} layout="none"><Audio src={staticFile("sfx/swoosh_in.wav")} volume={0.22} /></Sequence>
          <Sequence from={r.arr} layout="none"><Audio src={staticFile("kids/sfx2/spring_03.wav")} volume={0.34} /></Sequence>
          {r.qAt >= 0 && askT ? <Sequence from={r.qAt} layout="none"><Audio src={staticFile(askT.audio)} /></Sequence> : null}
          <Sequence from={r.qAt >= 0 ? r.nAt - 1 : r.arr + 11} layout="none"><Audio src={staticFile("kids/sfx2/plop_01.wav")} volume={0.42} /></Sequence>
          <Sequence from={r.qAt >= 0 ? r.nAt : r.arr + 12} layout="none"><Audio src={staticFile("sfx/sparkle.wav")} volume={0.26} /></Sequence>
          <Sequence from={r.nAt} layout="none"><Audio src={staticFile(p.items[i].nameLine.audio)} /></Sequence>
          {p.items[i].sound ? <Sequence from={r.sAt} layout="none"><Audio src={staticFile((p.items[i].sound as SpeechTrack).audio)} /></Sequence> : null}
          <Sequence from={r.x0} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.2} /></Sequence>
        </React.Fragment>
      ))}
      <Sequence from={o0} layout="none"><Audio src={staticFile("kids/sfx2/maximize_006.wav")} volume={0.36} /></Sequence>
      <Sequence from={favAt} layout="none"><Audio src={staticFile(p.lines.fav.audio)} /></Sequence>
      <Sequence from={think} layout="none"><Audio src={staticFile("kids/sfx2/question_001.wav")} volume={0.3} /></Sequence>
      {p.cont ? null : (
        <>
          <Sequence from={byeAt} layout="none"><Audio src={staticFile(p.lines.bye.audio)} /></Sequence>
          <Sequence from={byeAt + 2} layout="none"><Audio src={staticFile("kids/confetti.wav")} volume={0.36} /></Sequence>
          <Sequence from={byeAt + 4} layout="none"><Audio src={staticFile("kids/sfx2/confirmation_002.wav")} volume={0.4} /></Sequence>
        </>
      )}
    </AbsoluteFill>
  );
};
