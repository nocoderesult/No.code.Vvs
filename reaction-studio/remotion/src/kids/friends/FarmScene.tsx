import React from "react";
import { Band, SceneSvg, WIDE_CLOUDS, WIDE_SUN, cloud, oval, wideDrift } from "./kit";

// Fundalul fermei, desenat de noi: cer, soare, câțiva nori, dealuri, un hambar mic, gardul și cărarea.
// Puține lucruri, culori blânde, ca personajele să iasă în față (camerele foarte încărcate le iau copiilor atenția:
// Fisher, Godwin și Seltman, 2014). Singura mișcare: norii plutesc încet.
// Geometria cărării se potrivește cu ParadeShow: linia orizontului 760, locul din față la y = 1372.

const HORIZON = 760;
const FRONT_Y = 1372;
const HALF = 350; // jumătate din lățimea cărării la locul din față

// marginea cărării la înălțimea y (în perspectivă, se strâng spre deal)
const edge = (y: number, sd: number) => 540 + sd * HALF * Math.max(0, (y - HORIZON) / (FRONT_Y - HORIZON));

const Cloud: React.FC<{ x: number; y: number; s: number; id: string }> = ({ x, y, s, id }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={cloud(0, 0, 120, 54, 5, 0.3)} fill={`url(#${id})`} />
    <path d={cloud(-40, 6, 70, 40, 4, 0.3)} fill={`url(#${id})`} />
  </g>
);

const Tree: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -10 0 L -8 -60 L 8 -60 L 10 0 Z" fill="#9A6B43" stroke="#6E4524" strokeWidth={4} strokeLinejoin="round" />
    <path d={cloud(0, -104, 64, 58, 6, 0.16)} fill="url(#fsTree)" stroke="#3F8A3A" strokeWidth={4} />
    <ellipse cx={-22} cy={-128} rx={20} ry={11} fill="#fff" opacity={0.25} transform="rotate(-30 -22 -128)" />
  </g>
);

const Barn: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {/* acoperișul */}
    <path d="M -112 -118 L -86 -176 L 86 -176 L 112 -118 Z" fill="#7C4A45" stroke="#4E2A27" strokeWidth={5} strokeLinejoin="round" />
    {/* peretele */}
    <path d="M -100 -122 L 100 -122 L 100 0 L -100 0 Z" fill="url(#fsBarn)" stroke="#8A2A22" strokeWidth={5} strokeLinejoin="round" />
    {/* ușa cu X alb */}
    <rect x={-40} y={-70} width={80} height={70} fill="#B8382E" stroke="#fff" strokeWidth={7} />
    <path d="M -36 -66 L 36 -4 M 36 -66 L -36 -4" stroke="#fff" strokeWidth={6} />
    {/* fereastra de sus */}
    <rect x={-20} y={-110} width={40} height={30} rx={4} fill="#FFF1C9" stroke="#fff" strokeWidth={6} />
    <rect x={-100} y={-128} width={200} height={10} fill="#fff" opacity={0.9} />
  </g>
);

// gardul: stâlpi și două scânduri, de la x0 la x1, la înălțimea y
const Fence: React.FC<{ x0: number; x1: number; y: number; h: number }> = ({ x0, x1, y, h }) => {
  const n = Math.max(2, Math.round(Math.abs(x1 - x0) / (h * 0.9)));
  const posts = Array.from({ length: n + 1 }).map((_, i) => x0 + ((x1 - x0) * i) / n);
  return (
    <g>
      {[0.32, 0.68].map((k) => (
        <rect key={k} x={Math.min(x0, x1) - 6} y={y - h * k - h * 0.08} width={Math.abs(x1 - x0) + 12} height={h * 0.16} rx={h * 0.06} fill="#E9C089" stroke="#9A6A36" strokeWidth={4} />
      ))}
      {posts.map((px, i) => (
        <path key={i} d={`M ${px - h * 0.09} ${y} L ${px - h * 0.09} ${y - h * 0.9} L ${px} ${y - h} L ${px + h * 0.09} ${y - h * 0.9} L ${px + h * 0.09} ${y} Z`} fill="#F2CF9C" stroke="#9A6A36" strokeWidth={4} strokeLinejoin="round" />
      ))}
    </g>
  );
};

// floricele rare în iarbă (puține, ca să nu încarce)
const Flower: React.FC<{ x: number; y: number; s: number; c: string }> = ({ x, y, s, c }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M 0 0 Q -2 -14 0 -26" stroke="#3E8E3A" strokeWidth={4} fill="none" strokeLinecap="round" />
    {[0, 72, 144, 216, 288].map((a) => (
      <ellipse key={a} cx={0} cy={-38} rx={7} ry={11} fill={c} transform={`rotate(${a} 0 -30)`} />
    ))}
    <circle cx={0} cy={-30} r={6} fill="#FFC83A" />
  </g>
);

const Tuft: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <path transform={`translate(${x} ${y}) scale(${s})`} d="M -20 0 Q -16 -24 -22 -40 Q -6 -22 -4 0 M -6 0 Q 0 -34 4 -48 Q 8 -26 8 0 M 6 0 Q 14 -22 26 -34 Q 20 -14 20 0 Z" fill="#4FAE45" stroke="#3E8E3A" strokeWidth={3} strokeLinejoin="round" />
);

export const FarmScene: React.FC<{ f: number; wide?: boolean }> = ({ f, wide }) => {
  const drift = (sp: number, x0: number) => ((x0 + f * sp + 300) % 1680) - 300;
  const pathD = `M ${edge(790, -1)} 790 L ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940 L ${edge(1940, -1)} 1940 Z`;
  return (
    <SceneSvg wide={wide}>
      <defs>
        <linearGradient id="fsSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#7CCBF5" />
          <stop offset="0.6" stopColor="#BDE7FB" />
          <stop offset="1" stopColor="#E6F7FF" />
        </linearGradient>
        <radialGradient id="fsCloud" cx="0.4" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#E4F2FB" />
        </radialGradient>
        <radialGradient id="fsSun" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF7C2" />
          <stop offset="0.55" stopColor="#FFE27A" />
          <stop offset="1" stopColor="#FFC83A" />
        </radialGradient>
        <radialGradient id="fsGlow" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF6C8" stopOpacity="0.85" />
          <stop offset="1" stopColor="#FFF6C8" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="fsFar" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#B4E3A8" />
          <stop offset="1" stopColor="#9BD48C" />
        </linearGradient>
        <linearGradient id="fsMid" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#9EDB7A" />
          <stop offset="1" stopColor="#84C964" />
        </linearGradient>
        <linearGradient id="fsField" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#8FD06C" />
          <stop offset="0.5" stopColor="#74C257" />
          <stop offset="1" stopColor="#5DB348" />
        </linearGradient>
        <linearGradient id="fsPath" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F2DCAE" />
          <stop offset="1" stopColor="#E7C48A" />
        </linearGradient>
        <radialGradient id="fsTree" cx="0.35" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#8FD872" />
          <stop offset="1" stopColor="#4FA845" />
        </radialGradient>
        <linearGradient id="fsBarn" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#E8574A" />
          <stop offset="1" stopColor="#C93A30" />
        </linearGradient>
      </defs>
      <Band wide={wide}>
        <rect width={1080} height={1920} fill="url(#fsSky)" />
      </Band>
      {/* soarele, blând (pe lat, mai jos: camera de televizor nu vede cerul de sus) */}
      {wide ? (
        <>
          <circle cx={WIDE_SUN[0]} cy={WIDE_SUN[1]} r={190} fill="url(#fsGlow)" />
          <circle cx={WIDE_SUN[0]} cy={WIDE_SUN[1]} r={78} fill="url(#fsSun)" />
          {WIDE_CLOUDS.map(([x0, y, sc, v], i) => (
            <Cloud key={i} x={wideDrift(f, v, x0)} y={y} s={sc} id="fsCloud" />
          ))}
        </>
      ) : (
        <>
          <circle cx={900} cy={150} r={190} fill="url(#fsGlow)" />
          <circle cx={900} cy={150} r={78} fill="url(#fsSun)" />
          <Cloud x={drift(0.25, 140)} y={130} s={0.9} id="fsCloud" />
          <Cloud x={drift(0.18, 820)} y={640} s={0.8} id="fsCloud" />
          <Cloud x={drift(0.22, 180)} y={690} s={0.62} id="fsCloud" />
        </>
      )}
      {/* dealurile din depărtare */}
      <Band wide={wide}>
        <path d="M -40 800 C 120 650 300 640 470 730 C 600 690 760 600 1120 700 L 1120 900 L -40 900 Z" fill="url(#fsFar)" />
      </Band>
      <Tree x={880} y={712} s={0.62} />
      <Tree x={960} y={718} s={0.48} />
      {wide ? (
        <>
          <Tree x={-214} y={688} s={0.56} />
          <Tree x={-560} y={734} s={0.44} />
          <Tree x={1236} y={716} s={0.5} />
        </>
      ) : null}
      <Band wide={wide}>
        <path d="M -40 830 C 160 720 330 740 520 800 C 700 760 880 740 1120 790 L 1120 960 L -40 960 Z" fill="url(#fsMid)" />
      </Band>
      {/* pe lat, hambarul stă mai la stânga, sub abțibilduri nu (rândul lor de sus ar trece peste acoperiș) */}
      <Barn x={wide ? -270 : 190} y={wide ? 792 : 780} s={0.78} />
      {wide ? (
        <>
          <Tree x={1420} y={800} s={0.74} />
          <Tree x={1520} y={812} s={0.58} />
          <Tree x={-430} y={792} s={0.7} />
        </>
      ) : null}
      {/* câmpul */}
      <Band wide={wide}>
        <path d="M -40 812 C 300 790 780 790 1120 812 L 1120 1940 L -40 1940 Z" fill="url(#fsField)" />
      </Band>
      {/* cărarea */}
      <path d={pathD} fill="url(#fsPath)" />
      <path d={`M ${edge(790, -1)} 790 L ${edge(1940, -1)} 1940`} stroke="#D2A86A" strokeWidth={6} opacity={0.6} />
      <path d={`M ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940`} stroke="#D2A86A" strokeWidth={6} opacity={0.6} />
      {/* mijlocul cărării, bătătorit și mai deschis (tot în perspectivă) */}
      <path d={`M ${540 - (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(1940, 1) - 540) * 0.38} 1940 L ${540 - (edge(1940, 1) - 540) * 0.38} 1940 Z`} fill="#FBF0D6" opacity={0.4} />
      {/* gardul, de o parte și de alta a cărării */}
      <Fence x0={wide ? -780 : -20} x1={410} y={905} h={66} />
      <Fence x0={672} x1={wide ? 1860 : 1100} y={905} h={66} />
      {/* puțină iarbă și câteva flori, doar pe margini */}
      <Tuft x={120} y={1120} s={1.2} />
      <Tuft x={960} y={1180} s={1.3} />
      <Tuft x={70} y={1560} s={1.6} />
      <Tuft x={1010} y={1620} s={1.7} />
      <Flower x={150} y={1300} s={1.1} c="#FFFFFF" />
      <Flower x={92} y={1340} s={0.9} c="#FFB3C7" />
      <Flower x={950} y={1420} s={1.15} c="#FFFFFF" />
      <Flower x={1010} y={1380} s={0.85} c="#C9B6FF" />
      <Flower x={170} y={1760} s={1.4} c="#FFB3C7" />
      <Flower x={930} y={1800} s={1.4} c="#FFFFFF" />
      {wide ? (
        <>
          <Tuft x={-260} y={1150} s={1.3} />
          <Tuft x={-540} y={1400} s={1.6} />
          <Tuft x={1330} y={1120} s={1.3} />
          <Tuft x={1580} y={1430} s={1.7} />
          <Flower x={-190} y={1340} s={1.1} c="#FFB3C7" />
          <Flower x={-420} y={1250} s={0.95} c="#FFFFFF" />
          <Flower x={-360} y={1520} s={1.3} c="#C9B6FF" />
          <Flower x={1260} y={1380} s={1.1} c="#FFFFFF" />
          <Flower x={1470} y={1280} s={0.95} c="#FFB3C7" />
          <Flower x={1440} y={1540} s={1.3} c="#FFFFFF" />
        </>
      ) : null}
      {/* jos, iarba e puțin mai închisă, ca privirea să stea pe cărare */}
      <path d={oval(540, 2100, 900, 300)} fill="#2F7A2A" opacity={0.12} />
    </SceneSvg>
  );
};
