import React from "react";
import { AbsoluteFill, Audio, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { DocMax } from "../character/DocMax";
import { ExprName, SpeechTrack } from "../character/types";
import { RUBIK } from "../fonts";
import { ExprCue, FPS } from "./types";
import { Captions, Clinic, Desk, Flash, HookText, SAFE, SAFE_W, SafeOverlay } from "./ui";

// Format „TOP 8”: teaser cu #1 → #8 … #1 (clip întreg: pregătire + poantă, Doc reacționează live în bulă) →
// la fazele cele mai bune, reluare cu încetinitorul în care Doc comentează exact ce se vede → final cu întrebare.

export type Moment = {
  rank: number;
  clip: string;
  clipFrames: number;
  peakFrame: number;
  credit: string;
  react: ExprName;
  sfx: string | null;
  replay: { clip: string; frames: number; speech: SpeechTrack; expr: ExprName; cues: ExprCue[]; speed?: number } | null;
};

export type CountdownProps = {
  lang: string;
  hook: string;
  teaser: { clip: string; frames: number; react: ExprName };
  moments: Moment[];
  replayLabel: string;
  outro: { speech: SpeechTrack; expr: ExprName; cues: ExprCue[]; cta: string; handle: string };
  safeOverlay?: boolean;
};

const OUTRO_HOLD = 45;
const talkLen = (s: SpeechTrack) => Math.ceil((s.duration + 0.2) * FPS);

export const countdownTimeline = (p: CountdownProps) => {
  let f = p.teaser.frames;
  const moments = p.moments.map((m) => {
    const start = f;
    f += m.clipFrames;
    const replayStart = f;
    f += m.replay ? m.replay.frames : 0;
    return { start, replayStart, end: f };
  });
  const outroStart = f;
  f += talkLen(p.outro.speech) + OUTRO_HOLD;
  return { moments, outroStart, total: f };
};

const cueAt = (cues: ExprCue[], base: ExprName, frame: number, fps: number) => {
  const all: ExprCue[] = [{ t: 0, expr: base }, ...cues].sort((a, b) => a.t - b.t);
  let i = 0;
  for (let j = 0; j < all.length; j++) if (all[j].t * fps <= frame) i = j;
  return { expr: all[i].expr, prev: i > 0 ? all[i - 1].expr : ("idle" as ExprName), start: Math.round(all[i].t * fps) };
};

const Sfx: React.FC<{ at: number; name: string; volume?: number }> = ({ at, name, volume = 0.7 }) => (
  <Sequence from={Math.max(0, at)} durationInFrames={50} layout="none">
    <Audio src={staticFile(`sfx/${name}.wav`)} volume={volume} />
  </Sequence>
);

// Bula cu Doc Max: privește clipul, reacționează la momentul-cheie, vorbește la reluare.
const Bubble: React.FC<{
  expr: ExprName;
  prev: ExprName;
  exprStart: number;
  talk?: SpeechTrack | null;
  talkStart?: number;
  look?: { x: number; y: number } | null;
  size: number;
  popAt?: number;
  seed: number;
}> = ({ expr, prev, exprStart, talk, talkStart, look, size, popAt, seed }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 13, stiffness: 210 } });
  const pop = popAt !== undefined && frame >= popAt ? spring({ frame: frame - popAt, fps, config: { damping: 8, stiffness: 240 } }) : 0;
  return (
    <div
      style={{
        position: "absolute",
        left: SAFE.left - 14,
        top: SAFE.bottom - size - 44,
        width: size,
        height: size + 50,
        transform: `scale(${(0.55 + 0.45 * enter) * (1 + 0.13 * Math.sin(Math.min(pop, 1) * Math.PI))})`,
        transformOrigin: "30% 85%",
      }}
    >
      <div
        style={{
          width: size,
          height: size,
          borderRadius: "50%",
          overflow: "hidden",
          background: "linear-gradient(#A9DDD5, #E7F6F2)",
          border: "11px solid #fff",
          boxShadow: "0 0 0 7px #17A898, 0 16px 30px rgba(0,0,0,0.35)",
        }}
      >
        <DocMax expr={expr} prevExpr={prev} exprStart={exprStart} talk={talk} talkStart={talkStart} look={look} view="bust" seed={seed} />
      </div>
      <div
        style={{
          position: "absolute",
          left: "50%",
          bottom: 0,
          transform: "translateX(-50%) rotate(-3deg)",
          background: "#17A898",
          color: "#fff",
          fontFamily: RUBIK,
          fontWeight: 900,
          fontSize: 34,
          padding: "4px 20px",
          borderRadius: 999,
          border: "5px solid #fff",
          whiteSpace: "nowrap",
        }}
      >
        DOC MAX
      </div>
    </div>
  );
};

const RankBadge: React.FC<{ rank: number }> = ({ rank }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const k = spring({ frame, fps, config: { damping: 9, stiffness: 230 } });
  const gold = rank === 1;
  return (
    <div
      style={{
        position: "absolute",
        top: SAFE.top + 6,
        left: SAFE.left,
        width: 150,
        height: 150,
        borderRadius: "50%",
        background: gold ? "linear-gradient(#FFE27A, #F4B400)" : "#17A898",
        border: "9px solid #fff",
        boxShadow: "0 10px 0 rgba(0,0,0,0.28)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        transform: `scale(${k}) rotate(${(1 - k) * -40}deg)`,
        fontFamily: RUBIK,
        fontWeight: 900,
        fontSize: 82,
        color: gold ? "#3A2500" : "#fff",
        letterSpacing: -2,
      }}
    >
      #{rank}
    </div>
  );
};

const Credit: React.FC<{ text: string }> = ({ text }) =>
  text ? (
    <div
      style={{
        position: "absolute",
        right: 1080 - SAFE.right,
        top: SAFE.top + 20,
        fontFamily: RUBIK,
        fontWeight: 700,
        fontSize: 28,
        color: "#fff",
        textShadow: "0 2px 6px rgba(0,0,0,0.95)",
        opacity: 0.9,
      }}
    >
      🎥 {text}
    </div>
  ) : null;

const MomentScene: React.FC<{ m: Moment; seed: number }> = ({ m, seed }) => {
  const frame = useCurrentFrame();
  const react = m.peakFrame - 3;
  const reacting = frame >= react;
  const punch = interpolate(frame, [m.peakFrame - 2, m.peakFrame + 5], [1, 1.08], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const shakeOn = ["shock", "cringe", "horror"].includes(m.react) && frame >= m.peakFrame && frame < m.peakFrame + 10;
  const sh = shakeOn ? 9 * Math.sin(frame * 3.3) * (1 - (frame - m.peakFrame) / 10) : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ transform: `scale(${punch}) translate(${sh}px, ${sh * 0.6}px)` }}>
        <OffthreadVideo src={staticFile(m.clip)} volume={0.95} />
      </AbsoluteFill>
      <RankBadge rank={m.rank} />
      <Credit text={m.credit} />
      <Bubble
        expr={reacting ? m.react : "watch"}
        prev="watch"
        exprStart={reacting ? react : 0}
        look={reacting ? null : { x: 0.35, y: -0.7 }}
        size={350}
        popAt={react}
        seed={seed}
      />
      {m.sfx ? <Sfx at={m.peakFrame - 1} name={m.sfx} volume={0.6} /> : null}
    </AbsoluteFill>
  );
};

const ReplayScene: React.FC<{ m: Moment; label: string; seed: number }> = ({ m, label, seed }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  if (!m.replay) return null;
  const r = m.replay;
  const cur = cueAt(r.cues, r.expr, frame, fps);
  const zoom = interpolate(frame, [0, r.frames], [1.1, 1.2]);
  const tagIn = spring({ frame, fps, config: { damping: 12, stiffness: 240 } });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ transform: `scale(${zoom})` }}>
        <OffthreadVideo src={staticFile(r.clip)} muted />
      </AbsoluteFill>
      <AbsoluteFill style={{ boxShadow: "inset 0 0 200px rgba(0,0,0,0.5)" }} />
      {/* umbră discretă sus, ca subtitrările albe să se citească și pe cadre luminoase */}
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.5) 0px, rgba(0,0,0,0.35) 600px, rgba(0,0,0,0) 760px)" }} />
      <div
        style={{
          position: "absolute",
          top: SAFE.top + 6,
          left: SAFE.left,
          transform: `translateX(${(1 - tagIn) * -320}px)`,
          display: "flex",
          alignItems: "center",
          gap: 12,
          background: "#E8283B",
          color: "#fff",
          fontFamily: RUBIK,
          fontWeight: 900,
          fontSize: 40,
          padding: "8px 22px",
          borderRadius: 14,
          border: "6px solid #fff",
          letterSpacing: 2,
          boxShadow: "0 8px 0 rgba(0,0,0,0.25)",
        }}
      >
        ⏪ {label}
        {(r.speed ?? 0.5) < 0.99 ? ` · ${r.speed ?? 0.5}x` : ""}
      </div>
      <Captions words={r.speech.words} y={SAFE.top + 150} />
      <Bubble expr={cur.expr} prev={cur.prev} exprStart={cur.start} talk={r.speech} talkStart={0} size={400} seed={seed} />
      <Audio src={staticFile(r.speech.audio)} />
      <Sfx at={0} name="swoosh_in" volume={0.45} />
    </AbsoluteFill>
  );
};

const Teaser: React.FC<{ t: CountdownProps["teaser"]; hook: string }> = ({ t, hook }) => {
  const frame = useCurrentFrame();
  const shake = frame < 12 ? 6 * Math.sin(frame * 3) : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ transform: `scale(1.06) translate(${shake}px, 0)` }}>
        <OffthreadVideo src={staticFile(t.clip)} volume={0.9} />
      </AbsoluteFill>
      <HookText text={hook} dur={t.frames + 2} />
      <Bubble expr={t.react} prev="watch" exprStart={2} size={350} popAt={2} seed={21} />
      <Sfx at={1} name="boom" volume={0.55} />
    </AbsoluteFill>
  );
};

const Outro: React.FC<{ o: CountdownProps["outro"] }> = ({ o }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cur = cueAt(o.cues, o.expr, frame, fps);
  const ctaFrom = talkLen(o.speech) - 8;
  const k = frame >= ctaFrom ? spring({ frame: frame - ctaFrom, fps, config: { damping: 10, stiffness: 220 } }) : 0;
  return (
    <AbsoluteFill>
      <Clinic />
      <AbsoluteFill style={{ transform: `scale(${interpolate(frame, [0, 90], [1, 1.04], { extrapolateRight: "clamp" })})`, transformOrigin: "50% 62%" }}>
        <DocMax expr={cur.expr} prevExpr={cur.prev} exprStart={cur.start} talk={o.speech} talkStart={0} seed={31} view="full" />
      </AbsoluteFill>
      <Desk />
      {frame < ctaFrom ? <Captions words={o.speech.words} /> : null}
      {k > 0 ? (
        <div
          style={{
            position: "absolute",
            top: SAFE.top + 20,
            left: SAFE.left,
            width: SAFE_W,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            transform: `scale(${0.5 + 0.5 * k})`,
            opacity: Math.min(1, k * 1.5),
          }}
        >
          <div
            style={{
              background: "#fff",
              borderRadius: 28,
              padding: "20px 34px",
              fontFamily: RUBIK,
              fontWeight: 900,
              fontSize: 46,
              lineHeight: 1.22,
              color: "#111",
              textAlign: "center",
              whiteSpace: "pre-line",
              boxShadow: "0 12px 0 rgba(0,0,0,0.25)",
              maxWidth: SAFE_W,
            }}
          >
            {o.cta}
          </div>
          {o.handle ? (
            <div style={{ marginTop: 18, fontFamily: RUBIK, fontWeight: 900, fontSize: 46, color: "#fff", WebkitTextStroke: "10px #17A898", paintOrder: "stroke fill" }}>
              {o.handle}
            </div>
          ) : null}
        </div>
      ) : null}
      <Audio src={staticFile(o.speech.audio)} />
      <Sfx at={0} name="swoosh_in" volume={0.5} />
      <Flash dur={6} />
    </AbsoluteFill>
  );
};

export const Countdown: React.FC<CountdownProps> = (p) => {
  const tl = countdownTimeline(p);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={p.teaser.frames} premountFor={FPS}>
        <Teaser t={p.teaser} hook={p.hook} />
      </Sequence>
      {p.moments.map((m, i) => {
        const t = tl.moments[i];
        return (
          <React.Fragment key={i}>
            <Sequence from={t.start} durationInFrames={m.clipFrames} premountFor={FPS}>
              <MomentScene m={m} seed={i + 3} />
            </Sequence>
            {m.replay ? (
              <Sequence from={t.replayStart} durationInFrames={m.replay.frames} premountFor={FPS}>
                <ReplayScene m={m} label={p.replayLabel} seed={i + 3} />
              </Sequence>
            ) : null}
            {i > 0 ? <Sfx at={t.start} name="whoosh" volume={0.35} /> : null}
          </React.Fragment>
        );
      })}
      <Sequence from={tl.outroStart} durationInFrames={talkLen(p.outro.speech) + OUTRO_HOLD} premountFor={FPS}>
        <Outro o={p.outro} />
      </Sequence>
      {p.safeOverlay ? <SafeOverlay /> : null}
    </AbsoluteFill>
  );
};
