import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import P from "./plan.json";
import { CERNEALA, Cuvinte, LIME, Rand } from "./stil";

// Clipul 001 „Cablurile”: 24 s, 30 de cadre pe secundă, 120 BPM (15 cadre pe bătaie, 60 pe măsură).
// Tot ce se vede în fereastră e filmat din tool-ul real (a = greșeala, b = varianta bună); aici se mută doar camera și se pun cuvintele.
export const CADRE = 720;
const [PX, PY] = P.a.panza as number[], [PW, PH] = P.a.pagina as number[]; // unde începe poza în pagină, mărimea paginii
const BARA = 150;

// ------------------------------------------------------------------ ce cadru filmat se vede acum
const cl = (x: number, a: number, b: number) => Math.min(b, Math.max(a, x));
const TR = ["mic0", "mic1", "mic2", "mic3", "mic4", "mic5", "oriz0", "oriz1"] as const;
const plan = (c: "a" | "b", k: string) => (P[c].planuri as Record<string, number[]>)[k];
const intre = (c: "a" | "b", k: string, u: number) => { const [i, j] = plan(c, k); return [c, Math.round(i + cl(u, 0, 1) * (j - i))] as const; };
export const pagina = (f: number): readonly ["a" | "b", number] => {
  if (f < 120) return intre("a", "gresit", f / 119);
  if (f < 135) return intre("a", "gresit_asteapta", (f - 120) / 14);
  if (f < 371) return intre("a", "gresit_gata", 0);
  if (f < 377) return intre("a", "undo_peste", 0);
  if (f < 379) return intre("a", "undo_apasat", 0);
  if (f < 383) return intre("a", "undo_gata", 0);
  if (f < 393) return intre("a", "undo_liber", 0);
  if (f < 412.5) return intre("b", "glisor", (f - 393) / 15);
  if (f < 472.5) { const k = Math.floor((f - 412.5) / 7.5), u = (f - 412.5 - k * 7.5) / 6; return u > 1 ? intre("b", TR[k] + "_gata", 0) : intre("b", TR[k], u); }
  if (f < 480) return intre("b", "oriz1_gata", 0);
  if (f < 531) return intre("b", "mare", (f - 480) / 50);
  if (f < 540) return intre("b", "mare_asteapta", (f - 531) / 8);
  if (f < 570) return intre("b", "mare_gata", 0);
  if (f < 603) return intre("b", "compara", 0);
  if (f < 663) return intre("b", "compara", Easing.inOut(Easing.quad)(cl((f - 603) / 42, 0, 1)));
  if (f < 702) return intre("b", "compara", 1 - Easing.inOut(Easing.quad)(cl((f - 663) / 36, 0, 1)));
  return ["a", 1];
};

// ------------------------------------------------------------------ camera: mijlocul (în pagină) și mărirea
type Cam = [number, number, number];
const poza = (x: number, y: number, z: number): Cam => [PX + x, PY + y, z];
const fereastra = (z: number, sus: number): Cam => [PW / 2, -BARA + (960 - sus) / z, z];
const lin = (t: number) => t, io = Easing.inOut(Easing.cubic), out = Easing.out(Easing.cubic), moale = (t: number) => 0.3 * t + 0.7 * io(t); // „moale” nu stă pe loc la început
const DRUM: [number, Cam, (t: number) => number][] = [
  [0, poza(497, 905, 1.1), lin],
  [59, poza(905, 905, 1.1), lin],
  [79, fereastra(0.436, 250), io],
  [119, fereastra(0.452, 236), lin],
  [134, fereastra(0.5, 236), lin],
  [148, poza(800, 905, 1.1), out],
  [180, poza(660, 905, 1.13), lin],
  [197, poza(211, 575, 2.6), io],
  [229, poza(204, 570, 2.7), lin],
  [240, poza(176, 586.6, 2.375), io],
  [359, [432, 2070, 1.22], () => 1],
  [378, [420, 2078, 1.32], lin],
  [391, [1029, 1640, 0.585], out],
  [411, [1012, 1648, 0.603], lin],
  [424, poza(229, 690, 2.4), io],
  [472, poza(236, 676, 2.52), lin],
  [486, poza(720, 1000, 0.76), io],
  [539, poza(655, 960, 0.86), lin],
  [662, poza(575, 950, 0.97), lin],
  [716, poza(494, 905, 1.1), moale],
  [720, poza(497, 905, 1.1), lin],
];
export const camera = (f: number): Cam => {
  let i = 1; while (i < DRUM.length - 1 && f > DRUM[i][0]) i++;
  const [f0, a] = DRUM[i - 1], [f1, b, e] = DRUM[i], t = e(cl((f - f0) / (f1 - f0), 0, 1));
  const z = a[2] * (b[2] / a[2]) ** t, w = Math.abs(b[2] - a[2]) < 0.02 ? t : (1 / z - 1 / a[2]) / (1 / b[2] - 1 / a[2]); // drum drept pe ecran, nu în spirală
  return [a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, z];
};

// ------------------------------------------------------------------ cuvintele: [de la, până la, rânduri]
const Y = 1465;
const CUV: [number, number, Rand[]][] = [
  [64, 90, [{ t: "INPAINT-WEB", lime: true }]],
  [93, 119, [{ t: "AI FĂRĂ CONT.", verde: 2 }]],
  [138, 178, [{ t: "DINTR-O" }, { t: "MIȘCARE.", lime: true }]],
  [184, 209, [{ t: "DAR TURNUL?" }]],
  [212, 238, [{ t: "FĂRĂ VÂRF.", lime: true }]],
  [243, 270, [{ t: "AI-UL" }, { t: "NU ȘTIE", lime: true }]],
  [273, 298, [{ t: "CE ERA" }, { t: "ACOLO." }]],
  [301, 321, [{ t: "GHICEȘTE", lime: true }]],
  [323, 358, [{ t: "DIN CE" }, { t: "VEDE.", lime: true }]],
  [363, 389, [{ t: "DAI UNDO." }]],
  [393, 418, [{ t: "PENSULĂ MICĂ", lime: true }]],
  [423, 478, [{ t: "LA TURN." }]],
  [483, 507, [{ t: "PENSULĂ MARE", lime: true }]],
  [510, 536, [{ t: "PE CER." }]],
  [540, 567, [{ t: "CER CURAT.", lime: true }]],
  [570, 600, [{ t: "ÎNAINTE" }]],
  [630, 662, [{ t: "DUPĂ", lime: true, max: 150 }]],
  [669, 716, [{ t: "DATA" }, { t: "VIITOARE…" }]],
];

const Cursor: React.FC<{ x: number; y: number; apas: number }> = ({ x, y, apas }) => (
  <>
    {apas > 0 && apas < 1 && <div style={{ position: "absolute", left: x - 90, top: y - 90, width: 180, height: 180, borderRadius: 999, border: `10px solid ${LIME}`, opacity: 1 - apas, transform: `scale(${0.25 + 0.95 * apas})` }} />}
    <svg width={84} height={84} viewBox="0 0 24 24" style={{ position: "absolute", left: x - 17, top: y - 10, transform: `scale(${apas > 0 && apas < 0.4 ? 0.86 : 1})`, transformOrigin: "20% 12%", filter: "drop-shadow(0 8px 10px rgba(5,8,16,.45))" }}>
      <path d="M5 3L19 12L12 13L9 20L5 3Z" fill="#0B0F1A" stroke="white" strokeWidth="1.6" strokeLinejoin="round" />
    </svg>
  </>
);

const nr = (i: number) => String(i).padStart(4, "0");

export const Cabluri: React.FC = () => {
  const f = useCurrentFrame();
  const [cx, cy, z] = camera(f), [c, i] = pagina(f);
  const pe = (x: number, y: number) => [(x - cx) * z + 540, (y - cy) * z + 960] as const;
  const explic = f >= 240 && f < 360;
  // lumina e cea mai tare chiar pe cadrul schimbării; cu un cadru mai târziu se vede ca o clipire
  const lum = (a: number) => interpolate(f, [a - 1, a, a + 9], [0, 0.75, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const dunga = (a: number) => interpolate(f, [a, a + 20], [-0.5, 1.5], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const rev = f >= 540 ? 540 : 135;
  const apropie = 1 + 0.045 * cl((f - 240) / 83, 0, 1) + 0.13 * Easing.inOut(Easing.quad)(cl((f - 323) / 37, 0, 1));

  // mouse-ul: spre Undo, apoi pe glisorul de mărime
  const u = P.a.butoane.Undo, gl = P.b.glisor as number[][];
  let mouse: { x: number; y: number; apas: number } | null = null;
  const lu: [number, number] = [u[0] + u[2] * 0.55, u[1] + u[3] * 0.55], lg = (k: number): [number, number] => [gl[k][0], gl[k][1] + 4];
  if (f >= 360 && f < 411) {
    const k = Math.round(cl((f - 393) / 15, 0, 1) * (gl.length - 1)), t1 = Easing.out(Easing.cubic)(cl((f - 360) / 12, 0, 1)), t2 = Easing.inOut(Easing.cubic)(cl((f - 380) / 11, 0, 1));
    const p = f < 380 ? [760 + (lu[0] - 760) * t1, 1780 + (lu[1] - 1780) * t1] : f < 393 ? [lu[0] + (lg(0)[0] - lu[0]) * t2, lu[1] + (lg(0)[1] - lu[1]) * t2] : lg(k);
    const [x, y] = pe(p[0], p[1]); mouse = { x, y, apas: cl((f - 376) / 9, 0, 1) };
  }
  // inelul care arată cum se micșorează pensula (cercul roșu din mijloc e cel adevărat, din tool)
  const val = f >= 393 && f < 411 ? gl[Math.round(cl((f - 393) / 15, 0, 1) * (gl.length - 1))][2] : 0;

  return (
    <AbsoluteFill style={{ background: CERNEALA, overflow: "hidden" }}>
      {!explic && (
        <>
          <AbsoluteFill style={{ backgroundImage: "radial-gradient(rgba(198,255,61,.20) 3px, transparent 3.6px)", backgroundSize: "54px 54px", backgroundPosition: `${-f * 0.8}px ${-f * 1.6}px` }} />
          <div style={{ position: "absolute", left: 0, top: 0, width: PW, height: PH, transformOrigin: "0 0", transform: `translate(${540 - cx * z}px, ${960 - cy * z}px) scale(${z})` }}>
            <div style={{ position: "absolute", left: 0, top: -BARA, width: PW, height: PH + BARA, borderRadius: 44, overflow: "hidden", background: "#fff", boxShadow: "0 60px 160px rgba(0,0,0,.35)" }}>
              <div style={{ height: BARA, background: "#E7EBF3", display: "flex", alignItems: "center", padding: "0 56px", gap: 26 }}>
                {["#FF5F57", "#FEBC2E", "#28C840"].map((k) => <div key={k} style={{ width: 40, height: 40, borderRadius: 40, background: k }} />)}
                <div style={{ flex: 1, marginLeft: 40, height: 100, borderRadius: 50, background: "#fff", color: CERNEALA, fontFamily: "Unbounded", fontWeight: 900, fontSize: 58, lineHeight: "100px", textAlign: "center" }}>inpaintweb.lxfater.com</div>
              </div>
              <Img src={staticFile(`${c}/${nr(i)}.jpg`)} style={{ display: "block", width: PW, height: PH }} />
            </div>
            {/* lumina de la dezvăluire, doar peste poză */}
            <div style={{ position: "absolute", left: PX, top: PY, width: 1441, height: 1801, overflow: "hidden", pointerEvents: "none" }}>
              <div style={{ position: "absolute", inset: 0, background: "#fff", opacity: lum(rev) }} />
              {f >= rev && f < rev + 20 && <div style={{ position: "absolute", top: -400, height: 2700, width: 420, left: 1441 * dunga(rev) - 210, transform: "rotate(18deg)", background: "linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.75), rgba(255,255,255,0))" }} />}
            </div>
          </div>
        </>
      )}
      {explic && <Img src={staticFile(`m/${nr(f - 240 + 1)}.jpg`)} style={{ position: "absolute", inset: 0, width: 1080, height: 1920, transformOrigin: "273px 1100px", transform: `scale(${apropie})` }} />}

      {f >= 229 && f < 240 && (() => {
        const [x, y] = pe(PX, PY + 254);
        return <div style={{ position: "absolute", left: x, top: y, width: 352 * z, height: 448 * z, boxShadow: `0 0 0 3000px rgba(11,15,26,${cl((f - 228) / 7, 0, 1)})` }} />;
      })()}

      {/* turnul: unde a fost vârful și cum arăta înainte */}
      {f >= 198 && f < 236 && (() => {
        const [x, y] = pe(PX + 65, PY + 505), a = interpolate(f, [198, 205], [1.7, 1], { extrapolateRight: "clamp", easing: out }), b = interpolate(f, [205, 213], [0.2, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.6)) });
        const R = 232, zi = 2.85, ix = PX + 84, iy = PY + 536;
        return (
          <>
            <svg width={1080} height={1920} style={{ position: "absolute", inset: 0 }}><circle cx={x} cy={y} r={128 * a} fill="none" stroke="#FF2E2E" strokeWidth={13} strokeDasharray="40 26" strokeDashoffset={-f * 5} strokeLinecap="round" opacity={cl((f - 197) / 3, 0, 1)} /></svg>
            {f >= 205 && (
              <div style={{ position: "absolute", left: 762 - R, top: 520 - R, width: R * 2, height: R * 2, borderRadius: 999, overflow: "hidden", border: `13px solid ${LIME}`, boxSizing: "border-box", transform: `scale(${b})`, boxShadow: "0 24px 60px rgba(5,8,16,.5)", background: "#fff" }}>
                <Img src={staticFile("a/0001.jpg")} style={{ position: "absolute", width: PW * zi, height: PH * zi, maxWidth: "none", left: R - 13 - ix * zi, top: R - 13 - iy * zi }} />
              </div>
            )}
          </>
        );
      })()}

      {val > 0 && (() => {
        const [x, y] = pe(PW / 2, 2290 / 2), r = (val / 2) * z + 26;
        return <div style={{ position: "absolute", left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: 999, border: `9px solid ${LIME}`, boxSizing: "border-box", boxShadow: "0 0 0 5px rgba(11,15,26,.55), inset 0 0 0 4px rgba(11,15,26,.4)" }} />;
      })()}
      {mouse && <Cursor {...mouse} />}

      {/* titlul, în două lovituri, pe acoperișul întunecat */}
      <Cuvinte f={f} de={-3} pana={28} y={1005} lat={880} inclin={-2} r={[{ t: "NU ȘTERGE", max: 120 }, { t: "POZA.", max: 156 }]} />
      <Cuvinte f={f} de={30} pana={60} y={1005} lat={880} inclin={-2} r={[{ t: "ȘTERGE", max: 150, lime: true }, { t: "CABLURILE.", max: 122, lime: true }]} />
      {CUV.map(([de, pana, r]) => <Cuvinte key={de} f={f} de={de} pana={pana} y={Y} r={r} />)}
    </AbsoluteFill>
  );
};
