import React from "react";
import { cloud, oval } from "./friends/kit";

// „Lumea lui Blup”: ferma-grădină în care se joacă „Cine se ascunde?”. Până acum fundalul era un studio colorat, gol;
// canalele mari pentru copii (CoComelon, Pinkfong, BabyBus) pun personajele într-o lume adevărată, luminoasă, cu
// forme rotunde și camera la înălțimea copilului (docs/KNOWHOW.md). Lumea are adâncime, ca în animația clasică:
// straturi de la departe la aproape, cele îndepărtate mai șterse și mai simple, cele apropiate mai colorate și mai
// bogate, iar la panoramare fiecare strat se mișcă cu viteza lui (paralaxă). Și e vie: norii plutesc, păsările trec,
// fluturii zboară, moara se învârte, iarba și florile se leagănă, din hornul casei iese fum.
//
// Camera merge pe cărare de la un tufiș la altul (cam = câți pixeli de cărare). Fiecare strat se repetă exact o dată
// pe „ocol” (loop pixeli de cărare): după ultimul animal camera ajunge iar la primul tufiș, iar cadrul e identic cu
// începutul (finalul în buclă din WordsShow). La fel timpul: tot ce se mișcă singur (nori, păsări, frunze, moara)
// face un număr întreg de ture pe durata clipului (T cadre), deci ultimul cadru se leagă perfect de primul.

export const HORIZON = 830;
export const PATH_TOP = 1296; // cărarea: tufișurile stau pe marginea ei din spate, Blup pe ea
export const PATH_BOT = 1668;

const mod = (a: number, m: number) => ((a % m) + m) % m;
const f1 = (v: number) => v.toFixed(1);
const rnd = (seed: number) => {
  let s = (seed * 9301 + 49297) % 233280;
  return () => {
    s = (s * 9301 + 49297) % 233280;
    return s / 233280;
  };
};

// un strat care se repetă la fiecare `period` pixeli și se mișcă cu `k` din viteza camerei
// adâncimea de câmp (ca la un obiectiv adevărat): planurile din spate și cel din față se estompează, iar planul lui
// Blup rămâne clar; filtrele wB1..wB6 sunt în <defs>, de la ușor la puternic
const BLURS = [0, 0.8, 1.6, 2.6, 3.6, 4.8, 7];
const blurId = (b: number) => {
  if (b <= 0.3) return undefined;
  let k = 1;
  for (let i = 1; i < BLURS.length; i++) if (Math.abs(BLURS[i] - b) < Math.abs(BLURS[k] - b)) k = i;
  return `url(#wB${k})`;
};

const Layer: React.FC<{ cam: number; k: number; period: number; blur?: number; children: React.ReactNode }> = ({ cam, k, period, blur = 0, children }) => {
  const off = mod(cam * k, period);
  const out: number[] = [];
  for (let c = -2; c <= Math.ceil(1500 / period) + 1; c++) {
    const dx = c * period - off;
    if (dx < 1500 && dx + period > -500) out.push(dx);
  }
  return (
    <g filter={blurId(blur)}>
      {out.map((dx, i) => (
        <g key={i} transform={`translate(${f1(dx)} 0)`}>
          {children}
        </g>
      ))}
    </g>
  );
};

// un deal care se repetă exact (sinusuri cu număr întreg de valuri pe perioadă)
const hill = (P: number, base: number, waves: [number, number, number][], bottom = 1960) => {
  const pts: string[] = [];
  for (let x = -2; x <= P + 2; x += 10) {
    let y = base;
    for (const [a, c, ph] of waves) y -= a * Math.sin((2 * Math.PI * c * x) / P + ph);
    pts.push(`${f1(x)} ${f1(y)}`);
  }
  return `M -2 ${bottom} L ${pts.join(" L ")} L ${P + 2} ${bottom} Z`;
};
const hillY = (P: number, base: number, waves: [number, number, number][], x: number) => {
  let y = base;
  for (const [a, c, ph] of waves) y -= a * Math.sin((2 * Math.PI * c * x) / P + ph);
  return y;
};

// —— lucrurile din lume ——
const Tree: React.FC<{ x: number; y: number; s: number; tone?: number; a: number }> = ({ x, y, s, tone = 0, a }) => {
  const sway = 1.2 * Math.sin(a + x * 0.01);
  const leaf = ["url(#wTree)", "url(#wTree2)"][tone % 2];
  return (
    <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s})`}>
      <ellipse cx={0} cy={2} rx={58} ry={12} fill="#2F7A2A" opacity={0.18} />
      <path d="M -11 0 Q -8 -40 -7 -70 L 7 -70 Q 8 -40 11 0 Z" fill="#A0703F" stroke="#6E4524" strokeWidth={4} strokeLinejoin="round" />
      <g transform={`rotate(${f1(sway)} 0 -70)`}>
        <path d={cloud(0, -122, 70, 64, 7, 0.14)} fill={leaf} stroke="#3B8A36" strokeWidth={4} />
        <path d={cloud(-26, -142, 30, 24, 5, 0.18)} fill="#FFFFFF" opacity={0.18} />
        {[[-30, -110], [22, -96], [30, -150], [-8, -170]].map(([ax, ay], i) => (
          <circle key={i} cx={ax} cy={ay} r={6} fill={["#FF6B6B", "#FFD93B"][tone % 2]} stroke="#B3412F" strokeWidth={2} opacity={tone === 1 ? 0 : 1} />
        ))}
      </g>
    </g>
  );
};

const Pine: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s})`}>
    <rect x={-6} y={-24} width={12} height={26} rx={4} fill="#8A5A33" />
    {[0, 1, 2].map((i) => (
      <path key={i} d={`M ${-44 + i * 9} ${-18 - i * 36} Q 0 ${-74 - i * 36} ${44 - i * 9} ${-18 - i * 36} Q 0 ${-6 - i * 36} ${-44 + i * 9} ${-18 - i * 36} Z`} fill={["#3E9B52", "#4BAE5E", "#5CC06C"][i]} stroke="#2E7A3E" strokeWidth={3} />
    ))}
  </g>
);

const Barn: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s})`}>
    <ellipse cx={0} cy={4} rx={140} ry={16} fill="#2F7A2A" opacity={0.18} />
    <path d="M -118 -120 L -90 -182 L 90 -182 L 118 -120 Z" fill="#7C4A45" stroke="#4E2A27" strokeWidth={5} strokeLinejoin="round" />
    <path d="M -104 -124 L 104 -124 L 104 0 L -104 0 Z" fill="url(#wBarn)" stroke="#8A2A22" strokeWidth={5} strokeLinejoin="round" />
    {[-70, -40, 40, 70].map((px) => (
      <path key={px} d={`M ${px} -118 L ${px} -6`} stroke="#B8382E" strokeWidth={3} opacity={0.6} />
    ))}
    <rect x={-42} y={-74} width={84} height={74} rx={3} fill="#B8382E" stroke="#fff" strokeWidth={7} />
    <path d="M -38 -70 L 38 -4 M 38 -70 L -38 -4" stroke="#fff" strokeWidth={6} />
    <circle cx={0} cy={-150} r={18} fill="#FFF1C9" stroke="#fff" strokeWidth={6} />
    <rect x={-104} y={-130} width={208} height={10} fill="#fff" opacity={0.9} />
  </g>
);

const Silo: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s})`}>
    <path d="M -38 0 L -38 -190 L 38 -190 L 38 0 Z" fill="#DCE6EE" stroke="#8A9AA8" strokeWidth={5} />
    {[-150, -110, -70, -30].map((py) => (
      <path key={py} d={`M -38 ${py} L 38 ${py}`} stroke="#AFC0CC" strokeWidth={4} />
    ))}
    <path d="M -44 -188 Q 0 -250 44 -188 Z" fill="#7C9CB8" stroke="#53708C" strokeWidth={5} strokeLinejoin="round" />
    <rect x={-30} y={-180} width={14} height={170} rx={6} fill="#FFFFFF" opacity={0.35} />
  </g>
);

const Windmill: React.FC<{ x: number; y: number; s: number; rot: number }> = ({ x, y, s, rot }) => (
  <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s})`}>
    <path d="M -46 0 L -30 -210 L 30 -210 L 46 0 Z" fill="#FFF4E0" stroke="#C9A77E" strokeWidth={5} strokeLinejoin="round" />
    <path d="M -40 -205 Q 0 -262 40 -205 Z" fill="#E46B5A" stroke="#A8443A" strokeWidth={5} strokeLinejoin="round" />
    <rect x={-14} y={-56} width={28} height={56} rx={13} fill="#C98B55" stroke="#8E5B2E" strokeWidth={4} />
    <circle cx={0} cy={-130} r={13} fill="#BDE7FB" stroke="#C9A77E" strokeWidth={4} />
    <g transform={`translate(0 -214) rotate(${f1(rot)})`}>
      {[0, 90, 180, 270].map((a) => (
        <g key={a} transform={`rotate(${a})`}>
          <rect x={-5} y={-150} width={10} height={150} rx={4} fill="#9A6B43" />
          <path d="M 6 -146 L 40 -140 L 40 -32 L 6 -30 Z" fill="#FFFFFF" stroke="#C9A77E" strokeWidth={4} strokeLinejoin="round" />
          <path d="M 12 -110 L 36 -108 M 12 -72 L 36 -70" stroke="#E6D6BC" strokeWidth={3} />
        </g>
      ))}
      <circle cx={0} cy={0} r={14} fill="#E46B5A" stroke="#A8443A" strokeWidth={4} />
    </g>
  </g>
);

// căsuța lui Blup: acoperiș roz, fereastră rotundă, horn cu fum
const House: React.FC<{ x: number; y: number; s: number; u: number }> = ({ x, y, s, u }) => (
  <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s})`}>
    <ellipse cx={0} cy={4} rx={130} ry={15} fill="#2F7A2A" opacity={0.18} />
    <rect x={50} y={-210} width={30} height={70} rx={6} fill="#C27A5A" stroke="#8E4E33" strokeWidth={4} />
    {[0, 1, 2].map((i) => {
      const t = mod(u + i / 3, 1);
      return <circle key={i} cx={65 + 18 * t + 6 * Math.sin(t * 8)} cy={-220 - 90 * t} r={10 + 16 * t} fill="#FFFFFF" opacity={0.75 * (1 - t)} />;
    })}
    <path d="M -100 -96 L -100 0 L 100 0 L 100 -96 Z" fill="#FFF0D6" stroke="#D4A77A" strokeWidth={5} strokeLinejoin="round" />
    <path d="M -124 -90 Q -60 -196 0 -200 Q 60 -196 124 -90 Q 0 -110 -124 -90 Z" fill="#FF7AA8" stroke="#C94A7A" strokeWidth={5} strokeLinejoin="round" />
    <path d="M -84 -132 Q -40 -176 0 -180" stroke="#FFFFFF" strokeWidth={8} strokeLinecap="round" opacity={0.45} fill="none" />
    <rect x={-26} y={-70} width={52} height={70} rx={24} fill="#8FD0F5" stroke="#4B8AB8" strokeWidth={5} />
    <circle cx={14} cy={-34} r={5} fill="#FFD93B" />
    <circle cx={-62} cy={-56} r={20} fill="#FFF7C2" stroke="#D4A77A" strokeWidth={5} />
    <circle cx={62} cy={-56} r={20} fill="#FFF7C2" stroke="#D4A77A" strokeWidth={5} />
    {[-82, -62, -42, 42, 62, 82].map((px, i) => (
      <circle key={i} cx={px} cy={-4} r={9} fill={["#FF6B90", "#FFD93B", "#FFFFFF"][i % 3]} stroke="#3E8E3A" strokeWidth={2} />
    ))}
  </g>
);

const Hay: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s})`}>
    <ellipse cx={0} cy={4} rx={70} ry={12} fill="#2F7A2A" opacity={0.2} />
    <path d={oval(0, -44, 64, 46, 16, 0.35)} fill="url(#wHay)" stroke="#C08A2E" strokeWidth={5} />
    {[-30, -10, 12, 32].map((px) => (
      <path key={px} d={`M ${px} -84 Q ${px + 6} -44 ${px} -4`} stroke="#D8A646" strokeWidth={4} fill="none" opacity={0.8} />
    ))}
  </g>
);

const Fence: React.FC<{ x0: number; x1: number; y: number; h: number }> = ({ x0, x1, y, h }) => {
  const n = Math.max(2, Math.round((x1 - x0) / (h * 0.95)));
  return (
    <g>
      {[0.34, 0.68].map((k) => (
        <rect key={k} x={x0 - 6} y={y - h * k - h * 0.08} width={x1 - x0 + 12} height={h * 0.16} rx={h * 0.06} fill="#F0CF9A" stroke="#A8783F" strokeWidth={4} />
      ))}
      {Array.from({ length: n + 1 }).map((_, i) => {
        const px = x0 + ((x1 - x0) * i) / n;
        return <path key={i} d={`M ${f1(px - h * 0.09)} ${y} L ${f1(px - h * 0.09)} ${f1(y - h * 0.9)} L ${f1(px)} ${y - h} L ${f1(px + h * 0.09)} ${f1(y - h * 0.9)} L ${f1(px + h * 0.09)} ${y} Z`} fill="#F8DDB0" stroke="#A8783F" strokeWidth={4} strokeLinejoin="round" />;
      })}
    </g>
  );
};

const Flower: React.FC<{ x: number; y: number; s: number; c: string; a: number }> = ({ x, y, s, c, a }) => {
  const r = 5 * Math.sin(a + x * 0.013);
  return (
    <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s}) rotate(${f1(r)})`}>
      <path d="M 0 0 Q -3 -16 0 -30" stroke="#3E8E3A" strokeWidth={4} fill="none" strokeLinecap="round" />
      <ellipse cx={-8} cy={-14} rx={8} ry={4} fill="#4FAE45" transform="rotate(-30 -8 -14)" />
      {[0, 72, 144, 216, 288].map((a) => (
        <ellipse key={a} cx={0} cy={-44} rx={8} ry={12} fill={c} transform={`rotate(${a} 0 -34)`} />
      ))}
      <circle cx={0} cy={-34} r={7} fill="#FFC83A" />
    </g>
  );
};

const Tulip: React.FC<{ x: number; y: number; s: number; c: string; a: number }> = ({ x, y, s, c, a }) => {
  const r = 4 * Math.sin(a + x * 0.011);
  return (
    <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s}) rotate(${f1(r)})`}>
      <path d="M 0 0 Q 4 -30 0 -60" stroke="#3E8E3A" strokeWidth={6} fill="none" strokeLinecap="round" />
      <path d="M 0 -8 Q -30 -30 -22 -56 Q -6 -36 0 -18 Z" fill="#4FAE45" />
      <path d="M -18 -60 Q -20 -96 -8 -94 L 0 -78 L 8 -94 Q 20 -96 18 -60 Q 0 -48 -18 -60 Z" fill={c} stroke="rgba(0,0,0,0.15)" strokeWidth={3} />
    </g>
  );
};

const Tuft: React.FC<{ x: number; y: number; s: number; a: number; c?: string }> = ({ x, y, s, a, c = "#4FAE45" }) => {
  const r = 4 * Math.sin(a + x * 0.02);
  return (
    <path transform={`translate(${f1(x)} ${f1(y)}) scale(${s}) rotate(${f1(r)})`} d="M -20 0 Q -16 -24 -22 -40 Q -6 -22 -4 0 M -6 0 Q 0 -34 4 -48 Q 8 -26 8 0 M 6 0 Q 14 -22 26 -34 Q 20 -14 20 0 Z" fill={c} stroke="#3E8E3A" strokeWidth={2} strokeLinejoin="round" />
  );
};

// frunzele mari din prim-plan (încadrează imaginea, ca în desenele animate)
const BigLeaf: React.FC<{ x: number; y: number; s: number; rot: number; a: number; c?: string }> = ({ x, y, s, rot, a, c = "#3FA34D" }) => (
  <g transform={`translate(${f1(x)} ${f1(y)}) rotate(${f1(rot + 3 * Math.sin(a + x * 0.01))}) scale(${s})`}>
    <path d="M 0 0 Q -70 -90 0 -230 Q 70 -90 0 0 Z" fill={c} stroke="#2B7A37" strokeWidth={5} />
    <path d="M 0 -8 L 0 -214" stroke="#7FD08A" strokeWidth={5} strokeLinecap="round" opacity={0.8} />
    {[-60, -110, -160].map((py) => (
      <path key={py} d={`M 0 ${py} Q 22 ${py - 14} 34 ${py - 34} M 0 ${py} Q -22 ${py - 14} -34 ${py - 34}`} stroke="#7FD08A" strokeWidth={3} fill="none" opacity={0.6} />
    ))}
  </g>
);

const Bird: React.FC<{ x: number; y: number; s: number; a: number }> = ({ x, y, s, a }) => {
  const w = 10 * Math.sin(a);
  return <path transform={`translate(${f1(x)} ${f1(y)}) scale(${s})`} d={`M -22 ${f1(-w)} Q -10 -6 0 2 Q 10 -6 22 ${f1(-w)}`} stroke="#4A4E7A" strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" />;
};

const Butterfly: React.FC<{ x: number; y: number; s: number; a: number; a2: number; c: string; c2: string }> = ({ x, y, s, a, a2, c, c2 }) => {
  const k = 0.25 + 0.75 * Math.abs(Math.sin(a));
  return (
    <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s}) rotate(${f1(8 * Math.sin(a2))})`}>
      <g transform={`scale(${k.toFixed(3)} 1)`}>
        <path d="M 0 -2 Q -30 -34 -36 -10 Q -38 6 0 2 Z" fill={c} stroke="#7A3E14" strokeWidth={2.5} />
        <path d="M 0 2 Q -26 30 -16 34 Q -4 34 0 6 Z" fill={c2} stroke="#7A3E14" strokeWidth={2.5} />
        <path d="M 0 -2 Q 30 -34 36 -10 Q 38 6 0 2 Z" fill={c} stroke="#7A3E14" strokeWidth={2.5} />
        <path d="M 0 2 Q 26 30 16 34 Q 4 34 0 6 Z" fill={c2} stroke="#7A3E14" strokeWidth={2.5} />
        <circle cx={-20} cy={-12} r={5} fill="#FFFFFF" opacity={0.7} />
        <circle cx={20} cy={-12} r={5} fill="#FFFFFF" opacity={0.7} />
      </g>
      <ellipse cx={0} cy={4} rx={4} ry={14} fill="#5A3A22" />
      <path d="M -2 -8 Q -8 -22 -12 -24 M 2 -8 Q 8 -22 12 -24" stroke="#5A3A22" strokeWidth={2} fill="none" />
    </g>
  );
};

const Cloud: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${f1(x)} ${f1(y)}) scale(${s})`}>
    <path d={cloud(0, 0, 130, 56, 6, 0.28)} fill="url(#wCloud)" />
    <path d={cloud(-46, 8, 74, 40, 4, 0.3)} fill="url(#wCloud)" />
    <path d={cloud(56, 12, 64, 34, 4, 0.3)} fill="url(#wCloud)" />
  </g>
);

// —— straturile ——
// Pentru un ocol `loop`, stratul cu viteza k are perioada loop·k: la cam = loop toate sunt exact ca la cam = 0.
// t = cadrul (0..T-1), T = durata clipului în cadre
// dof: 0 = totul clar (ca până acum), 1 = adâncime de câmp de film (fundalul și prim-planul estompate)
type WorldProps = { cam: number; t: number; T: number; loop: number; spots: number[]; dof?: number };

const FAR: [number, number, number][] = [[46, 1, 0.4], [20, 2, 1.9]];
const MID: [number, number, number][] = [[34, 1, 2.2], [14, 3, 0.6]];

export const World: React.FC<WorldProps> = ({ cam, t, T, loop, spots, dof = 0 }) => {
  // o mișcare „cam cu viteza rate (radiani pe cadru)”, rotunjită la un număr întreg de ture pe tot clipul
  const A = (rate: number, ph = 0) => (t * 2 * Math.PI * Math.max(1, Math.round((rate * T) / (2 * Math.PI)))) / T + ph;
  const cyc = (period: number) => (t * Math.max(1, Math.round(T / period))) / T; // ture întregi, ca fracție (0..)
  const aSway = A(0.05);
  const aFlower = A(0.06);
  const aTuft = A(0.07);
  const aLeaf = A(0.04);
  const P1 = loop * 0.18; // dealurile îndepărtate
  const P2 = loop * 0.3; // dealurile cu ogoare
  const P3 = loop * 0.5; // ferma: hambarul, moara, căsuța, copacii
  const P4 = loop * 0.62; // gardul
  const rows = [
    { k: 0.68, y: 930, s: 0.55, n: 15, seed: 3 },
    { k: 0.78, y: 1010, s: 0.7, n: 13, seed: 5 },
    { k: 0.88, y: 1110, s: 0.86, n: 11, seed: 7 },
    { k: 0.95, y: 1220, s: 1.0, n: 9, seed: 9 },
  ];
  const near = { k: 1.12, n: 9, seed: 11 };
  const fg = { k: 1.35, seed: 13 };
  const FLOWERS = ["#FFFFFF", "#FFB3C7", "#FFD93B", "#C9B6FF", "#FF8A80", "#FFFFFF"];

  // cărarea, care se repetă la fiecare `loop` pixeli (marginea din spate are mici valuri)
  const top = (x: number) => PATH_TOP + 16 * Math.sin((2 * Math.PI * 2 * x) / loop + 0.7) + 8 * Math.sin((2 * Math.PI * 5 * x) / loop);
  const bot = (x: number) => PATH_BOT + 20 * Math.sin((2 * Math.PI * 3 * x) / loop + 1.3);
  // umplutura e închisă, dar conturul se trage doar pe marginile de sus și de jos (altfel s-ar vedea o linie verticală
  // la îmbinarea dintre două ocoluri)
  const [pathD, edgeTop, edgeBot] = (() => {
    const a: string[] = [];
    const b: string[] = [];
    for (let x = -2; x <= loop + 2; x += 16) {
      a.push(`${f1(x)} ${f1(top(x))}`);
      b.push(`${f1(x)} ${f1(bot(x))}`);
    }
    return [`M ${a.join(" L ")} L ${[...b].reverse().join(" L ")} Z`, `M ${a.join(" L ")}`, `M ${b.join(" L ")}`];
  })();
  const pebbles = (() => {
    const R = rnd(17);
    return Array.from({ length: Math.round(loop / 120) }, () => {
      const x = R() * loop;
      const y = top(x) + 40 + R() * (bot(x) - top(x) - 70);
      return { x, y, r: 5 + R() * 8 };
    });
  })();

  // razele soarelui au 14 brațe: în tot clipul se rotesc cu un multiplu de 360/14 grade
  const sunR = (t * (360 / 14) * Math.max(1, Math.round((0.08 * T) / (360 / 14)))) / T;
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id="wSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#4FB3EE" />
          <stop offset="0.3" stopColor="#7CCBF5" />
          <stop offset="0.43" stopColor="#C6EBFD" />
          <stop offset="0.47" stopColor="#ECF9FF" />
        </linearGradient>
        <radialGradient id="wSun" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFFBE0" />
          <stop offset="0.55" stopColor="#FFE680" />
          <stop offset="1" stopColor="#FFC93A" />
        </radialGradient>
        <radialGradient id="wGlow" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF6C8" stopOpacity="0.9" />
          <stop offset="1" stopColor="#FFF6C8" stopOpacity="0" />
        </radialGradient>
        <radialGradient id="wCloud" cx="0.4" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#FFFFFF" />
          <stop offset="1" stopColor="#E1F1FB" />
        </radialGradient>
        <linearGradient id="wFar" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#B8E2C6" />
          <stop offset="1" stopColor="#A6D9B0" />
        </linearGradient>
        <linearGradient id="wMid" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#A8DE86" />
          <stop offset="1" stopColor="#8ACF6A" />
        </linearGradient>
        <linearGradient id="wField" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#A6DC72" />
          <stop offset="0.35" stopColor="#86CC5C" />
          <stop offset="1" stopColor="#5DB547" />
        </linearGradient>
        <linearGradient id="wPath" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F6E2B8" />
          <stop offset="1" stopColor="#EBCB8E" />
        </linearGradient>
        <radialGradient id="wTree" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#9BE07C" />
          <stop offset="1" stopColor="#4BA545" />
        </radialGradient>
        <radialGradient id="wTree2" cx="0.35" cy="0.3" r="0.85">
          <stop offset="0" stopColor="#B8E874" />
          <stop offset="1" stopColor="#6DB43E" />
        </radialGradient>
        <linearGradient id="wBarn" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#EC5E50" />
          <stop offset="1" stopColor="#C93A30" />
        </linearGradient>
        <radialGradient id="wHay" cx="0.4" cy="0.3" r="0.8">
          <stop offset="0" stopColor="#FFE58A" />
          <stop offset="1" stopColor="#F2B83E" />
        </radialGradient>
        <linearGradient id="wPond" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#8FDBFF" />
          <stop offset="1" stopColor="#4FB3EE" />
        </linearGradient>
        <linearGradient id="wHaze" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#F4FBFF" stopOpacity="0" />
          <stop offset="0.62" stopColor="#F4FBFF" stopOpacity="0.3" />
          <stop offset="0.8" stopColor="#F4FBFF" stopOpacity="0.16" />
          <stop offset="1" stopColor="#F4FBFF" stopOpacity="0" />
        </linearGradient>
        <radialGradient id="wVig" cx="0.5" cy="0.52" r="0.75">
          <stop offset="0.62" stopColor="#1E2A50" stopOpacity="0" />
          <stop offset="1" stopColor="#1E2A50" stopOpacity="0.24" />
        </radialGradient>
        {BLURS.slice(1).map((b, i) => (
          <filter key={i} id={`wB${i + 1}`} x="-10%" y="-10%" width="120%" height="120%" colorInterpolationFilters="sRGB">
            <feGaussianBlur stdDeviation={b} />
          </filter>
        ))}
      </defs>

      {/* cerul și soarele (stau pe loc: sunt foarte departe) */}
      <rect x={0} y={0} width={1080} height={1920} fill="url(#wSky)" />
      <g transform={`translate(150 196) rotate(${sunR.toFixed(2)})`} opacity={0.35}>
        {Array.from({ length: 14 }).map((_, i) => {
          const a0 = (i / 14) * Math.PI * 2;
          const a1 = a0 + Math.PI / 22;
          return <path key={i} d={`M 0 0 L ${f1(Math.cos(a0) * 900)} ${f1(Math.sin(a0) * 900)} L ${f1(Math.cos(a1) * 900)} ${f1(Math.sin(a1) * 900)} Z`} fill="#FFFFFF" opacity={0.5} />;
        })}
      </g>
      <circle cx={150} cy={196} r={250} fill="url(#wGlow)" />
      <circle cx={150} cy={196} r={84} fill="url(#wSun)" />
      {/* norii: plutesc încet spre dreapta și, când merge camera, rămân puțin în urmă (sunt departe); pe tot clipul
          plutirea anulează exact drumul camerei, deci la reluare sunt iar la locul lor */}
      {[
        [0.07, 60, 150, 0.95, 1800],
        [0.045, 620, 560, 0.62, 1700],
        [0.06, 980, 700, 0.8, 2000],
        [0.035, 320, 760, 0.5, 1600],
      ].map(([k, x0, y, s, wrap], i) => (
        <g key={i} filter={blurId(3.6 * dof)}>
          <Cloud x={mod(x0 + (k * loop * t) / T - k * cam + 300, wrap) - 300} y={y} s={s} />
        </g>
      ))}
      {/* păsările trec din când în când */}
      {[0, 1].map((i) => {
        const u = mod(cyc(420) + i * 0.4, 1);
        const x = -80 + 1240 * u;
        const y = 600 + 40 * i + 18 * Math.sin(u * 9 + i);
        return <Bird key={i} x={x} y={y} s={0.9 - 0.2 * i} a={A(0.45, i * 3)} />;
      })}

      {/* dealurile îndepărtate, șterse de aer (perspectiva atmosferică) */}
      <Layer cam={cam} k={0.18} period={P1} blur={4.8 * dof}>
        <path d={hill(P1, HORIZON - 64, FAR)} fill="url(#wFar)" />
        {Array.from({ length: 6 }).map((_, i) => {
          const x = (i + 0.3) * (P1 / 6);
          return <Pine key={i} x={x} y={hillY(P1, HORIZON - 64, FAR, x) + 8} s={0.32 + 0.06 * (i % 2)} />;
        })}
      </Layer>
      {/* dealurile cu ogoare */}
      <Layer cam={cam} k={0.3} period={P2} blur={3.6 * dof}>
        <path d={hill(P2, HORIZON - 22, MID)} fill="url(#wMid)" />
        {Array.from({ length: 5 }).map((_, i) => {
          const x = (i + 0.5) * (P2 / 5);
          const y = hillY(P2, HORIZON - 22, MID, x);
          return (
            <g key={i}>
              {[0, 1, 2].map((j) => (
                <path key={j} d={`M ${f1(x - 90)} ${f1(y + 22 + j * 14)} Q ${f1(x)} ${f1(y + 10 + j * 14)} ${f1(x + 90)} ${f1(y + 22 + j * 14)}`} stroke={i % 2 ? "#C7E98E" : "#79C25B"} strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.75} />
              ))}
            </g>
          );
        })}
      </Layer>
      {/* câmpul */}
      <rect x={0} y={HORIZON - 4} width={1080} height={1920 - HORIZON + 4} fill="url(#wField)" />
      {/* ferma: hambarul cu siloz, moara, căsuța lui Blup, copaci, căpițe, iazul */}
      <Layer cam={cam} k={0.5} period={P3} blur={2.6 * dof}>
        <Tree x={P3 * 0.02} y={HORIZON + 10} s={0.66} a={aSway} />
        <Silo x={P3 * 0.1} y={HORIZON + 16} s={0.62} />
        <Barn x={P3 * 0.17} y={HORIZON + 22} s={0.78} />
        <Hay x={P3 * 0.26} y={HORIZON + 34} s={0.6} />
        <Tree x={P3 * 0.31} y={HORIZON + 12} s={0.8} tone={1} a={aSway} />
        <Windmill x={P3 * 0.42} y={HORIZON + 16} s={0.72} rot={(t * 360 * Math.max(1, Math.round((1.4 * T) / 360))) / T} />
        <Tree x={P3 * 0.5} y={HORIZON + 8} s={0.56} a={aSway} />
        <ellipse cx={P3 * 0.58} cy={HORIZON + 52} rx={150} ry={34} fill="url(#wPond)" stroke="#3E95CF" strokeWidth={4} />
        <path d={`M ${f1(P3 * 0.58 - 90)} ${HORIZON + 50} q 30 -8 60 0 M ${f1(P3 * 0.58 + 10)} ${HORIZON + 60} q 30 -8 60 0`} stroke="#FFFFFF" strokeWidth={4} fill="none" opacity={0.6 + 0.3 * Math.sin(A(0.1))} strokeLinecap="round" />
        <Tuft x={P3 * 0.58 - 150} y={HORIZON + 58} s={0.9} a={aTuft} />
        <Tuft x={P3 * 0.58 + 146} y={HORIZON + 56} s={0.8} a={aTuft} />
        <House x={P3 * 0.73} y={HORIZON + 20} s={0.76} u={cyc(83)} />
        <Tree x={P3 * 0.83} y={HORIZON + 14} s={0.74} tone={1} a={aSway} />
        <Hay x={P3 * 0.9} y={HORIZON + 36} s={0.54} />
        <Tree x={P3 * 0.95} y={HORIZON + 6} s={0.6} a={aSway} />
      </Layer>
      {/* aerul dintre noi și fermă: ce e departe e mai șters, deci personajele din față ies în evidență */}
      <rect x={0} y={HORIZON - 420} width={1080} height={560} fill="url(#wHaze)" />
      {/* gardul, cu goluri */}
      <Layer cam={cam} k={0.62} period={P4} blur={1.6 * dof}>
        <Fence x0={P4 * 0.04} x1={P4 * 0.3} y={HORIZON + 96} h={58} />
        <Fence x0={P4 * 0.42} x1={P4 * 0.62} y={HORIZON + 96} h={58} />
        <Fence x0={P4 * 0.74} x1={P4 * 0.96} y={HORIZON + 96} h={58} />
      </Layer>
      {/* iarba și florile din câmp, pe rânduri: cele din spate mai mici și mai încet */}
      {rows.map((r, ri) => {
        const P = loop * r.k;
        const R = rnd(r.seed);
        return (
          <Layer key={ri} cam={cam} k={r.k} period={P} blur={(1.6 - 1.6 * r.k) * 2.2 * dof}>
            {Array.from({ length: r.n }).map((_, i) => {
              const x = ((i + 0.2 + 0.6 * R()) * P) / r.n;
              const y = r.y + (R() - 0.5) * 30;
              const kind = R();
              const c = FLOWERS[Math.floor(R() * FLOWERS.length)];
              return kind < 0.45 ? <Tuft key={i} x={x} y={y} s={r.s * 1.2} a={aTuft} /> : kind < 0.85 ? <Flower key={i} x={x} y={y} s={r.s} c={c} a={aFlower} /> : <Tulip key={i} x={x} y={y} s={r.s * 0.9} c={c === "#FFFFFF" ? "#FF6B90" : c} a={aSway} />;
            })}
          </Layer>
        );
      })}
      {/* cărarea pe care merge Blup de la un tufiș la altul */}
      <Layer cam={cam} k={1} period={loop}>
        <path d={pathD} fill="url(#wPath)" />
        <path d={edgeTop} fill="none" stroke="#D9B072" strokeWidth={6} strokeLinejoin="round" />
        <path d={edgeBot} fill="none" stroke="#D9B072" strokeWidth={6} strokeLinejoin="round" />
        <path d={edgeTop} fill="none" stroke="#FFFFFF" strokeWidth={2} opacity={0.35} transform="translate(0 6)" />
        {pebbles.map((q, i) => (
          <ellipse key={i} cx={q.x} cy={q.y} rx={q.r * 1.4} ry={q.r * 0.8} fill={i % 3 ? "#E3C089" : "#D7B079"} />
        ))}
        {/* locul fiecărui tufiș: pământ puțin mai închis */}
        {spots.map((x, i) => (
          <ellipse key={i} cx={x} cy={PATH_TOP + 40} rx={330} ry={46} fill="#D9B072" opacity={0.35} />
        ))}
        {/* smocuri pe marginea din spate a cărării */}
        {Array.from({ length: Math.round(loop / 260) }).map((_, i) => {
          const x = (i + 0.5) * 260;
          return <Tuft key={i} x={x} y={top(x) + 8} s={1.05} a={aTuft} c="#5DB547" />;
        })}
      </Layer>
      {/* iarba de sub cărare, mai aproape */}
      <Layer cam={cam} k={near.k} period={loop * near.k} blur={1.6 * dof}>
        {(() => {
          const P = loop * near.k;
          const R = rnd(near.seed);
          return Array.from({ length: near.n * 2 }).map((_, i) => {
            const x = ((i + R()) * P) / (near.n * 2);
            const y = PATH_BOT + 70 + R() * 120;
            const c = FLOWERS[Math.floor(R() * FLOWERS.length)];
            return i % 3 === 0 ? <Flower key={i} x={x} y={y} s={1.5} c={c} a={aFlower} /> : <Tuft key={i} x={x} y={y} s={1.7} a={aTuft} />;
          });
        })()}
      </Layer>
      {/* prim-planul: frunze mari și lalele la marginea de jos */}
      <Layer cam={cam} k={fg.k} period={loop * fg.k} blur={7 * dof}>
        {(() => {
          const P = loop * fg.k;
          const R = rnd(fg.seed);
          return Array.from({ length: 7 }).map((_, i) => {
            const x = ((i + 0.3 * R()) * P) / 7;
            return (
              <g key={i}>
                <BigLeaf x={x - 40} y={1975} s={0.95 + 0.3 * R()} rot={-24} a={aLeaf} />
                <BigLeaf x={x + 40} y={1985} s={0.85 + 0.3 * R()} rot={22} a={aLeaf} c="#4DB65A" />
                <Tulip x={x + 6} y={1930} s={1.9} c={["#FF6B90", "#FFD93B", "#C9B6FF"][i % 3]} a={aSway} />
              </g>
            );
          });
        })()}
      </Layer>
      {/* fluturii (zboară pe lângă Blup și tufiș) */}
      <Butterfly x={520 + 330 * Math.sin(A(0.011))} y={1000 + 90 * Math.sin(A(0.027, 1))} s={0.9} a={A(0.42)} a2={A(0.05)} c="#FFD93B" c2="#FF9A1F" />
      <Butterfly x={300 + 260 * Math.sin(A(0.009, 2.4))} y={1180 + 70 * Math.sin(A(0.023))} s={0.75} a={A(0.42, 2)} a2={A(0.05, 1)} c="#C9B6FF" c2="#8F5CFF" />
      {/* lumina caldă dinspre soare și umbrirea marginilor, ca privirea să stea la mijloc */}
      <rect x={0} y={0} width={1080} height={1920} fill="url(#wVig)" />
    </svg>
  );
};
