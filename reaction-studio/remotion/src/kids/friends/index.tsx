import React from "react";
import { BIRDS } from "./birds";
import { FARM } from "./farm";
import { BirdsScene } from "./BirdsScene";
import { FarmScene } from "./FarmScene";
import { JUNGLE } from "./jungle";
import { JungleScene } from "./JungleScene";
import { Pose } from "./kit";

export type { Pose } from "./kit";

// Prietenii desenați de noi, după cheia din parada (aceeași ca în art.json: „categorie/nume”).
const GROUPS: Record<string, Record<string, React.FC<Pose>>> = { ferma: FARM, jungla: JUNGLE, pasari: BIRDS };
export const FRIENDS: Record<string, React.FC<Pose>> = Object.fromEntries(
  Object.entries(GROUPS).flatMap(([cat, g]) => Object.entries(g).map(([k, v]) => [`${cat}/${k}`, v])),
);

// fundalurile desenate în cod, după categorie
export const SCENES: Record<string, React.FC<{ f: number }>> = { ferma: FarmScene, jungla: JungleScene, pasari: BirdsScene };

// capul în abțibild: unde e capul fiecăruia (centrul x, y și mărimea casetei); girafa, flamingoul și struțul îl au
// mult mai sus, iar crocodilul, lebăda și tucanul au botul sau ciocul spre stânga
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
