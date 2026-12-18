import React from "react";
import { Defs, Gloss, Pal, Pose, V2, bez, clamp, oval, tube } from "./kit";

// Mijloacele de transport, desenate de noi ca niște jucării lucioase (aceeași lumină și același luciu ca Blup),
// văzute din profil, cu botul spre stânga: așa vin în paradă, pe drumul din față, de la dreapta spre stânga.
// Fără fețe și fără scris pe ele (mașinile reale nu au ochi; copilul le recunoaște după formă, culoare și sunet).
// Roțile se învârt cât merg; pe sunet: girofarurile clipesc (pompieri, poliție, salvare), farurile se aprind
// (autobuz, tractor), locomotiva scoate abur, clopoțelul bicicletei tremură.

const spinOf = (p: Pose, k = 14) => -p.f * k * clamp(p.walk, 0, 1);
const rumble = (p: Pose) => (-2.2 * Math.abs(Math.sin(p.f * 0.9)) * clamp(p.walk, 0, 1)).toFixed(2);

const GLASS: Pal = { hi: "#F2FBFF", base: "#BFE6FA", lo: "#7EC4EE", line: "#2E4A6A" };
const TIRE = "#2E2A36";

// roata: cauciuc, jantă cu spițe, butuc; se rotește cât merge
const Wheel: React.FC<{ x: number; y?: number; r: number; spin: number; rim?: string; hub?: string; spokes?: number }> = ({ x, y, r, spin, rim = "#E6EAF0", hub = "#8A96A8", spokes = 5 }) => (
  <g transform={`translate(${x} ${y ?? -r}) rotate(${spin.toFixed(1)})`}>
    <circle r={r} fill={TIRE} />
    <circle r={r * 0.84} fill="none" stroke="#4A4656" strokeWidth={r * 0.07} />
    <circle r={r * 0.6} fill={rim} stroke="#6E7A8A" strokeWidth={3} />
    {Array.from({ length: spokes }, (_, i) => (
      <path key={i} d={`M 0 0 L 0 ${-r * 0.52}`} stroke={hub} strokeWidth={r * 0.1} strokeLinecap="round" transform={`rotate(${(i * 360) / spokes})`} />
    ))}
    <circle r={r * 0.18} fill={hub} stroke="#5A6474" strokeWidth={2} />
    <ellipse cx={-r * 0.3} cy={-r * 0.32} rx={r * 0.16} ry={r * 0.08} fill="#fff" opacity={0.6} transform={`rotate(${(-spin - 35).toFixed(1)} ${-r * 0.3} ${-r * 0.32})`} />
  </g>
);

// fereastra: sticlă albăstruie cu o dungă de lumină
const Win: React.FC<{ d: string; id: string; k: string }> = ({ d, id, k }) => (
  <g>
    <defs>
      <clipPath id={`${id}w${k}`}>
        <path d={d} />
      </clipPath>
    </defs>
    <path d={d} fill={`url(#${id}glass)`} />
    <g clipPath={`url(#${id}w${k})`}>
      <path d="M -900 400 L 0 -900 L 60 -900 L -840 400 Z" fill="#fff" opacity={0} />
    </g>
    <path d={d} fill="none" stroke={GLASS.line} strokeWidth={4} strokeLinejoin="round" />
  </g>
);
const rr = (x: number, y: number, w: number, h: number, r: number) =>
  `M ${x + r} ${y} L ${x + w - r} ${y} Q ${x + w} ${y} ${x + w} ${y + r} L ${x + w} ${y + h - r} Q ${x + w} ${y + h} ${x + w - r} ${y + h} L ${x + r} ${y + h} Q ${x} ${y + h} ${x} ${y + h - r} L ${x} ${y + r} Q ${x} ${y} ${x + r} ${y} Z`;
// o dungă de lumină pe sticlă (în interiorul ferestrei date ca dreptunghi)
const Shine: React.FC<{ x: number; y: number; w: number; h: number }> = ({ x, y, w, h }) => (
  <path d={`M ${x + w * 0.18} ${y + h - 6} L ${x + w * 0.42} ${y + 6} L ${x + w * 0.58} ${y + 6} L ${x + w * 0.34} ${y + h - 6} Z`} fill="#fff" opacity={0.5} />
);
const RWin: React.FC<{ x: number; y: number; w: number; h: number; r?: number; id: string; k: string }> = ({ x, y, w, h, r = 14, id, k }) => (
  <g>
    <Win d={rr(x, y, w, h, r)} id={id} k={k} />
    <Shine x={x} y={y} w={w} h={h} />
  </g>
);

// girofarul: două cupole (roșu și albastru) care clipesc pe rând când sună sirena
const Siren: React.FC<{ x: number; y: number; p: Pose; id: string; w?: number }> = ({ x, y, p, id, w = 116 }) => {
  const on = p.act > 0.08;
  const ph = Math.floor(p.f / 4) % 2;
  return (
    <g>
      {on ? <circle cx={x + (ph ? -w * 0.26 : w * 0.26)} cy={y - 22} r={90} fill={ph ? "#FF3B4E" : "#3B7BFF"} opacity={0.45 * p.act} filter={`url(#${id}-soft)`} /> : null}
      <rect x={x - w / 2} y={y - 10} width={w} height={16} rx={7} fill="#6E7A8A" stroke="#3E4A5A" strokeWidth={3} />
      <path d={`M ${x - w / 2 + 6} ${y - 8} Q ${x - w * 0.27} ${y - 50} ${x - 6} ${y - 8} Z`} fill={on && ph ? "#FFB0B8" : "#F23A4E"} stroke="#8A1424" strokeWidth={3} />
      <path d={`M ${x + 6} ${y - 8} Q ${x + w * 0.27} ${y - 50} ${x + w / 2 - 6} ${y - 8} Z`} fill={on && !ph ? "#B8D0FF" : "#3B6EEA"} stroke="#1A3A8A" strokeWidth={3} />
      <ellipse cx={x - w * 0.32} cy={y - 26} rx={7} ry={4} fill="#fff" opacity={0.7} />
      <ellipse cx={x + w * 0.2} cy={y - 26} rx={7} ry={4} fill="#fff" opacity={0.7} />
    </g>
  );
};

// farul din față; pe claxon se aprinde și luminează
const Headlight: React.FC<{ x: number; y: number; r: number; p: Pose; id: string; glow?: boolean }> = ({ x, y, r, p, id, glow }) => (
  <g>
    {glow && p.act > 0.08 ? <circle cx={x - r} cy={y} r={r * 4.2} fill="#FFF2A0" opacity={0.6 * p.act * (0.6 + 0.4 * p.talk)} filter={`url(#${id}-soft)`} /> : null}
    <circle cx={x} cy={y} r={r} fill={glow && p.act > 0.08 ? "#FFFBE0" : "#FFE27A"} stroke="#B08A10" strokeWidth={3} />
    <circle cx={x - r * 0.3} cy={y - r * 0.3} r={r * 0.3} fill="#fff" opacity={0.8} />
  </g>
);

// —— MAȘINA DE POMPIERI ——
const FIRE: Record<string, Pal> = {
  body: { hi: "#FF8A8E", base: "#F2353E", lo: "#C01E2A", line: "#7A0E16" },
  glass: GLASS,
  metal: { hi: "#FFFFFF", base: "#D6DDE6", lo: "#A8B4C4", line: "#5A6474" },
};
export const FireEngine: React.FC<Pose> = (p) => {
  const id = p.id;
  const sp = spinOf(p);
  const cab = "M -330 -66 L -338 -196 Q -336 -286 -282 -300 L -150 -300 L -140 -66 Z";
  return (
    <g>
      <Defs id={id} pal={FIRE} />
      <g transform={`translate(0 ${rumble(p)})`}>
        {/* scara de pe acoperiș */}
        {[-100, 30, 160, 270].map((x) => <rect key={x} x={x - 6} y={-292} width={12} height={44} fill="#8A96A8" stroke="#5A6474" strokeWidth={2} />)}
        <path d="M -230 -318 L 330 -318 M -230 -292 L 330 -292" stroke="#5A6474" strokeWidth={14} strokeLinecap="round" />
        <path d="M -230 -318 L 330 -318 M -230 -292 L 330 -292" stroke="#E6EAF0" strokeWidth={8} strokeLinecap="round" />
        {Array.from({ length: 14 }, (_, i) => -214 + i * 40).map((x) => <path key={x} d={`M ${x} -316 L ${x} -294`} stroke="#C8D0DA" strokeWidth={6} />)}
        {/* caroseria */}
        <path d={rr(-148, -256, 486, 192, 18)} fill={`url(#${id}body)`} stroke={FIRE.body.line} strokeWidth={5} />
        <path d={cab} fill={`url(#${id}body)`} stroke={FIRE.body.line} strokeWidth={5} strokeLinejoin="round" />
        {/* dunga albă și ușile compartimentelor */}
        <rect x={-336} y={-150} width={672} height={20} fill="#FFFFFF" opacity={0.92} />
        <path d="M -336 -150 L 336 -150 M -336 -130 L 336 -130" stroke="#B8C4D2" strokeWidth={2} />
        {[-110, 0, 110, 220].map((x) => (
          <g key={x}>
            <path d={rr(x, -240, 96, 80, 10)} fill="none" stroke={FIRE.body.lo} strokeWidth={4} />
            <rect x={x + 36} y={-208} width={24} height={8} rx={4} fill="#E6EAF0" stroke="#5A6474" strokeWidth={2} />
          </g>
        ))}
        {/* furtunul înfășurat */}
        <circle cx={-10} cy={-96} r={0} fill="none" />
        {/* geamurile cabinei */}
        <Win d="M -322 -200 L -318 -258 Q -310 -284 -282 -286 L -262 -286 L -262 -200 Z" id={id} k="a" />
        <RWin x={-246} y={-286} w={86} h={86} r={12} id={id} k="b" />
        <path d="M -250 -190 L -250 -80" stroke={FIRE.body.lo} strokeWidth={4} />
        <rect x={-236} y={-170} width={26} height={8} rx={4} fill="#E6EAF0" stroke="#5A6474" strokeWidth={2} />
        <Siren x={-214} y={-300} p={p} id={id} />
        <Headlight x={-334} y={-114} r={16} p={p} id={id} />
        <path d={rr(-352, -96, 60, 30, 10)} fill={`url(#${id}metal)`} stroke={FIRE.metal.line} strokeWidth={3} />
        <path d={rr(318, -96, 36, 30, 8)} fill={`url(#${id}metal)`} stroke={FIRE.metal.line} strokeWidth={3} />
        <Gloss x={-200} y={-240} rx={40} ry={12} rot={-8} soft={`${id}-soft`} op={0.55} />
        <Gloss x={60} y={-236} rx={90} ry={10} rot={0} soft={`${id}-soft`} op={0.45} dot={false} />
        {/* aripile roților */}
        {[-232, 150, 262].map((x) => <path key={x} d={`M ${x - 76} -66 A 76 76 0 0 1 ${x + 76} -66`} fill="#5A1018" stroke={FIRE.body.line} strokeWidth={4} />)}
      </g>
      {[-232, 150, 262].map((x) => <Wheel key={x} x={x} r={62} spin={sp} />)}
    </g>
  );
};

// —— MAȘINA DE POLIȚIE ——
const POL: Record<string, Pal> = {
  body: { hi: "#FFFFFF", base: "#F2F5FA", lo: "#C8D2E2", line: "#3E4A6A" },
  blue: { hi: "#8AB4FF", base: "#2E6AE0", lo: "#1C48A8", line: "#0E2A6A" },
  glass: GLASS,
};
export const PoliceCar: React.FC<Pose> = (p) => {
  const id = p.id;
  const sp = spinOf(p);
  const body = "M -290 -62 L -296 -128 Q -290 -158 -240 -164 L -150 -170 Q -110 -244 -36 -252 L 96 -252 Q 158 -248 196 -176 L 262 -166 Q 296 -158 296 -116 L 290 -62 Z";
  return (
    <g>
      <Defs id={id} pal={POL} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <g transform={`translate(0 ${rumble(p)})`}>
        <path d={body} fill={`url(#${id}body)`} stroke={POL.body.line} strokeWidth={5} strokeLinejoin="round" />
        <g clipPath={`url(#${id}bc)`}>
          <rect x={-310} y={-128} width={620} height={30} fill={`url(#${id}blue)`} />
          <rect x={-310} y={-80} width={620} height={30} fill={`url(#${id}blue)`} opacity={0.9} />
        </g>
        <Win d="M -132 -172 Q -98 -232 -40 -238 L 12 -238 L 12 -172 Z" id={id} k="a" />
        <Win d="M 28 -238 L 92 -238 Q 140 -234 172 -172 L 28 -172 Z" id={id} k="b" />
        <path d="M -76 -228 L -100 -180 L -88 -180 L -62 -228 Z M 70 -232 L 46 -180 L 58 -180 L 84 -232 Z" fill="#fff" opacity={0.5} />
        <path d="M 20 -172 L 20 -66 M -140 -170 L -146 -70" stroke={POL.body.line} strokeWidth={3} opacity={0.6} />
        {[-110, 50].map((x) => <rect key={x} x={x} y={-150} width={26} height={8} rx={4} fill="#C8D2E2" stroke="#3E4A6A" strokeWidth={2} />)}
        <Siren x={30} y={-252} p={p} id={id} w={124} />
        <Headlight x={-290} y={-136} r={14} p={p} id={id} />
        <rect x={282} y={-146} width={14} height={26} rx={5} fill="#F23A4E" stroke="#8A1424" strokeWidth={2} />
        <Gloss x={-200} y={-154} rx={40} ry={9} rot={-4} soft={`${id}-soft`} op={0.6} />
        {[-178, 182].map((x) => <path key={x} d={`M ${x - 70} -62 A 70 70 0 0 1 ${x + 70} -62`} fill="#2A3048" stroke={POL.body.line} strokeWidth={4} />)}
      </g>
      {[-178, 182].map((x) => <Wheel key={x} x={x} r={56} spin={sp} />)}
    </g>
  );
};

// —— SALVAREA (ambulanța) ——
const AMB: Record<string, Pal> = {
  body: { hi: "#FFFFFF", base: "#F6F8FB", lo: "#CFD8E4", line: "#4A5468" },
  glass: GLASS,
};
export const Ambulance: React.FC<Pose> = (p) => {
  const id = p.id;
  const sp = spinOf(p);
  const body = "M -300 -62 L -306 -150 Q -302 -186 -262 -196 L -220 -204 Q -190 -296 -128 -318 L 300 -318 Q 322 -318 322 -296 L 322 -62 Z";
  return (
    <g>
      <Defs id={id} pal={AMB} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <g transform={`translate(0 ${rumble(p)})`}>
        <path d={body} fill={`url(#${id}body)`} stroke={AMB.body.line} strokeWidth={5} strokeLinejoin="round" />
        <g clipPath={`url(#${id}bc)`}>
          {/* dunga în carouri roșu-alb (ca la salvările din Europa) și dunga roșie de sus */}
          {Array.from({ length: 16 }, (_, i) => (
            <g key={i}>
              <rect x={-320 + i * 42} y={-160} width={42} height={30} fill={i % 2 ? "#FFFFFF" : "#F23A4E"} />
              <rect x={-320 + i * 42} y={-130} width={42} height={30} fill={i % 2 ? "#F23A4E" : "#FFFFFF"} />
            </g>
          ))}
          <rect x={-320} y={-300} width={660} height={14} fill="#F23A4E" opacity={0.9} />
        </g>
        <Win d="M -212 -206 Q -186 -278 -140 -292 L -118 -292 L -118 -206 Z" id={id} k="a" />
        <RWin x={-104} y={-292} w={74} h={80} r={10} id={id} k="b" />
        <RWin x={170} y={-280} w={110} h={70} r={12} id={id} k="c" />
        <path d="M -20 -300 L -20 -64 M 150 -300 L 150 -64" stroke={AMB.body.line} strokeWidth={3} opacity={0.5} />
        <rect x={-92} y={-186} width={24} height={8} rx={4} fill="#CFD8E4" stroke="#4A5468" strokeWidth={2} />
        <Siren x={-60} y={-318} p={p} id={id} w={130} />
        <Headlight x={-300} y={-120} r={15} p={p} id={id} />
        <rect x={312} y={-150} width={14} height={30} rx={5} fill="#F23A4E" stroke="#8A1424" strokeWidth={2} />
        <Gloss x={60} y={-290} rx={90} ry={9} rot={0} soft={`${id}-soft`} op={0.5} dot={false} />
        {[-190, 212].map((x) => <path key={x} d={`M ${x - 72} -62 A 72 72 0 0 1 ${x + 72} -62`} fill="#2A3048" stroke={AMB.body.line} strokeWidth={4} />)}
      </g>
      {[-190, 212].map((x) => <Wheel key={x} x={x} r={58} spin={sp} />)}
    </g>
  );
};

// —— AUTOBUZUL ——
const BUS: Record<string, Pal> = {
  body: { hi: "#FFE68A", base: "#FFC83A", lo: "#EE9E14", line: "#8A5A00" },
  glass: GLASS,
  metal: { hi: "#FFFFFF", base: "#D6DDE6", lo: "#A8B4C4", line: "#5A6474" },
};
export const Bus: React.FC<Pose> = (p) => {
  const id = p.id;
  const sp = spinOf(p, 12);
  return (
    <g>
      <Defs id={id} pal={BUS} />
      <g transform={`translate(0 ${rumble(p)})`}>
        <path d={rr(-366, -392, 730, 330, 46)} fill={`url(#${id}body)`} stroke={BUS.body.line} strokeWidth={5} />
        <rect x={-360} y={-176} width={718} height={22} fill="#FFFFFF" opacity={0.85} />
        <Win d="M -360 -212 L -360 -330 Q -358 -372 -318 -376 L -300 -376 L -300 -212 Z" id={id} k="w" />
        {/* ușa din față, cu două foi de sticlă */}
        <path d={rr(-290, -360, 78, 290, 10)} fill={`url(#${id}metal)`} stroke={BUS.body.line} strokeWidth={4} />
        <RWin x={-284} y={-350} w={32} h={262} r={8} id={id} k="d1" />
        <RWin x={-248} y={-350} w={32} h={262} r={8} id={id} k="d2" />
        {[-196, -92, 12, 116, 220].map((x, i) => <RWin key={x} x={x} y={-360} w={92} h={130} r={14} id={id} k={`s${i}`} />)}
        <path d={rr(316, -360, 36, 130, 10)} fill={`url(#${id}glass)`} stroke={GLASS.line} strokeWidth={4} />
        <Headlight x={-358} y={-112} r={18} p={p} id={id} glow />
        <rect x={350} y={-140} width={14} height={34} rx={5} fill="#F23A4E" stroke="#8A1424" strokeWidth={2} />
        <path d={rr(-376, -90, 60, 28, 10)} fill={`url(#${id}metal)`} stroke={BUS.metal.line} strokeWidth={3} />
        <path d="M -366 -330 L -392 -330 L -392 -270" stroke="#3E4A5A" strokeWidth={8} fill="none" strokeLinecap="round" />
        <rect x={-404} y={-300} width={20} height={36} rx={6} fill="#3E4A5A" />
        <Gloss x={0} y={-384} rx={180} ry={9} rot={0} soft={`${id}-soft`} op={0.55} dot={false} />
        {[-218, 228].map((x) => <path key={x} d={`M ${x - 76} -62 A 76 76 0 0 1 ${x + 76} -62`} fill="#4A3A10" stroke={BUS.body.line} strokeWidth={4} />)}
      </g>
      {[-218, 228].map((x) => <Wheel key={x} x={x} r={64} spin={sp} />)}
    </g>
  );
};

// —— TRACTORUL ——
const TRA: Record<string, Pal> = {
  body: { hi: "#A8E68A", base: "#4CB848", lo: "#2E8A34", line: "#1A5A22" },
  glass: GLASS,
  rim: { hi: "#FFF2A0", base: "#FFD43B", lo: "#E8A812", line: "#8A6000" },
};
const Smoke: React.FC<{ x: number; y: number; f: number; n: number; s: number; on: number; id: string }> = ({ x, y, f, n, s, on, id }) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const t = (((f * 0.03 + i / n) % 1) + 1) % 1;
      const r = (14 + 30 * t) * s;
      return <circle key={i} cx={x + 30 * t * s + 6 * Math.sin(f * 0.1 + i)} cy={y - 150 * t * s} r={r} fill="#FFFFFF" stroke="#D6DDE6" strokeWidth={3} opacity={on * (1 - t) * 0.95} filter={i % 2 ? undefined : `url(#${id}-soft)`} />;
    })}
  </g>
);
export const Tractor: React.FC<Pose> = (p) => {
  const id = p.id;
  const sp = spinOf(p, 10);
  const puff = clamp(0.35 + 0.65 * Math.max(p.act, p.walk), 0, 1);
  return (
    <g>
      <Defs id={id} pal={TRA} />
      <g transform={`translate(0 ${rumble(p)})`}>
        <Smoke x={-96} y={-356} f={p.f} n={4} s={0.8} on={puff} id={id} />
        <path d="M -104 -236 L -104 -340 M -88 -236 L -88 -340" stroke="#2E2A36" strokeWidth={0} />
        <rect x={-110} y={-360} width={26} height={126} rx={8} fill="#3E3A46" stroke="#1E1A26" strokeWidth={3} />
        {/* capota și grila */}
        <path d={rr(-300, -246, 330, 140, 26)} fill={`url(#${id}body)`} stroke={TRA.body.line} strokeWidth={5} />
        {[-286, -270, -254].map((x) => <path key={x} d={`M ${x} -226 L ${x} -132`} stroke={TRA.body.line} strokeWidth={4} opacity={0.6} />)}
        <Headlight x={-296} y={-210} r={16} p={p} id={id} glow />
        {/* cabina */}
        <path d={rr(10, -470, 250, 34, 14)} fill={`url(#${id}body)`} stroke={TRA.body.line} strokeWidth={5} />
        <path d="M 26 -436 L 26 -170 M 244 -436 L 244 -170" stroke={TRA.body.line} strokeWidth={16} strokeLinecap="round" />
        <path d="M 26 -436 L 26 -170 M 244 -436 L 244 -170" stroke={TRA.body.base} strokeWidth={9} strokeLinecap="round" />
        <Win d="M 38 -430 L 232 -430 L 232 -250 L 38 -250 Z" id={id} k="c" />
        <Shine x={38} y={-430} w={194} h={180} />
        <path d={rr(0, -256, 270, 120, 18)} fill={`url(#${id}body)`} stroke={TRA.body.line} strokeWidth={5} />
        <rect x={-320} y={-128} width={40} height={50} rx={8} fill="#3E3A46" />
        <Gloss x={-190} y={-232} rx={60} ry={10} rot={0} soft={`${id}-soft`} op={0.55} dot={false} />
        {/* aripa roții mari */}
        <path d="M -16 -150 A 170 170 0 0 1 316 -150" fill="none" stroke={TRA.body.line} strokeWidth={30} strokeLinecap="round" />
        <path d="M -16 -150 A 170 170 0 0 1 316 -150" fill="none" stroke={TRA.body.base} strokeWidth={20} strokeLinecap="round" />
      </g>
      <Wheel x={-210} r={82} spin={sp * 1.8} rim="#FFD43B" hub="#E8A812" />
      <Wheel x={150} r={150} spin={sp} rim="#FFD43B" hub="#E8A812" spokes={6} />
      {Array.from({ length: 18 }, (_, i) => (
        <rect key={i} x={146} y={-302} width={8} height={14} rx={2} fill="#1E1A26" transform={`rotate(${(i * 20 + sp).toFixed(1)} 150 -150)`} />
      ))}
    </g>
  );
};

// —— LOCOMOTIVA (cu abur) ——
const LOC: Record<string, Pal> = {
  body: { hi: "#FF8A8E", base: "#E8333E", lo: "#B01C28", line: "#6A0E16" },
  dark: { hi: "#6E6A7A", base: "#3E3A46", lo: "#22202A", line: "#14121A" },
  gold: { hi: "#FFF2A0", base: "#FFC83A", lo: "#E09A12", line: "#8A5A00" },
  glass: GLASS,
};
export const Locomotive: React.FC<Pose> = (p) => {
  const id = p.id;
  const sp = spinOf(p, 12);
  const a = (sp * Math.PI) / 180;
  const crank: V2 = [Math.cos(a) * 30, Math.sin(a) * 30];
  const steam = clamp(0.4 + 0.6 * Math.max(p.act, p.walk), 0, 1);
  return (
    <g>
      <Defs id={id} pal={LOC} />
      <g transform={`translate(0 ${rumble(p)})`}>
        <Smoke x={-236} y={-470} f={p.f} n={5} s={1 + 0.4 * p.act} on={steam} id={id} />
        {/* coșul */}
        <path d="M -262 -330 L -256 -432 L -282 -470 L -190 -470 L -214 -432 L -208 -330 Z" fill={`url(#${id}dark)`} stroke={LOC.dark.line} strokeWidth={4} strokeLinejoin="round" />
        <rect x={-288} y={-478} width={104} height={14} rx={6} fill={`url(#${id}gold)`} stroke={LOC.gold.line} strokeWidth={3} />
        {/* cazanul, cu cercuri aurii */}
        <path d={rr(-330, -340, 400, 180, 80)} fill={`url(#${id}body)`} stroke={LOC.body.line} strokeWidth={5} />
        <path d={rr(-346, -330, 60, 160, 30)} fill={`url(#${id}dark)`} stroke={LOC.dark.line} strokeWidth={4} />
        {[-240, -120, 0].map((x) => <rect key={x} x={x} y={-338} width={16} height={176} fill={`url(#${id}gold)`} stroke={LOC.gold.line} strokeWidth={2} />)}
        <path d="M -110 -336 Q -110 -390 -70 -392 Q -30 -390 -30 -336 Z" fill={`url(#${id}gold)`} stroke={LOC.gold.line} strokeWidth={3} />
        {/* cabina mecanicului */}
        <path d={rr(60, -440, 260, 300, 16)} fill={`url(#${id}body)`} stroke={LOC.body.line} strokeWidth={5} />
        <path d={rr(40, -466, 300, 40, 16)} fill={`url(#${id}dark)`} stroke={LOC.dark.line} strokeWidth={4} />
        <RWin x={110} y={-404} w={150} h={110} r={18} id={id} k="c" />
        {/* platforma și apărătoarea din față */}
        <rect x={-350} y={-166} width={680} height={34} rx={8} fill={`url(#${id}dark)`} stroke={LOC.dark.line} strokeWidth={3} />
        <path d="M -350 -132 L -300 -132 L -300 -24 L -400 -24 Z" fill={`url(#${id}gold)`} stroke={LOC.gold.line} strokeWidth={4} strokeLinejoin="round" />
        {[-370, -350, -330].map((x) => <path key={x} d={`M ${x + 20} -128 L ${x} -28`} stroke={LOC.gold.line} strokeWidth={3} opacity={0.6} />)}
        <Headlight x={-338} y={-196} r={18} p={p} id={id} />
        <Gloss x={-160} y={-318} rx={120} ry={11} rot={0} soft={`${id}-soft`} op={0.55} dot={false} />
      </g>
      <Wheel x={-250} r={46} spin={sp * 1.5} rim="#E8333E" hub="#FFC83A" />
      {[-110, 40, 190].map((x) => <Wheel key={x} x={x} r={72} spin={sp} rim="#E8333E" hub="#FFC83A" spokes={8} />)}
      {/* biela: leagă roțile mari și se mișcă odată cu ele */}
      <path d={`M ${-110 + crank[0]} ${-72 + crank[1]} L ${190 + crank[0]} ${-72 + crank[1]}`} stroke="#8A96A8" strokeWidth={12} strokeLinecap="round" />
      {[-110, 40, 190].map((x) => <circle key={x} cx={x + crank[0]} cy={-72 + crank[1]} r={8} fill="#D6DDE6" stroke="#5A6474" strokeWidth={2} />)}
    </g>
  );
};

// —— AVIONUL ——
const AIR: Record<string, Pal> = {
  body: { hi: "#FFFFFF", base: "#F2F6FB", lo: "#CCD8E6", line: "#3E4A6A" },
  blue: { hi: "#8AB4FF", base: "#3B7BFF", lo: "#2456C8", line: "#12307A" },
  glass: GLASS,
  metal: { hi: "#F2F5F8", base: "#C8D0DA", lo: "#98A4B4", line: "#4A5468" },
};
export const Airplane: React.FC<Pose> = (p) => {
  const id = p.id;
  const sp = spinOf(p, 16);
  const body = "M -380 -236 Q -380 -300 -300 -306 L 250 -306 L 330 -330 L 380 -330 L 372 -250 Q 360 -170 300 -168 L -300 -166 Q -380 -172 -380 -236 Z";
  return (
    <g>
      <Defs id={id} pal={AIR} />
      <defs>
        <clipPath id={`${id}bc`}><path d={body} /></clipPath>
      </defs>
      <g transform={`translate(0 ${rumble(p)})`}>
        {/* aripa și stabilizatorul din spate (partea dinspre noi e desenată după fuselaj) */}
        <path d="M 250 -300 L 300 -440 L 362 -440 L 372 -300 Z" fill={`url(#${id}blue)`} stroke={AIR.blue.line} strokeWidth={5} strokeLinejoin="round" />
        {/* trenul de aterizare */}
        <path d="M -250 -168 L -250 -50 M 40 -168 L 40 -60" stroke="#5A6474" strokeWidth={12} strokeLinecap="round" />
        <path d={body} fill={`url(#${id}body)`} stroke={AIR.body.line} strokeWidth={5} strokeLinejoin="round" />
        <g clipPath={`url(#${id}bc)`}>
          <rect x={-400} y={-214} width={800} height={18} fill={`url(#${id}blue)`} />
          <rect x={-400} y={-190} width={800} height={30} fill={AIR.body.lo} opacity={0.5} />
        </g>
        <Win d="M -366 -250 Q -356 -290 -316 -294 L -290 -294 L -300 -250 Z" id={id} k="c" />
        {Array.from({ length: 9 }, (_, i) => -230 + i * 52).map((x) => (
          <g key={x}>
            <ellipse cx={x} cy={-262} rx={14} ry={18} fill={`url(#${id}glass)`} stroke={GLASS.line} strokeWidth={3} />
            <ellipse cx={x - 4} cy={-268} rx={4} ry={6} fill="#fff" opacity={0.7} />
          </g>
        ))}
        <path d="M -270 -298 L -270 -176" stroke={AIR.body.line} strokeWidth={3} opacity={0.4} />
        <path d="M 290 -250 L 400 -262 L 404 -238 L 300 -226 Z" fill={`url(#${id}blue)`} stroke={AIR.blue.line} strokeWidth={4} strokeLinejoin="round" />
        {/* aripa dinspre noi și motorul de sub ea */}
        <path d="M -40 -200 L 60 -200 L 230 -120 L 180 -110 Z" fill={`url(#${id}metal)`} stroke={AIR.metal.line} strokeWidth={4} strokeLinejoin="round" />
        <path d={rr(-10, -164, 120, 50, 24)} fill={`url(#${id}metal)`} stroke={AIR.metal.line} strokeWidth={4} />
        <ellipse cx={-6} cy={-139} rx={10} ry={22} fill="#5A6474" />
        <Gloss x={-120} y={-296} rx={160} ry={8} rot={0} soft={`${id}-soft`} op={0.6} dot={false} />
      </g>
      <Wheel x={-250} r={30} spin={sp} />
      <Wheel x={40} r={36} spin={sp} />
    </g>
  );
};

// —— ELICOPTERUL ——
const HEL: Record<string, Pal> = {
  body: { hi: "#FFC48A", base: "#FF8A2A", lo: "#E0661A", line: "#8A3A06" },
  glass: GLASS,
  metal: { hi: "#F2F5F8", base: "#C8D0DA", lo: "#98A4B4", line: "#4A5468" },
};
export const Helicopter: React.FC<Pose> = (p) => {
  const id = p.id;
  const hover = clamp(p.walk, 0, 1);
  const lift = -26 * hover - 6 * hover * Math.sin(p.f * 0.2);
  const blade = Math.cos(p.f * 0.9);
  const tailSpin = p.f * 40;
  return (
    <g>
      <Defs id={id} pal={HEL} />
      <g transform={`translate(0 ${lift.toFixed(2)}) rotate(${(-4 * hover).toFixed(2)} 0 -200)`}>
        {/* coada */}
        <path d={tube(bez([[60, -230], [180, -248], [280, -262], [360, -282]], 10), 70, 30)} fill={`url(#${id}body)`} stroke={HEL.body.line} strokeWidth={5} strokeLinejoin="round" />
        <path d="M 336 -286 L 372 -360 L 396 -360 L 380 -280 Z" fill={`url(#${id}body)`} stroke={HEL.body.line} strokeWidth={4} strokeLinejoin="round" />
        <g transform={`translate(380 -300) rotate(${tailSpin.toFixed(1)})`}>
          <circle r={40} fill="#C8D0DA" opacity={0.25} />
          <path d="M -40 0 L 40 0" stroke="#5A6474" strokeWidth={8} strokeLinecap="round" />
        </g>
        {/* tălpile */}
        <path d="M -150 -100 L -170 -30 M 60 -100 L 80 -30" stroke="#5A6474" strokeWidth={10} strokeLinecap="round" />
        <path d="M -250 -30 Q -260 -20 -240 -16 L 150 -16" stroke="#5A6474" strokeWidth={12} fill="none" strokeLinecap="round" />
        {/* cabina */}
        <path d={oval(-50, -210, 190, 126, 22, 0.04)} fill={`url(#${id}body)`} stroke={HEL.body.line} strokeWidth={5} />
        <Win d="M -236 -200 Q -230 -300 -120 -318 L -60 -320 L -60 -200 Z" id={id} k="w" />
        <path d="M -200 -232 L -150 -306 L -130 -306 L -180 -232 Z" fill="#fff" opacity={0.5} />
        <rect x={-240} y={-160} width={380} height={18} fill="#FFFFFF" opacity={0.85} />
        <RWin x={-36} y={-300} w={86} h={74} r={14} id={id} k="s" />
        <Gloss x={60} y={-300} rx={50} ry={12} rot={10} soft={`${id}-soft`} op={0.55} />
        {/* rotorul mare */}
        <rect x={-62} y={-366} width={24} height={34} rx={6} fill={`url(#${id}metal)`} stroke={HEL.metal.line} strokeWidth={3} />
        <ellipse cx={-50} cy={-372} rx={300} ry={14} fill="#C8D0DA" opacity={0.2} />
        <path d={`M ${-50 - 300 * blade} -372 L ${-50 + 300 * blade} -372`} stroke="#4A5468" strokeWidth={12} strokeLinecap="round" />
        <circle cx={-50} cy={-372} r={14} fill={`url(#${id}metal)`} stroke={HEL.metal.line} strokeWidth={3} />
      </g>
    </g>
  );
};

// —— BARCA CU PÂNZE (plutește pe valul ei) ——
const SAIL: Record<string, Pal> = {
  hull: { hi: "#FF8A8E", base: "#F2353E", lo: "#C01E2A", line: "#7A0E16" },
  sail: { hi: "#FFFFFF", base: "#F8FAFC", lo: "#D6DEE8", line: "#5A6474" },
  wave: { hi: "#BFEFFF", base: "#5CC8F0", lo: "#2E9AD2", line: "#1E6E9E" },
  wood: { hi: "#E2B070", base: "#B07A44", lo: "#8A5A2A", line: "#5A3A18" },
};
export const Sailboat: React.FC<Pose> = (p) => {
  const id = p.id;
  const bob = 6 * Math.sin(p.f * 0.12);
  const tilt = 3 * Math.sin(p.f * 0.09 + 1);
  const wv = (x: number, ph: number) => -70 + 10 * Math.sin(x * 0.03 + p.f * 0.2 + ph);
  const wave = `M -340 0 L -340 ${wv(-340, 0).toFixed(1)} ${Array.from({ length: 35 }, (_, i) => -340 + i * 20).map((x) => `L ${x} ${wv(x, 0).toFixed(1)}`).join(" ")} L 340 0 Z`;
  const flag = 8 * Math.sin(p.f * 0.4);
  return (
    <g>
      <Defs id={id} pal={SAIL} />
      <g transform={`translate(0 ${bob.toFixed(2)}) rotate(${tilt.toFixed(2)} 0 -100)`}>
        <path d="M 10 -500 L 10 -110" stroke={SAIL.wood.line} strokeWidth={16} strokeLinecap="round" />
        <path d="M 10 -500 L 10 -110" stroke={SAIL.wood.base} strokeWidth={9} strokeLinecap="round" />
        <path d={`M 14 -510 L 74 ${-494 + flag} L 14 -476 Z`} fill="#F2353E" stroke="#7A0E16" strokeWidth={3} strokeLinejoin="round" />
        {/* pânza mare și cea din față */}
        <path d="M 24 -486 Q 150 -330 236 -150 L 24 -150 Z" fill={`url(#${id}sail)`} stroke={SAIL.sail.line} strokeWidth={4} strokeLinejoin="round" />
        <path d="M 24 -250 Q 110 -240 180 -230 L 210 -190 L 24 -196 Z" fill="#3B7BFF" opacity={0.85} />
        <path d="M -4 -462 Q -110 -320 -200 -170 L -4 -170 Z" fill={`url(#${id}sail)`} stroke={SAIL.sail.line} strokeWidth={4} strokeLinejoin="round" />
        <path d="M 24 -150 L 250 -150" stroke={SAIL.wood.line} strokeWidth={10} strokeLinecap="round" />
        {/* corpul bărcii */}
        <path d="M -270 -150 L 290 -150 Q 270 -80 200 -60 L -190 -60 Q -250 -80 -270 -150 Z" fill={`url(#${id}hull)`} stroke={SAIL.hull.line} strokeWidth={5} strokeLinejoin="round" />
        <path d="M -262 -132 L 284 -132" stroke="#FFFFFF" strokeWidth={10} opacity={0.9} />
        {[-140, -40, 60, 160].map((x) => (
          <g key={x}>
            <circle cx={x} cy={-100} r={14} fill={`url(#${id}sail)`} stroke={SAIL.hull.line} strokeWidth={3} />
            <circle cx={x - 4} cy={-104} r={4} fill="#fff" />
          </g>
        ))}
        <Gloss x={-120} y={-140} rx={80} ry={6} rot={0} soft={`${id}-soft`} op={0.5} dot={false} />
      </g>
      <path d={wave} fill={`url(#${id}wave)`} stroke={SAIL.wave.line} strokeWidth={4} strokeLinejoin="round" opacity={0.95} />
      {[-240, -80, 90, 240].map((x, i) => (
        <path key={x} d={`M ${x - 26} ${-40 + (i % 2) * 14} Q ${x} ${-52 + (i % 2) * 14} ${x + 26} ${-40 + (i % 2) * 14}`} stroke="#FFFFFF" strokeWidth={5} fill="none" strokeLinecap="round" opacity={0.8} />
      ))}
    </g>
  );
};

// —— BICICLETA ——
const BIK: Record<string, Pal> = {
  frame: { hi: "#9EF0E6", base: "#22B8A8", lo: "#138A7E", line: "#0A5A52" },
  bell: { hi: "#FFF6C0", base: "#FFD43B", lo: "#E0A812", line: "#8A6000" },
  basket: { hi: "#F2C890", base: "#D8A266", lo: "#B07A44", line: "#7A4E22" },
};
export const Bicycle: React.FC<Pose> = (p) => {
  const id = p.id;
  const sp = spinOf(p, 12);
  const A: V2 = [-210, -128];
  const B: V2 = [210, -128];
  const BB: V2 = [10, -130];
  const H: V2 = [-150, -330];
  const S: V2 = [70, -330];
  const ca = (sp * 1.4 * Math.PI) / 180;
  const ped: V2 = [BB[0] + Math.cos(ca) * 46, BB[1] + Math.sin(ca) * 46];
  const ped2: V2 = [BB[0] - Math.cos(ca) * 46, BB[1] - Math.sin(ca) * 46];
  const ring = p.act > 0.08 ? Math.sin(p.f * 1.6) * 12 * p.act : 0;
  const tubeLine = (a: V2, b: V2, w: number) => (
    <g>
      <path d={`M ${a[0]} ${a[1]} L ${b[0]} ${b[1]}`} stroke={BIK.frame.line} strokeWidth={w + 6} strokeLinecap="round" />
      <path d={`M ${a[0]} ${a[1]} L ${b[0]} ${b[1]}`} stroke={`url(#${id}frameL)`} strokeWidth={w} strokeLinecap="round" />
    </g>
  );
  const spokeWheel = (c: V2) => (
    <g transform={`translate(${c[0]} ${c[1]}) rotate(${sp.toFixed(1)})`}>
      <circle r={128} fill="none" stroke={TIRE} strokeWidth={20} />
      <circle r={116} fill="none" stroke="#C8D0DA" strokeWidth={5} />
      {Array.from({ length: 12 }, (_, i) => <path key={i} d="M 0 0 L 0 -114" stroke="#A8B4C4" strokeWidth={3} transform={`rotate(${i * 30})`} />)}
      <circle r={14} fill="#C8D0DA" stroke="#5A6474" strokeWidth={3} />
    </g>
  );
  return (
    <g>
      <Defs id={id} pal={BIK} />
      <defs>
        <linearGradient id={`${id}frameL`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={BIK.frame.hi} />
          <stop offset="0.5" stopColor={BIK.frame.base} />
          <stop offset="1" stopColor={BIK.frame.lo} />
        </linearGradient>
      </defs>
      {spokeWheel(A)}
      {spokeWheel(B)}
      {/* lanțul */}
      <path d={`M ${BB[0]} ${BB[1] - 26} L ${B[0]} ${B[1] - 14} M ${BB[0]} ${BB[1] + 26} L ${B[0]} ${B[1] + 14}`} stroke="#5A6474" strokeWidth={5} />
      <circle cx={B[0]} cy={B[1]} r={16} fill="none" stroke="#5A6474" strokeWidth={5} />
      {tubeLine(B, S, 16)}
      {tubeLine(B, BB, 16)}
      {tubeLine(BB, S, 20)}
      {tubeLine(BB, H, 22)}
      {tubeLine([H[0] + 4, H[1] + 10], [S[0], S[1] + 4], 18)}
      {tubeLine(H, A, 16)}
      {/* șaua, ghidonul, clopoțelul, coșul */}
      <path d={`M ${S[0]} ${S[1]} L ${S[0] - 6} ${S[1] - 40}`} stroke="#8A96A8" strokeWidth={10} strokeLinecap="round" />
      <path d={`M ${S[0] - 56} ${S[1] - 46} Q ${S[0] - 10} ${S[1] - 66} ${S[0] + 40} ${S[1] - 44} Q ${S[0] - 10} ${S[1] - 30} ${S[0] - 56} ${S[1] - 46} Z`} fill="#3E3A46" stroke="#1E1A26" strokeWidth={3} />
      <path d={`M ${H[0]} ${H[1]} L ${H[0] - 6} ${H[1] - 60} Q ${H[0] + 30} ${H[1] - 74} ${H[0] + 56} ${H[1] - 60}`} stroke="#8A96A8" strokeWidth={10} fill="none" strokeLinecap="round" />
      <rect x={H[0] + 44} y={H[1] - 70} width={34} height={20} rx={8} fill="#3E3A46" />
      <g transform={`rotate(${ring.toFixed(1)} ${H[0] + 20} ${H[1] - 66})`}>
        <path d={`M ${H[0] + 6} ${H[1] - 66} Q ${H[0] + 8} ${H[1] - 94} ${H[0] + 22} ${H[1] - 96} Q ${H[0] + 36} ${H[1] - 94} ${H[0] + 38} ${H[1] - 66} Z`} fill={`url(#${id}bell)`} stroke={BIK.bell.line} strokeWidth={3} />
        <circle cx={H[0] + 22} cy={H[1] - 100} r={4} fill={BIK.bell.base} stroke={BIK.bell.line} strokeWidth={2} />
      </g>
      {p.act > 0.08
        ? [[-30, -40], [0, -54], [30, -40]].map(([dx, dy], i) => (
            <path key={i} d={`M ${H[0] + 22 + dx * 0.6} ${H[1] - 100 + dy * 0.5} L ${H[0] + 22 + dx} ${H[1] - 100 + dy}`} stroke="#FFC83A" strokeWidth={5} strokeLinecap="round" opacity={p.act} />
          ))
        : null}
      <path d={`M ${H[0] - 120} ${H[1] - 50} L ${H[0] - 10} ${H[1] - 50} L ${H[0] - 26} ${H[1] + 30} L ${H[0] - 104} ${H[1] + 30} Z`} fill={`url(#${id}basket)`} stroke={BIK.basket.line} strokeWidth={4} strokeLinejoin="round" />
      {[-100, -80, -60, -40].map((x) => <path key={x} d={`M ${H[0] + x} ${H[1] - 48} L ${H[0] + x + 4} ${H[1] + 28}`} stroke={BIK.basket.line} strokeWidth={2.5} opacity={0.5} />)}
      {[[-96, -66, "#FF6F8E"], [-66, -80, "#FFD43B"], [-36, -64, "#B98CFF"]].map(([dx, dy, c], i) => (
        <g key={i} transform={`translate(${H[0] + Number(dx)} ${H[1] + Number(dy)})`}>
          {[0, 72, 144, 216, 288].map((a) => <ellipse key={a} cx={0} cy={-9} rx={7} ry={10} fill={String(c)} stroke="#8A3A5A" strokeWidth={1.5} transform={`rotate(${a})`} />)}
          <circle r={5} fill="#FFF6C0" />
        </g>
      ))}
      {/* pedalele */}
      <circle cx={BB[0]} cy={BB[1]} r={30} fill="#D6DDE6" stroke="#5A6474" strokeWidth={4} />
      {[ped, ped2].map(([x, y], i) => (
        <g key={i}>
          <path d={`M ${BB[0]} ${BB[1]} L ${x} ${y}`} stroke="#5A6474" strokeWidth={10} strokeLinecap="round" />
          <rect x={x - 22} y={y - 7} width={44} height={14} rx={5} fill="#3E3A46" />
        </g>
      ))}
    </g>
  );
};

export const VEHICLES: Record<string, React.FC<Pose>> = {
  "fire-engine": FireEngine,
  "police-car": PoliceCar,
  ambulance: Ambulance,
  bus: Bus,
  tractor: Tractor,
  locomotive: Locomotive,
  airplane: Airplane,
  helicopter: Helicopter,
  sailboat: Sailboat,
  bicycle: Bicycle,
};
