import { ThreeCanvas } from "@remotion/three";
import React, { useMemo } from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { BALOO } from "../../fonts";
import { SpeechTrack } from "../../character/types";
import { BigWord, Confetti, Sparkles, WordsProps, wordSize, wordsPlan } from "../WordsShow";
import { ANIMALS_3D } from "./Animals3D";
import { BlupMesh, ContactShadow, Face3D } from "./BlupMesh";
import { Post } from "./Post";
import { Bush, Butterfly, Cer, Cloud, Daisy, Fence, HORIZON_COLOR, Mushroom, Sky, SoftEnv, Tree, Tuft, rnd } from "./ToyWorld";

// „Cine se ascunde?” în 3D. Același joc și aceeași voce ca varianta desenată (WordsShow: aceleași momente, din
// wordsPlan), dar într-o lume de jucărie 3D, cu lumină caldă de după-amiază, adâncime de câmp și cameră de film:
// plan larg cât merge Blup pe cărare, apropiere de tufiș cât se aude sunetul, prim-plan pe Blup când întreabă copilul,
// plan pe animal când iese. Prietenii găsiți vin după Blup pe cărare (în loc de raftul cu căsuțe: mai puțin text pe
// ecran). La final dansează toți, apoi sar înapoi în tufiș, iar ultimul cadru e chiar primul (clipul se reia fără
// cusătură): lumea se repetă exact după un ocol întreg.

const FPS = 30;
export const STEP = 7.5; // distanța dintre tufișuri, pe cărare
export const BUSH_DX = 1.2; // tufișul, față de punctul de pornire al ocolului
export const BUSH_Z = -0.9;
const BLUP_DX = -1.25; // unde stă Blup la fiecare tufiș (față de tufiș)
const BLUP_Z = 1.0;
const SHOW_DX = 0.35; // unde aterizează animalul, în fața tufișului
const SHOW_Z = 0.2;
const BLUP_S = 0.82;
export const BUSH_S = 1.25;
export const BUSH_TOP = 1.44 * BUSH_S; // creștetul tufișului (bila de sus)
const ANIMAL_S = 0.9;
const INK = "#3A2440";
// lumea 3D se randează la 3/4 din rezoluție și e mărită lin (e oricum moale: adâncime de câmp, jucării lucioase); textul
// rămâne la rezoluția întreagă. Pe procesor (fără placă video) asta aproape înjumătățește timpul de randare.
const DPR = 0.75;
const MUSIC_BED = 0.78;
const MUSIC_UNDER = 0.2;
const P1 = 26;

// cât de sus e creștetul fiecărui animal (în unitățile modelului), ca la pândă să iasă din tufiș doar urechile
export const HEAD_TOP: Record<string, number> = { dog: 1.72, chicken: 1.68, pig: 1.62, cow: 1.86, cat: 1.75, duck: 1.6, horse: 1.86, lion: 1.86, elephant: 1.78 };

type V3 = [number, number, number];
const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const smooth = (u: number) => {
  const c = clamp01(u);
  return c * c * (3 - 2 * c);
};
const ease = (u: number) => (u < 0.5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lerp3 = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const sec = (t: SpeechTrack) => Math.round(t.duration * FPS);
const sp = (f: number, fps: number, damping = 11, stiffness = 190, mass = 0.6) => (f < 0 ? 0 : spring({ frame: f, fps, config: { damping, stiffness, mass } }));
const slugOf = (vec?: string) => (vec ?? "").split("/").pop() ?? "";
export const pathZ = (x: number, L: number) => 0.28 * Math.sin((2 * Math.PI * 2 * x) / L) + 0.12 * Math.sin((2 * Math.PI * 5 * x) / L + 1);

// ———————————————————— lumea: o cărare de-a lungul axei X, care se repetă exact după L ————————————————————

export const Rig: React.FC<{ pos: V3; at: V3 }> = ({ pos, at }) => {
  const { camera } = useThree();
  camera.position.set(...pos);
  camera.lookAt(...at);
  return null;
};

// culorile și luminile lumii: după-amiaza caldă („Cine se ascunde?”) sau ziua limpede („Cine face MUUU?”), cu cer albastru, iarbă verde
// crud și ceață doar departe, ca în filmele din Blender: în ceața de la 18 unități, copacii din spatele tufișului ieșeau spălăciți
export type Paleta = { cer: Cer; ceata: [string, number, number]; mediu: number; bolta: [string, string, number]; soare: [string, number]; contra: [string, number]; umplere: [string, number]; iarba: [string, string, string]; carare: [string, string]; dealuri: string[] | null; flori: Record<string, string>; umbra: number };
const CALD: Paleta = {
  cer: { sus: "#4F9BD6", mijloc: "#8FC3E6", jos: "#EAD5BE", zare: HORIZON_COLOR }, ceata: [HORIZON_COLOR, 18, 70], mediu: 0.6, bolta: ["#CFE4FF", "#4E7F34", 0.32],
  soare: ["#FFC98A", 4.0], contra: ["#FFB0C8", 2.1], umplere: ["#CFE6FF", 0.35], iarba: ["#55A33E", "#6DB64E", "#438F34"], carare: ["#E0B97C", "#C4955A"], dealuri: null, flori: {}, umbra: 5,
};
export const ZI: Paleta = {
  cer: { sus: "#1C82DE", mijloc: "#58B5F4", jos: "#B5E3FB", zare: "#DDF4F2", alb: true }, ceata: ["#C6E9F6", 30, 130], mediu: 0.62, bolta: ["#EAF5FF", "#CFE0C0", 0.8],
  soare: ["#FFEFD8", 2.5], contra: ["#FFD3E2", 1.0], umplere: ["#EAF2FF", 0.7], iarba: ["#55B642", "#82D155", "#43A23A"], carare: ["#F2CC8C", "#DBAA69"], dealuri: ["#7FCD57", "#6CC04C", "#8FD863", "#74C652"],
  flori: { "#FFD6E6": "#FF9AC6", "#FFE58A": "#FFD23C", "#D9CCFF": "#B99CFF" }, umbra: 2.5,
};

const PathGround: React.FC<{ L: number; pal: Paleta }> = ({ L, pal }) => {
  const ground = useMemo(() => {
    const W = 3 * L + 60;
    const g = new THREE.PlaneGeometry(W, 90, Math.round(W * 2), 120);
    g.rotateX(-Math.PI / 2);
    g.translate(L / 2, 0, -20);
    const pos = g.attributes.position;
    const col = new Float32Array(pos.count * 3);
    const [a, b, d] = pal.iarba.map((q) => new THREE.Color(q));
    const c = new THREE.Color();
    const w = (2 * Math.PI) / L;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const z = pos.getZ(i);
      const n = 0.5 + 0.25 * Math.sin(3 * w * x + z * 0.21) + 0.15 * Math.sin(7 * w * x - z * 0.53 + 1.3) + 0.1 * Math.sin(13 * w * x + z * 1.7);
      c.copy(a).lerp(n > 0.5 ? b : d, Math.abs(n - 0.5) * 1.4);
      col[i * 3] = c.r;
      col[i * 3 + 1] = c.g;
      col[i * 3 + 2] = c.b;
    }
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    return g;
  }, [L, pal]);
  const path = useMemo(() => {
    const x0 = -L - 20;
    const x1 = 2 * L + 20;
    const N = Math.round((x1 - x0) * 6);
    const pos: number[] = [];
    const col: number[] = [];
    const idx: number[] = [];
    const [mid, edge] = pal.carare.map((q) => new THREE.Color(q));
    for (let i = 0; i <= N; i++) {
      const x = x0 + ((x1 - x0) * i) / N;
      const z = pathZ(x, L);
      const w = 1.5 * (1 + 0.07 * Math.sin((2 * Math.PI * 9 * x) / L));
      for (let k = 0; k <= 4; k++) {
        const s = k / 4 - 0.5;
        pos.push(x, 0.008, z + s * w);
        const e = Math.abs(s) * 2;
        const cc = mid.clone().lerp(edge, e * e);
        col.push(cc.r, cc.g, cc.b);
      }
    }
    for (let i = 0; i < N; i++)
      for (let k = 0; k < 4; k++) {
        const q = i * 5 + k;
        idx.push(q, q + 1, q + 5, q + 1, q + 6, q + 5);
      }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }, [L, pal]);
  return (
    <>
      <mesh geometry={ground} receiveShadow>
        <meshStandardMaterial vertexColors roughness={0.95} />
      </mesh>
      <mesh geometry={path} receiveShadow>
        <meshStandardMaterial vertexColors roughness={0.9} />
      </mesh>
    </>
  );
};

type Scatter = { trees: [number, number, number][]; flowers: [number, number, string, number][]; tufts: [number, number, number, number][]; hills: [number, number, number, string][]; fences: [number, number, number][]; clouds: [number, number, number, number][]; small: [number, number, number][]; shrooms: [number, number, number, number][]; flies: [number, number, number, string][] };

export const makeScatter = (L: number, bushes: number[]): Scatter => {
  const R = rnd(777);
  const clearOf = (x: number, z: number, r: number) => bushes.every((b) => {
    const dx = ((((x - b) % L) + L * 1.5) % L) - L / 2;
    return Math.hypot(dx, z - BUSH_Z) > r;
  });
  const trees: [number, number, number][] = [];
  for (let i = 0; i < 400 && trees.length < Math.round(L * 0.75); i++) {
    const x = R() * L;
    const z = -3.2 - R() * 13;
    if (!clearOf(x, z, 2.2)) continue;
    if (trees.some(([tx, tz]) => Math.hypot(tx - x, tz - z) < 2.2)) continue;
    trees.push([x, z, 1.1 + R() * 0.9]);
  }
  const flowers: [number, number, string, number][] = [];
  for (let i = 0; i < 3000 && flowers.length < Math.round(L * 7); i++) {
    const x = R() * L;
    const z = 3.6 - R() * 10;
    if (Math.abs(z - pathZ(x, L)) < 1.0 || !clearOf(x, z, 1.4)) continue;
    flowers.push([x, z, ["#FFFFFF", "#FFFFFF", "#FFD6E6", "#FFE58A", "#D9CCFF"][i % 5], 0.8 + R() * 0.7]);
  }
  const tufts: [number, number, number, number][] = [];
  for (let i = 0; i < 4000 && tufts.length < Math.round(L * 10); i++) {
    const x = R() * L;
    const z = 3.8 - R() * 11;
    if (Math.abs(z - pathZ(x, L)) < 0.9 || !clearOf(x, z, 1.2)) continue;
    tufts.push([x, z, 0.8 + R() * 1.0, R() * 6]);
  }
  const hills: [number, number, number, string][] = [];
  const nh = Math.max(3, Math.round(L / 9));
  for (let i = 0; i < nh; i++) hills.push([((i + R() * 0.6) / nh) * L, -26 - R() * 14, 9 + R() * 7, ["#6DB14C", "#62A645", "#78B957", "#69AD4A"][i % 4]]);
  const fences: [number, number, number][] = [];
  for (let i = 0; i < 400 && fences.length < Math.max(2, Math.round(L / 9)); i++) {
    const x = R() * L;
    if (!clearOf(x + 2, -2.9, 2.6) || fences.some(([fx]) => Math.abs(fx - x) < 7)) continue;
    fences.push([x, x + 3.2 + R() * 2, -2.9 - R() * 0.6]);
  }
  const clouds: [number, number, number, number][] = [];
  for (let i = 0; i < Math.max(3, Math.round(L / 7)); i++) clouds.push([(i / Math.max(3, Math.round(L / 7))) * L + R() * 3, 12 + R() * 6, -48 - R() * 14, 1.8 + R() * 1.2]);
  const small: [number, number, number][] = [];
  for (let i = 0; i < 400 && small.length < Math.round(L / 3); i++) {
    const x = R() * L;
    const z = -1.8 - R() * 1.5;
    if (!clearOf(x, z, 2.3)) continue;
    small.push([x, z, 0.55 + R() * 0.35]);
  }
  // în prim-plan (aproape de cameră, deci mari și încețoșate): flori și iarbă mai dese
  for (let i = 0; i < 3000 && flowers.length < Math.round(L * 9.5); i++) {
    const x = R() * L;
    const z = 3.6 + R() * 2.6;
    flowers.push([x, z, ["#FFFFFF", "#FFD6E6", "#FFE58A", "#FFFFFF", "#D9CCFF"][i % 5], 1.1 + R() * 0.8]);
  }
  for (let i = 0; i < 4000 && tufts.length < Math.round(L * 14); i++) {
    const x = R() * L;
    const z = 3.6 + R() * 3.0;
    tufts.push([x, z, 1.1 + R() * 1.1, R() * 6]);
  }
  const shrooms: [number, number, number, number][] = [];
  for (let i = 0; i < 600 && shrooms.length < Math.round(L / 2.2); i++) {
    const x = R() * L;
    const z = 2.4 - R() * 5.5;
    if (Math.abs(z - pathZ(x, L)) < 1.0 || !clearOf(x, z, 1.5)) continue;
    const k = 1 + Math.floor(R() * 3);
    for (let q = 0; q < k; q++) shrooms.push([x + (R() - 0.5) * 0.4, z + (R() - 0.5) * 0.3, 0.8 + R() * 0.7, R() * 6]);
  }
  const flies: [number, number, number, string][] = [];
  for (let i = 0; i < Math.max(2, Math.round(L / 6)); i++) flies.push([((i + 0.5) / Math.max(2, Math.round(L / 6))) * L, 1.5 + R() * 0.6, -0.5 - R() * 2, ["#FFE27A", "#BFE3FF", "#FFC2DA", "#FFFFFF"][i % 4]]);
  return { trees, flowers, tufts, hills, fences, clouds, small, shrooms, flies };
};

// luminile merg odată cu camera (același unghi pe tot ocolul, deci și bucla rămâne perfectă). Ținta fiecărei lumini e în
// scenă (altfel three.js o ține în origine și lumina își schimbă direcția pe măsură ce camera înaintează); poziția e
// rotunjită la mărimea unui pixel din harta de umbre, ca marginile umbrelor să nu tremure când se mișcă.
const SHADOW_HALF = 11;
const SHADOW_MAP = 1024;
const Lights: React.FC<{ x: number; pal: Paleta }> = ({ x, pal }) => {
  const tSun = useMemo(() => new THREE.Object3D(), []);
  const tRim = useMemo(() => new THREE.Object3D(), []);
  const tFill = useMemo(() => new THREE.Object3D(), []);
  const texel = (2 * SHADOW_HALF) / SHADOW_MAP;
  const xs = Math.round(x / texel) * texel;
  return (
    <group position={[xs, 0, 0]}>
      <primitive object={tSun} position={[0, 0, 0]} />
      <primitive object={tRim} position={[0, 0.8, 0]} />
      <primitive object={tFill} position={[0, 0.8, 0]} />
      <directionalLight
        target={tSun}
        position={[-6, 4.4, 4.5]}
        intensity={pal.soare[1]}
        color={pal.soare[0]}
        castShadow
        shadow-mapSize-width={SHADOW_MAP}
        shadow-mapSize-height={SHADOW_MAP}
        shadow-camera-left={-SHADOW_HALF}
        shadow-camera-right={SHADOW_HALF}
        shadow-camera-top={9}
        shadow-camera-bottom={-9}
        shadow-camera-far={40}
        shadow-radius={pal.umbra}
        shadow-bias={-0.0004}
        shadow-normalBias={0.025}
      />
      <directionalLight target={tRim} position={[4, 3, -6]} intensity={pal.contra[1]} color={pal.contra[0]} />
      <directionalLight target={tFill} position={[5, 1.5, 6]} intensity={pal.umplere[1]} color={pal.umplere[0]} />
    </group>
  );
};

// fiecare obiect se desenează în copii la x + m·L, doar cele aproape de cameră
const Periodic: React.FC<{ x: number; L: number; camX: number; span?: number; children: (x: number, m: number) => React.ReactNode }> = ({ x, L, camX, span = 22, children }) => {
  const out: React.ReactNode[] = [];
  for (let m = -1; m <= 2; m++) {
    const xx = x + m * L;
    if (Math.abs(xx - camX) < span) out.push(<React.Fragment key={m}>{children(xx, m)}</React.Fragment>);
  }
  return <>{out}</>;
};

// lumea întreagă, fără personaje: cer, lumini, pământ, cărare, copaci, flori, nori. O folosesc „Cine se ascunde?” și episodul
// scurt, montat ca filmele (AscunsFilm3D.tsx)
const SOARE: [number, number] = [0.2, 0.18];
export const Meadow: React.FC<{ L: number; scatter: Scatter; camX: number; t: number; total: number; pal?: Paleta }> = ({ L, scatter, camX, t, total, pal = CALD }) => {
  // vântul: florile și iarba se leagănă, norii merg încet; fiecare face un număr întreg de ture pe durata clipului, deci
  // bucla rămâne perfectă (norii trec exact un ocol: lumea se repetă după L)
  const T = total / FPS;
  const sway = (period: number) => (2 * Math.PI * Math.max(1, Math.round(T / period))) / T;
  const drift = (L * t) / T;
  return (
    <>
        <Sky sun={SOARE} cer={pal.cer} />
        <fog attach="fog" args={pal.ceata} />
        <SoftEnv intensity={pal.mediu} />
        <hemisphereLight args={pal.bolta} />
        <Lights x={camX} pal={pal} />
        <PathGround L={L} pal={pal} />
        {scatter.hills.map(([x, z, r, c], i) => (
          <Periodic key={`h${i}`} x={x} L={L} camX={camX} span={60}>
            {(xx) => (
              <mesh position={[xx, -r * 0.62, z]} receiveShadow>
                <sphereGeometry args={[r, 48, 32]} />
                <meshStandardMaterial color={pal.dealuri?.[i % 4] ?? c} roughness={0.9} />
              </mesh>
            )}
          </Periodic>
        ))}
        {scatter.trees.map(([x, z, s], i) => (
          <Periodic key={`t${i}`} x={x} L={L} camX={camX} span={26}>
            {(xx) => <Tree x={xx} z={z} s={s} t={t} i={z > -7 && i % 5 === 1 ? i + 1 : i} />}
          </Periodic>
        ))}
        {scatter.fences.map(([x0, x1, z], i) => (
          <Periodic key={`f${i}`} x={x0} L={L} camX={camX} span={24}>
            {(xx) => <Fence x0={xx} x1={xx + (x1 - x0)} z={z} />}
          </Periodic>
        ))}
        {scatter.small.map(([x, z, s], i) => (
          <Periodic key={`sb${i}`} x={x} L={L} camX={camX} span={20}>
            {(xx) => <Bush x={xx} z={z} s={s} seed={20 + i} />}
          </Periodic>
        ))}
        {scatter.flowers.map(([x, z, c, s], i) => (
          <Periodic key={`fl${i}`} x={x} L={L} camX={camX} span={14}>
            {(xx) => (
              <group position={[xx, 0, z]} rotation={[0.05 * Math.sin(sway(2.9) * t + x * 2.1), 0, 0.09 * Math.sin(sway(2.3) * t + x * 1.3 + z)]}>
                <Daisy x={0} z={0} c={pal.flori[c] ?? c} s={s} />
              </group>
            )}
          </Periodic>
        ))}
        {scatter.tufts.map(([x, z, s, r], i) => (
          <Periodic key={`tu${i}`} x={x} L={L} camX={camX} span={14}>
            {(xx) => (
              <group position={[xx, 0, z]} rotation={[0, 0, 0.07 * Math.sin(sway(2.0) * t + x * 1.7 + r)]}>
                <Tuft x={0} z={0} s={s} r={r} />
              </group>
            )}
          </Periodic>
        ))}
        {scatter.shrooms.map(([x, z, s, r], i) => (
          <Periodic key={`m${i}`} x={x} L={L} camX={camX} span={16}>
            {(xx) => <Mushroom x={xx} z={z} s={s} r={r} />}
          </Periodic>
        ))}
        {scatter.flies.map(([x, y, z, c], i) => (
          <Periodic key={`bf${i}`} x={x} L={L} camX={camX} span={16}>
            {(xx) => <Butterfly x={xx} y={y} z={z} t={t} seed={i * 2.3 + 1} c={c} period={(total / FPS) / Math.max(1, Math.round(total / FPS / 9))} />}
          </Periodic>
        ))}
        {scatter.clouds.map(([x, y, z, s], i) => (
          <Periodic key={`c${i}`} x={x + drift} L={L} camX={camX} span={70}>
            {(xx) => <Cloud x={xx} y={y} z={z} s={s} />}
          </Periodic>
        ))}
    </>
  );
};

// ———————————————————— compoziția ————————————————————

export const WordsShow3D: React.FC<WordsProps> = (p) => {
  const F = useCurrentFrame();
  const { fps, width, height } = useVideoConfig();
  const { beat, off, hookAt, listenAt, rs, outro, outroAt, back, loopAt, total } = wordsPlan(p);
  const f = F >= loopAt ? F - total : F;
  const fv = F >= back ? F - total : F;
  const t = fv / fps;
  const n = p.items.length;
  const L = n * STEP;
  const inOutro = f >= outro;
  const hiding = inOutro && f >= back;
  const ri = inOutro ? n - 1 : Math.max(0, rs.findIndex((r) => f < r.end));
  const R = rs[ri];
  const it = p.items[ri];
  const phase = (((fv - off) / beat) % 1 + 1) % 1;
  const onBeat = Math.abs(Math.sin(phase * Math.PI));
  const slugs = p.items.map((x) => slugOf(x.vec));
  const bushX = (k: number) => k * STEP + BUSH_DX;

  // —— Blup pe cărare: stă la tufișul rundei; între runde merge (țopăie) până la tufișul următor ——
  const walkWin = (k: number): [number, number] => [rs[k - 1].ex, k < n ? rs[k].sAt - 4 : outro + 16];
  const blupStopX = (k: number) => bushX(k) + BLUP_DX;
  const walkU = (g: number) => {
    for (let k = 1; k <= n; k++) {
      const [a, b] = walkWin(k);
      if (g >= a && g < b) return { k, u: (g - a) / (b - a) };
    }
    return null;
  };
  const blupX = (g: number) => {
    if (g < 0) return blupStopX(0);
    let x = blupStopX(0);
    for (let k = 1; k <= n; k++) {
      const [a, b] = walkWin(k);
      x += STEP * ease(clamp01((g - a) / (b - a)));
    }
    return x;
  };
  const bX = blupX(f);
  const wk = inOutro ? null : walkU(f);
  const wkOut = (() => {
    const [a, b] = walkWin(n);
    return f >= a && f < b ? (f - a) / (b - a) : -1;
  })();
  const walking = wk != null || wkOut >= 0;
  const walkPhase = wk ? wk.u : wkOut >= 0 ? wkOut : 0;

  // —— camera: planuri care se înlănțuie lin ——
  type Shot = { pos: V3; at: V3 };
  const two = (k: number): Shot => ({ pos: [bushX(k) - 0.8, 1.45, 8.7], at: [bushX(k) - 0.6, 1.0, -0.1] });
  const bushShot = (k: number): Shot => ({ pos: [bushX(k) - 0.8, 1.35, 7.3], at: [bushX(k) - 0.35, 1.0, -0.6] });
  const blupShot = (k: number): Shot => ({ pos: [blupStopX(k) + 0.55, 1.3, BLUP_Z + 5.6], at: [blupStopX(k) + 0.3, 0.85, BLUP_Z - 0.2] });
  const animalShot = (k: number): Shot => ({ pos: [bushX(k) - 0.15, 1.35, 6.9], at: [bushX(k) + 0.05, 0.85, 0.0] });
  const follow = (x: number): Shot => ({ pos: [x + 1.6, 1.6, 9.0], at: [x - 0.4, 0.85, 0.3] });
  const wide = (k: number): Shot => ({ pos: [bushX(k) - 0.65, 1.85, 13.2], at: [bushX(k) - 0.65, 1.0, -0.2] });
  const keys: { at: number; dur: number; s: Shot }[] = [{ at: -999, dur: 1, s: two(0) }];
  rs.forEach((r, k) => {
    if (k === 0) keys.push({ at: hookAt + 8, dur: 16, s: blupShot(0) });
    if (k > 0) keys.push({ at: rs[k - 1].ex + 2, dur: 16, s: follow(blupStopX(k - 1)) });
    keys.push({ at: r.sAt - 6, dur: 16, s: bushShot(k) });
    keys.push({ at: r.aAt - 2, dur: 12, s: blupShot(k) });
    keys.push({ at: r.susp, dur: 20, s: two(k) });
    keys.push({ at: r.rv + 2, dur: 14, s: animalShot(k) });
    keys.push({ at: r.nAt - 4, dur: 14, s: two(k) });
    keys.push({ at: r.cheer, dur: 18, s: wide(k) });
  });
  keys.push({ at: outro - 2, dur: 20, s: wide(n) });
  keys.push({ at: back + 6, dur: 24, s: two(n) });
  let cam: Shot = keys[0].s;
  for (const k of keys) {
    if (f < k.at) break;
    const kk = smooth((f - k.at) / k.dur);
    cam = { pos: lerp3(cam.pos, k.s.pos, kk), at: lerp3(cam.at, k.s.at, kk) };
  }
  // când merge Blup, camera îl urmărește (planul „follow” se mută odată cu el)
  if (walking) {
    const fl = follow(bX);
    const kin = smooth(walkPhase * 4) * (1 - smooth((walkPhase - 0.8) * 5));
    cam = { pos: lerp3(cam.pos, fl.pos, kin), at: lerp3(cam.at, fl.at, kin) };
  }
  // un pic de „respirație” de cameră de mână
  cam = { pos: [cam.pos[0] + 0.03 * Math.sin(t * 0.7), cam.pos[1] + 0.02 * Math.sin(t * 0.9 + 1), cam.pos[2]], at: cam.at };

  // —— tufișurile: tremură când e cineva în ele ——
  const shakeOf = (k: number) => {
    let s = 0.06;
    if (k === ri && !inOutro) {
      if (k === 0 && f < R.sAt) s = 0.3;
      if (k > 0 && f >= R.r0 && f < R.sAt) s = Math.max(s, 0.3 * clamp01((f - R.r0) / 6));
      const sl = f - R.sAt;
      if (sl >= 0 && sl < sec(it.sound) + 3) s = Math.max(s, 0.5 + 1.2 * (it.sound.amp[sl] ?? 0));
      if (f >= R.aAt && f < R.susp) s = Math.max(s, 0.35);
      if (f >= R.susp && f < R.rv) s = Math.max(s, 0.55);
      const rl = f - R.rv;
      if (rl >= 0 && rl < 18) s += 2 * Math.exp(-rl / 4);
    }
    if ((k === n || (k === 0 && f < 30)) && (hiding || f < 30)) s = Math.max(s, 0.4 + (hiding ? 0.8 * onBeat : 0));
    return s;
  };

  // —— animalul rundei: ascuns, urechile, săritura afară, aterizarea, dansul, apoi vine după Blup ——
  const followerPos = (j: number, x: number): V3 => [x - 1.05 - 0.95 * j, 0, BLUP_Z - 0.55 - 0.32 * j];
  // la final sar înapoi în tufiș, ultimul găsit primul; primul animal aterizează cu 6 cadre înainte de buclă, ca primul
  // cadru al clipului (urechile lui peste tufiș) să fie chiar continuarea ultimului
  const HIDE_JUMP = 12;
  const hideAt = (j: number) => Math.max(back + 1, loopAt - 6 - HIDE_JUMP - j * 4);
  type APose = { pos: V3; rot: number; s: [number, number, number]; open: number; joy: number; look: [number, number]; vis: boolean };
  const animalPose = (j: number): APose | null => {
    const slug = slugs[j];
    const top = HEAD_TOP[slug] ?? 1.7;
    const bx = bushX(j);
    const hideY = -top * ANIMAL_S - 0.1;
    const peekY = BUSH_TOP + 0.3 - top * ANIMAL_S; // se văd urechile și ochii, peste tufiș
    const r = rs[j];
    const showP: V3 = [bx + SHOW_DX, 0, SHOW_Z];
    const behind: V3 = [bx + 0.05, 0, BUSH_Z - 0.25];
    const base: APose = { pos: showP, rot: -0.25, s: [1, 1, 1], open: 0, joy: 0, look: [0, 0], vis: true };
    // finalul: toți dansează pe un rând lângă Blup, apoi sar în tufișul de la capăt (ultimul primul)
    if (inOutro) {
      const cx = bushX(n) - 0.6;
      const slotX = cx + (j - (n - 1) / 2) * 0.84 + (j >= Math.floor(n / 2) ? 1 : -1) * 0.58;
      const lineP: V3 = [slotX, 0, 0.55 - 0.15 * Math.abs(j - (n - 1) / 2)];
      const from = followerPos(n - 1 - j, blupX(outro));
      const u = ease(clamp01((f - outro - 2 - j * 2) / 14));
      let pos = lerp3(from, lineP, u);
      pos = [pos[0], 0.9 * Math.sin(u * Math.PI) + 0.18 * onBeat, pos[2]];
      const hs = hideAt(j);
      if (hiding && f >= hs) {
        const v = clamp01((f - hs) / HIDE_JUMP);
        const target: V3 = [bushX(n) + 0.05, j === 0 ? peekY : hideY, BUSH_Z - 0.25];
        const pp = lerp3(lineP, target, ease(v));
        pos = [pp[0], pp[1] + 1.6 * Math.sin(v * Math.PI), pp[2]];
        if (v >= 1 && j !== 0) return null;
      }
      return { ...base, pos, rot: -0.1 * (j - (n - 1) / 2) + 0.15 * Math.sin(fv * 0.2 + j), joy: 1, look: [0, 0], open: 0.25 * onBeat };
    }
    if (j > ri) {
      // rundele de mai târziu: ascuns în tufișul lui (cu urechile la vedere doar la începutul clipului, pentru primul)
      return null;
    }
    if (j < ri || f >= r.end) {
      // găsit: vine după Blup pe cărare
      const order = ri - 1 - j + (f >= r.end && j === ri ? 0 : 0);
      const x = bX;
      const fp = followerPos(Math.max(0, order), x);
      const hopY = walking ? 0.32 * Math.abs(Math.sin(Math.PI * 4 * walkPhase + j * 0.8)) : 0.06 * onBeat;
      return { ...base, pos: [fp[0], hopY, fp[2]], rot: walking ? 0.9 : 0.35, joy: 0.3, look: [0.4, 0] };
    }
    // runda lui
    if (f < r.rv) {
      let peek = 0;
      if (j === 0 && f < 30) peek = 1;
      const pk = f >= r.aAt + 4 ? clamp01((f - (r.aAt + 4)) / 6) : 0;
      peek = Math.max(peek, pk);
      const y = lerp(hideY, peekY, peek) + 0.03 * Math.sin(fv * 0.3) * peek;
      return { ...base, pos: [behind[0], y, behind[2]], rot: 0.12 * Math.sin(fv * 0.25) * peek, look: [0, 0.1] };
    }
    // a ieșit: săritura din spatele tufișului până în față
    const jl = clamp01((f - r.rv) / 12);
    let pos = lerp3([behind[0], peekY, behind[2]], showP, ease(jl));
    pos = [pos[0], pos[1] + 1.5 * Math.sin(jl * Math.PI), pos[2]];
    const land = f - r.rv - 12;
    const sq = land >= 0 ? Math.exp(-land / 4) * Math.cos(land * 0.9) * 0.14 : 0;
    let s: [number, number, number] = [1 + sq, 1 - sq, 1 + sq];
    let open = 0;
    const al = f - r.ag;
    if (r.ag >= 0 && al >= 0 && al < sec(it.sound)) open = it.sound.amp[al] ?? 0;
    const sd = f - r.sAt;
    void sd;
    let joy = 0;
    if (f >= r.rv + 12 && f < r.ex) {
      const big = f >= r.cAt && f < r.kAt;
      pos = [pos[0], pos[1] + (big ? 0.16 : 0.08) * onBeat, pos[2]];
      const q = (big ? 0.06 : 0.03) * Math.exp(-phase * 7);
      s = [s[0] * (1 + q), s[1] * (1 - q), s[2] * (1 + q)];
    }
    for (const [at, h] of [[r.nAt, 0.25], [r.kAt, 0.25], [r.cheer, 0.55]] as [number, number][]) {
      const l = f - at;
      if (l >= 0 && l < 12) pos = [pos[0], pos[1] + h * Math.sin((l / 12) * Math.PI), pos[2]];
    }
    if (f >= r.cheer) joy = 1;
    let look: [number, number] = [0, 0];
    if (f >= r.nAt && f < r.cAt) look = [-0.6, 0.1]; // se uită la Blup, care îi spune numele
    // la final de rundă: se alătură lui Blup (merge în spatele lui)
    if (f >= r.ex) {
      const u = ease(clamp01((f - r.ex) / (r.end - r.ex)));
      const fp = followerPos(0, bX);
      const pp = lerp3(showP, fp, u);
      pos = [pp[0], 0.8 * Math.sin(u * Math.PI), pp[2]];
      return { ...base, pos, rot: lerp(-0.25, 0.35, u), joy: 0.5, look: [-0.5, 0], open: 0 };
    }
    return { ...base, pos, s, open, joy, look };
  };

  // —— Blup: ce face și ce față are ——
  type BState = { face: Face3D; wave: number; cheer: number };
  const blupAt = (g: number): BState => {
    if (g >= back) return { face: "happy", wave: 1, cheer: 0 };
    if (g >= outro) return { face: g - outro < 10 ? "wow" : "happy", wave: 0, cheer: 1 };
    const Rg = rs[Math.max(0, rs.findIndex((r) => g < r.end))];
    if (Rg === rs[0] && g < Rg.sAt) return { face: "happy", wave: 1, cheer: 0 };
    if (g < Rg.sAt) return { face: "smile", wave: 0, cheer: 0 };
    if (g < Rg.aAt) return { face: "curious", wave: 0, cheer: 0 };
    if (g < Rg.rv) return { face: "curious", wave: 0, cheer: 0 };
    if (g < Rg.rv + 9) return { face: "wow", wave: 0, cheer: 1 };
    if (g < Rg.cAt) return { face: "happy", wave: 0, cheer: 0 };
    if (g < Rg.pause) return { face: "happy", wave: 1, cheer: 0 };
    if (g < Rg.kAt) return { face: "curious", wave: 0, cheer: 0 };
    if (g < Rg.ex) return { face: "happy", wave: 0, cheer: g >= Rg.cheer ? 1 : 0 };
    return { face: "smile", wave: 0, cheer: 0 };
  };
  const st = blupAt(f);
  const voices: [number, SpeechTrack][] = [[hookAt, p.lines.hook], [listenAt, p.lines.listen]];
  rs.forEach((r, i) => {
    voices.push([r.aAt, p.lines.ask], [r.nAt, p.items[i].name], [r.cAt, r.cue], [r.kAt, p.items[i].name]);
  });
  voices.push([outroAt, p.lines.outro]);
  const talking = [...voices].sort((a, b) => b[0] - a[0]).find(([s0, tr]) => f >= s0 && f < s0 + tr.duration * fps);
  const talk = talking ? Math.min(1, (talking[1].amp[f - talking[0]] ?? 0) * 1.3) : null;
  let hopU = 0;
  if (walking) hopU = (walkPhase * 4) % 1;
  else if (!inOutro) {
    const cl = f - R.cheer;
    if (cl >= 0 && cl < 26) hopU = (cl % 13) / 13;
    const rl = f - R.rv;
    if (rl >= 0 && rl < 12) hopU = rl / 12;
  } else if (!hiding) hopU = f - outro < 14 ? (f - outro) / 14 : phase;
  else hopU = phase * 0.6 * (1 - smooth((f - back) / 14));
  // Blup se uită: la copil când îi vorbește, la tufiș când ascultă, la animal când îl numește
  let look: [number, number] = [0.05, 0.02];
  let yaw = 0.18;
  if (!inOutro && !walking) {
    if (f >= R.sAt - 8 && f < R.aAt) {
      look = [0.7, 0.15];
      yaw = 0.55;
    } else if (f >= R.rv && f < R.nAt + 10) {
      look = [0.6, 0.05];
      yaw = 0.45;
    }
  }
  if (walking) {
    look = [0.6, 0];
    yaw = 0.9;
  }
  const bState = { ...st };
  const outroK = inOutro ? smooth((f - outro) / 14) * (1 - smooth((f - back) / 12)) : 0;
  const blupPos: V3 = [inOutro ? lerp(bX, bushX(n) - 0.6, outroK) : bX, 0, lerp(BLUP_Z, 0.9, outroK)];

  // —— DOF: ținta e ce contează în cadru ——
  const focus: V3 = [cam.at[0], 0.9, lerp(cam.at[2], 0.3, 0.5)];

  // —— textul: titlul doar la început și la final; cuvântul când Blup numește animalul ——
  const headerK = f < listenAt ? 1 - clamp01((f - (listenAt - 8)) / 8) : hiding ? clamp01((f - (loopAt - 14)) / 10) : 0;
  const byeK = inOutro ? clamp01((f - outro) / 10) * (1 - clamp01((f - back) / 10)) : 0;
  const bubbleIn = !inOutro ? sp(f - (R.sAt - 2), fps, 9, 230, 0.5) * (1 - clamp01((f - (R.aAt - 1)) / 5)) : 0;
  const amp = !inOutro ? it.sound.amp[f - R.sAt] ?? 0 : 0;
  const soundLen = Array.from(it.soundText).length;
  const soundSize = Math.min(78, Math.floor(600 / (Math.min(soundLen, 12) * 0.62)));
  const qIn = !inOutro ? (ri === 0 && f < R.sAt ? sp(f + 20, fps, 9, 200, 0.5) * (1 - clamp01((f - (R.sAt - 6)) / 6)) : sp(f - R.aAt, fps, 9, 220, 0.5) * (1 - clamp01((f - (R.rv - 2)) / 4))) : 0;

  // —— muzica: jos sub voce, sub sunete și în pauzele pentru copil ——
  const quiet: [number, number][] = voices.map(([s0, tr]) => [s0, s0 + tr.duration * fps] as [number, number]);
  rs.forEach((r, i) => quiet.push([r.sAt, r.sAt + p.items[i].sound.duration * fps], [r.susp, r.rv], [r.pause, r.kAt]));
  rs.forEach((r, i) => (r.ag >= 0 ? quiet.push([r.ag, r.ag + p.items[i].sound.duration * fps]) : null));
  const duck = (g: number) => {
    let d = 99;
    for (const [a, b] of quiet) {
      if (g >= a - 2 && g <= b + 2) return MUSIC_UNDER;
      d = Math.min(d, g < a ? a - g : g - b);
    }
    const endK = interpolate(g, [total - 14, total - 2], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return MUSIC_UNDER + (MUSIC_BED - MUSIC_UNDER) * clamp01((d - 2) / 8) * endK;
  };

  const scatter = useMemo(() => makeScatter(L, Array.from({ length: n }, (_, k) => bushX(k))), [L, n]);
  const camX = cam.pos[0];

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={width} height={height} dpr={DPR} shadows camera={{ position: cam.pos, fov: 38, near: 0.1, far: 220 }} gl={{ antialias: false, toneMapping: THREE.NoToneMapping }}>
        <Rig pos={cam.pos} at={cam.at} />
        <Meadow L={L} scatter={scatter} camX={camX} t={t} total={total} />
        {/* tufișurile jocului (tufișul n e copia primului, la capătul ocolului) */}
        {Array.from({ length: n + 1 }, (_, k) => (
          <Bush key={`hb${k}`} x={bushX(k)} z={BUSH_Z} s={BUSH_S} seed={3 + (k % n)} shake={shakeOf(k)} t={t} />
        ))}
        {/* Blup */}
        <group position={blupPos} rotation={[0, yaw * (1 - outroK) + 0.06 * Math.sin(t * 0.9), 0]} scale={BLUP_S}>
          <ContactShadow r={1.3} k={1 - 0.6 * Math.sin(Math.min(1, hopU) * Math.PI)} />
          <BlupMesh t={t} face={bState.face} hop={hopU} wave={bState.wave} cheer={bState.cheer} talk={talk} look={look} />
        </group>
        {/* animalele */}
        {slugs.map((slug, j) => {
          const A = slug in ANIMALS_3D ? ANIMALS_3D[slug] : undefined;
          const a = A ? animalPose(j) : null;
          if (!A || !a || !a.vis) return null;
          return (
            <group key={j} position={a.pos} rotation={[0, a.rot, 0]} scale={[ANIMAL_S * a.s[0], ANIMAL_S * a.s[1], ANIMAL_S * a.s[2]]}>
              {a.pos[1] > -0.05 ? <ContactShadow r={0.85} k={clamp01(1 - a.pos[1] * 0.8)} /> : null}
              <A t={t + j * 1.3} open={a.open} look={a.look} joy={a.joy} />
            </group>
          );
        })}
        <Post width={width} height={height} focus={focus} range={2.4} bokeh={4.2} grain={0.08} vignette={0.36} />
      </ThreeCanvas>

      {/* titlul (doar la început și la final) */}
      {headerK > 0.01 ? (
        <div style={{ position: "absolute", top: 230, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: headerK, transform: `translateY(${(1 - headerK) * -20}px)` }}>
          <div style={{ position: "relative", padding: "6px 30px 2px", borderRadius: 999, background: "rgba(255,255,255,0.9)", boxShadow: "0 10px 24px rgba(60,30,20,0.22)", fontFamily: BALOO, fontWeight: 800, fontSize: 42, lineHeight: 1.25, color: INK, letterSpacing: 1 }}>
            {p.text.header}
            {p.text.badge ? (
              <div style={{ position: "absolute", right: -74, top: -20, width: 86, height: 86, borderRadius: "50%", background: "radial-gradient(circle at 35% 30%, #FFF3A6, #FFD93B 55%, #F2B705)", border: "5px solid #FFFFFF", boxShadow: "0 6px 14px rgba(60,30,20,0.25)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", transform: "rotate(10deg)", color: INK }}>
                <span style={{ fontSize: 18, lineHeight: 1 }}>EP</span>
                <span style={{ fontSize: p.text.badge.length > 2 ? 30 : 38, lineHeight: 0.92 }}>{p.text.badge}</span>
              </div>
            ) : null}
          </div>
        </div>
      ) : null}
      {byeK > 0.01 ? (
        <div style={{ position: "absolute", top: 230, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: byeK, transform: `scale(${(0.85 + 0.15 * byeK).toFixed(4)})` }}>
          <div style={{ padding: "6px 34px 2px", borderRadius: 999, background: "rgba(255,255,255,0.92)", boxShadow: "0 10px 24px rgba(60,30,20,0.22)", fontFamily: BALOO, fontWeight: 800, fontSize: 46, lineHeight: 1.25, color: INK, letterSpacing: 1 }}>
            {p.text.outro}
          </div>
        </div>
      ) : null}
      {/* bula cu sunetul, din tufiș */}
      {bubbleIn > 0.01 ? (
        <div style={{ position: "absolute", left: 470, top: 520, width: 520, display: "flex", justifyContent: "center", transform: `scale(${(bubbleIn * (1 + 0.08 * amp)).toFixed(4)}) rotate(${(4 * Math.sin(f * 0.6) * amp).toFixed(2)}deg)`, transformOrigin: "30% 100%" }}>
          <div style={{ position: "relative", padding: "14px 36px 8px", borderRadius: 60, background: "#FFFFFF", boxShadow: "0 14px 30px rgba(60,30,20,0.25)", fontFamily: BALOO, fontWeight: 800, fontSize: soundSize, lineHeight: 1.12, color: INK, textAlign: "center", maxWidth: 480 }}>
            {it.soundText}
            <svg viewBox="0 0 60 50" style={{ position: "absolute", left: 60, bottom: -40, width: 60, height: 50 }}>
              <path d="M 6 0 L 46 0 L 30 48 Z" fill="#FFFFFF" />
            </svg>
          </div>
        </div>
      ) : null}
      {qIn > 0.01 ? (
        <div style={{ position: "absolute", left: 560, top: 330 - 18 * Math.abs(Math.sin(phase * Math.PI)), width: 220, display: "flex", justifyContent: "center", transform: `scale(${qIn.toFixed(4)}) rotate(${(8 * Math.sin(fv * 0.15)).toFixed(2)}deg)` }}>
          <span style={{ fontFamily: BALOO, fontWeight: 800, fontSize: 190, lineHeight: 1, color: "#FFFFFF", WebkitTextStroke: `26px ${INK}`, paintOrder: "stroke fill", textShadow: "0 16px 24px rgba(60,30,20,0.3)" }}>?</span>
        </div>
      ) : null}
      {!inOutro ? (
        <BigWord key={ri} text={it.word} at={R.nAt - 2} out={R.ex + 6} pulses={[R.nAt, R.kAt]} y={420} size={Math.min(124, wordSize(it.word))} shift={ri * 3} hiFrom={R.pause} hiTo={R.kAt} />
      ) : null}
      {rs.map((r, i) => (
        <React.Fragment key={i}>
          <Sparkles at={r.rv + 12} x={640} y={1150} color={p.items[i].color} seed={i + 3} n={24} life={30} />
          <Sparkles at={r.cheer} x={540} y={1050} color={p.items[i].color} seed={i + 11} n={30} life={36} />
        </React.Fragment>
      ))}
      <Confetti at={outro + 3} seed={13} until={back + 12} />

      {/* sunetul (ca la varianta desenată) */}
      <Audio src={staticFile(p.music.src)} volume={duck} />
      {rs.map((r, i) => (
        <React.Fragment key={i}>
          {i > 0 ? <Sequence from={r.r0} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.3} /></Sequence> : null}
          <Sequence from={r.aAt} layout="none"><Audio src={staticFile("kids/sfx2/question_001.wav")} volume={0.32} /></Sequence>
          {[0, 1, 2].map((k) => (
            <Sequence key={k} from={r.susp + Math.round((P1 * k) / 3)} layout="none"><Audio src={staticFile("kids/sfx2/tick_002.wav")} volume={0.4} /></Sequence>
          ))}
          <Sequence from={r.rv} layout="none"><Audio src={staticFile("sfx/pop.wav")} volume={0.5} /></Sequence>
          <Sequence from={r.rv + 1} layout="none"><Audio src={staticFile("kids/sfx2/confirmation_004.wav")} volume={0.5} /></Sequence>
          <Sequence from={r.rv + 3} layout="none"><Audio src={staticFile("sfx/sparkle.wav")} volume={0.3} /></Sequence>
          <Sequence from={r.cheer} layout="none"><Audio src={staticFile("kids/sfx2/confirmation_002.wav")} volume={0.45} /></Sequence>
          <Sequence from={r.cheer + 2} layout="none"><Audio src={staticFile("kids/sfx2/glass_002.wav")} volume={0.35} /></Sequence>
          <Sequence from={r.ex} layout="none"><Audio src={staticFile("kids/sfx2/spring_03.wav")} volume={0.3} /></Sequence>
          <Sequence from={r.sAt} layout="none"><Audio src={staticFile(p.items[i].sound.audio)} /></Sequence>
          {r.ag >= 0 ? <Sequence from={r.ag} layout="none"><Audio src={staticFile(p.items[i].sound.audio)} /></Sequence> : null}
          <Sequence from={r.rv} layout="none"><Audio src={staticFile("kids/rustle.wav")} volume={0.42} /></Sequence>
        </React.Fragment>
      ))}
      <Sequence from={0} layout="none"><Audio src={staticFile("kids/rustle.wav")} volume={0.5} /></Sequence>
      {p.items.map((_, j) => {
        const hs = hideAt(j);
        return (
          <React.Fragment key={`hd${j}`}>
            <Sequence from={hs} layout="none"><Audio src={staticFile("kids/sfx2/spring_03.wav")} volume={0.3} /></Sequence>
            <Sequence from={hs + HIDE_JUMP} layout="none"><Audio src={staticFile("kids/rustle.wav")} volume={0.45} /></Sequence>
            <Sequence from={hs + HIDE_JUMP} layout="none"><Audio src={staticFile("kids/sfx2/plop_01.wav")} volume={0.3} /></Sequence>
          </React.Fragment>
        );
      })}
      <Sequence from={total - 20} layout="none"><Audio src={staticFile("kids/sfx2/question_003.wav")} volume={0.3} /></Sequence>
      <Sequence from={outro} layout="none"><Audio src={staticFile("sfx/whoosh.wav")} volume={0.3} /></Sequence>
      <Sequence from={outro + 2} layout="none"><Audio src={staticFile("kids/sfx2/confirmation_002.wav")} volume={0.5} /></Sequence>
      <Sequence from={outro + 3} layout="none"><Audio src={staticFile("kids/confetti.wav")} volume={0.38} /></Sequence>
      <Sequence from={outro + 10} layout="none"><Audio src={staticFile("kids/sfx2/bell_02.wav")} volume={0.3} /></Sequence>
      {voices.map(([s0, tr], i) => (
        <Sequence key={`v${i}`} from={s0} layout="none"><Audio src={staticFile(tr.audio)} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
