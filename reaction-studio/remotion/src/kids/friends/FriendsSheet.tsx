import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Blup3D } from "../Blup3D";
import { FARM } from "./farm";
import { BIRDS } from "./birds";
import { JUNGLE } from "./jungle";
import { SEA } from "./sea";
import { FRUITS } from "./fruits";
import { VEGGIES } from "./veggies";
import { Pose } from "./kit";

// Planșa de verificare a prietenilor: toți odată, ca să vedem dacă par din aceeași lume cu Blup.
export type FriendsSheetProps = { mode: "idle" | "talk" | "walk"; group: "farm" | "jungle" | "birds" | "sea" | "fruit" | "veg" };

const GROUPS = { farm: FARM, jungle: JUNGLE, birds: BIRDS, sea: SEA, fruit: FRUITS, veg: VEGGIES };

export const FriendsSheet: React.FC<FriendsSheetProps> = ({ mode, group }) => {
  const frame = useCurrentFrame();
  const list = Object.entries(GROUPS[group]);
  const cols = 6;
  const cw = 2400 / cols;
  const ch = 750;
  const lift = group === "farm" ? 0 : 40; // girafa, flamingoul și struțul sunt mai înalți
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#DDF1FF, #FFF8EC 70%)" }}>
      <svg width={2400} height={1500} viewBox="0 0 2400 1500">
        {[{ key: "blup", C: null }, ...list.map(([key, C]) => ({ key, C }))].map(({ key, C }, i) => {
          const cx = cw * (i % cols) + cw / 2;
          const fy = ch * Math.floor(i / cols) + ch - 110 + lift;
          const f = frame + i * 7;
          const pose: Pose = {
            f,
            walk: mode === "walk" ? 1 : 0,
            talk: mode === "talk" ? 0.55 + 0.35 * Math.sin(f * 0.5) : 0,
            act: mode === "talk" ? 1 : 0,
            look: [0, 0],
            seed: i,
            id: `fs${i}`,
          };
          return (
            <g key={key}>
              <ellipse cx={cx} cy={fy + 4} rx={150} ry={22} fill="#3A2A40" opacity={0.14} />
              {C ? (
                <g transform={`translate(${cx} ${fy}) scale(0.92)`}>
                  <C {...pose} />
                </g>
              ) : (
                <Blup3D x={cx} y={fy - 178} scale={1} expr={mode === "talk" ? "excited" : "happy"} exprStart={-100} arms={mode === "talk" ? "cheer" : "down"} id="fsb" />
              )}
              <text x={cx} y={fy + 80} textAnchor="middle" fontFamily="Fredoka, sans-serif" fontWeight={700} fontSize={44} fill="#4A3552">
                {key}
              </text>
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
