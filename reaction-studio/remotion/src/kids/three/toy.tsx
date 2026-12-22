import React from "react";

// Piesele comune ale figurinelor 3D (ca niște jucării de vinil): materialul satinat, ochii mari și lucioși (globul alb
// cu pupila ca o calotă care se rotește când se uită în altă parte), obrajii și formele de bază.

type V3 = [number, number, number];

export const Toy: React.FC<{ color: string; rough?: number; gloss?: number }> = ({ color, rough = 0.46, gloss = 0.35 }) => (
  <meshPhysicalMaterial color={color} roughness={rough} clearcoat={gloss} clearcoatRoughness={0.32} sheen={0.45} sheenColor="#FFF3E2" sheenRoughness={0.6} />
);

export const Ball: React.FC<{ p?: V3; s?: V3 | number; r?: V3; c: string; rad?: number; rough?: number; gloss?: number; seg?: number; shadow?: boolean }> = ({
  p = [0, 0, 0],
  s = 1,
  r = [0, 0, 0],
  c,
  rad = 1,
  rough,
  gloss,
  seg = 32,
  shadow = true,
}) => (
  <mesh position={p} scale={s} rotation={r} castShadow={shadow} receiveShadow>
    <sphereGeometry args={[rad, seg, Math.round(seg * 0.75)]} />
    <Toy color={c} rough={rough} gloss={gloss} />
  </mesh>
);

export const Pill: React.FC<{ p?: V3; r?: V3; c: string; rad: number; len: number; s?: V3 | number }> = ({ p = [0, 0, 0], r = [0, 0, 0], c, rad, len, s = 1 }) => (
  <mesh position={p} rotation={r} scale={s} castShadow receiveShadow>
    <capsuleGeometry args={[rad, len, 8, 18]} />
    <Toy color={c} />
  </mesh>
);

export const blinkAt = (t: number, phase: number, every = 3.6) => {
  const c = (t + phase) % every;
  return c > every - 0.2 ? Math.sin(((c - (every - 0.2)) / 0.2) * Math.PI) : 0;
};

// ochiul: pe axa +Z locală; `iris` = cât din glob acoperă pupila (unghiul calotei)
export const ToyEye: React.FC<{ p: V3; r?: V3; rad: number; look?: [number, number]; blink?: number; iris?: number; color?: string }> = ({
  p,
  r = [0, 0, 0],
  rad,
  look = [0, 0],
  blink = 0,
  iris = 0.74,
  color = "#26100A",
}) => (
  <group position={p} rotation={r}>
    <group scale={[1, Math.max(0.06, 1 - blink), 1]}>
      <mesh castShadow>
        <sphereGeometry args={[rad, 36, 26]} />
        <meshPhysicalMaterial color="#FFFFFF" roughness={0.1} clearcoat={1} clearcoatRoughness={0.04} />
      </mesh>
      {/* pupila se întoarce spre față (spre cameră), oricât de pe lateral ar sta ochiul pe cap: privire „în ochi” */}
      <group rotation={[-look[1] * 0.6 - r[0] * 0.85, look[0] * 0.6 - r[1] * 0.85, 0]}>
        <mesh rotation={[Math.PI / 2, 0, 0]}>
          <sphereGeometry args={[rad * 1.014, 36, 12, 0, Math.PI * 2, 0, iris]} />
          <meshPhysicalMaterial color={color} roughness={0.05} clearcoat={1} clearcoatRoughness={0.02} />
        </mesh>
      </group>
      <mesh position={[rad * 0.32, rad * 0.4, rad * 0.9]}>
        <sphereGeometry args={[rad * 0.23, 12, 10]} />
        <meshBasicMaterial color="#FFFFFF" />
      </mesh>
      <mesh position={[-rad * 0.24, -rad * 0.28, rad * 0.94]}>
        <sphereGeometry args={[rad * 0.1, 10, 8]} />
        <meshBasicMaterial color="#FFFFFF" />
      </mesh>
    </group>
  </group>
);

export const Blush: React.FC<{ p: V3; r?: V3; rad: number; color?: string }> = ({ p, r = [0, 0, 0], rad, color = "#FF9AA8" }) => (
  <mesh position={p} rotation={r} scale={[1, 0.62, 0.3]}>
    <sphereGeometry args={[rad, 16, 12]} />
    <meshBasicMaterial color={color} transparent opacity={0.5} depthWrite={false} />
  </mesh>
);

// gura deschisă (o elipsă închisă la culoare, cu limbă), pe axa +Z locală; `open` 0..1
export const OpenMouth: React.FC<{ p: V3; r?: V3; w: number; open: number }> = ({ p, r = [0, 0, 0], w, open }) => (
  <group position={p} rotation={r} scale={[1, 0.25 + 0.75 * Math.max(0, Math.min(1, open)), 1]}>
    <mesh scale={[1, 0.8, 0.45]}>
      <sphereGeometry args={[w, 24, 16]} />
      <meshStandardMaterial color="#5E1626" roughness={0.6} />
    </mesh>
    <mesh position={[0, -w * 0.38, w * 0.18]} scale={[1, 0.5, 0.4]}>
      <sphereGeometry args={[w * 0.6, 20, 12]} />
      <meshStandardMaterial color="#FF7B92" roughness={0.6} />
    </mesh>
  </group>
);
