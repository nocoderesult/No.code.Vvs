import { ArmPoseName, ExprName, Pose, Viseme } from "./types";

export const NEUTRAL: Pose = {
  bodyLean: 0,
  bodyDy: 0,
  bodySquash: 1,
  headTilt: 0,
  headDx: 0,
  headDy: 0,
  headSquash: 1,
  eyeType: "open",
  eyeOpen: 0.9,
  eyeSize: 1,
  eyeSizeL: 1,
  pupil: 1,
  lookX: 0,
  lookY: 0,
  browRaise: 0,
  browRaiseL: 0,
  browTilt: 0,
  mouthType: "normal",
  mouthOpen: 0,
  mouthWidth: 1,
  mouthSmile: 0.35,
  mouthRound: 0,
  mouthTeeth: 0,
  mouthTongue: 0,
  mouthSkew: 0,
  glassesLift: 0,
  glassesSlide: 0,
  blush: 0.25,
  pale: 0,
  red: 0,
  armL: "down",
  armR: "down",
};

// Ținta fiecărei emoții. Fiecare e desenată distinct, nu doar cu alți parametri:
// ochelarii sar la șoc, palma lovește fața, inimile bat, fața se strânge la cringe etc.
export const EXPRESSIONS: Record<ExprName, Partial<Pose>> = {
  idle: {},
  watch: { bodyLean: -2, headTilt: -4, lookX: -0.35, lookY: -0.75, browRaise: 8, mouthSmile: 0.15, eyeOpen: 1 },
  talk: { browRaise: 6, mouthSmile: 0.35, eyeOpen: 1, armR: "explain" },
  shock: {
    eyeSize: 1.45, eyeSizeL: 1.08, pupil: 0.42, eyeOpen: 1, browRaise: 46, browTilt: 0.2, mouthOpen: 0.95,
    mouthRound: 0.85, mouthWidth: 0.85, mouthSmile: -0.2, glassesLift: 70, bodySquash: 1.05, headSquash: 1.06,
    headDy: -30, blush: 0, armL: "shrug", armR: "shrug",
  },
  laugh: {
    eyeType: "happy", mouthOpen: 0.8, mouthWidth: 1.12, mouthSmile: 1, mouthTongue: 0.55, mouthTeeth: 1,
    headTilt: -5, headDy: -6, browRaise: 16, blush: 0.8, armR: "belly", armL: "down", glassesLift: 4,
  },
  aww: {
    eyeType: "heart", eyeSize: 1.15, mouthOpen: 0.35, mouthSmile: 1, mouthWidth: 0.9, mouthTongue: 0.3,
    browTilt: 0.55, browRaise: 18, blush: 1.4, headTilt: 8, bodySquash: 0.94, armL: "cheek", armR: "cheek",
  },
  cringe: {
    eyeType: "squeeze", mouthType: "grimace", mouthOpen: 0.45, mouthWidth: 1.2, browTilt: 0.7, browRaise: -6,
    headTilt: 12, headDx: 26, bodyLean: 6, bodySquash: 0.93, pale: 0.35, blush: 0, armL: "down", armR: "chin",
  },
  facepalm: {
    eyeOpen: 0.08, browTilt: 0.6, mouthSmile: -0.6, mouthWidth: 0.85, headTilt: -6, headDy: 22, bodySquash: 0.97,
    armR: "facepalm", blush: 0.1,
  },
  confused: {
    browRaiseL: 40, browRaise: 6, browTilt: -0.1, eyeSizeL: 1.28, eyeSize: 0.92, lookX: 0.3, lookY: -0.35,
    mouthSmile: -0.25, mouthSkew: 28, mouthWidth: 0.8, headTilt: 13, armL: "scratch", armR: "down",
  },
  deadpan: {
    eyeOpen: 0.42, pupil: 0.8, lookX: 0, lookY: 0, browRaise: -6, browTilt: -0.05, mouthSmile: 0, mouthWidth: 0.75,
    glassesSlide: 34, blush: 0, armL: "down", armR: "down",
  },
  horror: {
    eyeSize: 1.2, pupil: 0.28, eyeOpen: 1, browTilt: 0.85, browRaise: 18, mouthType: "wobble", mouthWidth: 0.6,
    mouthSmile: -0.3, pale: 1, blush: 0, bodySquash: 0.96, headDy: 10, armL: "down", armR: "cover",
  },
  diagnose: {
    eyeOpen: 0.62, browRaiseL: 26, browRaise: 2, mouthSmile: 0.45, mouthSkew: 18, lookX: 0.15, lookY: 0.1,
    headTilt: 4, armL: "clipboard", armR: "pen",
  },
  gasp: {
    eyeSize: 1.3, pupil: 0.6, eyeOpen: 1, browRaise: 34, browTilt: 0.3, mouthOpen: 0.6, mouthRound: 1,
    headDy: -18, armR: "cover", armL: "down", blush: 0.4,
  },
  proud: {
    eyeType: "happy", mouthOpen: 0.3, mouthSmile: 1, mouthTeeth: 1, mouthWidth: 1.1, browRaise: 16, headTilt: -5,
    armR: "thumb", armL: "hip", blush: 0.6,
  },
  smug: {
    eyeOpen: 0.55, browRaiseL: 30, mouthSmile: 0.7, mouthSkew: 30, mouthWidth: 0.85, headTilt: -6, lookX: 0.2,
    armL: "hip", armR: "chin",
  },
};

export const EXPR_LIST = Object.keys(EXPRESSIONS) as ExprName[];

// Forma gurii pentru fiecare fonem (vizem) — combinată apoi cu volumul vocii.
export const VISEME_SHAPES: Record<Viseme, { open: number; width: number; round: number; teeth: number; tongue: number }> = {
  X: { open: 0.02, width: 1, round: 0, teeth: 0, tongue: 0 },
  MBP: { open: 0, width: 0.92, round: 0, teeth: 0, tongue: 0 },
  AI: { open: 0.85, width: 1.05, round: 0, teeth: 0.4, tongue: 0.5 },
  E: { open: 0.45, width: 1.25, round: 0, teeth: 1, tongue: 0.2 },
  O: { open: 0.7, width: 0.78, round: 0.85, teeth: 0, tongue: 0.3 },
  U: { open: 0.35, width: 0.6, round: 1, teeth: 0, tongue: 0 },
  FV: { open: 0.18, width: 1, round: 0, teeth: 1, tongue: 0 },
  L: { open: 0.45, width: 1, round: 0, teeth: 0.7, tongue: 1 },
  CDG: { open: 0.3, width: 1.12, round: 0, teeth: 0.9, tongue: 0.2 },
};

type ArmPose = { e: [number, number]; w: [number, number]; hand: string; rot: number; front: boolean };

// Pozițiile cotului și ale încheieturii (coordonate de cadru, pentru personajul pe tot ecranul).
// Pentru brațul stâng (de pe ecran) și cel drept. `front` = desenat peste cap.
export const ARMS_L: Record<ArmPoseName, ArmPose> = {
  down: { e: [262, 1700], w: [300, 1905], hand: "fist", rot: 0, front: false },
  explain: { e: [190, 1650], w: [250, 1470], hand: "open", rot: -25, front: false },
  point: { e: [190, 1600], w: [150, 1400], hand: "point", rot: -10, front: false },
  shrug: { e: [150, 1610], w: [128, 1420], hand: "open", rot: -48, front: false },
  facepalm: { e: [250, 1480], w: [470, 1150], hand: "palm", rot: 8, front: true },
  cheek: { e: [200, 1560], w: [330, 1240], hand: "cup", rot: 14, front: true },
  thumb: { e: [190, 1630], w: [215, 1420], hand: "thumb", rot: 0, front: false },
  clipboard: { e: [235, 1690], w: [385, 1600], hand: "hold", rot: 60, front: false },
  pen: { e: [250, 1680], w: [430, 1590], hand: "pen", rot: 70, front: false },
  slap: { e: [200, 1720], w: [300, 1780], hand: "open", rot: 100, front: false },
  chin: { e: [250, 1600], w: [440, 1400], hand: "fist", rot: -10, front: true },
  scratch: { e: [130, 1330], w: [230, 1040], hand: "claw", rot: 25, front: true },
  cover: { e: [300, 1560], w: [500, 1330], hand: "palm", rot: 35, front: true },
  hip: { e: [170, 1640], w: [265, 1760], hand: "fist", rot: 150, front: false },
  belly: { e: [200, 1640], w: [430, 1730], hand: "open", rot: -20, front: false },
};

const mirror = (p: ArmPose): ArmPose => ({
  e: [1080 - p.e[0], p.e[1]],
  w: [1080 - p.w[0], p.w[1]],
  hand: p.hand,
  rot: -p.rot,
  front: p.front,
});

export const ARMS_R: Record<ArmPoseName, ArmPose> = Object.fromEntries(
  Object.entries(ARMS_L).map(([k, v]) => [k, mirror(v)]),
) as Record<ArmPoseName, ArmPose>;

// Câteva ajustări pentru brațul drept (pixul scrie pe clipboard-ul din stânga).
ARMS_R.pen = { e: [830, 1700], w: [560, 1600], hand: "pen", rot: -65, front: false };
ARMS_R.facepalm = { e: [860, 1470], w: [610, 1150], hand: "palm", rot: -6, front: true };
ARMS_R.cover = { e: [830, 1520], w: [600, 1290], hand: "palm", rot: -22, front: true };
ARMS_R.chin = { e: [820, 1620], w: [620, 1420], hand: "fist", rot: 10, front: true };
ARMS_R.slap = { e: [900, 1700], w: [790, 1790], hand: "open", rot: -100, front: false };
ARMS_R.belly = { e: [880, 1640], w: [650, 1730], hand: "open", rot: 20, front: false };

export type { ArmPose };
