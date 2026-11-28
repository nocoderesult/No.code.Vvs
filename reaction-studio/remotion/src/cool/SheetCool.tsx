import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { RUBIK } from "../fonts";
import { COOL_EXPRS, Cool, CoolExpr, K } from "./Cool";

// Fișa personajului „Max” (tipul cool): toate gesturile, paleta — referința pentru consistență.
const RO: Record<CoolExpr, string> = {
  idle: "repaus", talk: "vorbește", pointUp: "arată în sus", pointBoard: "arată la tablă", cross: "brațe încrucișate",
  skeptic: "sceptic", shock: "șoc", laugh: "râde", facepalm: "palma pe față", shrug: "ridică din umeri",
  thumbs: "like", think: "se gândește", aww: "aww (mâna pe inimă)", cringe: "jenă 😬", hip: "mâini în șold", wave: "salută",
};
export const SheetCool: React.FC<{ at: number; exprs?: CoolExpr[]; cols?: number }> = ({ at, exprs, cols = 7 }) => {
  const frame = useCurrentFrame();
  const list = exprs ?? COOL_EXPRS;
  const rows = Math.ceil(list.length / cols);
  return (
    <AbsoluteFill style={{ background: "#F2F4F7", fontFamily: RUBIK }}>
      <div style={{ display: "flex", flexWrap: "wrap", height: "88%" }}>
        {list.map((e, i) => (
          <div key={e} style={{ width: `${100 / cols}%`, height: `${100 / rows}%`, position: "relative", overflow: "hidden" }}>
            <div style={{ position: "absolute", inset: 12, borderRadius: 24, background: "linear-gradient(#FFFFFF, #E4E9EF)" }} />
            <div style={{ position: "absolute", inset: 12 }}>
              <Cool expr={e} prev="idle" start={frame - Math.round(at * 30)} seed={i + 2} />
            </div>
            <div style={{ position: "absolute", top: 22, width: "100%", textAlign: "center", fontWeight: 800, fontSize: 30, color: "#1B2430" }}>{RO[e]}</div>
          </div>
        ))}
      </div>
      <div style={{ height: "12%", display: "flex", alignItems: "center", gap: 24, padding: "0 36px" }}>
        {[K.cap, K.hoodie, K.jeans, K.skin, K.hair, K.lens, K.chain].map((c) => (
          <div key={c} style={{ width: 80, height: 80, borderRadius: 20, background: c, border: "4px solid #fff", boxShadow: "0 4px 12px rgba(0,0,0,0.12)" }} />
        ))}
        <div style={{ fontSize: 30, fontWeight: 700, color: "#1B2430", lineHeight: 1.3 }}>
          MAX · ~20 ani · șapcă corai cu lăbuță · ochelari de soare mereu pe ochi · hanorac turcoaz · lănțișor cu os
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const CoolFull: React.FC<{ expr: CoolExpr; at: number }> = ({ expr, at }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#FFFFFF, #DDE3EA)" }}>
      <Cool expr={expr} prev="idle" start={frame - Math.round(at * 30)} seed={3} />
    </AbsoluteFill>
  );
};
