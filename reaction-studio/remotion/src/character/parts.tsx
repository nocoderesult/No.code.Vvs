import React from "react";

export const C = {
  outline: "#2A1A14",
  skin: "#F7CBA6",
  skinShade: "#E8A781",
  skinLight: "#FFE2CC",
  blush: "#FF7E86",
  hair: "#6E3F25",
  hairDark: "#4B2918",
  hairLight: "#9A6240",
  brow: "#4A2817",
  coat: "#FFFFFF",
  coatShade: "#D8E3EA",
  scrubs: "#17A898",
  scrubsDark: "#0E7D71",
  frame: "#1F2A33",
  iris: "#5B3520",
  pupil: "#140B07",
  mouth: "#6B1A2B",
  tongue: "#F2737F",
  teeth: "#FFFFFF",
  heart: "#FF3D6E",
  tear: "#7CC8FF",
  steel: "#B9C3CC",
};

type Seg = [number, number, number, number, number]; // x1 y1 x2 y2 lățime

// „Capsule” cu contur: întâi conturul gros, apoi umplerea — forme rotunde, curate, ca în desenele animate.
export const Capsules: React.FC<{ segs: Seg[]; fill: string; ow?: number; circles?: [number, number, number][] }> = ({
  segs,
  fill,
  ow = 11,
  circles = [],
}) => (
  <g strokeLinecap="round" strokeLinejoin="round">
    {segs.map(([x1, y1, x2, y2, w], i) => (
      <line key={`o${i}`} x1={x1} y1={y1} x2={x2} y2={y2} stroke={C.outline} strokeWidth={w + ow * 2} />
    ))}
    {circles.map(([cx, cy, r], i) => (
      <circle key={`oc${i}`} cx={cx} cy={cy} r={r + ow} fill={C.outline} />
    ))}
    {segs.map(([x1, y1, x2, y2, w], i) => (
      <line key={`f${i}`} x1={x1} y1={y1} x2={x2} y2={y2} stroke={fill} strokeWidth={w} />
    ))}
    {circles.map(([cx, cy, r], i) => (
      <circle key={`fc${i}`} cx={cx} cy={cy} r={r} fill={fill} />
    ))}
  </g>
);

// Mâini în coordonate locale: originea la încheietură, mâna se întinde spre -y.
export const Hand: React.FC<{ type: string; x: number; y: number; angle: number; wiggle?: number }> = ({
  type,
  x,
  y,
  angle,
  wiggle = 0,
}) => {
  const fingersOpen: Seg[] = [
    [-34, -88, -52, -150, 30],
    [-12, -100, -16, -172, 30],
    [12, -100, 16, -170, 30],
    [33, -88, 50, -142, 28],
  ];
  let segs: Seg[] = [];
  let circles: [number, number, number][] = [];
  let extra: React.ReactNode = null;
  let lines: React.ReactNode = null;
  if (type === "open" || type === "cup" || type === "claw") {
    const k = type === "cup" ? 0.72 : type === "claw" ? 0.6 : 1;
    segs = fingersOpen.map(([x1, y1, x2, y2, w]) => [x1, y1, x1 + (x2 - x1) * k, y1 + (y2 - y1) * k + wiggle, w]);
    segs.push([-44, -48, -92, -86, 30]);
    circles = [[0, -58, 52]];
  } else if (type === "palm") {
    segs = [
      [-33, -92, -38, -186, 31],
      [-11, -98, -12, -200, 31],
      [11, -98, 12, -198, 31],
      [33, -92, 38, -178, 29],
      [-46, -50, -100, -92, 31],
    ];
    circles = [[0, -60, 56]];
  } else {
    circles = [[0, -58, 50]];
    lines = (
      <g stroke={C.outline} strokeWidth={6} strokeLinecap="round" fill="none">
        <path d="M -30 -92 Q -14 -84 -4 -96" />
        <path d="M -2 -96 Q 12 -86 22 -96" />
        <path d="M 22 -94 Q 34 -86 40 -80" />
      </g>
    );
    if (type === "point") segs = [[-18, -88, -22, -190, 30]];
    if (type === "thumb") segs = [[-40, -70, -46, -160, 32]];
    if (type === "pen") {
      extra = (
        <g>
          <line x1={20} y1={-70} x2={95} y2={40} stroke={C.outline} strokeWidth={30} strokeLinecap="round" />
          <line x1={20} y1={-70} x2={95} y2={40} stroke="#FFC83A" strokeWidth={18} strokeLinecap="round" />
          <line x1={84} y1={24} x2={98} y2={46} stroke="#2A1A14" strokeWidth={12} strokeLinecap="round" />
        </g>
      );
    }
  }
  return (
    <g transform={`translate(${x} ${y}) rotate(${angle})`}>
      {type === "pen" ? extra : null}
      <Capsules segs={segs} circles={circles} fill={C.skin} />
      {lines}
      {type !== "pen" ? extra : null}
      <ellipse cx={-14} cy={-72} rx={16} ry={10} fill={C.skinLight} opacity={0.7} />
    </g>
  );
};

export const heartPath = (s: number) => {
  // inimă centrată în 0,0, lățime ~ 2s
  return `M 0 ${0.9 * s} C ${-1.2 * s} ${0.1 * s} ${-1.05 * s} ${-0.95 * s} ${-0.45 * s} ${-0.9 * s} C ${-0.15 * s} ${-0.88 * s} 0 ${-0.65 * s} 0 ${-0.45 * s} C 0 ${-0.65 * s} ${0.15 * s} ${-0.88 * s} ${0.45 * s} ${-0.9 * s} C ${1.05 * s} ${-0.95 * s} ${1.2 * s} ${0.1 * s} 0 ${0.9 * s} Z`;
};

export const Paw: React.FC<{ x: number; y: number; s: number; fill: string }> = ({ x, y, s, fill }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} fill={fill}>
    <ellipse cx={0} cy={8} rx={14} ry={11} />
    <ellipse cx={-14} cy={-8} rx={5.5} ry={7} />
    <ellipse cx={-5} cy={-15} rx={5.5} ry={7} />
    <ellipse cx={5} cy={-15} rx={5.5} ry={7} />
    <ellipse cx={14} cy={-8} rx={5.5} ry={7} />
  </g>
);
