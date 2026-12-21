import React from "react";
import { Band, SceneSvg, WIDE_CLOUDS, WIDE_SUN, WIDE_X0, cloud, oval, wideDrift } from "./kit";

// Fundalul păsărilor, desenat de noi: o pajiște lângă un lac. Cer senin, soarele, doi nori, câteva păsărele departe,
// dealuri, lacul din stânga cu papură și nuferi, un copac mare în dreapta cu o căsuță pentru păsări, flori pe lângă
// cărare și tufe rotunde în colțuri. Mijlocul rămâne liber (acolo vin prietenii), iar sus la mijloc stă semnul cu
// întrebarea. Culori blânde, ca personajele să iasă în față (Fisher, Godwin și Seltman, 2014).
// Mișcare puțină: norii, păsărelele din depărtare, valurile lacului și frunzele copacului.
// Geometria cărării e aceeași ca la fermă (ParadeShow): linia orizontului 760, locul din față la y = 1372.

const HORIZON = 760;
const FRONT_Y = 1372;
const HALF = 350;
const edge = (y: number, sd: number) => 540 + sd * HALF * Math.max(0, (y - HORIZON) / (FRONT_Y - HORIZON));
const rnd = (n: number) => (((Math.sin(n * 12.9898) * 43758.5453) % 1) + 1) % 1;

const Cloud: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={cloud(0, 0, 120, 54, 5, 0.3)} fill="url(#bsCloud)" />
    <path d={cloud(-40, 6, 70, 40, 4, 0.3)} fill="url(#bsCloud)" />
  </g>
);

// o păsărică departe, pe cer: un „v” care bate din aripi
const Flyer: React.FC<{ x: number; y: number; s: number; f: number; ph: number }> = ({ x, y, s, f, ph }) => {
  const w = 8 * Math.sin(f * 0.35 + ph);
  return <path d={`M ${x - 16 * s} ${y - w * s * 0.6} Q ${x - 7 * s} ${y - 8 * s - w * s * 0.3} ${x} ${y} Q ${x + 7 * s} ${y - 8 * s - w * s * 0.3} ${x + 16 * s} ${y - w * s * 0.6}`} stroke="#6E7FA0" strokeWidth={3.2} fill="none" strokeLinecap="round" strokeLinejoin="round" opacity={0.75} />;
};

// un rând de coroane rotunde (copacii din depărtare)
const Treeline: React.FC<{ y: number; r: number; fill: string; seed: number }> = ({ y, r, fill, seed }) => {
  const parts: React.ReactNode[] = [];
  for (let i = 0, x = -60; x < 1160; i++, x += r * 1.3) {
    const k = 0.7 + 0.5 * rnd(i + seed * 31);
    parts.push(<circle key={i} cx={x} cy={y - r * k * 0.4} r={r * k} fill={fill} />);
  }
  return (
    <g>
      {parts}
      <rect x={-100} y={y - r * 0.4} width={1300} height={200} fill={fill} />
    </g>
  );
};

const Daisy: React.FC<{ x: number; y: number; s: number; c?: string }> = ({ x, y, s, c = "#FFFFFF" }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M 0 0 L 0 34" stroke="#4E9A3E" strokeWidth={4} strokeLinecap="round" />
    {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => (
      <ellipse key={a} cx={0} cy={-11} rx={6} ry={11} fill={c} stroke="#D8D2E2" strokeWidth={1.5} transform={`rotate(${a})`} />
    ))}
    <circle r={7} fill="#FFD43B" stroke="#D9A21E" strokeWidth={2} />
  </g>
);

const Tulip: React.FC<{ x: number; y: number; s: number; c: string; line: string }> = ({ x, y, s, c, line }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M 0 0 L 0 46" stroke="#4E9A3E" strokeWidth={5} strokeLinecap="round" />
    <path d="M 0 40 Q -20 30 -22 14 Q -6 20 0 34 Z" fill="#6CBF57" stroke="#3E8E3A" strokeWidth={2} />
    <path d="M -16 -4 Q -18 -30 -8 -34 L 0 -22 L 8 -34 Q 18 -30 16 -4 Q 0 8 -16 -4 Z" fill={c} stroke={line} strokeWidth={2.5} strokeLinejoin="round" />
  </g>
);

const Bush: React.FC<{ x: number; y: number; s: number; flip?: boolean; berries?: string }> = ({ x, y, s, flip, berries = "#FF5C7A" }) => (
  <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
    <path d={cloud(0, -70, 150, 90, 7, 0.22)} fill="url(#bsBushB)" stroke="#2F7A33" strokeWidth={5} />
    <path d={cloud(-40, -110, 90, 60, 5, 0.22)} fill="url(#bsBushA)" stroke="#2F7A33" strokeWidth={4} />
    {[[-80, -70], [-20, -40], [40, -96], [80, -50], [-60, -130], [10, -140]].map(([bx, by], i) => (
      <g key={i}>
        <circle cx={bx} cy={by} r={9} fill={berries} stroke="#A8304A" strokeWidth={2} />
        <circle cx={bx - 3} cy={by - 3} r={3} fill="#fff" opacity={0.7} />
      </g>
    ))}
  </g>
);

const Reed: React.FC<{ x: number; y: number; h: number; f: number; ph: number }> = ({ x, y, h, f, ph }) => {
  const sw = 4 * Math.sin(f * 0.05 + ph);
  return (
    <g>
      <path d={`M ${x} ${y} Q ${x + sw * 0.4} ${y - h * 0.5} ${x + sw} ${y - h}`} stroke="#5E9E3A" strokeWidth={5} fill="none" strokeLinecap="round" />
      <ellipse cx={x + sw} cy={y - h + 12} rx={7} ry={20} fill="#8A5A30" stroke="#5E3A18" strokeWidth={2} />
      <path d={`M ${x} ${y} Q ${x - 18} ${y - h * 0.4} ${x - 26 + sw} ${y - h * 0.7}`} stroke="#6CB04A" strokeWidth={5} fill="none" strokeLinecap="round" />
    </g>
  );
};

export const BirdsScene: React.FC<{ f: number; wide?: boolean }> = ({ f, wide }) => {
  const drift = (sp: number, x0: number) => ((x0 + f * sp + 300) % 1680) - 300;
  // pe lat, păsările zboară peste tot ecranul lat
  const fly = (sp: number, x0: number) => (wide ? ((x0 - WIDE_X0 + f * sp) % 2900) + WIDE_X0 - 120 : ((x0 + f * sp) % 1300) - 110);
  const pathD = `M ${edge(790, -1)} 790 L ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940 L ${edge(1940, -1)} 1940 Z`;
  const leaf = 1.4 * Math.sin(f * 0.045);
  return (
    <SceneSvg wide={wide}>
      <defs>
        <linearGradient id="bsSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#7FD0F2" />
          <stop offset="0.6" stopColor="#C4EDF7" />
          <stop offset="1" stopColor="#EEF9F0" />
        </linearGradient>
        <radialGradient id="bsCloud" cx="0.4" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#E4F3F8" />
        </radialGradient>
        <radialGradient id="bsSun" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF7C2" />
          <stop offset="0.55" stopColor="#FFE27A" />
          <stop offset="1" stopColor="#FFC83A" />
        </radialGradient>
        <radialGradient id="bsGlow" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF6C8" stopOpacity="0.85" />
          <stop offset="1" stopColor="#FFF6C8" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="bsHill" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#B4E3B2" />
          <stop offset="1" stopColor="#9CD69C" />
        </linearGradient>
        <linearGradient id="bsField" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#9AD86E" />
          <stop offset="0.5" stopColor="#7CC85C" />
          <stop offset="1" stopColor="#66B84C" />
        </linearGradient>
        <linearGradient id="bsPath" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F2DDB0" />
          <stop offset="1" stopColor="#E3C087" />
        </linearGradient>
        <linearGradient id="bsLake" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#9EE0F4" />
          <stop offset="1" stopColor="#62BEE2" />
        </linearGradient>
        <linearGradient id="bsTrunk" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#C8925C" />
          <stop offset="1" stopColor="#9A6A3C" />
        </linearGradient>
        <radialGradient id="bsCrown" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#A6E07E" />
          <stop offset="1" stopColor="#58AE4A" />
        </radialGradient>
        <radialGradient id="bsBushA" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#9EDB78" />
          <stop offset="1" stopColor="#5DB04C" />
        </radialGradient>
        <radialGradient id="bsBushB" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#86CC66" />
          <stop offset="1" stopColor="#469A3E" />
        </radialGradient>
        <linearGradient id="bsHouse" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#FFB0B8" />
          <stop offset="1" stopColor="#F2808E" />
        </linearGradient>
      </defs>
      <Band wide={wide}>
        <rect width={1080} height={1920} fill="url(#bsSky)" />
      </Band>
      {wide ? (
        <>
          {/* soarele în stânga, ca pe verticală (în dreapta e copacul mare) */}
          <circle cx={-300} cy={WIDE_SUN[1]} r={190} fill="url(#bsGlow)" />
          <circle cx={-300} cy={WIDE_SUN[1]} r={78} fill="url(#bsSun)" />
          {WIDE_CLOUDS.map(([x0, y, sc, v], i) => (
            <Cloud key={i} x={wideDrift(f, v, x0)} y={y} s={sc} />
          ))}
        </>
      ) : (
        <>
          <circle cx={170} cy={170} r={190} fill="url(#bsGlow)" />
          <circle cx={170} cy={170} r={78} fill="url(#bsSun)" />
          <Cloud x={drift(0.2, 640)} y={150} s={0.85} />
          <Cloud x={drift(0.15, 120)} y={590} s={0.7} />
        </>
      )}
      {[[0.9, 300, 520, 1], [0.9, 360, 548, 0.8], [0.7, 900, 470, 0.9]].map(([sp, x0, y, s], i) => (
        <Flyer key={i} x={fly(sp, x0)} y={y + 8 * Math.sin(f * 0.05 + i)} s={s} f={f} ph={i * 1.3} />
      ))}
      {/* dealurile și copacii din depărtare */}
      <Band wide={wide}>
        <path d="M -40 770 C 120 650 300 610 460 690 C 600 620 780 600 920 660 C 1000 640 1060 650 1120 680 L 1120 900 L -40 900 Z" fill="url(#bsHill)" />
        <Treeline y={772} r={34} fill="#86C98A" seed={3} />
      </Band>
      {/* pământul și lacul din stânga */}
      <Band wide={wide}>
        <path d="M -40 790 C 300 776 780 776 1120 790 L 1120 1940 L -40 1940 Z" fill="url(#bsField)" />
      </Band>
      <path d={oval(150, 900, 260, 74, 20)} fill="url(#bsLake)" stroke="#4FA8CE" strokeWidth={5} />
      {[0, 1, 2].map((i) => {
        const x = 70 + i * 90 + 14 * Math.sin(f * 0.04 + i);
        const y = 884 + i * 14;
        return <path key={i} d={`M ${x - 26} ${y} Q ${x} ${y - 7} ${x + 26} ${y}`} stroke="#FFFFFF" strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.7} />;
      })}
      {[[210, 920, 1], [300, 896, 0.8]].map(([x, y, s], i) => (
        <g key={i} transform={`translate(${x} ${y}) scale(${s})`}>
          <path d="M 0 0 L 30 -6 A 30 14 0 1 1 26 8 Z" fill="#6CC05A" stroke="#3E8E3A" strokeWidth={3} />
          {i === 0 ? <circle cx={-6} cy={-6} r={8} fill="#FFB3C7" stroke="#D9708F" strokeWidth={2} /> : null}
        </g>
      ))}
      <Reed x={330} y={910} h={110} f={f} ph={0} />
      <Reed x={352} y={916} h={90} f={f} ph={1.1} />
      <Reed x={30} y={930} h={100} f={f} ph={2.2} />
      {/* cărarea */}
      <path d={pathD} fill="url(#bsPath)" />
      <path d={`M ${edge(790, -1)} 790 L ${edge(1940, -1)} 1940`} stroke="#CFA66A" strokeWidth={6} opacity={0.55} />
      <path d={`M ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940`} stroke="#CFA66A" strokeWidth={6} opacity={0.55} />
      <path d={`M ${540 - (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(1940, 1) - 540) * 0.38} 1940 L ${540 - (edge(1940, 1) - 540) * 0.38} 1940 Z`} fill="#FFF6DE" opacity={0.35} />
      {[[470, 1010, 0.5], [640, 1200, 0.6], [400, 1500, 0.8], [700, 1690, 0.9]].map(([x, y, s]) => (
        <ellipse key={x} cx={x} cy={y} rx={14 * s} ry={7 * s} fill="#D2AE74" opacity={0.6} />
      ))}
      {/* copacul mare din dreapta, cu căsuța pentru păsări (pe lat, mai la dreapta: altfel coroana ar sta sub abțibilduri) */}
      <g transform={wide ? "translate(390 0)" : undefined}>
        <path d="M 930 1000 C 936 900 924 800 900 700 L 990 700 C 972 800 980 900 1000 1000 Z" fill="url(#bsTrunk)" stroke="#6E4A26" strokeWidth={5} strokeLinejoin="round" />
        <path d="M 912 760 C 860 720 820 690 780 680" stroke="#8A5E34" strokeWidth={18} fill="none" strokeLinecap="round" />
        <g transform={`rotate(${leaf} 950 600)`}>
          <path d={cloud(960, 600, 190, 150, 9, 0.16)} fill="url(#bsCrown)" stroke="#3E8E3A" strokeWidth={5} />
          <path d={cloud(800, 660, 80, 60, 5, 0.2)} fill="url(#bsCrown)" stroke="#3E8E3A" strokeWidth={4} />
          {[[900, 560], [990, 640], [1040, 540], [840, 650]].map(([x, y], i) => (
            <g key={i}>
              <circle cx={x} cy={y} r={11} fill="#FF7A6A" stroke="#B8403A" strokeWidth={2} />
              <circle cx={x - 3} cy={y - 3} r={3.5} fill="#fff" opacity={0.7} />
            </g>
          ))}
        </g>
        <g>
          <path d="M 912 846 L 960 804 L 1008 846 Z" fill="#E0565E" stroke="#9A2A34" strokeWidth={4} strokeLinejoin="round" />
          <rect x={920} y={842} width={80} height={76} rx={8} fill="url(#bsHouse)" stroke="#B04A58" strokeWidth={4} />
          <circle cx={960} cy={876} r={16} fill="#5A3020" />
          <path d="M 952 904 L 968 904" stroke="#8A5E34" strokeWidth={6} strokeLinecap="round" />
        </g>
      </g>
      {/* flori și iarbă pe lângă cărare */}
      {[[260, 1010, 0.8], [820, 1040, 0.85], [180, 1180, 1], [900, 1230, 1.05], [300, 1330, 1.1]].map(([x, y, s], i) => (
        <Daisy key={`d${i}`} x={x} y={y} s={s} />
      ))}
      <Tulip x={120} y={1060} s={1} c="#FF6F8E" line="#C93E62" />
      <Tulip x={960} y={1110} s={1.05} c="#FFB13B" line="#C97A14" />
      <Tulip x={230} y={1250} s={1.15} c="#B98CFF" line="#7A50C9" />
      <Tulip x={860} y={1330} s={1.2} c="#FF6F8E" line="#C93E62" />
      {[[380, 950], [700, 960], [140, 1420], [940, 1450]].map(([x, y], i) => (
        <path key={`g${i}`} d={`M ${x - 16} ${y} Q ${x - 14} ${y - 26} ${x - 22} ${y - 40} M ${x} ${y} Q ${x} ${y - 30} ${x + 2} ${y - 48} M ${x + 16} ${y} Q ${x + 16} ${y - 24} ${x + 24} ${y - 38}`} stroke="#4E9A3E" strokeWidth={5} fill="none" strokeLinecap="round" />
      ))}
      {/* tufele rotunde din față, în colțuri */}
      <Bush x={60} y={1960} s={1.5} />
      <Bush x={1030} y={1970} s={1.5} flip berries="#7AA8FF" />
      <Daisy x={190} y={1700} s={1.4} />
      <Daisy x={880} y={1740} s={1.3} c="#FFE3EC" />
      {wide ? (
        <>
          <Daisy x={-250} y={1040} s={0.85} />
          <Daisy x={-480} y={1260} s={1.05} />
          <Daisy x={1330} y={1150} s={0.9} c="#FFE3EC" />
          <Daisy x={1580} y={1320} s={1.1} />
          <Tulip x={-360} y={1150} s={1.05} c="#FF6F8E" line="#C93E62" />
          <Tulip x={-150} y={1420} s={1.2} c="#B98CFF" line="#7A50C9" />
          <Tulip x={1470} y={1200} s={1.05} c="#FFB13B" line="#C97A14" />
          <Tulip x={1300} y={1460} s={1.2} c="#FF6F8E" line="#C93E62" />
          {[[-560, 1100], [-300, 1560], [1640, 1120], [1420, 1580]].map(([x, y], i) => (
            <path key={`wg${i}`} d={`M ${x - 16} ${y} Q ${x - 14} ${y - 26} ${x - 22} ${y - 40} M ${x} ${y} Q ${x} ${y - 30} ${x + 2} ${y - 48} M ${x + 16} ${y} Q ${x + 16} ${y - 24} ${x + 24} ${y - 38}`} stroke="#4E9A3E" strokeWidth={5} fill="none" strokeLinecap="round" />
          ))}
          <Bush x={-650} y={1660} s={1.5} />
          <Bush x={1730} y={1670} s={1.5} flip berries="#7AA8FF" />
        </>
      ) : null}
      <path d={oval(540, 2100, 900, 300)} fill="#1F5E25" opacity={0.1} />
    </SceneSvg>
  );
};
