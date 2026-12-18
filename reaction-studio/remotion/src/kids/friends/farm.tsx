import React from "react";
import { Cheeks, Eyes, Gloss, Grad, INK, Jelly, Leg, Mouth, Pal, Pose, SoftDefs, cloud, gait, oval } from "./kit";

// Prietenii de la fermă, desenați de noi (fără imagini generate). Toți: cap mare, corp mic, ochii lui Blup.

const side = [-1, 1] as const;

// —— VACA ——
const COW: Record<string, Pal> = {
  body: { hi: "#FFFFFF", base: "#F5F1F3", lo: "#D5CBD5", line: "#8C7D8C" },
  spot: { hi: "#625A68", base: "#3C3542", lo: "#241F28", line: "#241F28" },
  pink: { hi: "#FFE6EC", base: "#FFC3D1", lo: "#EE90A8", line: "#C25E7B" },
  horn: { hi: "#FFFCEB", base: "#F6E4AE", lo: "#D6B970", line: "#A2853F" },
  hoof: { hi: "#7A7080", base: "#554C5C", lo: "#3A333F", line: "#2A242E" },
  gold: { hi: "#FFF5B8", base: "#FFD23F", lo: "#E0A100", line: "#A27300" },
  red: { hi: "#FF9C9C", base: "#F0474F", lo: "#C22630", line: "#8A141B" },
};
export const Cow: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p);
  const head = oval(0, -340, 158, 136, 16, 0.12, 0.06);
  const body = oval(0, -150, 132, 100, 14, 0.1);
  const bob = p.act * 7 * Math.sin(p.f * 0.5);
  const tail = 16 * Math.sin(p.f * 0.11) + p.act * 14 * Math.sin(p.f * 0.7);
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(COW).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
        <clipPath id={`${id}hc`}><path d={head} /></clipPath>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <g transform={`rotate(${tail} 104 -168)`}>
        <path d="M 104 -168 Q 168 -150 176 -96" stroke={COW.body.line} strokeWidth={13} fill="none" strokeLinecap="round" />
        <path d="M 104 -168 Q 168 -150 176 -96" stroke={COW.body.base} strokeWidth={7} fill="none" strokeLinecap="round" />
        <path d={cloud(178, -84, 17, 24, 4, 0.22)} fill={`url(#${id}spot)`} stroke={COW.spot.line} strokeWidth={4} />
      </g>
      <Leg x={-88} top={-118} w={46} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={COW.body} foot={{ g: `${id}hoof`, pal: COW.hoof, h: 22 }} />
      <Leg x={88} top={-118} w={46} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={COW.body} foot={{ g: `${id}hoof`, pal: COW.hoof, h: 22 }} />
      <Leg x={-48} top={-100} w={58} lift={g.a} g={`${id}body`} pal={COW.body} foot={{ g: `${id}hoof`, pal: COW.hoof, h: 24 }} />
      <Leg x={48} top={-100} w={58} lift={g.b} g={`${id}body`} pal={COW.body} foot={{ g: `${id}hoof`, pal: COW.hoof, h: 24 }} />
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={body} g={`${id}body`} pal={COW.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          <path d={oval(-84, -176, 54, 40, 10)} fill={`url(#${id}spot)`} />
          <path d={oval(100, -110, 44, 38, 10)} fill={`url(#${id}spot)`} />
        </g>
      </g>
      {/* zgarda cu clopoțel */}
      <g transform={`translate(0 ${-g.bob})`}>
        <path d="M -78 -214 Q 0 -178 78 -214" stroke={COW.red.line} strokeWidth={22} fill="none" strokeLinecap="round" />
        <path d="M -78 -214 Q 0 -178 78 -214" stroke={COW.red.base} strokeWidth={14} fill="none" strokeLinecap="round" />
        <g transform={`rotate(${8 * Math.sin(p.f * 0.2) + bob * 2} 0 -196)`}>
          <path d="M -24 -196 Q -26 -160 -30 -150 L 30 -150 Q 26 -160 24 -196 Q 0 -212 -24 -196 Z" fill={`url(#${id}gold)`} stroke={COW.gold.line} strokeWidth={4} />
          <circle cx={0} cy={-148} r={7} fill={COW.gold.line} />
          <ellipse cx={-9} cy={-184} rx={5} ry={10} fill="#fff" opacity={0.7} />
        </g>
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${bob + g.sway} 0 -220)`}>
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`rotate(${sd * (18 + p.act * 10 * Math.sin(p.f * 0.5))} ${sd * 128} -388)`}>
            <path d={oval(sd * 176, -384, 56, 28, 12)} fill={`url(#${id}body)`} stroke={COW.body.line} strokeWidth={5} />
            <path d={oval(sd * 182, -384, 34, 14, 10)} fill={`url(#${id}pink)`} />
          </g>
        ))}
        {side.map((sd) => (
          <path key={`h${sd}`} d="M 48 -452 Q 58 -506 104 -524 Q 98 -488 86 -446 Z" transform={`scale(${sd} 1)`} fill={`url(#${id}horn)`} stroke={COW.horn.line} strokeWidth={5} strokeLinejoin="round" />
        ))}
        <Jelly d={head} g={`${id}body`} pal={COW.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}hc)`}>
          <path d={oval(76, -404, 66, 54, 12)} fill={`url(#${id}spot)`} />
        </g>
        <path d={cloud(0, -474, 34, 18, 4, 0.3)} fill={`url(#${id}spot)`} stroke={COW.spot.line} strokeWidth={4} />
        <Gloss x={-82} y={-424} rx={44} ry={20} soft={`${id}-soft`} op={0.8} />
        <Eyes x={0} y={-362} dx={58} pose={p} lidColor={COW.body.base} line={COW.body.line} />
        <Cheeks x={0} y={-318} dx={124} soft={`${id}-soft`} />
        <path d={oval(0, -262, 112, 60, 14, 0.08)} fill={`url(#${id}pink)`} stroke={COW.pink.line} strokeWidth={5} />
        <ellipse cx={-50} cy={-288} rx={26} ry={10} fill="#fff" opacity={0.55} />
        {side.map((sd) => (
          <ellipse key={`n${sd}`} cx={sd * 36} cy={-274} rx={10} ry={14} fill="#B4506E" transform={`rotate(${sd * -14} ${sd * 36} -274)`} />
        ))}
        <Mouth x={0} y={-236} w={44} open={p.talk} />
      </g>
    </g>
  );
};

// —— PORCUL ——
const PIG: Record<string, Pal> = {
  body: { hi: "#FFE8EF", base: "#FFB8CA", lo: "#EE819F", line: "#C45578" },
  snout: { hi: "#FFDCE6", base: "#FFA2BA", lo: "#E57594", line: "#B84C6E" },
  inner: { hi: "#FFC2D2", base: "#F590AC", lo: "#D9668A", line: "#B84C6E" },
  hoof: { hi: "#F2A0B6", base: "#D9718F", lo: "#B85070", line: "#93385A" },
};
export const Pig: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p);
  const head = oval(0, -334, 160, 144, 16, 0.06, 0.08);
  const body = oval(0, -150, 136, 104, 14, 0.06);
  const flop = 10 * Math.sin(p.f * 0.09) * 0.4 + p.act * 14 * Math.sin(p.f * 0.8);
  const spin = p.f * (6 + p.act * 30);
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(PIG).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
      </defs>
      <g transform={`rotate(${Math.sin(spin * 0.017) * 12} 118 -150)`}>
        <path d="M 118 -150 C 166 -166 178 -110 146 -108 C 120 -106 126 -140 152 -138" stroke={PIG.body.line} strokeWidth={13} fill="none" strokeLinecap="round" />
        <path d="M 118 -150 C 166 -166 178 -110 146 -108 C 120 -106 126 -140 152 -138" stroke={PIG.body.base} strokeWidth={7} fill="none" strokeLinecap="round" />
      </g>
      <Leg x={-90} top={-118} w={48} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={PIG.body} foot={{ g: `${id}hoof`, pal: PIG.hoof, h: 20 }} />
      <Leg x={90} top={-118} w={48} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={PIG.body} foot={{ g: `${id}hoof`, pal: PIG.hoof, h: 20 }} />
      <Leg x={-50} top={-100} w={60} lift={g.a} g={`${id}body`} pal={PIG.body} foot={{ g: `${id}hoof`, pal: PIG.hoof, h: 22 }} />
      <Leg x={50} top={-100} w={60} lift={g.b} g={`${id}body`} pal={PIG.body} foot={{ g: `${id}hoof`, pal: PIG.hoof, h: 22 }} />
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={body} g={`${id}body`} pal={PIG.body} cid={`${id}bj`} soft={`${id}-soft`} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway + p.act * 4 * Math.sin(p.f * 0.6)} 0 -220)`}>
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`scale(${sd} 1) rotate(${flop} 92 -440)`}>
            <path d="M 62 -446 Q 128 -540 166 -500 Q 170 -452 140 -414 Q 100 -420 62 -446 Z" fill={`url(#${id}body)`} stroke={PIG.body.line} strokeWidth={5} strokeLinejoin="round" />
            <path d="M 86 -448 Q 132 -512 152 -488 Q 152 -458 134 -432 Q 108 -436 86 -448 Z" fill={`url(#${id}inner)`} />
          </g>
        ))}
        <Jelly d={head} g={`${id}body`} pal={PIG.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <Gloss x={-84} y={-420} rx={44} ry={20} soft={`${id}-soft`} />
        <Eyes x={0} y={-372} dx={62} pose={p} lidColor={PIG.body.base} line={PIG.body.line} />
        <Cheeks x={0} y={-300} dx={114} soft={`${id}-soft`} color="#FF4F80" />
        <path d={oval(0, -284, 68, 48, 14, 0.1)} fill={`url(#${id}snout)`} stroke={PIG.snout.line} strokeWidth={5} />
        <ellipse cx={-26} cy={-302} rx={16} ry={7} fill="#fff" opacity={0.5} />
        {side.map((sd) => (
          <ellipse key={`n${sd}`} cx={sd * 22} cy={-282} rx={10} ry={17} fill="#A8405F" />
        ))}
        <Mouth x={0} y={-220} w={40} open={p.talk} />
      </g>
    </g>
  );
};

// —— OAIA ——
const SHEEP: Record<string, Pal> = {
  wool: { hi: "#FFFFFF", base: "#F8F5EF", lo: "#DCD3C4", line: "#A39580" },
  face: { hi: "#FFF4E6", base: "#F4DDC2", lo: "#D9B791", line: "#A27C55" },
  leg: { hi: "#8C7E74", base: "#665A52", lo: "#4A3F38", line: "#332A24" },
};
export const Sheep: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p);
  const bounce = p.act * 10 * Math.abs(Math.sin(p.f * 0.45));
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(SHEEP).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
      </defs>
      {[-86, 86].map((x, i) => (
        <Leg key={x} x={x} top={-110} w={34} bottom={-10} shade={0.15} lift={i ? g.a : g.b} g={`${id}leg`} pal={SHEEP.leg} />
      ))}
      {[-44, 44].map((x, i) => (
        <Leg key={x} x={x} top={-96} w={38} lift={i ? g.b : g.a} g={`${id}leg`} pal={SHEEP.leg} />
      ))}
      <g transform={`translate(0 ${-g.bob - bounce})`}>
        <Jelly d={cloud(0, -172, 142, 112, 9, 0.12)} g={`${id}wool`} pal={SHEEP.wool} cid={`${id}bj`} soft={`${id}-soft`} shade={0.3} />
        <Gloss x={-70} y={-230} rx={40} ry={16} soft={`${id}-soft`} op={0.7} dot={false} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2 - bounce * 1.3}) rotate(${g.sway} 0 -220)`}>
        {side.map((sd) => (
          <path key={`e${sd}`} d={oval(sd * 122, -368, 48, 20, 12)} transform={`rotate(${sd * (20 + p.act * 12 * Math.sin(p.f * 0.6))} ${sd * 90} -368)`} fill={`url(#${id}face)`} stroke={SHEEP.face.line} strokeWidth={5} />
        ))}
        <Jelly d={oval(0, -326, 106, 124, 14, 0, 0.1)} g={`${id}face`} pal={SHEEP.face} cid={`${id}hj`} soft={`${id}-soft`} shade={0.3} />
        <Jelly d={cloud(0, -432, 112, 60, 6, 0.22)} g={`${id}wool`} pal={SHEEP.wool} cid={`${id}tj`} soft={`${id}-soft`} shade={0.3} />
        <Gloss x={-40} y={-456} rx={30} ry={12} soft={`${id}-soft`} op={0.8} dot={false} />
        <Eyes x={0} y={-342} dx={44} s={0.9} pose={p} lidColor={SHEEP.face.base} line={SHEEP.face.line} />
        <Cheeks x={0} y={-292} dx={74} soft={`${id}-soft`} r={18} />
        <path d="M -16 -286 Q 0 -294 16 -286 Q 10 -270 0 -266 Q -10 -270 -16 -286 Z" fill="#B8667A" />
        <path d="M 0 -266 L 0 -254" stroke={INK} strokeWidth={6} strokeLinecap="round" opacity={p.talk > 0.06 ? 0 : 1} />
        <Mouth x={0} y={p.talk > 0.06 ? -256 : -252} w={30} open={p.talk} />
      </g>
    </g>
  );
};

// —— CALUL ——
const HORSE: Record<string, Pal> = {
  body: { hi: "#F2C08A", base: "#CF8C4C", lo: "#9E602C", line: "#6C3D16" },
  mane: { hi: "#8E5E3E", base: "#603B23", lo: "#3E2414", line: "#2B170A" },
  muzzle: { hi: "#FFEFDB", base: "#F3D2A8", lo: "#D9AA73", line: "#A0713C" },
  hoof: { hi: "#6E5A4C", base: "#4E3D31", lo: "#33271F", line: "#221912" },
};
export const Horse: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p);
  const toss = -p.act * 8 * Math.abs(Math.sin(p.f * 0.35));
  const swish = 10 * Math.sin(p.f * 0.1) + p.act * 12 * Math.sin(p.f * 0.6);
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(HORSE).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
      </defs>
      <g transform={`rotate(${swish} 100 -176)`}>
        <path d={`M 96 -186 Q 190 -190 190 -90 Q 186 -40 160 -30 Q 168 -90 120 -140 Z`} fill={`url(#${id}mane)`} stroke={HORSE.mane.line} strokeWidth={5} strokeLinejoin="round" />
      </g>
      <Leg x={-86} top={-120} w={44} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={HORSE.body} foot={{ g: `${id}hoof`, pal: HORSE.hoof, h: 24 }} />
      <Leg x={86} top={-120} w={44} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={HORSE.body} foot={{ g: `${id}hoof`, pal: HORSE.hoof, h: 24 }} />
      <Leg x={-48} top={-104} w={54} lift={g.a} g={`${id}body`} pal={HORSE.body} foot={{ g: `${id}hoof`, pal: HORSE.hoof, h: 26 }} />
      <Leg x={48} top={-104} w={54} lift={g.b} g={`${id}body`} pal={HORSE.body} foot={{ g: `${id}hoof`, pal: HORSE.hoof, h: 26 }} />
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={oval(0, -152, 128, 100, 14, 0.08)} g={`${id}body`} pal={HORSE.body} cid={`${id}bj`} soft={`${id}-soft`} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${toss + g.sway} 0 -210)`}>
        <path d={cloud(118, -400, 44, 84, 3, 0.25)} fill={`url(#${id}mane)`} stroke={HORSE.mane.line} strokeWidth={5} />
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`scale(${sd} 1) rotate(${p.act * 10 * Math.sin(p.f * 0.5)} 66 -470)`}>
            <path d="M 36 -468 Q 52 -544 90 -556 Q 108 -506 88 -458 Z" fill={`url(#${id}body)`} stroke={HORSE.body.line} strokeWidth={5} strokeLinejoin="round" />
            <path d="M 54 -476 Q 64 -526 86 -534 Q 94 -502 82 -474 Z" fill={HORSE.mane.base} opacity={0.6} />
          </g>
        ))}
        <Jelly d={oval(0, -340, 126, 158, 16, 0.08, -0.04)} g={`${id}body`} pal={HORSE.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <path d="M -8 -452 Q 0 -462 8 -452 L 14 -330 Q 0 -318 -14 -330 Z" fill="#FFF7EC" opacity={0.9} />
        <path d={cloud(0, -476, 72, 34, 4, 0.28)} fill={`url(#${id}mane)`} stroke={HORSE.mane.line} strokeWidth={5} />
        <Gloss x={-70} y={-410} rx={34} ry={16} soft={`${id}-soft`} />
        <Eyes x={0} y={-372} dx={60} pose={p} lidColor={HORSE.body.base} line={HORSE.body.line} />
        <Cheeks x={0} y={-300} dx={104} soft={`${id}-soft`} r={20} />
        <path d={oval(0, -222, 100, 66, 14, 0.1)} fill={`url(#${id}muzzle)`} stroke={HORSE.muzzle.line} strokeWidth={5} />
        <ellipse cx={-44} cy={-252} rx={22} ry={9} fill="#fff" opacity={0.55} />
        {side.map((sd) => (
          <ellipse key={`n${sd}`} cx={sd * 36} cy={-232} rx={11} ry={16} fill="#7A4A26" transform={`rotate(${sd * -12} ${sd * 36} -232)`} />
        ))}
        <Mouth x={0} y={-192} w={44} open={p.talk} />
      </g>
    </g>
  );
};

// —— GĂINA ——
const HEN: Record<string, Pal> = {
  body: { hi: "#F8CB96", base: "#E0904E", lo: "#B6632C", line: "#82401B" },
  belly: { hi: "#FFF8EA", base: "#FBE5C6", lo: "#E8C597", line: "#C79A62" },
  comb: { hi: "#FF9090", base: "#F24A4A", lo: "#C42828", line: "#8C1616" },
  beak: { hi: "#FFF2A8", base: "#FFC83A", lo: "#E89D10", line: "#A26C00" },
  tail: { hi: "#C88A5A", base: "#9A5A2E", lo: "#6E3A18", line: "#82401B" },
};
const birdFeet = (x: number, lift: number, color: string, line: string) => (
  <g transform={`translate(0 ${-lift})`}>
    <path d={`M ${x} -48 L ${x} -6`} stroke={line} strokeWidth={14} strokeLinecap="round" />
    <path d={`M ${x} -48 L ${x} -6`} stroke={color} strokeWidth={8} strokeLinecap="round" />
    {[-1, 0, 1].map((k) => (
      <g key={k}>
        <path d={`M ${x} -6 L ${x + k * 22} ${k === 0 ? 6 : 2}`} stroke={line} strokeWidth={13} strokeLinecap="round" />
        <path d={`M ${x} -6 L ${x + k * 22} ${k === 0 ? 6 : 2}`} stroke={color} strokeWidth={7} strokeLinecap="round" />
      </g>
    ))}
  </g>
);
export const Chicken: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.5);
  const body = oval(0, -236, 150, 194, 18, 0, 0.12);
  const flap = p.act * 26 * Math.abs(Math.sin(p.f * 0.9));
  const peck = p.act * 10 * Math.max(0, Math.sin(p.f * 0.5));
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(HEN).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      {birdFeet(-42, g.a, "#F29A2E", "#A85A06")}
      {birdFeet(42, g.b, "#F29A2E", "#A85A06")}
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.5} 0 -40)`}>
        <g transform={`rotate(${p.act * 6 * Math.sin(p.f * 0.9)} 96 -300)`}>
          {[-30, -8, 14].map((a, i) => (
            <path key={i} d="M 96 -290 Q 116 -392 150 -420 Q 168 -380 134 -292 Z" transform={`rotate(${a} 96 -290)`} fill={i === 1 ? `url(#${id}tail)` : `url(#${id}body)`} stroke={HEN.body.line} strokeWidth={5} strokeLinejoin="round" />
          ))}
        </g>
        {side.map((sd) => (
          <path key={`w${sd}`} d={oval(sd * 146, -214, 44, 78, 12)} transform={`rotate(${sd * (-14 - flap)} ${sd * 132} -272)`} fill={`url(#${id}body)`} stroke={HEN.body.line} strokeWidth={5} />
        ))}
        <Jelly d={body} g={`${id}body`} pal={HEN.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          <path d={oval(0, -160, 100, 112, 12)} fill={`url(#${id}belly)`} />
        </g>
        <g transform={`translate(0 ${peck})`}>
          <path d="M -50 -430 C -64 -472 -32 -492 -18 -462 C -16 -504 20 -508 20 -466 C 32 -494 66 -478 50 -432 Z" fill={`url(#${id}comb)`} stroke={HEN.comb.line} strokeWidth={5} strokeLinejoin="round" />
          <Gloss x={-70} y={-380} rx={36} ry={16} soft={`${id}-soft`} />
          <Eyes x={0} y={-336} dx={52} s={0.95} pose={p} lidColor={HEN.body.base} line={HEN.body.line} />
          <Cheeks x={0} y={-300} dx={90} soft={`${id}-soft`} r={20} />
          <path d={`M -14 ${-268 + p.talk * 18} Q 0 ${-236 + p.talk * 18} 14 ${-268 + p.talk * 18} Z`} fill={`url(#${id}comb)`} stroke={HEN.comb.line} strokeWidth={4} />
          <path d={`M -20 -282 Q 0 -268 20 -282 Q 8 ${-256 + p.talk * 6} 0 ${-252 + p.talk * 8} Q -8 ${-256 + p.talk * 6} -20 -282 Z`} fill={`url(#${id}beak)`} stroke={HEN.beak.line} strokeWidth={4} strokeLinejoin="round" opacity={p.talk > 0.06 ? 1 : 0} />
          <path d={`M -28 -298 Q 0 -314 28 -298 Q 10 ${-266 - p.talk * 4} 0 ${-258 - p.talk * 10} Q -10 ${-266 - p.talk * 4} -28 -298 Z`} fill={`url(#${id}beak)`} stroke={HEN.beak.line} strokeWidth={4} strokeLinejoin="round" />
          <ellipse cx={-8} cy={-296} rx={8} ry={4} fill="#fff" opacity={0.7} />
        </g>
      </g>
    </g>
  );
};

// —— RAȚA ——
const DUCK: Record<string, Pal> = {
  body: { hi: "#FFFFFF", base: "#F7F5F1", lo: "#D6CFC4", line: "#988E80" },
  bill: { hi: "#FFD199", base: "#FF9E3D", lo: "#E5741A", line: "#A64E08" },
};
export const Duck: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.5);
  const flap = p.act * 34 * Math.abs(Math.sin(p.f * 1.0));
  const foot = (x: number, lift: number) => (
    <path d={`M ${x - 34} ${-lift} Q ${x} ${8 - lift} ${x + 34} ${-lift} L ${x + 10} ${-30 - lift} L ${x - 10} ${-30 - lift} Z`} fill={`url(#${id}bill)`} stroke={DUCK.bill.line} strokeWidth={5} strokeLinejoin="round" />
  );
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(DUCK).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
      </defs>
      {foot(-50, g.a)}
      {foot(50, g.b)}
      <g transform={`translate(0 ${-g.bob}) rotate(${g.sway * 1.8} 0 -40)`}>
        <path d="M 120 -232 Q 176 -286 186 -246 Q 178 -212 134 -196 Z" fill={`url(#${id}body)`} stroke={DUCK.body.line} strokeWidth={5} strokeLinejoin="round" />
        {side.map((sd) => (
          <path key={`w${sd}`} d={oval(sd * 150, -176, 50, 74, 12)} transform={`rotate(${sd * (-22 - flap)} ${sd * 126} -228)`} fill={`url(#${id}body)`} stroke={DUCK.body.line} strokeWidth={5} />
        ))}
        <Jelly d={oval(0, -168, 158, 122, 16, 0.05, 0.1)} g={`${id}body`} pal={DUCK.body} cid={`${id}bj`} soft={`${id}-soft`} shade={0.35} />
        <Gloss x={-80} y={-222} rx={38} ry={14} soft={`${id}-soft`} op={0.7} dot={false} />
        <path d="M -14 -456 Q -30 -506 6 -522 Q -6 -492 14 -470 Q 22 -500 46 -500 Q 30 -480 24 -454 Z" fill={`url(#${id}body)`} stroke={DUCK.body.line} strokeWidth={5} strokeLinejoin="round" />
        <Jelly d={oval(0, -356, 118, 112, 16)} g={`${id}body`} pal={DUCK.body} cid={`${id}hj`} soft={`${id}-soft`} shade={0.35} />
        <Gloss x={-56} y={-418} rx={30} ry={14} soft={`${id}-soft`} />
        <Eyes x={0} y={-384} dx={44} s={0.9} pose={p} lidColor={DUCK.body.base} line={DUCK.body.line} />
        <Cheeks x={0} y={-336} dx={84} soft={`${id}-soft`} r={18} />
        <path d={oval(0, -300 + p.talk * 16, 56, 18 + p.talk * 6, 12)} fill={`url(#${id}bill)`} stroke={DUCK.bill.line} strokeWidth={5} opacity={p.talk > 0.06 ? 1 : 0} />
        {p.talk > 0.06 ? <ellipse cx={0} cy={-304 + p.talk * 8} rx={36} ry={6 + p.talk * 8} fill={INK} /> : null}
        <path d={oval(0, -318, 66, 26, 14, 0.12)} fill={`url(#${id}bill)`} stroke={DUCK.bill.line} strokeWidth={5} />
        <ellipse cx={-26} cy={-326} rx={16} ry={6} fill="#fff" opacity={0.6} />
        {side.map((sd) => (
          <ellipse key={`n${sd}`} cx={sd * 16} cy={-324} rx={5} ry={3.5} fill={DUCK.bill.line} />
        ))}
      </g>
    </g>
  );
};

// —— CAPRA ——
const GOAT: Record<string, Pal> = {
  body: { hi: "#FFFFFF", base: "#EEE8DE", lo: "#CDBFAC", line: "#8E7F69" },
  horn: { hi: "#EAD9BE", base: "#C4A684", lo: "#937655", line: "#5F4A33" },
  muzzle: { hi: "#FFFFFF", base: "#F9F5EF", lo: "#E2D7C7", line: "#A8977F" },
  hoof: { hi: "#7D6F63", base: "#5A4D42", lo: "#3E332B", line: "#2B231D" },
};
export const Goat: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p);
  const tilt = p.act * 9 * Math.sin(p.f * 0.4);
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(GOAT).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
      </defs>
      <path d="M 110 -200 Q 150 -250 140 -280 Q 128 -250 100 -232 Z" fill={`url(#${id}body)`} stroke={GOAT.body.line} strokeWidth={5} strokeLinejoin="round" transform={`rotate(${12 * Math.sin(p.f * 0.3)} 110 -210)`} />
      <Leg x={-84} top={-116} w={42} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={GOAT.body} foot={{ g: `${id}hoof`, pal: GOAT.hoof, h: 22 }} />
      <Leg x={84} top={-116} w={42} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={GOAT.body} foot={{ g: `${id}hoof`, pal: GOAT.hoof, h: 22 }} />
      <Leg x={-46} top={-100} w={50} lift={g.a} g={`${id}body`} pal={GOAT.body} foot={{ g: `${id}hoof`, pal: GOAT.hoof, h: 24 }} />
      <Leg x={46} top={-100} w={50} lift={g.b} g={`${id}body`} pal={GOAT.body} foot={{ g: `${id}hoof`, pal: GOAT.hoof, h: 24 }} />
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={oval(0, -150, 124, 98, 14, 0.08)} g={`${id}body`} pal={GOAT.body} cid={`${id}bj`} soft={`${id}-soft`} shade={0.35} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${tilt + g.sway} 0 -220)`}>
        {side.map((sd) => (
          <path key={`h${sd}`} d="M 22 -468 Q 46 -546 118 -548 Q 156 -544 162 -508 Q 124 -526 92 -514 Q 62 -500 58 -458 Z" transform={`scale(${sd} 1)`} fill={`url(#${id}horn)`} stroke={GOAT.horn.line} strokeWidth={5} strokeLinejoin="round" />
        ))}
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`scale(${sd} 1) rotate(${34 + p.act * 14 * Math.sin(p.f * 0.7)} 100 -400)`}>
            <path d="M 96 -414 Q 170 -436 206 -404 Q 178 -376 100 -384 Z" fill={`url(#${id}body)`} stroke={GOAT.body.line} strokeWidth={5} strokeLinejoin="round" />
            <path d="M 112 -406 Q 166 -420 186 -404 Q 166 -392 114 -394 Z" fill="#F2C9CF" opacity={0.85} />
          </g>
        ))}
        <Jelly d={oval(0, -346, 116, 150, 16, 0.06, -0.1)} g={`${id}body`} pal={GOAT.body} cid={`${id}hj`} soft={`${id}-soft`} shade={0.35} />
        <path d="M -30 -206 Q -14 -130 0 -126 Q 14 -130 30 -206 Q 0 -196 -30 -206 Z" fill={`url(#${id}muzzle)`} stroke={GOAT.muzzle.line} strokeWidth={5} strokeLinejoin="round" transform={`rotate(${tilt * 0.8} 0 -206)`} />
        <path d={oval(0, -252, 80, 56, 14, 0.08)} fill={`url(#${id}muzzle)`} stroke={GOAT.muzzle.line} strokeWidth={4} />
        <Gloss x={-66} y={-420} rx={34} ry={16} soft={`${id}-soft`} />
        <Eyes x={0} y={-378} dx={54} pose={p} lidColor={GOAT.body.base} line={GOAT.body.line} />
        <Cheeks x={0} y={-310} dx={96} soft={`${id}-soft`} r={18} />
        {side.map((sd) => (
          <ellipse key={`n${sd}`} cx={sd * 20} cy={-272} rx={8} ry={11} fill="#9C6E74" transform={`rotate(${sd * -16} ${sd * 20} -272)`} />
        ))}
        <Mouth x={0} y={-236} w={34} open={p.talk} />
      </g>
    </g>
  );
};

// —— CÂINELE ——
const DOG: Record<string, Pal> = {
  body: { hi: "#FFDCA6", base: "#ECAA5C", lo: "#C67D34", line: "#8A4E17" },
  ear: { hi: "#A46A40", base: "#7C4924", lo: "#583117", line: "#3C1F0B" },
  muzzle: { hi: "#FFFCF5", base: "#FCEBD3", lo: "#E4C79F", line: "#B08957" },
  red: { hi: "#FF9C9C", base: "#F0474F", lo: "#C22630", line: "#8A141B" },
  gold: { hi: "#FFF5B8", base: "#FFD23F", lo: "#E0A100", line: "#A27300" },
};
export const Dog: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p);
  const head = oval(0, -338, 150, 136, 16, 0.08, 0.04);
  const wag = (0.35 + p.act) * 22 * Math.sin(p.f * (0.55 + p.act * 0.6));
  const earF = p.act * 12 * Math.sin(p.f * 0.7);
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(DOG).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
        <clipPath id={`${id}hc`}><path d={head} /></clipPath>
      </defs>
      <g transform={`rotate(${wag} 104 -176)`}>
        <path d="M 104 -176 Q 186 -196 180 -286" stroke={DOG.body.line} strokeWidth={36} fill="none" strokeLinecap="round" />
        <path d="M 104 -176 Q 186 -196 180 -286" stroke={DOG.body.base} strokeWidth={26} fill="none" strokeLinecap="round" />
      </g>
      <Leg x={-84} top={-116} w={44} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={DOG.body} foot={{ g: `${id}muzzle`, pal: DOG.muzzle, h: 20 }} />
      <Leg x={84} top={-116} w={44} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={DOG.body} foot={{ g: `${id}muzzle`, pal: DOG.muzzle, h: 20 }} />
      <Leg x={-46} top={-100} w={54} lift={g.a} g={`${id}body`} pal={DOG.body} foot={{ g: `${id}muzzle`, pal: DOG.muzzle, h: 22 }} />
      <Leg x={46} top={-100} w={54} lift={g.b} g={`${id}body`} pal={DOG.body} foot={{ g: `${id}muzzle`, pal: DOG.muzzle, h: 22 }} />
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={oval(0, -150, 124, 98, 14, 0.08)} g={`${id}body`} pal={DOG.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <path d={oval(0, -136, 62, 66, 12)} fill={`url(#${id}muzzle)`} opacity={0.9} />
      </g>
      <g transform={`translate(0 ${-g.bob})`}>
        <path d="M -76 -214 Q 0 -180 76 -214" stroke={DOG.red.line} strokeWidth={22} fill="none" strokeLinecap="round" />
        <path d="M -76 -214 Q 0 -180 76 -214" stroke={DOG.red.base} strokeWidth={14} fill="none" strokeLinecap="round" />
        <circle cx={0} cy={-176} r={18} fill={`url(#${id}gold)`} stroke={DOG.gold.line} strokeWidth={4} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway + p.act * 5 * Math.sin(p.f * 0.5)} 0 -220)`}>
        <Jelly d={head} g={`${id}body`} pal={DOG.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}hc)`}>
          <path d={oval(68, -374, 50, 46, 12)} fill={`url(#${id}ear)`} opacity={0.85} />
        </g>
        {side.map((sd) => (
          <path key={`e${sd}`} d="M 92 -448 Q 170 -452 190 -364 Q 202 -292 164 -268 Q 128 -258 116 -310 Q 104 -370 92 -448 Z" transform={`scale(${sd} 1) rotate(${earF} 110 -440)`} fill={`url(#${id}ear)`} stroke={DOG.ear.line} strokeWidth={5} strokeLinejoin="round" />
        ))}
        <Gloss x={-78} y={-424} rx={40} ry={18} soft={`${id}-soft`} />
        <Eyes x={0} y={-372} dx={58} pose={p} lidColor={DOG.body.base} line={DOG.body.line} />
        <Cheeks x={0} y={-310} dx={112} soft={`${id}-soft`} />
        <path d={oval(0, -284, 86, 60, 14, 0.1)} fill={`url(#${id}muzzle)`} stroke={DOG.muzzle.line} strokeWidth={4} />
        <path d="M -24 -318 Q 0 -330 24 -318 Q 20 -296 0 -290 Q -20 -296 -24 -318 Z" fill="#2A1A1C" />
        <ellipse cx={-8} cy={-318} rx={7} ry={4} fill="#fff" opacity={0.8} />
        <Mouth x={0} y={-266} w={42} open={p.talk} />
        {p.talk <= 0.06 && p.act > 0.2 ? <path d="M -12 -258 Q -12 -228 0 -226 Q 12 -228 12 -258 Z" fill="#FF7A95" stroke="#C2506B" strokeWidth={3} /> : null}
      </g>
    </g>
  );
};

// —— PISICA ——
const CAT: Record<string, Pal> = {
  body: { hi: "#FFD6A6", base: "#F6A24C", lo: "#D2742A", line: "#91471A" },
  muzzle: { hi: "#FFFFFF", base: "#FFF4EA", lo: "#EBD5C2", line: "#BF9D80" },
  inner: { hi: "#FFE3EA", base: "#FFBDCD", lo: "#F094AE", line: "#C4607E" },
};
const STRIPE = "#C8642A";
export const Cat: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p);
  const swish = 14 * Math.sin(p.f * 0.09) + p.act * 16 * Math.sin(p.f * 0.5);
  const tail = "M 100 -120 C 214 -130 204 -300 160 -340";
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(CAT).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
      </defs>
      <g transform={`rotate(${swish} 100 -120)`}>
        <path d={tail} stroke={CAT.body.line} strokeWidth={36} fill="none" strokeLinecap="round" />
        <path d={tail} stroke={CAT.body.base} strokeWidth={26} fill="none" strokeLinecap="round" />
        <path d={tail} stroke={STRIPE} strokeWidth={26} fill="none" strokeDasharray="14 30" strokeDashoffset={-20} opacity={0.75} />
      </g>
      <Leg x={-80} top={-112} w={42} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={CAT.body} foot={{ g: `${id}muzzle`, pal: CAT.muzzle, h: 18 }} />
      <Leg x={80} top={-112} w={42} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={CAT.body} foot={{ g: `${id}muzzle`, pal: CAT.muzzle, h: 18 }} />
      <Leg x={-44} top={-98} w={50} lift={g.a} g={`${id}body`} pal={CAT.body} foot={{ g: `${id}muzzle`, pal: CAT.muzzle, h: 20 }} />
      <Leg x={44} top={-98} w={50} lift={g.b} g={`${id}body`} pal={CAT.body} foot={{ g: `${id}muzzle`, pal: CAT.muzzle, h: 20 }} />
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={oval(0, -146, 118, 96, 14, 0.06)} g={`${id}body`} pal={CAT.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <path d={oval(0, -132, 58, 64, 12)} fill={`url(#${id}muzzle)`} opacity={0.95} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway + p.act * 4 * Math.sin(p.f * 0.4)} 0 -220)`}>
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`scale(${sd} 1) rotate(${p.act * 8 * Math.sin(p.f * 0.6)} 100 -440)`}>
            <path d="M 52 -446 Q 106 -546 150 -534 Q 170 -472 152 -408 Z" fill={`url(#${id}body)`} stroke={CAT.body.line} strokeWidth={5} strokeLinejoin="round" />
            <path d="M 78 -446 Q 112 -512 138 -506 Q 148 -466 138 -430 Z" fill={`url(#${id}inner)`} />
          </g>
        ))}
        <Jelly d={oval(0, -336, 160, 134, 18, 0.1, 0.06)} g={`${id}body`} pal={CAT.body} cid={`${id}hj`} soft={`${id}-soft`} />
        {[-30, 0, 30].map((x) => (
          <path key={x} d={`M ${x} -462 L ${x * 0.8} -430`} stroke={STRIPE} strokeWidth={11} strokeLinecap="round" />
        ))}
        {side.map((sd) => (
          <g key={`s${sd}`}>
            <path d={`M ${sd * 158} -350 L ${sd * 126} -344`} stroke={STRIPE} strokeWidth={10} strokeLinecap="round" />
            <path d={`M ${sd * 156} -318 L ${sd * 128} -318`} stroke={STRIPE} strokeWidth={10} strokeLinecap="round" />
          </g>
        ))}
        <Gloss x={-86} y={-420} rx={40} ry={18} soft={`${id}-soft`} />
        <Eyes x={0} y={-362} dx={64} pose={p} lidColor={CAT.body.base} line={CAT.body.line} happy={p.act > 0.5 && p.talk > 0.2 ? 1 : 0} />
        <Cheeks x={0} y={-306} dx={118} soft={`${id}-soft`} />
        {side.map((sd) => (
          <path key={`m${sd}`} d={oval(sd * 26, -284, 36, 28, 12)} fill={`url(#${id}muzzle)`} />
        ))}
        <path d="M -14 -306 Q 0 -312 14 -306 Q 8 -294 0 -290 Q -8 -294 -14 -306 Z" fill="#F07A96" stroke="#C4507A" strokeWidth={3} />
        {p.talk > 0.06 ? (
          <Mouth x={0} y={-280} w={36} open={p.talk} />
        ) : (
          <path d="M -26 -282 Q -13 -266 0 -282 Q 13 -266 26 -282" stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />
        )}
        {side.map((sd) =>
          [-1, 0, 1].map((k) => (
            <path key={`w${sd}${k}`} d={`M ${sd * 62} ${-286 + k * 12} L ${sd * 136} ${-292 + k * 20}`} stroke={INK} strokeWidth={3.5} strokeLinecap="round" opacity={0.55} />
          )),
        )}
      </g>
    </g>
  );
};

// —— IEPURELE ——
const BUNNY: Record<string, Pal> = {
  body: { hi: "#FFFFFF", base: "#EEEAF2", lo: "#CDC4D6", line: "#8D8199" },
  inner: { hi: "#FFE6EE", base: "#FFC3D5", lo: "#EF9AB5", line: "#C46685" },
};
export const Rabbit: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.5);
  const hop = p.act * 26 * Math.abs(Math.sin(p.f * 0.35)) + g.bob * 1.6;
  const wig = (sd: number) => sd * (8 + 3 * Math.sin(p.f * 0.08)) + p.act * 12 * Math.sin(p.f * 0.9 + sd);
  const twitch = Math.sin(p.f * (0.7 + p.act)) * (1 + p.act * 2);
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(BUNNY).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
      </defs>
      <g transform={`translate(0 ${-hop})`}>
        <path d={cloud(124, -150, 34, 30, 5, 0.2)} fill={`url(#${id}body)`} stroke={BUNNY.body.line} strokeWidth={5} />
        <Jelly d={oval(0, -138, 120, 104, 14, 0.04, 0.06)} g={`${id}body`} pal={BUNNY.body} cid={`${id}bj`} soft={`${id}-soft`} shade={0.35} />
        {side.map((sd) => (
          <path key={`f${sd}`} d={oval(sd * 58, -18, 46, 22, 12)} fill={`url(#${id}body)`} stroke={BUNNY.body.line} strokeWidth={5} />
        ))}
        {side.map((sd) => (
          <path key={`p${sd}`} d={oval(sd * 40, -112, 26, 30, 10)} fill={`url(#${id}body)`} stroke={BUNNY.body.line} strokeWidth={5} />
        ))}
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`rotate(${wig(sd)} ${sd * 46} -420)`}>
            <path d={oval(sd * 52, -510, 36, 112, 14)} fill={`url(#${id}body)`} stroke={BUNNY.body.line} strokeWidth={5} />
            <path d={oval(sd * 52, -512, 18, 84, 12)} fill={`url(#${id}inner)`} />
          </g>
        ))}
        <Jelly d={oval(0, -318, 140, 126, 16, 0.06, 0.08)} g={`${id}body`} pal={BUNNY.body} cid={`${id}hj`} soft={`${id}-soft`} shade={0.35} />
        <Gloss x={-72} y={-392} rx={38} ry={16} soft={`${id}-soft`} />
        <Eyes x={0} y={-340} dx={56} pose={p} lidColor={BUNNY.body.base} line={BUNNY.body.line} />
        <Cheeks x={0} y={-284} dx={102} soft={`${id}-soft`} />
        {side.map((sd) => (
          <path key={`m${sd}`} d={oval(sd * 20, -268, 30, 24, 12)} fill="#FFFFFF" opacity={0.95} />
        ))}
        <path d={`M -12 ${-290 + twitch} Q 0 ${-296 + twitch} 12 ${-290 + twitch} Q 6 ${-278 + twitch} 0 ${-276 + twitch} Q -6 ${-278 + twitch} -12 ${-290 + twitch} Z`} fill="#F07A96" stroke="#C4507A" strokeWidth={3} />
        {p.talk > 0.06 ? (
          <Mouth x={0} y={-262} w={30} open={p.talk} />
        ) : (
          <g>
            <path d="M -22 -262 Q -11 -250 0 -262 Q 11 -250 22 -262" stroke={INK} strokeWidth={5} fill="none" strokeLinecap="round" />
            <rect x={-12} y={-256} width={11} height={16} rx={3} fill="#fff" stroke="#B8AFC2" strokeWidth={2.5} />
            <rect x={1} y={-256} width={11} height={16} rx={3} fill="#fff" stroke="#B8AFC2" strokeWidth={2.5} />
          </g>
        )}
      </g>
    </g>
  );
};

export const FARM: Record<string, React.FC<Pose>> = {
  cow: Cow,
  pig: Pig,
  sheep: Sheep,
  horse: Horse,
  chicken: Chicken,
  duck: Duck,
  goat: Goat,
  dog: Dog,
  cat: Cat,
  rabbit: Rabbit,
};
