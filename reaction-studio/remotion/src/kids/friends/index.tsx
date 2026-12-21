import React from "react";
import { BIRDS } from "./birds";
import { FARM } from "./farm";
import { BirdsScene } from "./BirdsScene";
import { FarmScene } from "./FarmScene";
import { JUNGLE } from "./jungle";
import { JungleScene } from "./JungleScene";
import { SEA } from "./sea";
import { FRUITS } from "./fruits";
import { OrchardScene } from "./OrchardScene";
import { VEGGIES } from "./veggies";
import { GardenScene } from "./GardenScene";
import { SeaScene } from "./SeaScene";
import { FIT } from "./fit";
import { Pose } from "./kit";

export type { Pose } from "./kit";

// Prietenii desenați de noi, după cheia din parada (aceeași ca în art.json: „categorie/nume”).
const GROUPS: Record<string, Record<string, React.FC<Pose>>> = { ferma: FARM, jungla: JUNGLE, pasari: BIRDS, mare: SEA, livada: FRUITS, legume: VEGGIES };
export const FRIENDS: Record<string, React.FC<Pose>> = Object.fromEntries(
  Object.entries(GROUPS).flatMap(([cat, g]) => Object.entries(g).map(([k, v]) => [`${cat}/${k}`, v])),
);

// fundalurile desenate în cod, după categorie; wide: varianta lată, pentru televizor (ParadeShow cu tv)
export const SCENES: Record<string, React.FC<{ f: number; wide?: boolean }>> = { ferma: FarmScene, jungla: JungleScene, pasari: BirdsScene, mare: SeaScene, livada: OrchardScene, legume: GardenScene };

// capul în abțibild: unde e capul fiecăruia (centrul x, y și mărimea casetei); girafa, flamingoul și struțul îl au
// mult mai sus, iar crocodilul, lebăda, tucanul, peștele, delfinul, balena și rechinul au botul spre stânga
const HEAD: Record<string, [number, number, number]> = {
  "jungla/giraffe": [0, -552, 450],
  "jungla/crocodile": [-62, -300, 480],
  "pasari/owl": [0, -360, 470],
  "pasari/parrot": [0, -380, 400],
  "pasari/penguin": [0, -350, 420],
  "pasari/flamingo": [-40, -590, 300],
  "pasari/rooster": [0, -400, 400],
  "pasari/eagle": [0, -380, 380],
  "pasari/swan": [-70, -548, 300],
  "pasari/peacock": [0, -400, 340],
  "pasari/toucan": [-80, -380, 440],
  "pasari/ostrich": [0, -625, 280],
  "mare/fish": [-50, -290, 420],
  "mare/dolphin": [-120, -330, 440],
  "mare/octopus": [0, -360, 470],
  "mare/crab": [0, -290, 540],
  "mare/turtle": [0, -400, 400],
  "mare/whale": [-120, -320, 480],
  "mare/starfish": [0, -250, 500],
  "mare/seahorse": [-10, -430, 430],
  "mare/jellyfish": [0, -400, 440],
  "mare/shark": [-110, -320, 440],
  "livada/apple": [0, -290, 470],
  "livada/banana": [-20, -300, 470],
  "livada/orange": [0, -280, 470],
  "livada/strawberry": [0, -290, 480],
  "livada/grapes": [0, -300, 500],
  "livada/watermelon": [0, -290, 470],
  "livada/pineapple": [0, -320, 500],
  "livada/pear": [0, -280, 490],
  "livada/cherries": [0, -260, 520],
  "livada/lemon": [-6, -250, 500],
  "legume/carrot": [0, -360, 480],
  "legume/tomato": [0, -270, 470],
  "legume/broccoli": [0, -330, 520],
  "legume/corn": [0, -320, 500],
  "legume/potato": [0, -250, 470],
  "legume/cucumber": [0, -320, 480],
  "legume/pepper": [0, -290, 480],
  "legume/eggplant": [0, -280, 500],
  "legume/pumpkin": [0, -260, 540],
  "legume/peas": [0, -220, 560],
};

// un prieten pe ecran: picioarele la (x, y), înalt de h pixeli (600 de unități ale desenului = h), cu umbră pe cărare
const UNIT = 600;
export const VecFigure: React.FC<{ vec: string; x: number; y: number; h: number; rot?: number; sx?: number; sy?: number; flip?: boolean; shadow?: number; pose: Pose }> = ({ vec, x, y, h, rot = 0, sx = 1, sy = 1, flip, shadow = 1, pose }) => {
  const C = FRIENDS[vec];
  if (!C) return null;
  const s = h / UNIT;
  const w = h * 0.78;
  return (
    <>
      <div style={{ position: "absolute", left: x - w * 0.46, top: y - h * 0.04, width: w * 0.92, height: h * 0.085, borderRadius: "50%", background: "radial-gradient(closest-side, rgba(40,26,10,0.38), rgba(40,26,10,0))", opacity: shadow }} />
      <svg viewBox="-450 -780 900 840" style={{ position: "absolute", left: x - 450 * s, top: y - 780 * s, width: 900 * s, height: 840 * s, overflow: "visible" }}>
        <g transform={`rotate(${rot.toFixed(2)}) scale(${((flip ? -1 : 1) * sx).toFixed(4)} ${sy.toFixed(4)})`}>
          <C {...pose} />
        </g>
      </svg>
    </>
  );
};

const box = (vec: string) => {
  const [cx, cy, size] = HEAD[vec] ?? [0, -355, 490];
  return `${cx - size / 2} ${cy - size / 2} ${size} ${size}`;
};

// capul unui prieten într-un abțibild rotund (fără umbră)
export const VecHead: React.FC<{ vec: string; pose: Pose }> = ({ vec, pose }) => {
  const C = FRIENDS[vec];
  if (!C) return null;
  return (
    <svg viewBox={box(vec)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}>
      <C {...pose} />
    </svg>
  );
};

// un prieten încadrat într-un pătrat (centrul x, y, latura size), după cutia lui din fit.ts: oricât de înalt (girafa)
// sau de lat (balena), încape la fel de frumos în cartonaș. sil: umbra lui (degradeul mov al cartonașelor „Găsește
// umbra”), în aceeași poză ca desenul colorat, ca să se potrivească exact; shine (0..1): luciul care trece peste el.
export const fitBox = (vec: string) => {
  const [bx, by, bw, bh] = FIT[vec] ?? [-260, -540, 520, 550];
  const side = Math.max(bw, bh);
  return { cx: bx + bw / 2, cy: by + bh / 2, side };
};
export const VecFit: React.FC<{ vec: string; x: number; y: number; size: number; pose: Pose; sil?: boolean; shine?: number; rot?: number; sx?: number; sy?: number; style?: React.CSSProperties }> = ({ vec, x, y, size, pose, sil, shine = 0, rot = 0, sx = 1, sy = 1, style }) => {
  const C = FRIENDS[vec];
  if (!C) return null;
  const { cx, cy, side } = fitBox(vec);
  const id = pose.id;
  const fig = <C {...pose} />;
  const tf = `rotate(${rot.toFixed(2)} ${cx.toFixed(1)} ${cy.toFixed(1)}) translate(${cx.toFixed(1)} ${cy.toFixed(1)}) scale(${sx.toFixed(4)} ${sy.toFixed(4)}) translate(${(-cx).toFixed(1)} ${(-cy).toFixed(1)})`;
  const white = (
    <filter id={`${id}w`} x="-20%" y="-20%" width="140%" height="140%">
      <feFlood floodColor="#FFFFFF" />
      <feComposite in2="SourceAlpha" operator="in" />
    </filter>
  );
  const box = { x: cx - side, y: cy - side, width: side * 2, height: side * 2 };
  return (
    <svg viewBox={`${cx - side / 2} ${cy - side / 2} ${side} ${side}`} style={{ position: "absolute", left: x - size / 2, top: y - size / 2, width: size, height: size, overflow: "visible", ...style }}>
      {sil ? (
        <>
          <defs>
            {white}
            <mask id={`${id}m`} maskUnits="userSpaceOnUse" {...box}>
              <g filter={`url(#${id}w)`} transform={tf}>{fig}</g>
            </mask>
            <linearGradient id={`${id}g`} gradientUnits="userSpaceOnUse" x1={0} y1={cy - side / 2} x2={0} y2={cy + side / 2}>
              <stop offset="0" stopColor="#4A3C8C" />
              <stop offset="0.7" stopColor="#221A50" />
            </linearGradient>
          </defs>
          <rect {...box} fill={`url(#${id}g)`} mask={`url(#${id}m)`} />
        </>
      ) : (
        <>
          <g transform={tf}>{fig}</g>
          {shine > 0 && shine < 1 ? (
            <>
              <defs>
                {white}
                <mask id={`${id}sm`} maskUnits="userSpaceOnUse" {...box}>
                  <g filter={`url(#${id}w)`} transform={tf}>
                    <C {...pose} id={`${id}s`} />
                  </g>
                </mask>
                <linearGradient id={`${id}sg`} gradientUnits="userSpaceOnUse" x1={cx - side / 2} y1={cy - side / 2} x2={cx + side / 2} y2={cy + side / 2 * 0.47}>
                  <stop offset={Math.max(0, shine * 2 - 0.65)} stopColor="#FFFFFF" stopOpacity={0} />
                  <stop offset={Math.min(1, Math.max(0, shine * 2 - 0.5))} stopColor="#FFFFFF" stopOpacity={0.85} />
                  <stop offset={Math.min(1, Math.max(0, shine * 2 - 0.35))} stopColor="#FFFFFF" stopOpacity={0} />
                </linearGradient>
              </defs>
              <rect {...box} fill={`url(#${id}sg)`} mask={`url(#${id}sm)`} />
            </>
          ) : null}
        </>
      )}
    </svg>
  );
};
