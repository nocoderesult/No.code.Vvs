import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { RUBIK } from "../fonts";
import { SpeechTrack } from "../character/types";
import { Blup, OUT, mix } from "./Blup";
import { ShapeName } from "./shapes";
import TRACKS from "./tracks.json";

// „Ghicește în ce se transformă Blup!” — format bazat pe cercetare: ghicitori/siluete (cel mai mare „lift” pe YouTube
// și TikTok, „Alege silueta” are 124 mil. de vizualizări în RO), vehicule, mâncare, momente senzoriale pe negru cu
// reflector (Hey Bear), fundaluri plate în culorile măsurate (Hey Duggee). Tăieturi seci pe ritm, un singur accent pe cadru.

type Lang = "ro" | "en";
type Tracks = Record<string, SpeechTrack & { marks?: number[] }>;
const T = TRACKS as unknown as Record<Lang, Tracks>;
const FPS = 30;
const f = (s: number) => Math.round(s * FPS);
// paleta măsurată din referințe (style pack „kids2d”)
const BG: Record<string, string> = { intro: "#F5CE46", truck: "#89AADC", banana: "#E98ED7", dino: "#F5CE46", rocket: "#2B2D6E", outro: "#82C7C5" };
const WORDS: Record<Lang, Record<string, string>> = {
  ro: { intro: "GHICEȘTE!", truck: "MAȘINA DE POMPIERI!", banana: "O BANANĂ!", dino: "DINOZAURUL!", rocket: "O RACHETĂ!", q: "AI GHICIT?", bravo: "BRAVO!" },
  en: { intro: "GUESS!", truck: "A FIRE TRUCK!", banana: "A BANANA!", dino: "A DINOSAUR!", rocket: "A ROCKET!", q: "DID YOU GUESS?", bravo: "GREAT JOB!" },
};
const SFX: Record<string, string> = { truck: "siren", banana: "chomp", dino: "roar", rocket: "whoosh_dark" };

export type GuessProps = { lang: Lang; rounds: ShapeName[] };

export const guessTimeline = ({ lang, rounds }: GuessProps) => {
  const tr = T[lang];
  const intro = { drop: 14, voice: 18, end: Math.max(70, 18 + f(tr.intro.duration) + 12) };
  let t = intro.end;
  const rs = rounds.map((shape) => {
    const S = t;
    const morph = S + 8;
    const count = S + 40;
    const reveal = count + f(tr.count.duration) + 10;
    const end = reveal + Math.max(66, 6 + f(tr[shape].duration) + 36);
    t = end;
    return { shape, S, morph, count, reveal, end };
  });
  const outro = { start: t, voice: t + 16, end: t + 16 + f(tr.outro.duration) + 44 };
  return { intro, rounds: rs, outro, total: outro.end };
};

const Word: React.FC<{ text: string; at: number; y: number; size: number; color?: string }> = ({ text, at, y, size, color = "#fff" }) => {
  const frame = useCurrentFrame();
  const l = frame - at;
  if (l < 0) return null;
  const words = text.split(" ");
  return (
    <div style={{ position: "absolute", left: 60, right: 60, top: y, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "0 24px" }}>
      {words.map((w, i) => {
        const k = l - i * 3;
        const s = k < 0 ? 0 : interpolate(k, [0, 4, 8, 12], [0.2, 1.22, 0.94, 1], { extrapolateRight: "clamp" });
        return (
          <span key={i} style={{ fontFamily: RUBIK, fontWeight: 900, fontSize: size, lineHeight: 1.05, color, WebkitTextStroke: `${Math.round(size / 9)}px ${OUT}`, paintOrder: "stroke fill", transform: `scale(${s}) rotate(${(i % 2 ? 1 : -1) * 3}deg)`, display: "inline-block", textShadow: `0 ${Math.round(size / 12)}px 0 rgba(0,0,0,0.25)` }}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

const Confetti: React.FC<{ at: number; seed: number }> = ({ at, seed }) => {
  const frame = useCurrentFrame();
  const l = frame - at;
  if (l < 0 || l > 60) return null;
  const cols = ["#FF4D6D", "#FFD93B", "#35D07F", "#3B82F6", "#E98ED7", "#FFFFFF"];
  let s = seed * 9301 + 49297;
  const rnd = () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
      {Array.from({ length: 70 }).map((_, i) => {
        const a = rnd() * Math.PI * 2;
        const v = 18 + rnd() * 30;
        const x = 540 + Math.cos(a) * v * l;
        const y = 1050 + Math.sin(a) * v * l - 22 * l + 1.1 * l * l;
        const r = rnd() * 360 + l * 14;
        return <rect key={i} x={x} y={y} width={16} height={26} fill={cols[i % cols.length]} transform={`rotate(${r} ${x + 8} ${y + 13})`} opacity={l > 45 ? (60 - l) / 15 : 1} />;
      })}
    </svg>
  );
};

export const GuessEpisode: React.FC<GuessProps> = (props) => {
  const frame = useCurrentFrame();
  const tl = guessTimeline(props);
  const tr = T[props.lang];
  const W = WORDS[props.lang];
  // starea lui Blup și a scenei la cadrul curent
  let from: ShapeName = "blob";
  let to: ShapeName = "blob";
  let morphStart = 0;
  let dark = 0;
  let bg = BG.intro;
  let spot = 0;
  let hop = 0;
  let driveX = 0;
  let tilt = 0;
  let flash = 0;
  let siren = false;
  let flame = false;
  const impacts = [tl.intro.drop];
  let dropY = 0;
  if (frame < tl.intro.drop) dropY = -1500 * (1 - (frame / tl.intro.drop) ** 2);
  let prev: ShapeName = "blob";
  for (const r of tl.rounds) {
    impacts.push(r.reveal);
    if (frame >= r.S) {
      from = prev;
      to = r.shape;
      morphStart = r.morph;
      const toBlack = interpolate(frame, [r.S, r.S + 6], [0, 1], { extrapolateRight: "clamp" });
      const toColor = interpolate(frame, [r.reveal + 2, r.reveal + 6], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      dark = toBlack * (1 - toColor);
      spot = dark;
      bg = frame >= r.reveal + 2 ? BG[r.shape] : mix(BG[prev === "blob" ? "intro" : prev], "#050507", toBlack);
      flash = frame >= r.reveal && frame < r.reveal + 2 ? 1 : 0;
      const c = frame - r.reveal;
      if (c > 0 && frame < r.end) {
        if (r.shape === "truck") {
          driveX = 60 * Math.sin(c * 0.09);
          siren = true;
        } else if (r.shape === "banana") {
          hop = Math.abs(Math.sin(c * 0.22)) * 40;
          tilt = 6 * Math.sin(c * 0.22);
        } else if (r.shape === "dino") {
          hop = c % 20 < 4 ? 0 : 0;
          tilt = 3 * Math.sin(c * 0.3);
        } else if (r.shape === "rocket") {
          hop = Math.min(140, c * 3) + 8 * Math.sin(c * 0.5);
          flame = true;
        }
      }
    }
    prev = r.shape;
  }
  if (frame >= tl.outro.start) {
    from = prev;
    to = "blob";
    morphStart = tl.outro.start + 4;
    dark = 0;
    bg = BG.outro;
    flame = false;
    hop = frame >= tl.outro.voice + 30 ? Math.abs(Math.sin((frame - tl.outro.voice) * 0.25)) * 30 : 0;
  }
  if (frame >= tl.outro.start) impacts.push(tl.outro.start + 10);
  const talk = (() => {
    if (frame >= tl.outro.voice) return { t: tr.outro, s: tl.outro.voice };
    for (const r of [...tl.rounds].reverse()) if (frame >= r.reveal + 6) return { t: tr[r.shape], s: r.reveal + 6 };
    return { t: tr.intro, s: tl.intro.voice };
  })();
  const cur = tl.rounds.find((r) => frame >= r.S && frame < r.end);
  const marks = tr.count.marks ?? [0, 0.35, 0.7];
  return (
    <AbsoluteFill style={{ background: bg }}>
      {/* textură discretă: cercuri plutitoare într-o nuanță mai deschisă */}
      {spot < 0.5 ? (
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {Array.from({ length: 14 }).map((_, i) => (
            <circle key={i} cx={(i * 263 + frame * (0.6 + (i % 3) * 0.3)) % 1180 - 50} cy={160 + ((i * 397) % 1500)} r={18 + (i % 4) * 14} fill="#fff" opacity={0.14} />
          ))}
        </svg>
      ) : null}
      {/* reflectorul: pe negru, ca la „Hey Bear” */}
      {spot > 0.02 ? (
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0, opacity: spot }}>
          <defs>
            <radialGradient id="spot" cx="0.5" cy="0.5" r="0.5">
              <stop offset="0" stopColor="#FFF6D6" />
              <stop offset="0.45" stopColor="#FFD166" stopOpacity="0.9" />
              <stop offset="1" stopColor="#FFD166" stopOpacity="0" />
            </radialGradient>
            <linearGradient id="cone" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#fff" stopOpacity="0.32" />
              <stop offset="1" stopColor="#fff" stopOpacity="0" />
            </linearGradient>
          </defs>
          <polygon points="430,0 650,0 960,1500 120,1500" fill="url(#cone)" />
          <ellipse cx={540} cy={1180} rx={560} ry={560} fill="url(#spot)" />
          {Array.from({ length: 22 }).map((_, i) => (
            <circle key={i} cx={300 + ((i * 131) % 480)} cy={1500 - ((i * 211 + frame * (2 + (i % 3))) % 1300)} r={3 + (i % 3)} fill="#FFF3C4" opacity={0.6} />
          ))}
        </svg>
      ) : null}
      <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
        <Blup from={from} to={to} morphStart={morphStart} dark={dark} impacts={impacts} talk={talk.t} talkStart={talk.s} x={540} y={1180 + dropY} scale={1.55} hop={hop} driveX={driveX} tilt={tilt} siren={siren} flame={flame} />
      </svg>
      {/* textele: în zona sigură de sus (fără interfața Instagram / TikTok) */}
      {frame < tl.intro.end ? <Word text={W.intro} at={tl.intro.voice} y={360} size={150} /> : null}
      {cur && frame >= cur.count && frame < cur.reveal
        ? marks.map((mk, i) => {
            const at = cur.count + f(mk);
            const nxt = i < 2 ? cur.count + f(marks[i + 1]) : cur.reveal;
            return frame >= at && frame < nxt ? <Word key={i} text={String(3 - i)} at={at} y={380} size={330} color={["#FF4D6D", "#FFD93B", "#35D07F"][i]} /> : null;
          })
        : null}
      {cur && frame >= cur.reveal + 2 ? <Word text={W[cur.shape]} at={cur.reveal + 2} y={330} size={W[cur.shape].length > 12 ? 118 : 140} /> : null}
      {frame >= tl.outro.voice ? <Word text={W.q} at={tl.outro.voice} y={330} size={120} /> : null}
      {frame >= tl.outro.voice + 26 ? <Word text={W.bravo} at={tl.outro.voice + 26} y={520} size={150} color="#FFD93B" /> : null}
      {tl.rounds.map((r, i) => (
        <Confetti key={i} at={r.reveal + 2} seed={i + 3} />
      ))}
      <Confetti at={tl.outro.voice + 26} seed={11} />
      {flash ? <AbsoluteFill style={{ background: "#fff" }} /> : null}
      {/* sunet: jingle-ul seriei încet dedesubt, efecte pe fiecare moment, vocea lui Blup */}
      <Audio src={staticFile("kids/jingle.wav")} loop volume={0.16} />
      <Sequence from={tl.intro.drop} layout="none"><Audio src={staticFile("kids/blup.wav")} /></Sequence>
      <Sequence from={tl.intro.voice} layout="none"><Audio src={staticFile(tr.intro.audio)} /></Sequence>
      {tl.rounds.map((r) => (
        <React.Fragment key={r.S}>
          <Sequence from={r.S} layout="none"><Audio src={staticFile("kids/whoosh_dark.wav")} /></Sequence>
          <Sequence from={r.morph} layout="none"><Audio src={staticFile("kids/jiggle.wav")} /></Sequence>
          <Sequence from={r.morph + 4} layout="none"><Audio src={staticFile("kids/drumroll.wav")} volume={0.7} /></Sequence>
          <Sequence from={r.count} layout="none"><Audio src={staticFile(tr.count.audio)} /></Sequence>
          {marks.map((mk, i) => (
            <Sequence key={i} from={r.count + f(mk)} layout="none"><Audio src={staticFile(i < 2 ? "kids/tick.wav" : "kids/tock.wav")} volume={0.6} /></Sequence>
          ))}
          <Sequence from={r.reveal} layout="none"><Audio src={staticFile("kids/tada.wav")} /></Sequence>
          <Sequence from={r.reveal + 2} layout="none"><Audio src={staticFile(`kids/${SFX[r.shape]}.wav`)} volume={0.8} /></Sequence>
          <Sequence from={r.reveal + 2} layout="none"><Audio src={staticFile("kids/confetti.wav")} volume={0.6} /></Sequence>
          <Sequence from={r.reveal + 6} layout="none"><Audio src={staticFile(tr[r.shape].audio)} /></Sequence>
        </React.Fragment>
      ))}
      <Sequence from={tl.outro.start + 4} layout="none"><Audio src={staticFile("kids/blup.wav")} /></Sequence>
      <Sequence from={tl.outro.voice} layout="none"><Audio src={staticFile(tr.outro.audio)} /></Sequence>
      <Sequence from={tl.outro.voice + 26} layout="none"><Audio src={staticFile("kids/tada.wav")} /></Sequence>
    </AbsoluteFill>
  );
};
