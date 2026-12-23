import React from "react";
import { Band, bez, cloud, oval, SceneSvg, tube, V2, WIDE_X0 } from "./kit";

// Fundalul mării, desenat de noi: sub apă, pe fundul nisipos. Sus lumina de la suprafață și razele care coboară,
// departe recifurile care se pierd în albastru și un banc de peștișori, pe margini alge lungi care se leagănă,
// corali (ramificați, „creier”, evantai), bureți-tub, o anemonă, scoici, pietre și un cufăr cu comori din care ies
// bule. Mijlocul rămâne liber (acolo vin prietenii), iar sus la mijloc stă semnul cu întrebarea. Fără stele de mare,
// crabi sau pești mari în decor: ăștia sunt chiar prietenii pe care îi ghicim.
// Mișcare puțină: algele, razele, bulele și peștișorii din depărtare.
// Geometria cărării e aceeași ca la fermă (ParadeShow): linia orizontului 760, locul din față la y = 1372.

const HORIZON = 760;
const FRONT_Y = 1372;
const HALF = 350;
const edge = (y: number, sd: number) => 540 + sd * HALF * Math.max(0, (y - HORIZON) / (FRONT_Y - HORIZON));
const rnd = (n: number) => (((Math.sin(n * 12.9898) * 43758.5453) % 1) + 1) % 1;

// o algă lungă (laminaria): o panglică ce se unduiește, cu frunzulițe pe rând în stânga și în dreapta
const Kelp: React.FC<{ x: number; y: number; h: number; f: number; ph: number; w?: number; c?: string; line?: string }> = ({ x, y, h, f, ph, w = 30, c = "url(#seaKelp)", line = "#2E7A3A" }) => {
  const pts: V2[] = [];
  const n = 16;
  for (let i = 0; i < n; i++) {
    const t = i / (n - 1);
    const sw = (10 + 46 * t) * Math.sin(f * 0.035 + ph + t * 2.6) * t;
    pts.push([x + sw + 9 * Math.sin(t * 7 + ph), y - h * t]);
  }
  return (
    <g>
      {[3, 5, 7, 9, 11, 13].map((i, k) => {
        const [px, py] = pts[i];
        const sd = k % 2 ? 1 : -1;
        const a = sd * (38 + 8 * Math.sin(f * 0.04 + ph + i));
        return (
          <g key={i} transform={`rotate(${a.toFixed(1)} ${px.toFixed(1)} ${py.toFixed(1)})`}>
            <path d={oval(px, py - 30, w * 0.42, 34, 12)} fill={c} stroke={line} strokeWidth={3} />
          </g>
        );
      })}
      <path d={tube(pts, w, w * 0.45)} fill={c} stroke={line} strokeWidth={4} strokeLinejoin="round" />
      <path d={`M ${pts.map(([px, py]) => `${(px - 3).toFixed(1)} ${py.toFixed(1)}`).join(" L ")}`} stroke="#C8F2B4" strokeWidth={3} fill="none" opacity={0.45} strokeLinecap="round" />
    </g>
  );
};

// coral ramificat: crengi groase cu capete rotunde și puncte (polipii)
const BranchCoral: React.FC<{ x: number; y: number; s: number; g: string; line: string; dot: string; flip?: boolean }> = ({ x, y, s, g, line, dot, flip }) => {
  const br: V2[][] = [
    [[0, 0], [-6, -50], [-40, -80], [-62, -132]],
    [[0, 0], [8, -60], [4, -110], [10, -168]],
    [[0, 0], [16, -40], [52, -70], [74, -116]],
    [[-26, -70], [-12, -96], [-10, -118], [-20, -146]],
    [[34, -58], [26, -86], [30, -112], [40, -136]],
  ];
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      {br.map((q, i) => {
        const c = bez(q, 10);
        return <path key={i} d={tube(c, i < 3 ? 30 : 20, i < 3 ? 20 : 15)} fill={`url(#${g})`} stroke={line} strokeWidth={4} strokeLinejoin="round" />;
      })}
      {br.map((q, i) =>
        [0.35, 0.6, 0.85].map((t, j) => {
          const c = bez(q, 21)[Math.round(t * 20)];
          return <circle key={`${i}${j}`} cx={c[0] + (j % 2 ? 4 : -4)} cy={c[1]} r={3.2} fill={dot} opacity={0.85} />;
        }),
      )}
    </g>
  );
};

// coral „creier”: o cupolă cu șanțuri șerpuite
const BrainCoral: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <defs>
      <clipPath id={`seaBrain${x}`}>
        <path d="M -78 0 C -80 -60 -40 -88 0 -88 C 40 -88 80 -60 78 0 Z" />
      </clipPath>
    </defs>
    <path d="M -78 0 C -80 -60 -40 -88 0 -88 C 40 -88 80 -60 78 0 Z" fill="url(#seaBrainG)" stroke="#B0662A" strokeWidth={4} />
    <g clipPath={`url(#seaBrain${x})`} stroke="#C97A36" strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.75}>
      <path d="M -70 -20 Q -56 -34 -40 -22 Q -24 -10 -10 -26 Q 6 -42 22 -28 Q 38 -14 54 -30 Q 66 -40 74 -30" />
      <path d="M -60 -46 Q -44 -60 -28 -48 Q -12 -36 4 -52 Q 20 -66 36 -54 Q 52 -42 64 -54" />
      <path d="M -36 -72 Q -20 -84 -4 -72 Q 12 -60 28 -74" />
    </g>
    <ellipse cx={-34} cy={-62} rx={18} ry={8} fill="#fff" opacity={0.45} transform="rotate(-24 -34 -62)" />
  </g>
);

// coral evantai: o plasă în formă de evantai, pe un picioruș
const FanCoral: React.FC<{ x: number; y: number; s: number; f: number; flip?: boolean }> = ({ x, y, s, f, flip }) => {
  const sw = 2.5 * Math.sin(f * 0.04 + x);
  const rim = bez([[-14, -36], [-120, -70], [-110, -210], [-10, -224]], 12).concat(bez([[-10, -224], [90, -236], [130, -110], [14, -36]], 12));
  const fan = `M 0 -6 ${rim.map(([px, py]) => `L ${px.toFixed(1)} ${py.toFixed(1)}`).join(" ")} Z`;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s}) rotate(${sw.toFixed(2)} 0 0)`}>
      <path d={fan} fill="url(#seaFan)" stroke="#7A4AB0" strokeWidth={4} strokeLinejoin="round" opacity={0.95} />
      <g stroke="#8E5CC6" strokeWidth={3} fill="none" opacity={0.6}>
        {rim.filter((_, i) => i % 3 === 0).map(([px, py], i) => <path key={i} d={`M 0 -20 Q ${(px * 0.5).toFixed(1)} ${(py * 0.55 - 10).toFixed(1)} ${px.toFixed(1)} ${py.toFixed(1)}`} />)}
        {[0.45, 0.7].map((k) => (
          <path key={k} d={`M ${(-110 * k).toFixed(1)} ${(-60 - 90 * k).toFixed(1)} Q 0 ${(-40 - 210 * k).toFixed(1)} ${(110 * k).toFixed(1)} ${(-60 - 90 * k).toFixed(1)}`} />
        ))}
      </g>
      <path d="M -6 0 L -4 -40 M 6 0 L 4 -40" stroke="#7A4AB0" strokeWidth={7} strokeLinecap="round" />
    </g>
  );
};

// bureți-tub: trei tuburi rotunjite, deschise sus
const Sponges: React.FC<{ x: number; y: number; s: number; g: string; line: string; top: string }> = ({ x, y, s, g, line, top }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[[-34, 92, 22], [6, 130, 26], [44, 74, 20]].map(([tx, h, r]) => (
      <g key={tx}>
        <path d={`M ${tx - r} 0 L ${tx - r * 0.86} ${-h} Q ${tx} ${-h - r * 0.5} ${tx + r * 0.86} ${-h} L ${tx + r} 0 Z`} fill={`url(#${g})`} stroke={line} strokeWidth={4} strokeLinejoin="round" />
        <ellipse cx={tx} cy={-h} rx={r * 0.86} ry={r * 0.34} fill={top} stroke={line} strokeWidth={3} />
      </g>
    ))}
  </g>
);

// anemona: un mușuroi cu tentacule moi care se leagănă
const Anemone: React.FC<{ x: number; y: number; s: number; f: number }> = ({ x, y, s, f }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {Array.from({ length: 11 }, (_, i) => {
      const u = i / 10 - 0.5;
      const sw = 10 * Math.sin(f * 0.06 + i * 0.8);
      const c = bez([[u * 70, -40], [u * 110, -80], [u * 150 + sw * 0.5, -110], [u * 170 + sw, -140 + Math.abs(u) * 40]], 8);
      const tip = c[c.length - 1];
      return (
        <g key={i}>
          <path d={tube(c, 16, 11)} fill="url(#seaAnem)" stroke="#B4508C" strokeWidth={3} strokeLinejoin="round" />
          <circle cx={tip[0]} cy={tip[1]} r={7} fill="#FFE0F0" stroke="#B4508C" strokeWidth={2.5} />
        </g>
      );
    })}
    <path d="M -64 0 C -70 -40 -40 -56 0 -56 C 40 -56 70 -40 64 0 Z" fill="url(#seaAnemBase)" stroke="#8A3A6A" strokeWidth={4} />
    {[-30, 0, 30].map((dx) => <circle key={dx} cx={dx} cy={-26} r={6} fill="#FFC6E0" opacity={0.6} />)}
  </g>
);

const Rock: React.FC<{ x: number; y: number; s: number; moss?: boolean }> = ({ x, y, s, moss = true }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={oval(0, -34, 80, 46, 14, 0.1, 0.25)} fill="url(#seaRock)" stroke="#5A6A86" strokeWidth={4} />
    {moss ? <path d="M -62 -50 Q -30 -86 10 -78 Q 40 -74 58 -56" stroke="#6CB04A" strokeWidth={10} fill="none" strokeLinecap="round" opacity={0.75} /> : null}
    <ellipse cx={-26} cy={-58} rx={16} ry={7} fill="#fff" opacity={0.35} transform="rotate(-18 -26 -58)" />
  </g>
);

// scoica (cu nervuri) și melcul de mare (în spirală)
const Scallop: React.FC<{ x: number; y: number; s: number; c?: string }> = ({ x, y, s, c = "#FFD1DC" }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M 0 0 L -30 -22 Q -34 -46 -14 -54 Q 0 -60 14 -54 Q 34 -46 30 -22 Z" fill={c} stroke="#C8728A" strokeWidth={3} strokeLinejoin="round" />
    {[-20, -10, 0, 10, 20].map((dx) => <path key={dx} d={`M 0 -4 L ${dx} -50`} stroke="#C8728A" strokeWidth={2} opacity={0.6} />)}
    <path d="M -10 0 L -8 6 L 8 6 L 10 0 Z" fill={c} stroke="#C8728A" strokeWidth={2.5} />
  </g>
);

const Conch: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -34 0 Q -40 -24 -14 -36 L 30 -52 Q 22 -30 30 -10 Q 0 6 -34 0 Z" fill="#FFE2C2" stroke="#C08A5A" strokeWidth={3} strokeLinejoin="round" />
    <path d="M -10 -30 Q 4 -18 -2 -2 M 8 -40 Q 18 -26 12 -6" stroke="#C08A5A" strokeWidth={2.5} fill="none" opacity={0.7} />
    <ellipse cx={-22} cy={-12} rx={9} ry={6} fill="#FFB6A8" />
  </g>
);

// cufărul cu comori, întredeschis, cu monede care sclipesc
const Chest: React.FC<{ x: number; y: number; s: number; f: number }> = ({ x, y, s, f }) => {
  const glint = 0.5 + 0.5 * Math.sin(f * 0.08);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={-70} rx={90} ry={44} fill="#FFE07A" opacity={0.25 + 0.15 * glint} />
      <path d="M -66 -64 L -60 -112 Q 0 -136 60 -112 L 66 -64 Z" fill="url(#seaWood)" stroke="#5A3418" strokeWidth={4} strokeLinejoin="round" transform="rotate(-14 -66 -64)" />
      {[-30, 0, 30].map((cx) => <circle key={cx} cx={cx} cy={-66} r={14} fill="#FFD43B" stroke="#C9921A" strokeWidth={3} />)}
      <path d="M -70 0 L -68 -64 L 68 -64 L 70 0 Z" fill="url(#seaWood)" stroke="#5A3418" strokeWidth={4} strokeLinejoin="round" />
      <path d="M -70 -40 L 70 -40" stroke="#E2B04A" strokeWidth={8} />
      <path d="M -44 0 L -44 -64 M 44 0 L 44 -64" stroke="#E2B04A" strokeWidth={8} />
      <rect x={-11} y={-52} width={22} height={24} rx={4} fill="#FFD43B" stroke="#9A6A10" strokeWidth={3} />
      <path d={`M 22 -96 l 4 -12 l 4 12 l 12 4 l -12 4 l -4 12 l -4 -12 l -12 -4 Z`} fill="#FFFFFF" opacity={glint} />
    </g>
  );
};

// bule care urcă dintr-un loc, în buclă
const Bubbles: React.FC<{ x: number; y: number; h: number; f: number; n: number; seed: number; r?: number }> = ({ x, y, h, f, n, seed, r = 9 }) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const t = (((f * 0.006 * (0.8 + 0.4 * rnd(seed + i)) + i / n + rnd(seed * 7 + i)) % 1) + 1) % 1;
      const rr = r * (0.55 + 0.7 * rnd(seed * 3 + i)) * (0.7 + 0.5 * t);
      const bx = x + 14 * Math.sin(f * 0.07 + i * 2.1 + seed);
      const op = Math.min(1, t * 6) * (1 - t);
      return (
        <g key={i} opacity={op}>
          <circle cx={bx} cy={y - t * h} r={rr} fill="#FFFFFF" fillOpacity={0.18} stroke="#FFFFFF" strokeWidth={2.4} />
          <circle cx={bx - rr * 0.35} cy={y - t * h - rr * 0.35} r={rr * 0.25} fill="#FFFFFF" />
        </g>
      );
    })}
  </g>
);

// un banc de peștișori departe, doar umbre albăstrii
const School: React.FC<{ x: number; y: number; f: number }> = ({ x, y, f }) => (
  <g opacity={0.55}>
    {[[0, 0], [40, -18], [44, 22], [86, -4], [90, 34], [128, 12], [-36, 18]].map(([dx, dy], i) => {
      const fx = x + dx + 4 * Math.sin(f * 0.1 + i);
      const fy = y + dy + 5 * Math.sin(f * 0.05 + i * 1.7);
      const wag = 4 * Math.sin(f * 0.4 + i);
      return (
        <g key={i}>
          <ellipse cx={fx} cy={fy} rx={15} ry={7} fill="#2F7FA8" />
          <path d={`M ${fx - 12} ${fy} L ${fx - 26} ${fy - 8 + wag} L ${fx - 26} ${fy + 8 + wag} Z`} fill="#2F7FA8" />
        </g>
      );
    })}
  </g>
);

// recifurile din depărtare, care se pierd în albastrul apei
const Reef: React.FC<{ y: number; r: number; fill: string; seed: number }> = ({ y, r, fill, seed }) => {
  const parts: React.ReactNode[] = [];
  for (let i = 0, x = -60; x < 1160; i++, x += r * 1.25) {
    const k = 0.55 + 0.6 * rnd(i + seed * 31);
    if (rnd(i * 3 + seed) > 0.72) {
      // un coral ramificat în depărtare
      const h = r * (1.6 + rnd(i + 9));
      parts.push(<path key={`b${i}`} d={`M ${x} ${y} L ${x} ${y - h} M ${x} ${y - h * 0.5} L ${x - r * 0.5} ${y - h * 0.85} M ${x} ${y - h * 0.6} L ${x + r * 0.5} ${y - h * 0.95}`} stroke={fill} strokeWidth={r * 0.34} strokeLinecap="round" fill="none" />);
    } else {
      parts.push(<path key={i} d={cloud(x, y - r * k * 0.3, r * k * 1.1, r * k * 0.8, 4, 0.18)} fill={fill} />);
    }
  }
  return (
    <g>
      {parts}
      <rect x={-100} y={y - r * 0.3} width={1300} height={200} fill={fill} />
    </g>
  );
};

export const SeaScene: React.FC<{ f: number; wide?: boolean }> = ({ f, wide }) => {
  const pathD = `M ${edge(790, -1)} 790 L ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940 L ${edge(1940, -1)} 1940 Z`;
  // pe lat, bancurile de pești înoată peste tot ecranul lat
  const swim = (sp: number, x0: number) => (wide ? ((x0 - WIDE_X0 + f * sp) % 2900) + WIDE_X0 - 260 : ((x0 + f * sp) % 1500) - 200);
  const surf = (x: number) => 46 + 10 * Math.sin(x * 0.012 + f * 0.05) + 5 * Math.sin(x * 0.031 - f * 0.07);
  const surfD = `M -20 -20 L -20 ${surf(-20).toFixed(1)} ${Array.from({ length: 23 }, (_, i) => -20 + i * 50).map((x) => `L ${x} ${surf(x).toFixed(1)}`).join(" ")} L 1100 -20 Z`;
  return (
    <SceneSvg wide={wide}>
      <defs>
        <linearGradient id="seaWater" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#8FE6F4" />
          <stop offset="0.22" stopColor="#5ACDEC" />
          <stop offset="0.42" stopColor="#3BB0E0" />
          <stop offset="1" stopColor="#2E9CD2" />
        </linearGradient>
        <radialGradient id="seaGlow" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFFFFF" stopOpacity="0.75" />
          <stop offset="1" stopColor="#FFFFFF" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="seaRay" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#FFFFFF" stopOpacity="0.55" />
          <stop offset="1" stopColor="#FFFFFF" stopOpacity="0" />
        </linearGradient>
        <linearGradient id="seaSand" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#A9D8D2" />
          <stop offset="0.12" stopColor="#D9DDB4" />
          <stop offset="0.4" stopColor="#EED9A4" />
          <stop offset="1" stopColor="#E6C489" />
        </linearGradient>
        <linearGradient id="seaPath" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#E9EBCF" />
          <stop offset="0.3" stopColor="#FAEBC6" />
          <stop offset="1" stopColor="#F2D8A2" />
        </linearGradient>
        <radialGradient id="seaKelp" cx="0.35" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#9ADB6E" />
          <stop offset="1" stopColor="#4EA54A" />
        </radialGradient>
        <radialGradient id="seaKelpB" cx="0.35" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#7CC9A0" />
          <stop offset="1" stopColor="#3E9A78" />
        </radialGradient>
        <radialGradient id="seaPink" cx="0.35" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#FFC2D6" />
          <stop offset="1" stopColor="#F27AA0" />
        </radialGradient>
        <radialGradient id="seaOrange" cx="0.35" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#FFD2A0" />
          <stop offset="1" stopColor="#F59A4E" />
        </radialGradient>
        <radialGradient id="seaBrainG" cx="0.35" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#FFE2A6" />
          <stop offset="1" stopColor="#F2AE5E" />
        </radialGradient>
        <radialGradient id="seaFan" cx="0.4" cy="0.4" r="0.8">
          <stop offset="0" stopColor="#E2C8FF" />
          <stop offset="1" stopColor="#B288EE" />
        </radialGradient>
        <linearGradient id="seaSpongeP" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#D6B2FF" />
          <stop offset="1" stopColor="#9A6AD8" />
        </linearGradient>
        <linearGradient id="seaSpongeO" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#FFD08A" />
          <stop offset="1" stopColor="#F0943E" />
        </linearGradient>
        <radialGradient id="seaAnem" cx="0.35" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#FFD2EA" />
          <stop offset="1" stopColor="#F28CC0" />
        </radialGradient>
        <radialGradient id="seaAnemBase" cx="0.35" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#E89AD0" />
          <stop offset="1" stopColor="#B4508C" />
        </radialGradient>
        <radialGradient id="seaRock" cx="0.35" cy="0.3" r="0.9">
          <stop offset="0" stopColor="#C6D2E6" />
          <stop offset="1" stopColor="#8A9CBA" />
        </radialGradient>
        <linearGradient id="seaWood" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#C8925C" />
          <stop offset="1" stopColor="#94622E" />
        </linearGradient>
      </defs>
      {/* apa, suprafața și lumina de sus */}
      <Band wide={wide}>
        <rect width={1080} height={1920} fill="url(#seaWater)" />
      </Band>
      <path d={surfD} fill="#C6F4FA" opacity={0.85} />
      <ellipse cx={420} cy={-40} rx={620} ry={360} fill="url(#seaGlow)" />
      {[[200, 120, 0], [430, 300, 1.3], [640, 520, 2.1], [860, 760, 3.4], [80, -60, 4.2], ...(wide ? [[-420, -560, 0.7], [-160, -300, 2.6], [1240, 1120, 1.9], [1520, 1440, 3.8]] : [])].map(([x0, x1, ph], i) => {
        const op = 0.16 + 0.1 * Math.sin(f * 0.03 + ph);
        const w0 = 34 + 10 * Math.sin(f * 0.02 + ph);
        return <path key={i} d={`M ${x0 - w0} -10 L ${x0 + w0} -10 L ${x1 + 130} 1000 L ${x1 - 130} 1000 Z`} fill="url(#seaRay)" opacity={op} />;
      })}
      <School x={swim(0.6, 260)} y={430} f={f} />
      <g transform="scale(0.7) translate(0 280)">
        <School x={swim(0.4, 1100)} y={520} f={f + 40} />
      </g>
      {/* recifurile din depărtare */}
      <Band wide={wide}>
        <Reef y={770} r={40} fill="#4FA6C8" seed={5} />
        <Reef y={786} r={30} fill="#6AB8C0" seed={11} />
      </Band>
      {/* fundul nisipos */}
      <Band wide={wide}>
        <path d="M -40 790 C 300 778 780 778 1120 790 L 1120 1940 L -40 1940 Z" fill="url(#seaSand)" />
      </Band>
      {[[120, 900, 140], [880, 940, 150], [160, 1150, 170], [930, 1190, 160], [90, 1460, 190], [990, 1500, 170]].map(([x, y, w], i) => (
        <path key={`r${i}`} d={`M ${x - w / 2} ${y} Q ${x - w / 4} ${y - 9} ${x} ${y} Q ${x + w / 4} ${y + 9} ${x + w / 2} ${y}`} stroke="#D2B27A" strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.55} />
      ))}
      {/* cărarea */}
      <path d={pathD} fill="url(#seaPath)" />
      <path d={`M ${edge(790, -1)} 790 L ${edge(1940, -1)} 1940`} stroke="#D6B67C" strokeWidth={6} opacity={0.55} />
      <path d={`M ${edge(790, 1)} 790 L ${edge(1940, 1)} 1940`} stroke="#D6B67C" strokeWidth={6} opacity={0.55} />
      <path d={`M ${540 - (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(800, 1) - 540) * 0.38} 800 L ${540 + (edge(1940, 1) - 540) * 0.38} 1940 L ${540 - (edge(1940, 1) - 540) * 0.38} 1940 Z`} fill="#FFFBEA" opacity={0.35} />
      {[[470, 1010, 0.5], [640, 1200, 0.6], [400, 1500, 0.8], [700, 1690, 0.9]].map(([x, y, s]) => (
        <ellipse key={x} cx={x} cy={y} rx={14 * s} ry={7 * s} fill="#D8BC86" opacity={0.6} />
      ))}
      {/* stânga: alge, coral creier, bureți, anemona */}
      <Kelp x={40} y={1060} h={560} f={f} ph={0} w={34} />
      <Kelp x={120} y={1000} h={420} f={f} ph={1.7} w={28} c="url(#seaKelpB)" line="#2A7A5E" />
      <BrainCoral x={120} y={1004} s={0.9} />
      <Sponges x={300} y={940} s={0.6} g="seaSpongeP" line="#6A3EA8" top="#5A2E8E" />
      <Bubbles x={300} y={870} h={520} f={f} n={4} seed={2} r={8} />
      {/* anemona stă mai sus, departe de capul lui Blup (altfel tentaculele par părul lui) */}
      <Anemone x={240} y={1100} s={0.82} f={f} />
      <Scallop x={300} y={1360} s={1} />
      {/* dreapta: cufărul, coral ramificat, alge, piatra */}
      <Kelp x={1040} y={1080} h={600} f={f} ph={0.9} w={34} />
      <Kelp x={965} y={990} h={380} f={f} ph={2.6} w={26} c="url(#seaKelpB)" line="#2A7A5E" />
      <Chest x={850} y={930} s={0.78} f={f} />
      <Bubbles x={856} y={850} h={560} f={f} n={5} seed={7} r={9} />
      <BranchCoral x={950} y={1110} s={1.05} g="seaOrange" line="#B8642A" dot="#FFF0D8" flip />
      <Rock x={880} y={1300} s={1.05} />
      <Conch x={800} y={1430} s={1.1} />
      {/* în față, în colțuri: un coral roz mare și un evantai mov, cu bureți portocalii */}
      {/* pe lat, colțurile verticalului ajung jos la mijloc: acolo nu le punem (vin altele în colțurile ecranului lat) */}
      {!wide ? (
        <>
          <BranchCoral x={70} y={1930} s={2.3} g="seaPink" line="#C24A78" dot="#FFF0F6" />
          <Kelp x={200} y={1960} h={340} f={f} ph={3.1} w={40} />
          <FanCoral x={1010} y={1920} s={1.9} f={f} />
          <Sponges x={880} y={1950} s={1.25} g="seaSpongeO" line="#B8642A" top="#8A4410" />
        </>
      ) : null}
      <Bubbles x={60} y={1500} h={700} f={f} n={5} seed={13} r={11} />
      <Bubbles x={1010} y={1540} h={760} f={f} n={4} seed={17} r={10} />
      {wide ? (
        <>
          {/* pe lat, marginile ecranului lat: alge, corali, scoici și bule, puse anume (nu în oglindă) */}
          {[[-260, 960, 150], [-520, 1240, 170], [1320, 1000, 150], [1580, 1260, 170]].map(([x, y, w], i) => (
            <path key={`wr${i}`} d={`M ${x - w / 2} ${y} Q ${x - w / 4} ${y - 9} ${x} ${y} Q ${x + w / 4} ${y + 9} ${x + w / 2} ${y}`} stroke="#D2B27A" strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.55} />
          ))}
          <Kelp x={-300} y={1040} h={520} f={f} ph={0.5} w={32} />
          <Kelp x={-380} y={990} h={380} f={f} ph={2.2} w={26} c="url(#seaKelpB)" line="#2A7A5E" />
          <BranchCoral x={-520} y={1130} s={1.0} g="seaOrange" line="#B8642A" dot="#FFF0D8" />
          <Sponges x={-170} y={960} s={0.55} g="seaSpongeO" line="#B8642A" top="#8A4410" />
          <Scallop x={-420} y={1380} s={0.95} c="#FFE3B8" />
          <Bubbles x={-300} y={900} h={520} f={f} n={4} seed={23} r={8} />
          <Kelp x={1380} y={1060} h={560} f={f} ph={1.4} w={32} />
          <Kelp x={1300} y={1000} h={360} f={f} ph={3.0} w={26} c="url(#seaKelpB)" line="#2A7A5E" />
          <BrainCoral x={1560} y={1040} s={0.85} />
          <Rock x={1470} y={1300} s={0.95} />
          <Conch x={1330} y={1440} s={1.0} />
          <Bubbles x={1500} y={960} h={560} f={f} n={4} seed={29} r={9} />
          {/* colțurile de jos ale ecranului lat */}
          <BranchCoral x={-640} y={1660} s={1.9} g="seaPink" line="#C24A78" dot="#FFF0F6" />
          <FanCoral x={1730} y={1660} s={1.6} f={f} flip />
          <Sponges x={1580} y={1680} s={1.05} g="seaSpongeP" line="#6A3EA8" top="#5A2E8E" />
        </>
      ) : null}
      <path d={oval(540, 2100, 900, 300)} fill="#0E4A6A" opacity={0.1} />
    </SceneSvg>
  );
};
