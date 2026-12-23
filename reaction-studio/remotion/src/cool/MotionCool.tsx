import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import { SpeechTrack } from "../character/types";
import { Cool, CoolExpr } from "./Cool";

// Test de fluiditate pentru Max: trecerile între gesturi + o replică vorbită, cu gest nou pe fiecare frază.
const TALK_AT = 7.4;
const STEPS: [number, CoolExpr][] = [
  [0, "idle"], [0.9, "pointBoard"], [2.0, "shock"], [3.3, "laugh"], [4.7, "cringe"], [5.9, "aww"],
  [7.2, "talk"], [TALK_AT + 0.75, "pointBoard"], [TALK_AT + 2.45, "cross"], [TALK_AT + 4.5, "shrug"], [TALK_AT + 5.2, "thumbs"],
];

export const MotionCool: React.FC<{ talk: SpeechTrack }> = ({ talk }) => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  let i = 0;
  for (let j = 0; j < STEPS.length; j++) if (STEPS[j][0] <= t) i = j;
  const [st, expr] = STEPS[i];
  const prev = i > 0 ? STEPS[i - 1][1] : "idle";
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#FFFFFF, #DCE2EA)" }}>
      <Cool expr={expr} prev={prev} start={Math.round(st * 30)} talk={talk} talkStart={Math.round(TALK_AT * 30)} seed={4} />
      <Sequence from={Math.round(TALK_AT * 30)} layout="none">
        <Audio src={staticFile(talk.audio)} />
      </Sequence>
    </AbsoluteFill>
  );
};
