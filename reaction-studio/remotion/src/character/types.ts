// Tipurile comune pentru personaj și montaj.

export type ExprName =
  | "idle"
  | "watch"
  | "talk"
  | "shock"
  | "laugh"
  | "aww"
  | "cringe"
  | "facepalm"
  | "confused"
  | "deadpan"
  | "horror"
  | "diagnose"
  | "gasp"
  | "proud"
  | "smug";

export type Viseme = "X" | "MBP" | "AI" | "E" | "O" | "U" | "FV" | "L" | "CDG";

export type Word = { text: string; start: number; end: number };

// Vocea unei replici: fișierul audio, cuvintele cu timpi, formele gurii și volumul pe cadru.
export type SpeechTrack = {
  audio: string;
  duration: number;
  words: Word[];
  visemes: { t: number; v: Viseme }[];
  amp: number[]; // 0..1, câte o valoare pe cadru (30 fps)
};

export type ArmPoseName =
  | "down"
  | "explain"
  | "point"
  | "shrug"
  | "facepalm"
  | "cheek"
  | "thumb"
  | "clipboard"
  | "pen"
  | "slap"
  | "chin"
  | "scratch"
  | "cover"
  | "hip"
  | "belly";

export type EyeType = "open" | "happy" | "closed" | "heart" | "squeeze" | "dots";
export type MouthType = "normal" | "grimace" | "wobble";

export type Pose = {
  bodyLean: number;
  bodyDy: number;
  bodySquash: number;
  headTilt: number;
  headDx: number;
  headDy: number;
  headSquash: number;
  eyeType: EyeType;
  eyeOpen: number; // 1 = deschis, 0 = închis (pleoapă)
  eyeSize: number;
  eyeSizeL: number; // diferență stânga/dreapta (confuz)
  pupil: number;
  lookX: number;
  lookY: number;
  browRaise: number;
  browRaiseL: number;
  browTilt: number; // + = capetele interioare în sus (îngrijorat)
  mouthType: MouthType;
  mouthOpen: number;
  mouthWidth: number;
  mouthSmile: number;
  mouthRound: number;
  mouthTeeth: number;
  mouthTongue: number;
  mouthSkew: number;
  glassesLift: number;
  glassesSlide: number;
  blush: number;
  pale: number;
  red: number;
  armL: ArmPoseName;
  armR: ArmPoseName;
};

export type CharacterProps = {
  expr: ExprName;
  prevExpr?: ExprName;
  exprStart: number; // cadrul la care a început expresia curentă (relativ la secvență)
  talk?: SpeechTrack | null;
  talkStart?: number; // cadrul la care începe vorbirea
  look?: { x: number; y: number } | null;
  view?: "full" | "bust";
  seed?: number;
};
