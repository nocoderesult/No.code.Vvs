import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import { SpeechTrack } from "../character/types";
import { MaxExpr, MaxV3 } from "./MaxV3";

// Test de fluiditate: trecerile între emoții + o replică vorbită.
const STEPS: [number, MaxExpr][] = [
  [0, "neutral"], [1.0, "watch"], [2.0, "shock"], [3.3, "laugh"], [4.8, "aww"], [6.2, "deadpan"], [7.6, "talk"], [11.4, "proud"],
];

export const MotionV3: React.FC<{ talk: SpeechTrack }> = ({ talk }) => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  let i = 0;
  for (let j = 0; j < STEPS.length; j++) if (STEPS[j][0] <= t) i = j;
  const [st, expr] = STEPS[i];
  const prev = i > 0 ? STEPS[i - 1][1] : "neutral";
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#BFE9E2, #F3FBF9)" }}>
      <MaxV3 expr={expr} prev={prev} start={Math.round(st * 30)} talk={talk} talkStart={Math.round(7.7 * 30)} seed={4} view="full" />
      <Sequence from={Math.round(7.7 * 30)} layout="none">
        <Audio src={staticFile(talk.audio)} />
      </Sequence>
    </AbsoluteFill>
  );
};
