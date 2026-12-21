import React from "react";
import { AbsoluteFill } from "remotion";
import { Blup3D } from "./Blup3D";
import { SCENES, VecFigure } from "./friends";
import { TV_CAM, TV_H, TV_W, TitleSign } from "./ParadeShow";

// coperta clipului lung (YouTube, 1920×1080): Blup în mijloc, cu câte un prieten din fiecare paradă în jurul lui, pe
// cărarea de la fermă, și tăblița „60 de prieteni”. Fără alt text: copiii nu citesc, iar pe televizor coperta e mică.
export type ThumbFriend = { vec: string; x: number; y: number; h: number; flip?: boolean };
export type ParadeThumbProps = { lang: "ro" | "en"; scene: string; title: string[]; count: string; cast: ThumbFriend[] };

export const ParadeThumb: React.FC<ParadeThumbProps> = (p) => {
  const Scene = SCENES[p.scene];
  const bs = 470 / 380; // Blup, mai mare decât prietenii, cu picioarele aproape de marginea de jos
  const blup = { x: TV_W / 2, y: 1062 - 178 * bs };
  // din spate în față, ca să se suprapună corect
  const cast = [...p.cast].sort((a, b) => a.y - b.y);
  return (
    <AbsoluteFill style={{ backgroundColor: "#8FD3F4", overflow: "hidden" }}>
      <div style={{ position: "absolute", left: TV_CAM.x, top: TV_CAM.y, width: 1080, height: 1920, transform: `scale(${TV_CAM.s})`, transformOrigin: "0 0" }}>
        {Scene ? <Scene f={40} wide /> : null}
      </div>
      {cast.map((c, i) => (
        <VecFigure key={c.vec} vec={c.vec} x={c.x} y={c.y} h={c.h} flip={c.flip} pose={{ f: 40 + i * 7, walk: 0, talk: 0, act: 0, look: [c.x < blup.x ? 0.35 : -0.35, 0.25], seed: i, id: `t${i}` }} />
      ))}
      <div style={{ position: "absolute", left: blup.x - 250, top: 1062 - 30, width: 500, height: 60, borderRadius: "50%", background: "radial-gradient(closest-side, rgba(40,26,10,0.36), rgba(40,26,10,0))" }} />
      <svg viewBox={`0 0 ${TV_W} ${TV_H}`} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
        <Blup3D x={blup.x} y={blup.y} scale={bs} expr="excited" exprStart={0} arms="cheer" hop={0} id="tb" />
      </svg>
      <TitleSign lines={p.title} count={p.count} tv />
    </AbsoluteFill>
  );
};
