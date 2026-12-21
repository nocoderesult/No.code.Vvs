import React from "react";

// Trusa prietenilor lui Blup: aceeași rețetă ca Blup 3D (jeleu lucios, lumina din stânga sus, contur subțire în
// culoarea personajului, ochi mari Blup, obrăjori), ca toți să pară din aceeași lume. Desenate de noi în cod, fără
// imagini generate: fiecare parte se poate mișca (gura pe sunet, clipit, urechi, coadă, picioare).
// Coordonatele unui prieten: picioarele la (0, 0), creștetul pe la y = -500, lățimea cam ±260.

export type V2 = [number, number];
export type Pal = { hi: string; base: string; lo: string; line: string };
export type Pose = {
  f: number; // cadrul curent (clipit, respirație)
  walk: number; // 0 = stă, 1 = merge (picioarele se ridică pe rând)
  talk: number; // 0..1 cât de deschisă e gura (amplitudinea sunetului)
  act: number; // 0..1 gestul lui (în timpul sunetului)
  look: V2; // încotro se uită (-1..1)
  seed: number;
  id: string; // prefix unic pentru gradienți
};

export const INK = "#2A1622";
export const f1 = (v: number) => v.toFixed(1);
export const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));

// contur închis și neted prin puncte (Catmull-Rom → Bézier), ca la Blup
export const blob = (pts: V2[]): string => {
  const n = pts.length;
  const P = (i: number) => pts[(i + n) % n];
  let d = `M ${f1(pts[0][0])} ${f1(pts[0][1])}`;
  for (let i = 0; i < n; i++) {
    const p0 = P(i - 1);
    const p1 = P(i);
    const p2 = P(i + 1);
    const p3 = P(i + 2);
    d += ` C ${f1(p1[0] + (p2[0] - p0[0]) / 6)} ${f1(p1[1] + (p2[1] - p0[1]) / 6)} ${f1(p2[0] - (p3[0] - p1[0]) / 6)} ${f1(p2[1] - (p3[1] - p1[1]) / 6)} ${f1(p2[0])} ${f1(p2[1])}`;
  }
  return `${d} Z`;
};

// elipsă „moale”: puncte pe o elipsă, cu o ușoară deformare (fund mai lat, creștet mai rotund)
export const oval = (cx: number, cy: number, rx: number, ry: number, n = 14, squareness = 0, bottom = 0): string => {
  const pts: V2[] = [];
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const c = Math.cos(a);
    const s = Math.sin(a);
    const k = 1 + squareness * (Math.abs(c * s) * 1.6);
    const wide = 1 + bottom * Math.max(0, s);
    pts.push([cx + c * rx * k * wide, cy + s * ry * k]);
  }
  return blob(pts);
};

// nor de lână: bucle rotunde de jur împrejur
export const cloud = (cx: number, cy: number, rx: number, ry: number, bumps: number, depth = 0.16): string => {
  const pts: V2[] = [];
  const n = bumps * 4;
  for (let i = 0; i < n; i++) {
    const a = (i / n) * Math.PI * 2;
    const k = 1 + depth * Math.abs(Math.sin((i / n) * Math.PI * bumps));
    pts.push([cx + Math.cos(a) * rx * k, cy + Math.sin(a) * ry * k]);
  }
  return blob(pts);
};

export const Grad: React.FC<{ id: string; pal: Pal; cx?: number; cy?: number; r?: number }> = ({ id, pal, cx = 0.36, cy = 0.3, r = 0.85 }) => (
  <radialGradient id={id} cx={cx} cy={cy} r={r}>
    <stop offset="0" stopColor={pal.hi} />
    <stop offset="0.45" stopColor={pal.base} />
    <stop offset="1" stopColor={pal.lo} />
  </radialGradient>
);

// o parte de jeleu: umplutură cu volum + contur subțire
export const Part: React.FC<{ d: string; g: string; pal: Pal; lw?: number; transform?: string; opacity?: number }> = ({ d, g, pal, lw = 5, transform, opacity }) => (
  <path d={d} fill={`url(#${g})`} stroke={pal.line} strokeWidth={lw} strokeLinejoin="round" transform={transform} opacity={opacity} />
);

// partea mare (cap, corp) cu volum de jucărie moale: umbra formei pe marginea din dreapta-jos, o lumină reflectată
// subțire chiar pe margine (ca la Blup) și conturul puțin transparent, ca să nu pară autocolant
export const Jelly: React.FC<{ d: string; g: string; pal: Pal; cid: string; soft: string; lw?: number; shade?: number; transform?: string }> = ({ d, g, pal, cid, soft, lw = 5, shade = 0.4, transform }) => (
  <g transform={transform}>
    <defs>
      <clipPath id={cid}>
        <path d={d} />
      </clipPath>
    </defs>
    <path d={d} fill={`url(#${g})`} />
    <g clipPath={`url(#${cid})`}>
      <path d={d} fill="none" stroke={pal.lo} strokeWidth={34} opacity={shade} transform="translate(-12 -14)" filter={`url(#${soft})`} />
      <path d={d} fill="none" stroke="#fff" strokeWidth={10} opacity={0.32} transform="translate(-3 -4)" filter={`url(#${soft})`} />
    </g>
    <path d={d} fill="none" stroke={pal.line} strokeWidth={lw} strokeLinejoin="round" opacity={0.9} />
  </g>
);

// luciul de jeleu (ca la Blup): o pată albă moale și un punct de lumină
export const Gloss: React.FC<{ x: number; y: number; rx: number; ry: number; rot?: number; soft: string; op?: number; dot?: boolean }> = ({ x, y, rx, ry, rot = -30, soft, op = 0.75, dot = true }) => (
  <g>
    <ellipse cx={x} cy={y} rx={rx} ry={ry} fill="#fff" opacity={op} transform={`rotate(${rot} ${x} ${y})`} filter={`url(#${soft})`} />
    {dot ? <circle cx={x - rx * 0.9} cy={y + ry * 1.5} r={Math.max(4, rx * 0.17)} fill="#fff" opacity={0.85} /> : null}
  </g>
);

export const lidAt = (f: number, seed: number, period = 104) => {
  const t = (f + seed * 37) % period;
  return t < 6 ? 1 - Math.abs(t - 3) / 3 : 0;
};

// ochii lui Blup: albi lucioși, pupile mari cu două sclipiri, pleoapa în culoarea personajului
export const Eyes: React.FC<{ x: number; y: number; dx: number; s?: number; pose: Pose; lidColor: string; line: string; happy?: number }> = ({ x, y, dx, s = 1, pose, lidColor, line, happy = 0 }) => {
  const lid = lidAt(pose.f, pose.seed);
  const [lx, ly] = pose.look;
  return (
    <g>
      {([-1, 1] as const).map((sd) => {
        const ex = x + sd * dx;
        if (happy > 0.5)
          return <path key={sd} d={`M ${ex - 26 * s} ${y + 6 * s} Q ${ex} ${y - 26 * s} ${ex + 26 * s} ${y + 6 * s}`} stroke={INK} strokeWidth={9 * s} fill="none" strokeLinecap="round" />;
        const cid = `${pose.id}-eye${sd}`;
        return (
          <g key={sd} transform={`translate(${ex} ${y}) scale(${s})`}>
            <defs>
              <clipPath id={cid}>
                <ellipse rx={30} ry={37} />
              </clipPath>
              <radialGradient id={`${cid}g`} cx="0.4" cy="0.35" r="0.7">
                <stop offset="0" stopColor="#FFFFFF" />
                <stop offset="1" stopColor="#E3E9F4" />
              </radialGradient>
            </defs>
            <ellipse rx={30} ry={37} fill={`url(#${cid}g)`} stroke={line} strokeWidth={3.5} />
            <g clipPath={`url(#${cid})`}>
              <circle cx={lx * 10} cy={ly * 12 + 4} r={18} fill="#231428" />
              <circle cx={lx * 10 - 6} cy={ly * 12 - 3} r={6.8} fill="#fff" />
              <circle cx={lx * 10 + 6} cy={ly * 12 + 10} r={2.9} fill="#fff" />
              {lid > 0 ? (
                <g>
                  {/* pleoapa de sus coboară, cea de jos urcă puțin; se întâlnesc la mijloc, cu linia genelor */}
                  <rect x={-36} y={-40} width={72} height={44 * lid} fill={lidColor} />
                  <rect x={-36} y={40 - 36 * lid} width={72} height={36 * lid} fill={lidColor} />
                  <path d={`M -30 ${-40 + 44 * lid} Q 0 ${-32 + 44 * lid} 30 ${-40 + 44 * lid}`} stroke={INK} strokeWidth={5} fill="none" strokeLinecap="round" opacity={Math.min(1, lid * 1.6)} />
                </g>
              ) : null}
            </g>
          </g>
        );
      })}
    </g>
  );
};

export const Cheeks: React.FC<{ x: number; y: number; dx: number; soft: string; color?: string; r?: number }> = ({ x, y, dx, soft, color = "#FF5C8A", r = 22 }) => (
  <g>
    {[-1, 1].map((sd) => (
      <ellipse key={sd} cx={x + sd * dx} cy={y} rx={r} ry={r * 0.58} fill={color} opacity={0.45} filter={`url(#${soft})`} />
    ))}
  </g>
);

// gura: zâmbet când tace, deschisă (cu limbă) pe sunet
export const Mouth: React.FC<{ x: number; y: number; w: number; open: number; ink?: string; smile?: number }> = ({ x, y, w, open, ink = INK, smile = 1 }) => {
  if (open > 0.06) {
    const o = clamp(open, 0, 1);
    const h = w * (0.3 + o * 0.75);
    return (
      <g transform={`translate(${x} ${y})`}>
        <path d={`M ${-w * 0.55} 0 Q 0 ${h * 0.18} ${w * 0.55} 0 Q ${w * 0.5} ${h} 0 ${h * 1.04} Q ${-w * 0.5} ${h} ${-w * 0.55} 0 Z`} fill={ink} />
        <ellipse cx={0} cy={h * 0.78} rx={w * 0.3} ry={h * 0.22} fill="#FF7A95" />
      </g>
    );
  }
  return <path d={`M ${x - w / 2} ${y} Q ${x} ${y + w * 0.42 * smile} ${x + w / 2} ${y}`} stroke={ink} strokeWidth={Math.max(6, w * 0.16)} fill="none" strokeLinecap="round" />;
};

export const SoftDefs: React.FC<{ id: string }> = ({ id }) => (
  <filter id={`${id}-soft`} x="-60%" y="-60%" width="220%" height="220%">
    <feGaussianBlur stdDeviation="5" />
  </filter>
);

// mersul văzut din față: perechile de picioare se ridică pe rând, corpul se leagănă
export const gait = (pose: Pose, speed = 0.42) => {
  const ph = Math.sin(pose.f * speed);
  const w = clamp(pose.walk, 0, 1);
  return { a: Math.max(0, ph) * 22 * w, b: Math.max(0, -ph) * 22 * w, bob: Math.abs(ph) * 9 * w, sway: ph * 3 * w };
};

// un picior bont (de jeleu), cu copită / lăbuță în altă culoare. Se desenează ÎNAINTEA corpului: corpul îi acoperă
// capătul de sus, ca piciorul să iasă de sub burtă (nu lipit peste ea). `shade` întunecă picioarele din spate.
export const Leg: React.FC<{ x: number; top: number; w: number; lift: number; g: string; pal: Pal; foot?: { g: string; pal: Pal; h: number }; bottom?: number; shade?: number }> = ({ x, top, w, lift, g, pal, foot, bottom = 0, shade = 0 }) => {
  const y0 = top - lift;
  const y1 = bottom - lift;
  const t = w * 0.06; // puțin mai lat sus
  const r = w * 0.42;
  const d = `M ${x - w / 2 - t} ${y0} L ${x + w / 2 + t} ${y0} L ${x + w / 2} ${y1 - r} Q ${x + w / 2} ${y1} ${x} ${y1} Q ${x - w / 2} ${y1} ${x - w / 2} ${y1 - r} Z`;
  const fw = w / 2 + 3;
  const fd = foot
    ? `M ${x - fw} ${y1 - foot.h} Q ${x} ${y1 - foot.h - 5} ${x + fw} ${y1 - foot.h} L ${x + fw} ${y1 - r * 0.8} Q ${x + fw} ${y1 + 3} ${x} ${y1 + 3} Q ${x - fw} ${y1 + 3} ${x - fw} ${y1 - r * 0.8} Z`
    : "";
  return (
    <g>
      <path d={d} fill={`url(#${g})`} stroke={pal.line} strokeWidth={5} strokeLinejoin="round" />
      {foot ? <path d={fd} fill={`url(#${foot.g})`} stroke={foot.pal.line} strokeWidth={5} strokeLinejoin="round" /> : null}
      {shade > 0 ? <path d={d} fill="#1E0A1E" opacity={shade} /> : null}
      {shade > 0 && foot ? <path d={fd} fill="#1E0A1E" opacity={shade} /> : null}
    </g>
  );
};

// —— ajutoare de desen comune (jungla, păsările) ——

// curbă Bézier cubică, eșantionată în n puncte
export const bez = (q: V2[], n: number): V2[] =>
  Array.from({ length: n }, (_, i) => {
    const t = i / (n - 1);
    const u = 1 - t;
    const a = u * u * u;
    const b = 3 * u * u * t;
    const c = 3 * u * t * t;
    const d = t * t * t;
    return [a * q[0][0] + b * q[1][0] + c * q[2][0] + d * q[3][0], a * q[0][1] + b * q[1][1] + c * q[2][1] + d * q[3][1]] as V2;
  });

// un „tub” moale de-a lungul unei linii (trompă, braț, gât, coadă), mai gros la bază, cu vârful rotunjit
export const tube = (c: V2[], w0: number, w1: number): string => {
  const L: V2[] = [];
  const R: V2[] = [];
  c.forEach((pt, i) => {
    const a = c[Math.max(0, i - 1)];
    const b = c[Math.min(c.length - 1, i + 1)];
    const len = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    const nx = -(b[1] - a[1]) / len;
    const ny = (b[0] - a[0]) / len;
    const w = (w0 + (w1 - w0) * (i / (c.length - 1))) / 2;
    L.push([pt[0] + nx * w, pt[1] + ny * w]);
    R.push([pt[0] - nx * w, pt[1] - ny * w]);
  });
  const n = c.length - 1;
  const len = Math.hypot(c[n][0] - c[n - 1][0], c[n][1] - c[n - 1][1]) || 1;
  const cap: V2 = [c[n][0] + ((c[n][0] - c[n - 1][0]) / len) * w1 * 0.42, c[n][1] + ((c[n][1] - c[n - 1][1]) / len) * w1 * 0.42];
  return blob([...L, cap, ...R.reverse()]);
};

export const lerp2 = (a: V2, b: V2, k: number): V2 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];

// un punct rotit în jurul unui centru, în grade (ca rotate() din SVG)
export const turn = (pt: V2, c: V2, deg: number): V2 => {
  const a = (deg * Math.PI) / 180;
  const dx = pt[0] - c[0];
  const dy = pt[1] - c[1];
  return [c[0] + dx * Math.cos(a) - dy * Math.sin(a), c[1] + dx * Math.sin(a) + dy * Math.cos(a)];
};
export const poly = (pts: V2[]) => `M ${pts.map(([x, y]) => `${x.toFixed(1)} ${y.toFixed(1)}`).join(" L ")} Z`;

// gradienții unui personaj, după paleta lui
export const Defs: React.FC<{ id: string; pal: Record<string, Pal> }> = ({ id, pal }) => (
  <defs>
    <SoftDefs id={id} />
    {Object.entries(pal).map(([k, v]) => <Grad key={k} id={`${id}${k}`} pal={v} />)}
  </defs>
);

// —— fundalurile pe lat (televizor: ParadeShow cu tv) ——
// Lumea are aceleași coordonate ca pe verticală; pe lat se vede cam de la x = -600 la 1680. Benzile care țin toată
// lățimea (cerul, dealurile, câmpul, apa) se continuă în oglindă la stânga și la dreapta desenului vertical: fiecare
// bandă e tăiată exact la marginile lui (0 și 1080) și oglindită acolo, deci cusătura nu se vede. Cărarea, soarele,
// norii și lucrurile mărunte nu se oglindesc (ar apărea de două ori); pe margini vin altele, puse anume pentru lat.
export const WIDE_X0 = -760;
export const WIDE_X1 = 1840;

export const SceneSvg: React.FC<{ wide?: boolean; children: React.ReactNode }> = ({ wide, children }) =>
  wide ? (
    <svg width={WIDE_X1 - WIDE_X0} height={1920} viewBox={`${WIDE_X0} 0 ${WIDE_X1 - WIDE_X0} 1920`} style={{ position: "absolute", left: WIDE_X0, top: 0 }}>
      <defs>
        <clipPath id="wideBand" clipPathUnits="userSpaceOnUse">
          {/* cu 2 unități peste margini: copiile se suprapun puțin, ca netezirea marginilor să nu lase o linie */}
          <rect x={-2} y={-2000} width={1084} height={6000} />
        </clipPath>
      </defs>
      {children}
    </svg>
  ) : (
    <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
      {children}
    </svg>
  );

// o bandă: pe verticală exact ca înainte; pe lat de trei ori (oglinda stângă, oglinda dreaptă, mijlocul), tăiată la 0–1080
export const Band: React.FC<{ wide?: boolean; children: React.ReactNode }> = ({ wide, children }) =>
  wide ? (
    <>
      <g transform="scale(-1 1)">
        <g clipPath="url(#wideBand)">{children}</g>
      </g>
      <g transform="translate(2160 0) scale(-1 1)">
        <g clipPath="url(#wideBand)">{children}</g>
      </g>
      <g clipPath="url(#wideBand)">{children}</g>
    </>
  ) : (
    <>{children}</>
  );

// norii pe lat: plutesc pe toată lățimea și stau mai jos (camera de televizor nu vede cerul de sus)
export const wideDrift = (f: number, sp: number, x0: number) => ((((x0 - WIDE_X0 + f * sp) % (WIDE_X1 - WIDE_X0 + 400)) + (WIDE_X1 - WIDE_X0 + 400)) % (WIDE_X1 - WIDE_X0 + 400)) + WIDE_X0 - 200;
export const WIDE_CLOUDS: [number, number, number, number][] = [
  // x0, y, mărime, viteză
  [-520, 420, 0.8, 0.2],
  [380, 395, 0.66, 0.16],
  [1180, 450, 0.74, 0.22],
  [-120, 610, 0.56, 0.14],
  [1560, 640, 0.6, 0.18],
];
export const WIDE_SUN: [number, number] = [1330, 480];
