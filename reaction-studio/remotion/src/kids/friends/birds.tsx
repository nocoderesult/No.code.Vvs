import React from "react";
import { Cheeks, Defs, Eyes, Gloss, INK, Jelly, Pal, Pose, V2, bez, blob, clamp, cloud, gait, lerp2, oval, tube } from "./kit";

// Păsările lui Blup, desenate de noi în aceeași rețetă ca ferma și jungla: corp-ou de jeleu, ochii lui Blup,
// obrăjori, picioare subțiri care pășesc. Fiecare are semnul după care o recunoaște un copil din prima: discul
// feței și moțurile bufniței, ciocul încovoiat al papagalului, burta albă a pinguinului, gâtul și piciorul ridicat
// al flamingoului, creasta și coada cocoșului, capul alb al vulturului, gâtul lebedei, evantaiul păunului, ciocul
// tucanului, gâtul lung și genele struțului. Culori de jucărie, nu personaje din filme.

const side = [-1, 1] as const;

// aripă: un oval cu pene rotunjite pe marginea de jos
const wingD = (cx: number, cy: number, rx: number, ry: number, bumps = 4): string => {
  const pts: V2[] = [];
  const n = 64;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const s = Math.sin(a);
    const k = s > 0 ? 1 + 0.1 * Math.abs(Math.sin(a * bumps)) * s : 1;
    pts.push([cx + Math.cos(a) * rx * k, cy + s * ry * k]);
  }
  return blob(pts);
};

// piciorul subțire de pasăre cu trei degete (și gheare, la bufniță și vultur)
const Feet: React.FC<{ x: number; lift: number; c: string; line: string; top?: number; w?: number; claw?: string; toe?: number }> = ({ x, lift, c, line, top = -48, w = 8, claw, toe = 22 }) => (
  <g transform={`translate(0 ${-lift})`}>
    <path d={`M ${x} ${top} L ${x} -6`} stroke={line} strokeWidth={w + 6} strokeLinecap="round" />
    <path d={`M ${x} ${top} L ${x} -6`} stroke={c} strokeWidth={w} strokeLinecap="round" />
    {[-1, 0, 1].map((k) => (
      <g key={k}>
        <path d={`M ${x} -6 L ${x + k * toe} ${k === 0 ? 6 : 2}`} stroke={line} strokeWidth={13} strokeLinecap="round" />
        <path d={`M ${x} -6 L ${x + k * toe} ${k === 0 ? 6 : 2}`} stroke={c} strokeWidth={7} strokeLinecap="round" />
        {claw ? <circle cx={x + k * (toe + 5)} cy={k === 0 ? 10 : 6} r={4.5} fill={claw} /> : null}
      </g>
    ))}
  </g>
);

// laba cu membrană (pinguin, lebădă, flamingo)
const Web: React.FC<{ x: number; lift: number; g: string; line: string; w?: number }> = ({ x, lift, g, line, w = 34 }) => (
  <path d={`M ${x - w} ${-lift} Q ${x} ${8 - lift} ${x + w} ${-lift} L ${x + 10} ${-30 - lift} L ${x - 10} ${-30 - lift} Z`} fill={`url(#${g})`} stroke={line} strokeWidth={5} strokeLinejoin="round" />
);

// cioc mic, din față (vârful în jos). Pe sunet ciocul de sus se ridică și se scurtează, iar între el și ciocul de jos
// se vede gura (întunecată, cu limba roz)
const Beak: React.FC<{ x: number; y: number; w: number; h: number; g: string; pal: Pal; open: number; hook?: number }> = ({ x, y, w, h, g, pal, open, hook = 0 }) => {
  const o = clamp(open, 0, 1);
  const up = y - o * h * 0.12;
  const tip = up + h * (1 - 0.42 * o);
  const gap = up + h * 0.5;
  const ly = gap + o * h * 0.42;
  return (
    <g>
      {o > 0.06 ? (
        <g>
          <ellipse cx={x} cy={gap + o * h * 0.22} rx={w * 0.66} ry={h * 0.16 + o * h * 0.3} fill={INK} />
          <ellipse cx={x} cy={gap + o * h * 0.36} rx={w * 0.36} ry={h * 0.05 + o * h * 0.1} fill="#FF7A95" />
          <path d={`M ${x - w * 0.62} ${ly} Q ${x} ${ly + h * 0.08} ${x + w * 0.62} ${ly} Q ${x + w * 0.3} ${ly + h * 0.3} ${x} ${ly + h * 0.42} Q ${x - w * 0.3} ${ly + h * 0.3} ${x - w * 0.62} ${ly} Z`} fill={`url(#${g})`} stroke={pal.line} strokeWidth={4} strokeLinejoin="round" />
        </g>
      ) : null}
      <path d={`M ${x - w} ${up} Q ${x} ${up - h * 0.32} ${x + w} ${up} Q ${x + w * 0.5} ${up + (tip - up) * 0.62} ${x + hook} ${tip} Q ${x - w * 0.5} ${up + (tip - up) * 0.62} ${x - w} ${up} Z`} fill={`url(#${g})`} stroke={pal.line} strokeWidth={4} strokeLinejoin="round" />
      <ellipse cx={x - w * 0.32} cy={up - h * 0.04} rx={w * 0.3} ry={h * 0.1} fill="#fff" opacity={0.6} />
    </g>
  );
};

// —— BUFNIȚA ——
const OWL: Record<string, Pal> = {
  body: { hi: "#D9A877", base: "#A8703F", lo: "#7A4A22", line: "#4E2C10" },
  face: { hi: "#FFF8EC", base: "#F7E4C4", lo: "#E2C394", line: "#A8824E" },
  belly: { hi: "#FBEBD2", base: "#EED2A6", lo: "#D2AE78", line: "#9A7240" },
  beak: { hi: "#FFE9A0", base: "#F5B731", lo: "#D88E10", line: "#8E5A06" },
};
export const Owl: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.5);
  const k = clamp(p.act, 0, 1);
  const tilt = k * 8 * Math.sin(p.f * 0.32);
  const flap = k * 16 * Math.abs(Math.sin(p.f * 0.7));
  const body = oval(0, -248, 176, 232, 18, 0.04, 0.1);
  const disc = [oval(-62, -330, 84, 82, 14), oval(62, -330, 84, 82, 14)];
  return (
    <g>
      <Defs id={id} pal={OWL} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <Feet x={-54} lift={g.a} c="#F2A33A" line="#9A5A08" top={-36} claw="#4E2C10" />
      <Feet x={54} lift={g.b} c="#F2A33A" line="#9A5A08" top={-36} claw="#4E2C10" />
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.2} 0 -40)`}>
        {side.map((sd) => (
          <g key={`t${sd}`} transform={`rotate(${sd * k * 10 * Math.sin(p.f * 0.6)} ${sd * 100} -440)`}>
            <path d={`M ${sd * 58} -448 C ${sd * 84} -500 ${sd * 120} -530 ${sd * 170} -546 C ${sd * 150} -524 ${sd * 146} -508 ${sd * 152} -490 C ${sd * 140} -496 ${sd * 132} -490 ${sd * 140} -470 C ${sd * 150} -446 ${sd * 146} -424 ${sd * 140} -410 Z`} fill={`url(#${id}body)`} stroke={OWL.body.line} strokeWidth={5} strokeLinejoin="round" />
          </g>
        ))}
        {side.map((sd) => (
          <path key={`w${sd}`} d={wingD(sd * 164, -214, 52, 118, 4)} transform={`rotate(${sd * (4 + flap)} ${sd * 150} -320)`} fill={`url(#${id}body)`} stroke={OWL.body.line} strokeWidth={5} />
        ))}
        <Jelly d={body} g={`${id}body`} pal={OWL.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          <path d={oval(0, -150, 120, 122, 14)} fill={`url(#${id}belly)`} />
          {[[-56, -196], [0, -206], [56, -196], [-30, -150], [30, -150], [-60, -104], [0, -110], [60, -104]].map(([x, y]) => (
            <path key={`${x}${y}`} d={`M ${x - 13} ${y - 6} Q ${x} ${y + 8} ${x + 13} ${y - 6}`} stroke={OWL.belly.line} strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.7} />
          ))}
        </g>
        <Gloss x={-104} y={-402} rx={34} ry={15} soft={`${id}-soft`} />
        <g transform={`rotate(${tilt} 0 -320)`}>
          {disc.map((d, i) => <path key={`do${i}`} d={d} fill="none" stroke={OWL.face.line} strokeWidth={9} />)}
          {disc.map((d, i) => <path key={`df${i}`} d={d} fill={`url(#${id}face)`} />)}
          <Eyes x={0} y={-334} dx={62} s={1.12} pose={p} lidColor={OWL.face.base} line={OWL.face.line} />
          <Cheeks x={0} y={-276} dx={110} soft={`${id}-soft`} r={18} />
          <Beak x={0} y={-294} w={23} h={46} g={`${id}beak`} pal={OWL.beak} open={p.talk * 1.2} />
        </g>
      </g>
    </g>
  );
};

// —— PAPAGALUL ——
const PAR: Record<string, Pal> = {
  body: { hi: "#AEEA8E", base: "#56BE4E", lo: "#33923A", line: "#1E6024" },
  head: { hi: "#FFF6A8", base: "#FFD83A", lo: "#EBAE1E", line: "#9A7000" },
  wing: { hi: "#86D4FF", base: "#2E9BE6", lo: "#1A6EB4", line: "#0E4A80" },
  tail: { hi: "#FF9A8A", base: "#EE4B3A", lo: "#BE2A1E", line: "#7E140C" },
  beak: { hi: "#FFFFFF", base: "#F2ECDF", lo: "#D2C6AE", line: "#7E725A" },
  dark: { hi: "#6A6470", base: "#3E3944", lo: "#26222A", line: "#16131A" },
};
export const Parrot: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.5);
  const k = clamp(p.act, 0, 1);
  const bobH = k * 14 * Math.sin(p.f * 0.9);
  const flap = k * 22 * Math.abs(Math.sin(p.f * 0.8));
  const body = oval(0, -196, 124, 148, 16, 0.02, 0.08);
  const head = oval(0, -378, 132, 122, 16, 0.04, 0.06);
  const o = clamp(p.talk * 1.3, 0, 1);
  return (
    <g>
      <Defs id={id} pal={PAR} />
      <defs>
        <clipPath id={`${id}hc`}><path d={head} /></clipPath>
      </defs>
      <path d={tube(bez([[20, -150], [44, -90], [58, -40], [86, 4]], 8), 46, 28)} fill={`url(#${id}wing)`} stroke={PAR.wing.line} strokeWidth={5} strokeLinejoin="round" />
      <path d={tube(bez([[-10, -150], [10, -90], [24, -40], [44, 10]], 8), 50, 30)} fill={`url(#${id}tail)`} stroke={PAR.tail.line} strokeWidth={5} strokeLinejoin="round" />
      <Feet x={-46} lift={g.a} c="#A49EAC" line="#5A5462" top={-40} />
      <Feet x={46} lift={g.b} c="#A49EAC" line="#5A5462" top={-40} />
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.2} 0 -40)`}>
        {side.map((sd) => (
          <g key={`w${sd}`} transform={`rotate(${sd * (8 + flap)} ${sd * 112} -270)`}>
            <path d={wingD(sd * 130, -190, 50, 108, 4)} fill={`url(#${id}body)`} stroke={PAR.body.line} strokeWidth={5} />
            <path d={wingD(sd * 132, -142, 40, 56, 3)} fill={`url(#${id}wing)`} stroke={PAR.wing.line} strokeWidth={4} />
            <path d={oval(sd * 128, -236, 30, 22, 10)} fill={`url(#${id}tail)`} opacity={0.9} />
          </g>
        ))}
        <Jelly d={body} g={`${id}body`} pal={PAR.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <path d={oval(0, -168, 70, 84, 12)} fill={`url(#${id}head)`} opacity={0.35} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2 - bobH}) rotate(${g.sway * 1.4 + k * 5 * Math.sin(p.f * 0.45)} 0 -260)`}>
        <Jelly d={head} g={`${id}body`} pal={PAR.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}hc)`}>
          <path d={oval(0, -486, 112, 74, 14)} fill={`url(#${id}head)`} />
        </g>
        <path d={head} fill="none" stroke={PAR.body.line} strokeWidth={5} opacity={0.9} />
        <Gloss x={-70} y={-452} rx={34} ry={14} soft={`${id}-soft`} />
        {side.map((sd) => (
          <ellipse key={`r${sd}`} cx={sd * 54} cy={-392} rx={40} ry={44} fill="#FFFFFF" opacity={0.85} />
        ))}
        <Eyes x={0} y={-394} dx={54} s={0.9} pose={p} lidColor="#FFFFFF" line={PAR.body.line} />
        <Cheeks x={0} y={-330} dx={96} soft={`${id}-soft`} r={18} />
        {/* ciocul încovoiat: falca de jos (închisă la culoare) se lasă pe „Cip, cip!” */}
        <path d={`M -28 -318 Q 0 -300 28 -318 Q 22 ${-288 + o * 22} 0 ${-280 + o * 30} Q -22 ${-288 + o * 22} -28 -318 Z`} fill={`url(#${id}dark)`} stroke={PAR.dark.line} strokeWidth={4} strokeLinejoin="round" />
        {o > 0.06 ? <ellipse cx={0} cy={-300 + o * 12} rx={14} ry={5 + o * 6} fill="#FF7A95" /> : null}
        <g transform={`translate(0 ${-o * 8})`}>
          <path d="M -40 -344 Q 0 -380 40 -344 Q 44 -304 14 -276 Q 2 -264 -4 -276 Q -36 -306 -40 -344 Z" fill={`url(#${id}beak)`} stroke={PAR.beak.line} strokeWidth={4} strokeLinejoin="round" />
          <path d="M -16 -330 Q -6 -310 -2 -286" stroke={PAR.beak.lo} strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.8} />
          <ellipse cx={-16} cy={-350} rx={12} ry={5} fill="#fff" opacity={0.7} />
          {side.map((sd) => <circle key={`n${sd}`} cx={sd * 14} cy={-352} r={3.5} fill={PAR.beak.line} opacity={0.7} />)}
        </g>
      </g>
    </g>
  );
};

// —— PINGUINUL ——
const PEN: Record<string, Pal> = {
  body: { hi: "#6E7C96", base: "#3C4862", lo: "#242C40", line: "#141A28" },
  white: { hi: "#FFFFFF", base: "#F6F7FA", lo: "#D6DAE4", line: "#8A90A0" },
  gold: { hi: "#FFF0A8", base: "#FFC83A", lo: "#F0A020", line: "#A86A00" },
  beak: { hi: "#FFC28A", base: "#FF8A3A", lo: "#E0661A", line: "#9A4008" },
};
export const Penguin: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.55);
  const waddle = g.sway * 2.6;
  const fl = 10 * Math.abs(Math.sin(p.f * 0.55)) * clamp(p.walk, 0, 1) + 3 * Math.sin(p.f * 0.08);
  const body = oval(0, -250, 158, 238, 18, 0.02, 0.14);
  return (
    <g>
      <Defs id={id} pal={PEN} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <Web x={-56} lift={g.a} g={`${id}beak`} line={PEN.beak.line} w={38} />
      <Web x={56} lift={g.b} g={`${id}beak`} line={PEN.beak.line} w={38} />
      <g transform={`translate(0 ${-g.bob}) rotate(${waddle} 0 -20)`}>
        {side.map((sd) => (
          <path key={`f${sd}`} d={oval(sd * 166, -224, 38, 106, 12)} transform={`rotate(${sd * (18 + fl)} ${sd * 146} -310)`} fill={`url(#${id}body)`} stroke={PEN.body.line} strokeWidth={5} />
        ))}
        <Jelly d={body} g={`${id}body`} pal={PEN.body} cid={`${id}bj`} soft={`${id}-soft`} shade={0.3} />
        <g clipPath={`url(#${id}bc)`}>
          <path d={oval(0, -186, 120, 176, 14)} fill={`url(#${id}white)`} />
          {side.map((sd) => <path key={`m${sd}`} d={oval(sd * 54, -362, 68, 72, 14)} fill={`url(#${id}white)`} />)}
          <path d={oval(0, -300, 70, 60, 12)} fill={`url(#${id}white)`} />
          {side.map((sd) => (
            <path key={`g${sd}`} d={oval(sd * 128, -356, 30, 50, 12)} fill={`url(#${id}gold)`} transform={`rotate(${sd * 18} ${sd * 128} -356)`} />
          ))}
          <path d={oval(0, -236, 100, 34, 12)} fill={`url(#${id}gold)`} opacity={0.2} />
        </g>
        <path d={body} fill="none" stroke={PEN.body.line} strokeWidth={5} opacity={0.9} />
        <Gloss x={-80} y={-420} rx={36} ry={15} soft={`${id}-soft`} />
        <Eyes x={0} y={-364} dx={54} s={0.94} pose={p} lidColor={PEN.white.base} line={PEN.white.line} />
        <Cheeks x={0} y={-308} dx={92} soft={`${id}-soft`} r={18} />
        <Beak x={0} y={-322} w={26} h={34} g={`${id}beak`} pal={PEN.beak} open={p.talk} />
      </g>
    </g>
  );
};

// —— FLAMINGOUL ——
// stă într-un picior când nu merge; capul din trei sferturi, ca să se vadă ciocul îndoit cu vârful negru
const FLA: Record<string, Pal> = {
  body: { hi: "#FFE2EC", base: "#FF9DBB", lo: "#E86A92", line: "#A8345E" },
  wing: { hi: "#FFC6D8", base: "#FF7FA6", lo: "#DE4F7E", line: "#A8345E" },
  beak: { hi: "#FFFFFF", base: "#FFF0F4", lo: "#F0C6D2", line: "#A8345E" },
  leg: { hi: "#FFC8D8", base: "#FF9AB6", lo: "#E07094", line: "#A8345E" },
};
export const Flamingo: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.42);
  const w = clamp(p.walk, 0, 1);
  const sway = 3 * Math.sin(p.f * 0.06);
  const neck = bez([[0, -384], [-86, -436], [74, -494], [6, -566]], 12);
  const head = oval(10, -598, 82, 74, 14, 0.04);
  // piciorul drept: îndoit sus (stă într-un picior) sau jos, când pășește
  const footR = lerp2([40, -214], [44, -6 - g.b], w);
  const kneeR = lerp2([96, -178], [46, -130 - g.b * 0.6], w);
  const leg = (pts: V2[], key: string) => (
    <g key={key}>
      <path d={`M ${pts.map((q) => q.join(" ")).join(" L ")}`} stroke={FLA.leg.line} strokeWidth={20} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <path d={`M ${pts.map((q) => q.join(" ")).join(" L ")}`} stroke={FLA.leg.base} strokeWidth={12} fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </g>
  );
  return (
    <g>
      <Defs id={id} pal={FLA} />
      <defs>
        <clipPath id={`${id}bkc`}>
          <path d="M -150 -556 L -60 -556 L -60 -480 L -150 -480 Z" />
        </clipPath>
      </defs>
      {leg([[-34, -290], [-40, -130 - g.a * 0.6], [-36, -6 - g.a]], "l")}
      <Web x={-36} lift={g.a} g={`${id}leg`} line={FLA.leg.line} w={30} />
      {leg([[34, -290], kneeR, footR], "r")}
      {w > 0.5 ? <Web x={44} lift={g.b} g={`${id}leg`} line={FLA.leg.line} w={30} /> : <path d={oval(footR[0] - 6, footR[1] + 4, 24, 12, 10)} fill={`url(#${id}leg)`} stroke={FLA.leg.line} strokeWidth={4} />}
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway} 0 -300)`}>
        <path d={cloud(146, -356, 46, 36, 4, 0.25)} fill={`url(#${id}wing)`} stroke={FLA.wing.line} strokeWidth={5} />
        <Jelly d={oval(0, -344, 140, 96, 16, 0.04, 0.06)} g={`${id}body`} pal={FLA.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <path d={wingD(42, -338, 104, 58, 5)} fill={`url(#${id}wing)`} stroke={FLA.wing.line} strokeWidth={4} transform="rotate(-8 42 -338)" />
        {[0, 1, 2].map((j) => (
          <path key={j} d={`M ${-20 + j * 40} -330 Q ${-4 + j * 40} -306 ${10 + j * 40} -296`} stroke={FLA.wing.line} strokeWidth={3.5} fill="none" strokeLinecap="round" opacity={0.45} />
        ))}
        <Gloss x={-70} y={-398} rx={34} ry={12} soft={`${id}-soft`} dot={false} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.1}) rotate(${g.sway + sway} 0 -384)`}>
        <Jelly d={tube(neck, 50, 40)} g={`${id}body`} pal={FLA.body} cid={`${id}nj`} soft={`${id}-soft`} shade={0.3} />
        <Jelly d={head} g={`${id}body`} pal={FLA.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <Gloss x={-20} y={-646} rx={24} ry={11} soft={`${id}-soft`} />
        <Eyes x={24} y={-610} dx={30} s={0.74} pose={p} lidColor={FLA.body.base} line={FLA.body.line} />
        <Cheeks x={24} y={-574} dx={50} soft={`${id}-soft`} r={14} />
        {/* ciocul: drept spre stânga, apoi îndoit în jos, cu vârful negru */}
        <path d="M -44 -614 C -86 -622 -126 -608 -142 -572 C -150 -548 -144 -520 -128 -504 C -120 -520 -116 -548 -104 -566 C -88 -582 -64 -584 -46 -578 Z" fill={`url(#${id}beak)`} stroke={FLA.beak.line} strokeWidth={4} strokeLinejoin="round" />
        <g clipPath={`url(#${id}bkc)`}>
          <path d="M -44 -614 C -86 -622 -126 -608 -142 -572 C -150 -548 -144 -520 -128 -504 C -120 -520 -116 -548 -104 -566 C -88 -582 -64 -584 -46 -578 Z" fill={INK} />
        </g>
        <path d="M -60 -598 C -90 -600 -112 -590 -124 -566" stroke={FLA.beak.line} strokeWidth={3} fill="none" strokeLinecap="round" opacity={0.6} />
        <ellipse cx={-82} cy={-610} rx={14} ry={4.5} fill="#fff" opacity={0.75} />
      </g>
    </g>
  );
};

// —— COCOȘUL ——
const ROO: Record<string, Pal> = {
  body: { hi: "#FFB98A", base: "#EE6A2E", lo: "#C04A1A", line: "#7E2A0A" },
  cape: { hi: "#FFEB9A", base: "#FFC23A", lo: "#E89414", line: "#9A5C04" },
  comb: { hi: "#FF9090", base: "#F23A3A", lo: "#C41E1E", line: "#8C1010" },
  tail: { hi: "#62C6A4", base: "#1F7E68", lo: "#0F5444", line: "#0A3A30" },
  tail2: { hi: "#8A96EA", base: "#3A46B0", lo: "#24307E", line: "#141C54" },
  beak: { hi: "#FFF2A8", base: "#FFC83A", lo: "#E89D10", line: "#A26C00" },
  belly: { hi: "#FFE6C8", base: "#FAC896", lo: "#E4A066", line: "#A8622A" },
};
export const Rooster: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.5);
  const k = clamp(p.act, 0, 1);
  const flap = k * 30 * Math.abs(Math.sin(p.f * 0.9));
  const lift = k * 16;
  const body = oval(0, -228, 150, 188, 18, 0, 0.12);
  const feathers: [V2[], string][] = [
    [[[70, -300], [150, -470], [262, -470], [268, -300]], "tail"],
    [[[70, -280], [170, -400], [250, -380], [236, -220]], "tail2"],
    [[[60, -250], [150, -330], [212, -300], [196, -170]], "tail"],
  ];
  return (
    <g>
      <Defs id={id} pal={ROO} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <Feet x={-46} lift={g.a} c="#F6B23A" line="#A06A08" top={-44} />
      <Feet x={46} lift={g.b} c="#F6B23A" line="#A06A08" top={-44} />
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.5} 0 -40)`}>
        <g transform={`rotate(${4 * Math.sin(p.f * 0.1) + k * 6 * Math.sin(p.f * 0.9)} 80 -260)`}>
          {feathers.map(([q, pal], i) => (
            <path key={i} d={tube(bez(q, 12), 58, 22)} fill={`url(#${id}${pal})`} stroke={ROO[pal].line} strokeWidth={5} strokeLinejoin="round" />
          ))}
        </g>
        {side.map((sd) => (
          <path key={`w${sd}`} d={wingD(sd * 148, -210, 46, 84, 4)} transform={`rotate(${sd * (-12 - flap)} ${sd * 132} -270)`} fill={`url(#${id}body)`} stroke={ROO.body.line} strokeWidth={5} />
        ))}
        <Jelly d={body} g={`${id}body`} pal={ROO.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          <path d={oval(0, -150, 98, 108, 12)} fill={`url(#${id}belly)`} />
        </g>
      </g>
      <g transform={`translate(0 ${-g.bob * 1.1 - lift}) rotate(${g.sway * 1.6 - k * 5} 0 -280)`}>
        <path d={wingD(0, -296, 142, 92, 7)} fill={`url(#${id}cape)`} stroke={ROO.cape.line} strokeWidth={5} />
        <path d={oval(0, -362, 122, 112, 16)} fill={`url(#${id}body)`} stroke={ROO.body.line} strokeWidth={5} />
        <path d="M -58 -444 C -80 -494 -48 -520 -30 -486 C -30 -540 8 -550 12 -500 C 26 -548 66 -536 54 -484 C 82 -508 104 -478 70 -440 Z" fill={`url(#${id}comb)`} stroke={ROO.comb.line} strokeWidth={5} strokeLinejoin="round" />
        <Gloss x={-62} y={-418} rx={30} ry={13} soft={`${id}-soft`} />
        <Eyes x={0} y={-380} dx={50} s={0.92} pose={p} lidColor={ROO.body.base} line={ROO.body.line} />
        <Cheeks x={0} y={-336} dx={86} soft={`${id}-soft`} r={18} />
        {side.map((sd) => (
          <path key={`wa${sd}`} d={oval(sd * 14, -268 + p.talk * 16, 16, 26, 10)} fill={`url(#${id}comb)`} stroke={ROO.comb.line} strokeWidth={4} />
        ))}
        <Beak x={0} y={-334} w={30} h={42} g={`${id}beak`} pal={ROO.beak} open={p.talk * 1.2} />
      </g>
    </g>
  );
};

// —— VULTURUL ——
const EAG: Record<string, Pal> = {
  body: { hi: "#B48A66", base: "#7E5434", lo: "#57381E", line: "#36200E" },
  head: { hi: "#FFFFFF", base: "#F6F3EE", lo: "#D8D0C4", line: "#8E8476" },
  beak: { hi: "#FFF0A0", base: "#FFC52E", lo: "#E39A12", line: "#9A6400" },
};
export const Eagle: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.45);
  const k = clamp(p.act, 0, 1);
  const open = 6 + 4 * Math.sin(p.f * 0.07) + k * 26 * Math.abs(Math.sin(p.f * 0.6));
  const o = clamp(p.talk * 1.3, 0, 1);
  return (
    <g>
      <Defs id={id} pal={EAG} />
      <Feet x={-50} lift={g.a} c="#FFC52E" line="#9A6400" top={-40} w={10} claw="#2A1A0E" />
      <Feet x={50} lift={g.b} c="#FFC52E" line="#9A6400" top={-40} w={10} claw="#2A1A0E" />
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.2} 0 -40)`}>
        {side.map((sd) => (
          <g key={`w${sd}`} transform={`rotate(${sd * open} ${sd * 120} -300)`}>
            <path d={wingD(sd * 158, -214, 64, 142, 5)} fill={`url(#${id}body)`} stroke={EAG.body.line} strokeWidth={5} />
            {[0, 1, 2].map((j) => (
              <path key={j} d={`M ${sd * (128 + j * 22)} -160 Q ${sd * (132 + j * 22)} -120 ${sd * (130 + j * 22)} -96`} stroke={EAG.body.line} strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.5} />
            ))}
          </g>
        ))}
        <Jelly d={oval(0, -206, 138, 170, 16, 0.02, 0.08)} g={`${id}body`} pal={EAG.body} cid={`${id}bj`} soft={`${id}-soft`} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway * 1.4} 0 -280)`}>
        <Jelly d={wingD(0, -392, 132, 118, 7)} g={`${id}head`} pal={EAG.head} cid={`${id}hj`} soft={`${id}-soft`} shade={0.3} />
        <Gloss x={-68} y={-458} rx={32} ry={13} soft={`${id}-soft`} />
        <Eyes x={0} y={-410} dx={52} s={0.9} pose={p} lidColor={EAG.head.base} line={EAG.head.line} />
        <Cheeks x={0} y={-356} dx={90} soft={`${id}-soft`} r={18} />
        <path d={`M -30 -330 Q 0 -312 30 -330 Q 24 ${-298 + o * 22} 0 ${-290 + o * 30} Q -24 ${-298 + o * 22} -30 -330 Z`} fill={`url(#${id}beak)`} stroke={EAG.beak.line} strokeWidth={4} strokeLinejoin="round" />
        {o > 0.06 ? <ellipse cx={0} cy={-312 + o * 12} rx={14} ry={5 + o * 6} fill="#FF7A95" /> : null}
        <g transform={`translate(0 ${-o * 8})`}>
          <path d="M -46 -364 Q 0 -396 46 -364 Q 50 -318 16 -290 Q 2 -276 -4 -290 Q -40 -322 -46 -364 Z" fill={`url(#${id}beak)`} stroke={EAG.beak.line} strokeWidth={4} strokeLinejoin="round" />
          <ellipse cx={-18} cy={-370} rx={14} ry={5} fill="#fff" opacity={0.7} />
          {side.map((sd) => <circle key={`n${sd}`} cx={sd * 16} cy={-370} r={3.5} fill={EAG.beak.line} opacity={0.7} />)}
        </g>
      </g>
    </g>
  );
};

// —— LEBĂDA ——
const SWA: Record<string, Pal> = {
  body: { hi: "#FFFFFF", base: "#F6F6FA", lo: "#D4D6E2", line: "#8C90A4" },
  beak: { hi: "#FFC890", base: "#FF8A30", lo: "#E0661A", line: "#9A4008" },
  dark: { hi: "#5A5662", base: "#34303A", lo: "#1E1B22", line: "#121014" },
};
export const Swan: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.45);
  const sway = 3 * Math.sin(p.f * 0.06);
  const neck = bez([[36, -236], [-80, -330], [86, -444], [-14, -520]], 14);
  return (
    <g>
      <Defs id={id} pal={SWA} />
      <Web x={-52} lift={g.a} g={`${id}dark`} line={SWA.dark.line} w={36} />
      <Web x={52} lift={g.b} g={`${id}dark`} line={SWA.dark.line} w={36} />
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.4} 0 -40)`}>
        {side.map((sd) => (
          <path key={`w${sd}`} d={cloud(sd * 112, -262, 100, 70, 5, 0.18)} transform={`rotate(${sd * (12 + 4 * Math.sin(p.f * 0.09))} ${sd * 60} -200)`} fill={`url(#${id}body)`} stroke={SWA.body.line} strokeWidth={5} />
        ))}
        <Jelly d={oval(0, -156, 170, 116, 16, 0.04, 0.1)} g={`${id}body`} pal={SWA.body} cid={`${id}bj`} soft={`${id}-soft`} shade={0.35} />
        {side.map((sd) => (
          <path key={`f${sd}`} d={`M ${sd * 70} -190 Q ${sd * 110} -150 ${sd * 150} -170`} stroke={SWA.body.line} strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.45} />
        ))}
        <Gloss x={-90} y={-220} rx={40} ry={13} soft={`${id}-soft`} dot={false} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.1}) rotate(${g.sway + sway} 30 -240)`}>
        <Jelly d={tube(neck, 64, 48)} g={`${id}body`} pal={SWA.body} cid={`${id}nj`} soft={`${id}-soft`} shade={0.3} />
        <Jelly d={oval(-24, -548, 78, 70, 14, 0.04)} g={`${id}body`} pal={SWA.body} cid={`${id}hj`} soft={`${id}-soft`} shade={0.3} />
        <Gloss x={-46} y={-590} rx={24} ry={10} soft={`${id}-soft`} />
        {/* ciocul portocaliu cu „nasul” negru, spre stânga */}
        <path d="M -70 -566 C -104 -572 -150 -560 -184 -530 C -188 -522 -184 -516 -176 -516 C -140 -520 -108 -524 -74 -526 Z" fill={`url(#${id}beak)`} stroke={SWA.beak.line} strokeWidth={4} strokeLinejoin="round" />
        <path d="M -60 -580 C -78 -584 -96 -576 -98 -556 C -98 -538 -84 -526 -64 -528 Z" fill={`url(#${id}dark)`} />
        <ellipse cx={-130} cy={-556} rx={14} ry={4.5} fill="#fff" opacity={0.65} transform="rotate(-14 -130 -556)" />
        <Eyes x={-6} y={-560} dx={30} s={0.72} pose={p} lidColor={SWA.body.base} line={SWA.body.line} />
        <Cheeks x={-6} y={-526} dx={48} soft={`${id}-soft`} r={13} />
      </g>
    </g>
  );
};

// —— PĂUNUL ——
const PEA: Record<string, Pal> = {
  body: { hi: "#7CC4FF", base: "#2A80DA", lo: "#1A58A6", line: "#0E3672" },
  fan: { hi: "#C2F0A2", base: "#62C266", lo: "#35924C", line: "#1E6034" },
  gold: { hi: "#FFF2A8", base: "#F6C840", lo: "#D69A18", line: "#8A6006" },
  teal: { hi: "#A6F4EC", base: "#2FC6C0", lo: "#1A948E", line: "#0E605C" },
  beak: { hi: "#FFFFFF", base: "#EDE6DA", lo: "#C9BEAC", line: "#7E725E" },
  wing: { hi: "#EBCDA6", base: "#C89A66", lo: "#9A6E3E", line: "#5E3E1C" },
};
export const Peacock: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.45);
  const shiver = 1.6 * Math.sin(p.f * 0.5) * (0.4 + 0.6 * Math.abs(Math.sin(p.f * 0.05)));
  const C: V2 = [0, -190];
  // evantaiul: o jumătate de cerc cu marginea în pene rotunde, cu „ochi” pe două rânduri
  const fanPts: V2[] = [];
  const n = 72;
  for (let i = 0; i <= n; i++) {
    const a = Math.PI * (1.04 + 0.92 * (i / n));
    const r = 316 * (1 + 0.05 * Math.abs(Math.sin((i / n) * Math.PI * 9)));
    fanPts.push([C[0] + Math.cos(a) * r, C[1] + Math.sin(a) * r * 0.94]);
  }
  fanPts.push([150, -120], [-150, -120]);
  const eyes: [number, number, number][] = [];
  for (let i = 0; i < 9; i++) eyes.push([Math.PI * (1.1 + 0.8 * (i / 8)), 262, 1]);
  for (let i = 0; i < 6; i++) eyes.push([Math.PI * (1.18 + 0.64 * (i / 5)), 172, 0.82]);
  return (
    <g>
      <Defs id={id} pal={PEA} />
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.2 + shiver} 0 -170)`}>
        <Jelly d={blob(fanPts)} g={`${id}fan`} pal={PEA.fan} cid={`${id}fj`} soft={`${id}-soft`} shade={0.25} />
        {eyes.map(([a, r], i) => (
          <path key={`s${i}`} d={`M ${C[0] + Math.cos(a) * 80} ${C[1] + Math.sin(a) * 80 * 0.94} L ${C[0] + Math.cos(a) * (r - 20)} ${C[1] + Math.sin(a) * (r - 20) * 0.94}`} stroke={PEA.fan.line} strokeWidth={3} opacity={0.35} />
        ))}
        {eyes.map(([a, r, s], i) => {
          const x = C[0] + Math.cos(a) * r;
          const y = C[1] + Math.sin(a) * r * 0.94;
          const rot = (a * 180) / Math.PI + 90;
          return (
            <g key={`e${i}`} transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
              <ellipse rx={28} ry={34} fill={`url(#${id}gold)`} stroke={PEA.gold.line} strokeWidth={2.5} />
              <ellipse cy={3} rx={19} ry={24} fill={`url(#${id}teal)`} />
              <ellipse cy={6} rx={10} ry={13} fill="#1A3E8C" />
              <ellipse cx={-4} cy={-2} rx={3.5} ry={5} fill="#fff" opacity={0.6} />
            </g>
          );
        })}
      </g>
      <Feet x={-40} lift={g.a} c="#9A94A0" line="#5A5462" top={-40} />
      <Feet x={40} lift={g.b} c="#9A94A0" line="#5A5462" top={-40} />
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.2} 0 -40)`}>
        {side.map((sd) => (
          <path key={`w${sd}`} d={wingD(sd * 108, -170, 42, 80, 3)} transform={`rotate(${sd * -8} ${sd * 100} -230)`} fill={`url(#${id}wing)`} stroke={PEA.wing.line} strokeWidth={4} />
        ))}
        <Jelly d={oval(0, -180, 106, 132, 16, 0.02, 0.08)} g={`${id}body`} pal={PEA.body} cid={`${id}bj`} soft={`${id}-soft`} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway * 1.5} 0 -260)`}>
        {[-26, -9, 9, 26].map((x, i) => (
          <g key={`c${x}`}>
            <path d={`M ${x * 0.4} -432 L ${x * 1.6} -506`} stroke={PEA.body.line} strokeWidth={5} strokeLinecap="round" />
            <ellipse cx={x * 1.6} cy={-512 - (i % 3 ? 4 : 0)} rx={10} ry={13} fill={`url(#${id}teal)`} stroke={PEA.body.line} strokeWidth={3} />
          </g>
        ))}
        <Jelly d={oval(0, -356, 96, 90, 14, 0.04)} g={`${id}body`} pal={PEA.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <Gloss x={-50} y={-410} rx={26} ry={11} soft={`${id}-soft`} />
        {side.map((sd) => (
          <ellipse key={`f${sd}`} cx={sd * 42} cy={-366} rx={36} ry={40} fill="#FFFFFF" opacity={0.92} />
        ))}
        <Eyes x={0} y={-368} dx={42} s={0.82} pose={p} lidColor="#FFFFFF" line={PEA.body.line} />
        <Cheeks x={0} y={-320} dx={70} soft={`${id}-soft`} r={14} />
        <Beak x={0} y={-334} w={18} h={30} g={`${id}beak`} pal={PEA.beak} open={p.talk} />
      </g>
    </g>
  );
};

// —— TUCANUL ——
// capul din trei sferturi, cu ciocul uriaș spre stânga (verde la bază, portocaliu, vârful roșu)
const TOU: Record<string, Pal> = {
  body: { hi: "#5E5966", base: "#2E2A34", lo: "#18161C", line: "#0C0A0E" },
  bib: { hi: "#FFFDE8", base: "#FFE87A", lo: "#F2C640", line: "#A8862A" },
  skin: { hi: "#D4F6A2", base: "#8CD64A", lo: "#5EA82A", line: "#3A7016" },
  red: { hi: "#FF8A80", base: "#E8322A", lo: "#B01A16", line: "#700C0A" },
};
export const Toucan: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.5);
  const nod = 3 * Math.sin(p.f * 0.07);
  const head = oval(26, -384, 116, 106, 16, 0.04);
  const bill = "M -46 -436 C -110 -460 -220 -446 -286 -364 C -298 -346 -292 -332 -276 -336 C -220 -352 -130 -358 -58 -350 Z";
  const low = "M -58 -352 C -130 -360 -220 -352 -272 -340 C -262 -326 -214 -318 -150 -316 C -110 -316 -76 -320 -54 -326 Z";
  return (
    <g>
      <Defs id={id} pal={TOU} />
      <defs>
        <linearGradient id={`${id}bill`} x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#E8322A" />
          <stop offset="0.16" stopColor="#FF7A1A" />
          <stop offset="0.55" stopColor="#FFB52A" />
          <stop offset="0.82" stopColor="#B8DE4A" />
          <stop offset="1" stopColor="#6CC24A" />
        </linearGradient>
        <clipPath id={`${id}hc`}><path d={head} /></clipPath>
      </defs>
      <path d={tube(bez([[16, -150], [24, -90], [30, -40], [40, 6]], 8), 60, 40)} fill={`url(#${id}body)`} stroke={TOU.body.line} strokeWidth={5} strokeLinejoin="round" />
      <Feet x={-44} lift={g.a} c="#7FA8D8" line="#3E5E86" top={-40} />
      <Feet x={44} lift={g.b} c="#7FA8D8" line="#3E5E86" top={-40} />
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.2} 0 -40)`}>
        {side.map((sd) => (
          <path key={`w${sd}`} d={wingD(sd * 124, -192, 48, 104, 4)} transform={`rotate(${sd * 6} ${sd * 112} -260)`} fill={`url(#${id}body)`} stroke={TOU.body.line} strokeWidth={5} />
        ))}
        <Jelly d={oval(6, -196, 124, 150, 16, 0.02, 0.08)} g={`${id}body`} pal={TOU.body} cid={`${id}bj`} soft={`${id}-soft`} shade={0.3} />
        <path d={oval(-6, -270, 84, 66, 12)} fill={`url(#${id}bib)`} opacity={0.95} />
        <path d={oval(10, -70, 56, 24, 10)} fill={`url(#${id}red)`} stroke={TOU.red.line} strokeWidth={4} />
        <Gloss x={-60} y={-250} rx={26} ry={10} soft={`${id}-soft`} dot={false} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway * 1.4 + nod} 20 -300)`}>
        <Jelly d={head} g={`${id}body`} pal={TOU.body} cid={`${id}hj`} soft={`${id}-soft`} shade={0.3} />
        <g clipPath={`url(#${id}hc)`}>
          <path d={oval(-20, -300, 96, 70, 12)} fill={`url(#${id}bib)`} />
        </g>
        <path d={head} fill="none" stroke={TOU.body.line} strokeWidth={5} opacity={0.9} />
        <Gloss x={60} y={-452} rx={24} ry={10} soft={`${id}-soft`} />
        {side.map((sd) => (
          <ellipse key={`s${sd}`} cx={40 + sd * 38} cy={-406} rx={36} ry={40} fill={`url(#${id}skin)`} stroke={TOU.skin.line} strokeWidth={3} />
        ))}
        <Eyes x={40} y={-406} dx={38} s={0.78} pose={p} lidColor={TOU.skin.base} line={TOU.skin.line} />
        <path d={low} fill={`url(#${id}bill)`} stroke="#8A3A0A" strokeWidth={4} strokeLinejoin="round" />
        <path d={bill} fill={`url(#${id}bill)`} stroke="#8A3A0A" strokeWidth={4} strokeLinejoin="round" />
        <path d="M -60 -428 C -120 -446 -200 -432 -262 -378" stroke="#FFFFFF" strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.45} />
        <ellipse cx={-62} cy={-406} rx={6} ry={4} fill="#5A2A0A" opacity={0.6} />
      </g>
    </g>
  );
};

// —— STRUȚUL ——
const OST: Record<string, Pal> = {
  body: { hi: "#5E5864", base: "#36313C", lo: "#201C24", line: "#120F16" },
  plume: { hi: "#FFFFFF", base: "#F4F2F0", lo: "#D6D0CA", line: "#8E8680" },
  skin: { hi: "#FFE6DC", base: "#F4BCAA", lo: "#DC927E", line: "#9A5A48" },
  beak: { hi: "#FFF4DC", base: "#F2CF9A", lo: "#D8A868", line: "#966A30" },
};
export const Ostrich: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.42);
  const sway = 3 * Math.sin(p.f * 0.07);
  const neck = bez([[0, -400], [-40, -470], [36, -540], [0, -600]], 12);
  const legC = (x: number, lift: number) => bez([[x, -300], [x * 1.4, -220], [x * 0.9, -130 - lift * 0.6], [x, -30 - lift]], 8);
  return (
    <g>
      <Defs id={id} pal={OST} />
      {[[-50, g.a], [50, g.b]].map(([x, lift]) => (
        <g key={x}>
          <path d={tube(legC(x, lift), 40, 24)} fill={`url(#${id}skin)`} stroke={OST.skin.line} strokeWidth={5} strokeLinejoin="round" />
          <path d={oval(x + Math.sign(x) * 4, -16 - lift, 34, 18, 12)} fill={`url(#${id}skin)`} stroke={OST.skin.line} strokeWidth={5} />
          <path d={oval(x + Math.sign(x) * 30, -10 - lift, 16, 12, 10)} fill={`url(#${id}skin)`} stroke={OST.skin.line} strokeWidth={4} />
          <circle cx={x - Math.sign(x) * 20} cy={-10 - lift} r={5} fill={OST.skin.line} opacity={0.8} />
        </g>
      ))}
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.2} 0 -300)`}>
        <path d={cloud(170, -376, 70, 56, 5, 0.25)} fill={`url(#${id}plume)`} stroke={OST.plume.line} strokeWidth={5} />
        <Jelly d={cloud(0, -330, 178, 118, 9, 0.14)} g={`${id}body`} pal={OST.body} cid={`${id}bj`} soft={`${id}-soft`} shade={0.3} />
        {side.map((sd) => (
          <path key={`p${sd}`} d={cloud(sd * 150, -292, 56, 42, 4, 0.25)} fill={`url(#${id}plume)`} stroke={OST.plume.line} strokeWidth={4} />
        ))}
        <Gloss x={-80} y={-400} rx={40} ry={14} soft={`${id}-soft`} op={0.35} dot={false} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.1}) rotate(${g.sway + sway} 0 -400)`}>
        <Jelly d={tube(neck, 52, 40)} g={`${id}skin`} pal={OST.skin} cid={`${id}nj`} soft={`${id}-soft`} shade={0.3} />
        <path d={cloud(0, -408, 64, 26, 5, 0.3)} fill={`url(#${id}body)`} stroke={OST.body.line} strokeWidth={4} />
        <path d={cloud(0, -682, 34, 20, 5, 0.4)} fill={`url(#${id}plume)`} stroke={OST.plume.line} strokeWidth={3} />
        <Jelly d={oval(0, -632, 86, 74, 14, 0.04)} g={`${id}skin`} pal={OST.skin} cid={`${id}hj`} soft={`${id}-soft`} />
        <Gloss x={-38} y={-668} rx={22} ry={10} soft={`${id}-soft`} />
        <Eyes x={0} y={-640} dx={38} s={0.8} pose={p} lidColor={OST.skin.base} line={OST.skin.line} />
        {side.map((sd) =>
          [-1, 0, 1].map((j) => (
            <path key={`l${sd}${j}`} d={`M ${sd * 38 + j * 12} -670 L ${sd * 38 + j * 16 + sd * 4} -688`} stroke={INK} strokeWidth={4} strokeLinecap="round" />
          )),
        )}
        <Cheeks x={0} y={-606} dx={60} soft={`${id}-soft`} r={14} />
        <path d={oval(0, -590, 50, 20, 12, 0.1)} fill={`url(#${id}beak)`} stroke={OST.beak.line} strokeWidth={4} />
        <path d="M -42 -590 Q 0 -580 42 -590" stroke={OST.beak.line} strokeWidth={3.5} fill="none" strokeLinecap="round" />
        {side.map((sd) => <ellipse key={`n${sd}`} cx={sd * 12} cy={-600} rx={4} ry={2.6} fill={OST.beak.line} />)}
      </g>
    </g>
  );
};

export const BIRDS: Record<string, React.FC<Pose>> = {
  owl: Owl,
  parrot: Parrot,
  penguin: Penguin,
  flamingo: Flamingo,
  rooster: Rooster,
  eagle: Eagle,
  swan: Swan,
  peacock: Peacock,
  toucan: Toucan,
  ostrich: Ostrich,
};
