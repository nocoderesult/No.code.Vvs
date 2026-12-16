import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ARMS_L, ARMS_R, ArmPose, EXPRESSIONS, NEUTRAL, VISEME_SHAPES } from "./expressions";
import { C, Capsules, Hand, heartPath, Paw } from "./parts";
import { CharacterProps, ExprName, Pose, SpeechTrack } from "./types";

const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const NUMERIC = Object.keys(NEUTRAL).filter((k) => typeof (NEUTRAL as any)[k] === "number") as (keyof Pose)[];

// ------------------------------------------------------------------ vorbirea
const visemeAt = (talk: SpeechTrack, t: number) => {
  const v = talk.visemes;
  let lo = 0;
  let hi = v.length - 1;
  if (!v.length || t < v[0].t) return { cur: "X" as const, prev: "X" as const, since: 1 };
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (v[mid].t <= t) lo = mid;
    else hi = mid - 1;
  }
  return { cur: v[lo].v, prev: lo > 0 ? v[lo - 1].v : ("X" as const), since: t - v[lo].t };
};

// ------------------------------------------------------------------ poza pe cadru
export const computePose = (frame: number, fps: number, p: CharacterProps) => {
  const local = frame - p.exprStart;
  const t = local / fps;
  const target: Pose = { ...NEUTRAL, ...EXPRESSIONS[p.expr] };
  const prev: Pose = { ...NEUTRAL, ...EXPRESSIONS[p.prevExpr ?? "idle"] };
  // spring cu depășire: emoția „trece” puțin peste țintă și revine (overshoot)
  const k = local < 0 ? 0 : spring({ frame: local, fps, config: { damping: 10, stiffness: 190, mass: 0.75 } });
  const pose: Pose = { ...target };
  for (const key of NUMERIC) (pose as any)[key] = lerp(prev[key] as number, target[key] as number, k);
  const switchK = k > 0.3;
  pose.eyeType = switchK ? target.eyeType : prev.eyeType;
  pose.mouthType = switchK ? target.mouthType : prev.mouthType;
  pose.armL = target.armL;
  pose.armR = target.armR;
  const armK = clamp(k, 0, 1.08);
  const expr: ExprName = p.expr;
  const seed = p.seed ?? 1;
  const g = { tuft: 0, slapDy: 0, scratch: 0, penDx: 0, penDy: 0, explainDy: 0, glasses: 0, shake: 0 };

  // ---- dinamica fiecărei emoții (anticipare, impact, mișcări repetate)
  if (expr === "shock") {
    if (t < 0.1) {
      pose.bodySquash *= 0.9;
      pose.headDy += 18;
      pose.eyeOpen = 0.35;
    }
    pose.glassesLift = 90 * Math.exp(-Math.pow((t - 0.32) / 0.22, 2)) + 8 * Math.exp(-t * 3) * Math.sin(t * 30);
    g.shake = 9 * Math.exp(-t * 3.5);
    g.tuft = 40 * Math.exp(-t * 2.5) * Math.cos(t * 18);
  }
  if (expr === "laugh") {
    // „ha-ha-ha” ~4,5 pe secundă: umerii și capul săltă puțin, gura respiră, capul se leagănă lent
    const b = Math.abs(Math.sin(t * Math.PI * 4.4));
    const fade = t < 0.15 ? t / 0.15 : 1;
    pose.bodyDy += 6 * b * fade;
    pose.headDy -= 7 * b * fade;
    pose.headTilt += 2.5 * Math.sin(t * Math.PI * 2 * 0.9);
    pose.mouthOpen = 0.66 + 0.26 * b;
    g.explainDy = 0;
    g.tuft = 7 * Math.sin(t * Math.PI * 4.4);
  }
  if (expr === "aww") {
    pose.headTilt += 6 * Math.sin(t * Math.PI * 2 * 0.7);
    pose.bodySquash += 0.02 * Math.sin(t * Math.PI * 2 * 1.4);
  }
  if (expr === "cringe") g.shake = 3.5;
  if (expr === "horror") g.shake = 2.2;
  if (expr === "gasp") g.shake = 3 * Math.exp(-t * 2);
  if (expr === "facepalm") {
    pose.headTilt += t > 0.5 ? 3.5 * Math.sin((t - 0.5) * Math.PI * 2 * 1.1) : 0;
    if (t > 0.2 && t < 0.35) pose.headDy += 14;
  }
  if (expr === "confused") {
    pose.headTilt += 2.5 * Math.sin(t * Math.PI * 2 * 0.9);
    g.scratch = 14 * Math.sin(t * Math.PI * 2 * 5);
  }
  if (expr === "diagnose") {
    g.penDx = 18 * Math.sin(t * Math.PI * 2 * 3.2);
    g.penDy = 8 * Math.sin(t * Math.PI * 2 * 6.4);
    pose.headDy += 4 * Math.sin(t * Math.PI * 2 * 1.2);
  }
  if (expr === "smug" && t < 1.4) pose.browRaiseL += 10 * Math.sin(t * Math.PI * 2 * 3);
  if (expr === "proud") pose.headDy -= 6 * Math.abs(Math.sin(t * Math.PI * 2 * 1.6));
  if (expr === "deadpan") {
    // clipire leeentă — gluma e în pauză
    const sb = t - 1.1;
    if (sb > 0 && sb < 0.55) pose.eyeOpen = Math.min(pose.eyeOpen, 0.42 * Math.abs(Math.cos((sb / 0.55) * Math.PI)));
  }

  // ---- viață: respirație, legănare, clipit, priviri scurte
  const still = expr === "deadpan" ? 0.15 : 1;
  pose.bodySquash += 0.008 * Math.sin((frame / fps) * Math.PI * 2 / 3.3) * still;
  pose.headDy += 3 * Math.sin((frame / fps) * Math.PI * 2 / 2.1 + seed) * still;
  pose.headTilt += 1.3 * Math.sin((frame / fps) * Math.PI * 2 / 4.2 + seed * 2) * still;
  if (p.look) {
    pose.lookX = lerp(pose.lookX, p.look.x, 0.85);
    pose.lookY = lerp(pose.lookY, p.look.y, 0.85);
  }
  const blinkEvery = 2.9 + (seed % 3) * 0.4;
  const bt = ((frame / fps) + seed * 0.37) % blinkEvery;
  if (bt < 0.13 && pose.eyeType === "open" && expr !== "deadpan" && expr !== "shock") {
    pose.eyeOpen = Math.min(pose.eyeOpen, Math.abs(bt / 0.065 - 1));
  }

  // ---- vorbire: forma gurii din foneme + volum, capul și sprâncenele pe accente
  let speaking = 0;
  if (p.talk && p.talkStart !== undefined) {
    const tf = frame - p.talkStart;
    const tt = tf / fps;
    if (tf >= 0 && tt <= p.talk.duration + 0.1) {
      const amp = p.talk.amp[Math.min(p.talk.amp.length - 1, Math.max(0, tf))] ?? 0;
      const { cur, prev: pv, since } = visemeAt(p.talk, tt);
      const blend = clamp(since / 0.06, 0, 1);
      const a = VISEME_SHAPES[pv];
      const b = VISEME_SHAPES[cur];
      const shape = {
        open: lerp(a.open, b.open, blend),
        width: lerp(a.width, b.width, blend),
        round: lerp(a.round, b.round, blend),
        teeth: lerp(a.teeth, b.teeth, blend),
        tongue: lerp(a.tongue, b.tongue, blend),
      };
      speaking = amp;
      const open = shape.open * (0.35 + 0.95 * amp);
      if (expr === "laugh") {
        pose.mouthOpen = Math.max(pose.mouthOpen, 0.6 + 0.35 * amp);
      } else if (pose.mouthType === "normal") {
        pose.mouthOpen = Math.max(open, pose.mouthOpen * 0.35);
        pose.mouthWidth = lerp(pose.mouthWidth, shape.width, 0.7);
        pose.mouthRound = shape.round;
        pose.mouthTeeth = Math.max(shape.teeth, pose.mouthTeeth * 0.5);
        pose.mouthTongue = shape.tongue;
      } else {
        pose.mouthOpen = Math.max(pose.mouthOpen, open * 0.6);
      }
      pose.headDy -= 9 * amp;
      pose.headTilt += 3.2 * amp * Math.sin(tt * 7.3);
      pose.browRaise += 9 * amp;
      g.explainDy = -45 * amp;
      g.tuft += 6 * amp * Math.sin(tt * 11);
    }
  }
  return { pose, k: armK, g, t, speaking };
};

// ------------------------------------------------------------------ părți desenate
const Eye: React.FC<{ pose: Pose; side: -1 | 1; id: string; t: number }> = ({ pose, side, id, t }) => {
  const cx = side * 108;
  const cy = -5;
  const s = pose.eyeSize * (side === -1 ? pose.eyeSizeL : 1);
  const sw = 9;
  if (pose.eyeType === "happy") {
    return (
      <g>
        <path d={`M ${cx - 56} ${cy + 14} Q ${cx} ${cy - 54} ${cx + 56} ${cy + 14}`} stroke={C.outline} strokeWidth={16} fill="none" strokeLinecap="round" />
        <path d={`M ${cx - 38} ${cy + 46} Q ${cx} ${cy + 60} ${cx + 38} ${cy + 46}`} stroke={C.skinShade} strokeWidth={9} fill="none" strokeLinecap="round" />
      </g>
    );
  }
  if (pose.eyeType === "closed") {
    return <path d={`M ${cx - 52} ${cy} Q ${cx} ${cy + 28} ${cx + 52} ${cy}`} stroke={C.outline} strokeWidth={14} fill="none" strokeLinecap="round" />;
  }
  if (pose.eyeType === "squeeze") {
    const o = side === -1 ? 1 : -1;
    return (
      <path
        d={`M ${cx - o * 48} ${cy - 40} L ${cx + o * 40} ${cy} L ${cx - o * 48} ${cy + 40}`}
        stroke={C.outline}
        strokeWidth={17}
        fill="none"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    );
  }
  if (pose.eyeType === "heart") {
    const pulse = 1 + 0.16 * Math.abs(Math.sin(t * Math.PI * 2 * 1.8));
    return (
      <g transform={`translate(${cx} ${cy}) scale(${pulse * s})`}>
        <path d={heartPath(62)} fill={C.heart} stroke={C.outline} strokeWidth={8} />
        <ellipse cx={-22} cy={-26} rx={12} ry={8} fill="#fff" opacity={0.85} transform="rotate(-30 -22 -26)" />
      </g>
    );
  }
  if (pose.eyeType === "dots") return <circle cx={cx} cy={cy} r={12} fill={C.outline} />;
  const rx = 66 * s;
  const ry = 78 * s;
  const ir = 37 * s * (0.4 + 0.6 * pose.pupil);
  const pr = 19 * s * pose.pupil;
  const ix = cx + pose.lookX * (rx - ir - 8);
  const iy = cy + pose.lookY * (ry - ir - 10);
  const open = clamp(pose.eyeOpen, 0, 1);
  const lidY = cy - ry + 2 * ry * (1 - open);
  const half = open >= 0.999 ? 0 : rx * Math.sqrt(Math.max(0, 1 - Math.pow((lidY - cy) / ry, 2)));
  return (
    <g>
      <defs>
        <clipPath id={`${id}-eye${side}`}>
          <ellipse cx={cx} cy={cy} rx={rx} ry={ry} />
        </clipPath>
      </defs>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="#fff" />
      <g clipPath={`url(#${id}-eye${side})`}>
        <circle cx={ix} cy={iy} r={ir} fill={C.iris} />
        <circle cx={ix} cy={iy} r={ir * 0.62} fill="#7A4A2C" opacity={0.6} />
        <circle cx={ix} cy={iy} r={pr} fill={C.pupil} />
        <circle cx={ix - ir * 0.35} cy={iy - ir * 0.38} r={Math.max(5, ir * 0.28)} fill="#fff" />
        <circle cx={ix + ir * 0.3} cy={iy + ir * 0.32} r={Math.max(3, ir * 0.13)} fill="#fff" />
        {open < 0.999 ? <rect x={cx - rx - 6} y={cy - ry - 6} width={rx * 2 + 12} height={Math.max(0, lidY - (cy - ry) + 6)} fill={C.skin} /> : null}
      </g>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="none" stroke={C.outline} strokeWidth={sw} />
      {open < 0.999 ? (
        <line x1={cx - half - 2} y1={lidY} x2={cx + half + 2} y2={lidY} stroke={C.outline} strokeWidth={10} strokeLinecap="round" />
      ) : null}
      {/* gene */}
      <path
        d={`M ${cx + side * rx * 0.82} ${Math.min(lidY + 6, cy - ry * 0.4)} l ${side * 22} ${-14}`}
        stroke={C.outline}
        strokeWidth={8}
        strokeLinecap="round"
      />
    </g>
  );
};

const Mouth: React.FC<{ pose: Pose; id: string }> = ({ pose, id }) => {
  const mx = pose.mouthSkew * 0.4;
  const my = 168;
  const w = 78 * pose.mouthWidth * (1 - 0.42 * pose.mouthRound);
  const s = pose.mouthSmile;
  const o = clamp(pose.mouthOpen, 0, 1.1);
  const skew = pose.mouthSkew;
  const L: [number, number] = [mx - w, my - s * 30 + skew * 0.35];
  const R: [number, number] = [mx + w, my - s * 30 - skew * 0.35];
  if (pose.mouthType === "grimace") {
    const hh = 36 + 44 * o;
    const ww = 92 * pose.mouthWidth;
    return (
      <g>
        <rect x={mx - ww} y={my - hh / 2} width={ww * 2} height={hh} rx={hh / 2.2} fill={C.teeth} stroke={C.outline} strokeWidth={9} />
        <line x1={mx - ww + 12} y1={my} x2={mx + ww - 12} y2={my} stroke={C.outline} strokeWidth={5} />
        {[-2, -1, 0, 1, 2].map((i) => (
          <line key={i} x1={mx + i * ww * 0.34} y1={my - hh / 2 + 3} x2={mx + i * ww * 0.34} y2={my + hh / 2 - 3} stroke={C.outline} strokeWidth={4} />
        ))}
      </g>
    );
  }
  if (pose.mouthType === "wobble" && o < 0.15) {
    const pts = Array.from({ length: 13 }, (_, i) => {
      const x = mx - w + (2 * w * i) / 12;
      return `${i ? "L" : "M"} ${x} ${my + 7 * Math.sin(i * 1.6)}`;
    }).join(" ");
    return <path d={pts} stroke={C.outline} strokeWidth={10} fill="none" strokeLinecap="round" strokeLinejoin="round" />;
  }
  if (o < 0.06) {
    return (
      <path
        d={`M ${L[0]} ${L[1]} Q ${mx} ${my + s * 46} ${R[0]} ${R[1]}`}
        stroke={C.outline}
        strokeWidth={11}
        fill="none"
        strokeLinecap="round"
      />
    );
  }
  const up = my - s * 6 - o * 12 - pose.mouthRound * o * 26;
  const low = my + o * 108 + Math.max(0, s) * 34 + pose.mouthRound * o * 20;
  const d = `M ${L[0]} ${L[1]} Q ${mx} ${up} ${R[0]} ${R[1]} Q ${mx} ${low} ${L[0]} ${L[1]} Z`;
  return (
    <g>
      <defs>
        <clipPath id={`${id}-mouth`}>
          <path d={d} />
        </clipPath>
      </defs>
      <path d={d} fill={C.mouth} />
      <g clipPath={`url(#${id}-mouth)`}>
        {pose.mouthTeeth > 0.05 ? (
          <rect x={mx - w * 1.2} y={up - 40} width={w * 2.4} height={40 + 22 * pose.mouthTeeth + (up - (L[1] + R[1]) / 2) * -0.2} fill={C.teeth} />
        ) : null}
        {pose.mouthTongue > 0.05 ? (
          <ellipse cx={mx} cy={low - 6} rx={w * 0.62} ry={20 + 34 * o * pose.mouthTongue} fill={C.tongue} />
        ) : null}
      </g>
      <path d={d} fill="none" stroke={C.outline} strokeWidth={10} strokeLinejoin="round" />
    </g>
  );
};

const Brows: React.FC<{ pose: Pose }> = ({ pose }) => (
  <g>
    {([-1, 1] as const).map((side) => {
      const base = -158 - pose.browRaise - (side === -1 ? pose.browRaiseL : 0);
      const tilt = pose.browTilt * 32;
      const inner: [number, number] = [side * 42, base - tilt];
      const outer: [number, number] = [side * 172, base + tilt * 0.55];
      const mid: [number, number] = [side * 108, base - 22 - tilt * 0.2];
      return (
        <path
          key={side}
          d={`M ${inner[0]} ${inner[1]} Q ${mid[0]} ${mid[1]} ${outer[0]} ${outer[1]}`}
          stroke={C.brow}
          strokeWidth={30}
          fill="none"
          strokeLinecap="round"
        />
      );
    })}
  </g>
);

const FACE = "M 0 -262 C 152 -262 254 -162 254 -20 C 254 138 152 274 0 274 C -152 274 -254 138 -254 -20 C -254 -162 -152 -262 0 -262 Z";

const Head: React.FC<{ pose: Pose; id: string; t: number; tuft: number; expr: ExprName }> = ({ pose, id, t, tuft, expr }) => {
  const gl = pose.glassesLift;
  return (
    <g>
      {/* urechi */}
      {([-1, 1] as const).map((s) => (
        <g key={s}>
          <ellipse cx={s * 252} cy={20} rx={42} ry={62} fill={C.skin} stroke={C.outline} strokeWidth={10} />
          <ellipse cx={s * 256} cy={22} rx={20} ry={36} fill={C.skinShade} />
        </g>
      ))}
      <defs>
        <clipPath id={`${id}-face`}>
          <path d={FACE} />
        </clipPath>
      </defs>
      <path d={FACE} fill={C.skin} />
      <g clipPath={`url(#${id}-face)`}>
        <ellipse cx={150} cy={60} rx={130} ry={260} fill={C.skinShade} opacity={0.35} />
        <rect x={-260} y={-280} width={520} height={330} fill="#7FA8FF" opacity={0.55 * pose.pale} />
        <rect x={-260} y={-280} width={520} height={560} fill="#FF3B2F" opacity={0.45 * pose.red} />
      </g>
      <path d={FACE} fill="none" stroke={C.outline} strokeWidth={11} />
      {/* obraji: roșeață + liniuțe când e foarte emoționat, pistrui */}
      {([-1, 1] as const).map((s) => (
        <g key={s} opacity={clamp(pose.blush, 0, 1.4) / 1.4}>
          <ellipse cx={s * 168} cy={118} rx={56} ry={30} fill={C.blush} opacity={0.6} />
          {pose.blush > 0.9
            ? [0, 1, 2].map((i) => (
                <line key={i} x1={s * 140 + i * 22 - 10} y1={104} x2={s * 140 + i * 22 - 22} y2={132} stroke="#E2475A" strokeWidth={6} strokeLinecap="round" />
              ))
            : null}
        </g>
      ))}
      {([-1, 1] as const).map((s) => (
        <g key={`f${s}`} fill="#C9805C" opacity={0.7}>
          <circle cx={s * 150} cy={78} r={5} />
          <circle cx={s * 172} cy={92} r={4} />
          <circle cx={s * 132} cy={95} r={4} />
        </g>
      ))}
      <Eye pose={pose} side={-1} id={id} t={t} />
      <Eye pose={pose} side={1} id={id} t={t} />
      {/* nas */}
      <ellipse cx={0} cy={98} rx={38} ry={29} fill={C.skinShade} stroke={C.outline} strokeWidth={8} />
      <ellipse cx={-11} cy={89} rx={11} ry={7} fill={C.skinLight} />
      <Mouth pose={pose} id={id} />
      {/* ochelari: sar de pe nas la șoc, alunecă la privirea „deadpan” */}
      <g transform={`translate(0 ${-gl + pose.glassesSlide}) rotate(${gl * 0.08})`}>
        {([-1, 1] as const).map((s) => (
          <g key={s}>
            <circle cx={s * 108} cy={-5} r={104} fill="#CFEFFF" opacity={0.13} />
            <path d={`M ${s * 108 - 52} ${-66} L ${s * 108 - 22} ${-92}`} stroke="#fff" strokeWidth={10} strokeLinecap="round" opacity={0.6} />
            <path d={`M ${s * 108 - 66} ${-30} L ${s * 108 - 52} ${-44}`} stroke="#fff" strokeWidth={8} strokeLinecap="round" opacity={0.5} />
            <circle cx={s * 108} cy={-5} r={104} fill="none" stroke={C.frame} strokeWidth={16} />
            <line x1={s * 210} y1={-22} x2={s * 252} y2={-6} stroke={C.frame} strokeWidth={14} strokeLinecap="round" />
          </g>
        ))}
        <path d="M -8 -30 Q 0 -44 8 -30" stroke={C.frame} strokeWidth={14} fill="none" strokeLinecap="round" />
      </g>
      {/* păr: masa principală + moțul (semnătura lui), care sare cu mișcarea */}
      <path
        d="M -268 -30 C -292 -210 -196 -340 -30 -352 C 140 -366 268 -286 274 -110 C 276 -70 270 -44 262 -26 L 236 -70 C 222 -150 168 -210 84 -206 C 34 -204 4 -178 -30 -182 C -96 -192 -186 -176 -228 -92 L -246 -26 Z"
        fill={C.hair}
        stroke={C.outline}
        strokeWidth={11}
        strokeLinejoin="round"
      />
      <path d="M -170 -250 C -110 -300 -20 -318 60 -300" stroke={C.hairLight} strokeWidth={14} fill="none" strokeLinecap="round" />
      <path d="M 90 -290 C 150 -280 200 -250 226 -200" stroke={C.hairLight} strokeWidth={11} fill="none" strokeLinecap="round" />
      <g transform={`rotate(${tuft} 70 -338)`}>
        <path
          d="M 20 -338 C 6 -430 76 -490 168 -470 C 120 -452 100 -410 110 -350 Z"
          fill={C.hair}
          stroke={C.outline}
          strokeWidth={11}
          strokeLinejoin="round"
        />
        <path d="M -40 -340 C -60 -400 -20 -440 30 -444 C 0 -420 -6 -390 4 -346 Z" fill={C.hairDark} stroke={C.outline} strokeWidth={10} strokeLinejoin="round" />
      </g>
      <Brows pose={pose} />
      {/* lacrimi de râs, picături de transpirație, linii de groază, sclipire pe ochelari */}
      {expr === "laugh" && pose.eyeType === "happy" && t > 0.5
        ? ([-1, 1] as const).map((s) => (
            <g key={s} transform={`translate(${s * 176} ${8 + 3 * Math.sin(t * 9 + s)})`}>
              <path d="M 0 -16 C 9 -4 12 3 12 8 C 12 15 6 20 0 20 C -6 20 -12 15 -12 8 C -12 3 -9 -4 0 -16 Z" fill={C.tear} stroke={C.outline} strokeWidth={4} />
              <circle cx={-3} cy={6} r={3} fill="#fff" />
            </g>
          ))
        : null}
      {pose.pale > 0.5 ? (
        <g clipPath={`url(#${id}-face)`} opacity={(pose.pale - 0.5) * 2}>
          {[-150, -100, -50, 0, 50, 100, 150].map((x, i) => (
            <line key={x} x1={x} y1={-262} x2={x} y2={-150 - (i % 2) * 40} stroke="#5B4BB5" strokeWidth={9} strokeLinecap="round" />
          ))}
        </g>
      ) : null}
      {expr === "cringe" || expr === "horror" || expr === "gasp"
        ? [0, 1].map((i) => {
            const ph = (t * 0.9 + i * 0.5) % 1;
            return (
              <g key={i} transform={`translate(${210 + i * 26} ${-200 + 260 * ph}) scale(${1 - 0.2 * ph})`} opacity={1 - ph * 0.6}>
                <path d="M 0 -34 C 18 -8 22 4 22 12 C 22 26 12 34 0 34 C -12 34 -22 26 -22 12 C -22 4 -18 -8 0 -34 Z" fill="#9AD8FF" stroke={C.outline} strokeWidth={5} />
              </g>
            );
          })
        : null}
      {expr === "proud" || expr === "smug" ? (
        <g transform={`translate(${-60} ${-70}) scale(${0.6 + 0.5 * Math.abs(Math.sin(t * 5))})`}>
          <path d="M 0 -34 L 8 -8 L 34 0 L 8 8 L 0 34 L -8 8 L -34 0 L -8 -8 Z" fill="#fff" />
        </g>
      ) : null}
    </g>
  );
};

const Torso: React.FC = () => (
  <g>
    {/* gât */}
    <rect x={480} y={1180} width={120} height={250} fill={C.skin} stroke={C.outline} strokeWidth={10} />
    <ellipse cx={540} cy={1255} rx={64} ry={26} fill={C.skinShade} />
    {/* halat */}
    <path
      d="M 150 1960 C 152 1660 214 1498 344 1440 L 462 1394 L 618 1394 L 736 1440 C 866 1498 928 1660 930 1960 Z"
      fill={C.coat}
      stroke={C.outline}
      strokeWidth={11}
      strokeLinejoin="round"
    />
    <path d="M 840 1500 C 900 1580 920 1700 926 1960 L 860 1960 C 858 1760 850 1620 800 1520 Z" fill={C.coatShade} />
    <path d="M 240 1500 C 190 1580 166 1700 160 1960 L 214 1960 C 220 1760 232 1640 276 1530 Z" fill={C.coatShade} />
    {/* bluza de uniformă în V */}
    <path d="M 462 1394 L 618 1394 L 540 1610 Z" fill={C.scrubs} stroke={C.outline} strokeWidth={10} strokeLinejoin="round" />
    <path d="M 492 1394 L 588 1394 L 540 1478 Z" fill={C.skin} stroke={C.outline} strokeWidth={8} strokeLinejoin="round" />
    {/* revere */}
    {([-1, 1] as const).map((s) => (
      <path
        key={s}
        d={`M ${540 + s * 78} 1394 L ${540 + s * 170} 1452 L ${540 + s * 118} 1530 L ${540 + s * 44} 1700 L ${540 + s * 6} 1640 Z`}
        fill={C.coatShade}
        stroke={C.outline}
        strokeWidth={9}
        strokeLinejoin="round"
      />
    ))}
    {/* stetoscop */}
    <g fill="none" strokeLinecap="round">
      <path d="M 470 1400 C 408 1490 414 1600 520 1660" stroke={C.outline} strokeWidth={22} />
      <path d="M 610 1400 C 672 1490 666 1600 560 1660" stroke={C.outline} strokeWidth={22} />
      <path d="M 470 1400 C 408 1490 414 1600 520 1660" stroke="#3B4650" strokeWidth={11} />
      <path d="M 610 1400 C 672 1490 666 1600 560 1660" stroke="#3B4650" strokeWidth={11} />
      <path d="M 520 1660 Q 540 1672 560 1660 M 540 1668 L 548 1740" stroke={C.outline} strokeWidth={20} />
      <path d="M 520 1660 Q 540 1672 560 1660 M 540 1668 L 548 1740" stroke="#3B4650" strokeWidth={10} />
    </g>
    <circle cx={550} cy={1772} r={38} fill={C.steel} stroke={C.outline} strokeWidth={10} />
    <circle cx={550} cy={1772} r={20} fill="#8C98A3" />
    {/* buzunar cu pixuri */}
    {[["#2F6BFF", 262], ["#FF4D4D", 292], ["#FFC83A", 322]].map(([c, x]) => (
      <rect key={x as number} x={(x as number) - 9} y={1520} width={18} height={80} rx={9} fill={c as string} stroke={C.outline} strokeWidth={6} />
    ))}
    <rect x={236} y={1570} width={136} height={110} rx={10} fill={C.coat} stroke={C.outline} strokeWidth={9} />
    {/* ecuson */}
    <rect x={664} y={1540} width={176} height={74} rx={16} fill="#fff" stroke={C.outline} strokeWidth={8} />
    <Paw x={702} y={1578} s={1.25} fill={C.scrubs} />
    <text x={728} y={1592} fontFamily="Rubik" fontWeight={900} fontSize={34} fill={C.scrubsDark}>
      DR.MAX
    </text>
  </g>
);

const Clipboard: React.FC<{ x: number; y: number; rot: number }> = ({ x, y, rot }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <rect x={-150} y={-200} width={300} height={390} rx={22} fill="#2D8CFF" stroke={C.outline} strokeWidth={11} />
    <rect x={-120} y={-160} width={240} height={325} rx={8} fill="#FFFDF7" />
    {[0, 1, 2, 3, 4].map((i) => (
      <line key={i} x1={-90} y1={-90 + i * 48} x2={80 - (i % 2) * 40} y2={-90 + i * 48} stroke="#A9C1E6" strokeWidth={8} strokeLinecap="round" />
    ))}
    <Paw x={70} y={-120} s={1.1} fill="#FF7E86" />
    <path d="M -110 -50 l 14 16 l 26 -30 M -110 46 l 14 16 l 26 -30" stroke="#E53935" strokeWidth={8} fill="none" strokeLinecap="round" />
    <rect x={-60} y={-222} width={120} height={50} rx={12} fill={C.steel} stroke={C.outline} strokeWidth={9} />
  </g>
);

// ------------------------------------------------------------------ brațe
const shoulder = (side: -1 | 1): [number, number] => [side === -1 ? 362 : 718, 1468];

const Arm: React.FC<{
  side: -1 | 1;
  from: ArmPose;
  to: ArmPose;
  k: number;
  extra: { dx: number; dy: number };
  wiggle: number;
}> = ({ side, from, to, k, extra, wiggle }) => {
  const S = shoulder(side);
  const e: [number, number] = [lerp(from.e[0], to.e[0], k), lerp(from.e[1], to.e[1], k)];
  const w: [number, number] = [lerp(from.w[0], to.w[0], k) + extra.dx, lerp(from.w[1], to.w[1], k) + extra.dy];
  // mâna continuă direcția antebrațului (-y local = de la cot spre încheietură), plus rotația pozei
  const ang = (Math.atan2(w[0] - e[0], -(w[1] - e[1])) * 180) / Math.PI + lerp(from.rot, to.rot, k);
  const hand = k > 0.4 ? to.hand : from.hand;
  return (
    <g>
      <Capsules
        segs={[
          [S[0], S[1], e[0], e[1], 88],
          [e[0], e[1], w[0], w[1], 82],
        ]}
        fill={C.coat}
      />
      <circle cx={w[0]} cy={w[1]} r={38} fill={C.coatShade} stroke={C.outline} strokeWidth={9} />
      <Hand type={hand} x={w[0]} y={w[1]} angle={ang} wiggle={wiggle} />
    </g>
  );
};

// ------------------------------------------------------------------ personajul
export const DocMax: React.FC<CharacterProps> = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { pose, k, g, t } = computePose(frame, fps, props);
  // mișcare secundară: moțul rămâne puțin în urma capului
  const before = computePose(frame - 3, fps, props).pose;
  const tuft = g.tuft + clamp((pose.headTilt - before.headTilt) * -2.2 + (pose.headDy - before.headDy) * 0.9, -30, 30);
  const id = `dm${props.seed ?? 1}${props.view ?? "full"}`;
  const sx = 1 / Math.sqrt(pose.bodySquash);
  const shakeX = g.shake * Math.sin(frame * 2.7);
  const shakeY = g.shake * 0.6 * Math.cos(frame * 3.1);
  const hx = 540 + pose.headDx + shakeX;
  const hy = 1300 + pose.headDy + shakeY;
  const hsx = 1 / Math.sqrt(pose.headSquash);
  const prevPose = { ...NEUTRAL, ...EXPRESSIONS[props.prevExpr ?? "idle"] };
  const armFromL = ARMS_L[prevPose.armL];
  const armFromR = ARMS_R[prevPose.armR];
  const armToL = ARMS_L[pose.armL];
  const armToR = ARMS_R[pose.armR];
  const extraR = {
    dx: (pose.armR === "pen" ? g.penDx : 0),
    dy: (pose.armR === "slap" ? g.slapDy : 0) + (pose.armR === "explain" ? g.explainDy : 0) + (pose.armR === "pen" ? g.penDy : 0),
  };
  const extraL = { dx: pose.armL === "scratch" ? g.scratch : 0, dy: pose.armL === "explain" ? g.explainDy * 0.5 : 0 };
  const showClip = pose.armL === "clipboard" && k > 0.2;
  const clipW = [lerp(armFromL.w[0], armToL.w[0], k), lerp(armFromL.w[1], armToL.w[1], k)];
  const vb = props.view === "bust" ? "90 560 900 900" : "0 0 1080 1920";
  const arms = (front: boolean) => (
    <>
      {armToL.front === front ? <Arm side={-1} from={armFromL} to={armToL} k={k} extra={extraL} wiggle={0} /> : null}
      {armToR.front === front ? <Arm side={1} from={armFromR} to={armToR} k={k} extra={extraR} wiggle={0} /> : null}
    </>
  );
  return (
    <svg viewBox={vb} width="100%" height="100%" style={{ overflow: "visible" }}>
      <g transform={`translate(540 1960) rotate(${pose.bodyLean}) scale(${sx} ${pose.bodySquash}) translate(-540 -1960) translate(0 ${pose.bodyDy})`}>
        <Torso />
        {showClip ? <Clipboard x={clipW[0] + 40} y={clipW[1] - 90} rot={-10} /> : null}
        {arms(false)}
        <g transform={`translate(${hx} ${hy}) rotate(${pose.headTilt}) scale(${hsx} ${pose.headSquash}) translate(0 -250)`}>
          <Head pose={pose} id={id} t={t} tuft={tuft} expr={props.expr} />
        </g>
        {arms(true)}
      </g>
    </svg>
  );
};

export const headCenter = (frame: number, fps: number, props: CharacterProps) => {
  const { pose } = computePose(frame, fps, props);
  return { x: 540 + pose.headDx, y: 1050 + pose.headDy };
};

export { interpolate };
