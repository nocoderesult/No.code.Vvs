import React from "react";
import { Band, cloud, oval, SceneSvg, WIDE_CLOUDS, WIDE_SUN, wideDrift } from "./kit";

// Fundalul legumelor, desenat de noi: grădina de legume. Cer senin, soarele în dreapta, nori, dealuri cu ogoare în
// fâșii și o căsuță departe, un gard alb, o magazie de grădină, floarea-soarelui pe stânga, două straturi înălțate
// (cu pământ și răsaduri mici) pe lângă cărare, o stropitoare, o roabă cu lopățică, o buburuză pe o frunză.
// Fără legume în decor (doar frunzulițe de răsad): legumele sunt chiar prietenii pe care îi ghicim („Ce e asta?”).
// Mișcare puțină: norii, floarea-soarelui și frunzele care se leagănă.
// Geometria cărării e aceeași ca la fermă (ParadeShow): linia orizontului 760, locul din față la y = 1372.

const HORIZON = 760;
const FRONT_Y = 1372;
const HALF = 350;
const edge = (y: number, sd: number) => 540 + sd * HALF * Math.max(0, (y - HORIZON) / (FRONT_Y - HORIZON));

const Cloud: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={cloud(0, 0, 120, 54, 5, 0.3)} fill="url(#gdCloud)" />
    <path d={cloud(-40, 6, 70, 40, 4, 0.3)} fill="url(#gdCloud)" />
  </g>
);

// un răsad: două frunzulițe rotunde pe o tulpiniță
const Sprout: React.FC<{ x: number; y: number; s: number; f: number; ph: number }> = ({ x, y, s, f, ph }) => {
  const sw = 4 * Math.sin(f * 0.05 + ph);
  return (
    <g transform={`translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${s.toFixed(3)}) rotate(${sw.toFixed(2)})`}>
      <path d="M 0 0 L 0 -26" stroke="#4E9A3E" strokeWidth={5} strokeLinecap="round" />
      <path d="M 0 -24 C -10 -44 -34 -44 -38 -30 C -30 -18 -10 -18 0 -24 Z" fill="#7CCB4E" stroke="#3E8E3A" strokeWidth={2.5} />
      <path d="M 0 -24 C 10 -44 34 -44 38 -30 C 30 -18 10 -18 0 -24 Z" fill="#8ED65A" stroke="#3E8E3A" strokeWidth={2.5} />
    </g>
  );
};

// stratul înălțat, în perspectivă: kIn și kOut sunt pantele marginilor (spre punctul de fugă de la orizont)
const Bed: React.FC<{ sd: number; y0: number; y1: number; kIn: number; kOut: number; f: number; n?: number }> = ({ sd, y0, y1, kIn, kOut, f, n = 6 }) => {
  const xi = (y: number) => 540 + sd * kIn * (y - HORIZON);
  const xo = (y: number) => 540 + sd * kOut * (y - HORIZON);
  const top = `M ${xi(y0)} ${y0} L ${xo(y0)} ${y0} L ${xo(y1)} ${y1} L ${xi(y1)} ${y1} Z`;
  const board = 30 * ((y1 - HORIZON) / (FRONT_Y - HORIZON));
  const rows = [0.18, 0.42, 0.66, 0.88].map((t) => y0 + (y1 - y0) * t);
  return (
    <g>
      <path d={`M ${xi(y1)} ${y1} L ${xo(y1)} ${y1} L ${xo(y1)} ${y1 + board} L ${xi(y1)} ${y1 + board} Z`} fill="url(#gdBoard)" stroke="#7A4E22" strokeWidth={3} />
      <path d={`M ${xi(y0)} ${y0} L ${xi(y1)} ${y1} L ${xi(y1)} ${y1 + board} L ${xi(y0)} ${y0 + board * 0.4} Z`} fill="#B07A44" stroke="#7A4E22" strokeWidth={3} />
      <path d={top} fill="url(#gdSoil)" stroke="#7A4E22" strokeWidth={4} strokeLinejoin="round" />
      {rows.map((y, r) => {
        const s = 0.45 + 0.75 * ((y - HORIZON) / (FRONT_Y - HORIZON));
        const a = xi(y);
        const b = xo(y);
        return (
          <g key={r}>
            <path d={`M ${a} ${y + 4} L ${b} ${y + 4}`} stroke="#6A4022" strokeWidth={3 * s} opacity={0.35} />
            {Array.from({ length: n }, (_, i) => {
              const x = a + (b - a) * ((i + 0.5) / n);
              return <Sprout key={i} x={x} y={y + 2} s={s} f={f} ph={i * 1.3 + r} />;
            })}
          </g>
        );
      })}
    </g>
  );
};

const Sunflower: React.FC<{ x: number; y: number; h: number; s: number; f: number; ph: number }> = ({ x, y, h, s, f, ph }) => {
  const sw = 3 * Math.sin(f * 0.04 + ph);
  return (
    <g transform={`translate(${x} ${y}) scale(${s}) rotate(${sw.toFixed(2)})`}>
      <path d={`M 0 0 Q 6 ${-h * 0.5} 0 ${-h}`} stroke="#4E9A3E" strokeWidth={9} fill="none" strokeLinecap="round" />
      <path d={`M 2 ${-h * 0.35} C 30 ${-h * 0.45} 52 ${-h * 0.4} 58 ${-h * 0.3} C 40 ${-h * 0.24} 20 ${-h * 0.26} 2 ${-h * 0.35} Z`} fill="#7CCB4E" stroke="#3E8E3A" strokeWidth={2.5} />
      <path d={`M -2 ${-h * 0.6} C -30 ${-h * 0.7} -52 ${-h * 0.65} -58 ${-h * 0.55} C -40 ${-h * 0.49} -20 ${-h * 0.51} -2 ${-h * 0.6} Z`} fill="#7CCB4E" stroke="#3E8E3A" strokeWidth={2.5} />
      <g transform={`translate(0 ${-h})`}>
        {Array.from({ length: 14 }, (_, i) => (
          <ellipse key={i} cx={0} cy={-34} rx={11} ry={22} fill="#FFD43B" stroke="#D99A10" strokeWidth={2} transform={`rotate(${i * (360 / 14)})`} />
        ))}
        <circle r={24} fill="#8A5A2A" stroke="#5E3A18" strokeWidth={3} />
        {[[-8, -8], [6, -10], [10, 4], [-4, 8], [-12, 2]].map(([dx, dy], i) => <circle key={i} cx={dx} cy={dy} r={2.6} fill="#5E3A18" />)}
      </g>
    </g>
  );
};

const Shed: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -76 -96 L 0 -156 L 76 -96 Z" fill="#E0565E" stroke="#9A2A34" strokeWidth={4} strokeLinejoin="round" />
    <rect x={-64} y={-98} width={128} height={98} fill="#F2E2C2" stroke="#A8865A" strokeWidth={4} />
    {[-44, -22, 22, 44].map((bx) => <path key={bx} d={`M ${bx} -96 L ${bx} 0`} stroke="#D8C49E" strokeWidth={3} />)}
    <rect x={-20} y={-66} width={40} height={66} rx={4} fill="#8ECBE8" stroke="#4A8AB0" strokeWidth={3} />
    <circle cx={12} cy={-32} r={3.5} fill="#4A8AB0" />
  </g>
);

const WateringCan: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M 40 -60 L 96 -100 L 104 -92 L 52 -46 Z" fill="#5FB6E8" stroke="#2E78A8" strokeWidth={3.5} strokeLinejoin="round" />
    <ellipse cx={102} cy={-98} rx={10} ry={14} fill="#7CC8F0" stroke="#2E78A8" strokeWidth={3} transform="rotate(40 102 -98)" />
    <path d="M -44 0 L -40 -84 Q 0 -96 40 -84 L 44 0 Z" fill="url(#gdCan)" stroke="#2E78A8" strokeWidth={4} strokeLinejoin="round" />
    <path d="M -30 -88 Q 0 -140 30 -88" stroke="#2E78A8" strokeWidth={8} fill="none" strokeLinecap="round" />
    <ellipse cx={-18} cy={-56} rx={8} ry={20} fill="#fff" opacity={0.4} />
  </g>
);

const Wheelbarrow: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -10 -70 L -110 -30 M 60 -40 L 120 -10" stroke="#8A5E34" strokeWidth={9} strokeLinecap="round" />
    <path d="M -90 -60 L 70 -60 L 40 -10 L -60 -10 Z" fill="url(#gdBarrow)" stroke="#9A2A34" strokeWidth={4} strokeLinejoin="round" />
    <path d="M -84 -64 L 76 -64" stroke="#B83A44" strokeWidth={8} strokeLinecap="round" />
    <path d="M -40 -64 L -64 -150" stroke="#B07A44" strokeWidth={8} strokeLinecap="round" />
    <path d="M -76 -150 L -52 -150 L -48 -118 Q -64 -106 -80 -118 Z" fill="#B8C4D2" stroke="#6E7E92" strokeWidth={3} strokeLinejoin="round" transform="rotate(195 -64 -134)" />
    <circle cx={50} cy={0} r={26} fill="#4A3A3A" stroke="#2A1E1E" strokeWidth={4} />
    <circle cx={50} cy={0} r={9} fill="#B8C4D2" />
    <path d="M -50 -10 L -60 20 M 20 -10 L 26 6" stroke="#8A5E34" strokeWidth={7} strokeLinecap="round" />
  </g>
);

// o frunză mare de grădină, cu o buburuză
const BigLeaves: React.FC<{ x: number; y: number; s: number; flip?: boolean; f: number; bug?: boolean }> = ({ x, y, s, flip, f, bug }) => {
  const sw = 2 * Math.sin(f * 0.04 + x);
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      {[[-40, -150, 0], [40, -130, 30], [-110, -90, -40], [100, -70, 55]].map(([lx, ly, a], i) => (
        <g key={i} transform={`rotate(${a + sw * (i % 2 ? 1 : -1)} 0 0)`}>
          <path d={`M 0 0 C ${lx - 70} ${ly * 0.5} ${lx - 50} ${ly - 60} ${lx} ${ly - 70} C ${lx + 50} ${ly - 60} ${lx + 70} ${ly * 0.5} 0 0 Z`} fill={i % 2 ? "url(#gdLeafA)" : "url(#gdLeafB)"} stroke="#2F7A33" strokeWidth={4} />
          <path d={`M 0 0 Q ${lx * 0.6} ${ly * 0.5} ${lx} ${ly - 60}`} stroke="#2F7A33" strokeWidth={3} fill="none" opacity={0.5} />
        </g>
      ))}
      {bug ? (
        <g transform="translate(-30 -150)">
          <circle r={16} fill="#E83A3A" stroke="#7A1010" strokeWidth={2.5} />
          <path d="M 0 -16 L 0 16" stroke="#7A1010" strokeWidth={2.5} />
          <circle cx={0} cy={-16} r={8} fill="#2A1E1E" />
          {[[-7, -4], [7, -2], [-6, 8], [7, 9]].map(([bx, by], i) => <circle key={i} cx={bx} cy={by} r={3.4} fill="#2A1E1E" />)}
        </g>
      ) : null}
    </g>
  );
};

const Picket: React.FC<{ x0: number; x1: number; y: number; h: number }> = ({ x0, x1, y, h }) => {
  const posts: number[] = [];
  for (let x = x0; x <= x1; x += 30) posts.push(x);
  return (
    <g>
      <rect x={x0 - 6} y={y - h * 0.65} width={x1 - x0 + 12} height={7} rx={3} fill="#FFFFFF" stroke="#B8B0C8" strokeWidth={2} />
      <rect x={x0 - 6} y={y - h * 0.3} width={x1 - x0 + 12} height={7} rx={3} fill="#FFFFFF" stroke="#B8B0C8" strokeWidth={2} />
      {posts.map((px) => (
        <path key={px} d={`M ${px - 8} ${y} L ${px - 8} ${y - h + 8} L ${px} ${y - h} L ${px + 8} ${y - h + 8} L ${px + 8} ${y} Z`} fill="#FFFFFF" stroke="#B8B0C8" strokeWidth={2} strokeLinejoin="round" />
      ))}
    </g>
  );
};

export const GardenScene: React.FC<{ f: number; wide?: boolean }> = ({ f, wide }) => {
  const drift = (sp: number, x0: number) => ((x0 + f * sp + 300) % 1680) - 300;
  const pathD = `M ${edge(790, -1)} 790 L ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940 L ${edge(1940, -1)} 1940 Z`;
  return (
    <SceneSvg wide={wide}>
      <defs>
        <linearGradient id="gdSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#7FCFF2" />
          <stop offset="0.6" stopColor="#C8EEF8" />
          <stop offset="1" stopColor="#F4F8E2" />
        </linearGradient>
        <radialGradient id="gdCloud" cx="0.4" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#E6F3F8" />
        </radialGradient>
        <radialGradient id="gdSun" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF7C2" />
          <stop offset="0.55" stopColor="#FFE27A" />
          <stop offset="1" stopColor="#FFC83A" />
        </radialGradient>
        <radialGradient id="gdGlow" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF6C8" stopOpacity="0.85" />
          <stop offset="1" stopColor="#FFF6C8" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="gdHill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#B8E2A6" />
          <stop offset="1" stopColor="#9CD48C" />
        </linearGradient>
        <linearGradient id="gdGrass" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#A2DA74" />
          <stop offset="0.5" stopColor="#84CA60" />
          <stop offset="1" stopColor="#6ABA4E" />
        </linearGradient>
        <linearGradient id="gdPath" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F2DDB0" />
          <stop offset="1" stopColor="#E3C087" />
        </linearGradient>
        <linearGradient id="gdSoil" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#A8744A" />
          <stop offset="1" stopColor="#8A5A34" />
        </linearGradient>
        <linearGradient id="gdBoard" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#D8A266" />
          <stop offset="1" stopColor="#B07A44" />
        </linearGradient>
        <linearGradient id="gdCan" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#8ED2F4" />
          <stop offset="1" stopColor="#4AA6DC" />
        </linearGradient>
        <linearGradient id="gdBarrow" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FF7A7A" />
          <stop offset="1" stopColor="#D8434E" />
        </linearGradient>
        <radialGradient id="gdLeafA" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#A6E07E" />
          <stop offset="1" stopColor="#5DB04C" />
        </radialGradient>
        <radialGradient id="gdLeafB" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#8ED06A" />
          <stop offset="1" stopColor="#469A3E" />
        </radialGradient>
      </defs>
      <Band wide={wide}>
        <rect width={1080} height={1920} fill="url(#gdSky)" />
      </Band>
      {wide ? (
        <>
          <circle cx={WIDE_SUN[0]} cy={WIDE_SUN[1]} r={170} fill="url(#gdGlow)" />
          <circle cx={WIDE_SUN[0]} cy={WIDE_SUN[1]} r={66} fill="url(#gdSun)" />
          {WIDE_CLOUDS.map(([x0, y, sc, v], i) => (
            <Cloud key={i} x={wideDrift(f, v, x0)} y={y} s={sc} />
          ))}
        </>
      ) : (
        <>
          <circle cx={975} cy={110} r={170} fill="url(#gdGlow)" />
          <circle cx={975} cy={110} r={66} fill="url(#gdSun)" />
          <Cloud x={drift(0.2, 300)} y={170} s={0.85} />
          <Cloud x={drift(0.15, 980)} y={590} s={0.7} />
        </>
      )}
      {/* dealurile cu ogoare în fâșii și o căsuță departe */}
      <Band wide={wide}>
        <path d="M -40 770 C 120 650 300 616 470 690 C 610 626 790 606 930 666 C 1010 646 1070 656 1120 686 L 1120 900 L -40 900 Z" fill="url(#gdHill)" />
      </Band>
      <path d="M 560 700 C 640 664 740 652 820 664 L 830 690 C 760 682 660 690 580 716 Z" fill="#D6E9A0" opacity={0.8} />
      <path d="M 600 726 C 680 700 780 690 860 700 L 866 722 C 790 716 700 722 626 744 Z" fill="#F2D88A" opacity={0.7} />
      <path d="M 80 712 C 160 680 260 672 340 690 L 330 712 C 260 700 170 708 100 734 Z" fill="#E8DC96" opacity={0.7} />
      <g transform="translate(250 690) scale(0.5)">
        <path d="M -60 -60 L 0 -110 L 60 -60 Z" fill="#E0565E" />
        <rect x={-50} y={-62} width={100} height={62} fill="#FFF4E0" />
        <rect x={-14} y={-38} width={28} height={38} fill="#8ECBE8" />
      </g>
      {/* iarba, gardul alb și cărarea */}
      <Band wide={wide}>
        <path d="M -40 790 C 300 778 780 778 1120 790 L 1120 1940 L -40 1940 Z" fill="url(#gdGrass)" />
      </Band>
      <Picket x0={wide ? -780 : -10} x1={edge(826, -1) - 20} y={826} h={52} />
      <Picket x0={edge(826, 1) + 20} x1={wide ? 1860 : 1100} y={826} h={52} />
      <Shed x={900} y={846} s={0.8} />
      <Sunflower x={60} y={900} h={230} s={1} f={f} ph={0} />
      <Sunflower x={150} y={880} h={190} s={0.9} f={f} ph={1.4} />
      {wide ? (
        <>
          <Sunflower x={-470} y={902} h={240} s={1} f={f} ph={0.7} />
          <Sunflower x={-390} y={884} h={196} s={0.9} f={f} ph={2.1} />
          <Sunflower x={1560} y={900} h={236} s={1} f={f} ph={2.8} />
          <Sunflower x={1640} y={886} h={190} s={0.9} f={f} ph={0.4} />
        </>
      ) : null}
      <path d={pathD} fill="url(#gdPath)" />
      <path d={`M ${edge(790, -1)} 790 L ${edge(1940, -1)} 1940`} stroke="#CFA66A" strokeWidth={6} opacity={0.55} />
      <path d={`M ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940`} stroke="#CFA66A" strokeWidth={6} opacity={0.55} />
      <path d={`M ${540 - (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(1940, 1) - 540) * 0.38} 1940 L ${540 - (edge(1940, 1) - 540) * 0.38} 1940 Z`} fill="#FFF6DE" opacity={0.35} />
      {[[470, 1010, 0.5], [640, 1200, 0.6], [400, 1500, 0.8], [700, 1690, 0.9]].map(([x, y, s]) => (
        <ellipse key={x} cx={x} cy={y} rx={14 * s} ry={7 * s} fill="#D2AE74" opacity={0.6} />
      ))}
      {/* straturile înălțate, pe lângă cărare */}
      {/* pe lat, straturile țin până la marginile ecranului lat */}
      <Bed sd={-1} y0={880} y1={1080} kIn={0.86} kOut={wide ? 4.1 : 2.5} f={f} n={wide ? 10 : 6} />
      <Bed sd={1} y0={880} y1={1080} kIn={0.86} kOut={wide ? 4.1 : 2.5} f={f} n={wide ? 10 : 6} />
      <WateringCan x={850} y={1176} s={0.9} />
      <Wheelbarrow x={960} y={1300} s={0.95} />
      {[[380, 1150], [700, 1150], [140, 1420], [940, 1450]].map(([x, y], i) => (
        <path key={`g${i}`} d={`M ${x - 16} ${y} Q ${x - 14} ${y - 26} ${x - 22} ${y - 40} M ${x} ${y} Q ${x} ${y - 30} ${x + 2} ${y - 48} M ${x + 16} ${y} Q ${x + 16} ${y - 24} ${x + 24} ${y - 38}`} stroke="#4E9A3E" strokeWidth={5} fill="none" strokeLinecap="round" />
      ))}
      {wide ? (
        <>
          {[[-260, 1240], [-520, 1420], [1320, 1260], [1600, 1440]].map(([x, y], i) => (
            <path key={`wg${i}`} d={`M ${x - 16} ${y} Q ${x - 14} ${y - 26} ${x - 22} ${y - 40} M ${x} ${y} Q ${x} ${y - 30} ${x + 2} ${y - 48} M ${x + 16} ${y} Q ${x + 16} ${y - 24} ${x + 24} ${y - 38}`} stroke="#4E9A3E" strokeWidth={5} fill="none" strokeLinecap="round" />
          ))}
          <BigLeaves x={-650} y={1660} s={1.5} f={f} />
          <BigLeaves x={1730} y={1670} s={1.5} flip f={f} bug />
        </>
      ) : null}
      {/* frunzele mari din față, în colțuri */}
      <BigLeaves x={70} y={1950} s={1.6} f={f} bug />
      <BigLeaves x={1020} y={1960} s={1.6} flip f={f} />
      <path d={oval(540, 2100, 900, 300)} fill="#1F5E25" opacity={0.1} />
    </SceneSvg>
  );
};
