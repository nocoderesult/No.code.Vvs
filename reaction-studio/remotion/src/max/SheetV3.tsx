import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { RUBIK } from "../fonts";
import { MAX_EXPRS, MaxExpr, MaxV3, P } from "./MaxV3";

// Fișa personajului: toate expresiile, paleta și regulile — referința pentru consistență.
export const SheetV3: React.FC<{ at: number; exprs?: MaxExpr[] }> = ({ at, exprs }) => {
  const frame = useCurrentFrame();
  const list = exprs ?? MAX_EXPRS;
  const cols = 5;
  const rows = Math.ceil(list.length / cols);
  return (
    <AbsoluteFill style={{ background: "#EEF6F5", fontFamily: RUBIK }}>
      <div style={{ display: "flex", flexWrap: "wrap", height: "86%" }}>
        {list.map((e, i) => (
          <div key={e} style={{ width: `${100 / cols}%`, height: `${100 / rows}%`, position: "relative", overflow: "hidden" }}>
            <div style={{ position: "absolute", inset: 18, borderRadius: 28, background: "linear-gradient(#BFE9E2, #F3FBF9)" }} />
            <div style={{ position: "absolute", inset: 18 }}>
              <MaxV3 expr={e} prev="neutral" start={frame - Math.round(at * 30)} seed={i + 2} view="bust" />
            </div>
            <div style={{ position: "absolute", bottom: 26, width: "100%", textAlign: "center", fontWeight: 800, fontSize: 30, color: "#16323A" }}>{e}</div>
          </div>
        ))}
      </div>
      <div style={{ height: "14%", display: "flex", alignItems: "center", gap: 28, padding: "0 40px" }}>
        {[P.coral, P.teal, P.coat, P.skin, P.earBrown, P.frame].map((c) => (
          <div key={c} style={{ width: 90, height: 90, borderRadius: 22, background: c, border: "4px solid #fff", boxShadow: "0 4px 12px rgba(0,0,0,0.12)" }} />
        ))}
        <div style={{ fontSize: 30, fontWeight: 700, color: "#16323A", lineHeight: 1.3 }}>
          DOC MAX · veterinarul calm care a văzut de toate · căciulă corai cu urechi de câine · plasture pe nas · ochelari rotunzi
        </div>
      </div>
    </AbsoluteFill>
  );
};
