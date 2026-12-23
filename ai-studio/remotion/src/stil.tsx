import React from "react";
import { continueRender, delayRender, interpolate, staticFile } from "remotion";
import P from "./plan.json";

export const CERNEALA = "#0B0F1A", LIME = "#C6FF3D", ALB = "#FFFFFF";

// Unbounded Black (OFL), cu toate literele românești; două bucăți, ca pe web
const asteapta = delayRender("fontul");
Promise.all(
  ([["latin-ext", "U+0100-02AF, U+1E00-1EFF"], ["latin", "U+0000-00FF, U+0131, U+2000-206F, U+20AC, U+2122"]] as const).map(([s, r]) =>
    new FontFace("Unbounded", `url(${staticFile(`unbounded-${s}.woff2`)}) format("woff2")`, { weight: "900", unicodeRange: r }).load().then((f) => (document.fonts as unknown as { add: (f: FontFace) => void }).add(f)),
  ),
).then(() => continueRender(asteapta));

const L = P.latimi as Record<string, number>;
export const latime = (t: string) => [...t].reduce((s, c) => { if (L[c] === undefined) throw new Error(`Fontul nu are litera ${c}`); return s + L[c]; }, 0);

const strans = (f: number, a: number, b: number, x: number, y: number) => interpolate(f, [a, b], [x, y], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: (t) => 1 - (1 - t) ** 3 });

// verde: câte litere de la început sunt verzi (la „AI”, ca să nu se citească verbul „ai”)
export type Rand = { t: string; lime?: boolean; max?: number; verde?: number };
// Un grup de cuvinte: unul sau două rânduri pe cartonașe, în jurul lui y; apare de la 1,12 la 1 în 7 cadre și dispare dintr-odată
export const Cuvinte: React.FC<{ f: number; de: number; pana: number; y: number; r: Rand[]; lat?: number; inclin?: number }> = ({ f, de, pana, y, r, lat = 850, inclin = 0 }) => {
  if (f < de || f >= pana) return null;
  const s = strans(f, de, de + 7, 1.12, 1);
  return (
    <div style={{ position: "absolute", left: 0, width: 1080, top: y, transform: `translateY(-50%) scale(${s}) rotate(${inclin}deg)`, display: "flex", flexDirection: "column", alignItems: "center", gap: 12 }}>
      {r.map((x, i) => {
        const px = Math.min(x.max ?? (r.length > 1 ? 104 : 120), lat / latime(x.t));
        const apare = strans(f, de + i * 2, de + i * 2 + 6, 0.82, 1);
        return (
          <div key={i} style={{ fontFamily: "Unbounded", fontWeight: 900, fontSize: px, lineHeight: 1.54, padding: "0 .3em", borderRadius: ".24em", whiteSpace: "nowrap", color: x.lime ? CERNEALA : ALB, background: x.lime ? LIME : CERNEALA, transform: `scale(${apare})`, boxShadow: "0 14px 34px rgba(5,8,16,.42)" }}>
            {x.verde ? <><span style={{ color: LIME }}>{x.t.slice(0, x.verde)}</span>{x.t.slice(x.verde)}</> : x.t}
          </div>
        );
      })}
    </div>
  );
};
