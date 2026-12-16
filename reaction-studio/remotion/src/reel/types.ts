import { ExprName, SpeechTrack } from "../character/types";

export type ExprCue = { t: number; expr: ExprName };

export type ReelCase = {
  clip: string; // cale în public/, deja tăiat și adus la 1080x1920
  clipFrames: number;
  freezeImg: string; // cadrul înghețat din momentul-cheie
  peakFrame: number; // relativ la începutul clipului
  credit: string;
  live: { expr: ExprName; speech: SpeechTrack | null };
  stamp: { label: string; text: string };
  talk: { speech: SpeechTrack; expr: ExprName; cues: ExprCue[] };
};

export type ReelProps = {
  lang: string;
  hook: string;
  caseLabel: string; // „CASE” / „CAZUL”
  cases: ReelCase[];
  outro: { speech: SpeechTrack; expr: ExprName; cues: ExprCue[]; cta: string; handle: string };
  safeOverlay?: boolean;
};

export const FPS = 30;
export const FREEZE = 26;
export const OUTRO_HOLD = 40;

export const talkFrames = (s: SpeechTrack) => Math.ceil((s.duration + 0.25) * FPS);

export const timeline = (p: ReelProps) => {
  let f = 0;
  const cases = p.cases.map((c) => {
    const clipStart = f;
    f += c.clipFrames;
    const freezeStart = f;
    f += FREEZE;
    const talkStart = f;
    f += talkFrames(c.talk.speech);
    return { clipStart, freezeStart, talkStart, end: f };
  });
  const outroStart = f;
  f += talkFrames(p.outro.speech) + OUTRO_HOLD;
  return { cases, outroStart, total: f };
};
