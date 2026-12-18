import React from "react";
import { Cheeks, Defs, Eyes, Gloss, Jelly, Leg, Mouth, Pal, Pose, V2, bez, blob, gait, oval, tube } from "./kit";

// Fructele livezii, desenate de noi în rețeta lui Blup: jeleu lucios, ochii mari ai lui Blup, obrăjori și picioare
// mici de jeleu cu care vin pe cărare. Forma și culoarea spun ce fruct e (mărul cu codiță și frunză, banana curbată,
// portocala cu porii ei, căpșuna cu semințe, ciorchinele de struguri, felia de pepene, ananasul cu coroana lui, para,
// perechea de cireșe, lămâia cu vârfurile ei), așa că fața rămâne simplă și aceeași la toți.

// —— ajutoare comune (le folosesc și legumele) ——

// perechea de picioare: se ridică pe rând când merge; corpul le acoperă capătul de sus
export const Feet: React.FC<{ p: Pose; x: number; top: number; w?: number; g: string; pal: Pal; cx?: number }> = ({ p, x, top, w = 44, g, pal, cx = 0 }) => {
  const k = gait(p, 0.42);
  return (
    <g>
      <Leg x={cx - x} top={top} w={w} lift={k.a} g={g} pal={pal} />
      <Leg x={cx + x} top={top} w={w} lift={k.b} g={g} pal={pal} />
    </g>
  );
};

// corpul se leagănă și sare puțin la fiecare pas
export const bodyT = (p: Pose, pivot = -200) => {
  const k = gait(p, 0.42);
  return `translate(0 ${(-k.bob).toFixed(2)}) rotate(${(k.sway + 1.2 * Math.sin(p.f * 0.05 + p.seed)).toFixed(2)} 0 ${pivot})`;
};

// fața lui Blup: ochi, obrăjori, zâmbet
export const Face: React.FC<{ p: Pose; x: number; y: number; dx: number; s?: number; pal: Pal; my?: number; mw?: number; cy?: number; cdx?: number; cr?: number; id: string }> = ({ p, x, y, dx, s = 1, pal, my, mw = 44, cy, cdx, cr = 20, id }) => (
  <g>
    <Eyes x={x} y={y} dx={dx} s={s} pose={p} lidColor={pal.base} line={pal.line} />
    <Cheeks x={x} y={cy ?? y + 52 * s} dx={cdx ?? dx * 1.7} soft={`${id}-soft`} r={cr} />
    <Mouth x={x} y={my ?? y + 64 * s} w={mw} open={p.talk} />
  </g>
);

// o frunză (vârful spre `rot` grade), cu nervura din mijloc
export const LeafShape: React.FC<{ x: number; y: number; len: number; wid: number; rot: number; g: string; line: string }> = ({ x, y, len, wid, rot, g, line }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot})`}>
    <path d={`M 0 0 C ${len * 0.25} ${-wid} ${len * 0.75} ${-wid * 0.9} ${len} 0 C ${len * 0.75} ${wid * 0.9} ${len * 0.25} ${wid} 0 0 Z`} fill={`url(#${g})`} stroke={line} strokeWidth={4} strokeLinejoin="round" />
    <path d={`M 6 0 Q ${len * 0.5} ${-wid * 0.12} ${len * 0.86} 0`} stroke={line} strokeWidth={3} fill="none" opacity={0.55} strokeLinecap="round" />
  </g>
);

// un tub cu grosime variabilă (banana, morcovul, castravetele): wf(t) dă lățimea de-a lungul curbei
export const tubeW = (c: V2[], wf: (t: number) => number): string => {
  const L: V2[] = [];
  const R: V2[] = [];
  c.forEach((pt, i) => {
    const a = c[Math.max(0, i - 1)];
    const b = c[Math.min(c.length - 1, i + 1)];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const nx = -(b[1] - a[1]) / len;
    const ny = (b[0] - a[0]) / len;
    const w = wf(i / (c.length - 1)) / 2;
    L.push([pt[0] + nx * w, pt[1] + ny * w]);
    R.push([pt[0] - nx * w, pt[1] - ny * w]);
  });
  return blob([...L, ...R.reverse()]);
};

// puncte pseudo-aleatoare, aceleași la fiecare cadru
export const rnd = (n: number) => (((Math.sin(n * 12.9898) * 43758.5453) % 1) + 1) % 1;

const GREEN: Pal = { hi: "#C6F09A", base: "#7CCB4E", lo: "#4E9A34", line: "#2E6A1E" };
const BROWN: Pal = { hi: "#C8946A", base: "#9A6438", lo: "#6E4220", line: "#4A2A10" };

// —— MĂRUL ——
const APPLE: Record<string, Pal> = {
  body: { hi: "#FFA2A2", base: "#FF5A5F", lo: "#D92B3F", line: "#8E1428" },
  foot: { hi: "#FF8A8A", base: "#E0414F", lo: "#B42236", line: "#8E1428" },
  leaf: GREEN,
  stem: BROWN,
};
const appleD = (() => {
  const pts: V2[] = [];
  const n = 36;
  for (let i = 0; i < n; i++) {
    const a = -Math.PI / 2 + (i / n) * Math.PI * 2;
    const dt = Math.atan2(Math.sin(a + Math.PI / 2), Math.cos(a + Math.PI / 2));
    const db = Math.atan2(Math.sin(a - Math.PI / 2), Math.cos(a - Math.PI / 2));
    const x = 206 * Math.cos(a) * (1 + 0.05 * Math.sin(a));
    const y = -258 + 192 * Math.sin(a) + 62 * Math.exp(-((dt / 0.26) ** 2)) - 14 * Math.exp(-((db / 0.3) ** 2));
    pts.push([x, y]);
  }
  return blob(pts);
})();
export const Apple: React.FC<Pose> = (p) => {
  const id = p.id;
  return (
    <g>
      <Defs id={id} pal={APPLE} />
      <Feet p={p} x={70} top={-110} g={`${id}foot`} pal={APPLE.foot} />
      <g transform={bodyT(p)}>
        <path d={tube(bez([[0, -400], [0, -430], [6, -456], [18, -480]], 8), 20, 14)} fill={`url(#${id}stem)`} stroke={APPLE.stem.line} strokeWidth={4} strokeLinejoin="round" />
        <LeafShape x={12} y={-440} len={120} wid={44} rot={-28} g={`${id}leaf`} line={APPLE.leaf.line} />
        <Jelly d={appleD} g={`${id}body`} pal={APPLE.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <Gloss x={-112} y={-356} rx={44} ry={18} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-270} dx={60} pal={APPLE.body} id={id} />
      </g>
    </g>
  );
};

// —— BANANA ——
const BAN: Record<string, Pal> = {
  body: { hi: "#FFF6B0", base: "#FFE04A", lo: "#F0B81C", line: "#A07800" },
  foot: { hi: "#FFF0A0", base: "#F2CC30", lo: "#D2A010", line: "#A07800" },
  tip: BROWN,
};
const banC = bez([[16, -84], [-96, -226], [-74, -430], [66, -520]], 26);
const banW = (t: number) => 36 + 196 * Math.pow(Math.sin(Math.PI * Math.min(1, t * 1.04)), 0.7);
const banD = tubeW(banC, banW);
export const Banana: React.FC<Pose> = (p) => {
  const id = p.id;
  const [ex, ey] = banC[11];
  const n = banC.length - 1;
  const dir: V2 = [banC[n][0] - banC[n - 1][0], banC[n][1] - banC[n - 1][1]];
  const dl = Math.hypot(dir[0], dir[1]);
  const top: V2 = [banC[n][0] + (dir[0] / dl) * 40, banC[n][1] + (dir[1] / dl) * 40];
  return (
    <g>
      <Defs id={id} pal={BAN} />
      <defs>
        <clipPath id={`${id}bc`}><path d={banD} /></clipPath>
      </defs>
      <Feet p={p} x={46} top={-130} cx={-6} g={`${id}foot`} pal={BAN.foot} />
      <g transform={bodyT(p, -260)}>
        <path d={tube([banC[n - 1], banC[n], top], 30, 24)} fill={`url(#${id}tip)`} stroke={BAN.tip.line} strokeWidth={4} strokeLinejoin="round" />
        <Jelly d={banD} g={`${id}body`} pal={BAN.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          {[0.3, -0.3].map((k) => (
            <path key={k} d={`M ${banC.map(([x, y], i) => {
              const a = banC[Math.max(0, i - 1)];
              const b = banC[Math.min(n, i + 1)];
              const l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
              const w = banW(i / n) * k;
              return `${(x - ((b[1] - a[1]) / l) * w).toFixed(1)} ${(y + ((b[0] - a[0]) / l) * w).toFixed(1)}`;
            }).join(" L ")}`} stroke={BAN.body.line} strokeWidth={3.5} fill="none" opacity={0.3} />
          ))}
        </g>
        <ellipse cx={banC[0][0]} cy={banC[0][1]} rx={15} ry={11} fill="#6E4A20" />
        <Gloss x={ex - 40} y={ey - 100} rx={18} ry={44} rot={12} soft={`${id}-soft`} />
        <Face p={p} x={ex + 10} y={ey} dx={48} s={0.9} pal={BAN.body} id={id} cr={17} />
      </g>
    </g>
  );
};

// —— PORTOCALA ——
const ORA: Record<string, Pal> = {
  body: { hi: "#FFD28C", base: "#FFA22E", lo: "#F07A10", line: "#A84E06" },
  foot: { hi: "#FFC07A", base: "#F28A22", lo: "#D2680E", line: "#A84E06" },
  leaf: GREEN,
};
export const Orange: React.FC<Pose> = (p) => {
  const id = p.id;
  const body = oval(0, -258, 204, 196, 26, 0.02);
  const pores = Array.from({ length: 46 }, (_, i) => {
    const a = rnd(i + 1) * Math.PI * 2;
    const r = Math.sqrt(rnd(i + 51)) * 180;
    return [Math.cos(a) * r, -258 + Math.sin(a) * r * 0.95] as V2;
  }).filter(([x, y]) => (x / 150) ** 2 + ((y + 240) / 90) ** 2 > 1);
  return (
    <g>
      <Defs id={id} pal={ORA} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <Feet p={p} x={70} top={-110} g={`${id}foot`} pal={ORA.foot} />
      <g transform={bodyT(p)}>
        <Jelly d={body} g={`${id}body`} pal={ORA.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          {pores.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={4.5} fill={ORA.body.lo} opacity={0.4} />)}
        </g>
        {[0, 72, 144, 216, 288].map((a) => (
          <ellipse key={a} cx={0} cy={-466} rx={7} ry={15} fill={ORA.leaf.base} stroke={ORA.leaf.line} strokeWidth={2.5} transform={`rotate(${a} 0 -452)`} />
        ))}
        <circle cx={0} cy={-452} r={7} fill={ORA.leaf.lo} stroke={ORA.leaf.line} strokeWidth={2.5} />
        <LeafShape x={6} y={-456} len={118} wid={42} rot={-22} g={`${id}leaf`} line={ORA.leaf.line} />
        <Gloss x={-110} y={-360} rx={44} ry={18} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-266} dx={60} pal={ORA.body} id={id} />
      </g>
    </g>
  );
};

// —— CĂPȘUNA ——
const STR: Record<string, Pal> = {
  body: { hi: "#FF9EAE", base: "#FF4A66", lo: "#D62648", line: "#8E1430" },
  foot: { hi: "#FF8A9A", base: "#E83A58", lo: "#B81E3E", line: "#8E1430" },
  leaf: GREEN,
  seed: { hi: "#FFF6C0", base: "#FFE27A", lo: "#F2C440", line: "#B08A10" },
};
const strD = blob([
  [-196, -392], [-110, -436], [0, -444], [110, -436], [196, -392], [222, -310], [190, -210], [124, -120], [44, -62], [0, -54],
  [-44, -62], [-124, -120], [-190, -210], [-222, -310],
]);
export const Strawberry: React.FC<Pose> = (p) => {
  const id = p.id;
  const seeds: V2[] = [];
  for (let r = 0; r < 8; r++)
    for (let c = 0; c < 9; c++) {
      const x = -200 + c * 50 + (r % 2 ? 25 : 0);
      const y = -400 + r * 46;
      if ((x / 138) ** 2 + ((y + 262) / 92) ** 2 < 1) continue;
      seeds.push([x, y]);
    }
  return (
    <g>
      <Defs id={id} pal={STR} />
      <defs>
        <clipPath id={`${id}bc`}><path d={strD} /></clipPath>
      </defs>
      <Feet p={p} x={50} top={-130} g={`${id}foot`} pal={STR.foot} />
      <g transform={bodyT(p)}>
        <Jelly d={strD} g={`${id}body`} pal={STR.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          {seeds.map(([x, y], i) => (
            <path key={i} d={`M ${x} ${y - 9} Q ${x + 6} ${y} ${x} ${y + 8} Q ${x - 6} ${y} ${x} ${y - 9} Z`} fill={`url(#${id}seed)`} stroke={STR.seed.line} strokeWidth={1.5} />
          ))}
        </g>
        {[172, 200, -150, -112, -68, -30, 8].map((a, i) => (
          <LeafShape key={a} x={0} y={-432} len={i % 2 ? 104 : 124} wid={28} rot={a} g={`${id}leaf`} line={STR.leaf.line} />
        ))}
        <circle cx={0} cy={-434} r={20} fill={`url(#${id}leaf)`} stroke={STR.leaf.line} strokeWidth={4} />
        <path d={tube(bez([[0, -436], [2, -470], [10, -492], [24, -506]], 8), 20, 14)} fill={`url(#${id}leaf)`} stroke={STR.leaf.line} strokeWidth={4} strokeLinejoin="round" />
        <Gloss x={-120} y={-352} rx={38} ry={16} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-292} dx={58} s={0.96} pal={STR.body} id={id} />
      </g>
    </g>
  );
};

// —— STRUGURII ——
const GRA: Record<string, Pal> = {
  body: { hi: "#D8B6FF", base: "#9A62E0", lo: "#6E36B4", line: "#43207A" },
  back: { hi: "#B48AEA", base: "#7E48C8", lo: "#58289C", line: "#43207A" },
  foot: { hi: "#C29CF2", base: "#8A52D2", lo: "#6430AA", line: "#43207A" },
  leaf: GREEN,
  stem: BROWN,
};
const GRAPES_BACK: [number, number, number][] = [
  [-150, -404, 50], [-52, -436, 52], [52, -436, 52], [150, -404, 50], [-134, -310, 52], [134, -310, 52], [-96, -214, 50], [96, -214, 50],
];
const GRAPES_FRONT: [number, number, number][] = [
  [-104, -392, 56], [0, -410, 58], [104, -392, 56], [-126, -236, 52], [126, -236, 52], [-58, -318, 64], [58, -318, 64],
  [0, -232, 64], [-60, -150, 54], [60, -150, 54], [0, -86, 50],
];
export const Grapes: React.FC<Pose> = (p) => {
  const id = p.id;
  const sw = 3 * Math.sin(p.f * 0.05 + p.seed);
  return (
    <g>
      <Defs id={id} pal={GRA} />
      <Feet p={p} x={46} top={-90} w={40} g={`${id}foot`} pal={GRA.foot} />
      <g transform={bodyT(p, -260)}>
        <path d="M 0 -440 C 2 -470 -6 -500 -22 -526" stroke={GRA.stem.line} strokeWidth={20} fill="none" strokeLinecap="round" />
        <path d="M 0 -440 C 2 -470 -6 -500 -22 -526" stroke={GRA.stem.base} strokeWidth={12} fill="none" strokeLinecap="round" />
        <path d="M -8 -488 C -40 -500 -60 -480 -54 -460 C -48 -444 -30 -450 -36 -466" stroke={GRA.leaf.line} strokeWidth={4} fill="none" strokeLinecap="round" />
        <g transform={`rotate(${sw} 10 -480)`}>
          <path d={blob([[10, -480], [40, -540], [84, -560], [120, -530], [150, -540], [160, -500], [136, -470], [150, -440], [110, -430], [80, -450], [50, -440]])} fill={`url(#${id}leaf)`} stroke={GRA.leaf.line} strokeWidth={4} />
          <path d="M 16 -480 L 120 -520 M 60 -494 L 84 -548 M 86 -502 L 130 -460" stroke={GRA.leaf.line} strokeWidth={3} opacity={0.5} strokeLinecap="round" />
        </g>
        {GRAPES_BACK.map(([x, y, r], i) => (
          <g key={`b${i}`}>
            <circle cx={x} cy={y} r={r} fill={`url(#${id}back)`} stroke={GRA.back.line} strokeWidth={4} />
            <circle cx={x - r * 0.4} cy={y - r * 0.4} r={r * 0.16} fill="#fff" opacity={0.5} />
          </g>
        ))}
        {GRAPES_FRONT.map(([x, y, r], i) => (
          <g key={`f${i}`}>
            <circle cx={x} cy={y} r={r} fill={`url(#${id}body)`} stroke={GRA.back.lo} strokeWidth={3.5} />
            <ellipse cx={x - r * 0.38} cy={y - r * 0.42} rx={r * 0.28} ry={r * 0.16} fill="#fff" opacity={0.6} transform={`rotate(-30 ${x - r * 0.38} ${y - r * 0.42})`} />
          </g>
        ))}
        <Face p={p} x={0} y={-322} dx={58} s={0.96} pal={GRA.body} id={id} my={-250} cy={-262} cdx={112} />
      </g>
    </g>
  );
};

// —— PEPENELE (o felie) ——
const WAT: Record<string, Pal> = {
  flesh: { hi: "#FF9AA2", base: "#FF5A6A", lo: "#E23A52", line: "#2E7A2E" },
  foot: { hi: "#8EDB74", base: "#4EAA42", lo: "#2E8030", line: "#1E5A22" },
};
const WT: V2 = [0, -508];
const WL: V2 = [-222, -118];
const WR: V2 = [222, -118];
const onSide = (a: V2, k: number): V2 => [a[0] + (WT[0] - a[0]) * k, a[1] + (WT[1] - a[1]) * k];
const wedge = (k: number, sag: number) => {
  const l = onSide(WL, k);
  const r = onSide(WR, k);
  return `M ${WT[0]} ${WT[1]} L ${l[0].toFixed(1)} ${l[1].toFixed(1)} Q 0 ${sag} ${r[0].toFixed(1)} ${r[1].toFixed(1)} Z`;
};
export const Watermelon: React.FC<Pose> = (p) => {
  const id = p.id;
  const seeds: V2[] = [[-40, -420], [30, -400], [-80, -350], [0, -360], [80, -340], [-130, -290], [130, -284], [-150, -200], [150, -196]];
  return (
    <g>
      <Defs id={id} pal={WAT} />
      <Feet p={p} x={80} top={-100} g={`${id}foot`} pal={WAT.foot} />
      <g transform={bodyT(p, -200)}>
        <path d={wedge(0, 4)} fill="#3E9A3A" stroke="#1E5A22" strokeWidth={5} strokeLinejoin="round" />
        {[-150, -90, -30, 30, 90, 150].map((x) => <path key={x} d={`M ${x} ${-108 + Math.abs(x) * 0.02} Q ${x + 10} -72 ${x + 4} ${-50 + Math.abs(x) * 0.25}`} stroke="#246A24" strokeWidth={7} fill="none" strokeLinecap="round" opacity={0.7} />)}
        <path d={wedge(0.045, -36)} fill="#E8F8C8" />
        <Jelly d={wedge(0.08, -70)} g={`${id}flesh`} pal={{ ...WAT.flesh, line: "#E8F8C8" }} cid={`${id}fj`} soft={`${id}-soft`} lw={2} shade={0.25} />
        {seeds.map(([x, y], i) => (
          <path key={i} d={`M ${x} ${y - 11} Q ${x + 8} ${y + 2} ${x} ${y + 10} Q ${x - 8} ${y + 2} ${x} ${y - 11} Z`} fill="#3A1E1A" transform={`rotate(${(i % 3) * 14 - 14} ${x} ${y})`} />
        ))}
        <path d={wedge(0, 4)} fill="none" stroke="#1E5A22" strokeWidth={5} strokeLinejoin="round" />
        <Gloss x={-40} y={-440} rx={16} ry={36} rot={20} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-252} dx={50} s={0.9} pal={{ ...WAT.flesh, line: "#B8283E" }} id={id} cr={18} />
      </g>
    </g>
  );
};

// —— ANANASUL ——
const PIN: Record<string, Pal> = {
  body: { hi: "#FFE98E", base: "#FFC83A", lo: "#E89A18", line: "#A0600A" },
  foot: { hi: "#FFD878", base: "#F2B22C", lo: "#D08A12", line: "#A0600A" },
  leaf: { hi: "#B8F0A0", base: "#5CC45A", lo: "#2E9A44", line: "#1E6A2E" },
};
export const Pineapple: React.FC<Pose> = (p) => {
  const id = p.id;
  const body = oval(0, -244, 170, 192, 24, 0.05);
  const sw = 2.5 * Math.sin(p.f * 0.05 + p.seed);
  const blades = [-62, -42, -22, 0, 22, 42, 62];
  return (
    <g>
      <Defs id={id} pal={PIN} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <Feet p={p} x={64} top={-110} g={`${id}foot`} pal={PIN.foot} />
      <g transform={bodyT(p)}>
        <g transform={`rotate(${sw} 0 -420)`}>
          {blades.map((a, i) => {
            const len = 150 - Math.abs(a) * 1.1 + (i % 2 ? 0 : 20);
            return (
              <g key={a} transform={`rotate(${a} 0 -416)`}>
                <path d={`M -22 -410 Q -20 ${-416 - len * 0.6} 0 ${-416 - len} Q 20 ${-416 - len * 0.6} 22 -410 Z`} fill={`url(#${id}leaf)`} stroke={PIN.leaf.line} strokeWidth={4} strokeLinejoin="round" />
              </g>
            );
          })}
        </g>
        <Jelly d={body} g={`${id}body`} pal={PIN.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`} stroke={PIN.body.line} strokeWidth={3.5} opacity={0.38}>
          {Array.from({ length: 9 }, (_, i) => -260 + i * 66).map((x) => (
            <g key={x}>
              <path d={`M ${x} -460 L ${x + 300} -40`} />
              <path d={`M ${x + 300} -460 L ${x} -40`} />
            </g>
          ))}
        </g>
        <g clipPath={`url(#${id}bc)`}>
          {Array.from({ length: 7 }, (_, r) =>
            Array.from({ length: 7 }, (_, c) => {
              const x = -165 + c * 55 + (r % 2 ? 27 : 0);
              const y = -420 + r * 66 + 33;
              if ((x / 130) ** 2 + ((y + 236) / 84) ** 2 < 1) return null;
              return <path key={`${r}${c}`} d={`M ${x - 6} ${y + 4} L ${x} ${y - 6} L ${x + 6} ${y + 4}`} stroke="#B86A10" strokeWidth={3.5} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={0.7} />;
            }),
          )}
        </g>
        <Gloss x={-96} y={-350} rx={36} ry={16} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-252} dx={56} s={0.96} pal={PIN.body} id={id} />
      </g>
    </g>
  );
};

// —— PARA ——
const PEAR: Record<string, Pal> = {
  body: { hi: "#F2FAB0", base: "#CDE25A", lo: "#9CB832", line: "#5E7A12" },
  foot: { hi: "#E2F08E", base: "#B8D040", lo: "#8EA824", line: "#5E7A12" },
  leaf: GREEN,
  stem: BROWN,
};
const pearD = blob([
  [0, -476], [58, -464], [92, -420], [104, -360], [138, -300], [188, -228], [196, -152], [158, -84], [80, -50], [0, -44],
  [-80, -50], [-158, -84], [-196, -152], [-188, -228], [-138, -300], [-104, -360], [-92, -420], [-58, -464],
]);
export const Pear: React.FC<Pose> = (p) => {
  const id = p.id;
  return (
    <g>
      <Defs id={id} pal={PEAR} />
      <defs>
        <clipPath id={`${id}bc`}><path d={pearD} /></clipPath>
      </defs>
      <Feet p={p} x={66} top={-110} g={`${id}foot`} pal={PEAR.foot} />
      <g transform={bodyT(p)}>
        <path d={tube(bez([[0, -462], [2, -496], [10, -520], [22, -538]], 8), 20, 14)} fill={`url(#${id}stem)`} stroke={PEAR.stem.line} strokeWidth={4} strokeLinejoin="round" />
        <LeafShape x={10} y={-500} len={104} wid={38} rot={-30} g={`${id}leaf`} line={PEAR.leaf.line} />
        <Jelly d={pearD} g={`${id}body`} pal={PEAR.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          <ellipse cx={132} cy={-200} rx={70} ry={86} fill="#FF9A6A" opacity={0.28} filter={`url(#${id}-soft)`} />
          {[[-120, -150], [-60, -110], [100, -120], [-40, -380], [40, -300], [140, -250]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={4} fill={PEAR.body.lo} opacity={0.5} />)}
        </g>
        <Gloss x={-50} y={-400} rx={20} ry={36} rot={10} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-222} dx={58} pal={PEAR.body} id={id} />
      </g>
    </g>
  );
};

// —— CIREȘELE (două surori, legate la codiță) ——
const CHE: Record<string, Pal> = {
  body: { hi: "#FF8A9A", base: "#E62E4A", lo: "#B0122E", line: "#6E0A1E" },
  foot: { hi: "#FF7A8A", base: "#D2263E", lo: "#A01028", line: "#6E0A1E" },
  leaf: GREEN,
  stem: { hi: "#C8E08A", base: "#8AAA3A", lo: "#5E7E22", line: "#3E5A12" },
};
export const Cherries: React.FC<Pose> = (p) => {
  const id = p.id;
  const k = gait(p, 0.42);
  const C = [
    { x: -110, y: -168, r: 112, lift: k.a },
    { x: 112, y: -178, r: 106, lift: k.b },
  ];
  const J: V2 = [14, -500];
  return (
    <g>
      <Defs id={id} pal={CHE} />
      {C.map((c, i) => (
        <g key={`f${i}`}>
          <Leg x={c.x - 40} top={c.y + 60} w={34} lift={i ? k.a : k.b} g={`${id}foot`} pal={CHE.foot} />
          <Leg x={c.x + 40} top={c.y + 60} w={34} lift={i ? k.b : k.a} g={`${id}foot`} pal={CHE.foot} />
        </g>
      ))}
      <g transform={`rotate(${(k.sway + 1.5 * Math.sin(p.f * 0.05 + p.seed)).toFixed(2)} ${J[0]} ${J[1]})`}>
        {C.map((c, i) => (
          <g key={`s${i}`}>
            <path d={`M ${c.x + 6} ${c.y - c.r + 14 - c.lift} Q ${c.x * 0.4 + (i ? 30 : -10)} ${-420} ${J[0]} ${J[1]}`} stroke={CHE.stem.line} strokeWidth={16} fill="none" strokeLinecap="round" />
            <path d={`M ${c.x + 6} ${c.y - c.r + 14 - c.lift} Q ${c.x * 0.4 + (i ? 30 : -10)} ${-420} ${J[0]} ${J[1]}`} stroke={CHE.stem.base} strokeWidth={9} fill="none" strokeLinecap="round" />
          </g>
        ))}
        <LeafShape x={J[0]} y={J[1]} len={120} wid={42} rot={-20} g={`${id}leaf`} line={CHE.leaf.line} />
        <LeafShape x={J[0]} y={J[1]} len={92} wid={34} rot={-150} g={`${id}leaf`} line={CHE.leaf.line} />
        <circle cx={J[0]} cy={J[1]} r={10} fill={CHE.stem.lo} stroke={CHE.stem.line} strokeWidth={3} />
      </g>
      {C.map((c, i) => {
        const body = oval(c.x, c.y - c.lift * 0.6, c.r, c.r * 0.96, 20, 0.03);
        const top = c.y - c.lift * 0.6;
        return (
          <g key={`c${i}`}>
            <Jelly d={body} g={`${id}body`} pal={CHE.body} cid={`${id}cj${i}`} soft={`${id}-soft`} />
            <path d={`M ${c.x - 16} ${top - c.r + 18} Q ${c.x + 6} ${top - c.r + 30} ${c.x + 24} ${top - c.r + 16}`} stroke={CHE.body.lo} strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.7} />
            <Gloss x={c.x - c.r * 0.48} y={top - c.r * 0.42} rx={c.r * 0.22} ry={c.r * 0.1} soft={`${id}-soft`} />
            <Face p={{ ...p, seed: p.seed + i * 3 }} x={c.x} y={top - 6} dx={36} s={0.66} pal={CHE.body} id={id} mw={30} cr={13} />
          </g>
        );
      })}
    </g>
  );
};

// —— LĂMÂIA ——
const LEM: Record<string, Pal> = {
  body: { hi: "#FFF8A8", base: "#FFE234", lo: "#F0BE10", line: "#A08000" },
  foot: { hi: "#FFF08A", base: "#F2CE22", lo: "#D2A80C", line: "#A08000" },
  leaf: GREEN,
};
const lemonD = (() => {
  const pts: V2[] = [];
  const n = 36;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const c = Math.cos(a);
    const k = 1 + 0.2 * Math.pow(Math.abs(c), 14);
    pts.push([c * 212 * k, -226 + Math.sin(a) * 162 * (1 - 0.08 * Math.pow(Math.abs(c), 4))]);
  }
  return blob(pts);
})();
export const Lemon: React.FC<Pose> = (p) => {
  const id = p.id;
  const pores = Array.from({ length: 40 }, (_, i) => [(rnd(i + 3) - 0.5) * 380, -226 + (rnd(i + 77) - 0.5) * 260] as V2).filter(
    ([x, y]) => (x / 190) ** 2 + ((y + 226) / 140) ** 2 < 1 && (x / 140) ** 2 + ((y + 200) / 90) ** 2 > 1,
  );
  return (
    <g>
      <Defs id={id} pal={LEM} />
      <defs>
        <clipPath id={`${id}bc`}><path d={lemonD} /></clipPath>
      </defs>
      <Feet p={p} x={74} top={-110} g={`${id}foot`} pal={LEM.foot} />
      <g transform={bodyT(p)}>
        <g transform="rotate(-8 0 -226)">
          <LeafShape x={40} y={-380} len={112} wid={40} rot={-34} g={`${id}leaf`} line={LEM.leaf.line} />
          <path d="M 30 -382 Q 34 -400 44 -410" stroke="#6E4A20" strokeWidth={10} strokeLinecap="round" fill="none" />
          <Jelly d={lemonD} g={`${id}body`} pal={LEM.body} cid={`${id}bj`} soft={`${id}-soft`} />
          <g clipPath={`url(#${id}bc)`}>
            {pores.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={4} fill={LEM.body.lo} opacity={0.45} />)}
          </g>
          <Gloss x={-100} y={-310} rx={44} ry={16} soft={`${id}-soft`} />
        </g>
        <Face p={p} x={-6} y={-226} dx={58} pal={LEM.body} id={id} />
      </g>
    </g>
  );
};

export const FRUITS: Record<string, React.FC<Pose>> = {
  apple: Apple,
  banana: Banana,
  orange: Orange,
  strawberry: Strawberry,
  grapes: Grapes,
  watermelon: Watermelon,
  pineapple: Pineapple,
  pear: Pear,
  cherries: Cherries,
  lemon: Lemon,
};
