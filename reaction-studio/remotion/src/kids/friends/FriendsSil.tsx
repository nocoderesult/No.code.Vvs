import React from "react";
import { AbsoluteFill } from "remotion";
import { FRIENDS } from "./index";

// Siluetele prietenilor desenați, negre pe alb, în poza de repaus, câte una într-o celulă de 256 × 256 (10 pe rând).
// Din ele, studio/kids_friends_fit.py scoate cutia fiecăruia (friends/fit.ts: ca să încapă frumos în cartonașe) și
// măștile cu care „Găsește umbra” alege umbrele-momeală: clar diferite, dar nu absurd de diferite.
export const SIL_CELL = 256;
export const SIL_COLS = 10;
export const SIL_VIEW: [number, number, number, number] = [-480, -880, 960, 960]; // x, y, lățime, înălțime (unități de desen)

export type FriendsSilProps = { keys: string[] };

export const FriendsSil: React.FC<FriendsSilProps> = ({ keys }) => (
  <AbsoluteFill style={{ background: "#FFFFFF" }}>
    {keys.map((k, i) => {
      const C = FRIENDS[k];
      if (!C) return null;
      return (
        <svg key={k} viewBox={SIL_VIEW.join(" ")} style={{ position: "absolute", left: (i % SIL_COLS) * SIL_CELL, top: Math.floor(i / SIL_COLS) * SIL_CELL, width: SIL_CELL, height: SIL_CELL }}>
          <defs>
            <filter id={`silf${i}`} x="-50%" y="-50%" width="200%" height="200%">
              <feFlood floodColor="#000000" />
              <feComposite in2="SourceAlpha" operator="in" />
            </filter>
          </defs>
          <g filter={`url(#silf${i})`}>
            <C f={0} walk={0} talk={0} act={0} look={[0, 0]} seed={0} id={`sil${i}`} />
          </g>
        </svg>
      );
    })}
  </AbsoluteFill>
);
