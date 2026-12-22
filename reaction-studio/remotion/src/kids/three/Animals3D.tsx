import React, { useMemo } from "react";
import * as THREE from "three";
import { Ball, Blush, OpenMouth, Pill, Toy, ToyEye, blinkAt } from "./toy";

// Prietenii lui Blup ca figurine 3D (jucării de vinil, generate în cod): cap mare, ochi mari și lucioși, corp mic și
// rotund, picioare scurte. Fiecare stă cu picioarele pe sol (y = 0) și privește spre +Z. Sunt desene generice, nu
// personaje cunoscute.

export type AnimalPose = {
  t: number; // secunde
  open?: number; // gura (0..1), când își face sunetul
  look?: [number, number];
  joy?: number; // 0..1: dă din coadă, bate din aripi, sare de bucurie
};

type V3 = [number, number, number];

// ———————————————————— cățelul ————————————————————
const TAN = "#D9A066";
const TAN_D = "#B97B46";
const CREAM = "#FCEBD2";
const BROWN = "#6E4125";

export const Dog3D: React.FC<AnimalPose> = ({ t, open = 0, look = [0, 0], joy = 0 }) => {
  const blink = blinkAt(t, 1.9, 3.9);
  const wag = Math.sin(t * (10 + 8 * joy)) * (0.35 + 0.4 * joy);
  const ear = 0.06 * Math.sin(t * 3.1) + 0.22 * open;
  return (
    <group>
      <Ball p={[0, 0.5, -0.1]} s={[0.42, 0.4, 0.47]} c={TAN} />
      <Ball p={[0, 0.5, 0.14]} s={[0.27, 0.27, 0.19]} c={CREAM} />
      {(
        [
          [-0.2, 0.15, 0.12, CREAM], [0.2, 0.15, 0.12, CREAM], [-0.22, 0.15, -0.32, TAN], [0.22, 0.15, -0.32, TAN],
        ] as [number, number, number, string][]
      ).map(([x, y, z, c], i) => (
        <Pill key={i} p={[x, y, z]} c={c} rad={0.11} len={0.1} />
      ))}
      <group position={[0, 0.6, -0.56]} rotation={[-0.9, wag, 0]}>
        <Pill p={[0, 0.14, 0]} c={TAN_D} rad={0.06} len={0.18} />
      </group>
      <mesh position={[0, 0.8, 0.0]} rotation={[Math.PI / 2 - 0.25, 0, 0]}>
        <torusGeometry args={[0.27, 0.045, 12, 40]} />
        <meshPhysicalMaterial color="#E23B4A" roughness={0.3} clearcoat={0.8} />
      </mesh>
      <mesh position={[0, 0.7, 0.29]}>
        <sphereGeometry args={[0.055, 16, 12]} />
        <meshPhysicalMaterial color="#F7C948" roughness={0.2} metalness={0.6} clearcoat={1} />
      </mesh>
      <group position={[0, 1.18, 0.05]} rotation={[-0.1 * open, 0, 0.08 * Math.sin(t * 1.3)]}>
        <Ball s={[0.56, 0.5, 0.52]} c={TAN} seg={48} />
        <Ball p={[0.2, 0.13, 0.34]} s={[0.2, 0.2, 0.1]} c={TAN_D} />
        <Ball p={[0, -0.14, 0.38]} s={[0.28, 0.2, 0.22]} c={CREAM} />
        <mesh position={[0, -0.04, 0.6]} scale={[1.3, 0.9, 1]}>
          <sphereGeometry args={[0.07, 20, 16]} />
          <meshPhysicalMaterial color="#2A1408" roughness={0.15} clearcoat={1} clearcoatRoughness={0.05} />
        </mesh>
        <OpenMouth p={[0, -0.25, 0.55]} w={0.085} open={open} />
        <ToyEye p={[-0.19, 0.08, 0.44]} r={[0, -0.25, 0]} rad={0.12} look={look} blink={blink} />
        <ToyEye p={[0.19, 0.08, 0.44]} r={[0, 0.25, 0]} rad={0.12} look={look} blink={blink} />
        <Blush p={[-0.32, -0.1, 0.4]} r={[0, -0.6, 0]} rad={0.07} />
        <Blush p={[0.32, -0.1, 0.4]} r={[0, 0.6, 0]} rad={0.07} />
        {[-1, 1].map((s) => (
          <group key={s} position={[s * 0.5, 0.22, 0]} rotation={[0, 0, s * (0.42 + ear)]}>
            <Ball p={[s * 0.04, -0.25, 0]} s={[0.13, 0.28, 0.08]} c={BROWN} rough={0.55} />
          </group>
        ))}
      </group>
    </group>
  );
};

// ———————————————————— găina ————————————————————
const WHITE = "#FFFDF6";
const RED = "#E8434F";
const BEAK = "#FFB21F";

export const Chicken3D: React.FC<AnimalPose> = ({ t, open = 0, look = [0, 0], joy = 0 }) => {
  const blink = blinkAt(t, 0.6, 3.3);
  const flap = (0.12 + 0.7 * joy) * Math.max(0, Math.sin(t * 16));
  const bob = 0.04 * Math.sin(t * 5) * (0.4 + joy) + 0.08 * open;
  return (
    <group>
      {/* picioarele subțiri și degetele */}
      {[-1, 1].map((s) => (
        <group key={s} position={[s * 0.15, 0, 0.05]}>
          <Pill p={[0, 0.16, 0]} c={BEAK} rad={0.035} len={0.2} />
          {[-0.45, 0, 0.45].map((a, i) => (
            <Pill key={i} p={[Math.sin(a) * 0.07, 0.025, Math.cos(a) * 0.07]} r={[Math.PI / 2, a, 0]} c={BEAK} rad={0.025} len={0.08} />
          ))}
        </group>
      ))}
      <group position={[0, bob * 0.3, 0]}>
        <Ball p={[0, 0.64, -0.05]} s={[0.56, 0.55, 0.6]} c={WHITE} seg={48} />
        {/* coada: trei pene în sus */}
        {[-0.13, 0, 0.13].map((x, i) => (
          <Pill key={i} p={[x, 0.98, -0.5]} r={[-0.55, 0, x * 2]} c={WHITE} rad={0.09} len={0.2} />
        ))}
        {/* aripile */}
        {[-1, 1].map((s) => (
          <group key={s} position={[s * 0.5, 0.78, -0.02]} rotation={[0, 0, s * (0.12 + flap)]}>
            <Ball p={[s * 0.04, -0.14, 0]} s={[0.11, 0.26, 0.34]} c="#FFF6E6" />
          </group>
        ))}
        {/* capul */}
        <group position={[0, 1.2 + bob, 0.16]} rotation={[-0.15 * open, 0, 0.06 * Math.sin(t * 1.7)]}>
          <Ball s={0.36} c={WHITE} seg={40} />
          <Ball p={[0, 0.41, 0.1]} s={0.1} c={RED} />
          <Ball p={[0, 0.45, -0.04]} s={0.115} c={RED} />
          <Ball p={[0, 0.39, -0.17]} s={0.09} c={RED} />
          {/* ciocul: sus și jos, se deschide */}
          <mesh position={[0, 0.0, 0.42]} rotation={[Math.PI / 2 - 0.1, 0, 0]} castShadow>
            <coneGeometry args={[0.11, 0.24, 24]} />
            <Toy color={BEAK} rough={0.35} />
          </mesh>
          <group position={[0, -0.06, 0.36]} rotation={[0.45 * open, 0, 0]}>
            <mesh position={[0, -0.01, 0.07]} rotation={[Math.PI / 2 + 0.25, 0, 0]} scale={[0.8, 1, 0.6]}>
              <coneGeometry args={[0.09, 0.17, 20]} />
              <Toy color="#F29A12" rough={0.35} />
            </mesh>
          </group>
          <Ball p={[0, -0.16, 0.3]} s={[0.05, 0.08, 0.04]} c={RED} />
          <ToyEye p={[-0.15, 0.09, 0.26]} r={[0, -0.45, 0]} rad={0.1} look={look} blink={blink} />
          <ToyEye p={[0.15, 0.09, 0.26]} r={[0, 0.45, 0]} rad={0.1} look={look} blink={blink} />
          <Blush p={[-0.24, -0.07, 0.24]} r={[0, -0.8, 0]} rad={0.055} />
          <Blush p={[0.24, -0.07, 0.24]} r={[0, 0.8, 0]} rad={0.055} />
        </group>
      </group>
    </group>
  );
};

// ———————————————————— purcelușul ————————————————————
const PIG = "#FFA6BA";
const PIG_D = "#F2869F";

export const Pig3D: React.FC<AnimalPose> = ({ t, open = 0, look = [0, 0], joy = 0 }) => {
  const blink = blinkAt(t, 2.4, 3.7);
  const wig = Math.sin(t * 9) * (0.15 + 0.4 * joy);
  return (
    <group>
      {(
        [
          [-0.25, 0.14, 0.16], [0.25, 0.14, 0.16], [-0.25, 0.14, -0.4], [0.25, 0.14, -0.4],
        ] as V3[]
      ).map((p, i) => (
        <group key={i} position={p}>
          <Pill c={PIG} rad={0.12} len={0.1} />
          <Ball p={[0, -0.1, 0.01]} s={[0.1, 0.05, 0.1]} c={PIG_D} />
        </group>
      ))}
      <Ball p={[0, 0.58, -0.12]} s={[0.58, 0.5, 0.64]} c={PIG} seg={48} />
      {/* coada încolăcită */}
      <group position={[0, 0.72, -0.74]} rotation={[0, Math.PI / 2, wig]}>
        <mesh castShadow>
          <torusGeometry args={[0.07, 0.024, 10, 30, Math.PI * 1.6]} />
          <Toy color={PIG_D} />
        </mesh>
      </group>
      <group position={[0, 1.06, 0.2]} rotation={[-0.1 * open, 0, 0.07 * Math.sin(t * 1.5)]}>
        <Ball s={[0.5, 0.45, 0.47]} c={PIG} seg={48} />
        {/* urechile: triunghiuri moi, aplecate în față */}
        {[-1, 1].map((s) => (
          <mesh key={s} position={[s * 0.3, 0.4, 0.04]} rotation={[0.45, 0, s * -0.55]} castShadow>
            <coneGeometry args={[0.13, 0.27, 24]} />
            <Toy color={PIG_D} />
          </mesh>
        ))}
        {/* râtul */}
        <mesh position={[0, -0.08, 0.44]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <cylinderGeometry args={[0.17, 0.18, 0.15, 36]} />
          <Toy color={PIG_D} rough={0.4} />
        </mesh>
        {[-0.065, 0.065].map((x) => (
          <mesh key={x} position={[x, -0.08, 0.52]} scale={[0.75, 1.25, 0.4]}>
            <sphereGeometry args={[0.035, 14, 10]} />
            <meshStandardMaterial color="#9C4A60" roughness={0.6} />
          </mesh>
        ))}
        <OpenMouth p={[0, -0.27, 0.4]} r={[0.2, 0, 0]} w={0.08} open={open} />
        <ToyEye p={[-0.19, 0.13, 0.37]} r={[0, -0.3, 0]} rad={0.115} look={look} blink={blink} />
        <ToyEye p={[0.19, 0.13, 0.37]} r={[0, 0.3, 0]} rad={0.115} look={look} blink={blink} />
        <Blush p={[-0.32, -0.08, 0.32]} r={[0, -0.7, 0]} rad={0.07} color="#FF7F9C" />
        <Blush p={[0.32, -0.08, 0.32]} r={[0, 0.7, 0]} rad={0.07} color="#FF7F9C" />
      </group>
    </group>
  );
};

// ———————————————————— văcuța ————————————————————
const SPOT = "#2E2B36";
const MUZZLE = "#FFC3C7";

export const Cow3D: React.FC<AnimalPose> = ({ t, open = 0, look = [0, 0], joy = 0 }) => {
  const blink = blinkAt(t, 1.2, 4.1);
  const swish = Math.sin(t * 4) * (0.25 + 0.3 * joy);
  return (
    <group>
      {(
        [
          [-0.27, 0.15, 0.2], [0.27, 0.15, 0.2], [-0.27, 0.15, -0.42], [0.27, 0.15, -0.42],
        ] as V3[]
      ).map((p, i) => (
        <group key={i} position={p}>
          <Pill c="#FFFFFF" rad={0.125} len={0.12} />
          <Ball p={[0, -0.11, 0]} s={[0.115, 0.06, 0.115]} c={SPOT} />
        </group>
      ))}
      {/* corpul cu pete (calote negre ieșite puțin din corp) */}
      <group position={[0, 0.64, -0.12]} scale={[0.6, 0.53, 0.68]}>
        <Ball c="#FFFFFF" seg={48} />
        {(
          [
            [0.62, 0.45, -0.3, 0.42], [-0.7, 0.2, 0.25, 0.36], [0.1, 0.75, -0.62, 0.34], [-0.35, 0.55, -0.55, 0.3], [0.75, -0.1, 0.45, 0.28],
          ] as [number, number, number, number][]
        ).map(([x, y, z, r], i) => {
          const n = Math.hypot(x, y, z);
          const k = (1 - r * 0.55) / n;
          return <Ball key={i} p={[x * k, y * k, z * k]} s={r} c={SPOT} rough={0.5} />;
        })}
      </group>
      {/* coada cu smoc */}
      <group position={[0, 0.85, -0.78]} rotation={[0.35, 0, swish]}>
        <Pill p={[0, -0.18, 0]} c="#FFFFFF" rad={0.03} len={0.3} />
        <Ball p={[0, -0.4, 0]} s={[0.07, 0.1, 0.07]} c={SPOT} />
      </group>
      {/* zgarda cu clopoțel */}
      <mesh position={[0, 0.9, 0.18]} rotation={[Math.PI / 2 - 0.35, 0, 0]}>
        <torusGeometry args={[0.3, 0.04, 12, 40]} />
        <meshPhysicalMaterial color="#B5553A" roughness={0.4} clearcoat={0.5} />
      </mesh>
      <group position={[0, 0.74, 0.48]}>
        <mesh castShadow>
          <cylinderGeometry args={[0.06, 0.1, 0.14, 24]} />
          <meshPhysicalMaterial color="#F5C542" roughness={0.2} metalness={0.7} clearcoat={1} />
        </mesh>
        <mesh position={[0, -0.08, 0]}>
          <sphereGeometry args={[0.03, 12, 10]} />
          <meshPhysicalMaterial color="#C8962A" roughness={0.3} metalness={0.7} />
        </mesh>
      </group>
      <group position={[0, 1.22, 0.24]} rotation={[-0.1 * open, 0, 0.06 * Math.sin(t * 1.1)]}>
        <Ball s={[0.47, 0.44, 0.43]} c="#FFFFFF" seg={48} />
        <Ball p={[0.2, 0.18, 0.28]} s={[0.17, 0.15, 0.1]} c={SPOT} rough={0.5} />
        {/* botul roz, mare */}
        <Ball p={[0, -0.17, 0.33]} s={[0.36, 0.24, 0.22]} c={MUZZLE} seg={40} />
        {[-0.11, 0.11].map((x) => (
          <mesh key={x} position={[x, -0.13, 0.54]} scale={[0.8, 1.2, 0.4]}>
            <sphereGeometry args={[0.038, 14, 10]} />
            <meshStandardMaterial color="#B0606A" roughness={0.6} />
          </mesh>
        ))}
        <OpenMouth p={[0, -0.3, 0.48]} r={[0.25, 0, 0]} w={0.085} open={open} />
        <ToyEye p={[-0.18, 0.1, 0.36]} r={[0, -0.3, 0]} rad={0.105} look={look} blink={blink} />
        <ToyEye p={[0.18, 0.1, 0.36]} r={[0, 0.3, 0]} rad={0.105} look={look} blink={blink} />
        {/* coarnele mici */}
        {[-1, 1].map((s) => (
          <mesh key={`h${s}`} position={[s * 0.2, 0.42, 0.02]} rotation={[0, 0, s * -0.45]} castShadow>
            <coneGeometry args={[0.06, 0.17, 18]} />
            <Toy color="#F6E7C8" rough={0.4} />
          </mesh>
        ))}
        {/* urechile, întinse în lături */}
        {[-1, 1].map((s) => (
          <group key={`e${s}`} position={[s * 0.44, 0.2, 0.02]} rotation={[0, 0, s * (-0.25 + 0.15 * open)]}>
            <Ball p={[s * 0.1, 0, 0]} s={[0.17, 0.08, 0.1]} c="#FFFFFF" />
            <Ball p={[s * 0.1, 0, 0.04]} s={[0.12, 0.05, 0.06]} c={MUZZLE} />
          </group>
        ))}
      </group>
    </group>
  );
};


// ———————————————————— pisica ————————————————————
const ORANGE = "#F2A65A";
const ORANGE_D = "#D9813C";
const CAT_CREAM = "#FFF0DC";

const Tube: React.FC<{ pts: [number, number, number][]; rad: number; c: string }> = ({ pts, rad, c }) => {
  const curve = useMemo(() => new THREE.CatmullRomCurve3(pts.map((q) => new THREE.Vector3(...q))), [pts]);
  return (
    <mesh castShadow>
      <tubeGeometry args={[curve, 40, rad, 14, false]} />
      <Toy color={c} />
    </mesh>
  );
};

export const Cat3D: React.FC<AnimalPose> = ({ t, open = 0, look = [0, 0], joy = 0 }) => {
  const blink = blinkAt(t, 0.9, 3.5);
  const sw = Math.sin(t * (2.2 + 3 * joy)) * 0.18;
  const tail: [number, number, number][] = [
    [0.12, 0.2, -0.45], [0.38 + sw * 0.3, 0.25, -0.5], [0.5 + sw, 0.55, -0.42], [0.42 + sw * 1.4, 0.85, -0.38], [0.3 + sw * 1.6, 0.98, -0.3],
  ];
  return (
    <group>
      <Ball p={[0, 0.47, -0.08]} s={[0.4, 0.44, 0.42]} c={ORANGE} seg={40} />
      <Ball p={[0, 0.44, 0.16]} s={[0.25, 0.3, 0.16]} c={CAT_CREAM} />
      {[-1, 1].map((k) => (
        <Pill key={k} p={[k * 0.14, 0.15, 0.2]} c={CAT_CREAM} rad={0.095} len={0.12} />
      ))}
      {[-1, 1].map((k) => (
        <Ball key={`h${k}`} p={[k * 0.27, 0.16, -0.12]} s={[0.13, 0.12, 0.2]} c={ORANGE} />
      ))}
      <Tube pts={tail} rad={0.065} c={ORANGE} />
      <Ball p={tail[4]} s={0.07} c={ORANGE_D} />
      <group position={[0, 1.1, 0.06]} rotation={[-0.08 * open, 0, 0.1 * Math.sin(t * 1.2)]}>
        <Ball s={[0.5, 0.43, 0.45]} c={ORANGE} seg={48} />
        {/* dungile de pe frunte */}
        {[-0.11, 0, 0.11].map((x, i) => (
          <Ball key={i} p={[x, 0.33, 0.26]} r={[0.6, 0, -x * 2]} s={[0.025, 0.07, 0.03]} c={ORANGE_D} />
        ))}
        {/* urechile: triunghiuri, cu roz înăuntru */}
        {[-1, 1].map((k) => (
          <group key={k} position={[k * 0.28, 0.36, 0.0]} rotation={[0.1, 0, k * -0.38]}>
            <mesh castShadow>
              <coneGeometry args={[0.14, 0.27, 24]} />
              <Toy color={ORANGE} />
            </mesh>
            <mesh position={[0, -0.02, 0.06]} scale={[0.62, 0.7, 0.4]}>
              <coneGeometry args={[0.14, 0.27, 20]} />
              <Toy color="#FFB3C0" />
            </mesh>
          </group>
        ))}
        {/* botul: două perniţe, nasul roz, mustățile */}
        {[-1, 1].map((k) => (
          <Ball key={`m${k}`} p={[k * 0.075, -0.13, 0.38]} s={[0.095, 0.075, 0.075]} c={CAT_CREAM} />
        ))}
        <Ball p={[0, -0.07, 0.44]} s={[0.045, 0.032, 0.03]} c="#FF8FA3" rough={0.3} />
        {[-1, 1].map((k) =>
          [-0.12, 0, 0.12].map((a, i) => (
            <mesh key={`w${k}${i}`} position={[k * 0.25, -0.12 + a * 0.35, 0.36]} rotation={[0, 0, Math.PI / 2 + k * a]}>
              <cylinderGeometry args={[0.006, 0.006, 0.26, 6]} />
              <meshStandardMaterial color="#FFFFFF" roughness={0.5} />
            </mesh>
          )),
        )}
        <OpenMouth p={[0, -0.22, 0.4]} r={[0.2, 0, 0]} w={0.065} open={open} />
        <ToyEye p={[-0.18, 0.06, 0.35]} r={[0, -0.3, 0]} rad={0.12} look={look} blink={blink} color="#20301A" />
        <ToyEye p={[0.18, 0.06, 0.35]} r={[0, 0.3, 0]} rad={0.12} look={look} blink={blink} color="#20301A" />
        <Blush p={[-0.3, -0.1, 0.32]} r={[0, -0.7, 0]} rad={0.065} />
        <Blush p={[0.3, -0.1, 0.32]} r={[0, 0.7, 0]} rad={0.065} />
      </group>
    </group>
  );
};

// ———————————————————— rățușca ————————————————————
const DUCK = "#FFD64A";
const BILL = "#FF9A1F";

export const Duck3D: React.FC<AnimalPose> = ({ t, open = 0, look = [0, 0], joy = 0 }) => {
  const blink = blinkAt(t, 2.1, 3.4);
  const flap = (0.1 + 0.8 * joy) * Math.max(0, Math.sin(t * 15));
  const waddle = 0.05 * Math.sin(t * 4) * (0.5 + joy);
  return (
    <group rotation={[0, 0, waddle]}>
      {[-1, 1].map((k) => (
        <group key={k} position={[k * 0.15, 0, 0.08]}>
          <Pill p={[0, 0.12, 0]} c={BILL} rad={0.035} len={0.12} />
          <Ball p={[0, 0.025, 0.08]} s={[0.12, 0.03, 0.15]} c={BILL} />
        </group>
      ))}
      <Ball p={[0, 0.56, -0.05]} s={[0.5, 0.45, 0.58]} c={DUCK} seg={48} />
      <Pill p={[0, 0.78, -0.58]} r={[-0.9, 0, 0]} c={DUCK} rad={0.08} len={0.14} />
      {[-1, 1].map((k) => (
        <group key={`w${k}`} position={[k * 0.46, 0.66, -0.04]} rotation={[0, 0, k * (0.1 + flap)]}>
          <Ball p={[k * 0.03, -0.1, 0]} s={[0.1, 0.22, 0.3]} c="#FFC93A" />
        </group>
      ))}
      <group position={[0, 1.13, 0.14]} rotation={[-0.12 * open, 0, 0.07 * Math.sin(t * 1.6)]}>
        <Ball s={0.38} c={DUCK} seg={44} />
        <Ball p={[0.02, 0.38, -0.02]} r={[0, 0, -0.4]} s={[0.05, 0.1, 0.05]} c={DUCK} />
        <Ball p={[-0.05, 0.37, 0.02]} r={[0, 0, 0.5]} s={[0.04, 0.08, 0.04]} c={DUCK} />
        {/* ciocul lat: sus și jos */}
        <Ball p={[0, -0.04, 0.38]} s={[0.17, 0.055, 0.19]} c={BILL} rough={0.35} />
        <group position={[0, -0.09, 0.3]} rotation={[0.5 * open, 0, 0]}>
          <Ball p={[0, -0.01, 0.06]} s={[0.14, 0.04, 0.16]} c="#F08A12" rough={0.35} />
        </group>
        <ToyEye p={[-0.15, 0.1, 0.27]} r={[0, -0.45, 0]} rad={0.1} look={look} blink={blink} />
        <ToyEye p={[0.15, 0.1, 0.27]} r={[0, 0.45, 0]} rad={0.1} look={look} blink={blink} />
        <Blush p={[-0.25, -0.06, 0.24]} r={[0, -0.8, 0]} rad={0.055} />
        <Blush p={[0.25, -0.06, 0.24]} r={[0, 0.8, 0]} rad={0.055} />
      </group>
    </group>
  );
};

// ———————————————————— căluțul ————————————————————
const HORSE = "#B9733F";
const MANE = "#5A3422";
const SNOUT = "#F2D6B0";

export const Horse3D: React.FC<AnimalPose> = ({ t, open = 0, look = [0, 0], joy = 0 }) => {
  const blink = blinkAt(t, 1.4, 4.0);
  const swish = Math.sin(t * 3) * (0.25 + 0.3 * joy);
  const nod = 0.06 * Math.sin(t * 2.2) + 0.12 * open;
  return (
    <group>
      {(
        [
          [-0.23, 0.2, 0.2], [0.23, 0.2, 0.2], [-0.23, 0.2, -0.4], [0.23, 0.2, -0.4],
        ] as V3[]
      ).map((q, i) => (
        <group key={i} position={q}>
          <Pill c={HORSE} rad={0.115} len={0.18} />
          <Ball p={[0, -0.17, 0.01]} s={[0.115, 0.05, 0.12]} c="#4A2C1C" />
        </group>
      ))}
      <Ball p={[0, 0.66, -0.1]} s={[0.5, 0.43, 0.62]} c={HORSE} seg={48} />
      <Ball p={[0, 0.62, 0.2]} s={[0.3, 0.28, 0.2]} c={SNOUT} />
      <group position={[0, 0.85, -0.7]} rotation={[0.55, 0, swish]}>
        <Ball p={[0, -0.2, 0]} s={[0.1, 0.25, 0.1]} c={MANE} rough={0.6} />
      </group>
      {/* gâtul scurt și capul mare */}
      <Pill p={[0, 1.0, 0.26]} r={[0.4, 0, 0]} c={HORSE} rad={0.22} len={0.18} />
      <group position={[0, 1.38, 0.4]} rotation={[0.12 + nod, 0, 0.05 * Math.sin(t * 1.3)]}>
        <Ball s={[0.37, 0.39, 0.38]} c={HORSE} seg={44} />
        <Ball p={[0, -0.15, 0.31]} s={[0.28, 0.22, 0.22]} c={SNOUT} />
        {[-0.09, 0.09].map((x) => (
          <mesh key={x} position={[x, -0.12, 0.52]} scale={[0.8, 1.2, 0.4]}>
            <sphereGeometry args={[0.032, 12, 10]} />
            <meshStandardMaterial color="#8A5A40" roughness={0.6} />
          </mesh>
        ))}
        <OpenMouth p={[0, -0.28, 0.42]} r={[0.3, 0, 0]} w={0.075} open={open} />
        <ToyEye p={[-0.18, 0.09, 0.27]} r={[0, -0.4, 0]} rad={0.115} look={look} blink={blink} />
        <ToyEye p={[0.18, 0.09, 0.27]} r={[0, 0.4, 0]} rad={0.115} look={look} blink={blink} />
        <Blush p={[-0.29, -0.1, 0.22]} r={[0, -0.8, 0]} rad={0.06} />
        <Blush p={[0.29, -0.1, 0.22]} r={[0, 0.8, 0]} rad={0.06} />
        {[-1, 1].map((k) => (
          <mesh key={k} position={[k * 0.17, 0.38, -0.06]} rotation={[0, 0, k * -0.28]} castShadow>
            <coneGeometry args={[0.08, 0.22, 18]} />
            <Toy color={HORSE} />
          </mesh>
        ))}
        {/* coama: bile închise la culoare pe creștet și pe ceafă, plus moțul de pe frunte */}
        {[0, 1, 2, 3, 4, 5].map((i) => (
          <Ball key={i} p={[0, 0.33 - i * 0.12, -0.14 - i * 0.1]} s={[0.09, 0.13, 0.12]} c={MANE} rough={0.6} />
        ))}
        <Ball p={[0.03, 0.34, 0.14]} r={[0.7, 0, -0.3]} s={[0.08, 0.12, 0.07]} c={MANE} rough={0.6} />
      </group>
    </group>
  );
};

// ———————————————————— leul ————————————————————
const LION = "#F1B84E";
const LMANE = "#C8722F";
const LCREAM = "#FFEBC6";

export const Lion3D: React.FC<AnimalPose> = ({ t, open = 0, look = [0, 0], joy = 0 }) => {
  const blink = blinkAt(t, 2.7, 3.8);
  const sw = Math.sin(t * (2 + 3 * joy)) * 0.25;
  return (
    <group>
      <Ball p={[0, 0.5, -0.1]} s={[0.42, 0.42, 0.5]} c={LION} seg={40} />
      <Ball p={[0, 0.48, 0.15]} s={[0.26, 0.28, 0.17]} c={LCREAM} />
      {[-1, 1].map((k) => (
        <Pill key={k} p={[k * 0.18, 0.15, 0.16]} c={LION} rad={0.11} len={0.1} />
      ))}
      {[-1, 1].map((k) => (
        <Pill key={`b${k}`} p={[k * 0.22, 0.15, -0.34]} c={LION} rad={0.11} len={0.1} />
      ))}
      <group position={[0, 0.62, -0.58]} rotation={[-1.0, sw, 0]}>
        <Pill p={[0, 0.2, 0]} c={LION} rad={0.04} len={0.34} />
        <Ball p={[0, 0.42, 0]} s={0.075} c={LMANE} />
      </group>
      <group position={[0, 1.2, 0.08]} rotation={[-0.12 * open, 0, 0.07 * Math.sin(t * 1.2)]}>
        {/* coama: un inel de bile pufoase în jurul feței */}
        {Array.from({ length: 14 }, (_, i) => {
          const a = (i / 14) * Math.PI * 2;
          return <Ball key={i} p={[Math.cos(a) * 0.47, Math.sin(a) * 0.45, -0.1]} s={0.2} c={i % 2 ? LMANE : "#D9833A"} rough={0.6} />;
        })}
        <Ball s={[0.43, 0.41, 0.4]} c={LION} seg={48} />
        {[-1, 1].map((k) => (
          <Ball key={k} p={[k * 0.3, 0.33, 0.02]} s={[0.11, 0.11, 0.07]} c={LION} />
        ))}
        {[-1, 1].map((k) => (
          <Ball key={`m${k}`} p={[k * 0.08, -0.13, 0.33]} s={[0.1, 0.08, 0.08]} c={LCREAM} />
        ))}
        <Ball p={[0, -0.05, 0.4]} s={[0.07, 0.05, 0.04]} c="#7A3B22" rough={0.25} />
        <OpenMouth p={[0, -0.24, 0.34]} r={[0.25, 0, 0]} w={0.08} open={open} />
        <ToyEye p={[-0.17, 0.08, 0.32]} r={[0, -0.3, 0]} rad={0.11} look={look} blink={blink} />
        <ToyEye p={[0.17, 0.08, 0.32]} r={[0, 0.3, 0]} rad={0.11} look={look} blink={blink} />
        <Blush p={[-0.28, -0.1, 0.28]} r={[0, -0.7, 0]} rad={0.06} />
        <Blush p={[0.28, -0.1, 0.28]} r={[0, 0.7, 0]} rad={0.06} />
      </group>
    </group>
  );
};

// ———————————————————— elefănțelul ————————————————————
const ELE = "#A3B7D6";
const ELE_IN = "#F6BBC8";

export const Elephant3D: React.FC<AnimalPose> = ({ t, open = 0, look = [0, 0], joy = 0 }) => {
  const blink = blinkAt(t, 0.4, 4.2);
  const up = Math.max(open, 0.15 * Math.sin(t * 1.8) + 0.1);
  // trompa: coboară din mijlocul feței și se răsucește în sus la capăt; când trâmbițează, se ridică
  const trunk: [number, number, number][] = [
    [0, -0.1, 0.42], [0, -0.3 + 0.15 * up, 0.55 + 0.05 * up], [0, -0.45 + 0.4 * up, 0.62 + 0.12 * up], [0, -0.48 + 0.75 * up, 0.72 + 0.12 * up], [0, -0.38 + 0.95 * up, 0.82 + 0.02 * up],
  ];
  const flapE = 0.08 * Math.sin(t * 2.4) + 0.25 * joy * Math.sin(t * 9);
  return (
    <group>
      {(
        [
          [-0.3, 0.17, 0.18], [0.3, 0.17, 0.18], [-0.3, 0.17, -0.48], [0.3, 0.17, -0.48],
        ] as V3[]
      ).map((q, i) => (
        <group key={i} position={q}>
          <Pill c={ELE} rad={0.16} len={0.1} />
          {[-0.07, 0.07].map((x) => (
            <Ball key={x} p={[x, -0.12, 0.13]} s={0.035} c="#F4EBDD" />
          ))}
        </group>
      ))}
      <Ball p={[0, 0.66, -0.15]} s={[0.6, 0.54, 0.7]} c={ELE} seg={48} />
      <Pill p={[0, 0.72, -0.86]} r={[-0.6, 0, 0]} c={ELE} rad={0.03} len={0.18} />
      <group position={[0, 1.26, 0.25]} rotation={[-0.08 * open, 0, 0.05 * Math.sin(t * 1.1)]}>
        {/* urechile mari, rotunde, cu roz înăuntru */}
        {[-1, 1].map((k) => (
          <group key={k} position={[k * 0.46, 0.04, -0.06]} rotation={[0, k * (0.5 + flapE), 0]}>
            <Ball p={[k * 0.2, 0, 0]} s={[0.36, 0.42, 0.06]} c={ELE} />
            <Ball p={[k * 0.2, 0, 0.035]} s={[0.26, 0.31, 0.04]} c={ELE_IN} />
          </group>
        ))}
        <Ball s={[0.5, 0.47, 0.46]} c={ELE} seg={48} />
        <Tube pts={trunk} rad={0.085} c={ELE} />
        <Ball p={trunk[4]} s={0.088} c={ELE} />
        <OpenMouth p={[0.0, -0.26, 0.36]} r={[0.3, 0, 0]} w={0.07} open={open * 0.8} />
        <ToyEye p={[-0.2, 0.1, 0.37]} r={[0, -0.3, 0]} rad={0.11} look={look} blink={blink} />
        <ToyEye p={[0.2, 0.1, 0.37]} r={[0, 0.3, 0]} rad={0.11} look={look} blink={blink} />
        <Blush p={[-0.32, -0.08, 0.32]} r={[0, -0.7, 0]} rad={0.065} />
        <Blush p={[0.32, -0.08, 0.32]} r={[0, 0.7, 0]} rad={0.065} />
      </group>
    </group>
  );
};

export const ANIMALS_3D: Record<string, React.FC<AnimalPose>> = {
  dog: Dog3D,
  chicken: Chicken3D,
  pig: Pig3D,
  cow: Cow3D,
  cat: Cat3D,
  duck: Duck3D,
  horse: Horse3D,
  lion: Lion3D,
  elephant: Elephant3D,
};
