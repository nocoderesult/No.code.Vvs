import React from "react";
import { Cheeks, Eyes, Gloss, Grad, INK, Jelly, Leg, Mouth, Pal, Pose, SoftDefs, V2, blob, clamp, cloud, gait, oval } from "./kit";

// Prietenii din junglă, desenați de noi (fără imagini generate), în aceeași rețetă ca ferma: cap mare, corp mic,
// jeleu lucios, ochii lui Blup. Fiecare are gestul lui pe sunet (leul își umflă coama, elefantul ridică trompa,
// maimuța ridică brațele, crocodilul clămpăne din fălci). Forme rotunde și culori de jucărie, nu personaje din filme.

const side = [-1, 1] as const;

// curbă Bézier cubică, eșantionată în n puncte
const bez = (q: V2[], n: number): V2[] =>
  Array.from({ length: n }, (_, i) => {
    const t = i / (n - 1);
    const u = 1 - t;
    const a = u * u * u;
    const b = 3 * u * u * t;
    const c = 3 * u * t * t;
    const d = t * t * t;
    return [a * q[0][0] + b * q[1][0] + c * q[2][0] + d * q[3][0], a * q[0][1] + b * q[1][1] + c * q[2][1] + d * q[3][1]] as V2;
  });

// un „tub” moale de-a lungul unei linii (trompă, braț, coadă), mai gros la bază, cu vârful rotunjit
const tube = (c: V2[], w0: number, w1: number): string => {
  const L: V2[] = [];
  const R: V2[] = [];
  c.forEach((pt, i) => {
    const a = c[Math.max(0, i - 1)];
    const b = c[Math.min(c.length - 1, i + 1)];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const nx = -(b[1] - a[1]) / len;
    const ny = (b[0] - a[0]) / len;
    const w = (w0 + (w1 - w0) * (i / (c.length - 1))) / 2;
    L.push([pt[0] + nx * w, pt[1] + ny * w]);
    R.push([pt[0] - nx * w, pt[1] - ny * w]);
  });
  const n = c.length - 1;
  const len = Math.hypot(c[n][0] - c[n - 1][0], c[n][1] - c[n - 1][1]) || 1;
  const cap: V2 = [c[n][0] + ((c[n][0] - c[n - 1][0]) / len) * w1 * 0.42, c[n][1] + ((c[n][1] - c[n - 1][1]) / len) * w1 * 0.42];
  return blob([...L, cap, ...R.reverse()]);
};

const lerp2 = (a: V2, b: V2, k: number): V2 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];

const Defs: React.FC<{ id: string; pal: Record<string, Pal> }> = ({ id, pal }) => (
  <defs>
    <SoftDefs id={id} />
    {Object.entries(pal).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
  </defs>
);

// o dungă groasă, rotunjită (zebra, tigrul)
const Stripe: React.FC<{ d: string; c: string; w?: number }> = ({ d, c, w = 13 }) => <path d={d} stroke={c} strokeWidth={w} fill="none" strokeLinecap="round" strokeLinejoin="round" />;

// —— LEUL ——
const LION: Record<string, Pal> = {
  body: { hi: "#FFE6A8", base: "#F6BF5A", lo: "#D8922F", line: "#985A14" },
  mane: { hi: "#F2A464", base: "#D0702F", lo: "#A04A16", line: "#6E2E0A" },
  muzzle: { hi: "#FFFDF4", base: "#FCEED0", lo: "#E8CD98", line: "#B8925A" },
};
export const Lion: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p);
  const puff = 1 + 0.07 * p.act * Math.abs(Math.sin(p.f * 0.45));
  const swish = 14 * Math.sin(p.f * 0.1) + p.act * 16 * Math.sin(p.f * 0.6);
  const tail = "M 100 -130 C 190 -120 214 -226 186 -266";
  const puffs = [oval(-30, -280, 46, 36, 12), oval(30, -280, 46, 36, 12)];
  return (
    <g>
      <Defs id={id} pal={LION} />
      <g transform={`rotate(${swish} 100 -130)`}>
        <path d={tail} stroke={LION.body.line} strokeWidth={26} fill="none" strokeLinecap="round" />
        <path d={tail} stroke={LION.body.base} strokeWidth={17} fill="none" strokeLinecap="round" />
        <path d={cloud(186, -282, 28, 32, 4, 0.25)} fill={`url(#${id}mane)`} stroke={LION.mane.line} strokeWidth={5} />
      </g>
      <Leg x={-84} top={-116} w={44} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={LION.body} foot={{ g: `${id}muzzle`, pal: LION.muzzle, h: 20 }} />
      <Leg x={84} top={-116} w={44} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={LION.body} foot={{ g: `${id}muzzle`, pal: LION.muzzle, h: 20 }} />
      <Leg x={-46} top={-100} w={54} lift={g.a} g={`${id}body`} pal={LION.body} foot={{ g: `${id}muzzle`, pal: LION.muzzle, h: 22 }} />
      <Leg x={46} top={-100} w={54} lift={g.b} g={`${id}body`} pal={LION.body} foot={{ g: `${id}muzzle`, pal: LION.muzzle, h: 22 }} />
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={oval(0, -150, 124, 98, 14, 0.08)} g={`${id}body`} pal={LION.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <path d={oval(0, -136, 60, 64, 12)} fill={`url(#${id}muzzle)`} opacity={0.9} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway + p.act * 4 * Math.sin(p.f * 0.5)} 0 -220)`}>
        <g transform={`translate(0 -346) scale(${puff.toFixed(4)}) translate(0 346)`}>
          <Jelly d={cloud(0, -346, 212, 194, 12, 0.13)} g={`${id}mane`} pal={LION.mane} cid={`${id}mj`} soft={`${id}-soft`} shade={0.35} />
        </g>
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`rotate(${sd * p.act * 8 * Math.sin(p.f * 0.6)} ${sd * 116} -430)`}>
            <path d={oval(sd * 116, -448, 44, 40, 12)} fill={`url(#${id}body)`} stroke={LION.body.line} strokeWidth={5} />
            <path d={oval(sd * 116, -444, 24, 22, 10)} fill={`url(#${id}muzzle)`} />
          </g>
        ))}
        <Jelly d={oval(0, -336, 150, 136, 16, 0.08, 0.06)} g={`${id}body`} pal={LION.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <Gloss x={-80} y={-420} rx={40} ry={18} soft={`${id}-soft`} />
        <Eyes x={0} y={-366} dx={58} pose={p} lidColor={LION.body.base} line={LION.body.line} />
        <Cheeks x={0} y={-304} dx={112} soft={`${id}-soft`} />
        {puffs.map((d, i) => <path key={`po${i}`} d={d} fill="none" stroke={LION.muzzle.line} strokeWidth={9} />)}
        {puffs.map((d, i) => <path key={`pf${i}`} d={d} fill={`url(#${id}muzzle)`} />)}
        <path d={oval(0, -248, 30, 18, 10)} fill={`url(#${id}muzzle)`} opacity={p.talk > 0.06 ? 0 : 1} />
        {side.map((sd) => [0, 1, 2].map((k) => <circle key={`d${sd}${k}`} cx={sd * (30 + k * 12)} cy={-278 + (k === 1 ? -10 : 0)} r={3.6} fill={LION.muzzle.line} opacity={0.55} />))}
        <path d="M -22 -314 Q 0 -322 22 -314 Q 14 -294 0 -290 Q -14 -294 -22 -314 Z" fill="#6B3A22" />
        <ellipse cx={-7} cy={-313} rx={7} ry={3.5} fill="#fff" opacity={0.7} />
        {p.talk > 0.06 ? (
          <Mouth x={0} y={-274} w={46 + p.act * 10} open={p.talk} />
        ) : (
          <path d="M -24 -272 Q -12 -258 0 -272 Q 12 -258 24 -272" stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />
        )}
      </g>
    </g>
  );
};

// —— ELEFANTUL ——
const ELE: Record<string, Pal> = {
  body: { hi: "#DDE6F4", base: "#AAB9D2", lo: "#7D8DAD", line: "#525E7C" },
  ear: { hi: "#FFE3EB", base: "#F6B9CB", lo: "#DE8AA6", line: "#A85A78" },
  tusk: { hi: "#FFFFFF", base: "#FFF9EC", lo: "#E9DDC4", line: "#A39270" },
};
export const Elephant: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.36);
  const k = clamp(p.act, 0, 1);
  const flap = 5 * Math.sin(p.f * 0.12) + k * 14 * Math.sin(p.f * 0.9);
  const sw = 7 * Math.sin(p.f * 0.08) * (1 - k);
  const c = bez([[0, -318], lerp2([sw * 0.3, -250], [34, -262], k), lerp2([sw, -190], [150, -262], k), lerp2([50 + sw, -186], [136, -430], k)], 9);
  const tip = c[c.length - 1];
  const nails = (x: number, lift: number, w: number) =>
    [-1, 0, 1].map((j) => <ellipse key={`${x}${j}`} cx={x + j * w * 0.28} cy={-16 - lift} rx={w * 0.12} ry={8} fill={`url(#${id}tusk)`} stroke={ELE.tusk.line} strokeWidth={2.5} />);
  return (
    <g>
      <Defs id={id} pal={ELE} />
      <g transform={`rotate(${10 * Math.sin(p.f * 0.14)} 112 -160)`}>
        <path d="M 112 -160 Q 150 -150 156 -104" stroke={ELE.body.line} strokeWidth={14} fill="none" strokeLinecap="round" />
        <path d="M 112 -160 Q 150 -150 156 -104" stroke={ELE.body.base} strokeWidth={8} fill="none" strokeLinecap="round" />
        <path d={cloud(158, -94, 12, 16, 4, 0.3)} fill={ELE.body.line} />
      </g>
      <Leg x={-90} top={-120} w={56} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={ELE.body} />
      <Leg x={90} top={-120} w={56} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={ELE.body} />
      <Leg x={-50} top={-104} w={66} lift={g.a} g={`${id}body`} pal={ELE.body} />
      <Leg x={50} top={-104} w={66} lift={g.b} g={`${id}body`} pal={ELE.body} />
      {nails(-50, g.a, 66)}
      {nails(50, g.b, 66)}
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={oval(0, -156, 142, 108, 14, 0.06)} g={`${id}body`} pal={ELE.body} cid={`${id}bj`} soft={`${id}-soft`} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway} 0 -220)`}>
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`rotate(${sd * flap} ${sd * 112} -380)`}>
            <path d={oval(sd * 176, -350, 112, 126, 16, 0.04)} fill={`url(#${id}body)`} stroke={ELE.body.line} strokeWidth={5} />
            <path d={oval(sd * 184, -348, 76, 92, 14)} fill={`url(#${id}ear)`} />
          </g>
        ))}
        <Jelly d={oval(0, -352, 146, 134, 16, 0.06, 0.04)} g={`${id}body`} pal={ELE.body} cid={`${id}hj`} soft={`${id}-soft`} />
        {[-14, 0, 14].map((x) => (
          <path key={x} d={`M ${x} -482 Q ${x * 1.6} -508 ${x * 2.2 + 4} -518`} stroke={ELE.body.line} strokeWidth={6} fill="none" strokeLinecap="round" />
        ))}
        <Gloss x={-78} y={-432} rx={40} ry={18} soft={`${id}-soft`} />
        <Eyes x={0} y={-386} dx={60} pose={p} lidColor={ELE.body.base} line={ELE.body.line} />
        <Cheeks x={0} y={-330} dx={106} soft={`${id}-soft`} />
        <Mouth x={-6} y={-262} w={40} open={p.talk} />
        {side.map((sd) => (
          <path key={`t${sd}`} d={`M ${sd * 34} -270 Q ${sd * 52} -230 ${sd * 78} -222 Q ${sd * 64} -250 ${sd * 56} -276 Z`} fill={`url(#${id}tusk)`} stroke={ELE.tusk.line} strokeWidth={4} strokeLinejoin="round" />
        ))}
        <Jelly d={tube(c, 84, 50)} g={`${id}body`} pal={ELE.body} cid={`${id}tj`} soft={`${id}-soft`} shade={0.3} />
        {[3, 5, 7].map((i) => {
          const a = c[i - 1];
          const b = c[i + 1];
          const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
          const nx = -(b[1] - a[1]) / len;
          const ny = (b[0] - a[0]) / len;
          const w = (84 + (50 - 84) * (i / (c.length - 1))) * 0.32;
          return <path key={i} d={`M ${c[i][0] - nx * w} ${c[i][1] - ny * w} Q ${c[i][0] + (b[0] - a[0]) * 0.12} ${c[i][1] + (b[1] - a[1]) * 0.12} ${c[i][0] + nx * w} ${c[i][1] + ny * w}`} stroke={ELE.body.line} strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.6} />;
        })}
        <ellipse cx={tip[0]} cy={tip[1]} rx={14} ry={9} fill={ELE.body.line} opacity={0.7} transform={`rotate(${k * -70} ${tip[0]} ${tip[1]})`} />
      </g>
    </g>
  );
};

// —— GIRAFA ——
const GIR: Record<string, Pal> = {
  body: { hi: "#FFEDB0", base: "#F8CB5C", lo: "#DEA334", line: "#9A6812" },
  spot: { hi: "#DC9150", base: "#BB6A2E", lo: "#8F4A1A", line: "#6A3410" },
  muzzle: { hi: "#FFF8E6", base: "#FAE6BC", lo: "#E8C88A", line: "#B48E4E" },
  hoof: { hi: "#8A6A50", base: "#62462F", lo: "#432F1E", line: "#2E1E12" },
};
export const Giraffe: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.36);
  const nod = p.act * 6 * Math.sin(p.f * 0.4);
  const body = oval(0, -214, 112, 86, 14, 0.06);
  const neck = "M -48 -236 C -42 -330 -38 -420 -34 -500 L 34 -500 C 38 -420 42 -330 48 -236 Z";
  const head = oval(0, -548, 118, 110, 16, 0.04, 0.04);
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(GIR).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
        <clipPath id={`${id}nc`}><path d={neck} /></clipPath>
        <clipPath id={`${id}hc`}><path d={head} /></clipPath>
      </defs>
      <g transform={`rotate(${10 * Math.sin(p.f * 0.12)} 100 -226)`}>
        <path d="M 100 -226 Q 132 -214 138 -160" stroke={GIR.body.line} strokeWidth={13} fill="none" strokeLinecap="round" />
        <path d="M 100 -226 Q 132 -214 138 -160" stroke={GIR.body.base} strokeWidth={7} fill="none" strokeLinecap="round" />
        <path d={cloud(140, -148, 12, 18, 4, 0.3)} fill={`url(#${id}spot)`} stroke={GIR.spot.line} strokeWidth={3} />
      </g>
      <Leg x={-78} top={-180} w={34} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={GIR.body} foot={{ g: `${id}hoof`, pal: GIR.hoof, h: 22 }} />
      <Leg x={78} top={-180} w={34} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={GIR.body} foot={{ g: `${id}hoof`, pal: GIR.hoof, h: 22 }} />
      <Leg x={-40} top={-160} w={40} lift={g.a} g={`${id}body`} pal={GIR.body} foot={{ g: `${id}hoof`, pal: GIR.hoof, h: 24 }} />
      <Leg x={40} top={-160} w={40} lift={g.b} g={`${id}body`} pal={GIR.body} foot={{ g: `${id}hoof`, pal: GIR.hoof, h: 24 }} />
      {/* gâtul iese din spatele corpului, ca să nu pară lipit peste burtă */}
      <g transform={`translate(0 ${-g.bob * 1.1}) rotate(${g.sway * 0.6} 0 -240)`}>
        <Jelly d={neck} g={`${id}body`} pal={GIR.body} cid={`${id}nj`} soft={`${id}-soft`} shade={0.3} />
        <g clipPath={`url(#${id}nc)`}>
          <path d={blob([[-50, -300], [-12, -312], [-4, -276], [-30, -260], [-52, -270]])} fill={`url(#${id}spot)`} />
          <path d={blob([[14, -380], [50, -390], [52, -350], [24, -340]])} fill={`url(#${id}spot)`} />
          <path d={blob([[-44, -440], [-14, -450], [-8, -416], [-36, -408]])} fill={`url(#${id}spot)`} />
        </g>
      </g>
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={body} g={`${id}body`} pal={GIR.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          <path d={blob([[-96, -250], [-58, -270], [-44, -230], [-70, -200], [-100, -212]])} fill={`url(#${id}spot)`} />
          <path d={blob([[60, -262], [100, -250], [104, -214], [70, -208], [54, -232]])} fill={`url(#${id}spot)`} />
          <path d={blob([[-30, -182], [10, -190], [22, -156], [-6, -140], [-34, -152]])} fill={`url(#${id}spot)`} />
          <path d={blob([[76, -176], [112, -170], [110, -140], [84, -134]])} fill={`url(#${id}spot)`} />
        </g>
      </g>
      <g transform={`translate(0 ${-g.bob * 1.3}) rotate(${nod + g.sway} 0 -470)`}>
        {side.map((sd) => (
          <g key={`o${sd}`}>
            <path d={`M ${sd * 30} -630 L ${sd * 38} -676`} stroke={GIR.body.line} strokeWidth={22} strokeLinecap="round" />
            <path d={`M ${sd * 30} -630 L ${sd * 38} -676`} stroke={GIR.body.base} strokeWidth={13} strokeLinecap="round" />
            <circle cx={sd * 39} cy={-686} r={16} fill={`url(#${id}spot)`} stroke={GIR.spot.line} strokeWidth={4} />
          </g>
        ))}
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`scale(${sd} 1) rotate(${16 + p.act * 12 * Math.sin(p.f * 0.6)} 96 -580)`}>
            <path d="M 92 -592 Q 150 -620 182 -590 Q 150 -562 96 -568 Z" fill={`url(#${id}body)`} stroke={GIR.body.line} strokeWidth={5} strokeLinejoin="round" />
            <path d="M 108 -586 Q 148 -600 166 -588 Q 146 -574 110 -576 Z" fill="#F4B9A6" opacity={0.85} />
          </g>
        ))}
        <Jelly d={head} g={`${id}body`} pal={GIR.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}hc)`}>
          <path d={blob([[60, -640], [104, -630], [110, -596], [76, -590]])} fill={`url(#${id}spot)`} />
          <path d={blob([[-112, -560], [-86, -572], [-76, -544], [-100, -530]])} fill={`url(#${id}spot)`} />
        </g>
        <path d={oval(0, -486, 88, 58, 14, 0.08)} fill={`url(#${id}muzzle)`} stroke={GIR.muzzle.line} strokeWidth={4} />
        <ellipse cx={-36} cy={-512} rx={18} ry={7} fill="#fff" opacity={0.5} />
        {side.map((sd) => (
          <ellipse key={`n${sd}`} cx={sd * 24} cy={-502} rx={7} ry={10} fill="#8F5A2A" transform={`rotate(${sd * -16} ${sd * 24} -502)`} />
        ))}
        <Gloss x={-56} y={-612} rx={30} ry={14} soft={`${id}-soft`} />
        <Eyes x={0} y={-566} dx={48} s={0.92} pose={p} lidColor={GIR.body.base} line={GIR.body.line} />
        <Cheeks x={0} y={-520} dx={88} soft={`${id}-soft`} r={18} />
        <Mouth x={0} y={-466} w={34} open={p.talk} />
      </g>
    </g>
  );
};

// —— ZEBRA ——
const ZEB: Record<string, Pal> = {
  body: { hi: "#FFFFFF", base: "#F3F1F6", lo: "#D1CCD9", line: "#6C6676" },
  mane: { hi: "#5C5666", base: "#37323F", lo: "#221E28", line: "#16131B" },
  muzzle: { hi: "#8A8494", base: "#5E5868", lo: "#423D4B", line: "#26222C" },
  hoof: { hi: "#5C5666", base: "#3C3744", lo: "#28242E", line: "#18151C" },
};
const ZS = "#2E2A35";
export const Zebra: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p);
  const toss = -p.act * 8 * Math.abs(Math.sin(p.f * 0.35));
  const swish = 10 * Math.sin(p.f * 0.1) + p.act * 12 * Math.sin(p.f * 0.6);
  const body = oval(0, -152, 128, 100, 14, 0.08);
  const head = oval(0, -340, 126, 158, 16, 0.08, -0.04);
  const legs: [number, number, number, number, number][] = [[-86, -120, 44, g.b, -10], [86, -120, 44, g.a, -10], [-48, -104, 54, g.a, 0], [48, -104, 54, g.b, 0]];
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(ZEB).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
        <clipPath id={`${id}hc`}><path d={head} /></clipPath>
      </defs>
      <g transform={`rotate(${swish} 104 -176)`}>
        <path d="M 104 -176 Q 150 -168 156 -100" stroke={ZEB.body.line} strokeWidth={14} fill="none" strokeLinecap="round" />
        <path d="M 104 -176 Q 150 -168 156 -100" stroke={ZEB.body.base} strokeWidth={8} fill="none" strokeLinecap="round" />
        <path d={cloud(158, -88, 16, 24, 4, 0.28)} fill={`url(#${id}mane)`} stroke={ZEB.mane.line} strokeWidth={4} />
      </g>
      {legs.map(([x, top, w, lift, bottom], i) => (
        <g key={i}>
          <Leg x={x} top={top} w={w} bottom={bottom} shade={bottom ? 0.13 : 0} lift={lift} g={`${id}body`} pal={ZEB.body} foot={{ g: `${id}hoof`, pal: ZEB.hoof, h: 24 }} />
          {[0, 1].map((j) => (
            <path key={j} d={`M ${x - w / 2 + 2} ${bottom - 54 - j * 26 - lift} Q ${x} ${bottom - 46 - j * 26 - lift} ${x + w / 2 - 2} ${bottom - 54 - j * 26 - lift}`} stroke={ZS} strokeWidth={10} fill="none" strokeLinecap="round" opacity={bottom ? 0.85 : 1} />
          ))}
        </g>
      ))}
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={body} g={`${id}body`} pal={ZEB.body} cid={`${id}bj`} soft={`${id}-soft`} shade={0.3} />
        <g clipPath={`url(#${id}bc)`}>
          {[-104, -64, 64, 104].map((x) => (
            <Stripe key={x} d={`M ${x} -262 Q ${x + Math.sign(x) * 16} -170 ${x} -60`} c={ZS} w={15} />
          ))}
          <Stripe d="M -24 -262 Q -30 -226 -20 -200" c={ZS} w={12} />
          <Stripe d="M 24 -262 Q 30 -226 20 -200" c={ZS} w={12} />
        </g>
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${toss + g.sway} 0 -210)`}>
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`scale(${sd} 1) rotate(${p.act * 10 * Math.sin(p.f * 0.5)} 66 -470)`}>
            <path d="M 36 -468 Q 52 -544 90 -556 Q 108 -506 88 -458 Z" fill={`url(#${id}body)`} stroke={ZEB.body.line} strokeWidth={5} strokeLinejoin="round" />
            <path d="M 70 -536 Q 84 -552 90 -556 Q 98 -538 96 -522 Q 82 -526 70 -536 Z" fill={ZS} />
          </g>
        ))}
        <path d={oval(0, -492, 30, 62, 12)} fill={`url(#${id}mane)`} stroke={ZEB.mane.line} strokeWidth={5} />
        <Jelly d={head} g={`${id}body`} pal={ZEB.body} cid={`${id}hj`} soft={`${id}-soft`} shade={0.3} />
        <g clipPath={`url(#${id}hc)`}>
          {[-470, -446, -422].map((y) => (
            <Stripe key={y} d={`M -54 ${y - 16} L 0 ${y + 8} L 54 ${y - 16}`} c={ZS} w={11} />
          ))}
          {side.map((sd) => (
            <g key={`s${sd}`}>
              <Stripe d={`M ${sd * 130} -336 Q ${sd * 100} -328 ${sd * 88} -306`} c={ZS} w={12} />
              <Stripe d={`M ${sd * 128} -296 Q ${sd * 104} -288 ${sd * 96} -266`} c={ZS} w={12} />
              <Stripe d={`M ${sd * 130} -410 Q ${sd * 112} -404 ${sd * 104} -392`} c={ZS} w={10} />
            </g>
          ))}
        </g>
        {[-540, -516].map((y) => (
          <path key={y} d={`M -24 ${y} Q 0 ${y + 6} 24 ${y}`} stroke="#F3F1F6" strokeWidth={7} fill="none" strokeLinecap="round" />
        ))}
        <Gloss x={-66} y={-412} rx={30} ry={14} soft={`${id}-soft`} />
        <Eyes x={0} y={-372} dx={60} pose={p} lidColor={ZEB.body.base} line={ZEB.body.line} />
        <Cheeks x={0} y={-300} dx={98} soft={`${id}-soft`} r={18} />
        <path d={oval(0, -222, 100, 66, 14, 0.1)} fill={`url(#${id}muzzle)`} stroke={ZEB.muzzle.line} strokeWidth={5} />
        <ellipse cx={-44} cy={-252} rx={22} ry={9} fill="#fff" opacity={0.35} />
        {side.map((sd) => (
          <ellipse key={`n${sd}`} cx={sd * 36} cy={-232} rx={11} ry={16} fill={ZEB.muzzle.line} transform={`rotate(${sd * -12} ${sd * 36} -232)`} />
        ))}
        <Mouth x={0} y={-194} w={44} open={p.talk} ink="#1C1820" />
      </g>
    </g>
  );
};

// —— MAIMUȚA ——
const MON: Record<string, Pal> = {
  fur: { hi: "#CC976C", base: "#9E6440", lo: "#744426", line: "#4C2912" },
  face: { hi: "#FFF2DF", base: "#F7D6AC", lo: "#E2B07A", line: "#A87A44" },
};
export const Monkey: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.5);
  const k = clamp(p.act, 0, 1);
  const hop = k * 14 * Math.abs(Math.sin(p.f * 0.5));
  const arm = (sd: number) => {
    const wave = k * 12 * Math.sin(p.f * 0.9 + sd);
    const h = lerp2([sd * 146, -92], [sd * 178 + sd * wave, -404], k);
    return { c: bez([[sd * 86, -214], [sd * 128, -206 - 20 * k], lerp2([sd * 152, -150], [sd * 196, -260], k), h], 7), h };
  };
  const mask = [oval(-50, -374, 64, 62, 12), oval(50, -374, 64, 62, 12), oval(0, -286, 104, 74, 14, 0.06)];
  return (
    <g>
      <Defs id={id} pal={MON} />
      <g transform={`rotate(${10 * Math.sin(p.f * 0.12)} 84 -112)`}>
        <path d="M 84 -112 C 200 -100 214 -262 152 -282 C 110 -294 112 -238 146 -240" stroke={MON.fur.line} strokeWidth={22} fill="none" strokeLinecap="round" />
        <path d="M 84 -112 C 200 -100 214 -262 152 -282 C 110 -294 112 -238 146 -240" stroke={MON.fur.base} strokeWidth={13} fill="none" strokeLinecap="round" />
      </g>
      <g transform={`translate(0 ${-hop})`}>
        <Leg x={-74} top={-104} w={44} bottom={-10} shade={0.13} lift={g.b} g={`${id}fur`} pal={MON.fur} foot={{ g: `${id}face`, pal: MON.face, h: 22 }} />
        <Leg x={74} top={-104} w={44} bottom={-10} shade={0.13} lift={g.a} g={`${id}fur`} pal={MON.fur} foot={{ g: `${id}face`, pal: MON.face, h: 22 }} />
        <Leg x={-40} top={-90} w={50} lift={g.a} g={`${id}fur`} pal={MON.fur} foot={{ g: `${id}face`, pal: MON.face, h: 24 }} />
        <Leg x={40} top={-90} w={50} lift={g.b} g={`${id}fur`} pal={MON.fur} foot={{ g: `${id}face`, pal: MON.face, h: 24 }} />
      </g>
      <g transform={`translate(0 ${-g.bob - hop})`}>
        <Jelly d={oval(0, -150, 112, 96, 14, 0.06)} g={`${id}fur`} pal={MON.fur} cid={`${id}bj`} soft={`${id}-soft`} />
        <path d={oval(0, -134, 62, 66, 12)} fill={`url(#${id}face)`} opacity={0.95} />
        {side.map((sd) => {
          const a = arm(sd);
          return (
            <g key={`a${sd}`}>
              <path d={tube(a.c, 40, 32)} fill={`url(#${id}fur)`} stroke={MON.fur.line} strokeWidth={5} strokeLinejoin="round" />
              <path d={oval(a.h[0], a.h[1], 26, 24, 10)} fill={`url(#${id}face)`} stroke={MON.face.line} strokeWidth={4} />
            </g>
          );
        })}
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2 - hop * 1.1}) rotate(${g.sway + k * 6 * Math.sin(p.f * 0.5)} 0 -220)`}>
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`rotate(${sd * k * 8 * Math.sin(p.f * 0.7)} ${sd * 140} -350)`}>
            <path d={oval(sd * 162, -352, 50, 48, 12)} fill={`url(#${id}fur)`} stroke={MON.fur.line} strokeWidth={5} />
            <path d={oval(sd * 164, -352, 30, 30, 10)} fill={`url(#${id}face)`} />
          </g>
        ))}
        <Jelly d={oval(0, -342, 148, 134, 16, 0.06, 0.06)} g={`${id}fur`} pal={MON.fur} cid={`${id}hj`} soft={`${id}-soft`} />
        {[-16, 0, 16].map((x) => (
          <path key={x} d={`M ${x} -472 Q ${x * 1.4 - 6} -500 ${x * 2 + 6} -510`} stroke={MON.fur.line} strokeWidth={9} fill="none" strokeLinecap="round" />
        ))}
        {mask.map((d, i) => <path key={`mo${i}`} d={d} fill="none" stroke={MON.face.line} strokeWidth={10} />)}
        {mask.map((d, i) => <path key={`mf${i}`} d={d} fill={`url(#${id}face)`} />)}
        <Gloss x={-82} y={-430} rx={36} ry={16} soft={`${id}-soft`} />
        <Eyes x={0} y={-374} dx={50} s={0.95} pose={p} lidColor={MON.face.base} line={MON.face.line} />
        <Cheeks x={0} y={-304} dx={84} soft={`${id}-soft`} r={20} />
        {side.map((sd) => (
          <ellipse key={`n${sd}`} cx={sd * 12} cy={-306} rx={5} ry={7} fill={MON.fur.line} />
        ))}
        <Mouth x={0} y={-276} w={56} open={p.talk} />
      </g>
    </g>
  );
};

// —— TIGRUL ——
const TIG: Record<string, Pal> = {
  body: { hi: "#FFC98C", base: "#F59040", lo: "#D2661E", line: "#8C3D0C" },
  white: { hi: "#FFFFFF", base: "#FFF8F0", lo: "#EBDDCC", line: "#BCA48A" },
};
const TS = "#3A2216";
export const Tiger: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p);
  const swish = 14 * Math.sin(p.f * 0.09) + p.act * 16 * Math.sin(p.f * 0.5);
  const tail = "M 100 -120 C 214 -130 204 -300 160 -340";
  const body = oval(0, -148, 124, 98, 14, 0.08);
  const head = oval(0, -336, 160, 136, 18, 0.1, 0.06);
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(TIG).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
        <clipPath id={`${id}hc`}><path d={head} /></clipPath>
      </defs>
      <g transform={`rotate(${swish} 100 -120)`}>
        <path d={tail} stroke={TIG.body.line} strokeWidth={36} fill="none" strokeLinecap="round" />
        <path d={tail} stroke={TIG.body.base} strokeWidth={26} fill="none" strokeLinecap="round" />
        <path d={tail} stroke={TS} strokeWidth={26} fill="none" strokeDasharray="12 30" strokeDashoffset={-24} />
        <circle cx={160} cy={-340} r={13} fill={TS} />
      </g>
      <Leg x={-84} top={-114} w={44} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={TIG.body} foot={{ g: `${id}white`, pal: TIG.white, h: 20 }} />
      <Leg x={84} top={-114} w={44} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={TIG.body} foot={{ g: `${id}white`, pal: TIG.white, h: 20 }} />
      <Leg x={-46} top={-100} w={54} lift={g.a} g={`${id}body`} pal={TIG.body} foot={{ g: `${id}white`, pal: TIG.white, h: 22 }} />
      <Leg x={46} top={-100} w={54} lift={g.b} g={`${id}body`} pal={TIG.body} foot={{ g: `${id}white`, pal: TIG.white, h: 22 }} />
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={body} g={`${id}body`} pal={TIG.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          <path d={oval(0, -132, 62, 66, 12)} fill={`url(#${id}white)`} />
          {side.map((sd) => (
            <g key={sd}>
              <Stripe d={`M ${sd * 128} -196 Q ${sd * 104} -186 ${sd * 86} -166`} c={TS} w={14} />
              <Stripe d={`M ${sd * 128} -150 Q ${sd * 108} -144 ${sd * 92} -126`} c={TS} w={14} />
              <Stripe d={`M ${sd * 122} -106 Q ${sd * 106} -100 ${sd * 96} -86`} c={TS} w={12} />
            </g>
          ))}
        </g>
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway + p.act * 4 * Math.sin(p.f * 0.4)} 0 -220)`}>
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`rotate(${sd * p.act * 8 * Math.sin(p.f * 0.6)} ${sd * 118} -430)`}>
            <path d={oval(sd * 120, -448, 46, 42, 12)} fill={`url(#${id}body)`} stroke={TIG.body.line} strokeWidth={5} />
            <path d={oval(sd * 120, -446, 26, 24, 10)} fill={`url(#${id}white)`} />
          </g>
        ))}
        <Jelly d={head} g={`${id}body`} pal={TIG.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}hc)`}>
          <Stripe d="M 0 -476 L 0 -440" c={TS} w={13} />
          <Stripe d="M -36 -470 L -28 -440" c={TS} w={11} />
          <Stripe d="M 36 -470 L 28 -440" c={TS} w={11} />
          {side.map((sd) => (
            <g key={`s${sd}`}>
              <Stripe d={`M ${sd * 166} -372 L ${sd * 128} -362`} c={TS} w={12} />
              <Stripe d={`M ${sd * 166} -334 L ${sd * 124} -332`} c={TS} w={12} />
            </g>
          ))}
          <path d={oval(0, -276, 128, 66, 14, 0.06)} fill={`url(#${id}white)`} />
        </g>
        <Gloss x={-86} y={-420} rx={40} ry={18} soft={`${id}-soft`} />
        <Eyes x={0} y={-366} dx={62} pose={p} lidColor={TIG.body.base} line={TIG.body.line} />
        <Cheeks x={0} y={-306} dx={114} soft={`${id}-soft`} />
        <path d="M -16 -310 Q 0 -316 16 -310 Q 9 -296 0 -292 Q -9 -296 -16 -310 Z" fill="#F07A96" stroke="#C4507A" strokeWidth={3} />
        {p.talk > 0.06 ? (
          <Mouth x={0} y={-284} w={40 + p.act * 12} open={p.talk} />
        ) : (
          <path d="M -26 -284 Q -13 -268 0 -284 Q 13 -268 26 -284" stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />
        )}
        {side.map((sd) =>
          [-1, 1].map((j) => (
            <path key={`w${sd}${j}`} d={`M ${sd * 70} ${-288 + j * 10} L ${sd * 132} ${-292 + j * 18}`} stroke={INK} strokeWidth={3.5} strokeLinecap="round" opacity={0.45} />
          )),
        )}
      </g>
    </g>
  );
};

// —— URSUL ——
const BEAR: Record<string, Pal> = {
  body: { hi: "#CC976A", base: "#9C6238", lo: "#6E3E1C", line: "#46260E" },
  muzzle: { hi: "#FBE7CC", base: "#EBCB9F", lo: "#CDA06A", line: "#9A6E3A" },
};
export const Bear: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.36);
  return (
    <g>
      <Defs id={id} pal={BEAR} />
      <path d={cloud(122, -160, 24, 22, 4, 0.25)} fill={`url(#${id}body)`} stroke={BEAR.body.line} strokeWidth={5} />
      <Leg x={-88} top={-118} w={52} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={BEAR.body} foot={{ g: `${id}muzzle`, pal: BEAR.muzzle, h: 18 }} />
      <Leg x={88} top={-118} w={52} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={BEAR.body} foot={{ g: `${id}muzzle`, pal: BEAR.muzzle, h: 18 }} />
      <Leg x={-50} top={-102} w={60} lift={g.a} g={`${id}body`} pal={BEAR.body} foot={{ g: `${id}muzzle`, pal: BEAR.muzzle, h: 20 }} />
      <Leg x={50} top={-102} w={60} lift={g.b} g={`${id}body`} pal={BEAR.body} foot={{ g: `${id}muzzle`, pal: BEAR.muzzle, h: 20 }} />
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={oval(0, -152, 134, 104, 14, 0.08)} g={`${id}body`} pal={BEAR.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <path d={oval(0, -136, 70, 70, 12)} fill={`url(#${id}muzzle)`} opacity={0.85} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway + p.act * 5 * Math.sin(p.f * 0.45)} 0 -220)`}>
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`rotate(${sd * p.act * 10 * Math.sin(p.f * 0.6)} ${sd * 118} -430)`}>
            <path d={oval(sd * 122, -452, 48, 46, 12)} fill={`url(#${id}body)`} stroke={BEAR.body.line} strokeWidth={5} />
            <path d={oval(sd * 122, -448, 28, 26, 10)} fill={`url(#${id}muzzle)`} />
          </g>
        ))}
        <Jelly d={oval(0, -336, 156, 140, 16, 0.08, 0.06)} g={`${id}body`} pal={BEAR.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <Gloss x={-84} y={-424} rx={40} ry={18} soft={`${id}-soft`} />
        <Eyes x={0} y={-370} dx={58} pose={p} lidColor={BEAR.body.base} line={BEAR.body.line} />
        <Cheeks x={0} y={-306} dx={112} soft={`${id}-soft`} />
        <path d={oval(0, -280, 90, 64, 14, 0.08)} fill={`url(#${id}muzzle)`} stroke={BEAR.muzzle.line} strokeWidth={4} />
        <ellipse cx={-38} cy={-310} rx={18} ry={7} fill="#fff" opacity={0.45} />
        <path d={oval(0, -308, 30, 20, 12, 0.1)} fill="#2E1A12" />
        <ellipse cx={-9} cy={-314} rx={8} ry={4} fill="#fff" opacity={0.75} />
        {p.talk <= 0.06 ? <path d="M 0 -290 L 0 -272" stroke={INK} strokeWidth={6} strokeLinecap="round" /> : null}
        <Mouth x={0} y={p.talk > 0.06 ? -272 : -268} w={46 + p.act * 8} open={p.talk} />
      </g>
    </g>
  );
};

// —— HIPOPOTAMUL ——
const HIP: Record<string, Pal> = {
  body: { hi: "#E8DDF5", base: "#B9A6D8", lo: "#8C76B2", line: "#5C4880" },
  muzzle: { hi: "#F6F0FC", base: "#DACCEF", lo: "#B7A1D6", line: "#7A63A4" },
  inner: { hi: "#FFD3DE", base: "#FFA6BC", lo: "#E57A98", line: "#B24E6E" },
  tooth: { hi: "#FFFFFF", base: "#FFFFFF", lo: "#EDE6DA", line: "#A89C88" },
};
export const Hippo: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.36);
  const wig = 6 * Math.sin(p.f * 0.2) + p.act * 14 * Math.sin(p.f * 0.8);
  const nails = (x: number, lift: number, w: number) =>
    [-1, 1].map((j) => <ellipse key={`${x}${j}`} cx={x + j * w * 0.2} cy={-15 - lift} rx={w * 0.13} ry={7} fill={`url(#${id}tooth)`} stroke={HIP.tooth.line} strokeWidth={2.5} />);
  return (
    <g>
      <Defs id={id} pal={HIP} />
      <path d="M 132 -150 Q 168 -146 170 -120" stroke={HIP.body.line} strokeWidth={12} fill="none" strokeLinecap="round" />
      <Leg x={-98} top={-112} w={58} bottom={-10} shade={0.13} lift={g.b} g={`${id}body`} pal={HIP.body} />
      <Leg x={98} top={-112} w={58} bottom={-10} shade={0.13} lift={g.a} g={`${id}body`} pal={HIP.body} />
      <Leg x={-54} top={-96} w={66} lift={g.a} g={`${id}body`} pal={HIP.body} />
      <Leg x={54} top={-96} w={66} lift={g.b} g={`${id}body`} pal={HIP.body} />
      {nails(-54, g.a, 66)}
      {nails(54, g.b, 66)}
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={oval(0, -152, 152, 106, 14, 0.08)} g={`${id}body`} pal={HIP.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <path d={oval(0, -132, 80, 62, 12)} fill={`url(#${id}muzzle)`} opacity={0.75} />
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway} 0 -220)`}>
        {side.map((sd) => (
          <g key={`e${sd}`} transform={`rotate(${sd * wig} ${sd * 96} -464)`}>
            <path d={oval(sd * 100, -480, 32, 28, 12)} fill={`url(#${id}body)`} stroke={HIP.body.line} strokeWidth={5} />
            <path d={oval(sd * 100, -478, 17, 15, 10)} fill={`url(#${id}inner)`} />
          </g>
        ))}
        <Jelly d={oval(0, -392, 134, 108, 16, 0.06)} g={`${id}body`} pal={HIP.body} cid={`${id}hj`} soft={`${id}-soft`} />
        <Gloss x={-70} y={-448} rx={34} ry={15} soft={`${id}-soft`} />
        <Eyes x={0} y={-404} dx={56} s={0.95} pose={p} lidColor={HIP.body.base} line={HIP.body.line} />
        <Jelly d={oval(0, -270, 166, 102, 16, 0.1, 0.1)} g={`${id}muzzle`} pal={HIP.muzzle} cid={`${id}mj`} soft={`${id}-soft`} shade={0.3} />
        <ellipse cx={-70} cy={-318} rx={30} ry={10} fill="#fff" opacity={0.5} />
        {side.map((sd) => (
          <ellipse key={`n${sd}`} cx={sd * 46} cy={-322} rx={13} ry={9} fill={HIP.muzzle.line} opacity={0.85} transform={`rotate(${sd * 14} ${sd * 46} -322)`} />
        ))}
        <Cheeks x={0} y={-282} dx={128} soft={`${id}-soft`} />
        {p.talk > 0.06 ? (
          <Mouth x={0} y={-262} w={96} open={p.talk} />
        ) : (
          <g>
            <path d="M -96 -256 Q 0 -206 96 -256" stroke={INK} strokeWidth={9} fill="none" strokeLinecap="round" />
            {side.map((sd) => (
              <path key={`t${sd}`} d={`M ${sd * 52} -236 L ${sd * 52} -252 Q ${sd * 62} -258 ${sd * 72} -250 L ${sd * 70} -240 Z`} fill={`url(#${id}tooth)`} stroke={HIP.tooth.line} strokeWidth={2.5} strokeLinejoin="round" />
            ))}
          </g>
        )}
      </g>
    </g>
  );
};

// —— PANDA ——
const PAN: Record<string, Pal> = {
  white: { hi: "#FFFFFF", base: "#F6F4F1", lo: "#D8D1CB", line: "#7F7670" },
  black: { hi: "#605966", base: "#3A343F", lo: "#221D27", line: "#141018" },
};
export const Panda: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.36);
  const body = oval(0, -150, 132, 104, 14, 0.08);
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(PAN).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <path d={cloud(124, -150, 22, 20, 4, 0.25)} fill={`url(#${id}white)`} stroke={PAN.white.line} strokeWidth={5} />
      <Leg x={-86} top={-116} w={50} bottom={-10} shade={0.1} lift={g.b} g={`${id}black`} pal={PAN.black} />
      <Leg x={86} top={-116} w={50} bottom={-10} shade={0.1} lift={g.a} g={`${id}black`} pal={PAN.black} />
      <Leg x={-48} top={-100} w={58} lift={g.a} g={`${id}black`} pal={PAN.black} />
      <Leg x={48} top={-100} w={58} lift={g.b} g={`${id}black`} pal={PAN.black} />
      <g transform={`translate(0 ${-g.bob})`}>
        <Jelly d={body} g={`${id}white`} pal={PAN.white} cid={`${id}bj`} soft={`${id}-soft`} shade={0.3} />
        <g clipPath={`url(#${id}bc)`}>
          <path d={oval(0, -250, 176, 66, 14)} fill={`url(#${id}black)`} />
          {side.map((sd) => <path key={sd} d={oval(sd * 104, -120, 52, 80, 12)} fill={`url(#${id}black)`} />)}
        </g>
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway + p.act * 4 * Math.sin(p.f * 0.45)} 0 -220)`}>
        {side.map((sd) => (
          <path key={`e${sd}`} d={oval(sd * 122, -454, 50, 46, 12)} fill={`url(#${id}black)`} stroke={PAN.black.line} strokeWidth={5} transform={`rotate(${sd * p.act * 8 * Math.sin(p.f * 0.6)} ${sd * 118} -430)`} />
        ))}
        <Jelly d={oval(0, -338, 158, 140, 16, 0.08, 0.06)} g={`${id}white`} pal={PAN.white} cid={`${id}hj`} soft={`${id}-soft`} shade={0.3} />
        {side.map((sd) => (
          <path key={`p${sd}`} d={oval(sd * 62, -358, 48, 62, 12)} fill={`url(#${id}black)`} transform={`rotate(${sd * -28} ${sd * 62} -358)`} />
        ))}
        <Gloss x={-90} y={-428} rx={36} ry={16} soft={`${id}-soft`} />
        <Eyes x={0} y={-362} dx={62} s={0.92} pose={p} lidColor={PAN.black.base} line={PAN.black.line} />
        <Cheeks x={0} y={-300} dx={116} soft={`${id}-soft`} />
        <path d={oval(0, -304, 26, 17, 12, 0.1)} fill={`url(#${id}black)`} />
        <ellipse cx={-8} cy={-309} rx={7} ry={3.5} fill="#fff" opacity={0.7} />
        <Mouth x={0} y={-278} w={36} open={p.talk} />
      </g>
    </g>
  );
};

// —— CROCODILUL ——
// capul din trei sferturi, cu botul lung spre stânga (așa îl recunoaște un copil din prima, nu ca pe o broască):
// ochii pe două umflături în creștet, nările pe vârful botului, zâmbetul lung cu dinți în zigzag, colții de jos care
// trec peste buză, fălcile care clămpăne pe „Hap, hap!”, solzi mai închiși pe spate și creasta pe coadă
const CROC: Record<string, Pal> = {
  body: { hi: "#A2D684", base: "#58A552", lo: "#3B8040", line: "#225A26" },
  scale: { hi: "#6FB262", base: "#468F45", lo: "#2F6E33", line: "#225A26" },
  belly: { hi: "#FBFBE2", base: "#EDEFBC", lo: "#CDD392", line: "#94A055" },
  inner: { hi: "#E9708E", base: "#C2425F", lo: "#8E2440", line: "#6E1830" },
  tooth: { hi: "#FFFFFF", base: "#FFFFFF", lo: "#EEEADF", line: "#A8A08C" },
};
// un punct rotit în jurul unui centru, în grade (ca rotate() din SVG)
const turn = (pt: V2, c: V2, deg: number): V2 => {
  const a = (deg * Math.PI) / 180;
  const dx = pt[0] - c[0];
  const dy = pt[1] - c[1];
  return [c[0] + dx * Math.cos(a) - dy * Math.sin(a), c[1] + dx * Math.sin(a) + dy * Math.cos(a)];
};
const poly = (pts: V2[]) => `M ${pts.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join(" L ")} Z`;
export const Crocodile: React.FC<Pose> = (p) => {
  const id = p.id;
  const g = gait(p, 0.45);
  const open = clamp(p.talk * 1.3, 0, 1);
  const H: V2 = [96, -252]; // balamaua fălcilor, la obraz
  const upA = open * 7; // botul se ridică puțin
  const loA = -open * 14; // falca de jos coboară
  const body = oval(0, -124, 148, 90, 14, 0.08);
  // buza de sus: din vârful botului spre obraz, unde urcă în zâmbet
  const lip = bez([[-262, -222], [-120, -208], [10, -206], [92, -244]], 12);
  const head = blob([...lip, [128, -264], [160, -304], [152, -352], [104, -378], [42, -384], [-18, -368], [-78, -334], [-148, -314], [-194, -316], [-214, -338], [-240, -344], [-264, -328], [-280, -292], [-276, -250]]);
  const jawTop = bez([[-256, -220], [-120, -206], [10, -204], [84, -222]], 10);
  const jaw = blob([...jawTop, [114, -222], [128, -190], [104, -160], [36, -152], [-62, -156], [-160, -168], [-232, -182], [-264, -204]]);
  const lipR = lip.map((q) => turn(q, H, upA));
  const jawR = jawTop.map((q) => turn(q, H, loA));
  const mouth = poly([...lipR, H, ...jawR.slice().reverse()]);
  const tc = turn([-96, -214], H, loA);
  const tooth = (k: string, x: number, y: number, dir: number, sz: number, w = 10) => (
    <path key={k} d={`M ${x - w} ${y} Q ${x - w * 0.3} ${y + dir * sz * 0.5} ${x} ${y + dir * sz} Q ${x + w * 0.3} ${y + dir * sz * 0.5} ${x + w} ${y} Z`} fill={`url(#${id}tooth)`} stroke={CROC.tooth.line} strokeWidth={2.5} strokeLinejoin="round" />
  );
  return (
    <g>
      <defs>
        <SoftDefs id={id} />
        {Object.entries(CROC).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
        <clipPath id={`${id}hc`}><path d={head} /></clipPath>
        <clipPath id={`${id}jc`}><path d={jaw} /></clipPath>
        <clipPath id={`${id}mc`}><path d={mouth} /></clipPath>
      </defs>
      <g transform={`rotate(${8 * Math.sin(p.f * 0.12) + p.act * 8 * Math.sin(p.f * 0.7)} 110 -110)`}>
        <path d={tube(bez([[100, -120], [190, -120], [236, -80], [262, -150]], 8), 62, 18)} fill={`url(#${id}body)`} stroke={CROC.body.line} strokeWidth={5} strokeLinejoin="round" />
        {[[172, -146], [206, -134], [236, -136], [256, -156]].map(([x, y]) => (
          <path key={x} d={`M ${x - 12} ${y + 8} Q ${x} ${y - 18} ${x + 12} ${y + 8} Z`} fill={`url(#${id}scale)`} stroke={CROC.body.line} strokeWidth={4} strokeLinejoin="round" />
        ))}
      </g>
      {[[-118, -96, 44, g.b, -8], [118, -96, 44, g.a, -8], [-66, -80, 50, g.a, 0], [66, -80, 50, g.b, 0]].map(([x, top, w, lift, bottom], i) => (
        <g key={i}>
          <Leg x={x} top={top} w={w} bottom={bottom} shade={bottom ? 0.13 : 0} lift={lift} g={`${id}body`} pal={CROC.body} />
          {[-1, 0, 1].map((j) => (
            <ellipse key={j} cx={x + j * w * 0.3} cy={bottom - 4 - lift} rx={7} ry={6} fill={`url(#${id}belly)`} stroke={CROC.belly.line} strokeWidth={2} />
          ))}
        </g>
      ))}
      <g transform={`translate(0 ${-g.bob})`}>
        {[-104, -62, -20, 20, 62, 104].map((x) => (
          <path key={x} d={oval(x, -206 + Math.abs(x) * 0.12, 18, 22, 10)} fill={`url(#${id}scale)`} stroke={CROC.body.line} strokeWidth={4} />
        ))}
        <Jelly d={body} g={`${id}body`} pal={CROC.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          <path d={oval(0, -96, 92, 58, 12)} fill={`url(#${id}belly)`} />
          {[-108, -92, -76].map((y) => <path key={y} d={`M -60 ${y} Q 0 ${y + 10} 60 ${y}`} stroke={CROC.belly.line} strokeWidth={3} fill="none" opacity={0.5} />)}
          {[[-112, -170], [-90, -196], [112, -170], [90, -196]].map(([x, y]) => <path key={`${x}${y}`} d={oval(x, y, 14, 10, 10)} fill={`url(#${id}scale)`} />)}
        </g>
      </g>
      <g transform={`translate(0 ${-g.bob * 1.2}) rotate(${g.sway} 0 -200)`}>
        {/* gura deschisă: cerul gurii închis la culoare și limba (se văd doar între fălci) */}
        {open > 0.04 ? (
          <g>
            <path d={mouth} fill={`url(#${id}inner)`} stroke={CROC.inner.line} strokeWidth={3} strokeLinejoin="round" />
            <g clipPath={`url(#${id}mc)`}>
              <ellipse cx={tc[0]} cy={tc[1] - 4} rx={96} ry={12 + 10 * open} fill="#FF8FA8" transform={`rotate(${loA} ${tc[0]} ${tc[1]})`} />
            </g>
          </g>
        ) : null}
        {/* falca de jos, cu bărbia deschisă la culoare și dinții de jos */}
        <g transform={`rotate(${loA} ${H[0]} ${H[1]})`}>
          <Jelly d={jaw} g={`${id}body`} pal={CROC.body} cid={`${id}lj`} soft={`${id}-soft`} shade={0.3} />
          <g clipPath={`url(#${id}jc)`}>
            <ellipse cx={-80} cy={-160} rx={200} ry={20} fill={`url(#${id}belly)`} transform="rotate(6.8 -80 -160)" />
          </g>
          {jawTop.slice(1, -1).map(([x, y], i) => (i % 2 ? tooth(`l${i}`, x, y + 6, -1, 20, 8) : null))}
        </g>
        {/* capul: dinții de sus ies de sub buză, apoi botul, solzii, umflăturile cu ochii, nările */}
        <g transform={`rotate(${upA} ${H[0]} ${H[1]})`}>
          {lip.slice(1, -2).map(([x, y], i) => tooth(`u${i}`, x, y - 6, 1, i % 2 ? 24 : 31, i % 2 ? 10 : 12))}
          <Jelly d={head} g={`${id}body`} pal={CROC.body} cid={`${id}hj`} soft={`${id}-soft`} />
          <g clipPath={`url(#${id}hc)`}>
            {[[-72, -322], [-120, -306], [-166, -300], [120, -332], [136, -296]].map(([x, y]) => (
              <path key={`${x}${y}`} d={oval(x, y, 15, 10, 10)} fill={`url(#${id}scale)`} opacity={0.9} />
            ))}
            {[[-60, -262], [-110, -250], [-160, -246], [-200, -262], [30, -260], [64, -282]].map(([x, y]) => (
              <circle key={`${x}${y}`} cx={x} cy={y} r={4} fill={CROC.scale.lo} opacity={0.55} />
            ))}
          </g>
          <Gloss x={-132} y={-288} rx={44} ry={10} rot={-6} soft={`${id}-soft`} dot={false} />
          {[-246, -222].map((x, i) => (
            <ellipse key={`n${x}`} cx={x} cy={-330 + i * -3} rx={7 - i} ry={4.5} fill={CROC.body.line} transform={`rotate(-12 ${x} -330)`} />
          ))}
          <ellipse cx={112} cy={-276} rx={22} ry={13} fill="#FFC2CF" opacity={0.6} filter={`url(#${id}-soft)`} />
          {[[-4, -398, 46, 44], [84, -402, 50, 46]].map(([x, y, rx, ry]) => (
            <Jelly key={`b${x}`} d={oval(x, y, rx, ry, 12)} g={`${id}body`} pal={CROC.body} cid={`${id}eb${x}`} soft={`${id}-soft`} shade={0.3} />
          ))}
          <Eyes x={40} y={-400} dx={44} s={0.84} pose={p} lidColor={CROC.body.base} line={CROC.body.line} />
        </g>
        {/* colții de jos din față trec peste buza de sus, ca la orice crocodil */}
        <g transform={`rotate(${loA} ${H[0]} ${H[1]})`}>
          {[jawTop[1], jawTop[4]].map(([x, y], i) => tooth(`f${i}`, x, y + 4, -1, 32, 12))}
        </g>
      </g>
    </g>
  );
};

export const JUNGLE: Record<string, React.FC<Pose>> = {
  lion: Lion,
  elephant: Elephant,
  giraffe: Giraffe,
  zebra: Zebra,
  monkey: Monkey,
  tiger: Tiger,
  bear: Bear,
  hippo: Hippo,
  panda: Panda,
  crocodile: Crocodile,
};
