import React from "react";
import { CalculateMetadataFunction, Composition, Folder } from "remotion";
import { CharacterFull, CharacterSheet } from "./CharacterSheet";
import { Reel } from "./reel/Reel";
import { ReelProps, timeline } from "./reel/types";
import "./fonts";

const emptySpeech = { audio: "sfx/pop.wav", duration: 0.5, words: [], visemes: [], amp: [] };
const defaults: ReelProps = {
  lang: "en",
  hook: "",
  caseLabel: "CASE",
  cases: [],
  outro: { speech: emptySpeech, expr: "proud", cues: [], cta: "", handle: "" },
};

const reelMeta: CalculateMetadataFunction<ReelProps> = ({ props }) => ({ durationInFrames: Math.max(30, timeline(props).total) });

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Reel" component={Reel} fps={30} width={1080} height={1920} durationInFrames={300} defaultProps={defaults} calculateMetadata={reelMeta} />
    <Folder name="verificare">
      <Composition id="CharacterSheet" component={CharacterSheet} durationInFrames={90} fps={30} width={2000} height={1500} defaultProps={{ at: 0.6 }} />
      <Composition id="CharacterFull" component={CharacterFull} durationInFrames={90} fps={30} width={1080} height={1920} defaultProps={{ expr: "shock" as const, at: 0.4 }} />
    </Folder>
  </>
);
