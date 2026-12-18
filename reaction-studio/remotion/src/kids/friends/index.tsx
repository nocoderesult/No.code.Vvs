import React from "react";
import { FARM } from "./farm";
import { Pose } from "./kit";

export { SCENES } from "./FarmScene";
export type { Pose } from "./kit";

// Prietenii desenați de noi, după cheia din parada (aceeași ca în art.json: „categorie/nume”).
export const FRIENDS: Record<string, React.FC<Pose>> = Object.fromEntries(Object.entries(FARM).map(([k, v]) => [`ferma/${k}`, v]));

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

// capul unui prieten într-un abțibild rotund (fără umbră)
export const VecHead: React.FC<{ vec: string; pose: Pose }> = ({ vec, pose }) => {
  const C = FRIENDS[vec];
  if (!C) return null;
  return (
    <svg viewBox="-245 -600 490 490" style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}>
      <C {...pose} />
    </svg>
  );
};
