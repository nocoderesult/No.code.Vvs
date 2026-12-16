import React from "react";
import { AbsoluteFill, Audio, Img, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { RUBIK } from "../fonts";
import { SpeechTrack } from "../character/types";
import { Blup, OUT } from "./Blup";
import { Scene, Theme } from "./scenes";

// „Ghicește umbra” cu Blup, v3 — structura emisiunilor de top pentru copii, nu doar jocul de siluete:
//  • cârlig din primul cadru (umbra intră cu „whoosh”, întrebarea mare);
//  • indiciu înainte de răspuns: sunetul obiectului („Ascultă!”) sau o lupă care arată o bucată în culori;
//  • pauza pentru răspunsul copilului (ca la Blue's Clues) + o ghicitoare greșită și amuzantă a lui Blup → „NU!”;
//  • numărătoare cu tensiune (inel, numere, crescendo), dezvăluire coregrafiată pe bătaie: flash, linii de impact,
//    obiectul sare în culori, luciu care trece peste el, confetti în culoarea obiectului, cuvântul mare, vocea;
//  • fundal tematic (oraș, junglă, mare, picnic, cer, spațiu, iarnă) cu straturi care se mișcă;
//  • contor 1/5, „ultima e cea mai grea”, recapitulare cu stele, buclă înapoi la prima umbră.
const B = 15; // o bătaie la 120 BPM

export type ShadowItem = {
  img: string;
  word: string;
  name: SpeechTrack;
  sound?: SpeechTrack | null;
  sfx?: string | null;
  color: string;
  theme: Theme;
  wrong?: { line: SpeechTrack; img: string } | null;
  cheer: SpeechTrack;
};
export type ShadowProps = {
  lang: "ro" | "en";
  items: ShadowItem[];
  hook: SpeechTrack;
  what: SpeechTrack;
  listen: SpeechTrack;
  peek: SpeechTrack;
  last: SpeechTrack;
  outro: SpeechTrack;
  text: { title: string; what: string; listen: string; peek: string; last: string; outro: string; no: string };
};

type Round = { r0: number; clue: number; wrong: number | null; cd: number; rv: number; end: number };
export const rounds = (p: ShadowProps): { rs: Round[]; outro: number; total: number } => {
  let t = 0;
  const rs = p.items.map((it) => {
    const r0 = t;
    const clue = r0 + 3 * B;
    const wrong = it.wrong ? clue + 4 * B : null;
    const cd = (wrong ?? clue + 4 * B - 3 * B) + 3 * B;
    const rv = cd + 3 * B;
    const end = rv + 5 * B;
    t = end;
    return { r0, clue, wrong, cd, rv, end };
  });
  return { rs, outro: t, total: t + 10 * B };
};
export const shadowTimeline = (p: ShadowProps) => ({ total: rounds(p).total });

const Txt: React.FC<{ text: string; at: number; y: number; size: number; color?: string; wobble?: boolean; out?: number }> = ({ text, at, y, size, color = "#fff", wobble, out }) => {
  const frame = useCurrentFrame();
  const l = frame - at;
  if (l < 0 || (out !== undefined && frame >= out)) return null;
  const fade = out !== undefined ? interpolate(frame, [out - 4, out], [1, 0], { extrapolateLeft: "clamp" }) : 1;
  const words = text.split(" ");
  return (
    <div style={{ position: "absolute", left: 50, right: 50, top: y, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 22px", opacity: fade }}>
      {words.map((w, i) => {
        const k = l - i * 2;
        const s = k < 0 ? 0 : interpolate(k, [0, 4, 8, 12], [0.3, 1.2, 0.95, 1], { extrapolateRight: "clamp" });
        const r = (i % 2 ? 1 : -1) * 3 + (wobble ? 2 * Math.sin((frame + i * 7) * 0.25) : 0);
        const d = Math.round(size / 16);
        return (
          <span key={i} style={{ fontFamily: RUBIK, fontWeight: 900, fontSize: size, lineHeight: 1.04, color, WebkitTextStroke: `${Math.round(size / 8.5)}px ${OUT}`, paintOrder: "stroke fill", transform: `scale(${s}) rotate(${r}deg)`, display: "inline-block", textShadow: `0 ${d}px 0 ${OUT}, 0 ${d * 2}px 0 rgba(27,24,32,0.35)` }}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

const rnd = (seed: number) => {
  let s = (seed * 9301 + 49297) % 233280;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
};

const Burst: React.FC<{ at: number; color: string; seed: number }> = ({ at, color, seed }) => {
  const frame = useCurrentFrame();
  const l = frame - at;
  if (l < 0 || l > 64) return null;
  const R = rnd(seed);
  const cols = [color, color, "#FFFFFF", "#FFD93B", color];
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
      {Array.from({ length: 80 }).map((_, i) => {
        const a = R() * Math.PI * 2;
        const v = 14 + R() * 32;
        const x = 540 + Math.cos(a) * v * l;
        const y = 930 + Math.sin(a) * v * l - 18 * l + 1.0 * l * l;
        const w = 12 + R() * 12;
        const rot = R() * 360 + l * (6 + R() * 12);
        const op = l > 48 ? (64 - l) / 16 : 1;
        if (i % 4 === 0) return <path key={i} d="M 0 -14 L 4 -4 L 14 0 L 4 4 L 0 14 L -4 4 L -14 0 L -4 -4 Z" fill="#FFF6C2" transform={`translate(${x} ${y}) scale(${w / 12}) rotate(${rot})`} opacity={op} />;
        return i % 3 === 0 ? <circle key={i} cx={x} cy={y} r={w / 2} fill={cols[i % cols.length]} stroke={OUT} strokeWidth={2} opacity={op} /> : <rect key={i} x={x} y={y} width={w} height={w * 1.5} rx={3} fill={cols[i % cols.length]} transform={`rotate(${rot} ${x + w / 2} ${y + w * 0.75})`} opacity={op} />;
      })}
    </svg>
  );
};

const Impact: React.FC<{ at: number }> = ({ at }) => {
  const frame = useCurrentFrame();
  const l = frame - at;
  if (l < 0 || l > 5) return null;
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
      {Array.from({ length: 36 }).map((_, i) => {
        const a = (i / 36) * Math.PI * 2;
        const r0 = 340 + (i % 3) * 30 + l * 30;
        return <line key={i} x1={540 + Math.cos(a) * r0} y1={930 + Math.sin(a) * r0} x2={540 + Math.cos(a) * 1600} y2={930 + Math.sin(a) * 1600} stroke="#fff" strokeWidth={6 + (i % 4) * 4} opacity={1 - l / 6} />;
      })}
    </svg>
  );
};

export const ShadowGame: React.FC<ShadowProps> = (p) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { rs, outro } = rounds(p);
  const n = p.items.length;
  const inOutro = frame >= outro;
  const ri = inOutro ? n - 1 : Math.max(0, rs.findIndex((r) => frame >= r.r0 && frame < r.end));
  const R = rs[ri];
  const it = p.items[ri];
  const lf = frame - R.r0;
  // camera: împingere lentă până la numărătoare, „punch” la dezvăluire
  const zoom = inOutro ? 1 : frame < R.rv ? 1 + 0.05 * Math.min(1, lf / (R.rv - R.r0)) : 1 + 0.07 * Math.exp(-(frame - R.rv) / 6);
  const shake = frame >= R.rv && frame < R.rv + 10 && !inOutro ? 9 * Math.exp(-(frame - R.rv) / 3) * Math.sin(frame * 3.1) : 0;
  // obiectul
  const appear = spring({ frame: lf, fps, config: { damping: 9, stiffness: 170, mass: 0.6 } });
  const rv = frame >= R.rv ? spring({ frame: frame - R.rv, fps, config: { damping: 6, stiffness: 190, mass: 0.55 } }) : 0;
  const color = interpolate(frame, [R.rv, R.rv + 3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const float = Math.sin((frame / B) * Math.PI) * 10;
  const squash = frame >= R.rv ? 1 + 0.18 * Math.exp(-(frame - R.rv) / 5) * Math.cos((frame - R.rv) * 0.9) : 1;
  const soundPulse = it.sound && frame >= R.clue + 18 && frame < R.clue + 18 + it.sound.duration * fps ? (it.sound.amp[frame - R.clue - 18] ?? 0) : 0;
  const objScale = (0.15 + 0.85 * appear) * (frame >= R.rv ? 0.9 + 0.1 * rv : 1) * (1 + 0.12 * soundPulse);
  const spin = frame < R.r0 + 10 ? (1 - appear) * -25 : frame >= R.rv ? 5 * Math.sin((frame - R.rv) * 0.33) * Math.exp(-(frame - R.rv) / 18) : 2 * Math.sin(frame * 0.07);
  const peeking = !it.sound && frame >= R.clue + 8 && frame < R.clue + 4 * B;
  const pk = interpolate(frame, [R.clue + 8, R.clue + 4 * B], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const pkx = 0.32 + 0.36 * pk;
  const pky = 0.38 + 0.2 * Math.sin(pk * Math.PI);
  const shine = frame >= R.rv + 6 ? interpolate(frame, [R.rv + 6, R.rv + 22], [-0.5, 1.5], { extrapolateRight: "clamp" }) : -1;
  const cdNum = frame >= R.cd && frame < R.rv ? 3 - Math.floor((frame - R.cd) / B) : null;
  const ring = interpolate(frame, [R.cd, R.rv], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  // Blup: gazda — se uită, ascultă, ghicește greșit (se rușinează), numără, sare de bucurie
  const wrongOn = R.wrong !== null && frame >= R.wrong && frame < R.cd;
  const shy = R.wrong !== null && frame >= R.wrong + 30 && frame < R.cd ? 1 : 0;
  const blupHop = inOutro
    ? Math.abs(Math.sin(((frame - outro) / B) * Math.PI)) * 50
    : frame >= R.rv
      ? Math.abs(Math.sin(((frame - R.rv) / B) * Math.PI)) * 70 * Math.exp(-(frame - R.rv) / 50)
      : frame >= R.cd
        ? Math.abs(Math.sin(((frame - R.cd) / B) * Math.PI * 2)) * 14
        : 0;
  // ce spune Blup acum
  const voices: [number, SpeechTrack][] = [];
  p.items.forEach((x, i) => {
    const r = rs[i];
    voices.push([r.r0 + 6, i === 0 ? p.hook : i === n - 1 ? p.last : p.what]);
    voices.push([r.clue, x.sound ? p.listen : p.peek]);
    if (x.wrong && r.wrong !== null) voices.push([r.wrong, x.wrong.line]);
    voices.push([r.rv + 6, x.name]);
    voices.push([r.rv + 6 + Math.round(x.name.duration * fps) + 3, x.sound ?? x.cheer]);
  });
  voices.push([outro + B, p.outro]);
  const soundStarts = p.items.map((x, i) => (x.sound ? rs[i].clue + 18 : -1));
  p.items.forEach((x, i) => {
    if (x.sound) voices.push([soundStarts[i], x.sound]);
  });
  const talking = [...voices].sort((u, v) => u[0] - v[0]).reverse().find(([s, t]) => frame >= s && frame < s + t.duration * fps);
  const duck = (f: number) => (voices.some(([s, t]) => f >= s - 3 && f < s + t.duration * fps + 4) || soundStarts.some((s, i) => s >= 0 && f >= s && f < s + (p.items[i].sound?.duration ?? 0) * fps) ? 0.09 : 0.2);
  const impacts = [...rs.map((r) => r.rv), outro + 6];
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${shake}px, ${shake * 0.6}px) scale(${zoom})` }}>
        <Scene theme={inOutro ? "sky" : it.theme} frame={frame} />
        {/* focus: raze care se rotesc în spatele obiectului, estompate spre margini */}
        {!inOutro ? (
          <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
            <defs>
              <radialGradient id="rayfade" cx="0.5" cy="0.5" r="0.5">
                <stop offset="0" stopColor="#fff" stopOpacity="1" />
                <stop offset="0.7" stopColor="#fff" stopOpacity="0.5" />
                <stop offset="1" stopColor="#fff" stopOpacity="0" />
              </radialGradient>
              <mask id="raymask">
                <circle cx={540} cy={930} r={620} fill="url(#rayfade)" />
              </mask>
              <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5">
                <stop offset="0" stopColor="#fff" stopOpacity="0.95" />
                <stop offset="0.6" stopColor="#fff" stopOpacity="0.5" />
                <stop offset="1" stopColor="#fff" stopOpacity="0" />
              </radialGradient>
            </defs>
            <g mask="url(#raymask)" opacity={0.42}>
              <g transform={`translate(540 930) rotate(${frame * 0.4})`}>
                {Array.from({ length: 16 }).map((_, i) => {
                  const a0 = (i / 16) * Math.PI * 2;
                  const a1 = a0 + Math.PI / 16;
                  return <path key={i} d={`M 0 0 L ${Math.cos(a0) * 900} ${Math.sin(a0) * 900} L ${Math.cos(a1) * 900} ${Math.sin(a1) * 900} Z`} fill="#fff" />;
                })}
              </g>
            </g>
            <circle cx={540} cy={930} r={420} fill="url(#halo)" />
            {frame >= R.cd && frame < R.rv ? (
              <>
                <circle cx={540} cy={930} r={360} fill="none" stroke="#fff" strokeWidth={24} opacity={0.7} />
                <circle cx={540} cy={930} r={360} fill="none" stroke={it.color} strokeWidth={24} strokeLinecap="round" strokeDasharray={`${2 * Math.PI * 360 * ring} 9999`} transform="rotate(-90 540 930)" />
              </>
            ) : null}
          </svg>
        ) : null}
        {!inOutro ? (
          <div style={{ position: "absolute", left: 540 - 290, top: 930 - 290 + float, width: 580, height: 580, transform: `scale(${objScale * (2 - squash)}, ${objScale * squash}) rotate(${spin}deg)` }}>
            <Img src={staticFile(it.img)} style={{ width: "100%", height: "100%", position: "absolute", filter: "brightness(0) drop-shadow(0 0 12px rgba(255,255,255,0.95)) drop-shadow(0 0 3px #fff)", opacity: 1 - color }} />
            {peeking ? (
              <Img src={staticFile(it.img)} style={{ width: "100%", height: "100%", position: "absolute", WebkitMaskImage: `radial-gradient(circle at ${pkx * 100}% ${pky * 100}%, #000 0 108px, transparent 112px)`, maskImage: `radial-gradient(circle at ${pkx * 100}% ${pky * 100}%, #000 0 108px, transparent 112px)` }} />
            ) : null}
            <Img src={staticFile(it.img)} style={{ width: "100%", height: "100%", position: "absolute", opacity: color, filter: "drop-shadow(0 20px 16px rgba(0,0,0,0.3))" }} />
            {shine > -0.5 && shine < 1.5 ? (
              <div style={{ position: "absolute", inset: 0, WebkitMaskImage: `url(${staticFile(it.img)})`, WebkitMaskSize: "100% 100%", maskImage: `url(${staticFile(it.img)})`, maskSize: "100% 100%", background: `linear-gradient(115deg, transparent ${(shine - 0.15) * 100}%, rgba(255,255,255,0.75) ${shine * 100}%, transparent ${(shine + 0.15) * 100}%)` }} />
            ) : null}
            {peeking ? (
              <svg viewBox="0 0 580 580" style={{ position: "absolute", inset: 0, overflow: "visible" }}>
                <circle cx={pkx * 580} cy={pky * 580} r={112} fill="none" stroke={OUT} strokeWidth={16} />
                <circle cx={pkx * 580} cy={pky * 580} r={112} fill="none" stroke="#FFD93B" strokeWidth={8} />
                <line x1={pkx * 580 + 80} y1={pky * 580 + 80} x2={pkx * 580 + 170} y2={pky * 580 + 170} stroke={OUT} strokeWidth={34} strokeLinecap="round" />
                <line x1={pkx * 580 + 80} y1={pky * 580 + 80} x2={pkx * 580 + 170} y2={pky * 580 + 170} stroke="#B5651D" strokeWidth={20} strokeLinecap="round" />
                <path d={`M ${pkx * 580 - 60} ${pky * 580 - 50} Q ${pkx * 580 - 40} ${pky * 580 - 80} ${pkx * 580 - 10} ${pky * 580 - 86}`} stroke="#fff" strokeWidth={10} fill="none" strokeLinecap="round" opacity={0.8} />
              </svg>
            ) : null}
          </div>
        ) : (
          // recapitulare: toate obiectele, cu numele dedesubt
          <div style={{ position: "absolute", left: 50, right: 50, top: 600, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "18px 30px" }}>
            {p.items.map((x, i) => {
              const k = spring({ frame: frame - outro - i * 4, fps, config: { damping: 10, stiffness: 170 } });
              return (
                <div key={i} style={{ width: 290, display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${k}) translateY(${Math.sin((frame + i * 9) * 0.2) * 8}px)` }}>
                  <Img src={staticFile(x.img)} style={{ width: 230, height: 230, filter: "drop-shadow(0 12px 10px rgba(0,0,0,0.25))" }} />
                  <span style={{ fontFamily: RUBIK, fontWeight: 900, fontSize: 42, color: "#fff", WebkitTextStroke: `6px ${OUT}`, paintOrder: "stroke fill", textAlign: "center", lineHeight: 1 }}>{x.word.toUpperCase()}</span>
                </div>
              );
            })}
          </div>
        )}
      </AbsoluteFill>
      {!inOutro ? <Impact at={R.rv} /> : null}
      {p.items.map((x, i) => (
        <Burst key={i} at={rs[i].rv + 1} color={x.color} seed={i + 7} />
      ))}
      <Burst at={outro + B + 8} color="#FFD93B" seed={41} />
      {/* ghicitoarea greșită a lui Blup: balon de gând + „NU!” */}
      {wrongOn && it.wrong ? (() => {
        const k = spring({ frame: frame - (R.wrong ?? 0), fps, config: { damping: 10, stiffness: 160 } });
        const stamp = frame >= (R.wrong ?? 0) + 30 ? spring({ frame: frame - (R.wrong ?? 0) - 30, fps, config: { damping: 8, stiffness: 220 } }) : 0;
        return (
          <>
            <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
              <g transform={`translate(330 1200) scale(${k})`}>
                <circle cx={-40} cy={150} r={14} fill="#fff" stroke={OUT} strokeWidth={6} />
                <circle cx={-10} cy={105} r={22} fill="#fff" stroke={OUT} strokeWidth={6} />
                <ellipse cx={90} cy={-20} rx={190} ry={150} fill="#fff" stroke={OUT} strokeWidth={8} />
              </g>
            </svg>
            <Img src={staticFile(it.wrong.img)} style={{ position: "absolute", left: 420 - 120 * k, top: 1180 - 120 * k, width: 240 * k, height: 240 * k }} />
            {stamp > 0 ? (
              <div style={{ position: "absolute", left: 0, right: 0, top: 1060, display: "flex", justifyContent: "center", transform: `scale(${0.4 + 0.6 * stamp}) rotate(-12deg)` }}>
                <span style={{ fontFamily: RUBIK, fontWeight: 900, fontSize: 210, color: "#FF3B30", WebkitTextStroke: `20px ${OUT}`, paintOrder: "stroke fill", textShadow: `0 12px 0 ${OUT}` }}>{p.text.no}</span>
              </div>
            ) : null}
          </>
        );
      })() : null}
      {/* textele, în zona sigură de sus */}
      {!inOutro ? (
        <>
          <div style={{ position: "absolute", left: 70, top: 296, padding: "8px 26px", borderRadius: 40, background: "#fff", border: `6px solid ${OUT}`, fontFamily: RUBIK, fontWeight: 900, fontSize: 50, color: OUT, boxShadow: `0 8px 0 ${OUT}` }}>
            {ri + 1}/{n}
          </div>
          {lf < 3 * B ? <Txt text={ri === 0 ? p.text.title : ri === n - 1 ? p.text.last : p.text.what} at={R.r0 + 2} y={410} size={ri === n - 1 ? 100 : 120} color={ri === n - 1 ? "#FFD93B" : "#fff"} wobble out={R.clue} /> : null}
          {frame >= R.clue && frame < (R.wrong ?? R.cd) ? <Txt text={it.sound ? p.text.listen : p.text.peek} at={R.clue + 1} y={410} size={118} color="#FFD93B" wobble out={R.wrong ?? R.cd} /> : null}
          {cdNum !== null ? <Txt key={cdNum} text={String(cdNum)} at={R.cd + (3 - cdNum) * B} y={340} size={260} color={["#35D07F", "#FFD93B", "#FF4D6D"][cdNum - 1]} /> : null}
          {frame >= R.rv + 1 ? <Txt text={it.word.toUpperCase()} at={R.rv + 1} y={390} size={it.word.length > 14 ? 100 : it.word.length > 9 ? 116 : 136} /> : null}
        </>
      ) : (
        <>
          <Txt text={p.text.outro} at={outro + B} y={330} size={108} wobble />
          <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
            {[0, 1, 2, 3, 4].map((i) => {
              const k = spring({ frame: frame - outro - B * 2 - i * 4, fps, config: { damping: 8, stiffness: 200 } });
              return <path key={i} d="M 0 -50 L 14 -16 L 50 -14 L 22 8 L 31 44 L 0 24 L -31 44 L -22 8 L -50 -14 L -14 -16 Z" fill="#FFD93B" stroke={OUT} strokeWidth={7} strokeLinejoin="round" transform={`translate(${300 + i * 120} 1240) scale(${k}) rotate(${(i - 2) * 6})`} />;
            })}
          </svg>
        </>
      )}
      <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <Blup from="blob" to="blob" morphStart={0} dark={0} impacts={impacts} talk={talking ? talking[1] : null} talkStart={talking ? talking[0] : 0} x={inOutro ? 540 : 225} y={inOutro ? 1430 : 1455} scale={inOutro ? 0.9 : 0.6 - 0.06 * shy} hop={blupHop} tilt={!inOutro && frame < R.rv ? (it.sound && frame >= R.clue ? 12 : 7 * Math.sin(frame * 0.08)) : 0} seed={3} />
      </svg>
      {/* vignetă discretă: ochiul merge spre centru */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 48%, transparent 55%, rgba(0,0,0,0.22) 100%)", pointerEvents: "none" }} />
      {frame >= R.rv && frame < R.rv + 2 && !inOutro ? <AbsoluteFill style={{ background: "#fff" }} /> : null}
      {frame >= outro + 10 * B - 8 ? (
        <AbsoluteFill style={{ background: "#fff", opacity: interpolate(frame, [outro + 10 * B - 8, outro + 10 * B], [0, 0.9]) }} />
      ) : null}
      {/* sunet: tema (coborâtă sub voce), efecte pe bătăi, vocea lui Blup */}
      <Audio src={staticFile("kids/m/theme.wav")} loop volume={duck} />
      {p.items.map((x, i) => {
        const r = rs[i];
        return (
          <React.Fragment key={i}>
            <Sequence from={r.r0} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.6} /></Sequence>
            <Sequence from={r.r0 + 2} layout="none"><Audio src={staticFile("kids/m/magic.wav")} volume={0.55} /></Sequence>
            {r.wrong !== null ? <Sequence from={r.wrong + 30} layout="none"><Audio src={staticFile("kids/m/buzzer.wav")} volume={0.6} /></Sequence> : null}
            <Sequence from={r.cd} layout="none"><Audio src={staticFile("kids/m/tick.wav")} volume={0.8} /></Sequence>
            <Sequence from={r.cd + B} layout="none"><Audio src={staticFile("kids/m/tick.wav")} volume={0.8} /></Sequence>
            <Sequence from={r.cd + 2 * B} layout="none"><Audio src={staticFile("kids/m/tock.wav")} volume={0.8} /></Sequence>
            <Sequence from={r.cd} layout="none"><Audio src={staticFile("kids/m/riser.wav")} volume={0.45} /></Sequence>
            <Sequence from={r.rv} layout="none"><Audio src={staticFile("kids/m/hit.wav")} volume={0.75} /></Sequence>
            <Sequence from={r.rv + 3} layout="none"><Audio src={staticFile("kids/m/correct.wav")} volume={0.4} /></Sequence>
            <Sequence from={r.rv + 1} layout="none"><Audio src={staticFile("kids/confetti.wav")} volume={0.45} /></Sequence>
            {x.sfx ? <Sequence from={r.rv + 6 + Math.round(x.name.duration * fps) + 2} layout="none"><Audio src={staticFile(x.sfx)} volume={0.55} /></Sequence> : null}
          </React.Fragment>
        );
      })}
      {voices.map(([s, t], i) => (
        <Sequence key={i} from={s} layout="none"><Audio src={staticFile(t.audio)} /></Sequence>
      ))}
      <Sequence from={outro + B + 8} layout="none"><Audio src={staticFile("kids/m/applause.wav")} volume={0.45} /></Sequence>
    </AbsoluteFill>
  );
};
