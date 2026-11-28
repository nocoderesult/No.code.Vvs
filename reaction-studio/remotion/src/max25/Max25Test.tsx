import React from "react";
import { AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Expr25, Max25 } from "./Max25";

// Testul de 8 s pentru Max 2.5D: zâmbet strâmb → se uită la clip (clipul i se reflectă în ochelari) → sprânceana
// ridicată spre noi → șoc cu „impact frame” ca în anime → râs → zâmbet. Doar capul și umerii, fără voce.
const STEPS: [number, Expr25][] = [[0, "smirk"], [1.4, "watch"], [2.8, "skeptic"], [3.9, "shock"], [4.6, "laugh"], [6.4, "smirk"]];
// impactul cade la 3 cadre după schimbarea expresiei, ca fața să fie deja în șoc
const SHOCK = Math.round(3.9 * 30) + 3;
const CLIP = "test/clip-max25.mp4";

export const Max25Test: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  let i = 0;
  for (let j = 0; j < STEPS.length; j++) if (STEPS[j][0] <= t) i = j;
  const [st, expr] = STEPS[i];
  const prev = i > 0 ? STEPS[i - 1][1] : "smirk";
  const since = frame - SHOCK;
  // impact frame: 2 cadre alb-negru inversate, 1 cadru roșu, apoi tremur și culori decalate
  const impact = since >= 0 && since < 2 ? "inv" : since === 2 ? "red" : null;
  const shake = since >= 0 && since < 14 ? (14 - since) * 1.6 * Math.sin(since * 2.7) : 0;
  const punch = since >= 0 ? 1 + 0.07 * Math.exp(-since / 6) : 1;
  const push = interpolate(frame, [0, 240], [1, 1.035]);
  const split = since >= 2 && since < 9 ? (9 - since) * 1.4 : 0;
  const filter = impact === "inv" ? "invert(1) grayscale(1) contrast(3.2)" : impact === "red" ? "grayscale(1) contrast(3)" : "none";
  return (
    <AbsoluteFill style={{ background: "#E9E4DD" }}>
      <AbsoluteFill style={{ filter, transform: `translate(${shake}px, ${shake * 0.4}px) scale(${push * punch})` }}>
        <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 70%, #F4F0EA 0%, #E3DDD4 70%)" }} />
        {/* clipul cu animalul, sus */}
        <div style={{ position: "absolute", left: 70, top: 120, width: 940, height: 690, borderRadius: 34, overflow: "hidden", border: "8px solid #1B1820", boxShadow: "0 14px 0 #1B1820" }}>
          <OffthreadVideo src={staticFile(CLIP)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
        <AbsoluteFill style={{ transform: "translateY(150px) scale(0.86)", transformOrigin: "50% 100%" }}>
          {split > 0 ? (
            <>
              <AbsoluteFill style={{ transform: `translateX(${split}px)`, mixBlendMode: "multiply", opacity: 0.6, filter: "sepia(1) saturate(8) hue-rotate(-40deg)" }}>
                <Max25 expr={expr} prev={prev} start={Math.round(st * 30)} seed={5} />
              </AbsoluteFill>
              <AbsoluteFill style={{ transform: `translateX(${-split}px)`, mixBlendMode: "multiply", opacity: 0.6, filter: "sepia(1) saturate(8) hue-rotate(160deg)" }}>
                <Max25 expr={expr} prev={prev} start={Math.round(st * 30)} seed={5} />
              </AbsoluteFill>
            </>
          ) : null}
          <AbsoluteFill>
            <Max25 expr={expr} prev={prev} start={Math.round(st * 30)} seed={5} reflect={CLIP} />
          </AbsoluteFill>
        </AbsoluteFill>
      </AbsoluteFill>
      {impact === "red" ? <AbsoluteFill style={{ background: "#E3243B", mixBlendMode: "multiply" }} /> : null}
      {impact === "inv" ? (
        <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
          {Array.from({ length: 44 }).map((_, k) => {
            const a = (k / 44) * Math.PI * 2 + (k % 3) * 0.05;
            const r0 = 380 + (k % 5) * 40;
            return <line key={k} x1={540 + Math.cos(a) * r0} y1={1180 + Math.sin(a) * r0} x2={540 + Math.cos(a) * 1500} y2={1180 + Math.sin(a) * 1500} stroke="#fff" strokeWidth={4 + (k % 4) * 3} />;
          })}
        </svg>
      ) : null}
    </AbsoluteFill>
  );
};

export const Max25Still: React.FC<{ expr: Expr25; at: number }> = ({ expr, at }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 60%, #F4F0EA 0%, #E3DDD4 70%)" }}>
      <Max25 expr={expr} prev="smirk" start={frame - Math.round(at * 30)} seed={5} reflect={CLIP} />
    </AbsoluteFill>
  );
};
