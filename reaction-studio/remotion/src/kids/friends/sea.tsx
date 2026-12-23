import React from "react";
import { Cheeks, Defs, Eyes, Gloss, INK, Jelly, Mouth, Pal, Pose, V2, bez, blob, clamp, oval, tube } from "./kit";

// Prietenii din mare, desenați de noi în aceeași rețetă (jeleu lucios, ochii lui Blup, obrăjori). Nu au picioare:
// plutesc deasupra nisipului și se leagănă încet, iar când „merg” dau mai repede din coadă și din înotătoare.
// Peștii, delfinul, balena, rechinul și căluțul de mare sunt din profil (spre stânga), cu ambii ochi la vedere, ca
// să se recunoască după formă; caracatița, crabul, țestoasa, steaua de mare și meduza sunt din față.
// Fără asemănări cu personaje din filme: peștele e galben cu înotătoare turcoaz (nu portocaliu cu dungi albe),
// steaua de mare e portocalie cu buline (fără pantaloni), rechinul e gri-albăstrui și prietenos.

const side = [-1, 1] as const;

// cât plutește și cât de repede înoată (mai repede când „merge” pe cărare)
const swim = (p: Pose) => {
  const w = clamp(p.walk, 0, 1);
  const ph = p.f * (0.1 + 0.16 * w);
  return { w, wag: Math.sin(ph) * (7 + 9 * w), fl: -6 + 9 * Math.sin(p.f * 0.07 + p.seed), ph };
};

// corp „lacrimă” văzut din profil: fața rotundă în stânga (cât să încapă ambii ochi), apoi se subțiază spre coadă,
// în dreapta. `nose` ascute puțin botul (rechinul), `hump` bombează spatele.
const drop = (cx: number, cy: number, rx: number, ry: number, tail: V2, tw: number, nose = 0, hump = 0): string => {
  const pts: V2[] = [];
  for (let i = 0; i <= 12; i++) {
    const a = Math.PI / 2 + (i / 12) * Math.PI;
    const k = 1 + nose * Math.pow(Math.max(0, -Math.cos(a)), 6);
    pts.push([cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry]);
  }
  const L = tail[0] - cx;
  const top = bez([[cx, cy - ry], [cx + L * 0.4, cy - ry - hump], [tail[0] - L * 0.3, tail[1] - tw * 0.5 - L * 0.08], [tail[0], tail[1] - tw / 2]], 10);
  const bot = bez([[tail[0], tail[1] + tw / 2], [tail[0] - L * 0.3, tail[1] + tw * 0.5 + L * 0.06], [cx + L * 0.45, cy + ry * 0.98], [cx, cy + ry]], 10);
  return blob([...pts, ...top.slice(1), ...bot.slice(0, -1)]);
};

// bule care urcă (din gura peștelui, din nările balenei)
const Bubbles: React.FC<{ x: number; y: number; f: number; n?: number; s?: number }> = ({ x, y, f, n = 3, s = 1 }) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const t = ((f * 0.012 + i / n) % 1 + 1) % 1;
      const r = (6 + i * 3) * s * (0.6 + 0.4 * t);
      return <circle key={i} cx={x + 10 * Math.sin(f * 0.1 + i * 2)} cy={y - t * 160 * s} r={r} fill="#FFFFFF" fillOpacity={0.25} stroke="#FFFFFF" strokeWidth={2.5} opacity={1 - t} />;
    })}
  </g>
);

// —— PEȘTELE ——
const FISH: Record<string, Pal> = {
  body: { hi: "#FFF3A6", base: "#FFD23A", lo: "#F0A818", line: "#A86C00" },
  fin: { hi: "#B0F2F4", base: "#4FD0D8", lo: "#2AA2B4", line: "#16707E" },
  belly: { hi: "#FFFDF2", base: "#FFF2C8", lo: "#F2D890", line: "#C8A050" },
  lip: { hi: "#FFC6D2", base: "#FF8FA8", lo: "#E0607E", line: "#A83456" },
};
export const Fish: React.FC<Pose> = (p) => {
  const id = p.id;
  const s = swim(p);
  const body = oval(-6, -272, 168, 140, 18, 0.04);
  return (
    <g transform={`translate(0 ${s.fl})`}>
      <Defs id={id} pal={FISH} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <g transform={`rotate(${s.wag} 140 -272)`}>
        <path d="M 130 -272 C 180 -324 222 -376 266 -366 C 246 -326 240 -296 250 -272 C 240 -248 246 -218 266 -178 C 222 -168 180 -220 130 -272 Z" fill={`url(#${id}fin)`} stroke={FISH.fin.line} strokeWidth={5} strokeLinejoin="round" />
        {[-24, 0, 24].map((d) => <path key={d} d={`M 160 ${-272 + d * 0.4} L 236 ${-272 + d * 2.6}`} stroke={FISH.fin.line} strokeWidth={3} opacity={0.4} strokeLinecap="round" />)}
      </g>
      <path d="M -70 -398 C -40 -470 70 -476 110 -380 Z" fill={`url(#${id}fin)`} stroke={FISH.fin.line} strokeWidth={5} strokeLinejoin="round" transform={`rotate(${s.wag * 0.3} 20 -400)`} />
      <path d="M -10 -142 C 10 -96 60 -98 80 -150 Z" fill={`url(#${id}fin)`} stroke={FISH.fin.line} strokeWidth={5} strokeLinejoin="round" />
      <Jelly d={body} g={`${id}body`} pal={FISH.body} cid={`${id}bj`} soft={`${id}-soft`} />
      <g clipPath={`url(#${id}bc)`}>
        <path d={oval(-40, -176, 150, 70, 14)} fill={`url(#${id}belly)`} />
        {[[60, -330], [100, -300], [60, -270], [100, -240], [60, -210]].map(([x, y]) => (
          <path key={`${x}${y}`} d={`M ${x - 16} ${y - 12} Q ${x + 6} ${y} ${x - 16} ${y + 12}`} stroke={FISH.body.line} strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.35} />
        ))}
        <path d="M 30 -406 C 70 -330 70 -214 30 -138" stroke={FISH.fin.base} strokeWidth={18} fill="none" opacity={0.5} strokeLinecap="round" />
        <path d="M 96 -380 C 124 -320 124 -224 96 -164" stroke={FISH.fin.base} strokeWidth={12} fill="none" opacity={0.4} strokeLinecap="round" />
      </g>
      <g transform={`rotate(${12 + s.wag * 1.4} 20 -236)`}>
        <path d="M 20 -236 C 50 -260 92 -250 96 -214 C 70 -206 40 -214 20 -236 Z" fill={`url(#${id}fin)`} stroke={FISH.fin.line} strokeWidth={4} strokeLinejoin="round" />
      </g>
      <Gloss x={-80} y={-356} rx={36} ry={15} soft={`${id}-soft`} />
      <Eyes x={-56} y={-300} dx={46} s={0.92} pose={p} lidColor={FISH.body.base} line={FISH.body.line} />
      <Cheeks x={-56} y={-248} dx={78} soft={`${id}-soft`} r={17} />
      <path d={oval(-160, -246, 18, 22, 10)} fill={`url(#${id}lip)`} stroke={FISH.lip.line} strokeWidth={4} />
      <ellipse cx={-162} cy={-246} rx={7} ry={10} fill={INK} opacity={0.8} />
      <Bubbles x={-190} y={-290} f={p.f} n={3} s={0.8} />
    </g>
  );
};

// —— DELFINUL ——
const DOL: Record<string, Pal> = {
  body: { hi: "#D2EAFB", base: "#82BAE6", lo: "#5890C4", line: "#2E5E8E" },
  belly: { hi: "#FFFFFF", base: "#F2F8FC", lo: "#D2E2EE", line: "#8AA6BC" },
};
export const Dolphin: React.FC<Pose> = (p) => {
  const id = p.id;
  const s = swim(p);
  // silueta dintr-o bucată: botul lung, fruntea rotundă („pepenele”), spatele și coada
  const body = blob([
    [-304, -262], [-282, -282], [-246, -290], [-226, -318], [-212, -376], [-160, -432], [-80, -454], [10, -446],
    [100, -408], [170, -342], [216, -282], [214, -246], [150, -214], [40, -190], [-80, -186], [-180, -204], [-246, -232], [-288, -246],
  ]);
  const T: V2 = [214, -264];
  return (
    <g transform={`translate(0 ${s.fl}) rotate(${(-3 + 2 * Math.sin(s.ph)).toFixed(2)} 0 -300)`}>
      <Defs id={id} pal={DOL} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <path d="M 6 -436 C 30 -496 74 -522 104 -520 C 86 -490 84 -462 100 -428 Z" fill={`url(#${id}body)`} stroke={DOL.body.line} strokeWidth={5} strokeLinejoin="round" />
      <g transform={`rotate(${s.wag} ${T[0]} ${T[1]})`}>
        <path d={`M ${T[0] - 8} ${T[1]} C ${T[0] + 20} ${T[1] - 52} ${T[0] + 62} ${T[1] - 76} ${T[0] + 92} ${T[1] - 68} C ${T[0] + 78} ${T[1] - 38} ${T[0] + 58} ${T[1] - 16} ${T[0] + 28} ${T[1] + 2} C ${T[0] + 58} ${T[1] + 18} ${T[0] + 82} ${T[1] + 44} ${T[0] + 86} ${T[1] + 76} C ${T[0] + 54} ${T[1] + 72} ${T[0] + 18} ${T[1] + 46} ${T[0] - 8} ${T[1]} Z`} fill={`url(#${id}body)`} stroke={DOL.body.line} strokeWidth={5} strokeLinejoin="round" />
      </g>
      <Jelly d={body} g={`${id}body`} pal={DOL.body} cid={`${id}bj`} soft={`${id}-soft`} />
      <g clipPath={`url(#${id}bc)`}>
        <path d={blob([[-310, -258], [-250, -252], [-170, -240], [-40, -232], [120, -244], [200, -250], [140, -196], [-60, -170], [-220, -200]])} fill={`url(#${id}belly)`} />
      </g>
      <path d="M -298 -262 Q -262 -252 -220 -258 Q -204 -260 -196 -272" stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <g transform={`rotate(${18 + s.wag * 1.2} -20 -220)`}>
        <path d="M -24 -224 C 6 -206 14 -166 -2 -132 C -34 -150 -50 -190 -24 -224 Z" fill={`url(#${id}body)`} stroke={DOL.body.line} strokeWidth={4} strokeLinejoin="round" />
      </g>
      <Gloss x={-120} y={-410} rx={40} ry={15} rot={-18} soft={`${id}-soft`} />
      <path d="M -40 -456 Q -26 -464 -12 -456" stroke={DOL.body.line} strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.7} />
      <Eyes x={-128} y={-350} dx={42} s={0.88} pose={p} lidColor={DOL.body.base} line={DOL.body.line} />
      <Cheeks x={-128} y={-302} dx={68} soft={`${id}-soft`} r={16} />
    </g>
  );
};

// —— CARACATIȚA ——
const OCT: Record<string, Pal> = {
  body: { hi: "#F2D6FF", base: "#C58CE8", lo: "#9A5EC4", line: "#643A8A" },
  spot: { hi: "#F6E2FF", base: "#E2BEF8", lo: "#C89CE6", line: "#643A8A" },
  sucker: { hi: "#FFF4FB", base: "#FFDCEF", lo: "#F2B6D6", line: "#B47AA0" },
};
export const Octopus: React.FC<Pose> = (p) => {
  const id = p.id;
  const s = swim(p);
  const mantle = oval(0, -350, 170, 162, 18, 0.04, 0.14);
  // 6 brațe la vedere, cu vârful răsucit în afară; se unduiesc pe rând
  const arms = [-1, -0.6, -0.2, 0.2, 0.6, 1].map((u, i) => {
    const sd = u < 0 ? -1 : 1;
    const wv = 14 * Math.sin(p.f * (0.09 + 0.12 * s.w) + i * 1.3);
    const lift = s.w * 14 * Math.max(0, Math.sin(p.f * 0.4 + i * Math.PI * 0.5));
    const x0 = u * 110;
    const x1 = u * 210 + wv;
    const c = bez([[x0, -230], [x0 + u * 30, -140], [x1 - sd * 10, -40 - lift], [x1 + sd * 40, -60 - lift]], 12);
    return { c, sd, x1, lift, i };
  });
  return (
    <g transform={`translate(0 ${s.fl * 0.4})`}>
      <Defs id={id} pal={OCT} />
      <defs>
        <clipPath id={`${id}bc`}><path d={mantle} /></clipPath>
      </defs>
      {arms.map(({ c, sd, i }) => (
        <g key={i}>
          <path d={tube(c, 64, 20)} fill={`url(#${id}body)`} stroke={OCT.body.line} strokeWidth={5} strokeLinejoin="round" />
          {[4, 6, 8].map((j) => (
            <circle key={j} cx={c[j][0] + sd * 4} cy={c[j][1] + 12} r={7 - j * 0.4} fill={`url(#${id}sucker)`} stroke={OCT.sucker.line} strokeWidth={2} />
          ))}
          <path d={`M ${c[11][0]} ${c[11][1]} q ${sd * 18} -4 ${sd * 14} -22 q ${-sd * 6} -12 ${-sd * 18} -4`} stroke={OCT.body.line} strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.6} />
        </g>
      ))}
      <Jelly d={mantle} g={`${id}body`} pal={OCT.body} cid={`${id}bj`} soft={`${id}-soft`} />
      <g clipPath={`url(#${id}bc)`}>
        {[[-110, -440, 26], [-60, -480, 16], [90, -460, 30], [130, -380, 16], [-130, -370, 14]].map(([x, y, r]) => (
          <path key={`${x}${y}`} d={oval(x, y, r, r * 0.86, 10)} fill={`url(#${id}spot)`} opacity={0.9} />
        ))}
      </g>
      <Gloss x={-84} y={-436} rx={44} ry={18} soft={`${id}-soft`} />
      <Eyes x={0} y={-338} dx={62} s={1.04} pose={p} lidColor={OCT.body.base} line={OCT.body.line} />
      <Cheeks x={0} y={-282} dx={106} soft={`${id}-soft`} />
      <Mouth x={0} y={-270} w={44} open={p.talk} />
    </g>
  );
};

// —— CRABUL ——
const CRAB: Record<string, Pal> = {
  body: { hi: "#FFC6A6", base: "#FF8050", lo: "#E0582E", line: "#9A3014" },
  belly: { hi: "#FFF2E6", base: "#FFDCC2", lo: "#F2B890", line: "#B87A50" },
};
export const Crab: React.FC<Pose> = (p) => {
  const id = p.id;
  const s = swim(p);
  const snap = 0.5 + 0.5 * Math.sin(p.f * (0.16 + 0.2 * s.w));
  const scut = s.w * 10 * Math.sin(p.f * 0.45);
  const body = oval(0, -206, 182, 116, 16, 0.1, 0.06);
  return (
    <g transform={`translate(${scut} 0)`}>
      <Defs id={id} pal={CRAB} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      {side.map((sd) =>
        [0, 1, 2].map((j) => {
          const lift = s.w * 16 * Math.max(0, Math.sin(p.f * 0.45 + j * 2 + (sd > 0 ? Math.PI : 0)));
          const x0 = sd * (120 - j * 26);
          const kx = sd * (196 - j * 18);
          const fx = sd * (236 - j * 34);
          return (
            <g key={`${sd}${j}`}>
              <path d={`M ${x0} ${-170 + j * 14} L ${kx} ${-150 + j * 10 - lift} L ${fx} ${-8 - lift}`} stroke={CRAB.body.line} strokeWidth={22} fill="none" strokeLinecap="round" strokeLinejoin="round" />
              <path d={`M ${x0} ${-170 + j * 14} L ${kx} ${-150 + j * 10 - lift} L ${fx} ${-8 - lift}`} stroke={CRAB.body.base} strokeWidth={13} fill="none" strokeLinecap="round" strokeLinejoin="round" />
            </g>
          );
        }),
      )}
      {side.map((sd) => {
        const c: V2 = [sd * 236, -356];
        return (
          <g key={`c${sd}`}>
            <path d={tube(bez([[sd * 140, -230], [sd * 200, -250], [sd * 220, -290], [sd * 230, -326]], 8), 40, 34)} fill={`url(#${id}body)`} stroke={CRAB.body.line} strokeWidth={5} strokeLinejoin="round" />
            <g transform={`rotate(${sd * -snap * 22} ${c[0] - sd * 10} ${c[1] + 6})`}>
              <path d={`M ${c[0] - sd * 44} ${c[1] + 10} C ${c[0] - sd * 50} ${c[1] - 34} ${c[0] - sd * 20} ${c[1] - 74} ${c[0] + sd * 14} ${c[1] - 82} C ${c[0] + sd * 24} ${c[1] - 60} ${c[0] + sd * 10} ${c[1] - 30} ${c[0] + sd * 2} ${c[1] - 10} Z`} fill={`url(#${id}body)`} stroke={CRAB.body.line} strokeWidth={5} strokeLinejoin="round" />
            </g>
            <path d={`M ${c[0] - sd * 40} ${c[1] + 40} C ${c[0] - sd * 64} ${c[1] + 4} ${c[0] - sd * 40} ${c[1] - 36} ${c[0]} ${c[1] - 30} C ${c[0] + sd * 36} ${c[1] - 26} ${c[0] + sd * 52} ${c[1] + 6} ${c[0] + sd * 40} ${c[1] + 34} C ${c[0] + sd * 24} ${c[1] + 58} ${c[0] - sd * 20} ${c[1] + 60} ${c[0] - sd * 40} ${c[1] + 40} Z`} fill={`url(#${id}body)`} stroke={CRAB.body.line} strokeWidth={5} strokeLinejoin="round" />
            <ellipse cx={c[0] - sd * 14} cy={c[1] - 6} rx={12} ry={6} fill="#fff" opacity={0.55} transform={`rotate(${sd * -30} ${c[0] - sd * 14} ${c[1] - 6})`} />
          </g>
        );
      })}
      {side.map((sd) => (
        <g key={`s${sd}`}>
          <path d={`M ${sd * 52} -290 L ${sd * 60} -370`} stroke={CRAB.body.line} strokeWidth={24} strokeLinecap="round" />
          <path d={`M ${sd * 52} -290 L ${sd * 60} -370`} stroke={CRAB.body.base} strokeWidth={15} strokeLinecap="round" />
          <path d={oval(sd * 60, -392, 44, 46, 12)} fill={`url(#${id}body)`} stroke={CRAB.body.line} strokeWidth={5} />
        </g>
      ))}
      <Eyes x={0} y={-394} dx={60} s={0.9} pose={p} lidColor={CRAB.body.base} line={CRAB.body.line} />
      <Jelly d={body} g={`${id}body`} pal={CRAB.body} cid={`${id}bj`} soft={`${id}-soft`} />
      <g clipPath={`url(#${id}bc)`}>
        <path d={oval(0, -120, 150, 60, 14)} fill={`url(#${id}belly)`} opacity={0.9} />
        {[[-110, -270], [110, -270], [-70, -296], [70, -296]].map(([x, y]) => <circle key={`${x}${y}`} cx={x} cy={y} r={7} fill={CRAB.body.lo} opacity={0.5} />)}
      </g>
      <Gloss x={-100} y={-262} rx={40} ry={14} soft={`${id}-soft`} />
      <Cheeks x={0} y={-196} dx={108} soft={`${id}-soft`} />
      <Mouth x={0} y={-196} w={50} open={p.talk} />
    </g>
  );
};

// —— ȚESTOASA ——
const TUR: Record<string, Pal> = {
  skin: { hi: "#CFF2A8", base: "#88CE60", lo: "#5EA63E", line: "#2E6A1E" },
  shell: { hi: "#F2C48A", base: "#D2924A", lo: "#A86A2A", line: "#6A3E12" },
  plate: { hi: "#E2A766", base: "#BE7A36", lo: "#94581E", line: "#6A3E12" },
  belly: { hi: "#FFF9DE", base: "#F4E2A6", lo: "#D8C07A", line: "#9A8240" },
};
export const Turtle: React.FC<Pose> = (p) => {
  const id = p.id;
  const s = swim(p);
  const paddle = 10 * Math.sin(p.f * (0.08 + 0.14 * s.w));
  const shell = oval(0, -236, 190, 176, 18, 0.06, 0.04);
  const belly = oval(0, -214, 122, 140, 16, 0.04);
  return (
    <g transform={`translate(0 ${s.fl * 0.5})`}>
      <Defs id={id} pal={TUR} />
      <defs>
        <clipPath id={`${id}sc`}><path d={shell} /></clipPath>
        <clipPath id={`${id}bc`}><path d={belly} /></clipPath>
      </defs>
      {side.map((sd) => (
        <path key={`b${sd}`} d={oval(sd * 92, -48, 46, 40, 12)} fill={`url(#${id}skin)`} stroke={TUR.skin.line} strokeWidth={5} />
      ))}
      {side.map((sd) => (
        <g key={`f${sd}`} transform={`rotate(${sd * (8 + paddle)} ${sd * 150} -270)`}>
          <path d={`M ${sd * 150} -290 C ${sd * 220} -290 ${sd * 276} -240 ${sd * 290} -170 C ${sd * 250} -180 ${sd * 196} -200 ${sd * 150} -232 Z`} fill={`url(#${id}skin)`} stroke={TUR.skin.line} strokeWidth={5} strokeLinejoin="round" />
        </g>
      ))}
      <Jelly d={shell} g={`${id}shell`} pal={TUR.shell} cid={`${id}sj`} soft={`${id}-soft`} />
      <g clipPath={`url(#${id}sc)`}>
        {[[-150, -330], [-170, -220], [-150, -110], [150, -330], [170, -220], [150, -110], [0, -400]].map(([x, y]) => (
          <path key={`${x}${y}`} d={oval(x, y, 40, 36, 6, 0.12)} fill={`url(#${id}plate)`} stroke={TUR.plate.line} strokeWidth={3} />
        ))}
      </g>
      <Jelly d={belly} g={`${id}belly`} pal={TUR.belly} cid={`${id}bj`} soft={`${id}-soft`} shade={0.3} />
      <g clipPath={`url(#${id}bc)`}>
        {[-280, -220, -160, -100].map((y) => <path key={y} d={`M -130 ${y} Q 0 ${y + 14} 130 ${y}`} stroke={TUR.belly.line} strokeWidth={4} fill="none" opacity={0.5} />)}
        <path d="M 0 -360 L 0 -80" stroke={TUR.belly.line} strokeWidth={4} opacity={0.4} />
      </g>
      <g transform={`rotate(${3 * Math.sin(p.f * 0.06)} 0 -380)`}>
        <Jelly d={oval(0, -430, 108, 94, 16, 0.04, 0.06)} g={`${id}skin`} pal={TUR.skin} cid={`${id}hj`} soft={`${id}-soft`} />
        <Gloss x={-50} y={-480} rx={28} ry={12} soft={`${id}-soft`} />
        <Eyes x={0} y={-440} dx={44} s={0.9} pose={p} lidColor={TUR.skin.base} line={TUR.skin.line} />
        <Cheeks x={0} y={-398} dx={74} soft={`${id}-soft`} r={17} />
        {side.map((sd) => <circle key={`n${sd}`} cx={sd * 9} cy={-410} r={3.5} fill={TUR.skin.line} opacity={0.7} />)}
        <Mouth x={0} y={-386} w={48} open={p.talk} />
      </g>
      <Gloss x={-110} y={-336} rx={30} ry={12} soft={`${id}-soft`} op={0.6} />
    </g>
  );
};

// —— BALENA ——
const WHA: Record<string, Pal> = {
  body: { hi: "#AED2FA", base: "#5C9CE2", lo: "#3A74BE", line: "#1E4A86" },
  belly: { hi: "#F6FBFF", base: "#DCEBF8", lo: "#B6CCE4", line: "#6A8AAE" },
  water: { hi: "#FFFFFF", base: "#D8F4FF", lo: "#A6E2F8", line: "#5AAED6" },
};
export const Whale: React.FC<Pose> = (p) => {
  const id = p.id;
  const s = swim(p);
  const body = drop(-70, -300, 200, 168, [250, -236], 58, 0, 4);
  const T: V2 = [250, -236];
  const SP: V2 = [-60, -466];
  const spout = 0.75 + 0.25 * Math.sin(p.f * 0.12);
  return (
    <g transform={`translate(0 ${s.fl}) rotate(${(1.5 * Math.sin(s.ph)).toFixed(2)} 0 -300)`}>
      <Defs id={id} pal={WHA} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      {/* fântâna de apă de pe creștet */}
      <g transform={`translate(${SP[0]} ${SP[1]}) scale(${spout.toFixed(3)}) translate(${-SP[0]} ${-SP[1]})`}>
        {[-1, 0, 1].map((k) => (
          <path key={k} d={`M ${SP[0]} ${SP[1]} C ${SP[0] + k * 20} ${SP[1] - 60} ${SP[0] + k * 60} ${SP[1] - 92} ${SP[0] + k * 90} ${SP[1] - 80}`} stroke={WHA.water.line} strokeWidth={k === 0 ? 22 : 16} fill="none" strokeLinecap="round" opacity={0.5} />
        ))}
        {[-1, 0, 1].map((k) => (
          <path key={`w${k}`} d={`M ${SP[0]} ${SP[1]} C ${SP[0] + k * 20} ${SP[1] - 60} ${SP[0] + k * 60} ${SP[1] - 92} ${SP[0] + k * 90} ${SP[1] - 80}`} stroke={`url(#${id}water)`} strokeWidth={k === 0 ? 14 : 9} fill="none" strokeLinecap="round" />
        ))}
        {[-1, 1].map((k) => <circle key={`d${k}`} cx={SP[0] + k * 100} cy={SP[1] - 62} r={10} fill={`url(#${id}water)`} stroke={WHA.water.line} strokeWidth={3} />)}
      </g>
      <g transform={`rotate(${(s.wag * 0.8 - 8).toFixed(2)} ${T[0]} ${T[1]})`}>
        <path d={`M ${T[0] - 10} ${T[1]} C ${T[0] + 10} ${T[1] - 64} ${T[0] + 60} ${T[1] - 110} ${T[0] + 106} ${T[1] - 104} C ${T[0] + 90} ${T[1] - 66} ${T[0] + 66} ${T[1] - 34} ${T[0] + 36} ${T[1] - 6} C ${T[0] + 74} ${T[1] + 4} ${T[0] + 110} ${T[1] + 26} ${T[0] + 122} ${T[1] + 64} C ${T[0] + 70} ${T[1] + 72} ${T[0] + 22} ${T[1] + 46} ${T[0] - 10} ${T[1]} Z`} fill={`url(#${id}body)`} stroke={WHA.body.line} strokeWidth={5} strokeLinejoin="round" />
      </g>
      <Jelly d={body} g={`${id}body`} pal={WHA.body} cid={`${id}bj`} soft={`${id}-soft`} />
      <g clipPath={`url(#${id}bc)`}>
        <path d={oval(-40, -150, 300, 84, 18)} fill={`url(#${id}belly)`} />
        {[-206, -184, -162, -140].map((y, i) => <path key={y} d={`M -250 ${y + 12} Q -60 ${y + 22} ${150 - i * 30} ${y}`} stroke={WHA.belly.line} strokeWidth={4} fill="none" opacity={0.4} />)}
      </g>
      {/* gura lungă, zâmbitoare */}
      <path d="M -262 -246 Q -180 -206 -86 -232 Q -76 -236 -70 -246" stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" strokeLinejoin="round" />
      <g transform={`rotate(${(16 + s.wag).toFixed(2)} -10 -176)`}>
        <path d="M -14 -180 C 22 -164 38 -122 24 -86 C -14 -100 -34 -144 -14 -180 Z" fill={`url(#${id}body)`} stroke={WHA.body.line} strokeWidth={4} strokeLinejoin="round" />
      </g>
      <Gloss x={-150} y={-410} rx={56} ry={19} rot={-16} soft={`${id}-soft`} />
      <ellipse cx={SP[0]} cy={SP[1] + 4} rx={13} ry={6} fill={WHA.body.line} opacity={0.6} />
      <Eyes x={-150} y={-326} dx={48} s={0.92} pose={p} lidColor={WHA.body.base} line={WHA.body.line} />
      <Cheeks x={-150} y={-276} dx={78} soft={`${id}-soft`} r={18} />
    </g>
  );
};

// —— STEAUA DE MARE ——
const STAR: Record<string, Pal> = {
  body: { hi: "#FFD6A6", base: "#FF9F45", lo: "#E87A22", line: "#9A4A08" },
  dot: { hi: "#FFF6E6", base: "#FFE4C0", lo: "#F6C896", line: "#C88A50" },
};
export const Starfish: React.FC<Pose> = (p) => {
  const id = p.id;
  const s = swim(p);
  const rock = 4 * Math.sin(p.f * 0.06) + s.w * 9 * Math.sin(p.f * 0.3);
  const C: V2 = [0, -250];
  const pts: V2[] = [];
  for (let i = 0; i < 10; i++) {
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    const r = i % 2 ? 108 : 232;
    pts.push([C[0] + Math.cos(a) * r, C[1] + Math.sin(a) * r]);
  }
  const star = blob(pts);
  return (
    <g transform={`rotate(${rock} 0 -20)`}>
      <Defs id={id} pal={STAR} />
      <defs>
        <clipPath id={`${id}bc`}><path d={star} /></clipPath>
      </defs>
      <Jelly d={star} g={`${id}body`} pal={STAR.body} cid={`${id}bj`} soft={`${id}-soft`} />
      <g clipPath={`url(#${id}bc)`}>
        {[0, 1, 2, 3, 4].map((k) => {
          const a = -Math.PI / 2 + (k * 2 * Math.PI) / 5;
          return [0.62, 0.8].map((t, j) => (
            <circle key={`${k}${j}`} cx={C[0] + Math.cos(a) * 232 * t} cy={C[1] + Math.sin(a) * 232 * t} r={12 - j * 3} fill={`url(#${id}dot)`} stroke={STAR.dot.line} strokeWidth={2} />
          ));
        })}
      </g>
      <Gloss x={-60} y={-360} rx={30} ry={12} soft={`${id}-soft`} />
      <Eyes x={0} y={-272} dx={44} s={0.94} pose={p} lidColor={STAR.body.base} line={STAR.body.line} />
      <Cheeks x={0} y={-222} dx={74} soft={`${id}-soft`} r={18} />
      <Mouth x={0} y={-210} w={40} open={p.talk} />
    </g>
  );
};

// —— CĂLUȚUL DE MARE ——
const SEAH: Record<string, Pal> = {
  body: { hi: "#FFE8A0", base: "#FFC23A", lo: "#F09A1A", line: "#A0600A" },
  fin: { hi: "#FFF8DC", base: "#FFE6A2", lo: "#F2C870", line: "#A0600A" },
  belly: { hi: "#FFF9E6", base: "#FFEEBE", lo: "#F2D080", line: "#B88A30" },
};
export const Seahorse: React.FC<Pose> = (p) => {
  const id = p.id;
  const s = swim(p);
  const flut = 10 * Math.sin(p.f * (0.3 + 0.3 * s.w));
  const upper = bez([[6, -470], [86, -400], [-74, -300], [16, -196]], 14);
  const tail = bez([[16, -196], [96, -116], [60, -36], [4, -62]], 12);
  return (
    <g transform={`translate(0 ${s.fl - 20}) rotate(${3 * Math.sin(p.f * 0.05)} 0 -300)`}>
      <Defs id={id} pal={SEAH} />
      <g transform={`rotate(${flut} 70 -320)`}>
        <path d="M 66 -380 C 130 -390 156 -330 140 -270 C 116 -280 92 -300 62 -296 Z" fill={`url(#${id}fin)`} stroke={SEAH.fin.line} strokeWidth={4} strokeLinejoin="round" />
        {[0, 1, 2].map((j) => <path key={j} d={`M 70 ${-370 + j * 26} L ${128 - j * 6} ${-354 + j * 30}`} stroke={SEAH.fin.line} strokeWidth={3} opacity={0.45} />)}
      </g>
      <path d={tube(tail, 92, 26)} fill={`url(#${id}body)`} stroke={SEAH.body.line} strokeWidth={5} strokeLinejoin="round" />
      <path d="M 4 -62 C -30 -54 -36 -96 -8 -104 C 10 -108 22 -92 12 -80" stroke={SEAH.body.line} strokeWidth={22} fill="none" strokeLinecap="round" />
      <path d="M 4 -62 C -30 -54 -36 -96 -8 -104 C 10 -108 22 -92 12 -80" stroke={SEAH.body.base} strokeWidth={13} fill="none" strokeLinecap="round" />
      <Jelly d={tube(upper, 140, 96)} g={`${id}body`} pal={SEAH.body} cid={`${id}bj`} soft={`${id}-soft`} />
      {[-330, -300, -270, -240].map((y, i) => (
        <path key={y} d={`M ${-58 + i * 6} ${y} Q ${-36 + i * 6} ${y + 8} ${-14 + i * 6} ${y}`} stroke={SEAH.belly.line} strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.55} />
      ))}
      {[[60, -560], [86, -548], [36, -566]].map(([x, y], i) => (
        <path key={i} d={oval(x, y, 12, 16, 8)} fill={`url(#${id}body)`} stroke={SEAH.body.line} strokeWidth={3} />
      ))}
      <path d={tube(bez([[-30, -490], [-70, -494], [-108, -488], [-140, -476]], 8), 50, 36)} fill={`url(#${id}body)`} stroke={SEAH.body.line} strokeWidth={5} strokeLinejoin="round" />
      <ellipse cx={-150} cy={-476} rx={7} ry={12} fill={INK} opacity={0.8} />
      <Jelly d={oval(30, -508, 90, 78, 14, 0.04)} g={`${id}body`} pal={SEAH.body} cid={`${id}hj`} soft={`${id}-soft`} />
      <Gloss x={0} y={-556} rx={24} ry={10} soft={`${id}-soft`} />
      <Eyes x={30} y={-512} dx={37} s={0.84} pose={p} lidColor={SEAH.body.base} line={SEAH.body.line} />
      <Cheeks x={30} y={-470} dx={58} soft={`${id}-soft`} r={14} />
    </g>
  );
};

// —— MEDUZA ——
const JEL: Record<string, Pal> = {
  bell: { hi: "#FFEAF6", base: "#FFB6DA", lo: "#EE86BC", line: "#B4508C" },
  inner: { hi: "#FFFFFF", base: "#FFDDEE", lo: "#FFC0DE", line: "#B4508C" },
};
export const Jellyfish: React.FC<Pose> = (p) => {
  const id = p.id;
  const s = swim(p);
  const pulse = Math.sin(p.f * (0.12 + 0.12 * s.w));
  const sy = 1 + 0.05 * pulse;
  const sx = 1 - 0.035 * pulse;
  // clopotul: jumătatea de sus a unei elipse și marginea de jos în valuri
  const bellPts: V2[] = [];
  for (let i = 0; i <= 30; i++) {
    const a = Math.PI + (i / 30) * Math.PI;
    bellPts.push([Math.cos(a) * 180, -330 + Math.sin(a) * 170]);
  }
  for (let i = 1; i < 24; i++) {
    const x = 180 - (i / 24) * 360;
    bellPts.push([x, -322 + 14 * Math.abs(Math.sin((i / 24) * Math.PI * 6))]);
  }
  const bell = blob(bellPts);
  const ribbons = [-110, -50, 10, 70, 120].map((x0, i) => {
    const wv = (y: number) => 18 * Math.sin(p.f * 0.1 + i * 1.4 + y * 0.02);
    const c = bez([[x0, -316], [x0 + wv(-250), -240], [x0 - wv(-160), -150], [x0 + wv(-60), -60]], 12);
    return { c, i };
  });
  return (
    <g transform={`translate(0 ${s.fl - 30})`}>
      <Defs id={id} pal={JEL} />
      {ribbons.map(({ c, i }) => (
        <path key={i} d={tube(c, i % 2 ? 20 : 30, 8)} fill={`url(#${id}inner)`} stroke={JEL.bell.line} strokeWidth={4} strokeLinejoin="round" opacity={0.92} />
      ))}
      <g transform={`translate(0 -330) scale(${sx.toFixed(4)} ${sy.toFixed(4)}) translate(0 330)`}>
        <Jelly d={bell} g={`${id}bell`} pal={JEL.bell} cid={`${id}bj`} soft={`${id}-soft`} shade={0.3} />
        <path d={oval(0, -410, 110, 70, 14)} fill={`url(#${id}inner)`} opacity={0.45} />
        <Gloss x={-90} y={-430} rx={40} ry={18} soft={`${id}-soft`} />
        <Eyes x={0} y={-386} dx={56} s={0.98} pose={p} lidColor={JEL.bell.base} line={JEL.bell.line} />
        <Cheeks x={0} y={-340} dx={98} soft={`${id}-soft`} />
        <Mouth x={0} y={-342} w={40} open={p.talk} />
      </g>
    </g>
  );
};

// —— RECHINUL ——
const SHA: Record<string, Pal> = {
  body: { hi: "#C6DAEC", base: "#7E9CBC", lo: "#5A7898", line: "#2E4664" },
  belly: { hi: "#FFFFFF", base: "#F4F7FA", lo: "#D6DEE6", line: "#8A9AAA" },
};
export const Shark: React.FC<Pose> = (p) => {
  const id = p.id;
  const s = swim(p);
  const body = drop(-60, -300, 180, 122, [226, -268], 40, 0.3, 6);
  const T: V2 = [226, -268];
  return (
    <g transform={`translate(0 ${s.fl}) rotate(${(1.5 * Math.sin(s.ph)).toFixed(2)} 0 -300)`}>
      <Defs id={id} pal={SHA} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      {/* înotătoarea înaltă de pe spate: semnul după care îl recunoaștem */}
      <path d="M -24 -414 C 0 -476 40 -536 76 -548 C 68 -500 70 -460 92 -412 Z" fill={`url(#${id}body)`} stroke={SHA.body.line} strokeWidth={5} strokeLinejoin="round" />
      <g transform={`rotate(${s.wag} ${T[0]} ${T[1]})`}>
        <path d={`M ${T[0] - 8} ${T[1]} C ${T[0] + 14} ${T[1] - 60} ${T[0] + 56} ${T[1] - 116} ${T[0] + 90} ${T[1] - 126} C ${T[0] + 84} ${T[1] - 80} ${T[0] + 70} ${T[1] - 40} ${T[0] + 40} ${T[1] - 4} C ${T[0] + 64} ${T[1] + 14} ${T[0] + 80} ${T[1] + 40} ${T[0] + 84} ${T[1] + 70} C ${T[0] + 50} ${T[1] + 62} ${T[0] + 16} ${T[1] + 38} ${T[0] - 8} ${T[1]} Z`} fill={`url(#${id}body)`} stroke={SHA.body.line} strokeWidth={5} strokeLinejoin="round" />
      </g>
      <Jelly d={body} g={`${id}body`} pal={SHA.body} cid={`${id}bj`} soft={`${id}-soft`} />
      <g clipPath={`url(#${id}bc)`}>
        <path d={oval(-40, -186, 280, 66, 18)} fill={`url(#${id}belly)`} />
      </g>
      {[0, 22, 44].map((dx) => <path key={dx} d={`M ${dx} -338 Q ${dx - 10} -306 ${dx} -274`} stroke={SHA.body.line} strokeWidth={4.5} fill="none" strokeLinecap="round" opacity={0.5} />)}
      {/* zâmbetul cu trei dințișori mici, prietenos */}
      <path d="M -232 -252 Q -178 -238 -120 -254 Q -138 -210 -184 -210 Q -220 -212 -232 -252 Z" fill={INK} stroke={SHA.body.line} strokeWidth={4} strokeLinejoin="round" />
      <ellipse cx={-176} cy={-222} rx={26} ry={9} fill="#FF7A95" />
      {[-208, -186, -164, -142].map((x) => {
        const y = -247 + 0.0016 * (x + 176) * (x + 176) - 4;
        return <path key={x} d={`M ${x - 8} ${y.toFixed(1)} L ${x} ${(y + 14).toFixed(1)} L ${x + 8} ${y.toFixed(1)} Z`} fill="#FFFFFF" stroke="#D6DEE6" strokeWidth={1.5} strokeLinejoin="round" />;
      })}
      <g transform={`rotate(${(18 + s.wag).toFixed(2)} -6 -214)`}>
        <path d="M -10 -218 C 28 -202 46 -160 36 -124 C 0 -138 -24 -180 -10 -218 Z" fill={`url(#${id}body)`} stroke={SHA.body.line} strokeWidth={4} strokeLinejoin="round" />
      </g>
      <Gloss x={-124} y={-384} rx={42} ry={15} rot={-16} soft={`${id}-soft`} />
      <Eyes x={-122} y={-326} dx={40} s={0.84} pose={p} lidColor={SHA.body.base} line={SHA.body.line} />
      <Cheeks x={-122} y={-282} dx={64} soft={`${id}-soft`} r={15} />
    </g>
  );
};

export const SEA: Record<string, React.FC<Pose>> = {
  fish: Fish,
  dolphin: Dolphin,
  octopus: Octopus,
  crab: Crab,
  turtle: Turtle,
  whale: Whale,
  starfish: Starfish,
  seahorse: Seahorse,
  jellyfish: Jellyfish,
  shark: Shark,
};
