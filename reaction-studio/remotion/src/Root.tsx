import React from "react";
import { CalculateMetadataFunction, Composition, Folder } from "remotion";
import { ToyTest } from "./kids/three/ToyTest";
import { WordsShow3D } from "./kids/three/WordsShow3D";
import { CineFace3D, CineProps } from "./kids/three/CineFace3D";
import { AnimalSheet3D } from "./kids/three/AnimalSheet3D";
import { CharacterFull, CharacterSheet } from "./CharacterSheet";
import { SheetV3 } from "./max/SheetV3";
import { MotionV3 } from "./max/MotionV3";
import { CoolFull, SheetCool } from "./cool/SheetCool";
import { MotionCool } from "./cool/MotionCool";
import { GuessEpisode, GuessProps, guessTimeline } from "./kids/GuessEpisode";
import { ShadowGame, ShadowProps, shadowTimeline } from "./kids/ShadowGame";
import { MatchProps, MatchShow, matchTimeline } from "./kids/MatchShow";
import { WordsProps, WordsShow, wordsTimeline } from "./kids/WordsShow";
import { ParadeProps, ParadeShow, paradeTimeline } from "./kids/ParadeShow";
import { ParadeTV, ParadeTVProps, tvPlan } from "./kids/ParadeTV";
import { ParadeThumb, ParadeThumbProps } from "./kids/ParadeThumb";
import { BrandAvatar, BrandCover } from "./kids/BrandKit";
import { FriendsSheet } from "./kids/friends/FriendsSheet";
import { FriendsSil, SIL_CELL, SIL_COLS } from "./kids/friends/FriendsSil";
import { FRIENDS } from "./kids/friends";
import { Max25Still, Max25Test } from "./max25/Max25Test";
import { Countdown, CountdownProps, countdownTimeline } from "./reel/Countdown";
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
const countdownMeta: CalculateMetadataFunction<CountdownProps> = ({ props }) => ({
  durationInFrames: Math.max(30, countdownTimeline(props).total),
});
const countdownDefaults: CountdownProps = {
  lang: "ro",
  hook: "",
  teaser: { clip: "sfx/pop.wav", frames: 30, react: "shock" },
  moments: [],
  replayLabel: "REPLAY",
  outro: { speech: emptySpeech, expr: "proud", cues: [], cta: "", handle: "" },
};

const guessMeta: CalculateMetadataFunction<GuessProps> = ({ props }) => ({ durationInFrames: guessTimeline(props).total });

const shadowMeta: CalculateMetadataFunction<ShadowProps> = ({ props }) => ({ durationInFrames: Math.max(30, shadowTimeline(props).total) });
const emptyTrack = { audio: "sfx/pop.wav", duration: 0.5, words: [], visemes: [], amp: [] };
const shadowDefaults: ShadowProps = {
  lang: "en",
  items: [],
  hook: emptyTrack,
  what: emptyTrack,
  listen: emptyTrack,
  peek: emptyTrack,
  last: emptyTrack,
  outro: emptyTrack,
  text: { title: "GUESS THE SHADOW!", what: "WHAT IS IT?", listen: "LISTEN!", peek: "TAKE A PEEK!", last: "LAST ONE!", outro: "HOW MANY DID YOU GET?", no: "NO!" },
};

const matchMeta: CalculateMetadataFunction<MatchProps> = ({ props }) => ({ durationInFrames: Math.max(30, matchTimeline(props).total) });
const wordsMeta: CalculateMetadataFunction<WordsProps> = ({ props }) => ({ durationInFrames: Math.max(30, wordsTimeline(props).total) });
const wordsDefaults: WordsProps = {
  lang: "en",
  items: [],
  music: { src: "kids/music/carefree.mp3", period: 0.625, offset: 0 },
  lines: { hook: emptyTrack, listen: emptyTrack, ask: emptyTrack, say: emptyTrack, turn: emptyTrack, outro: emptyTrack },
  text: { header: "WHO'S HIDING?", outro: "GREAT JOB!", badge: "1" },
};
const paradeMeta: CalculateMetadataFunction<ParadeProps> = ({ props }) => ({ durationInFrames: Math.max(30, paradeTimeline(props).total) });
const paradeDefaults: ParadeProps = {
  lang: "en",
  bg: "kids/3d/bg/ferma.jpg",
  host: { img: "", aspect: 1 },
  title: ["FARM ANIMALS"],
  count: "10",
  items: [],
  music: { src: "kids/music/happy-bee.mp3", period: 0.4918, offset: 0.0368 },
  lines: { intro: emptyTrack, fav: emptyTrack, bye: emptyTrack },
};
const tvMeta: CalculateMetadataFunction<ParadeTVProps> = ({ props }) => ({ durationInFrames: tvPlan(props).total });
const thumbDefaults: ParadeThumbProps = {
  lang: "en",
  scene: "ferma",
  title: ["FRIENDS!"],
  count: "60",
  cast: [
    { vec: "legume/carrot", x: 420, y: 830, h: 280 },
    { vec: "mare/octopus", x: 1500, y: 830, h: 280 },
    { vec: "ferma/cow", x: 590, y: 950, h: 360 },
    { vec: "jungla/lion", x: 1330, y: 950, h: 360 },
    { vec: "livada/strawberry", x: 230, y: 1040, h: 380 },
    { vec: "pasari/parrot", x: 1690, y: 1040, h: 380 },
  ],
};
const matchDefaults: MatchProps = {
  lang: "en",
  items: [],
  music: { src: "kids/music/happy-bee.mp3", period: 0.4918, offset: 0.0368 },
  lines: { hook: emptyTrack, last: emptyTrack, outro: emptyTrack, go: [emptyTrack], nope: [emptyTrack] },
  text: { title: "FIND THE SHADOW!", outro: "GREAT JOB!" },
};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="BrandAvatar" component={BrandAvatar} fps={30} width={1080} height={1080} durationInFrames={30} defaultProps={{ expr: "excited" as const, arms: "down" as const }} />
    <Composition id="BrandFb" component={BrandCover} fps={30} width={1640} height={624} durationInFrames={30} defaultProps={{ lang: "en" as const, kind: "fb" as const }} />
    <Composition id="BrandYt" component={BrandCover} fps={30} width={2560} height={1440} durationInFrames={30} defaultProps={{ lang: "en" as const, kind: "yt" as const }} />
    <Composition id="AnimalSheet3D" component={AnimalSheet3D} fps={30} width={1920} height={1080} durationInFrames={60} />
    <Composition id="ToyTest" component={ToyTest} fps={30} width={1080} height={1920} durationInFrames={150} />
    <Composition id="WordsShow" component={WordsShow} fps={30} width={1080} height={1920} durationInFrames={600} defaultProps={wordsDefaults} calculateMetadata={wordsMeta} />
    <Composition id="WordsShow3D" component={WordsShow3D} fps={30} width={1080} height={1920} durationInFrames={600} defaultProps={wordsDefaults} calculateMetadata={wordsMeta} />
    <Composition id="CineFace3D" component={CineFace3D} fps={30} width={1080} height={1920} durationInFrames={780} defaultProps={{ rounds: [], end: 660, total: 780, beat: 15, blup: [] } as CineProps} calculateMetadata={({ props }) => ({ durationInFrames: Math.max(30, props.total) })} />
    <Composition id="ParadeShow" component={ParadeShow} fps={30} width={1080} height={1920} durationInFrames={1200} defaultProps={paradeDefaults} calculateMetadata={paradeMeta} />
    <Composition id="ParadeThumb" component={ParadeThumb} fps={30} width={1920} height={1080} durationInFrames={1} defaultProps={thumbDefaults} />
    <Composition id="ParadeTV" component={ParadeTV} fps={30} width={1920} height={1080} durationInFrames={9000} defaultProps={{ lang: "en" as const, parts: [] as ParadeProps[] }} calculateMetadata={tvMeta} />
    <Composition id="MatchShow" component={MatchShow} fps={30} width={1080} height={1920} durationInFrames={900} defaultProps={matchDefaults} calculateMetadata={matchMeta} />
    <Composition id="ShadowGame" component={ShadowGame} fps={30} width={1080} height={1920} durationInFrames={900} defaultProps={shadowDefaults} calculateMetadata={shadowMeta} />
    <Composition id="GuessEpisode" component={GuessEpisode} fps={30} width={1080} height={1920} durationInFrames={900} defaultProps={{ lang: "ro" as const, rounds: ["truck", "banana", "dino", "rocket"] as GuessProps["rounds"] }} calculateMetadata={guessMeta} />
    <Composition id="Countdown" component={Countdown} fps={30} width={1080} height={1920} durationInFrames={1800} defaultProps={countdownDefaults} calculateMetadata={countdownMeta} />
    <Composition id="Reel" component={Reel} fps={30} width={1080} height={1920} durationInFrames={300} defaultProps={defaults} calculateMetadata={reelMeta} />
    <Folder name="verificare">
      <Composition id="Max25Test" component={Max25Test} durationInFrames={240} fps={30} width={1080} height={1920} />
      <Composition id="Max25Still" component={Max25Still} durationInFrames={120} fps={30} width={1080} height={1920} defaultProps={{ expr: "smirk" as const, at: 0.8 }} />
      <Composition id="MotionCool" component={MotionCool} durationInFrames={426} fps={30} width={1080} height={1920} defaultProps={{ talk: emptySpeech }} />
      <Composition id="SheetCool" component={SheetCool} durationInFrames={120} fps={30} width={2800} height={1660} defaultProps={{ at: 0.8 }} />
      <Composition id="CoolFull" component={CoolFull} durationInFrames={120} fps={30} width={1080} height={1920} defaultProps={{ expr: "idle" as const, at: 0.8 }} />
      <Composition id="MotionV3" component={MotionV3} durationInFrames={390} fps={30} width={1080} height={1920} defaultProps={{ talk: emptySpeech }} />
      <Composition id="SheetV3" component={SheetV3} durationInFrames={120} fps={30} width={2400} height={1800} defaultProps={{ at: 0.7 }} />
      <Composition id="FriendsSil" component={FriendsSil} durationInFrames={1} fps={30} width={SIL_CELL * SIL_COLS} height={SIL_CELL * Math.ceil(Object.keys(FRIENDS).length / SIL_COLS)} defaultProps={{ keys: Object.keys(FRIENDS) }} />
      <Composition id="FriendsSheet" component={FriendsSheet} durationInFrames={120} fps={30} width={2400} height={1500} defaultProps={{ mode: "idle" as const, group: "farm" as const }} />
      <Composition id="CharacterSheet" component={CharacterSheet} durationInFrames={90} fps={30} width={2000} height={1500} defaultProps={{ at: 0.6 }} />
      <Composition id="CharacterFull" component={CharacterFull} durationInFrames={90} fps={30} width={1080} height={1920} defaultProps={{ expr: "shock" as const, at: 0.4 }} />
    </Folder>
  </>
);
