import React from "react";
import { Band, SceneSvg, WIDE_CLOUDS, WIDE_SUN, cloud, oval, wideDrift } from "./kit";

// Fundalul junglei, desenat de noi: cer cald, o cascadă mică în depărtare, coronamente rotunde, doi palmieri, frunze
// mari pe margini, liane sus în colțuri și cărarea de pământ. Mijlocul rămâne liber (acolo vin prietenii), iar sus la
// mijloc stă semnul cu întrebarea. Culori blânde, ca personajele să iasă în față (Fisher, Godwin și Seltman, 2014).
// Mișcare puțină: norii, apa cascadei și frunzele care se leagănă încet.
// Geometria cărării e aceeași ca la fermă (ParadeShow): linia orizontului 760, locul din față la y = 1372.

const HORIZON = 760;
const FRONT_Y = 1372;
const HALF = 350;
const edge = (y: number, sd: number) => 540 + sd * HALF * Math.max(0, (y - HORIZON) / (FRONT_Y - HORIZON));
const rnd = (n: number) => (((Math.sin(n * 12.9898) * 43758.5453) % 1) + 1) % 1;

const Cloud: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={cloud(0, 0, 120, 54, 5, 0.3)} fill="url(#jsCloud)" />
    <path d={cloud(-40, 6, 70, 40, 4, 0.3)} fill="url(#jsCloud)" />
  </g>
);

// un rând de coroane rotunde de copaci (pădurea din depărtare)
const Canopy: React.FC<{ y: number; r: number; fill: string; seed: number; line?: string }> = ({ y, r, fill, seed, line }) => {
  const parts: React.ReactNode[] = [];
  for (let i = 0, x = -60; x < 1160; i++, x += r * 1.15) {
    const k = 0.78 + 0.45 * rnd(i + seed * 31);
    parts.push(<circle key={i} cx={x} cy={y - r * k * 0.45} r={r * k} fill={fill} stroke={line} strokeWidth={line ? 3 : 0} />);
  }
  return (
    <g>
      {parts}
      <rect x={-100} y={y - r * 0.4} width={1300} height={300} fill={fill} />
    </g>
  );
};

const cub = (p: number[][], t: number) => {
  const u = 1 - t;
  return [0, 1].map((j) => u * u * u * p[0][j] + 3 * u * u * t * p[1][j] + 3 * u * t * t * p[2][j] + t * t * t * p[3][j]);
};

const Palm: React.FC<{ x: number; y: number; s: number; lean: number; f: number; ph: number }> = ({ x, y, s, lean, f, ph }) => {
  const sway = 2.2 * Math.sin(f * 0.04 + ph);
  const tx = lean * 70;
  const ty = -330;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <path d={`M -20 0 Q ${lean * 26 - 14} -170 ${tx - 11} ${ty} L ${tx + 11} ${ty} Q ${lean * 26 + 14} -170 20 0 Z`} fill="url(#jsTrunk)" stroke="#7A5530" strokeWidth={5} strokeLinejoin="round" />
      {[0.16, 0.32, 0.48, 0.64, 0.8].map((t) => {
        const cx = lean * 70 * t * t;
        const cy = ty * t;
        const w = 19 - t * 8;
        return <path key={t} d={`M ${cx - w} ${cy + 6} Q ${cx} ${cy - 4} ${cx + w} ${cy + 6}`} stroke="#8A6236" strokeWidth={4} fill="none" strokeLinecap="round" />;
      })}
      <g transform={`rotate(${sway} ${tx} ${ty})`}>
        {[-1, 1].map((sd) =>
          [-62, -28, 8].map((a, i) => (
            <path key={`${sd}${a}`} d="M 0 0 C 50 -42 124 -44 178 8 C 122 -12 62 -4 0 0 Z" transform={`translate(${tx} ${ty}) scale(${sd} 1) rotate(${a})`} fill={(i + (sd > 0 ? 1 : 0)) % 2 ? "url(#jsLeafA)" : "url(#jsLeafB)"} stroke="#2E7A2A" strokeWidth={4} strokeLinejoin="round" />
          )),
        )}
        <path d="M 0 0 C 30 -40 60 -100 40 -150 C 20 -100 -8 -50 0 0 Z" transform={`translate(${tx} ${ty})`} fill="url(#jsLeafA)" stroke="#2E7A2A" strokeWidth={4} strokeLinejoin="round" />
        {[-14, 0, 14].map((dx, i) => (
          <circle key={i} cx={tx + dx} cy={ty + 14 + (i === 1 ? 8 : 0)} r={12} fill="#9A6634" stroke="#5E3A18" strokeWidth={3} />
        ))}
      </g>
    </g>
  );
};

// frunză mare de banan pe margine (în față), cu nervuri
const BigLeaf: React.FC<{ x: number; y: number; s: number; rot: number; flip?: boolean; f: number; ph: number; fill: string }> = ({ x, y, s, rot, flip, f, ph, fill }) => {
  const sway = 1.6 * Math.sin(f * 0.05 + ph);
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s}) rotate(${rot + sway})`}>
      <path d="M 0 0 C 30 -80 140 -170 300 -180 C 262 -88 150 -8 0 0 Z" fill={fill} stroke="#1F5E25" strokeWidth={5} strokeLinejoin="round" />
      <path d="M 4 -4 C 80 -70 180 -138 294 -176" stroke="#1F5E25" strokeWidth={4} fill="none" opacity={0.55} />
      {[0.25, 0.42, 0.6, 0.78].map((t) => {
        const [mx, my] = cub([[4, -4], [80, -70], [180, -138], [294, -176]], t);
        return (
          <g key={t} opacity={0.45}>
            <path d={`M ${mx} ${my} q ${-26 + t * 10} ${-30 + t * 6} ${-30 + t * 14} ${-44 + t * 14}`} stroke="#1F5E25" strokeWidth={3} fill="none" />
            <path d={`M ${mx} ${my} q ${30 - t * 6} ${16 - t * 4} ${44 - t * 14} ${22 - t * 8}`} stroke="#1F5E25" strokeWidth={3} fill="none" />
          </g>
        );
      })}
      <path d="M 40 -40 C 90 -90 150 -130 220 -150" stroke="#FFFFFF" strokeWidth={6} fill="none" opacity={0.18} strokeLinecap="round" />
    </g>
  );
};

const Vine: React.FC<{ x: number; len: number; bend: number; f: number; ph: number }> = ({ x, len, bend, f, ph }) => {
  const sw = 6 * Math.sin(f * 0.05 + ph);
  const p = [[x, -20], [x + bend, len * 0.35], [x - bend + sw, len * 0.7], [x + sw, len]];
  return (
    <g>
      <path d={`M ${p[0][0]} ${p[0][1]} C ${p[1][0]} ${p[1][1]} ${p[2][0]} ${p[2][1]} ${p[3][0]} ${p[3][1]}`} stroke="#3E7D2E" strokeWidth={9} fill="none" strokeLinecap="round" />
      {[0.18, 0.34, 0.5, 0.66, 0.82, 0.97].map((t, i) => {
        const [lx, ly] = cub(p, t);
        const sd = i % 2 ? 1 : -1;
        return <ellipse key={t} cx={lx + sd * 14} cy={ly} rx={17} ry={9} fill={i % 3 ? "#5DB54A" : "#78C95E"} stroke="#2E7A2A" strokeWidth={3} transform={`rotate(${sd * 30} ${lx + sd * 14} ${ly})`} />;
      })}
    </g>
  );
};

const Hibiscus: React.FC<{ x: number; y: number; s: number; c: string; line: string }> = ({ x, y, s, c, line }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[0, 72, 144, 216, 288].map((a) => (
      <ellipse key={a} cx={0} cy={-17} rx={14} ry={19} fill={c} stroke={line} strokeWidth={2.5} transform={`rotate(${a})`} />
    ))}
    <circle r={7} fill="#FFE27A" stroke="#D9A21E" strokeWidth={2} />
  </g>
);

const Fern: React.FC<{ x: number; y: number; s: number; flip?: boolean }> = ({ x, y, s, flip }) => (
  <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
    {[-50, -20, 10].map((a, i) => (
      <path key={a} d="M 0 0 C 10 -40 40 -70 80 -78 C 50 -60 26 -30 0 0 Z" transform={`rotate(${a - 20})`} fill={i === 1 ? "#4FAE45" : "#5FBE52"} stroke="#2E7A2A" strokeWidth={3} strokeLinejoin="round" />
    ))}
    {[-130, -100].map((a) => (
      <path key={a} d="M 0 0 C 10 -40 40 -70 80 -78 C 50 -60 26 -30 0 0 Z" transform={`scale(-1 1) rotate(${a + 80})`} fill="#4FAE45" stroke="#2E7A2A" strokeWidth={3} strokeLinejoin="round" />
    ))}
  </g>
);

const Rock: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={oval(0, -22, 46, 28, 12, 0.1, 0.2)} fill="url(#jsRock)" stroke="#6F7E7A" strokeWidth={4} />
    <path d={cloud(-8, -44, 26, 10, 4, 0.3)} fill="#6CBF57" stroke="#3E8E3A" strokeWidth={3} />
  </g>
);

export const JungleScene: React.FC<{ f: number; wide?: boolean }> = ({ f, wide }) => {
  const drift = (sp: number, x0: number) => ((x0 + f * sp + 300) % 1680) - 300;
  const pathD = `M ${edge(790, -1)} 790 L ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940 L ${edge(1940, -1)} 1940 Z`;
  return (
    <SceneSvg wide={wide}>
      <defs>
        <linearGradient id="jsSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#72CDEB" />
          <stop offset="0.55" stopColor="#B9EAF2" />
          <stop offset="1" stopColor="#E6F8EE" />
        </linearGradient>
        <radialGradient id="jsCloud" cx="0.4" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#E2F3F4" />
        </radialGradient>
        <radialGradient id="jsSun" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF7C2" />
          <stop offset="0.55" stopColor="#FFE27A" />
          <stop offset="1" stopColor="#FFC83A" />
        </radialGradient>
        <radialGradient id="jsGlow" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF6C8" stopOpacity="0.85" />
          <stop offset="1" stopColor="#FFF6C8" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="jsMount" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#A6DCC6" />
          <stop offset="1" stopColor="#8CCDB2" />
        </linearGradient>
        <linearGradient id="jsCliff" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#9FBFB0" />
          <stop offset="1" stopColor="#7FA393" />
        </linearGradient>
        <linearGradient id="jsField" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#86CC63" />
          <stop offset="0.5" stopColor="#6CBC52" />
          <stop offset="1" stopColor="#58AC45" />
        </linearGradient>
        <linearGradient id="jsPath" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#EED6A4" />
          <stop offset="1" stopColor="#DFB979" />
        </linearGradient>
        <linearGradient id="jsTrunk" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#D4A56E" />
          <stop offset="1" stopColor="#A8784A" />
        </linearGradient>
        <radialGradient id="jsLeafA" cx="0.3" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#8FD872" />
          <stop offset="1" stopColor="#4FA845" />
        </radialGradient>
        <radialGradient id="jsLeafB" cx="0.3" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#7CCB62" />
          <stop offset="1" stopColor="#3F9A3C" />
        </radialGradient>
        <radialGradient id="jsRock" cx="0.35" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#D6E0DC" />
          <stop offset="1" stopColor="#A4B3AE" />
        </radialGradient>
      </defs>
      <Band wide={wide}>
        <rect width={1080} height={1920} fill="url(#jsSky)" />
      </Band>
      {wide ? (
        <>
          <circle cx={WIDE_SUN[0]} cy={WIDE_SUN[1]} r={190} fill="url(#jsGlow)" />
          <circle cx={WIDE_SUN[0]} cy={WIDE_SUN[1]} r={78} fill="url(#jsSun)" />
          {WIDE_CLOUDS.map(([x0, y, sc, v], i) => (
            <Cloud key={i} x={wideDrift(f, v, x0)} y={y} s={sc} />
          ))}
        </>
      ) : (
        <>
          <circle cx={900} cy={150} r={190} fill="url(#jsGlow)" />
          <circle cx={900} cy={150} r={78} fill="url(#jsSun)" />
          <Cloud x={drift(0.22, 160)} y={140} s={0.85} />
          <Cloud x={drift(0.17, 760)} y={560} s={0.7} />
        </>
      )}
      {/* munții din depărtare și cascada */}
      <Band wide={wide}>
        <path d="M -40 760 C 60 600 160 520 260 560 C 340 500 420 470 520 560 C 620 520 760 560 860 600 C 960 560 1040 590 1120 640 L 1120 900 L -40 900 Z" fill="url(#jsMount)" />
      </Band>
      {/* pe lat, cascada se mută în stânga: la locul ei de pe verticală ar sta sub tăblița cu titlul */}
      <g transform={wide ? "translate(-560 0)" : undefined}>
        <path d="M 120 760 L 132 560 C 150 520 250 520 268 560 L 282 760 Z" fill="url(#jsCliff)" stroke="#6E9282" strokeWidth={4} strokeLinejoin="round" />
        <path d={cloud(200, 546, 86, 22, 6, 0.3)} fill="#7CC27A" stroke="#4F9A52" strokeWidth={3} />
        <rect x={176} y={556} width={50} height={204} rx={12} fill="#E9F9FF" />
        {[188, 201, 214].map((x, i) => (
          <path key={x} d={`M ${x} 560 L ${x} 760`} stroke="#A8DDF2" strokeWidth={4} strokeDasharray="26 20" strokeDashoffset={-f * 3 - i * 14} strokeLinecap="round" />
        ))}
        <path d={cloud(201, 742, 64, 22, 5, 0.35)} fill="#FFFFFF" opacity={0.85} />
      </g>
      <Band wide={wide}>
        <Canopy y={762} r={56} fill="#93D3A4" seed={1} />
      </Band>
      <Palm x={150} y={800} s={0.95} lean={0.6} f={f} ph={0} />
      <Palm x={958} y={792} s={1.08} lean={-0.5} f={f} ph={1.7} />
      {wide ? (
        <>
          <Palm x={-330} y={796} s={1.0} lean={0.4} f={f} ph={0.9} />
          <Palm x={-560} y={804} s={0.82} lean={-0.3} f={f} ph={2.4} />
          <Palm x={1400} y={798} s={0.95} lean={-0.6} f={f} ph={3.1} />
        </>
      ) : null}
      <Band wide={wide}>
        <Canopy y={806} r={44} fill="#74C26D" seed={2} line="#5CAA58" />
      </Band>
      {/* jos, pământul junglei și cărarea */}
      <Band wide={wide}>
        <path d="M -40 812 C 300 794 780 794 1120 812 L 1120 1940 L -40 1940 Z" fill="url(#jsField)" />
      </Band>
      <path d={pathD} fill="url(#jsPath)" />
      <path d={`M ${edge(790, -1)} 790 L ${edge(1940, -1)} 1940`} stroke="#C99D5E" strokeWidth={6} opacity={0.55} />
      <path d={`M ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940`} stroke="#C99D5E" strokeWidth={6} opacity={0.55} />
      <path d={`M ${540 - (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(1940, 1) - 540) * 0.38} 1940 L ${540 - (edge(1940, 1) - 540) * 0.38} 1940 Z`} fill="#FBF0D6" opacity={0.35} />
      {[[470, 1010, 0.5], [640, 1200, 0.6], [400, 1500, 0.8], [700, 1690, 0.9]].map(([x, y, s]) => (
        <ellipse key={x} cx={x} cy={y} rx={14 * s} ry={7 * s} fill="#C9A46A" opacity={0.6} />
      ))}
      {/* ferigi și pietre pe margini */}
      <Fern x={300} y={930} s={0.7} />
      <Fern x={790} y={940} s={0.75} flip />
      <Rock x={250} y={1060} s={0.9} />
      <Rock x={860} y={1110} s={1.0} />
      <Fern x={120} y={1230} s={1.1} />
      <Fern x={970} y={1270} s={1.15} flip />
      <Hibiscus x={196} y={1290} s={1.0} c="#FF6F8E" line="#C93E62" />
      <Hibiscus x={900} y={1330} s={0.9} c="#FFB3C7" line="#D9708F" />
      {wide ? (
        <>
          <Fern x={-240} y={1000} s={0.85} />
          <Rock x={-420} y={1180} s={1.0} />
          <Fern x={-560} y={1420} s={1.2} flip />
          <Hibiscus x={-300} y={1360} s={1.05} c="#FF8A5C" line="#C9552E" />
          <Fern x={1320} y={1010} s={0.85} flip />
          <Rock x={1500} y={1210} s={0.95} />
          <Fern x={1640} y={1440} s={1.2} />
          <Hibiscus x={1380} y={1380} s={1.0} c="#FF6F8E" line="#C93E62" />
          {/* pe lat, lianele și frunzișul de sus vin în colțurile ecranului lat (sus de tot camera nu vede) */}
          <g transform="translate(0 330)">
            <Vine x={-600} len={330} bend={26} f={f} ph={0.4} />
            <Vine x={-520} len={230} bend={-18} f={f} ph={1.8} />
            <Vine x={1690} len={340} bend={-28} f={f} ph={1.1} />
            <Vine x={1610} len={240} bend={22} f={f} ph={2.6} />
            <path d={cloud(-600, 0, 190, 76, 7, 0.25)} fill="url(#jsLeafB)" stroke="#2E7A2A" strokeWidth={4} />
            <path d={cloud(1690, 4, 190, 80, 7, 0.25)} fill="url(#jsLeafB)" stroke="#2E7A2A" strokeWidth={4} />
          </g>
        </>
      ) : null}
      {/* frunzele mari din față, în colțuri */}
      {/* pe lat, în colțurile de jos ale ecranului lat */}
      <BigLeaf x={wide ? -660 : -30} y={wide ? 1700 : 1940} s={1.25} rot={-8} f={f} ph={0.3} fill="url(#jsLeafB)" />
      <BigLeaf x={wide ? -630 : -20} y={wide ? 1560 : 1760} s={0.95} rot={-30} f={f} ph={1.1} fill="url(#jsLeafA)" />
      <BigLeaf x={wide ? 1740 : 1110} y={wide ? 1700 : 1940} s={1.25} rot={-8} flip f={f} ph={2.0} fill="url(#jsLeafB)" />
      <BigLeaf x={wide ? 1710 : 1100} y={wide ? 1580 : 1780} s={0.95} rot={-30} flip f={f} ph={2.6} fill="url(#jsLeafA)" />
      <Hibiscus x={150} y={1640} s={1.3} c="#FF8A5C" line="#C9552E" />
      <Hibiscus x={940} y={1700} s={1.3} c="#FF6F8E" line="#C93E62" />
      {/* lianele, sus în colțuri */}
      <Vine x={40} len={420} bend={30} f={f} ph={0} />
      <Vine x={110} len={300} bend={-20} f={f} ph={1.3} />
      <Vine x={1040} len={440} bend={-30} f={f} ph={0.7} />
      <Vine x={968} len={290} bend={24} f={f} ph={2.1} />
      <path d={cloud(60, -10, 170, 70, 7, 0.25)} fill="url(#jsLeafB)" stroke="#2E7A2A" strokeWidth={4} />
      <path d={cloud(1030, -6, 170, 74, 7, 0.25)} fill="url(#jsLeafB)" stroke="#2E7A2A" strokeWidth={4} />
      <path d={oval(540, 2100, 900, 300)} fill="#1F5E25" opacity={0.12} />
    </SceneSvg>
  );
};
