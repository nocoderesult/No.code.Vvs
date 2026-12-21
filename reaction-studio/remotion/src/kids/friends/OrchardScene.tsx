import React from "react";
import { Band, cloud, oval, SceneSvg, WIDE_CLOUDS, WIDE_SUN, wideDrift } from "./kit";

// Fundalul livezii, desenat de noi: o livadă primăvara, cu pomii înfloriți. Cer senin, soarele în dreapta, nori,
// dealuri cu rânduri de pomi, un gard de lemn cu poarta deschisă spre cărare, doi pomi mari înfloriți pe margini
// (cu petale care cad), un coș gol cu ștergar, o scară sprijinită de pom, fluturi, păpădii și margarete.
// Fără fructe în decor: fructele sunt chiar prietenii pe care îi ghicim („Ce e asta?”).
// Mișcare puțină: norii, petalele, fluturii și coroanele pomilor.
// Geometria cărării e aceeași ca la fermă (ParadeShow): linia orizontului 760, locul din față la y = 1372.

const HORIZON = 760;
const FRONT_Y = 1372;
const HALF = 350;
const edge = (y: number, sd: number) => 540 + sd * HALF * Math.max(0, (y - HORIZON) / (FRONT_Y - HORIZON));
const rnd = (n: number) => (((Math.sin(n * 12.9898) * 43758.5453) % 1) + 1) % 1;

const Cloud: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={cloud(0, 0, 120, 54, 5, 0.3)} fill="url(#orCloud)" />
    <path d={cloud(44, 8, 70, 40, 4, 0.3)} fill="url(#orCloud)" />
  </g>
);

// o floare de măr: cinci petale albe-roz și mijlocul galben
const Blossom: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[0, 72, 144, 216, 288].map((a) => (
      <ellipse key={a} cx={0} cy={-9} rx={7} ry={10} fill="#FFFFFF" stroke="#F2A6C2" strokeWidth={1.6} transform={`rotate(${a})`} />
    ))}
    <circle r={4.5} fill="#FFD84A" />
  </g>
);

// pomul mare, înflorit
const BlossomTree: React.FC<{ x: number; y: number; s: number; f: number; ph: number; flip?: boolean }> = ({ x, y, s, f, ph, flip }) => {
  const sw = 1.2 * Math.sin(f * 0.04 + ph);
  const flowers = Array.from({ length: 22 }, (_, i) => {
    const a = rnd(i + ph * 10) * Math.PI * 2;
    const r = Math.sqrt(rnd(i * 3 + ph * 7)) * 0.9;
    return [Math.cos(a) * 190 * r, -340 + Math.sin(a) * 120 * r, 0.9 + 0.5 * rnd(i + 40)];
  });
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      <path d="M -34 0 C -26 -80 -34 -160 -64 -236 L -24 -244 C -8 -190 4 -180 18 -240 L 56 -230 C 36 -156 30 -76 36 0 Z" fill="url(#orTrunk)" stroke="#6E4A26" strokeWidth={5} strokeLinejoin="round" />
      <path d="M -8 -120 Q -60 -150 -96 -196" stroke="#8A5E34" strokeWidth={16} fill="none" strokeLinecap="round" />
      <g transform={`rotate(${sw.toFixed(2)} 0 -260)`}>
        <path d={cloud(0, -336, 200, 130, 9, 0.17)} fill="url(#orBloomB)" stroke="#D97EA2" strokeWidth={5} />
        <path d={cloud(-92, -392, 112, 80, 6, 0.2)} fill="url(#orBloomA)" stroke="#D97EA2" strokeWidth={4} />
        <path d={cloud(96, -402, 104, 76, 6, 0.2)} fill="url(#orBloomA)" stroke="#D97EA2" strokeWidth={4} />
        <path d={cloud(0, -440, 96, 64, 5, 0.2)} fill="url(#orBloomA)" stroke="#D97EA2" strokeWidth={4} />
        {[[-140, -300], [130, -296], [-30, -250], [60, -470]].map(([lx, ly], i) => (
          <ellipse key={`l${i}`} cx={lx} cy={ly} rx={22} ry={11} fill="#8ED46A" stroke="#4E9A3E" strokeWidth={2.5} transform={`rotate(${i * 40 - 30} ${lx} ${ly})`} />
        ))}
        {flowers.map(([fx, fy, fs], i) => <Blossom key={i} x={fx} y={fy} s={fs} />)}
      </g>
    </g>
  );
};

// petalele care cad încet, legănându-se
const Petals: React.FC<{ f: number; x0: number; x1: number; y0: number; n: number; seed: number }> = ({ f, x0, x1, y0, n, seed }) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const t = (((f * 0.0035 * (0.7 + 0.6 * rnd(seed + i)) + rnd(seed * 5 + i)) % 1) + 1) % 1;
      const x = x0 + (x1 - x0) * rnd(seed * 9 + i) + 40 * Math.sin(f * 0.04 + i * 1.7) + t * 60;
      const y = y0 + t * 760;
      const op = Math.min(1, t * 8) * Math.min(1, (1 - t) * 5);
      return <ellipse key={i} cx={x} cy={y} rx={7} ry={4.5} fill="#FFC6DA" stroke="#F08AB0" strokeWidth={1.2} opacity={op} transform={`rotate(${(f * 2 + i * 40) % 360} ${x} ${y})`} />;
    })}
  </g>
);

// un fluture care dă din aripi și zboară în bucle
const Butterfly: React.FC<{ f: number; cx: number; cy: number; rx: number; ry: number; ph: number; c: string; line: string }> = ({ f, cx, cy, rx, ry, ph, c, line }) => {
  const x = cx + rx * Math.sin(f * 0.012 + ph);
  const y = cy + ry * Math.sin(f * 0.024 + ph * 2);
  const flap = 0.35 + 0.65 * Math.abs(Math.sin(f * 0.32 + ph));
  return (
    <g transform={`translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(8 * Math.cos(f * 0.012 + ph)).toFixed(1)})`}>
      <g transform={`scale(${flap.toFixed(3)} 1)`}>
        <path d="M 0 0 C -30 -40 -50 -16 -36 4 C -50 20 -30 36 0 6 Z" fill={c} stroke={line} strokeWidth={2.5} />
        <path d="M 0 0 C 30 -40 50 -16 36 4 C 50 20 30 36 0 6 Z" fill={c} stroke={line} strokeWidth={2.5} />
        <circle cx={-24} cy={-10} r={5} fill="#fff" opacity={0.7} />
        <circle cx={24} cy={-10} r={5} fill="#fff" opacity={0.7} />
      </g>
      <ellipse cx={0} cy={4} rx={4} ry={14} fill="#4A3552" />
      <path d="M -2 -8 Q -8 -22 -14 -24 M 2 -8 Q 8 -22 14 -24" stroke="#4A3552" strokeWidth={2} fill="none" strokeLinecap="round" />
    </g>
  );
};

// un rând de pomișori în depărtare (unii înfloriți)
const Grove: React.FC<{ y: number; r: number; seed: number }> = ({ y, r, seed }) => {
  const parts: React.ReactNode[] = [];
  for (let i = 0, x = -40; x < 1140; i++, x += r * 2.3) {
    const k = 0.8 + 0.35 * rnd(i + seed * 31);
    const pink = rnd(i * 7 + seed) > 0.45;
    parts.push(
      <g key={i}>
        <rect x={x - 4} y={y - r * 0.4} width={8} height={r * 0.9} fill="#9A7A5A" />
        <circle cx={x} cy={y - r * k} r={r * k} fill={pink ? "#F6CFE0" : "#A8D89A"} />
        <circle cx={x - r * 0.3} cy={y - r * k * 1.3} r={r * k * 0.35} fill="#FFFFFF" opacity={0.5} />
      </g>,
    );
  }
  return <g>{parts}</g>;
};

const Daisy: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M 0 0 L 0 34" stroke="#4E9A3E" strokeWidth={4} strokeLinecap="round" />
    {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => (
      <ellipse key={a} cx={0} cy={-11} rx={6} ry={11} fill="#FFFFFF" stroke="#D8D2E2" strokeWidth={1.5} transform={`rotate(${a})`} />
    ))}
    <circle r={7} fill="#FFD43B" stroke="#D9A21E" strokeWidth={2} />
  </g>
);

// păpădia: o floare galbenă cu multe petale subțiri
const Dandelion: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M 0 0 L 0 40" stroke="#4E9A3E" strokeWidth={4} strokeLinecap="round" />
    <path d="M 0 30 Q -16 22 -22 8 Q -8 14 0 24" fill="#6CBF57" stroke="#3E8E3A" strokeWidth={1.5} />
    {Array.from({ length: 14 }, (_, i) => (
      <ellipse key={i} cx={0} cy={-10} rx={3.5} ry={11} fill="#FFD43B" stroke="#E0A812" strokeWidth={1} transform={`rotate(${i * (360 / 14)})`} />
    ))}
    <circle r={6} fill="#FFB81E" />
  </g>
);

// coșul de nuiele, gol, cu un ștergar în carouri
const Basket: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -64 -70 Q 0 -170 64 -70" stroke="#8A5E34" strokeWidth={10} fill="none" strokeLinecap="round" />
    <path d="M -74 -70 L 74 -70 L 60 0 L -60 0 Z" fill="url(#orBasket)" stroke="#7A4E22" strokeWidth={4} strokeLinejoin="round" />
    {[-52, -32, -12, 8, 28, 48].map((bx) => <path key={bx} d={`M ${bx} -66 L ${bx * 0.84} -4`} stroke="#9A6A34" strokeWidth={3} opacity={0.6} />)}
    {[-48, -26].map((by) => <path key={by} d={`M ${-72 - by * 0.2} ${by} L ${72 + by * 0.2} ${by}`} stroke="#9A6A34" strokeWidth={3} opacity={0.6} />)}
    <path d="M -70 -74 L -40 -96 L 50 -92 L 72 -72 Z" fill="#FFFFFF" stroke="#C93E52" strokeWidth={3} strokeLinejoin="round" />
    {[-44, -20, 4, 28].map((cx) => <rect key={cx} x={cx} y={-92} width={10} height={18} fill="#F26A7E" opacity={0.85} />)}
  </g>
);

const Ladder: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s}) rotate(14)`}>
    <path d="M -34 0 L -30 -260 M 34 0 L 30 -260" stroke="#B07A44" strokeWidth={12} strokeLinecap="round" />
    {[-40, -90, -140, -190, -236].map((ry) => <path key={ry} d={`M -32 ${ry} L 32 ${ry}`} stroke="#C8925C" strokeWidth={9} strokeLinecap="round" />)}
  </g>
);

const Fence: React.FC<{ x0: number; x1: number; y: number; h: number }> = ({ x0, x1, y, h }) => {
  const posts: number[] = [];
  for (let x = x0; x <= x1; x += 44) posts.push(x);
  return (
    <g>
      <rect x={x0 - 6} y={y - h * 0.72} width={x1 - x0 + 12} height={7} rx={3} fill="#E2B98A" stroke="#A8784A" strokeWidth={2} />
      <rect x={x0 - 6} y={y - h * 0.36} width={x1 - x0 + 12} height={7} rx={3} fill="#E2B98A" stroke="#A8784A" strokeWidth={2} />
      {posts.map((px) => (
        <path key={px} d={`M ${px - 6} ${y} L ${px - 6} ${y - h + 6} L ${px} ${y - h} L ${px + 6} ${y - h + 6} L ${px + 6} ${y} Z`} fill="#F2D2A8" stroke="#A8784A" strokeWidth={2} strokeLinejoin="round" />
      ))}
    </g>
  );
};

const FlowerBush: React.FC<{ x: number; y: number; s: number; flip?: boolean; c: string; line: string }> = ({ x, y, s, flip, c, line }) => (
  <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
    <path d={cloud(0, -70, 150, 90, 7, 0.22)} fill="url(#orBushB)" stroke="#2F7A33" strokeWidth={5} />
    <path d={cloud(-40, -110, 90, 60, 5, 0.22)} fill="url(#orBushA)" stroke="#2F7A33" strokeWidth={4} />
    {[[-80, -70], [-20, -40], [40, -96], [80, -50], [-60, -130], [10, -140], [100, -110]].map(([bx, by], i) => (
      <g key={i} transform={`translate(${bx} ${by})`}>
        {[0, 72, 144, 216, 288].map((a) => <ellipse key={a} cx={0} cy={-8} rx={6} ry={9} fill={c} stroke={line} strokeWidth={1.5} transform={`rotate(${a})`} />)}
        <circle r={4} fill="#FFD84A" />
      </g>
    ))}
  </g>
);

export const OrchardScene: React.FC<{ f: number; wide?: boolean }> = ({ f, wide }) => {
  const drift = (sp: number, x0: number) => ((x0 + f * sp + 300) % 1680) - 300;
  const pathD = `M ${edge(790, -1)} 790 L ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940 L ${edge(1940, -1)} 1940 Z`;
  return (
    <SceneSvg wide={wide}>
      <defs>
        <linearGradient id="orSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#86D0F2" />
          <stop offset="0.6" stopColor="#CDEFF8" />
          <stop offset="1" stopColor="#FFF4E2" />
        </linearGradient>
        <radialGradient id="orCloud" cx="0.4" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#E8F4F8" />
        </radialGradient>
        <radialGradient id="orSun" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF7C2" />
          <stop offset="0.55" stopColor="#FFE27A" />
          <stop offset="1" stopColor="#FFC83A" />
        </radialGradient>
        <radialGradient id="orGlow" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF6C8" stopOpacity="0.85" />
          <stop offset="1" stopColor="#FFF6C8" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="orHill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#BCE6B0" />
          <stop offset="1" stopColor="#A2D896" />
        </linearGradient>
        <linearGradient id="orGrass" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#A6DC78" />
          <stop offset="0.5" stopColor="#86CC62" />
          <stop offset="1" stopColor="#6CBC50" />
        </linearGradient>
        <linearGradient id="orPath" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F2DDB0" />
          <stop offset="1" stopColor="#E3C087" />
        </linearGradient>
        <linearGradient id="orTrunk" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#C8925C" />
          <stop offset="1" stopColor="#9A6A3C" />
        </linearGradient>
        <radialGradient id="orBloomA" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#FFF0F6" />
          <stop offset="1" stopColor="#FBC4DA" />
        </radialGradient>
        <radialGradient id="orBloomB" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#FFE2EE" />
          <stop offset="1" stopColor="#F4A8C8" />
        </radialGradient>
        <radialGradient id="orBushA" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#9EDB78" />
          <stop offset="1" stopColor="#5DB04C" />
        </radialGradient>
        <radialGradient id="orBushB" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#86CC66" />
          <stop offset="1" stopColor="#469A3E" />
        </radialGradient>
        <linearGradient id="orBasket" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#E2B070" />
          <stop offset="1" stopColor="#B8803E" />
        </linearGradient>
      </defs>
      <Band wide={wide}>
        <rect width={1080} height={1920} fill="url(#orSky)" />
      </Band>
      {wide ? (
        <>
          <circle cx={WIDE_SUN[0]} cy={WIDE_SUN[1]} r={170} fill="url(#orGlow)" />
          <circle cx={WIDE_SUN[0]} cy={WIDE_SUN[1]} r={66} fill="url(#orSun)" />
          {WIDE_CLOUDS.map(([x0, y, sc, v], i) => (
            <Cloud key={i} x={wideDrift(f, v, x0)} y={y} s={sc} />
          ))}
        </>
      ) : (
        <>
          <circle cx={975} cy={110} r={170} fill="url(#orGlow)" />
          <circle cx={975} cy={110} r={66} fill="url(#orSun)" />
          <Cloud x={drift(0.2, 260)} y={160} s={0.85} />
          <Cloud x={drift(0.15, 900)} y={600} s={0.7} />
        </>
      )}
      {/* dealurile cu rânduri de pomișori */}
      <Band wide={wide}>
        <path d="M -40 760 C 140 640 320 620 480 690 C 620 630 800 610 940 670 C 1020 650 1070 660 1120 690 L 1120 900 L -40 900 Z" fill="url(#orHill)" />
        <Grove y={740} r={20} seed={2} />
        <Grove y={772} r={26} seed={7} />
      </Band>
      {/* iarba și cărarea */}
      <Band wide={wide}>
        <path d="M -40 790 C 300 778 780 778 1120 790 L 1120 1940 L -40 1940 Z" fill="url(#orGrass)" />
      </Band>
      <Fence x0={wide ? -780 : -10} x1={edge(830, -1) - 24} y={830} h={58} />
      <Fence x0={edge(830, 1) + 24} x1={wide ? 1860 : 1100} y={830} h={58} />
      <path d={pathD} fill="url(#orPath)" />
      <path d={`M ${edge(790, -1)} 790 L ${edge(1940, -1)} 1940`} stroke="#CFA66A" strokeWidth={6} opacity={0.55} />
      <path d={`M ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940`} stroke="#CFA66A" strokeWidth={6} opacity={0.55} />
      <path d={`M ${540 - (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(1940, 1) - 540) * 0.38} 1940 L ${540 - (edge(1940, 1) - 540) * 0.38} 1940 Z`} fill="#FFF6DE" opacity={0.35} />
      {[[470, 1010, 0.5], [640, 1200, 0.6], [400, 1500, 0.8], [700, 1690, 0.9]].map(([x, y, s]) => (
        <ellipse key={x} cx={x} cy={y} rx={14 * s} ry={7 * s} fill="#D2AE74" opacity={0.6} />
      ))}
      {/* pomii mari înfloriți, coșul și scara */}
      {wide ? (
        <>
          {/* pe lat, livada continuă pe margini */}
          <BlossomTree x={-610} y={960} s={0.62} f={f} ph={1.1} flip />
          <BlossomTree x={1690} y={955} s={0.6} f={f} ph={3.3} />
          <BlossomTree x={-330} y={1010} s={0.84} f={f} ph={0.6} />
          <BlossomTree x={1420} y={1000} s={0.8} f={f} ph={2.9} flip />
          <Petals f={f} x0={-640} x1={-240} y0={600} n={8} seed={13} />
          <Petals f={f} x0={1320} x1={1720} y0={600} n={8} seed={17} />
          <Butterfly f={f} cx={-380} cy={1160} rx={120} ry={46} ph={1.2} c="#FFB3C7" line="#D9708F" />
          <Butterfly f={f} cx={1480} cy={1180} rx={110} ry={50} ph={3.6} c="#C9B6FF" line="#7A50C9" />
        </>
      ) : null}
      <BlossomTree x={110} y={1060} s={1.02} f={f} ph={0} />
      <BlossomTree x={975} y={1030} s={0.92} f={f} ph={2.3} flip />
      <Ladder x={860} y={1040} s={0.92} />
      <Basket x={270} y={1100} s={0.9} />
      <Petals f={f} x0={-20} x1={320} y0={640} n={9} seed={3} />
      <Petals f={f} x0={760} x1={1080} y0={620} n={8} seed={9} />
      <Butterfly f={f} cx={300} cy={930} rx={120} ry={40} ph={0} c="#FFE066" line="#D0A010" />
      <Butterfly f={f} cx={780} cy={880} rx={100} ry={50} ph={2.4} c="#9FD4FF" line="#4A8AC8" />
      {/* flori pe lângă cărare */}
      {[[200, 1230, 1], [890, 1210, 1.05], [330, 1350, 1.1], [760, 1380, 1.1]].map(([x, y, s], i) => (
        <Daisy key={`d${i}`} x={x} y={y} s={s} />
      ))}
      {[[120, 1180, 1.05], [960, 1300, 1.1], [240, 1480, 1.2], [860, 1520, 1.2]].map(([x, y, s], i) => (
        <Dandelion key={`p${i}`} x={x} y={y} s={s} />
      ))}
      {[[380, 960], [700, 970], [140, 1420], [940, 1450]].map(([x, y], i) => (
        <path key={`g${i}`} d={`M ${x - 16} ${y} Q ${x - 14} ${y - 26} ${x - 22} ${y - 40} M ${x} ${y} Q ${x} ${y - 30} ${x + 2} ${y - 48} M ${x + 16} ${y} Q ${x + 16} ${y - 24} ${x + 24} ${y - 38}`} stroke="#4E9A3E" strokeWidth={5} fill="none" strokeLinecap="round" />
      ))}
      {wide ? (
        <>
          {[[-200, 1240, 1], [-470, 1330, 1.1], [1280, 1250, 1], [1560, 1340, 1.1]].map(([x, y, sc], i) => (
            <Daisy key={`wd${i}`} x={x} y={y} s={sc} />
          ))}
          {[[-340, 1480, 1.15], [1420, 1500, 1.15]].map(([x, y, sc], i) => (
            <Dandelion key={`wp${i}`} x={x} y={y} s={sc} />
          ))}
          <FlowerBush x={-650} y={1660} s={1.5} c="#FFFFFF" line="#E2A6C0" />
          <FlowerBush x={1730} y={1670} s={1.5} flip c="#FFC6DA" line="#E07AA0" />
        </>
      ) : null}
      {/* tufele cu flori din față, în colțuri */}
      <FlowerBush x={60} y={1960} s={1.5} c="#FFFFFF" line="#E2A6C0" />
      <FlowerBush x={1030} y={1970} s={1.5} flip c="#FFC6DA" line="#E07AA0" />
      <Daisy x={190} y={1700} s={1.4} />
      <Dandelion x={880} y={1740} s={1.3} />
      <path d={oval(540, 2100, 900, 300)} fill="#1F5E25" opacity={0.1} />
    </SceneSvg>
  );
};
