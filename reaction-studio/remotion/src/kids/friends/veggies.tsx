import React from "react";
import { Cheeks, Defs, Eyes, Gloss, Jelly, Leg, Mouth, Pal, Pose, V2, bez, blob, gait, oval, tube } from "./kit";
import { Face, Feet, LeafShape, bodyT, rnd } from "./fruits";

// Legumele din grădină, desenate de noi în aceeași rețetă ca fructele (jeleu lucios, ochii lui Blup, obrăjori,
// picioare mici). Fiecare se recunoaște după formă și culoare: morcovul cu frunzele lui, roșia cu steluța verde,
// broccoli ca un copăcel, știuletele cu boabe și pănuși, cartoful cu ochiuri, castravetele cu negi și floare galbenă,
// ardeiul gras galben cu lobi, vânăta cu căciulă verde, dovleacul cu felii și vrej, păstaia deschisă cu trei mazăre.
// Nu seamănă cu personaje din seriale (roșia și castravetele au frunze, picioare și ochii lui Blup, nu doar o gură mare).

const GREEN: Pal = { hi: "#C6F09A", base: "#7CCB4E", lo: "#4E9A34", line: "#2E6A1E" };
const STEM: Pal = { hi: "#B8D88A", base: "#7E9E46", lo: "#5A7A2A", line: "#3A5212" };

// —— MORCOVUL ——
const CAR: Record<string, Pal> = {
  body: { hi: "#FFC47A", base: "#FF8A2A", lo: "#E8661A", line: "#A2440A" },
  foot: { hi: "#FFB070", base: "#F27A26", lo: "#D05E14", line: "#A2440A" },
  leaf: GREEN,
};
const carD = blob([
  [0, -470], [96, -460], [150, -414], [158, -344], [138, -262], [108, -182], [72, -110], [34, -78], [0, -72],
  [-34, -78], [-72, -110], [-108, -182], [-138, -262], [-158, -344], [-150, -414], [-96, -460],
]);
export const Carrot: React.FC<Pose> = (p) => {
  const id = p.id;
  const sw = 3 * Math.sin(p.f * 0.06 + p.seed);
  return (
    <g>
      <Defs id={id} pal={CAR} />
      <Feet p={p} x={38} top={-120} w={40} g={`${id}foot`} pal={CAR.foot} />
      <g transform={bodyT(p, -260)}>
        <g transform={`rotate(${sw.toFixed(2)} 0 -462)`}>
          {[[-128, 150], [-100, 176], [-74, 150], [-150, 118], [-48, 120]].map(([a, len], i) => (
            <LeafShape key={i} x={0} y={-458} len={len} wid={i < 3 ? 34 : 28} rot={a} g={`${id}leaf`} line={CAR.leaf.line} />
          ))}
        </g>
        <Jelly d={carD} g={`${id}body`} pal={CAR.body} cid={`${id}bj`} soft={`${id}-soft`} />
        {[[-150, -300, -104, -292], [104, -232, 140, -240], [-122, -196, -84, -186], [70, -150, 100, -160], [-70, -112, -44, -104]].map(([x1, y1, x2, y2], i) => (
          <path key={i} d={`M ${x1} ${y1} Q ${(x1 + x2) / 2} ${(y1 + y2) / 2 + 8} ${x2} ${y2}`} stroke={CAR.body.line} strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.45} />
        ))}
        <Gloss x={-90} y={-400} rx={34} ry={14} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-352} dx={56} s={0.98} pal={CAR.body} id={id} cy={-300} cdx={98} cr={18} />
      </g>
    </g>
  );
};

// —— ROȘIA ——
const TOM: Record<string, Pal> = {
  body: { hi: "#FF9E8A", base: "#FF4B3A", lo: "#D82A22", line: "#8A1410" },
  foot: { hi: "#FF8A7A", base: "#E83E30", lo: "#B82418", line: "#8A1410" },
  leaf: GREEN,
};
export const Tomato: React.FC<Pose> = (p) => {
  const id = p.id;
  const body = oval(0, -238, 216, 178, 28, 0.05, 0.05);
  return (
    <g>
      <Defs id={id} pal={TOM} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <Feet p={p} x={74} top={-110} g={`${id}foot`} pal={TOM.foot} />
      <g transform={bodyT(p)}>
        <Jelly d={body} g={`${id}body`} pal={TOM.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`} stroke={TOM.body.lo} strokeWidth={5} fill="none" opacity={0.45} strokeLinecap="round">
          <path d="M -36 -410 Q -110 -370 -150 -290" />
          <path d="M 36 -410 Q 110 -370 150 -290" />
          <path d="M -12 -414 Q -40 -380 -54 -330" />
          <path d="M 12 -414 Q 40 -380 54 -330" />
        </g>
        {[180, -148, -112, -68, -32, 0].map((a, i) => (
          <LeafShape key={a} x={0} y={-412} len={i % 2 ? 78 : 92} wid={22} rot={a} g={`${id}leaf`} line={TOM.leaf.line} />
        ))}
        <path d={tube(bez([[0, -410], [0, -440], [6, -462], [18, -478]], 8), 20, 14)} fill={`url(#${id}leaf)`} stroke={TOM.leaf.line} strokeWidth={4} strokeLinejoin="round" />
        <Gloss x={-118} y={-334} rx={42} ry={17} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-252} dx={62} pal={TOM.body} id={id} />
      </g>
    </g>
  );
};

// —— BROCCOLI ——
const BRO: Record<string, Pal> = {
  crown: { hi: "#9EDC72", base: "#4FAE46", lo: "#2E8A34", line: "#1E5E24" },
  stalk: { hi: "#F0FAC8", base: "#C8E88E", lo: "#A0C864", line: "#5E8A2A" },
  foot: { hi: "#DDF2A8", base: "#B4D87A", lo: "#8EB454", line: "#5E8A2A" },
};
export const Broccoli: React.FC<Pose> = (p) => {
  const id = p.id;
  const stalk = blob([[-72, -78], [0, -70], [72, -78], [94, -180], [104, -300], [0, -310], [-104, -300], [-94, -180]]);
  const sw = 1.5 * Math.sin(p.f * 0.05 + p.seed);
  const bumps = Array.from({ length: 30 }, (_, i) => {
    const a = rnd(i + 5) * Math.PI * 2;
    const r = Math.sqrt(rnd(i + 61));
    return [Math.cos(a) * 210 * r, -410 + Math.sin(a) * 130 * r, 12 + 10 * rnd(i + 17)];
  });
  return (
    <g>
      <Defs id={id} pal={BRO} />
      <Feet p={p} x={44} top={-110} g={`${id}foot`} pal={BRO.foot} />
      <g transform={bodyT(p, -260)}>
        <Jelly d={stalk} g={`${id}stalk`} pal={BRO.stalk} cid={`${id}sj`} soft={`${id}-soft`} shade={0.3} />
        <path d="M -60 -270 Q -110 -300 -140 -330 M 60 -270 Q 110 -300 140 -330" stroke={BRO.stalk.line} strokeWidth={22} fill="none" strokeLinecap="round" />
        <path d="M -60 -270 Q -110 -300 -140 -330 M 60 -270 Q 110 -300 140 -330" stroke={BRO.stalk.base} strokeWidth={13} fill="none" strokeLinecap="round" />
        <g transform={`rotate(${sw.toFixed(2)} 0 -300)`}>
          <path d={cloudish(0, -410, 228, 148, 9)} fill={`url(#${id}crown)`} stroke={BRO.crown.line} strokeWidth={5} />
          <path d={cloudish(-110, -470, 100, 74, 6)} fill={`url(#${id}crown)`} stroke={BRO.crown.line} strokeWidth={4} />
          <path d={cloudish(100, -476, 104, 76, 6)} fill={`url(#${id}crown)`} stroke={BRO.crown.line} strokeWidth={4} />
          <path d={cloudish(0, -510, 96, 64, 6)} fill={`url(#${id}crown)`} stroke={BRO.crown.line} strokeWidth={4} />
          {bumps.map(([x, y, r], i) => (
            <circle key={i} cx={x} cy={y} r={r} fill={BRO.crown.hi} opacity={0.35} />
          ))}
          <Gloss x={-120} y={-500} rx={40} ry={16} soft={`${id}-soft`} />
        </g>
        <Face p={p} x={0} y={-212} dx={46} s={0.86} pal={BRO.stalk} id={id} mw={36} cy={-174} cdx={72} cr={15} />
      </g>
    </g>
  );
};
// o coroană bulbucată (ca un nor), pentru broccoli
const cloudish = (cx: number, cy: number, rx: number, ry: number, bumps: number) => {
  const pts: V2[] = [];
  const n = bumps * 4;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const k = 1 + 0.16 * Math.abs(Math.sin((i / n) * Math.PI * bumps));
    pts.push([cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k]);
  }
  return blob(pts);
};

// —— PORUMBUL (știuletele) ——
const CORN: Record<string, Pal> = {
  cob: { hi: "#FFF2A8", base: "#FFD84A", lo: "#F0B520", line: "#A87800" },
  kern: { hi: "#FFF6C0", base: "#FFE070", lo: "#F2C23A", line: "#C99A20" },
  husk: { hi: "#C6F0A0", base: "#78C850", lo: "#4E9A34", line: "#2E6A1E" },
  foot: { hi: "#FFE88A", base: "#F2C83A", lo: "#D2A218", line: "#A87800" },
};
export const Corn: React.FC<Pose> = (p) => {
  const id = p.id;
  const cob = oval(0, -310, 128, 218, 26, 0.02);
  const kernels: V2[] = [];
  for (let r = 0; r < 13; r++)
    for (let c = 0; c < 8; c++) {
      const x = -126 + c * 36 + (r % 2 ? 18 : 0);
      const y = -508 + r * 34;
      if ((x / 96) ** 2 + ((y + 300) / 80) ** 2 < 1) continue;
      kernels.push([x, y]);
    }
  const sw = 3 * Math.sin(p.f * 0.06 + p.seed);
  return (
    <g>
      <Defs id={id} pal={CORN} />
      <defs>
        <clipPath id={`${id}bc`}><path d={cob} /></clipPath>
      </defs>
      <Feet p={p} x={50} top={-110} g={`${id}foot`} pal={CORN.foot} />
      <g transform={bodyT(p, -280)}>
        <g transform={`rotate(${sw.toFixed(2)} 0 -520)`}>
          {[-30, -12, 6, 22, 36].map((dx, i) => (
            <path key={i} d={`M ${dx * 0.4} -520 C ${dx} -560 ${dx * 1.6 - 10} -580 ${dx * 2 + (i % 2 ? 10 : -6)} -610`} stroke={i % 2 ? "#E0B060" : "#C88A3A"} strokeWidth={6} fill="none" strokeLinecap="round" />
          ))}
        </g>
        <path d="M -10 -80 C -150 -140 -170 -300 -120 -420 C -110 -330 -90 -220 20 -90 Z" fill={`url(#${id}husk)`} stroke={CORN.husk.line} strokeWidth={4} strokeLinejoin="round" opacity={0.9} />
        <Jelly d={cob} g={`${id}cob`} pal={CORN.cob} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          {kernels.map(([x, y], i) => (
            <rect key={i} x={x - 15} y={y - 13} width={30} height={26} rx={10} fill={`url(#${id}kern)`} stroke={CORN.kern.line} strokeWidth={2} />
          ))}
        </g>
        <path d="M -20 -70 C -160 -120 -190 -260 -152 -360 C -120 -270 -70 -180 30 -92 Z" fill={`url(#${id}husk)`} stroke={CORN.husk.line} strokeWidth={4} strokeLinejoin="round" />
        <path d="M 20 -70 C 160 -120 190 -260 152 -360 C 120 -270 70 -180 -30 -92 Z" fill={`url(#${id}husk)`} stroke={CORN.husk.line} strokeWidth={4} strokeLinejoin="round" />
        <path d="M -40 -84 Q -120 -150 -142 -300 M 40 -84 Q 120 -150 142 -300" stroke={CORN.husk.line} strokeWidth={3} fill="none" opacity={0.45} />
        <Gloss x={-70} y={-460} rx={20} ry={44} rot={8} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-322} dx={48} s={0.9} pal={CORN.cob} id={id} mw={38} cy={-280} cdx={78} cr={16} />
      </g>
    </g>
  );
};

// —— CARTOFUL ——
const POT: Record<string, Pal> = {
  body: { hi: "#F4D6A4", base: "#DCAA6C", lo: "#B48046", line: "#6E4A1E" },
  foot: { hi: "#E8C48E", base: "#C8945A", lo: "#A0703A", line: "#6E4A1E" },
};
const potD = (() => {
  const pts: V2[] = [];
  const n = 30;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const k = 1 + 0.05 * Math.sin(3 * a + 1) + 0.035 * Math.sin(5 * a + 2);
    pts.push([Math.cos(a) * 212 * k, -228 + Math.sin(a) * 166 * k]);
  }
  return blob(pts);
})();
export const Potato: React.FC<Pose> = (p) => {
  const id = p.id;
  return (
    <g>
      <Defs id={id} pal={POT} />
      <defs>
        <clipPath id={`${id}bc`}><path d={potD} /></clipPath>
      </defs>
      <Feet p={p} x={74} top={-110} g={`${id}foot`} pal={POT.foot} />
      <g transform={bodyT(p)}>
        <Jelly d={potD} g={`${id}body`} pal={POT.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`}>
          {[[-150, -300], [150, -310], [-170, -180], [160, -170], [-60, -360], [90, -366], [0, -110], [-110, -110]].map(([x, y], i) => (
            <g key={i}>
              <ellipse cx={x} cy={y} rx={9} ry={6} fill={POT.body.lo} opacity={0.75} />
              <path d={`M ${x - 10} ${y - 8} Q ${x} ${y - 14} ${x + 10} ${y - 8}`} stroke={POT.body.line} strokeWidth={2.5} fill="none" opacity={0.4} />
            </g>
          ))}
          {[[-120, -240], [130, -240], [40, -150]].map(([x, y], i) => <circle key={`s${i}`} cx={x} cy={y} r={3.5} fill={POT.body.line} opacity={0.35} />)}
        </g>
        <Gloss x={-110} y={-328} rx={42} ry={16} soft={`${id}-soft`} op={0.6} />
        <Face p={p} x={0} y={-252} dx={60} pal={POT.body} id={id} />
      </g>
    </g>
  );
};

// —— CASTRAVETELE ——
const CUC: Record<string, Pal> = {
  body: { hi: "#A8E08A", base: "#4EB04E", lo: "#2E8A3A", line: "#1E5A22" },
  foot: { hi: "#96D878", base: "#44A044", lo: "#2A7E30", line: "#1E5A22" },
  wart: { hi: "#E2F8C8", base: "#B8E89A", lo: "#8ACC6E", line: "#2E7A2E" },
};
export const Cucumber: React.FC<Pose> = (p) => {
  const id = p.id;
  const body = oval(0, -296, 116, 226, 26, 0.02);
  const warts = Array.from({ length: 22 }, (_, i) => [(rnd(i + 9) - 0.5) * 210, -500 + rnd(i + 33) * 400] as V2).filter(
    ([x, y]) => (x / 104) ** 2 + ((y + 296) / 210) ** 2 < 1 && (x / 92) ** 2 + ((y + 316) / 78) ** 2 > 1,
  );
  return (
    <g>
      <Defs id={id} pal={CUC} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <Feet p={p} x={48} top={-110} g={`${id}foot`} pal={CUC.foot} />
      <g transform={bodyT(p, -280)}>
        <g transform="rotate(-5 0 -296)">
          <path d={tube(bez([[0, -514], [0, -536], [8, -552], [20, -560]], 6), 22, 16)} fill="#7A8A3A" stroke="#4A5A1A" strokeWidth={4} strokeLinejoin="round" />
          <Jelly d={body} g={`${id}body`} pal={CUC.body} cid={`${id}bj`} soft={`${id}-soft`} />
          <g clipPath={`url(#${id}bc)`}>
            {[-70, 0, 70].map((x) => <path key={x} d={`M ${x} -520 Q ${x * 1.25} -296 ${x} -70`} stroke={CUC.body.hi} strokeWidth={16} fill="none" opacity={0.35} />)}
            {warts.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={7} fill={`url(#${id}wart)`} stroke={CUC.wart.line} strokeWidth={2} />)}
          </g>
          <g transform="translate(-30 -520)">
            {[0, 72, 144, 216, 288].map((a) => <ellipse key={a} cx={0} cy={-14} rx={9} ry={15} fill="#FFDD3A" stroke="#C9A010" strokeWidth={2} transform={`rotate(${a})`} />)}
            <circle r={7} fill="#F2B21E" />
          </g>
          <Gloss x={-60} y={-430} rx={18} ry={46} rot={6} soft={`${id}-soft`} />
        </g>
        <Face p={p} x={0} y={-322} dx={46} s={0.9} pal={CUC.body} id={id} mw={38} cy={-280} cdx={78} cr={16} />
      </g>
    </g>
  );
};

// —— ARDEIUL GRAS (galben) ——
const PEP: Record<string, Pal> = {
  body: { hi: "#FFEA8E", base: "#FFC531", lo: "#EE9C12", line: "#A06400" },
  foot: { hi: "#FFDD7A", base: "#F2B22A", lo: "#D08A10", line: "#A06400" },
  stem: GREEN,
};
const pepD = blob([
  [-90, -422], [-150, -384], [-174, -300], [-166, -200], [-136, -112], [-82, -74], [-40, -96], [0, -80], [40, -96], [82, -74],
  [136, -112], [166, -200], [174, -300], [150, -384], [90, -422], [30, -404], [-30, -404],
]);
export const Pepper: React.FC<Pose> = (p) => {
  const id = p.id;
  return (
    <g>
      <Defs id={id} pal={PEP} />
      <defs>
        <clipPath id={`${id}bc`}><path d={pepD} /></clipPath>
      </defs>
      <Feet p={p} x={60} top={-110} g={`${id}foot`} pal={PEP.foot} />
      <g transform={bodyT(p)}>
        <Jelly d={pepD} g={`${id}body`} pal={PEP.body} cid={`${id}bj`} soft={`${id}-soft`} />
        <g clipPath={`url(#${id}bc)`} stroke={PEP.body.lo} strokeWidth={6} fill="none" opacity={0.5} strokeLinecap="round">
          <path d="M -40 -404 Q -84 -260 -42 -96" />
          <path d="M 40 -404 Q 84 -260 42 -96" />
        </g>
        <ellipse cx={0} cy={-408} rx={56} ry={18} fill={`url(#${id}stem)`} stroke={PEP.stem.line} strokeWidth={4} />
        <path d={tube(bez([[0, -410], [0, -452], [18, -484], [58, -490]], 10), 40, 26)} fill={`url(#${id}stem)`} stroke={PEP.stem.line} strokeWidth={4} strokeLinejoin="round" />
        <Gloss x={-104} y={-330} rx={22} ry={48} rot={8} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-282} dx={60} pal={PEP.body} id={id} />
      </g>
    </g>
  );
};

// —— VÂNĂTA ——
const EGG: Record<string, Pal> = {
  body: { hi: "#C9A0F0", base: "#8E4FC8", lo: "#64288E", line: "#3E1460" },
  foot: { hi: "#B48AE0", base: "#7E44B8", lo: "#58248A", line: "#3E1460" },
  cap: GREEN,
};
const eggD = blob([
  [0, -470], [62, -456], [102, -412], [132, -340], [172, -256], [194, -170], [172, -98], [110, -58], [0, -48],
  [-110, -58], [-172, -98], [-194, -170], [-172, -256], [-132, -340], [-102, -412], [-62, -456],
]);
export const Eggplant: React.FC<Pose> = (p) => {
  const id = p.id;
  return (
    <g>
      <Defs id={id} pal={EGG} />
      <Feet p={p} x={64} top={-100} g={`${id}foot`} pal={EGG.foot} />
      <g transform={bodyT(p)}>
        <path d={tube(bez([[0, -460], [2, -500], [10, -524], [24, -540]], 8), 24, 16)} fill={`url(#${id}cap)`} stroke={EGG.cap.line} strokeWidth={4} strokeLinejoin="round" />
        <Jelly d={eggD} g={`${id}body`} pal={EGG.body} cid={`${id}bj`} soft={`${id}-soft`} />
        {/* căciula verde: îmbracă vârful vinetei și coboară în patru frunzulițe ascuțite */}
        <path d="M -98 -428 C -92 -462 -50 -490 0 -492 C 50 -490 92 -462 98 -428 L 116 -350 Q 96 -384 78 -402 L 46 -332 Q 26 -372 0 -396 Q -26 -372 -46 -332 L -78 -402 Q -96 -384 -116 -350 Z" fill={`url(#${id}cap)`} stroke={EGG.cap.line} strokeWidth={4.5} strokeLinejoin="round" />
        <path d="M -60 -470 Q 0 -482 60 -470" stroke={EGG.cap.hi} strokeWidth={6} fill="none" opacity={0.7} strokeLinecap="round" />
        <Gloss x={-112} y={-250} rx={22} ry={56} rot={10} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-236} dx={60} pal={EGG.body} id={id} />
      </g>
    </g>
  );
};

// —— DOVLEACUL ——
const PUM: Record<string, Pal> = {
  body: { hi: "#FFC47A", base: "#FF9A2E", lo: "#E8701A", line: "#A04A0A" },
  back: { hi: "#FFB060", base: "#F28424", lo: "#D46012", line: "#A04A0A" },
  foot: { hi: "#FFB060", base: "#F08424", lo: "#D06212", line: "#A04A0A" },
  stem: STEM,
  leaf: GREEN,
};
export const Pumpkin: React.FC<Pose> = (p) => {
  const id = p.id;
  return (
    <g>
      <Defs id={id} pal={PUM} />
      <Feet p={p} x={84} top={-100} g={`${id}foot`} pal={PUM.foot} />
      <g transform={bodyT(p)}>
        <path d={tube(bez([[0, -390], [-4, -430], [6, -460], [26, -480]], 8), 36, 26)} fill={`url(#${id}stem)`} stroke={PUM.stem.line} strokeWidth={4} strokeLinejoin="round" />
        <path d="M 10 -420 C 60 -440 90 -420 84 -396 C 78 -372 54 -380 60 -400 C 66 -416 84 -410 82 -400" stroke={PUM.stem.line} strokeWidth={5} fill="none" strokeLinecap="round" />
        <g transform="translate(-20 -414) rotate(-160)">
          <path d="M 0 0 C 20 -40 70 -60 110 -40 C 120 -20 130 10 110 30 C 70 50 20 40 0 0 Z" fill={`url(#${id}leaf)`} stroke={PUM.leaf.line} strokeWidth={4} />
          <path d="M 6 0 L 104 -4 M 50 -2 L 80 -40 M 60 0 L 90 32" stroke={PUM.leaf.line} strokeWidth={3} opacity={0.5} strokeLinecap="round" />
        </g>
        {[-1, 1].map((sd) => <Jelly key={`o${sd}`} d={oval(sd * 168, -222, 92, 150, 20)} g={`${id}back`} pal={PUM.back} cid={`${id}o${sd}`} soft={`${id}-soft`} />)}
        {[-1, 1].map((sd) => <Jelly key={`i${sd}`} d={oval(sd * 96, -228, 112, 168, 22)} g={`${id}body`} pal={PUM.body} cid={`${id}i${sd}`} soft={`${id}-soft`} />)}
        <Jelly d={oval(0, -232, 112, 176, 22)} g={`${id}body`} pal={PUM.body} cid={`${id}c`} soft={`${id}-soft`} />
        <Gloss x={-40} y={-350} rx={26} ry={14} soft={`${id}-soft`} />
        <Face p={p} x={0} y={-252} dx={54} s={0.96} pal={PUM.body} id={id} cdx={86} cr={17} />
      </g>
    </g>
  );
};

// —— MAZĂREA (o păstaie deschisă cu trei boabe) ——
const PEA: Record<string, Pal> = {
  pea: { hi: "#D2F6A6", base: "#8ED65A", lo: "#5EAE3A", line: "#2E7A1E" },
  pod: { hi: "#A6E486", base: "#5CBF4A", lo: "#3A9A36", line: "#1E6A22" },
  inner: { hi: "#7ACB62", base: "#3E9A3A", lo: "#2A7A2C", line: "#1E6A22" },
  foot: { hi: "#96D878", base: "#4EAE44", lo: "#348A30", line: "#1E6A22" },
};
export const Peas: React.FC<Pose> = (p) => {
  const id = p.id;
  const k = gait(p, 0.42);
  const back = blob([[-262, -214], [-200, -250], [-100, -270], [0, -276], [100, -270], [200, -252], [262, -222], [220, -150], [120, -110], [0, -98], [-120, -110], [-220, -150]]);
  const front = blob([[-262, -212], [-180, -184], [-90, -172], [0, -168], [90, -172], [180, -184], [262, -220], [222, -146], [120, -104], [0, -92], [-120, -104], [-222, -146]]);
  const peas = [
    { x: -128, y: -238, r: 64, j: 0 },
    { x: 128, y: -238, r: 64, j: 2 },
    { x: 0, y: -256, r: 76, j: 1 },
  ];
  return (
    <g>
      <Defs id={id} pal={PEA} />
      <Leg x={-92} top={-130} w={42} lift={k.a} g={`${id}foot`} pal={PEA.foot} />
      <Leg x={92} top={-130} w={42} lift={k.b} g={`${id}foot`} pal={PEA.foot} />
      <g transform={bodyT(p, -200)}>
        <path d="M -262 -214 Q -300 -230 -312 -262" stroke={PEA.pod.line} strokeWidth={14} fill="none" strokeLinecap="round" />
        <path d="M -262 -214 Q -300 -230 -312 -262" stroke={PEA.pod.base} strokeWidth={7} fill="none" strokeLinecap="round" />
        <path d="M 262 -222 C 300 -240 318 -278 296 -296 C 280 -308 264 -292 276 -280" stroke={PEA.pod.line} strokeWidth={5} fill="none" strokeLinecap="round" />
        <path d={back} fill={`url(#${id}inner)`} stroke={PEA.pod.line} strokeWidth={5} strokeLinejoin="round" />
        {peas.map(({ x, y, r, j }) => {
          const bob = 4 * Math.sin(p.f * 0.12 + j * 2);
          return (
            <g key={j} transform={`translate(0 ${bob.toFixed(2)})`}>
              <Jelly d={oval(x, y, r, r * 0.97, 18)} g={`${id}pea`} pal={PEA.pea} cid={`${id}p${j}`} soft={`${id}-soft`} />
              <Gloss x={x - r * 0.42} y={y - r * 0.44} rx={r * 0.24} ry={r * 0.11} soft={`${id}-soft`} />
              {j === 1 ? (
                <g>
                  <Eyes x={x} y={y - 12} dx={30} s={0.66} pose={p} lidColor={PEA.pea.base} line={PEA.pea.line} />
                  <Cheeks x={x} y={y + 18} dx={50} soft={`${id}-soft`} r={12} />
                  <Mouth x={x} y={y + 26} w={28} open={p.talk} />
                </g>
              ) : (
                <g>
                  <Eyes x={x} y={y - 6} dx={22} s={0.5} pose={p} lidColor={PEA.pea.base} line={PEA.pea.line} happy={1} />
                  <Mouth x={x} y={y + 16} w={20} open={0} />
                </g>
              )}
            </g>
          );
        })}
        <path d={front} fill={`url(#${id}pod)`} stroke={PEA.pod.line} strokeWidth={5} strokeLinejoin="round" />
        <path d="M -230 -170 Q 0 -128 230 -176" stroke={PEA.pod.hi} strokeWidth={6} fill="none" opacity={0.6} strokeLinecap="round" />
      </g>
    </g>
  );
};

export const VEGGIES: Record<string, React.FC<Pose>> = {
  carrot: Carrot,
  tomato: Tomato,
  broccoli: Broccoli,
  corn: Corn,
  potato: Potato,
  cucumber: Cucumber,
  pepper: Pepper,
  eggplant: Eggplant,
  pumpkin: Pumpkin,
  peas: Peas,
};
