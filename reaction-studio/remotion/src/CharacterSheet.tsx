import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { DocMax } from "./character/DocMax";
import { EXPR_LIST } from "./character/expressions";
import { ExprName } from "./character/types";
import "./fonts";

// Foaie de verificare: toate emoțiile, la secunda `at` după declanșare.
export const CharacterSheet: React.FC<{ at: number; exprs?: ExprName[] }> = ({ at, exprs }) => {
  const frame = useCurrentFrame();
  const list = exprs ?? EXPR_LIST;
  const cols = 5;
  return (
    <AbsoluteFill style={{ background: "#CFEFEA", flexDirection: "row", flexWrap: "wrap" }}>
      {list.map((e, i) => (
        <div key={e} style={{ width: `${100 / cols}%`, height: `${100 / Math.ceil(list.length / cols)}%`, position: "relative", overflow: "hidden" }}>
          <DocMax expr={e} prevExpr="idle" exprStart={frame - Math.round(at * 30)} seed={i + 1} view="bust" />
          <div style={{ position: "absolute", bottom: 6, width: "100%", textAlign: "center", fontFamily: "Rubik", fontWeight: 900, fontSize: 34 }}>{e}</div>
        </div>
      ))}
    </AbsoluteFill>
  );
};

export const CharacterFull: React.FC<{ expr: ExprName; at: number }> = ({ expr, at }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#BFE6E0, #EAF7F4)" }}>
      <DocMax expr={expr} prevExpr="idle" exprStart={frame - Math.round(at * 30)} seed={3} view="full" />
    </AbsoluteFill>
  );
};
