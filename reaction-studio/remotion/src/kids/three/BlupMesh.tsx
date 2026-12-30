import React, { useMemo } from "react";
import * as THREE from "three";

// Blup în 3D: o picătură de jeleu roz (fundul turtit și lat, creștetul rotund), lucioasă ca o bomboană gumată, cu
// ochii mari, sprâncenele și gura așezate exact pe suprafață (după silueta de mai jos). Totul e geometrie simplă
// generată în cod, fără modele descărcate.

export const PINK = "#FF4F8B";
const INK = "#3A0A1E";
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));

const PROFILE: [number, number][] = [
  [0, 0], [0.55, 0.0], [0.86, 0.04], [1.01, 0.15], [1.07, 0.34], [1.05, 0.57], [0.97, 0.86], [0.83, 1.15], [0.62, 1.44], [0.34, 1.65], [0.0001, 1.72],
];
const CURVE = new THREE.SplineCurve(PROFILE.map(([r, y]) => new THREE.Vector2(r, y)));
const PTS = CURVE.getPoints(240);
export const BODY_H = 1.72;

const rAt = (y: number) => {
  for (let i = 1; i < PTS.length; i++) {
    const a = PTS[i - 1];
    const b = PTS[i];
    if (y <= b.y && b.y > a.y) return a.x + ((b.x - a.x) * (y - a.y)) / (b.y - a.y);
  }
  return 0.0001;
};

type Frame = { position: [number, number, number]; rotation: [number, number, number, "YXZ"] };
// un punct pe suprafața corpului, la lățimea x și înălțimea y, împins în afară cu `out`; axa +Z locală e normala
const onBody = (x: number, y: number, out = 0): Frame => {
  const r = rAt(y);
  const phi = Math.asin(clamp(x / r, -0.95, 0.95));
  const slope = (rAt(y + 0.01) - rAt(y - 0.01)) / 0.02;
  const alpha = Math.atan(-slope);
  const n = [Math.sin(phi) * Math.cos(alpha), Math.sin(alpha), Math.cos(phi) * Math.cos(alpha)];
  const p = [r * Math.sin(phi), y, r * Math.cos(phi)];
  return { position: [p[0] + n[0] * out, p[1] + n[1] * out, p[2] + n[2] * out], rotation: [-alpha, phi, 0, "YXZ"] };
};

export type Face3D = "happy" | "wow" | "smile" | "curious";

// ochiul: un glob alb, iar pupila e o calotă pe glob (se rotește pe glob când se uită în altă parte, ca la
// personajele 3D de film); luminițele stau pe loc
const Eye: React.FC<{ x: number; look: [number, number]; blink: number }> = ({ x, look, blink }) => {
  const fr = onBody(x, 1.1, -0.075);
  const R = 0.215;
  return (
    <group {...fr}>
      <group scale={[1, Math.max(0.06, 1 - blink), 1]}>
        <mesh castShadow>
          <sphereGeometry args={[R, 48, 32]} />
          <meshPhysicalMaterial color="#FFFFFF" roughness={0.12} clearcoat={1} clearcoatRoughness={0.04} />
        </mesh>
        <group rotation={[-look[1] * 0.6, look[0] * 0.6, 0]}>
          <mesh rotation={[Math.PI / 2, 0, 0]}>
            <sphereGeometry args={[R * 1.012, 48, 16, 0, Math.PI * 2, 0, 0.66]} />
            <meshPhysicalMaterial color="#2A0A1D" roughness={0.06} clearcoat={1} clearcoatRoughness={0.02} />
          </mesh>
          <mesh rotation={[Math.PI / 2, 0, 0]}>
            <sphereGeometry args={[R * 1.016, 48, 8, 0, Math.PI * 2, 0, 0.3]} />
            <meshPhysicalMaterial color="#120308" roughness={0.05} clearcoat={1} />
          </mesh>
        </group>
        <mesh position={[0.07, 0.085, R * 0.93]}>
          <sphereGeometry args={[0.048, 16, 12]} />
          <meshBasicMaterial color="#FFFFFF" />
        </mesh>
        <mesh position={[-0.05, -0.06, R * 0.96]}>
          <sphereGeometry args={[0.02, 12, 8]} />
          <meshBasicMaterial color="#FFFFFF" />
        </mesh>
      </group>
    </group>
  );
};

const Brow: React.FC<{ x: number; lift: number; tilt: number }> = ({ x, lift, tilt }) => {
  const fr = onBody(x, 1.36 + lift, 0.018);
  const arc = 1.05;
  return (
    <group {...fr}>
      <group rotation={[0, 0, tilt * Math.sign(x)]}>
        <mesh position={[0, -0.15, 0]} rotation={[0, 0, Math.PI / 2 - arc / 2]}>
          <torusGeometry args={[0.19, 0.045, 12, 32, arc]} />
          <meshStandardMaterial color={INK} roughness={0.45} />
        </mesh>
      </group>
    </group>
  );
};

const Mouth: React.FC<{ face: Face3D; open: number }> = ({ face, open }) => {
  const fr = onBody(0, 0.8, 0.006);
  const o = clamp(open, 0, 1);
  if (face === "wow") {
    return (
      <group {...fr}>
        <mesh scale={[0.78, 1 + 0.25 * o, 1]}>
          <circleGeometry args={[0.1, 40]} />
          <meshStandardMaterial color="#5A0F2A" roughness={0.6} />
        </mesh>
        <mesh position={[0, -0.045, 0.002]} scale={[1, 0.55, 1]}>
          <circleGeometry args={[0.055, 32]} />
          <meshStandardMaterial color="#FF7A95" roughness={0.6} />
        </mesh>
      </group>
    );
  }
  // zâmbet deschis: jumătatea de jos a unui cerc, cu limba
  const h = face === "smile" ? 0.45 : 0.78 + 0.22 * o;
  return (
    <group {...fr}>
      <mesh scale={[1, h, 1]}>
        <circleGeometry args={[0.135, 48, Math.PI, Math.PI]} />
        <meshStandardMaterial color="#5A0F2A" roughness={0.6} />
      </mesh>
      <mesh position={[0, -0.095 * h, 0.002]} scale={[1, 0.5 * h, 1]}>
        <circleGeometry args={[0.075, 32]} />
        <meshStandardMaterial color="#FF7A95" roughness={0.6} />
      </mesh>
    </group>
  );
};

const Cheek: React.FC<{ x: number; c: string }> = ({ x, c }) => {
  const fr = onBody(x, 0.86, 0.004);
  return (
    <group {...fr}>
      <mesh scale={[1, 0.62, 1]}>
        <circleGeometry args={[0.12, 32]} />
        <meshBasicMaterial color={c} transparent opacity={0.6} depthWrite={false} />
      </mesh>
    </group>
  );
};

export type BlupPose = {
  t: number; // secunde, pentru clipit și respirat
  face?: Face3D;
  look?: [number, number];
  hop?: number; // 0..1, faza unui salt (0 = pe pământ)
  wave?: number; // 0..1, cât de tare face cu mâna
  talk?: number | null; // 0..1, amplitudinea vocii (gura); lipsă = zâmbet care „respiră”
  cheer?: number; // 0..1, ambele mâini sus
  color?: string; // lipsă = roz; „cel mic” e galben
  sheen?: string;
  cheek?: string;
};

export const BlupMesh: React.FC<BlupPose> = ({ t, face = "happy", look = [0.12, 0.04], hop = 0, wave = 0, talk = null, cheer = 0, color = PINK, sheen = "#FFC2D6", cheek = "#FF9CC0" }) => {
  const geo = useMemo(() => new THREE.LatheGeometry(PTS, 128), []);
  const mat = useMemo(
    () =>
      new THREE.MeshPhysicalMaterial({
        color,
        roughness: 0.22,
        metalness: 0,
        clearcoat: 1,
        clearcoatRoughness: 0.05,
        // fără transmission: dublează timpul de randare (încă o trecere a scenei) și pe corpul opac nu se vedea
        sheen: 0.5,
        sheenColor: new THREE.Color(sheen),
        sheenRoughness: 0.35,
      }),
    [color, sheen],
  );
  // respiră și se turtește la aterizare (jeleul): squash & stretch care păstrează volumul
  const air = Math.sin(clamp(hop, 0, 1) * Math.PI);
  const land = hop > 0.85 ? Math.sin(((hop - 0.85) / 0.15) * Math.PI) : 0;
  const sy = (1 + 0.022 * Math.sin(t * 2.4)) * (1 + 0.12 * air - 0.16 * land);
  const sxz = 1 / Math.sqrt(sy);
  const y = 0.9 * air * air;
  const blink = (() => {
    const c = (t + 0.7) % 3.4;
    return c > 3.2 ? Math.sin(((c - 3.2) / 0.2) * Math.PI) : 0;
  })();
  const browLift = face === "wow" ? 0.06 : face === "curious" ? 0.03 : 0;
  const browTilt = face === "curious" ? 0.18 : face === "wow" ? -0.08 : 0;
  return (
    <group position={[0, y, 0]}>
      <group scale={[sxz, sy, sxz]}>
        <mesh geometry={geo} material={mat} castShadow receiveShadow />
        <Eye x={-0.3} look={look} blink={blink} />
        <Eye x={0.3} look={look} blink={blink} />
        <Brow x={-0.31} lift={browLift} tilt={browTilt} />
        <Brow x={0.31} lift={browLift} tilt={browTilt} />
        <Cheek x={-0.56} c={cheek} />
        <Cheek x={0.56} c={cheek} />
        <Mouth face={talk != null && face === "smile" ? "happy" : face} open={talk != null ? talk : 0.5 + 0.5 * Math.sin(t * 6)} />
        {/* brațele: două mânuțe rotunde, ieșite din lateral; dreapta face cu mâna */}
        {[-1, 1].map((s) => {
          const w = s > 0 ? wave : 0;
          // unghiul față de „atârnă în jos”: 0.9 = puțin depărtat de corp; la salut urcă sus și flutură; la bucurie
          // ambele mâini sus
          const a = 0.9 + w * (1.45 + 0.32 * Math.sin(t * 12)) + cheer * (1.6 + 0.2 * Math.sin(t * 14 + s));
          return (
            <group key={s} position={[s * 0.86, 0.64, 0.36]} rotation={[0, 0, s * a]}>
              <mesh position={[0, -0.17, 0]} castShadow material={mat}>
                <capsuleGeometry args={[0.135, 0.12, 10, 20]} />
              </mesh>
            </group>
          );
        })}
      </group>
    </group>
  );
};

// umbra moale de contact de sub personaj (ca la randările de studio): un disc cu gradient, pus pe pământ
let _shadowTex: THREE.Texture | null = null;
const shadowTex = () => {
  if (_shadowTex) return _shadowTex;
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const g = c.getContext("2d")!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, "rgba(40,20,30,0.55)");
  gr.addColorStop(0.5, "rgba(40,20,30,0.25)");
  gr.addColorStop(1, "rgba(40,20,30,0)");
  g.fillStyle = gr;
  g.fillRect(0, 0, 128, 128);
  _shadowTex = new THREE.CanvasTexture(c);
  return _shadowTex;
};

export const ContactShadow: React.FC<{ x?: number; z?: number; r?: number; k?: number }> = ({ x = 0, z = 0, r = 1.25, k = 1 }) => (
  <mesh position={[x, 0.004, z]} rotation={[-Math.PI / 2, 0, 0]} scale={[r * (1 + 0.4 * (1 - k)), r * (1 + 0.4 * (1 - k)), 1]} renderOrder={1}>
    <planeGeometry args={[2, 2]} />
    <meshBasicMaterial map={shadowTex()} transparent opacity={k} depthWrite={false} />
  </mesh>
);
