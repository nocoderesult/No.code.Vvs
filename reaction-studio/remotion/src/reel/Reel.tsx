import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { DocMax } from "../character/DocMax";
import { ExprName, SpeechTrack } from "../character/types";
import { RUBIK } from "../fonts";
import { ExprCue, FPS, FREEZE, OUTRO_HOLD, ReelCase, ReelProps, talkFrames, timeline } from "./types";
import { CaseBadge, Captions, Clinic, Desk, Flash, HookText, SAFE, SAFE_W, SafeOverlay, Stamp } from "./ui";

const cueAt = (cues: ExprCue[], base: ExprName, frame: number, fps: number) => {
  const all: ExprCue[] = [{ t: 0, expr: base }, ...cues].sort((a, b) => a.t - b.t);
  let i = 0;
  for (let j = 0; j < all.length; j++) if (all[j].t * fps <= frame) i = j;
  return { expr: all[i].expr, prev: i > 0 ? all[i - 1].expr : ("idle" as ExprName), start: Math.round(all[i].t * fps) };
};

const Sfx: React.FC<{ at: number; name: string; volume?: number }> = ({ at, name, volume = 0.8 }) => (
  <Sequence from={at} durationInFrames={45} layout="none">
    <Audio src={staticFile(`sfx/${name}.wav`)} volume={volume} />
  </Sequence>
);

// ------------------------------------------------------------------ Doc în bulă, reacționează live la clip
const Pip: React.FC<{ c: ReelCase; seed: number }> = ({ c, seed }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const react = c.peakFrame - 4;
  const reacting = frame >= react;
  const pop = reacting ? spring({ frame: frame - react, fps, config: { damping: 8, stiffness: 240 } }) : 0;
  const enter = spring({ frame, fps, config: { damping: 12, stiffness: 200 } });
  const size = 350;
  return (
    <div
      style={{
        position: "absolute",
        left: SAFE.left - 14,
        top: SAFE.bottom - size - 40,
        width: size,
        height: size + 50,
        transform: `scale(${(0.4 + 0.6 * enter) * (1 + 0.14 * Math.sin(Math.min(pop, 1) * Math.PI))})`,
        transformOrigin: "50% 80%",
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
        <DocMax
          expr={reacting ? c.live.expr : "watch"}
          prevExpr="watch"
          exprStart={reacting ? react : 0}
          talk={c.live.speech}
          talkStart={react}
          look={reacting ? null : { x: 0.35, y: -0.7 }}
          view="bust"
          seed={seed}
        />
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

// ------------------------------------------------------------------ clipul + înghețarea cu ștampila
const ClipScene: React.FC<{ c: ReelCase; n: number; hook: string; caseLabel: string; seed: number }> = ({ c, n, hook, caseLabel, seed }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inFreeze = frame >= c.clipFrames;
  const f2 = frame - c.clipFrames;
  // „punch-in” spre momentul-cheie, apoi zoom lent pe cadrul înghețat
  const zoom = inFreeze
    ? interpolate(f2, [0, FREEZE], [1.14, 1.22], { extrapolateRight: "clamp" })
    : interpolate(frame, [Math.max(0, c.peakFrame - 14), c.peakFrame], [1, 1.12], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const shake = inFreeze && f2 >= 3 && f2 < 12 ? 10 * Math.sin(f2 * 3.1) * (1 - (f2 - 3) / 9) : 0;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <AbsoluteFill style={{ transform: `scale(${zoom}) translate(${shake}px, ${shake * 0.6}px)` }}>
        {!inFreeze ? (
          <OffthreadVideo src={staticFile(c.clip)} volume={0.9} />
        ) : (
          <Img src={staticFile(c.freezeImg)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "saturate(0.75) contrast(1.08)" }} />
        )}
      </AbsoluteFill>
      {inFreeze ? (
        <Sequence from={c.clipFrames} layout="none">
          <Flash dur={6} />
          <AbsoluteFill style={{ boxShadow: "inset 0 0 220px rgba(0,0,0,0.55)" }} />
          <Stamp label={c.stamp.label} text={c.stamp.text} delay={3} />
        </Sequence>
      ) : null}
      {n === 0 && hook ? <HookText text={hook} dur={Math.min(c.clipFrames, Math.round(2.6 * fps))} /> : null}
      {n > 0 ? (
        <Sequence durationInFrames={Math.round(1.8 * fps)} layout="none">
          <CaseBadge label={caseLabel} n={n + 1} />
        </Sequence>
      ) : null}
      <Pip c={c} seed={seed} />
      {c.credit ? (
        <div
          style={{
            position: "absolute",
            left: SAFE.left + 360,
            top: SAFE.bottom - 70,
            fontFamily: RUBIK,
            fontWeight: 700,
            fontSize: 28,
            color: "#fff",
            textShadow: "0 2px 6px rgba(0,0,0,0.9)",
            opacity: 0.9,
          }}
        >
          🎥 {c.credit}
        </div>
      ) : null}
      {c.live.speech ? (
        <Sequence from={c.peakFrame - 4} layout="none">
          <Audio src={staticFile(c.live.speech.audio)} volume={1} />
        </Sequence>
      ) : null}
      <Sfx at={c.clipFrames} name="record_scratch" volume={0.55} />
      <Sfx at={c.clipFrames + 3} name="stamp" volume={0.9} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ Doc pe tot ecranul, spune poanta
const DocScene: React.FC<{
  speech: SpeechTrack;
  expr: ExprName;
  cues: ExprCue[];
  seed: number;
  extra?: React.ReactNode;
}> = ({ speech, expr, cues, seed, extra }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 260 } });
  const cur = cueAt(cues, expr, frame, fps);
  const push = interpolate(frame, [0, talkFrames(speech)], [1.0, 1.05], { extrapolateRight: "clamp" });
  const shake = cur.expr === "laugh" || cur.expr === "shock" ? 4 * Math.sin(frame * 2.3) : 0;
  return (
    <AbsoluteFill style={{ transform: `translateX(${(1 - enter) * 1080}px)` }}>
      <Clinic />
      <AbsoluteFill style={{ transform: `scale(${push}) translate(${shake}px, 0)`, transformOrigin: "50% 62%" }}>
        <DocMax expr={cur.expr} prevExpr={cur.prev} exprStart={cur.start} talk={speech} talkStart={0} seed={seed} view="full" />
      </AbsoluteFill>
      <Desk />
      <Captions words={speech.words} />
      {extra}
      <Audio src={staticFile(speech.audio)} />
      <Sfx at={0} name="swoosh_in" volume={0.5} />
    </AbsoluteFill>
  );
};

const OutroCard: React.FC<{ cta: string; handle: string; from: number }> = ({ cta, handle, from }) => {
  const frame = useCurrentFrame() - from;
  const { fps } = useVideoConfig();
  if (frame < 0) return null;
  const k = spring({ frame, fps, config: { damping: 10, stiffness: 220 } });
  return (
    <div
      style={{
        position: "absolute",
        top: SAFE.top + 30,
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
          fontSize: 58,
          color: "#111",
          textAlign: "center",
          boxShadow: "0 12px 0 rgba(0,0,0,0.25)",
        }}
      >
        {cta}
      </div>
      <div style={{ marginTop: 18, fontFamily: RUBIK, fontWeight: 900, fontSize: 46, color: "#fff", WebkitTextStroke: "10px #17A898", paintOrder: "stroke fill" }}>
        {handle}
      </div>
    </div>
  );
};

export const Reel: React.FC<ReelProps> = (props) => {
  const tl = timeline(props);
  const outroTalk = talkFrames(props.outro.speech);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {props.cases.map((c, i) => {
        const t = tl.cases[i];
        return (
          <React.Fragment key={i}>
            {/* clipul rămâne dedesubt câteva cadre, cât intră scena lui Doc (fără cadru negru) */}
            <Sequence from={t.clipStart} durationInFrames={c.clipFrames + FREEZE + 12} premountFor={FPS}>
              <ClipScene c={c} n={i} hook={props.hook} caseLabel={props.caseLabel} seed={i + 2} />
            </Sequence>
            <Sequence from={t.talkStart} durationInFrames={t.end - t.talkStart} premountFor={FPS}>
              <DocScene speech={c.talk.speech} expr={c.talk.expr} cues={c.talk.cues} seed={i + 7} />
            </Sequence>
          </React.Fragment>
        );
      })}
      <Sequence from={tl.outroStart} durationInFrames={outroTalk + OUTRO_HOLD} premountFor={FPS}>
        <DocScene
          speech={props.outro.speech}
          expr={props.outro.expr}
          cues={props.outro.cues}
          seed={11}
          extra={<OutroCard cta={props.outro.cta} handle={props.outro.handle} from={outroTalk - 6} />}
        />
      </Sequence>
      {props.safeOverlay ? <SafeOverlay /> : null}
    </AbsoluteFill>
  );
};
